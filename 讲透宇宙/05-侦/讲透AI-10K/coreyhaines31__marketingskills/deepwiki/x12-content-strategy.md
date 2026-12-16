<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Content Strategy · fetched 2026-11-19 -->

# Content Strategy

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



The `content-strategy` skill provides a systematic framework for planning content that drives traffic, builds authority, and generates leads through searchable or shareable content formats. It orchestrates content ideation from multiple sources (keyword data, customer research, competitor analysis), applies prioritization scoring, and outputs structured content plans with topic clusters and buyer journey mapping.

**Scope boundaries:**
- For writing individual content pieces after strategy is defined, see [Copywriting & Copy Editing](#4.4.1)
- For technical SEO optimization of content pages, see [SEO Audit](#4.5.1)
- For AI search engine optimization, see [AI SEO (AEO/GEO)](#4.5.2)
- For scaled content generation from templates, see [Programmatic SEO & Site Architecture](#4.5.3)
- For email-based content campaigns, see [Cold Email](#4.4.3)
- For social media content, see [SMS Marketing](#4.4.5)

---

## Skill Activation

The skill is triggered by natural language queries matching patterns defined in the skill metadata [skills/content-strategy/SKILL.md:2-3]():

| Trigger Pattern | Example Query |
|----------------|---------------|
| `content strategy` | "Help me build a content strategy" |
| `what should I write about` | "What topics should I cover?" |
| `topic clusters` | "How do I organize topics into clusters?" |
| `content planning` | "Create a content plan for Q2" |
| `editorial calendar` | "I need an editorial calendar for my blog" |

Before execution, the skill checks for `.agents/product-marketing.md` (or the legacy `.agents/product-marketing-context.md`) [skills/content-strategy/SKILL.md:14-15]() to ingest existing business context.

**Sources:** [skills/content-strategy/SKILL.md:1-15]()

---

## Core Framework: Searchable vs Shareable

The skill implements a binary classification system for all content production [skills/content-strategy/SKILL.md:42-49]():

```mermaid
graph TB
    ["Content Piece"] --> Decision{"Searchable, Shareable,<br/>or Both?"}
    
    Decision -->|Priority 1| ["Searchable Content<br/>Captures existing demand"]
    Decision -->|Priority 2| ["Shareable Content<br/>Creates demand"]
    Decision -->|Best of both| Both["Both<br/>Hybrid approach"]
    
    ["Searchable Content<br/>Captures existing demand"] --> SearchOptimization["Optimization [skills/content-strategy/SKILL.md:50-60]:<br/>- Target specific keyword<br/>- Match search intent<br/>- Keywords in title/H1/URL<br/>- Comprehensive coverage<br/>- AI/LLM discovery"]
    
    ["Shareable Content<br/>Creates demand"] --> ShareOptimization["Optimization [skills/content-strategy/SKILL.md:61-69]:<br/>- Novel insight or data<br/>- Challenge conventional wisdom<br/>- Emotional storytelling<br/>- Share-worthy insights<br/>- Trend connection"]
    
    Both --> SearchOptimization
    Both --> ShareOptimization
```

### Searchable Content Characteristics
Defined in [skills/content-strategy/SKILL.md:50-60](), this content is optimized for people actively looking for answers. It requires matching search intent exactly and structuring content for both humans and AI/LLM discovery.

### Shareable Content Characteristics
Defined in [skills/content-strategy/SKILL.md:61-69](), this content spreads ideas. It leads with novel insights, original data (product or public data analysis), or counterintuitive takes that challenge conventional wisdom.

**Sources:** [skills/content-strategy/SKILL.md:42-70]()

---

## Content Types and Infrastructure

The skill categorizes content into searchable and shareable types, while also providing guidance on the underlying infrastructure (CMS) required to manage them.

### Searchable Content Types
| Type | Formula / Structure | Implementation |
|------|--------------------|----------------|
| **Use-Case Content** | `[persona] + [use-case]` | Targets long-tail keywords (e.g., "Project management for designers") [skills/content-strategy/SKILL.md:84-88]() |
| **Hub and Spoke** | Hub (Overview) -> Spokes (Subtopics) | Strategic interlinking; usually lives under `/blog` unless depth requires custom URL paths [skills/content-strategy/SKILL.md:90-100]() |
| **Template Libraries** | High-intent keywords + Product | Targets searches like "marketing plan template" to drive product adoption [skills/content-strategy/SKILL.md:102-106]() |

### Shareable Content Types
Defined in [skills/content-strategy/SKILL.md:108-129]():
- **Thought Leadership:** Articulating concepts everyone feels but hasn't named.
- **Data-Driven Content:** Original research or product data analysis.
- **Expert Roundups:** 15-30 experts answering one specific question for built-in distribution.
- **Case Studies:** Structure: Challenge → Solution → Results → Key learnings [skills/content-strategy/SKILL.md:124-125]().
- **Meta Content:** Behind-the-scenes transparency (e.g., "How we got our first $5k MRR").

### Link-Earning Formats
The skill also identifies specific content formats that are effective for earning backlinks, based on observed data [skills/content-strategy/SKILL.md:130-143]().

| Format | Backlinks vs. page share |
|---|---|
| Statistics / data roundups | **4.25x** |
| Glossary / definition pages | 1.47x |
| Interactive tools / calculators | 1.38x |
| How-to / tutorials | 1.36x |
| Original research / reports | 0.80x |
| Ultimate guides | 0.77x |
| Thought leadership | 0.74x |
| Templates / frameworks | 0.68x |

### Content Infrastructure (Headless CMS)
For modern marketing stacks, the skill references a `headless-cms.md` guide [skills/content-strategy/references/headless-cms.md:1-4]() to help teams choose and model content.

```mermaid
graph LR
    subgraph "Natural Language Space"
        ["Content Strategy Request"]
        ["'How should I model my blog?'"]
    end

    subgraph "Code & Config Space"
        CMS_Ref["headless-cms.md [skills/content-strategy/references/headless-cms.md]"]
        Sanity_Tool["sanity.md [tools/integrations/sanity.md]"]
        Contentful_Tool["contentful.md [tools/integrations/contentful.md]"]
        Strapi_Tool["strapi.md [tools/integrations/strapi.md]"]
    end

    ["Content Strategy Request"] --> CMS_Ref
    ["'How should I model my blog?'"] --> CMS_Ref
    CMS_Ref -->|Platform Specifics| Sanity_Tool
    CMS_Ref -->|Platform Specifics| Contentful_Tool
    CMS_Ref -->|Platform Specifics| Strapi_Tool
```

**Sources:** [skills/content-strategy/SKILL.md:72-143](), [skills/content-strategy/references/headless-cms.md:1-120](), [tools/integrations/sanity.md:1-10](), [tools/integrations/contentful.md:1-10](), [tools/integrations/strapi.md:1-10]()

---

## Content Pillars and Buyer Journey

The skill implements a pillar-based architecture for content organization and maps topics to the buyer's journey [skills/content-strategy/SKILL.md:145-183]().

### Pillar Structure
Content pillars are 3-5 core topics the brand "owns" [skills/content-strategy/SKILL.md:147](). 

```mermaid
graph TB
    subgraph "Pillar Topic (Hub) [skills/content-strategy/SKILL.md:161]"
        Hub["Main Pillar Page"]
    end
    
    subgraph "Subtopic Cluster 1"
        SC1A["Article A"]
        SC1B["Article B"]
    end
    
    Hub --> SC1A
    Hub --> SC1B
    SC1A -.->|Internal Link| SC1B
```

### Keyword Research by Buyer Stage
The skill maps specific keyword modifiers to stages [skills/content-strategy/SKILL.md:186-221]():

| Stage | Modifiers | Example |
|-------|-----------|---------|
| **Awareness** | `what is`, `how to`, `guide to` | "What is Agile Project Management" [skills/content-strategy/SKILL.md:191-197]() |
| **Consideration** | `best`, `top`, `vs`, `alternatives` | "Asana vs Trello vs Monday" [skills/content-strategy/SKILL.md:198-205]() |
| **Decision** | `pricing`, `reviews`, `demo` | "Project Management Tool Pricing" [skills/content-strategy/SKILL.md:206-213]() |
| **Implementation**| `templates`, `tutorial`, `setup` | "Project Template Library" [skills/content-strategy/SKILL.md:214-221]() |

**Sources:** [skills/content-strategy/SKILL.md:145-221]()

---

## Prioritization Framework

The skill applies a weighted scoring system to filter content ideas [skills/content-strategy/SKILL.md:283-316]():

| Factor | Weight | Description |
|--------|--------|-------------|
| **Customer Impact** | 40% | Frequency in research, pain point intensity, LTV potential. |
| **Content-Market Fit**| 30% | Alignment with product solutions and unique insights. |
| **Search Potential** | 20% | Volume, difficulty, and long-tail opportunities. |
| **Resource Req.** | 10% | Expertise availability and required assets. |

**Scoring Calculation [skills/content-strategy/SKILL.md:310-316]():**
`Total = (Impact * 0.4) + (Fit * 0.3) + (Search * 0.2) + (Resources * 0.1)`

**Sources:** [skills/content-strategy/SKILL.md:283-316]()

---

## Content Distribution

The `content-strategy` skill emphasizes that content creation is only half the battle; effective distribution is crucial. It introduces the "Create Once, Distribute Twice" principle and the ORB (Owned, Rented, Borrowed) framework for channel strategy.

### Create Once, Distribute Twice
This principle advocates for designing content to be easily repurposed across multiple channels [skills/content-strategy/references/content-distribution.md:7-16](). The flagship piece is the master, and every channel gets a derived cut.

### The ORB Framework
The ORB framework categorizes distribution channels by control and funnel role [skills/content-strategy/references/content-distribution.md:20-28]():

| Layer | Channels | Funnel Role | Control |
|---|---|---|---|
| **Borrowed** | Podcasts, guest posts, partnerships, PR | Discovery / breakthrough | Nothing—it's a loan |
| **Rented** | Social platforms, ad networks, marketplaces | Engagement / reach | The content, not the audience or algorithm |
| **Owned** | Email list, blog, community, app | Conversion / retention | Everything—the durable asset |

The strategic goal is to use borrowed and rented channels to funnel users into owned channels, which are durable assets [skills/content-strategy/references/content-distribution.md:29-30]().

### Platform Half-Lives
Content decay rates vary significantly by channel, influencing distribution strategy [skills/content-strategy/references/content-distribution.md:42-53]():

| Channel | Rough Half-Life | Implication |
|---|---|---|
| Twitter/X post | Minutes–hours | Post often; repost; thread for reach |
| Instagram / Facebook | ~a day | Frequent cadence; stories are ephemeral by design |
| LinkedIn post | ~a day, longer for strong performers | Fewer, higher-effort posts |
| TikTok / Reels / Shorts | Days–weeks | Evergreen hooks can re-surface long after posting |
| YouTube video | Months–years | Search-driven; compounds like a blog post |
| Blog post / SEO | Years | The long tail; the compounding asset |
| Email | Sent once, but archived / repurposable | One-shot attention; harvest into other formats |

### Content Distribution Flywheel
Distribution is viewed as a continuous loop: Create -> Atomize -> Distribute -> Engage -> Feed back [skills/content-strategy/references/content-distribution.md:57-66]().

**Sources:** [skills/content-strategy/references/content-distribution.md:1-83]()

---

## Integration and Implementation

The `content-strategy` skill acts as a high-level orchestrator for other marketing skills and technical integrations.

### Data Flow to CMS Tools
When a strategy moves to execution, it interfaces with CMS-specific integrations for content modeling and document management.

```mermaid
graph TD
    subgraph "Skill Layer"
        CS["content-strategy [skills/content-strategy/SKILL.md]"]
        CS_Ref["headless-cms.md [skills/content-strategy/references/headless-cms.md]"]
    end

    subgraph "Tool Layer (Code Entities)"
        Sanity["sanity.md [tools/integrations/sanity.md]"]
        Strapi["strapi.md [tools/integrations/strapi.md]"]
        Contentful["contentful.md [tools/integrations/contentful.md]"]
    end

    subgraph "API Operations (Functions/Methods)"
        GROQ["GROQ Query [tools/integrations/sanity.md:23-35]"]
        Mutate["Mutations API [tools/integrations/sanity.md:43-60]"]
        StrapiDoc["Document Service [tools/integrations/strapi.md:143]"]
        CMA["Management API [tools/integrations/contentful.md:23-25]"]
    end

    CS --> CS_Ref
    CS_Ref --> Sanity
    CS_Ref --> Strapi
    CS_Ref --> Contentful

    Sanity --> GROQ
    Sanity --> Mutate
    Strapi --> StrapiDoc
    Contentful --> CMA
```

### Skill Interdependencies
Defined in [skills/content-strategy/SKILL.md:351-359]():
- **Downstream Writing:** Defer to `copywriting` for individual pieces.
- **SEO Optimization:** Defer to `seo-audit` for technical checks [skills/seo-audit/SKILL.md:60-62]() or `ai-seo` for LLM discovery.
- **Scale:** Defer to `programmatic-seo` for template-based generation [skills/programmatic-seo/SKILL.md:8-10]().
- **Distribution:** Defer to `email-sequence` or `social-content`.

**Sources:** [skills/content-strategy/SKILL.md:351-359](), [skills/programmatic-seo/SKILL.md:8-10](), [skills/seo-audit/SKILL.md:60-62](), [tools/integrations/sanity.md:23-60](), [tools/integrations/strapi.md:140-143](), [tools/integrations/contentful.md:23-25]()

---

