<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Programmatic SEO & Site Architecture · fetched 2026-11-19 -->

# Programmatic SEO & Site Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ads/references/meta-decision-system.md](skills/ads/references/meta-decision-system.md)
- [skills/content-strategy/SKILL.md](skills/content-strategy/SKILL.md)
- [skills/content-strategy/evals/evals.json](skills/content-strategy/evals/evals.json)
- [skills/content-strategy/references/content-distribution.md](skills/content-strategy/references/content-distribution.md)
- [skills/launch/references/site-launch-qa.md](skills/launch/references/site-launch-qa.md)
- [skills/programmatic-seo/SKILL.md](skills/programmatic-seo/SKILL.md)
- [skills/programmatic-seo/evals/evals.json](skills/programmatic-seo/evals/evals.json)
- [skills/programmatic-seo/references/implementation-platforms.md](skills/programmatic-seo/references/implementation-platforms.md)
- [skills/programmatic-seo/references/playbooks.md](skills/programmatic-seo/references/playbooks.md)
- [skills/public-relations/references/podcast-guest-prep.md](skills/public-relations/references/podcast-guest-prep.md)
- [skills/seo-audit/SKILL.md](skills/seo-audit/SKILL.md)
- [skills/seo-audit/references/international-seo.md](skills/seo-audit/references/international-seo.md)
- [skills/seo-audit/references/rankings-push.md](skills/seo-audit/references/rankings-push.md)
- [skills/seo-audit/references/title-tags.md](skills/seo-audit/references/title-tags.md)
- [skills/site-architecture/SKILL.md](skills/site-architecture/SKILL.md)
- [skills/site-architecture/evals/evals.json](skills/site-architecture/evals/evals.json)
- [skills/site-architecture/references/platforms-and-migration.md](skills/site-architecture/references/platforms-and-migration.md)
- [tools/integrations/ploy.md](tools/integrations/ploy.md)

</details>



## Purpose and Scope

This page documents the intersection of two core optimization skills in the repository: `programmatic-seo` and `site-architecture`. The `programmatic-seo` skill provides guidance for generating SEO-driven pages at scale using templates and data sources while avoiding thin-content penalties [skills/programmatic-seo/SKILL.md:1-10](). The `site-architecture` skill governs website hierarchy, navigation structures, URL design, and platform migrations [skills/site-architecture/SKILL.md:1-12](). 

For related technical foundations, see [SEO Audit](4.5.1) and [Schema Markup](4.5.4).

Sources: `[skills/programmatic-seo/SKILL.md:1-10]()`, `[skills/site-architecture/SKILL.md:1-12]()`

---

## Programmatic SEO: Core Principles and Playbooks

Programmatic SEO (pSEO) relies on structured data and templates to capture long-tail search traffic. The skill enforces core principles: unique value per page, defensible proprietary data, clean subfolder URL structures, genuine intent match, and strict penalty avoidance [skills/programmatic-seo/SKILL.md:36-67]().

### The 12 Playbooks
The framework categorizes scaled pages into 12 specific patterns documented in `skills/programmatic-seo/references/playbooks.md`:

| Playbook | Pattern | Example |
|----------|---------|---------|
| **Templates** | `[Type] template` | "resume template" [skills/programmatic-seo/SKILL.md:72-74]() |
| **Curation** | `best [category]` | "best website builders" [skills/programmatic-seo/SKILL.md:75-75]() |
| **Conversions** | `[X] to [Y]` | "$10 USD to GBP" [skills/programmatic-seo/SKILL.md:76-76]() |
| **Comparisons** | `[X] vs [Y]` | "webflow vs wordpress" [skills/programmatic-seo/SKILL.md:77-77]() |
| **Examples** | `[type] examples` | "landing page examples" [skills/programmatic-seo/SKILL.md:78-78]() |
| **Locations** | `[service] in [location]` | "dentists in austin" [skills/programmatic-seo/SKILL.md:79-79]() |
| **Personas** | `[product] for [audience]` | "crm for real estate" [skills/programmatic-seo/SKILL.md:80-80]() |
| **Integrations** | `[product A] [product B] integration` | "slack asana integration" [skills/programmatic-seo/SKILL.md:81-81]() |
| **Glossary** | `what is [term]` | "what is pSEO" [skills/programmatic-seo/SKILL.md:82-82]() |
| **Translations** | Multilingual variants | Localized content [skills/programmatic-seo/SKILL.md:83-83]() |
| **Directory** | `[category] tools` | "ai copywriting tools" [skills/programmatic-seo/SKILL.md:84-84]() |
| **Profiles** | `[entity name]` | "stripe ceo" [skills/programmatic-seo/SKILL.md:85-85]() |

Sources: `[skills/programmatic-seo/SKILL.md:36-87]`, `[skills/programmatic-seo/references/playbooks.md:1-20]`

---

### Natural Language Space to Code Entity Space: pSEO Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["'Generate 1000 city dentist pages'"]
        NL2['"Compare all our 15 competitors"']
    end

    subgraph "CodeEntitySpace:skills/programmatic-seo/"
        SKILL["SKILL.md<br/>(Core Logic & Frontmatter)"]
        PLAYBOOKS["references/playbooks.md<br/>(12 Playbook Patterns)"]
        PLATFORMS["references/implementation-platforms.md<br/>(Hosting & CMS Choice)"]
    end

    subgraph "RelatedSkills"
        SEO["seo-audit<br/>(Crawlability & Indexation)"]
        SCHEMA["schema-markup<br/>(JSON-LD Structured Data)"]
    end

    NL1 --> SKILL
    NL2 --> SKILL
    SKILL --> PLAYBOOKS
    SKILL --> PLATFORMS
    SKILL -.->|"Validate Indexing"| SEO
    SKILL -.->|"Inject Structured Data"| SCHEMA
