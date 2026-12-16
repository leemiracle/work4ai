<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page SEO Audit · fetched 2026-11-19 -->

# SEO Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ads/references/meta-decision-system.md](skills/ads/references/meta-decision-system.md)
- [skills/content-strategy/SKILL.md](skills/content-strategy/SKILL.md)
- [skills/content-strategy/evals/evals.json](skills/content-strategy/evals/evals.json)
- [skills/content-strategy/references/content-distribution.md](skills/content-strategy/references/content-distribution.md)
- [skills/programmatic-seo/SKILL.md](skills/programmatic-seo/SKILL.md)
- [skills/programmatic-seo/references/playbooks.md](skills/programmatic-seo/references/playbooks.md)
- [skills/public-relations/references/podcast-guest-prep.md](skills/public-relations/references/podcast-guest-prep.md)
- [skills/seo-audit/SKILL.md](skills/seo-audit/SKILL.md)
- [skills/seo-audit/references/international-seo.md](skills/seo-audit/references/international-seo.md)
- [skills/seo-audit/references/rankings-push.md](skills/seo-audit/references/rankings-push.md)
- [skills/seo-audit/references/title-tags.md](skills/seo-audit/references/title-tags.md)

</details>



The SEO audit skill provides systematic guidance for identifying and resolving search engine optimization issues. It delivers a structured framework for auditing site crawlability, indexation, technical foundations, on-page optimization, content quality, and authority signals, while incorporating dedicated workflows for moving striking-distance keywords (`references/rankings-push.md`), optimizing titles (`references/title-tags.md`), and configuring international SEO (`references/international-seo.md`).

This page documents the `seo-audit` skill located at [skills/seo-audit/SKILL.md](). For AI-specific search optimization, see [4.5.2 AI SEO](). For building pages at scale, see [4.5.3 Programmatic SEO](). For structured data, see [4.5.4 Schema Markup]().

Sources: [skills/seo-audit/SKILL.md:1-11]()

---

## Skill Metadata and Trigger Patterns

The skill activates via natural language prompts related to technical SEO diagnostics, dropped traffic, or ranking concerns, parsing YAML frontmatter metadata upon invocation.

| Property | Value |
|----------|-------|
| **Skill Name** | `seo-audit` |
| **Version** | 2.2.2 |
| **File Location** | [skills/seo-audit/SKILL.md:1-6]() |
| **Primary Role** | Identify SEO issues and provide actionable recommendations |

**Natural Language Triggers**:
- "SEO audit", "technical SEO", "why am I not ranking" [skills/seo-audit/SKILL.md:3]()
- "SEO issues", "on-page SEO", "meta tags review" [skills/seo-audit/SKILL.md:3]()
- "SEO health check", "my traffic dropped", "lost rankings" [skills/seo-audit/SKILL.md:3]()
- "not showing up in Google", "Google update hit me" [skills/seo-audit/SKILL.md:3]()
- "page speed", "core web vitals", "crawl errors", "indexing issues" [skills/seo-audit/SKILL.md:3]()

Upon invocation, the skill checks for product marketing context files [skills/seo-audit/SKILL.md:14-15]() before querying site specifics.

Sources: [skills/seo-audit/SKILL.md:1-16]()

---

## Skill Invocation Flow

```mermaid
flowchart TD
    User["User_Query"] --> Agent["AI_Agent"]
    Agent --> ContextCheck{"Check_Product_Marketing_Context"}
    ContextCheck -->|Exists| LoadContext["Read_.agents/product-marketing.md"]
    ContextCheck -->|Missing| AskQuestions["Gather_Site_Context"]
    LoadContext --> LoadSkill["Load_SKILL.md"]
    AskQuestions --> LoadSkill
    LoadSkill --> Framework["Apply_Audit_Framework"]
    Framework --> CheckSchema{"Schema_Audit_Required"}
    SchemaWarning["Apply_Browser_Or_Rich_Results_Tool"] --> GenerateReport
    CheckSchema -->|Yes| SchemaWarning
    CheckSchema -->|No| GenerateReport["Generate_Executive_Summary_And_Plan"]
    GenerateReport --> RefTools["Query_CLI_Tools"]

    subgraph Code_Entities
        LoadSkill -.-> SKILL["skills/seo-audit/SKILL.md"]
        RefTools -.-> GSC["google-search-console.js"]
        RefTools -.-> Ahrefs["ahrefs.js"]
    end
```
*Diagram: Natural Language Space to Code Entity Space Mapping for SEO Audit Invocation*

The skill follows a context-aware invocation pattern. If `.agents/product-marketing.md` exists, it loads context first [skills/seo-audit/SKILL.md:14-15]() to minimize redundant questioning. 

Sources: [skills/seo-audit/SKILL.md:12-35]()

---

## Audit Framework and Priority Order

The skill uses a five-tier priority framework for organizing audit findings. Each tier represents a foundational dependency.

```mermaid
graph TB
    Priority1["Priority_1_Crawlability_Indexation"]
    Priority2["Priority_2_Technical_Foundations"]
    Priority3["Priority_3_On_Page_Optimization"]
    Priority4["Priority_4_Content_Quality"]
    Priority5["Priority_5_Authority_Links"]

    Priority1 --> Priority2
    Priority2 --> Priority3
    Priority3 --> Priority4
    Priority4 --> Priority5

    subgraph Code_Modules
        Priority3 -.-> TitleRef["skills/seo-audit/references/title-tags.md"]
        Priority1 -.-> PushRef["skills/seo-audit/references/rankings-push.md"]
    end
```
*Diagram: Priority Hierarchy Mapped to Reference Modules*

