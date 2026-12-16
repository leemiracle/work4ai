<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · page 4 Skills Reference · fetched 2026-11-19 -->

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [README.md](README.md)
- [VERSIONS.md](VERSIONS.md)
- [scripts/claude-web-descriptions.json](scripts/claude-web-descriptions.json)

</details>



This page provides a high-level hub for all marketing skills in the repository. Each skill is a markdown-based knowledge module located in `skills/` that equips AI agents with specialized expertise for specific marketing tasks [README.md:31-33]. Skills are organized into functional categories covering the complete customer lifecycle from awareness and discovery to retention, monetization, and growth.

For implementation details on what skills are and how they work, see [What is a Skill](#3.1). For the structural format of skill files, see [Skill File Format](#3.2). For information on how skills relate to each other, see [Skill Relationships](#3.4).

For deep-dive descriptions, browse the child pages below:
- **Catalog & Versions**: [Skills Overview (#4.1)]()
- **Conversion Optimization**: [Conversion Optimization Skills (#4.2)]()
- **Retention & Monetization**: [Retention & Monetization (#4.3)]()
- **Content & Copywriting**: [Content & Copywriting (#4.4)]()
- **SEO & Discovery**: [SEO & Discovery (#4.5)]()
- **Paid Advertising**: [Paid Advertising (#4.6)]()
- **Analytics & Measurement**: [Analytics, Tracking & Measurement (#4.7)]()
- **Growth & Strategy**: [Growth & Strategy (#4.8)]()
- **Sales & RevOps**: [Sales & Revenue Operations (#4.9)]()
- **Comprehensive Planning**: [Marketing Plan (#4.10)]()
- **Growth Teardowns**: [Reverse-Engineer Marketing (#4.11)]()

Sources: [.claude-plugin/marketplace.json:12-19](), [README.md:31-33]()

## Skills Directory Structure & Organization

All skills are stored as self-contained directories under the `skills/` directory. Each skill exposes a `SKILL.md` file and optional supporting assets, scripts, or references. The system architecture coordinates these modules around a central context file, `.agents/product-marketing.md`, which all drafting skills read first.

### Skill Ecosystem Diagram
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Root[""skills/""]
        CRO[""ConversionOptimization""]
        RET[""RetentionMonetization""]
        CON[""ContentCopywriting""]
        SEO[""SeoDiscovery""]
        ADS[""PaidAdvertising""]
        ANL[""AnalyticsMeasurement""]
        GRO[""GrowthStrategy""]
        SLS[""SalesRevOps""]
    end

    subgraph "CodeEntitySpace"
        PMC[""product-marketing""]
        SKL_CRO[""skills/cro/SKILL.md""]
        SKL_RET[""skills/churn-prevention/SKILL.md""]
        SKL_CON[""skills/copywriting/SKILL.md""]
        SKL_SEO[""skills/ai-seo/SKILL.md""]
        SKL_ADS[""skills/ads/SKILL.md""]
        SKL_ANL[""skills/analytics/SKILL.md""]
        SKL_GRO[""skills/marketing-loops/SKILL.md""]
        SKL_SLS[""skills/prospecting/SKILL.md""]
    end

    Root --> CRO
    Root --> RET
    Root --> CON
    Root --> SEO
    Root --> ADS
    Root --> ANL
    Root --> GRO
    Root --> SLS

    CRO --> PMC
    RET --> PMC
    CON --> PMC
    SEO --> PMC
    ADS --> PMC
    ANL --> PMC
    GRO --> PMC
    SLS --> PMC

    PMC -.-> SKL_CRO
    PMC -.-> SKL_RET
    PMC -.-> SKL_CON
    PMC -.-> SKL_SEO
    PMC -.-> SKL_ADS
    PMC -.-> SKL_ANL
    PMC -.-> SKL_GRO
    PMC -.-> SKL_SLS
```
Sources: [README.md:35-43](), [.claude-plugin/plugin.json:11-11]()

## Category Overview

The repository features 50+ skills spanning the full spectrum of marketing operations [README.md:1-5]. Below is a summary of the functional categories and their primary focus areas:

### Conversion Optimization (`cro`, `signup`, `onboarding`, `popups`, `paywalls`)
Covers landing page conversion friction, form optimization, registration flows, activation models, minimum path to value, and in-app upgrade paywalls. For details, see [Conversion Optimization Skills (#4.2)]().
Sources: [VERSIONS.md:23,40,42,43,55]()

### Retention & Monetization (`churn-prevention`, `pricing`, `offers`)
Strategies for reducing voluntary and involuntary churn, cancel flows, dunning playbooks, pricing models, packaging, and offer design using the Value Equation. For details, see [Retention & Monetization (#4.3)]().
Sources: [VERSIONS.md:13,39,44]()

### Content & Copywriting (`copywriting`, `copy-editing`, `emails`, `cold-email`, `social`, `lead-magnets`, `public-relations`, `sms`, `image`, `video`)
Content creation frameworks, AI-tells blacklists, lifecycle email sequences, cold outbound cadences, social algorithms, SMS compliance, and AI-generated image/video pipelines. For details, see [Content & Copywriting (#4.4)]().
Sources: [VERSIONS.md:8,15,21,22,26,29,32,48,57,58,59]()

### SEO & Discovery (`seo-audit`, `ai-seo`, `programmatic-seo`, `schema`, `competitors`, `content-strategy`, `site-architecture`, `aso`, `directory-submissions`)
Technical search audits, AI search / AEO optimization (WebMCP, Visibility Ladder), programmatic scaling, JSON-LD schema markup, competitor comparison pages, and app store optimization. For details, see [SEO & Discovery (#4.5)]().
Sources: [VERSIONS.md:9,11,18,19,46,53,54,56]()

### Paid Advertising (`ads`, `ad-creative`)
Multi-platform media buying strategy across Google, Meta, and LinkedIn, gross-margin payback economics, audit guardrails, ad-creative production modes, and unicorn scaler templates. For details, see [Paid Advertising (#4.6)]().
Sources: [VERSIONS.md:8,41]()

### Analytics, Tracking & Measurement (`analytics`, `conversion-tracking`, `attribution`, `ab-testing`)
GA4/GTM instrumentation, conversion event maps (`event-map.json`), server-side CAPI tracking, consent mode v2, attribution models, and anti-peeking A/B testing frameworks. For details, see [Analytics, Tracking & Measurement (#4.7)]().
Sources: [VERSIONS.md:7,10,12,20]()

### Growth & Strategy (`marketing-ideas`, `launch`, `free-tools`, `referrals`, `marketing-psychology`, `customer-research`, `community-marketing`, `co-marketing`, `competitor-profiling`, `influencer-marketing`, `events`, `marketing-loops`, `marketing-council`)
Tactic libraries, behavioral science principles, customer research (JTBD, VOC), marketing loops with idempotency files, and simulated board of advisors sessions. For details, see [Growth & Strategy (#4.8)]().
Sources: [VERSIONS.md:14,16,17,24,25,27,28,30,34,35,36,38,49]()

### Sales & Revenue Operations (`sales-enablement`, `revops`, `prospecting`)
Pitch decks, objection handling, lifecycle definitions, lead scoring and routing, and multi-motion B2B prospecting workflows. For details, see [Sales & Revenue Operations (#4.9)]().
Sources: [VERSIONS.md:47,51,52]()

### Marketing Plan (`marketing-plan`)
Orchestration skill for generating comprehensive 13-section, AARRR-structured marketing plans with funding-stage unlocks and budget frameworks. For details, see [Marketing Plan (#4.10)]().
Sources: [VERSIONS.md:37]()

### Reverse-Engineer Marketing (`reverse-engineer-marketing`)
Nine-stage growth teardown pipeline operating across multiple modes (`teardown`, `content`, `quick`, `funnel-hack`, `watch`) using zero-dependency CLI utilities like `scripts/teardown.mjs`. For details, see [Reverse-Engineer Marketing (#4.11)]().
Sources: [VERSIONS.md:50]()

## Skill Interdependencies & Execution Bridge

Skills do not operate in isolation; they form an interconnected dependency graph anchored by `product-marketing` and composed alongside the zero-dependency CLI tool suite in `tools/`.

### Interdependency & Tool Mapping Diagram
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PM[""ProductMarketingContext""]
        PLN[""MarketingPlan""]
        REV[""ReverseEngineerMarketing""]
    end

    subgraph "CodeEntitySpace"
        SKL_PM[""skills/product-marketing/SKILL.md""]
        SKL_PLN[""skills/marketing-plan/SKILL.md""]
        SKL_REV[""skills/reverse-engineer-marketing/SKILL.md""]
        CLI_TD[""scripts/teardown.mjs""]
        CLI_GA[""tools/clis/ga4.js""]
    end

    PM -.-> SKL_PM
    PLN -.-> SKL_PLN
    REV -.-> SKL_REV

    SKL_REV --> CLI_TD
    SKL_PLN --> CLI_GA
```
Sources: [README.md:35-38](), [VERSIONS.md:67]()

---