```
Title: "Programmatic SEO Entity Mapping"

Sources: `[skills/programmatic-seo/SKILL.md:1-10]`, `[skills/programmatic-seo/references/playbooks.md:1-20]`

---

## Site Architecture & Hierarchy Design

Information architecture governs how pages are structured, nested, and linked. The `site-architecture` skill establishes structural patterns based on site types (`skills/site-architecture/SKILL.md`).

### Site Types and Hierarchies

| Site Type | Typical Depth | Key Sections | URL Pattern |
|-----------|--------------|--------------|-------------|
| **SaaS marketing** | 2-3 levels | Home, Features, Pricing, Blog, Docs | `/features/name`, `/blog/slug` [skills/site-architecture/SKILL.md:49-49]() |
| **Content/blog** | 2-3 levels | Home, Blog, Categories, About | `/blog/slug`, `/category/slug` [skills/site-architecture/SKILL.md:50-50]() |
| **E-commerce** | 3-4 levels | Home, Categories, Products, Cart | `/category/subcategory/product` [skills/site-architecture/SKILL.md:51-51]() |
| **Documentation** | 3-4 levels | Home, Guides, API Reference | `/docs/section/page` [skills/site-architecture/SKILL.md:52-52]() |

### Hierarchy Principles
- **The 3-Click Rule**: Important pages should be reachable within 3 clicks from the homepage [skills/site-architecture/SKILL.md:63-64]().
- **Flat vs Deep**: Balance crawl depth with user findability. Go as flat as possible while keeping navigation clean [skills/site-architecture/SKILL.md:66-74]().
- **ASCII Tree Representation**:
```
Homepage (/)
├── Features (/features)
│   ├── Analytics (/features/analytics)
│   └── Integrations (/features/integrations)
├── Pricing (/pricing)
└── Blog (/blog)
    └── [Category: SEO] (/blog/category/seo)
```
[skills/site-architecture/SKILL.md:89-98]()

Sources: `[skills/site-architecture/SKILL.md:45-108]`

---

### Natural Language Space to Code Entity Space: Site Architecture Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ArchReq["'Restructure our SaaS navigation and URLs'"]
        MigrateReq["'Migrate our WordPress blog to a subpath'"]
    end

    subgraph "CodeEntitySpace:skills/site-architecture/"
        ArchSkill["SKILL.md<br/>(Information Architecture)"]
        Templates["references/site-type-templates.md<br/>(Hierarchy Schemas)"]
        Migration["references/platforms-and-migration.md<br/>(Migration Playbooks)"]
    end

    subgraph "ExternalTools"
        PloyTool["tools/integrations/ploy.md<br/>(Edge Routing & PloyDB)"]
    end

    ArchReq --> ArchSkill
    MigrateReq --> ArchSkill
    ArchSkill --> Templates
    ArchSkill --> Migration
    Migration -.->|"Edge Proxy Rules"| PloyTool
```
Title: "Site Architecture Entity Mapping"

Sources: `[skills/site-architecture/SKILL.md:1-10]`, `[tools/integrations/ploy.md:22-26]`

---

## Implementation Platforms & Platform Migration

Building programmatic pages at scale and managing platform migrations requires robust execution infrastructure. 

### Implementation Platform Criteria
When selecting a build platform for programmatic SEO (e.g., Next.js, Astro, Webflow, Ploy), ensure it supports:
1. High page-count handling (thousands of static or ISR pages) [skills/programmatic-seo/SKILL.md:164]()
2. Fast data refreshing without full site rebuilds (e.g., database-backed rendering) [tools/integrations/ploy.md:24]()
3. Server-side rendering (SSR) or Static Site Generation (SSG) with correct HTTP status codes [skills/programmatic-seo/SKILL.md:164]()
4. Granular indexation control per page (robots meta tags, sitemap separation) [skills/programmatic-seo/SKILL.md:164]()

### Verified Partner: Ploy Integration
For edge-hosted programmatic pages and CMS migrations, tools like Ploy provide specialized edge routing and database backing (`tools/integrations/ploy.md`).
- **PloyDB**: Spreadsheet-style database holding up to 97 columns per table, updating programmatic pages within a minute without full republishing [tools/integrations/ploy.md:24]().
- **Routing Rules**: Edge routing sits in front of existing domains, allowing teams to route subpaths (e.g., `/experience`) to Ploy while preserving the main site origin [tools/integrations/ploy.md:26]().

Sources: `[skills/programmatic-seo/SKILL.md:164]`, `[tools/integrations/ploy.md:22-26]`

---

## Quality Assurance & Indexation Strategy

Both pSEO deployments and site architecture restructurings require strict pre-launch verification.

### Pre-Launch Checklist
- [ ] **Content Uniqueness**: programmatic pages contain distinct data-driven sections, not mere variable swaps [skills/programmatic-seo/SKILL.md:173-176]().
- [ ] **Internal Linking**: Hub-and-spoke models established with breadcrumbs and sitemaps [skills/programmatic-seo/SKILL.md:143-154]().
- [ ] **Redirect Maps**: Old URL structures mapped to new destinations with 301 redirects during migrations [skills/launch/references/site-launch-qa.md:28]().
- [ ] **Indexation Verification**: XML sitemaps updated, canonical tags validated, and staging `noindex` tags removed before production launch [skills/launch/references/site-launch-qa.md:24-27]().

Sources: `[skills/programmatic-seo/SKILL.md:168-192]`, `[skills/launch/references/site-launch-qa.md:24-38]`

---

