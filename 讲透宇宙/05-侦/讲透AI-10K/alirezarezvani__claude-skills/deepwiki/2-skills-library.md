<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 2 Skills Library · fetched 2026-11-19 -->

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.codex/skills-index.json](.codex/skills-index.json)
- [.gemini/skills-index.json](.gemini/skills-index.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [business-growth/.claude-plugin/plugin.json](business-growth/.claude-plugin/plugin.json)
- [c-level-advisor/.claude-plugin/plugin.json](c-level-advisor/.claude-plugin/plugin.json)
- [c-level-advisor/CLAUDE.md](c-level-advisor/CLAUDE.md)
- [c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md](c-level-advisor/skills/chief-ai-officer-advisor/SKILL.md)
- [docs/agents/index.md](docs/agents/index.md)
- [docs/commands/index.md](docs/commands/index.md)
- [docs/getting-started.md](docs/getting-started.md)
- [docs/index.md](docs/index.md)
- [docs/skills/engineering/index.md](docs/skills/engineering/index.md)
- [engineering-team/.claude-plugin/plugin.json](engineering-team/.claude-plugin/plugin.json)
- [engineering/.claude-plugin/plugin.json](engineering/.claude-plugin/plugin.json)
- [finance/.claude-plugin/plugin.json](finance/.claude-plugin/plugin.json)
- [marketing-skill/.claude-plugin/plugin.json](marketing-skill/.claude-plugin/plugin.json)
- [mkdocs.yml](mkdocs.yml)
- [product-team/.claude-plugin/plugin.json](product-team/.claude-plugin/plugin.json)
- [project-management/.claude-plugin/plugin.json](project-management/.claude-plugin/plugin.json)
- [ra-qm-team/.claude-plugin/plugin.json](ra-qm-team/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page documents the Skills Library: 388 production-ready skill packages organized across 20 domains [.claude-plugin/marketplace.json:11](). Each skill package follows a standardized structure containing documentation (`SKILL.md`), automation tools (`scripts/`), expert knowledge (`references/`), and user templates (`assets/`) [docs/index.md:67-73](). 

For details on agent orchestration over these skills, see [Agent System](#3). For distribution and installation mechanisms, see [Distribution and Multi-Tool Support](#6).

**Sources:** [.claude-plugin/marketplace.json:1-13](), [docs/index.md:61-82]()

---

## Domain Catalog and Organization

The 388 skills are distributed across 20 specialized domains [.claude-plugin/marketplace.json:11](), covering engineering, product, marketing, advisory, compliance, finance, research, operations, and publishing.

### Domain Summary Table

| Domain Directory | Skill Count | Primary Focus | Child Page Pointer |
|------------------|-------------|---------------|--------------------|
| `marketing-skill/`, `marketing/` | 47+ | Content, SEO/AEO, CRO, channels, growth, intelligence pods, LinkedIn | For details, see [Marketing Skills](#2.1) |
| `product-team/` | 17 | Orchestrator, OST linter, discovery cadence, PM toolkit, agile PO, UX research | For details, see [Product Team Skills](#2.2) |
| `engineering-team/`, `engineering/` | 78+ | Senior role skills, code reviewer, TDD, incident command, advanced POWERFUL tier | For details, see [Engineering Skills](#2.3) |
| `c-level-advisor/` | 33 | C-suite advisors (CEO/CTO/CFO/etc.), decision logger, router | For details, see [C-Level Advisory Skills](#2.4) |
| `project-management/` | 9 | Jira/Confluence experts, Scrum master, Atlassian MCP bridge | For details, see [Project Management Skills](#2.5) |
| `ra-qm-team/`, `compliance-os/` | 27 | ISO standards, MDR, FDA QMSR, GDPR, SOC2, EU AI Act | For details, see [Regulatory Affairs, Quality and Compliance Skills](#2.6) |
| `productivity/` | 6+ | Meetings, deep-work, weekly-review, capture, email, roast, handoff | For details, see [Productivity Skills](#2.7) |
| `research/`, `research-ops/` | 13 | Hybrid research router, deep-research, clinical research, research finance | For details, see [Research and Research Ops Skills](#2.8) |
| `business-growth/`, `commercial/`, `business-operations/`, `finance/` | 24+ | CSM, RevOps, pricing, deal desk, capacity planning, SaaS metrics | For details, see [Business, Commercial and Finance Skills](#2.9) |
| `markdown-html/` | 5 | Markdown-html-orchestrator, md-slides, md-document, md-review | For details, see [Markdown/HTML Publishing Skills](#2.10) |

**Sources:** [.claude-plugin/marketplace.json:1-113](), [README.md:1-100]()

---

## Skill Architecture and Package Layout

The Skills Library bridges natural language user intent to deterministic code execution entities through standardized package layouts. Every skill package contains a master playbook (`SKILL.md`), deterministic Python CLI tools (`scripts/`), reference guides (`references/`), and user-facing assets (`assets/`) [docs/index.md:67-73]().

### Diagram: Natural Language Space to Code Entity Space (Skill Resolution)

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_REQ["User Prompt: \"Review PR and check SEO/AEO\""]
    end

    subgraph "Orchestrator Domain"
        ORCH["Plugin Manifest<br/>.claude-plugin/plugin.json"]
        ROUTER["Goal Router<br/>goal_router.py"]
    end

    subgraph "Code Entity Space"
        SKILL_MD["SKILL.md<br/>Playbook Definition"]
        CLI_TOOL["Python CLI Tool<br/>scripts/seo_optimizer.py"]
        REF_DOC["Reference Guide<br/>references/aeo_guidelines.md"]
    end

    NL_REQ --> ORCH
    ORCH --> ROUTER
    ROUTER --> SKILL_MD
    SKILL_MD --> CLI_TOOL
    SKILL_MD --> REF_DOC

    style NL_REQ fill:#f9f9f9
    style ORCH fill:#f9f9f9
    style ROUTER fill:#f9f9f9
    style SKILL_MD fill:#f9f9f9
    style CLI_TOOL fill:#f9f9f9
    style REF_DOC fill:#f9f9f9
```

**Sources:** [.claude-plugin/marketplace.json:1-113](), [docs/index.md:67-73]()

### Diagram: Standard Skill Package Structure

```mermaid
graph LR
    PKG["Skill Package Directory<br/>(e.g., engineering-team/senior-architect)"]
    
    PKG --> SM["SKILL.md<br/>Master Instructions"]
    PKG --> SCRIPTS["scripts/<br/>Stdlib Python CLI"]
    PKG --> REFS["references/<br/>Domain Knowledge"]
    PKG --> ASSETS["assets/<br/>Templates"]
    
    SCRIPTS --> T1["analyzer.py"]
    SCRIPTS --> T2["validator.py"]
    
    REFS --> R1["architecture_patterns.md"]
    
    ASSETS --> A1["template.json"]

    style PKG fill:#f9f9f9
    style SM fill:#f9f9f9
    style SCRIPTS fill:#f9f9f9
    style REFS fill:#f9f9f9
    style ASSETS fill:#f9f9f9
```

**Sources:** [docs/index.md:67-73](), [README.md:24-33]()

---

## Per-Domain Child Pages

### 2.1 Marketing Skills
For details on content creation, SEO/AEO, CRO, channels, growth pods, intelligence, local-seo-manager, webinar-marketing, business-name-fit, and the `marketing/landing` and `marketing/linkedin` plugins, see [Marketing Skills](#2.1).
**Sources:** [.claude-plugin/marketplace.json:14-38](), [CHANGELOG.md:94-100]()

### 2.2 Product Team Skills
For details on `product-team/` skills including the product-skills orchestrator, OST linter, continuous discovery cadence tracker, product-manager-toolkit, agile-product-owner, ux-researcher-designer, code-to-prd, apple-hig-expert, and research-summarizer, see [Product Team Skills](#2.2).
**Sources:** [CLAUDE.md:6-11](), [product-team/.claude-plugin/plugin.json:1-15]()

### 2.3 Engineering Skills
For details on `engineering-team/` role-based skills (`senior-*` engineers, code-reviewer, tdd-guide, incident-commander, a11y-audit, playwright-pro, snowflake, google-workspace-cli) and advanced engineering plugins, see [Engineering Skills](#2.3).
**Sources:** [engineering-team/.claude-plugin/plugin.json:1-13](), [README.md:72-84]()

### 2.4 C-Level Advisory Skills
For details on the `c-level-advisor/` domain, full C-suite advisors (CEO/CTO/CFO/CMO/CPO/CRO/COO/CHRO/CISO/GC/CDO/CAIO/CCO/VPE), chief-of-staff router, decision-logger two-layer memory, executive-mentor, and deterministic calculators, see [C-Level Advisory Skills](#2.4).
**Sources:** [.claude-plugin/marketplace.json:40-110]()

### 2.5 Project Management Skills
For details on `project-management/` skills (`pm-skills`, `jira-expert`, `confluence-expert`, `atlassian-admin/templates`, `scrum-master`, `senior-pm`, `team-communications`) and Atlassian MCP integration, see [Project Management Skills](#2.5).
**Sources:** [.claude-plugin/marketplace.json:11-13](), [CLAUDE.md:6-11]()

### 2.6 Regulatory Affairs, Quality and Compliance Skills
For details on `ra-qm-team/` (ISO 13485, ISO 14971, MDR 2017/745, FDA QMSR, ISO 27001, GDPR, SOC2, EU AI Act, ISO 42001, agent-decision-receipts) and the `compliance-os` plugin, see [Regulatory Affairs, Quality and Compliance Skills](#2.6).
**Sources:** [.claude-plugin/marketplace.json:7-11]()

### 2.7 Productivity Skills
For details on the `productivity/` domain plugins (meetings, deep-work, weekly-review, capture, email, reflect, roast, handoff, fable-goal, andreessen, swedish-mentor) and their associated scripts and hooks, see [Productivity Skills](#2.7).
**Sources:** [CLAUDE.md:6-11](), [.claude-plugin/marketplace.json:7-13]()

### 2.8 Research and Research Ops Skills
For details on the `research/` plugins (research hybrid router, deep-research, litreview, dossier, patent, grants, syllabus, pulse, notebooklm, deepread) and the enterprise `research-ops/` domain, see [Research and Research Ops Skills](#2.8).
**Sources:** [README.md:5](), [CLAUDE.md:6-11]()

### 2.9 Business, Commercial and Finance Skills
For details on `business-growth`, `commercial/`, `business-operations/`, and `finance/` domains, see [Business, Commercial and Finance Skills](#2.9).
**Sources:** [CLAUDE.md:6-11](), [.claude-plugin/marketplace.json:7-13]()

### 2.10 Markdown/HTML Publishing Skills
For details on the `markdown-html` domain (`markdown-html-orchestrator`, `md-slides` deck renderer, `md-document`, `md-review`, `design-system`), see [Markdown/HTML Publishing Skills](#2.10).
**Sources:** [.claude-plugin/marketplace.json:7-13]()

---

