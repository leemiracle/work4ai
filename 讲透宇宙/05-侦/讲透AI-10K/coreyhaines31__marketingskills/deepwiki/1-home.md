<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)
- [VERSIONS.md](VERSIONS.md)
- [partners.json](partners.json)
- [scripts/claude-web-descriptions.json](scripts/claude-web-descriptions.json)
- [tests/clis/firecrawl-crawl-inspection.test.cjs](tests/clis/firecrawl-crawl-inspection.test.cjs)
- [tools/REGISTRY.md](tools/REGISTRY.md)
- [tools/clis/README.md](tools/clis/README.md)
- [tools/clis/firecrawl.js](tools/clis/firecrawl.js)
- [tools/integrations/clearbit.md](tools/integrations/clearbit.md)
- [tools/integrations/converly.md](tools/integrations/converly.md)
- [tools/integrations/firecrawl.md](tools/integrations/firecrawl.md)
- [tools/integrations/gong.md](tools/integrations/gong.md)
- [tools/integrations/omnia.md](tools/integrations/omnia.md)
- [tools/integrations/rb2b.md](tools/integrations/rb2b.md)
- [tools/integrations/rowbound.md](tools/integrations/rowbound.md)
- [tools/integrations/scrapecreators.md](tools/integrations/scrapecreators.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the `marketingskills` repository (`https://github.com/coreyhaines31/marketingskills`), an open-source collection of over 50 AI agent skills, 60+ zero-dependency CLI tools, and 100+ integration guides designed for technical marketers, growth engineers, and founders [README.md:1-5](), [.claude-plugin/marketplace.json:15](), [tools/clis/README.md:1-5](). 

The repository implements a structured three-tier architecture that decouples distribution manifests, strategic AI knowledge modules (`skills/`), and zero-dependency execution CLIs (`tools/clis/`) [AGENTS.md:16-31](). This wiki page serves as the architectural hub for understanding the system design, data flow, inter-skill dependencies, and integration patterns across Claude Code, OpenAI Codex, Cursor, and web deployment targets [README.md:3]().

**Sources:** [README.md:1-5](), [.claude-plugin/marketplace.json:1-19](), [AGENTS.md:16-31](), [tools/clis/README.md:1-5]()

---

## Three-Tier Architecture

The repository is structured into three distinct operational layers that interoperate to provide end-to-end marketing engineering capabilities:

```mermaid
graph TB
    subgraph "Tier 1: Distribution Layer"
        MARKETPLACE[".claude-plugin/marketplace.json"]
        PLUGIN[".claude-plugin/plugin.json"]
        CODEX[".codex-plugin/plugin.json"]
        VERSIONS["VERSIONS.md"]
    end
    
    subgraph "Tier 2: Skills Layer (53+ Knowledge Modules)"
        PRODMARKET["skills/product-marketing/SKILL.md"]
        CRO["skills/cro/SKILL.md"]
        AISEO["skills/ai-seo/SKILL.md"]
        ADS["skills/ads/SKILL.md"]
        LOOPS["skills/marketing-loops/SKILL.md"]
    end
    
    subgraph "Tier 3: Tools Layer (60+ CLIs & Integrations)"
        CLIS["tools/clis/*.js"]
        INTEGRATIONS["tools/integrations/*.md"]
        REGISTRY["tools/REGISTRY.md"]
        COMPOSIO["tools/composio/"]
    end
    
    MARKETPLACE -.->|"Registers plugin"| PRODMARKET
    PLUGIN -.->|"Bundles skills"| PRODMARKET
    PRODMARKET -->|"Read first by"| CRO
    PRODMARKET -->|"Read first by"| AISEO
    PRODMARKET -->|"Read first by"| ADS
    CRO -.->|"References execution"| CLIS
    AISEO -.->|"References data APIs"| INTEGRATIONS
    REGISTRY -.->|"Indexes"| CLIS
```

1. **Distribution Layer:** Consists of plugin manifests (`.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`) and version tracking (`VERSIONS.md`) that enable agents to install and verify the repository as a plugin or submodule [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12](), [VERSIONS.md:1-5]().
2. **Skills Layer:** A library of over 50 markdown-based expert knowledge modules located in `skills/` that provide frameworks, heuristics, and agent instructions for marketing tasks [README.md:31-37](), [AGENTS.md:16-22]().
3. **Tools Layer:** Comprises 60+ zero-dependency single-file Node.js CLI scripts (`tools/clis/*.js`), 100+ API integration guides (`tools/integrations/`), the tool registry (`tools/REGISTRY.md`), and the Composio MCP layer (`tools/composio/`) [AGENTS.md:23-27](), [tools/REGISTRY.md:1-41]().

**Sources:** [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12](), [VERSIONS.md:1-5](), [README.md:31-37](), [AGENTS.md:16-27](), [tools/REGISTRY.md:1-41]()

---

## Repository Structure & File Layout

The codebase organizes its files by subsystem to ensure clean separation between metadata, agent cognition, and execution tooling:

```mermaid
graph LR
    subgraph "marketingskills/"
        ROOT["Root Configuration<br/>README.md, VERSIONS.md, partners.json"]
        PLUGINDIR[".claude-plugin/<br/>marketplace.json, plugin.json"]
        SKILLSDIR["skills/<br/>50+ skill directories with SKILL.md"]
        TOOLSDIR["tools/<br/>clis/, integrations/, composio/, REGISTRY.md"]
        TESTSDIR["tests/<br/>clis/ contract tests"]
        SCRIPTSDIR["scripts/<br/>check-versions.mjs, sync-partners.mjs"]
    end
```

### Key Directory Breakdown

| Directory / File | Description | Code Reference |
|------------------|-------------|----------------|
| `.claude-plugin/` | Claude Code plugin marketplace and manifest definitions | [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12]() |
| `.codex-plugin/` | OpenAI Codex plugin configuration | [.codex-plugin/plugin.json:1-12]() |
| `skills/` | Markdown knowledge modules structured per Agent Skills spec | [README.md:31-37](), [AGENTS.md:73-113]() |
| `tools/clis/` | Zero-dependency Node.js CLI scripts for marketing APIs | [tools/clis/README.md:1-10](), [AGENTS.md:41-47]() |
| `tools/integrations/` | Detailed API integration guides and setup procedures | [tools/REGISTRY.md:5-10]() |
| `tools/composio/` | Composio MCP integration toolkit mapping | [AGENTS.md:25]() |
| `scripts/` | Validation (`check-versions.mjs`), partner sync (`sync-partners.mjs`), and packaging | [README.md:29](), [AGENTS.md:68]() |
| `tests/` | CLI contract tests and validation fixtures (`tests/clis/`) | [AGENTS.md:46]() |

**Sources:** [.claude-plugin/marketplace.json:1-19](), [.claude-plugin/plugin.json:1-12](), [.codex-plugin/plugin.json:1-12](), [README.md:29](), [AGENTS.md:16-47](), [tools/clis/README.md:1-10]()

---

## Skills Ecosystem Overview

The skills layer contains over 50 specialized marketing modules. Every skill is rooted in the Agent Skills specification and relies on the foundational `product-marketing` context file (`.agents/product-marketing.md`) [README.md:31-37](), [AGENTS.md:73-75]().

```mermaid
graph TB
    subgraph "Foundational Context"
        PM["skills/product-marketing/SKILL.md<br/>(.agents/product-marketing.md)"]
    end
    
    subgraph "Core Marketing Skill Categories"
        CRO["Conversion Optimization<br/>cro, signup, onboarding, popups, paywalls"]
        CONTENT["Content & Copywriting<br/>copywriting, copy-editing, emails, cold-email, social, sms, image, video"]
        SEO["SEO & Discovery<br/>seo-audit, ai-seo, aso, site-architecture, schema, content-strategy, link-building"]
        GROWTH["Growth & Strategy<br/>marketing-plan, marketing-loops, marketing-council, reverse-engineer-marketing"]
        ADS["Paid Media & Analytics<br/>ads, ad-creative, ab-testing, analytics, attribution"]
    end
    
    PM --> CRO
    PM --> CONTENT
    PM --> SEO
    PM --> GROWTH
    PM --> ADS
```

### Major Skill Clusters
- **Conversion Optimization:** Optimizes marketing pages, signup flows, onboarding activation, popups, and paywalls [README.md:51-55]().
- **Content & Copywriting:** Provides copy frameworks, AI-tells blacklists, cold email sequences, social playbooks, image generation prompts, and programmatic video pipelines [VERSIONS.md:8-15](), [VERSIONS.md:75]().
- **SEO & Discovery:** Covers traditional SEO audits, AEO/GEO (AI Engine Optimization), site architecture, schema markup, programmatic SEO, and app store optimization (ASO) [VERSIONS.md:9-19]().
- **Growth & Strategy:** Implements AARRR marketing plans, 50+ autonomous marketing loops, a simulated marketing board of advisors (`marketing-council`), and 9-stage growth reverse-engineering (`reverse-engineer-marketing`) [VERSIONS.md:34-67]().
- **Paid Media & Analytics:** Manages multi-channel paid ad campaigns (Google Ads, Meta, LinkedIn), ad creative frameworks, A/B test statistical safeguards, and GA4 tracking instrumentation [VERSIONS.md:7-10](), [VERSIONS.md:41]().

**Sources:** [README.md:31-68](), [VERSIONS.md:7-67](), [AGENTS.md:73-75]()

---

## CLI Tools & Integrations Architecture

The `tools/` directory provides an execution bridge for AI agents and human operators. Rather than relying on heavy client libraries, every CLI in `tools/clis/*.js` is a standalone, zero-dependency Node.js script (Node 18+) that parses arguments using native `util.parseArgs`, authenticates via environment variables, and outputs clean JSON [tools/clis/README.md:1-150]().

```mermaid
graph LR
    subgraph "Execution Flow"
        AGENT["AI Agent / User"] -->|Executes| CLI["node tools/clis/ahrefs.js"]
        CLI -->|Reads Env Vars| AUTH["AHREFS_API_KEY"]
        CLI -->|HTTP Request| API["External Marketing API"]
        API -->|JSON Response| CLI
        CLI -->|Stdout JSON| AGENT
    end
```

### Verified Partners
The project is supported by **Verified Partners** whose sponsorships fund development without influencing core skill recommendations [README.md:15-18](), [tools/REGISTRY.md:14-24](). Partners include:
- **Converly:** Server-side conversion tracking and attribution [README.md:20](), [partners.json:5-17]().
- **Ploy:** AI website & growth platform with integrated CLI [README.md:22](), [partners.json:18-31]().
- **AIsa:** Pay-as-you-go SEO, search, and social data API [README.md:24](), [partners.json:32-45]().
- **Omnia:** AI search visibility (AEO) and daily prompt tracking [README.md:26](), [partners.json:46-60]().

**Sources:** [README.md:15-27](), [tools/REGISTRY.md:1-41](), [tools/clis/README.md:1-150](), [partners.json:1-60]()

---

## Data Flow and Inter-Skill Composition

Skills in the repository are designed to compose dynamically. When an AI agent executes a drafting or optimization skill, it follows a strict data flow protocol: reading the centralized product marketing context, invoking domain-specific frameworks, and optionally suggesting CLI commands for execution [README.md:35-68]().

```mermaid
sequenceDiagram
    participant User as "User"
    participant Agent as "AI Agent"
    participant Context as "product-marketing SKILL.md"
    participant TargetSkill as "Domain Skill (e.g. ai-seo)"
    participant CLI as "tools/clis/ahrefs.js"
    
    User->>Agent: "Optimize our landing page for AI search engines"
    Agent->>Context: Read positioning, ICP, & brand voice
    Context-->>Agent: Return brand context & messaging rules
    Agent->>TargetSkill: Load ai-seo framework & guidelines
    TargetSkill-->>Agent: Formulate agent readiness & LLM citation strategy
    Agent->>CLI: Generate execution command (e.g. node tools/clis/ahrefs.js ...)
    Agent->>User: Present optimized content brief and execution CLI commands
```

**Sources:** [README.md:35-68](), [VERSIONS.md:63-75]()

---