### Priority Order Breakdown
1. **Crawlability & Indexation** (can Google find and index it?) [skills/seo-audit/SKILL.md:53-54]()
2. **Technical Foundations** (is the site fast and functional?) [skills/seo-audit/SKILL.md:55]()
3. **On-Page Optimization** (is content optimized?) [skills/seo-audit/SKILL.md:56]()
4. **Content Quality** (does it deserve to rank?) [skills/seo-audit/SKILL.md:57]()
5. **Authority & Links** (does it have credibility?) [skills/seo-audit/SKILL.md:58]()

Sources: [skills/seo-audit/SKILL.md:53-60]()

---

## Technical SEO Audit Components

### Crawlability and Indexation
- **Robots.txt**: Unintentional blocks verification, sitemap references [skills/seo-audit/SKILL.md:68-72]()
- **XML Sitemap**: Accessibility, Search Console submission, canonical indexable URLs only [skills/seo-audit/SKILL.md:73-78]()
- **Site Architecture**: Important pages within 3 clicks of homepage, logical hierarchy, zero orphan pages [skills/seo-audit/SKILL.md:80-84]()
- **Indexation & Canonicals**: Self-referencing canonicals, HTTP to HTTPS consistency, trailing slash consistency [skills/seo-audit/SKILL.md:92-111]()

### Core Web Vitals & Speed
- **LCP**: < 2.5s [skills/seo-audit/SKILL.md:116]()
- **INP**: < 200ms [skills/seo-audit/SKILL.md:117]()
- **CLS**: < 0.1 [skills/seo-audit/SKILL.md:118]()

Sources: [skills/seo-audit/SKILL.md:64-134]()

---

## International SEO & Localization

Detailed implementation rules and evidence are documented in [skills/seo-audit/references/international-seo.md]().

### Hreflang Configuration
- **Placement Methods**: HTML `<link>` in `<head>`, HTTP `Link` headers, or XML sitemap `<xhtml:link>` [skills/seo-audit/SKILL.md:168]()
- **Reciprocal Requirement**: If page A points to B, B must point back to A [skills/seo-audit/references/international-seo.md:18-20]()
- **Self-Referencing**: Every page must include itself in its own hreflang set [skills/seo-audit/SKILL.md:171]()
- **Language & Region Codes**: ISO 639-1 language + ISO 3166-1 Alpha 2 region (e.g., `en-GB`, never `en-UK`) [skills/seo-audit/SKILL.md:173]()

Sources: [skills/seo-audit/SKILL.md:162-177](), [skills/seo-audit/references/international-seo.md:1-65]()

---

## On-Page SEO & Title Tags

On-page optimization guidelines are detailed in [skills/seo-audit/references/title-tags.md]().

### Title Tag Structure
```text
[Primary query] + [what makes this result worth clicking] + [brand, if it helps]
```
- **Query First**: Place primary keywords in the first few words [skills/seo-audit/references/title-tags.md:20]()
- **Length**: ~50–60 characters (optimized for pixel width truncation) [skills/seo-audit/references/title-tags.md:23]()
- **Uniqueness**: Every title must be unique across the domain [skills/seo-audit/references/title-tags.md:47]()

Sources: [skills/seo-audit/references/title-tags.md:1-89]()

---

## Rankings Push & Shipping New Pages

The rankings push workflow ([skills/seo-audit/references/rankings-push.md]()) addresses queries already ranking in positions 8–20 ("striking distance").

### Striking-Distance & Gap Analysis
- Pull query + page pairs for trailing 28 days from Search Console [skills/seo-audit/references/rankings-push.md:7]()
- Benchmark against top-three ranking competitors for intent match, missing sections, freshness, format, and backlink authority [skills/seo-audit/references/rankings-push.md:19-28]()
- Ship new pages with complete internal linking, H1 alignment, self-referencing canonicals, and XML sitemap inclusion [skills/seo-audit/references/rankings-push.md:46-56]()

Sources: [skills/seo-audit/references/rankings-push.md:1-62]()

---

## Schema Markup Detection Limitation

```mermaid
graph TD
    Fetch["web_fetch_or_curl"] --> Limitation["Cannot_Detect_JS_Injected_Schema"]
    Limitation --> CMS["CMS_Plugins_Inject_JSON_LD_Client_Side"]
    CMS --> SolutionBrowser["Method_1_Browser_querySelectorAll"]
    CMS --> SolutionRich["Method_2_Rich_Results_Test"]
    CMS --> SolutionSF["Method_3_Screaming_Frog"]

    subgraph Code_Files
        SolutionBrowser -.-> SkillFile["skills/seo-audit/SKILL.md"]
    end
```
*Diagram: Schema Markup Detection Constraints and Code Verification Methods*

`web_fetch` and `curl` cannot reliably detect structured data because many CMS plugins inject JSON-LD via client-side JavaScript [skills/seo-audit/SKILL.md:40-44](). Always verify using browser tools or the Rich Results Test [skills/seo-audit/SKILL.md:45-49]().

Sources: [skills/seo-audit/SKILL.md:38-51]()

---

## Related Skills

- **ai-seo**: [4.5.2 AI SEO]()
- **programmatic-seo**: [4.5.3 Programmatic SEO]()
- **schema**: [4.5.4 Schema Markup]()
- **content-strategy**: [4.5.5 Content Strategy]()

Sources: [skills/seo-audit/SKILL.md:3-4]()

---

