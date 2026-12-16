<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-seo · page 3 Command Reference · fetched 2026-11-19 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/COMMANDS.md](docs/COMMANDS.md)
- [scripts/fetch_page.py](scripts/fetch_page.py)
- [scripts/render_page.py](scripts/render_page.py)
- [skills/seo-audit/SKILL.md](skills/seo-audit/SKILL.md)
- [skills/seo-backlinks/SKILL.md](skills/seo-backlinks/SKILL.md)
- [skills/seo-ecommerce/SKILL.md](skills/seo-ecommerce/SKILL.md)
- [skills/seo/SKILL.md](skills/seo/SKILL.md)
- [tests/test_fetch_page_cli.py](tests/test_fetch_page_cli.py)
- [tests/test_fetch_page_decoding.py](tests/test_fetch_page_decoding.py)
- [tests/test_redirect_body_cap.py](tests/test_redirect_body_cap.py)
- [tests/test_render_page.py](tests/test_render_page.py)

</details>



This page provides a comprehensive high-level reference of all `/seo` commands, their parameters, invocation syntax, and execution behaviors within the `claude-seo` system. All commands are invoked through the Claude Code CLI and routed via the universal SEO skill orchestration framework [skills/seo/SKILL.md:13-26](). 

As a parent routing hub, this page summarizes command organization and delegates deep technical specifics to dedicated child pages:
- For multi-dimensional site crawls, subagent parallelism, and PDF generation, see [Full Site Audit](#3.1).
- For focused single-page diagnostics, technical reviews, schema audits, and GEO checks, see [Individual Analysis Commands](#3.2).
- For topic clustering, sitemaps, internationalization, drift monitoring, and programmatic execution, see [Strategic Planning Commands](#3.3).

Sources: [skills/seo/SKILL.md:13-26](), [docs/COMMANDS.md:1-31]()

## Command Routing and Execution Architecture

When a user executes a `/seo` command, the request is parsed by the primary orchestration entrypoint at `skills/seo/SKILL.md` and routed either as a direct synchronous sub-skill invocation or as a parallel subagent delegation block [skills/seo/SKILL.md:16-30](). Lower-level execution relies on shared helper utilities such as `scripts/fetch_page.py` and `scripts/render_page.py` for safe retrieval [scripts/fetch_page.py:1-15]().

```mermaid
graph TB
    CLI["User Claude CLI"] -->|"/seo <command>"| MainSkill["seo Orchestrator<br/>skills/seo/SKILL.md"]
    
    subgraph "Execution Routing"
        MainSkill -->|"/seo audit"| AuditSkill["seo-audit<br/>skills/seo-audit/SKILL.md"]
        MainSkill -->|"/seo page / technical / schema"| DirectSkills["Individual Sub-Skills<br/>skills/seo-*/SKILL.md"]
        MainSkill -->|"/seo plan / cluster"| StrategySkills["Strategic Planning<br/>skills/seo-*/SKILL.md"]
    end
    
    subgraph "Core Runtime Layer"
        AuditSkill --> FetchScript["scripts/fetch_page.py"]
        AuditSkill --> RenderScript["scripts/render_page.py"]
        DirectSkills --> RenderScript
        RenderScript --> SafeModule["scripts/url_safety.py"]
    end
    
    AuditSkill --> Report["Unified Audit Envelope<br/>audit-data.json"]
```
*Diagram 1: Natural language to code entity routing map bridging `/seo` invocation to orchestration skills and runtime scripts.*

Sources: [skills/seo/SKILL.md:16-30](), [scripts/fetch_page.py:1-15](), [scripts/render_page.py:1-25]()

## Command Categories Overview

The command suite is structured into three major categories designed for distinct optimization workflows:

| Category | Primary Commands | Core Focus |
|---|---|---|
| **Full Site Audit** | `/seo audit`, `/seo firecrawl` | Comprehensive multi-page crawling, parallel specialist delegation, and structured reporting [skills/seo/SKILL.md:36-61](). |
| **Individual Analysis** | `/seo page`, `/seo technical`, `/seo content`, `/seo schema`, `/seo images`, `/seo geo`, `/seo local`, `/seo sxo` | Deep single-url diagnostics across performance, E-E-A-T, schema validation, and AI readiness [skills/seo/SKILL.md:37-55](). |
| **Strategic Planning** | `/seo plan`, `/seo programmatic`, `/seo competitor-pages`, `/seo hreflang`, `/seo cluster`, `/seo drift`, `/seo sitemap`, `/seo flow` | Topic clustering, sitemap maintenance, automated scale planning, and regression tracking [skills/seo/SKILL.md:43-64](). |

Sources: [skills/seo/SKILL.md:32-67](), [docs/COMMANDS.md:31-100]()

---

## 3.1. Full Site Audit

The `/seo audit <url>` command triggers a full-site evaluation by spawning parallel subagents, enforcing crawl constraints (maximum 500 pages, robots.txt compliance), and synthesizing findings into a scored SEO Health Score (0-100) [skills/seo-audit/SKILL.md:15-40](). 

Key aspects covered in the child page include:
- **Parallel Subagent Execution**: Conditional spawning of specialist agents based on detected business type (SaaS, Local, Ecommerce, Publisher, Agency) [skills/seo-audit/SKILL.md:18-38]().
- **Findings Persistence**: Standardized output structure writing to `{domain}-audit/audit-data.json` and specialist markdown files [skills/seo-audit/SKILL.md:53-60]().
- **Enterprise PDF Generation**: Compiling audit envelopes into professional A4 reports via `scripts/google_report.py` [skills/seo-audit/SKILL.md:60]().

For detailed workflows, crawl configuration parameters, and structured JSON envelopes, see [Full Site Audit](#3.1).

Sources: [skills/seo-audit/SKILL.md:15-102](), [skills/seo/SKILL.md:70-98]()

---

## 3.2. Individual Analysis Commands

Individual analysis commands target specific technical, content, or visual dimensions of a single URL or focused page group. These commands leverage `scripts/render_page.py` for SPA-aware rendering and `scripts/fetch_page.py` for structured retrieval [scripts/fetch_page.py:1-15](), [scripts/render_page.py:1-20]().

Covered commands and scopes in the child page include:
- `/seo page`: Single-page summary of meta tags, headings, and on-page signals [docs/COMMANDS.md:67-84]().
- `/seo technical`: 9-category technical review (crawlability, indexability, security, Core Web Vitals) [docs/COMMANDS.md:86-105]().
- `/seo content`: E-E-A-T evaluation and content quality scoring [docs/COMMANDS.md:108-125]().
- `/seo schema`: Detection, validation against Google guidelines, and JSON-LD generation [docs/COMMANDS.md:145-160]().
- `/seo images`: Alt-text checks, sizing audits, format selection, and IPTC AI labeling [docs/COMMANDS.md:202-221]().
- `/seo geo`, `/seo local`, `/seo sxo`, and `/seo ecommerce`: Specialized vertical audits including Generative Engine Optimization and Google Shopping intelligence [skills/seo-ecommerce/SKILL.md:28-32]().

For parameter flags, output formats, and execution rules, see [Individual Analysis Commands](#3.2).

Sources: [docs/COMMANDS.md:67-237](), [skills/seo-ecommerce/SKILL.md:24-32]()

---

## 3.3. Strategic Planning Commands

Strategic planning commands establish long-term site architecture, semantic topic clusters, internationalization structures, and change-monitoring baselines.

Covered commands and subsystems in the child page include:
- `/seo plan`: Generates vertical-specific strategic roadmaps tailored to SaaS, ecommerce, or local business models [skills/seo/SKILL.md:46]().
- `/seo cluster`: SERP-based semantic keyword clustering and content architecture mapping [skills/seo/SKILL.md:54]().
- `/seo hreflang`: Internationalization and multi-region tag auditing [skills/seo/SKILL.md:51]().
- `/seo drift`: Baseline capture, historical comparison, and regression tracking (`drift baseline`, `drift compare`, `drift history`) [skills/seo/SKILL.md:56-58]().
- `/seo sitemap`, `/seo content-brief`, and `/seo flow`: Sitemap validation and evidence-led prompt frameworks [skills/seo/SKILL.md:38,43,64]().

For detailed schema strategies, cluster mapping, and drift comparison logic, see [Strategic Planning Commands](#3.3).

Sources: [skills/seo/SKILL.md:38-64](), [docs/COMMANDS.md:223-250]()

---

