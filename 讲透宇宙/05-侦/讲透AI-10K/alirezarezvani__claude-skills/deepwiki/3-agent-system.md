<!-- source: DeepWiki mcp.deepwiki.com · repo alirezarezvani/claude-skills · page 3 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GEMINI.md](GEMINI.md)
- [agents/CLAUDE.md](agents/CLAUDE.md)
- [agents/business-growth/cs-growth-strategist.md](agents/business-growth/cs-growth-strategist.md)
- [agents/engineering-team/cs-engineering-lead.md](agents/engineering-team/cs-engineering-lead.md)
- [agents/engineering/cs-senior-engineer.md](agents/engineering/cs-senior-engineer.md)
- [agents/finance/cs-financial-analyst.md](agents/finance/cs-financial-analyst.md)
- [agents/project-management/cs-project-manager.md](agents/project-management/cs-project-manager.md)
- [agents/ra-qm-team/cs-quality-regulatory.md](agents/ra-qm-team/cs-quality-regulatory.md)
- [commands/changelog.md](commands/changelog.md)
- [commands/competitive-matrix.md](commands/competitive-matrix.md)
- [commands/focused-fix.md](commands/focused-fix.md)
- [commands/pipeline.md](commands/pipeline.md)
- [commands/tdd.md](commands/tdd.md)
- [commands/tech-debt.md](commands/tech-debt.md)
- [docs/commands/focused-fix.md](docs/commands/focused-fix.md)
- [docs/skills/engineering/focused-fix.md](docs/skills/engineering/focused-fix.md)
- [scripts/audit_skills.py](scripts/audit_skills.py)
- [scripts/check_dual_publish.py](scripts/check_dual_publish.py)

</details>



The agent system provides a specialized orchestration layer that sits above the Skills Library, enabling AI agents to intelligently coordinate domain skill packages, execute deterministic Python automation tools, and execute structured multi-step workflows. Agents do not duplicate skill functionality; instead, they reference self-contained skill packages via relative paths (`../../`), execute CLI scripts from `scripts/`, and adhere to strict YAML frontmatter standards. 

