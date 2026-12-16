<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 6 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [VERSIONS.md](VERSIONS.md)
- [scripts/claude-web-descriptions.json](scripts/claude-web-descriptions.json)
- [tests/clis/firecrawl-crawl-inspection.test.cjs](tests/clis/firecrawl-crawl-inspection.test.cjs)
- [tools/clis/README.md](tools/clis/README.md)
- [tools/clis/firecrawl.js](tools/clis/firecrawl.js)
- [tools/integrations/firecrawl.md](tools/integrations/firecrawl.md)
- [tools/integrations/rowbound.md](tools/integrations/rowbound.md)
- [tools/integrations/scrapecreators.md](tools/integrations/scrapecreators.md)

</details>



This document provides a technical overview of the Marketing Skills repository architecture. The system implements a three-tier architecture optimized for AI agent consumption, featuring 50+ specialized marketing skills and 60+ zero-dependency CLI tools. The architecture prioritizes skill independence, composability, and a strict separation between knowledge (markdown-based skills) and execution (Node.js CLI tools).

For detailed implementation of each architectural layer, see:
- [Three-Tier Architecture](#6.1) — Distribution (README, marketplace.json, VERSIONS.md), Skills (50+ modules), and Tools (60+ CLIs) layers.
- [Customer Lifecycle Coverage](#6.2) — Mapping skills to awareness, consideration, conversion, activation, retention, and expansion.
- [Skill Interdependencies](#6.3) — Hub skills (product-marketing, ai-seo, content-strategy, marketing-plan, marketing-loops, reverse-engineer-marketing) and common multi-skill workflows.

---

## Repository Structure

The repository follows a flat, file-based architecture. Each skill is a self-contained directory within `skills/`, and each CLI tool is a standalone script in `tools/clis/`.

### Physical Layout

```
marketingskills/
├── .claude-plugin/
│   └── marketplace.json          # Claude Code plugin manifest
├── skills/                       # 50+ Skill modules
│   ├── ai-seo/
│   │   └── SKILL.md              # Logic & frameworks
│   ├── marketing-loops/
│   │   └── SKILL.md              # Operational workflows
│   ├── marketing-council/
│   │   └── SKILL.md              # Simulated expert board
│   ├── product-marketing/
│   │   └── SKILL.md              # Foundation context (referenced by all)
│   └── ... (47 other skills)
├── tools/
│   ├── clis/                     # 60+ Zero-dependency Node.js tools
│   │   ├── ga4.js
│   │   ├── resend.js
│   │   └── ...
│   ├── integrations/             # API guides and docs per tool
│   └── REGISTRY.md               # Tool capability index
├── VERSIONS.md                   # Version tracking for agents
└── README.md                     # Central catalog and entry point
```

**System Component Diagram**

```mermaid
graph TB
    Root["marketingskills/"]
    
    DistLayer["Distribution Layer"]
    Readme["README.md"]
    Manifest[".claude-plugin/marketplace.json"]
    Versions["VERSIONS.md"]
    
    SkillLayer["Skills Layer (Knowledge)"]
    PMContext["product-marketing"]
    CoreSkills["50+ Marketing Skills"]
    MktgLoops["marketing-loops"]
    MktgCouncil["marketing-council"]
    REM["reverse-engineer-marketing"]
    
    ToolLayer["Tools Layer (Execution)"]
    CLIs["60+ Node.js CLIs"]
    Composio["Composio MCP Bridge"]
    Registry["REGISTRY.md"]
    
    Root --> DistLayer
    Root --> SkillLayer
    Root --> ToolLayer
    
    DistLayer --> Readme
    DistLayer --> Manifest
    DistLayer --> Versions
    
    SkillLayer --> PMContext
    SkillLayer --> CoreSkills
    SkillLayer --> MktgLoops
    SkillLayer --> MktgCouncil
    SkillLayer --> REM
    
    ToolLayer --> CLIs
    ToolLayer --> Composio
    ToolLayer --> Registry
    
    PMContext -.->|"Read by all"| CoreSkills
    CoreSkills -.->|"Invokes"| CLIs
    MktgLoops -.->|"Orchestrates"| CoreSkills
    MktgCouncil -.->|"Provides Input to"| CoreSkills
    REM -.->|"Uses"| CLIs
```

**Sources:** [README.md:1-17](), [.claude-plugin/marketplace.json:1-19](), [VERSIONS.md:5-59](), [AGENTS.md:17-27]()

---

## Plugin Manifest Specification

The `.claude-plugin/marketplace.json` file enables Claude Code's plugin marketplace integration. It provides metadata for the `marketingskills` plugin, allowing agents to understand the scope of the included skills [.claude-plugin/marketplace.json:2-17](). Similarly, `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json` serve as manifests for Claude Code and Codex respectively, defining the plugin's name, description, version, and the path to the skills directory [AGENTS.md:7-8](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12]().

**Code Entity Mapping: Manifest to Files**

```mermaid
graph LR
    subgraph "Code Entity Space"
        SkillDir["skills/"]
        AISkill["skills/ai-seo/SKILL.md"]
        CopySkill["skills/copywriting/SKILL.md"]
        MktgLoopsSkill["skills/marketing-loops/SKILL.md"]
        REMSkill["skills/reverse-engineer-marketing/SKILL.md"]
    end

    subgraph "Manifest Registry"
        ClaudeMarketplace[".claude-plugin/marketplace.json"]
        ClaudePlugin[".claude-plugin/plugin.json"]
        CodexPlugin[".codex-plugin/plugin.json"]
        
        ClaudeMarketplaceName["name: 'marketingskills'"]
        ClaudeMarketplaceDesc["description: 'Marketing skills for AI agents...'"]
        ClaudePluginName["name: 'marketing-skills'"]
        ClaudePluginDesc["description: 'Marketing skills for AI agents...'"]
        CodexPluginName["name: 'marketing-skills'"]
        CodexPluginDesc["description: 'Marketing skills for AI agents...'"]
    end

    ClaudeMarketplace --> ClaudeMarketplaceName
    ClaudeMarketplace --> ClaudeMarketplaceDesc
    ClaudePlugin --> ClaudePluginName
    ClaudePlugin --> ClaudePluginDesc
    CodexPlugin --> CodexPluginName
    CodexPlugin --> CodexPluginDesc

    ClaudeMarketplaceDesc -->|"describes skills in"| SkillDir
    ClaudePluginDesc -->|"points to"| SkillDir
    CodexPluginDesc -->|"points to"| SkillDir

    SkillDir --> AISkill
    SkillDir --> CopySkill
    SkillDir --> MktgLoopsSkill
    SkillDir --> REMSkill
```

**Sources:** [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12](), [AGENTS.md:7-8]()

---

## Execution & Integration Architecture

The system separates "thinking" (Skills) from "doing" (Tools). Skills provide the strategic framework and templates, while CLI tools and SDKs provide the execution capability.

### Tool Execution Flow
CLI tools in `tools/clis/` are designed as zero-dependency Node.js scripts [tools/clis/README.md:3-3](). This allows agents to execute them directly via the terminal. For example, the `firecrawl.js` CLI provides web scraping capabilities [tools/clis/firecrawl.js:1-168]().

**Natural Language to Tool Execution**

```mermaid
graph TD
    User["User: 'Analyze competitor's website for pricing strategy'"]
    Agent["AI Agent"]
    Skill["Skill: competitor-profiling"]
    Tool["CLI: tools/clis/firecrawl.js"]
    FirecrawlAPI["Firecrawl API"]
    Website["Competitor Website"]

    User --> Agent
    Agent -->|"Matches Trigger"| Skill
    Skill -->|"Identifies need for web scraping"| Agent
    Agent -->|"Executes: firecrawl scrape --url <competitor_url>"| Tool
    Tool -->|"Makes API call"| FirecrawlAPI
    FirecrawlAPI -->|"Scrapes content"| Website
    FirecrawlAPI -->|"Returns data"| Tool
    Tool -->|"Outputs JSON"| Agent
    Agent -->|"Processes data and generates report"| User
```

**Sources:** [tools/clis/README.md:3-3](), [tools/clis/firecrawl.js:1-168](), [tools/integrations/firecrawl.md:117-133]()

### Integration Methods
The system supports various integration patterns:
1.  **Direct CLI**: Zero-dependency scripts for 60+ tools (e.g., `tools/clis/firecrawl.js`) [tools/clis/README.md:151-172]().
2.  **Native MCP**: Direct Model Context Protocol support for specific tools, often exposed by official hosted servers (e.g., Firecrawl, ScrapeCreators) [tools/integrations/firecrawl.md:10-11](), [tools/integrations/scrapecreators.md:12-12]().
3.  **Composio Bridge**: An MCP integration layer for a wide range of tools, as documented in `tools/composio/marketing-tools.md`.
4.  **Zapier SDK**: Direct programmatic access to 8,000+ app actions.
5.  **Self-hosted MCP**: Tools like `rowbound` provide an open-source CLI and MCP server for self-hosted enrichment pipelines [tools/integrations/rowbound.md:1-18]().

**Sources:** [tools/clis/README.md:151-172](), [tools/integrations/firecrawl.md:10-11](), [tools/integrations/scrapecreators.md:12-12](), [tools/integrations/rowbound.md:1-18]()

---

## Update & Versioning Logic

To ensure agents use the most current frameworks, the system includes a `VERSIONS.md` file. Agents compare local skill versions against this remote source. The system currently tracks 50+ skills, including the operational `marketing-loops`, `reverse-engineer-marketing`, and specialized modules like `offers`, `prospecting`, and `marketing-council` [VERSIONS.md:5-59]().

| Mechanism | Implementation |
|-----------|----------------|
| **Version Tracking** | `VERSIONS.md` lists every skill's semantic version (e.g., `marketing-loops` at `1.7.0`, `reverse-engineer-marketing` at `1.0.0`) [VERSIONS.md:36-50](). |
| **Change Logs** | Recent updates (e.g., v2.14.0) document new skills like `reverse-engineer-marketing` and updates to existing ones like `marketing-loops` [VERSIONS.md:63-70](). |
| **Repo Versioning** | The repository itself has a release version (`x.y.z`) managed in `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `VERSIONS.md` changelog headings. `x` for repo-wide changes, `y` for new skills, `z` for updates to existing skills [AGENTS.md:53-57](). |
| **Per-Skill Versioning** | Each `SKILL.md` has a `metadata.version` that is bumped on any shipped change to that skill. This ensures installed users receive updates [AGENTS.md:61-62](). |

**Sources:** [VERSIONS.md:1-80](), [AGENTS.md:50-72]()

---