For deep technical details, development guides, and comprehensive catalogs, explore the child pages below:
- **Agent Architecture and Development**: [Agent Architecture and Development](#3.1)
- **Marketing Agents**: [Marketing Agents](#3.2)
- **C-Level Agents**: [C-Level Agents](#3.3)
- **Product and Engineering Agents**: [Product and Engineering Agents](#3.4)
- **Personas**: [Personas](#3.5)
- **Agent Orchestration Frameworks**: [Agent Orchestration Frameworks](#3.6)

Sources: [agents/CLAUDE.md:1-16](), [GEMINI.md:45-56]()

---

## Agent Orchestration and Naming Convention

Agents follow the `cs-*` naming convention (Claude Skills agents) and use standardized YAML frontmatter metadata to declare their domain, target model, available tools, and underlying skill paths. Each agent acts as an orchestrator that bridges natural language requests to code entities such as Python runner scripts and validation tools.

Title: "Agent-to-Skill Code Entity Bridge"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Req["User Request: Review Fullstack Code"]
        Agent[("cs-fullstack-engineer<br/>agents/engineering/cs-fullstack-engineer.md")]
    end
    
    subgraph CodeEntitySpace["Code Entity Space"]
        Skill["engineering/api-design-reviewer/<br/>SKILL.md"]
        Script1["database_designer.py<br/>engineering/skills/database-designer/scripts/"]
        Script2["slo_architect.py<br/>engineering/skills/slo-architect/scripts/"]
        Script3["ci_cd_pipeline_builder.py<br/>engineering/skills/ci-cd-pipeline-builder/scripts/"]
    end
    
    Req --> Agent
    Agent -->|"forks (context: fork)"| Skill
    Skill --> Script1
    Skill --> Script2
    Skill --> Script3
```
Sources: [agents/CLAUDE.md:7-45](), [agents/engineering/cs-senior-engineer.md:1-15]()

---

## 3.1 Agent Architecture and Development

The agent file structure mandates a clean separation of concerns, utilizing YAML frontmatter (`name`, `description`, `skills`, `domain`, `model`, `tools`) followed by structured markdown sections covering purpose, skill integration, workflows, and success metrics. Agents resolve skill paths using a consistent `../../` relative path pattern and leverage `templates/agent-template.md` for authoring new agent files.

For full documentation on file structure, relative path resolution, and doc generation scripts, see [Agent Architecture and Development](#3.1).

Sources: [agents/CLAUDE.md:63-112]()

---

## 3.2 Marketing Agents

Marketing agents orchestrate content production, SEO/AEO optimization, demand generation, webinar execution, and landing page creation skills. Agents such as `cs-content-creator` and `cs-demand-gen-specialist` automate brand voice consistency, CAC calculations, and multi-channel acquisition funnels.

Title: "Marketing Agent Workflow Mapping"
```mermaid
graph LR
    subgraph NaturalLanguage["Natural Language Space"]
        MReq["Create Demand Generation Campaign"]
        MAgent["cs-demand-gen-specialist<br/>agents/marketing/cs-demand-gen-specialist.md"]
    end
    
    subgraph CodeSpace["Code Entity Space"]
        MSkill["marketing-skill/content-creator/<br/>SKILL.md"]
        Tool["brand_voice_analyzer.py<br/>marketing-skill/content-production/scripts/"]
        Opt["seo_optimizer.py<br/>marketing-skill/content-production/scripts/"]
    end
    
    MReq --> MAgent
    MAgent --> MSkill
    MSkill --> Tool
    MSkill --> Opt
```
For detailed workflows over marketing skills, see [Marketing Agents](#3.2).

Sources: [agents/CLAUDE.md:29-32](), [GEMINI.md:38-41]()

---

## 3.3 C-Level Agents

The `c-level-agents` plugin provisions 13 `cs-*-advisor` persona agents (including CEO, CTO, CFO, CMO, CPO, CRO, COO, CHRO, CISO, GC, CDO, CAIO, CCO, and VPE) along with a chief-of-staff router. These agents execute `/cs:*` slash commands (such as `/cs:office-hours`, `/cs:boardroom`, `/cs:brief`, `/cs:decide`, `/cs:execute`, `/cs:freeze`, `/cs:post-mortem`, and `/cs:cross-eval`), enforce founder-mode pipelines, and maintain decision-freezing memory structures.

For executive workflows, decision-logging memory, and boardroom orchestration, see [C-Level Agents](#3.3).

Sources: [agents/CLAUDE.md:33-34](), [GEMINI.md:41-42]()

---

## 3.4 Product and Engineering Agents

Product and engineering agents handle technical delivery, requirements discovery, and rigorous code review. This tier includes product agents like `cs-product-manager` (RICE prioritization, customer discovery, PRDs) and advanced engineering orchestrators such as `cs-fullstack-engineer`, `cs-backend-engineer`, `cs-frontend-engineer`, `cs-senior-engineer`, and `karpathy-reviewer`. These engineering agents walk deterministic forcing questions, fork execution contexts (`context: fork`), and execute review commands.

Title: "Engineering Agent Execution Bridge"
```mermaid
graph TB
    subgraph Input["Natural Language Space"]
        EngReq["Invoke Fullstack Review"]
        EngAgent["cs-fullstack-engineer<br/>agents/engineering/cs-fullstack-engineer.md"]
    end
    
    subgraph CodeExecution["Code Entity Space"]
        Reviewer["api_design_reviewer.py<br/>engineering/api-design-reviewer/scripts/"]
        DbDesigner["database_designer.py<br/>engineering/database-designer/scripts/"]
        Pipeline["pipeline_generator.py<br/>engineering/skills/ci-cd-pipeline-builder/scripts/"]
    end
    
    EngReq --> EngAgent
    EngAgent -->|"Walks 7 Forcing Questions"| Reviewer
    EngAgent --> DbDesigner
    EngAgent --> Pipeline
```
For specific review commands, forcing question profiles, and PM workflows, see [Product and Engineering Agents](#3.4).

Sources: [agents/CLAUDE.md:35-45](), [agents/engineering/cs-senior-engineer.md:1-50]()

---

## 3.5 Personas

Personas represent cross-domain composites (such as `startup-cto`, `growth-marketer`, `solo-founder`, `product-manager`, `devops-engineer`, `finance-lead`, and `content-strategist`) that bundle specific skill subsets and agent behaviors using a standardized persona template. They provide unified multi-domain mental models for users operating across diverse technical and business verticals.

For persona definitions, templates, and skill-agent combination patterns, see [Personas](#3.5).

Sources: [agents/CLAUDE.md:53-62](), [GEMINI.md:45-52]()

---

## 3.6 Agent Orchestration Frameworks

Advanced execution and orchestration are managed by frameworks such as `agent-launcher` (executing CMA phases: interview, stage-launch, grade-iterate, run-without-you, wrap-up), `agent-harness` (loop_controller state machine and verification ladders), human-gate review lanes, hivemind/agenthub swarms, workflow-builders, and loop-libraries. These systems ensure robust execution loops, automated error correction, and verifiable output standards.

For state machine definitions, verification ladders, and CMA lifecycle phases, see [Agent Orchestration Frameworks](#3.6).

Sources: [agents/CLAUDE.md:13-16](), [commands/tdd.md:1-35]()

---

