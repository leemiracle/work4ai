<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Paid Ads Strategy · fetched 2026-11-19 -->

# Paid Ads Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/ab-testing/evals/evals.json](skills/ab-testing/evals/evals.json)
- [skills/ad-creative/references/creative-roadmap.md](skills/ad-creative/references/creative-roadmap.md)
- [skills/ad-creative/references/hook-system.md](skills/ad-creative/references/hook-system.md)
- [skills/ads/SKILL.md](skills/ads/SKILL.md)
- [skills/ads/evals/evals.json](skills/ads/evals/evals.json)
- [skills/ads/references/audit-guardrails.md](skills/ads/references/audit-guardrails.md)
- [skills/ads/references/b2b-paid-playbook.md](skills/ads/references/b2b-paid-playbook.md)
- [skills/ads/references/google-ads-audit-checklist.md](skills/ads/references/google-ads-audit-checklist.md)
- [skills/ads/references/google-search-playbook.md](skills/ads/references/google-search-playbook.md)
- [skills/ads/references/linkedin-b2b-playbook.md](skills/ads/references/linkedin-b2b-playbook.md)
- [skills/ads/references/meta-andromeda-playbook.md](skills/ads/references/meta-andromeda-playbook.md)
- [skills/ads/references/operating-check.md](skills/ads/references/operating-check.md)
- [skills/ads/references/payback-period.md](skills/ads/references/payback-period.md)
- [skills/ads/references/rsa-output-spec.md](skills/ads/references/rsa-output-spec.md)
- [skills/ai-seo/references/agent-defaults.md](skills/ai-seo/references/agent-defaults.md)

</details>



## Purpose and Scope

This document covers the `ads` skill ([skills/ads/SKILL.md:1-75]()), which provides campaign strategy, audience targeting, budget allocation, and optimization frameworks for paid advertising platforms (Google Ads, Meta, LinkedIn, TikTok, Twitter/X).

The skill distinguishes itself from **Ad Creative** (bulk generation of assets) and **CRO** (landing page optimization). It serves as the operational layer for performance marketing, using a "reference routing" pattern to load specific playbooks based on user intent (e.g., B2B, LinkedIn, or Google Search specific rules).

**Sources:** [skills/ads/SKILL.md:1-10](), [skills/ads/SKILL.md:43-56]()

---

## Platform Selection Framework

The skill provides a decision matrix for platform selection based on product type, audience intent, and campaign objectives.

### Platform Capabilities Matrix

| Platform | Best For | Use When |
|----------|----------|----------|
| **Google Ads** | High-intent search traffic | People actively search for your solution [skills/ads/SKILL.md:70]() |
| **Meta** | Demand generation, visual products | Creating demand, strong creative assets [skills/ads/SKILL.md:71]() |
| **LinkedIn** | B2B, decision-makers | Job title/company targeting matters, higher price points [skills/ads/SKILL.md:72]() |
| **Twitter/X** | Tech audiences, thought leadership | Audience is active on X, timely content [skills/ads/SKILL.md:73]() |
| **TikTok** | Younger demographics, viral creative | Audience skews 18-34, video capacity [skills/ads/SKILL.md:74]() |

**Sources:** [skills/ads/SKILL.md:66-75]()

### Platform Selection Decision Tree

```mermaid
graph TB
    Start["Platform Selection"]

    Intent{"High active<br/>search intent?"}
    Visual{"Strong visual<br/>product?"}
    B2B{"B2B with job<br/>title targeting?"}
    Young{"Target age<br/>18-34?"}
    Tech{"Tech/developer<br/>audience?"}

    Google["Google Ads<br/>(Search + Performance Max)"]
    Meta["Meta Ads<br/>(Facebook/Instagram)"]
    LinkedIn["LinkedIn Ads<br/>(Sponsored Content)"]
    TikTok["TikTok Ads<br/>(In-Feed)"]
    Twitter["Twitter/X Ads<br/>(Promoted Tweets)"]
    Multi["Multi-platform<br/>approach"]

    Start --> Intent
    Intent -->|Yes| Google
    Intent -->|No| Visual
    Visual -->|Yes| Meta
    Visual -->|No| B2B
    B2B -->|Yes| LinkedIn
    B2B -->|No| Young
    Young -->|Yes| TikTok
    Young -->|No| Tech
    Tech -->|Yes| Twitter
    Tech -->|No| Multi
```

**Sources:** [skills/ads/SKILL.md:66-75]()

---

## Campaign Structure Patterns

The skill enforces a three-tier account hierarchy with standardized naming conventions and budget allocation rules.

### Account Hierarchy Model

```mermaid
graph TB
    subgraph "Account Level"
        Account["Account"]
    end

    subgraph "Campaign Level"
        Camp1["Campaign 1: [Objective] - [Audience/Product]"]
        Camp2["Campaign 2..."]
    end

    subgraph "Ad Set Level (Meta/LinkedIn/TikTok)<br/>Ad Group Level (Google)"
        AS1["Ad Set 1: [Targeting variation]"]
        AS2["Ad Set 2: [Targeting variation]"]
    end

    subgraph "Ad Level"
        Ad1["Ad 1: [Creative variation A]"]
        Ad2["Ad 2: [Creative variation B]"]
        Ad3["Ad 3: [Creative variation C]"]
    end

    Account --> Camp1
    Account --> Camp2
    Camp1 --> AS1
    Camp1 --> AS2
    AS1 --> Ad1
    AS1 --> Ad2
    AS2 --> Ad3
```

**Sources:** [skills/ads/SKILL.md:43-56]()

### Naming Convention Schema

The skill implements a structured naming format for consistent campaign identification.

```
[Platform]_[Objective]_[Audience]_[Offer]_[Date]
```

**Examples:**
- `META_Conv_Lookalike-Customers_FreeTrial_2024Q1`
- `GOOG_Search_Brand_Demo_Ongoing`
- `LI_LeadGen_CMOs-SaaS_Whitepaper_Mar24`

**Sources:** [skills/ads/SKILL.md:43-56]()

---

## B2B Operational Playbooks

The `ads` skill delegates operational depth to specific reference files.

### 1. Meta Andromeda Decision System
The "Andromeda" algorithm, launched in 2025, fundamentally changed Meta ads, shifting focus from interest stacking to creative volume and broad audience targeting. The skill's reference `meta-andromeda-playbook.md` outlines this new approach.

Key principles include:
- **Creative volume is the constraint**: Statics often outperform video due to lower production cost and Meta's bias towards them, enabling the constant fresh creative needed to prevent fatigue [skills/ads/references/meta-andromeda-playbook.md:6-12]().
- **Creative IS the targeting**: Target broadly (e.g., just the country) and let the creative itself find the right audience. Long-form ad copy helps Meta's AI understand who to show the ad to [skills/ads/references/meta-andromeda-playbook.md:13-17]().
- **One-keyword hack**: Inserting a niche/identity keyword into winning ad copy (e.g., "dental leads") acts as an identity trigger for the viewer and a targeting signal for Andromeda, dramatically dropping CPL [skills/ads/references/meta-andromeda-playbook.md:20-25]().
- **AI variant farming**: Using LLMs to generate subtle variants of winning ads for specific demographics, then testing them in a CBO (Campaign Budget Optimization) structure [skills/ads/references/meta-andromeda-playbook.md:26-34]().
- **Zombie campaigns**: Relaunching high-conviction, under-spent ad variants in separate ad sets, as Meta's initial allocation often passes over potential winners [skills/ads/references/meta-andromeda-playbook.md:36-39]().
- **Don't make ads look like ads**: Ads should mimic native content that performs well in the niche, often discovered via a "burner account technique" [skills/ads/references/meta-andromeda-playbook.md:41-46]().
- **Creator ads at volume**: Focus on creative diversity across concept, angle, and awareness level to avoid Meta grouping similar ads. Optimize for quality events (e.g., retained user actions) rather than just downloads/signups [skills/ads/references/meta-andromeda-playbook.md:48-55]().
- **Ad sequencing**: Meta's ranking model reads user activity as an ordered timeline. Explicit sequencing in auction campaigns (rolled out in early 2026) allows building a path of ads, where the second ad is judged against the first [skills/ads/references/meta-andromeda-playbook.md:60-66]().

**Sources:** [skills/ads/references/meta-andromeda-playbook.md:1-71]()

### 2. LinkedIn B2B Playbook
- **Bidding**: Start with automated bidding for data collection, then switch to manual CPC ~20% below the average produced to cut CPC without killing delivery [skills/ads/references/linkedin-b2b-playbook.md:19-23]().
- **Audience Sizing**: Cold prospecting audiences should be 50K–300K members. Hyper-narrow audiences spike CPMs and stall delivery. For tiny TAMs (<~30K), run one campaign saturating the whole audience [skills/ads/references/linkedin-b2b-playbook.md:27-32]().
- **Job Functions vs. Job Titles**: Targeting by job function + seniority often triples the addressable audience with cheaper reach compared to precise job title targeting [skills/ads/references/linkedin-b2b-playbook.md:36-38]().
- **Penetration-based Scaling**: Scaling is triggered by audience penetration (reached ÷ audience size). Hold at 25-35%, scale horizontally (new audiences) at ~35%+ saturation [skills/ads/references/linkedin-b2b-playbook.md:50-56]().
- **Thought Leader Ads (TLAs)**: Ads promoted from a person's profile, not the company page, typically deliver ~3–6× the CTR of company-page ads at a fraction of the CPC. Organic posts with ~2–3% CTR are TLA candidates [skills/ads/references/linkedin-b2b-playbook.md:75-82]().

**Sources:** [skills/ads/references/linkedin-b2b-playbook.md:1-92]()

### 3. Google Search Playbook
- **Intent Ladder**: Spend opens rung-by-rung, with each tier unlocking only after the one below proves it converts to *pipeline*. The order is Brand → High-intent non-brand → Competitor → Problem-aware → Demand-gen/awareness [skills/ads/references/google-search-playbook.md:20-30]().
- **Account Structure**: Minimum viable split includes independent budgets for Brand, Non-brand high-intent, Competitor, and Remarketing campaigns. Themed ad groups (5–15 related keywords) are preferred over SKAGs (Single Keyword Ad Groups) [skills/ads/references/google-search-playbook.md:40-55]().
- **Keywords and Match Types**: Start high-intent terms on Phrase + Exact. Introduce Broad only after 30+ conversions/month, smart bidding is live, and a tight negative list is in place. AI Max for Search can be used with guardrails like URL exclusions [skills/ads/references/google-search-playbook.md:57-67]().
- **Negative Keywords**: Starter lists for universal junk, research intent, category collisions, and brand as a negative in non-brand campaigns are provided. Caution against over-negativing [skills/ads/references/google-search-playbook.md:69-79]().
- **Weekly Search-Terms Ritual**: A weekly process to identify waste (negative irrelevant terms), winners (add as Exact/Phrase keywords), and drift (tighten match type or negative) [skills/ads/references/google-search-playbook.md:81-86]().
- **Bidding by Conversion Volume**: Strategy adapts based on monthly campaign conversions: Manual CPC/Maximize Conversions for 0–15, Maximize Conversions for 15–30, Target CPA for 30+ stable, and Target ROAS when real revenue values flow back [skills/ads/references/google-search-playbook.md:90-96]().

**Sources:** [skills/ads/references/google-search-playbook.md:1-97]()

### 4. ABM Playbook
- **Named-account targeting**: Focuses on specific companies.
- **Pipeline acceleration**: Campaigns designed to move target accounts through the sales funnel.
- **Cross-channel retargeting**: Using UTM parameters to build audiences across platforms (e.g., Meta audience for LinkedIn visitors) [skills/ads/SKILL.md:55]().
- **ABM measurement**: Tracking engagement and conversion of target accounts.

**Sources:** [skills/ads/SKILL.md:55]()

### 5. RSA Output Specification
The `rsa-output-spec.md` reference provides a mandatory output specification for generating Google Responsive Search Ads (RSAs). This includes limits, sidecars, templates, and self-check mechanisms to ensure compliance and effectiveness.

**Sources:** [skills/ads/SKILL.md:56]()

### 6. Operating Check
The `operating-check.md` reference details a weekly account review process designed to end in actionable decisions. It emphasizes a structured, six-step check to diagnose performance issues and make calls (HOLD, FIX, TEST, INVESTIGATE).

**Operating Check Flow:**
```mermaid
graph TD
    Start["Start Weekly Operating Check"]
    InputData["Gather Inputs:<br/>Spend, Pacing, Impressions, Clicks, Conversions, CVR, CPA/ROAS, Lead Quality, Frequency, Landing Page CVR, Change History"]
    Check1{"Did spend move?"}
    Check2{"Did traffic change?"}
    Check3{"Did conversions change?"}
    Check4{"Did creative fatigue?"}
    Check5{"Did landing page break?"}
    Check6{"Did tracking break?"}
    Decision["Make a Decision:<br/>HOLD, FIX, TEST, INVESTIGATE"]
    Output["Friday Readout:<br/>Results vs Target, What moved & why, Decisions for next week"]

    Start --> InputData
    InputData --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
    Check4 --> Check5
    Check5 --> Check6
    Check6 --> Decision
    Decision --> Output
```
Each check should lead to a decision, with `INVESTIGATE` taking precedence if data integrity is in doubt [skills/ads/references/operating-check.md:49-51](). Every decision must be supported by facts, hypotheses, and identified missing data [skills/ads/references/operating-check.md:52-58]().

**Sources:** [skills/ads/SKILL.md:57](), [skills/ads/references/operating-check.md:1-75]()

---

## Paid Ads Strategy and Code Entity Mapping

This diagram illustrates how the high-level paid ads strategy concepts are implemented or supported by specific code entities within the `marketingskills` repository.

```mermaid
graph TD
    A[Paid Ads Strategy] --> B{Platform Selection}
    A --> C{Campaign Goals & Context}
    A --> D{Operational Playbooks}
    A --> E{Audience Targeting & ABM}
    A --> F{Performance Monitoring & Auditing}

    B --> B1[Google Ads]
    B --> B2[Meta Ads]
    B --> B3[LinkedIn Ads]
    B --> B4[TikTok Ads]
    B --> B5[Twitter/X Ads]

    C --> C1[SKILL.md: Campaign Goals]
    C --> C2[.agents/product-marketing.md: Context]

    D --> D1[google-search-playbook.md]
    D --> D2[meta-andromeda-playbook.md]
    D --> D3[linkedin-b2b-playbook.md]
    D --> D4[abm-playbook.md]
    D --> D5[rsa-output-spec.md]

    E --> E1[audience-targeting.md]
    E --> E2[abm-playbook.md]

    F --> F1[operating-check.md]
    F --> F2[audit-guardrails.md]
    F --> F3[google-ads-audit-checklist.md]
    F --> F4[reading-google-ads-data.md]
    F --> F5[payback-period.md]

    B1 --> CLI_G[tools/clis/google-ads.js]
    B2 --> CLI_M[tools/clis/meta-ads.js]
    B3 --> CLI_L[tools/clis/linkedin-ads.js]
    B4 --> CLI_T[tools/clis/tiktok-ads.js]
    B5 --> CLI_X[tools/clis/twitter-ads.js]

    style C1 fill:#f9f,stroke:#333,stroke-width:2px
    style C2 fill:#f9f,stroke:#333,stroke-width:2px
    style D1 fill:#f9f,stroke:#333,stroke-width:2px
    style D2 fill:#f9f,stroke:#333,stroke-width:2px
    style D3 fill:#f9f,stroke:#333,stroke-width:2px
    style D4 fill:#f9f,stroke:#333,stroke-width:2px
    style D5 fill:#f9f,stroke:#333,stroke-width:2px
    style E1 fill:#f9f,stroke:#333,stroke-width:2px
    style E2 fill:#f9f,stroke:#333,stroke-width:2px
    style F1 fill:#f9f,stroke:#333,stroke-width:2px
    style F2 fill:#f9f,stroke:#333,stroke-width:2px
    style F3 fill:#f9f,stroke:#333,stroke-width:2px
    style F4 fill:#f9f,stroke:#333,stroke-width:2px
    style F5 fill:#f9f,stroke:#333,stroke-width:2px
    style CLI_G fill:#ccf,stroke:#333,stroke-width:2px
    style CLI_M fill:#ccf,stroke:#333,stroke-width:2px
    style CLI_L fill:#ccf,stroke:#333,stroke-width:2px
    style CLI_T fill:#ccf,stroke:#333,stroke-width:2px
    style CLI_X fill:#ccf,stroke:#333,stroke-width:2px
```
**Sources:**
[skills/ads/SKILL.md:1-75]()
[skills/ads/references/google-search-playbook.md:1-97]()
[skills/ads/references/meta-andromeda-playbook.md:1-71]()
[skills/ads/references/linkedin-b2b-playbook.md:1-92]()
[skills/ads/references/abm-playbook.md]()
[skills/ads/references/rsa-output-spec.md]()
[skills/ads/references/operating-check.md:1-75]()
[skills/ads/references/audit-guardrails.md:1-87]()
[skills/ads/references/google-ads-audit-checklist.md:1-63]()
[skills/ads/references/reading-google-ads-data.md]()
[skills/ads/references/payback-period.md:1-73]()
[tools/clis/google-ads.js]()
[tools/clis/meta-ads.js]()
[tools/clis/linkedin-ads.js]()
[tools/clis/tiktok-ads.js]()
[tools/clis/twitter-ads.js]()

---

## Auditing and Payback Economics

The `ads` skill leverages several references for auditing live accounts and evaluating campaign economics.

### Audit Guardrails
The `audit-guardrails.md` reference defines the scoring semantics for audits, ensuring findings are evidence-based and recommendations are safe.
- **Scoring**: Every check resolves to `pass`, `fail`, `unknown`, or `not applicable` [skills/ads/references/audit-guardrails.md:7-15]().
- **Health vs. Coverage**: Account health (pass/fail ratio) and evidence coverage (share of verifiable checks) are kept separate. An `unknown` reduces coverage, not health [skills/ads/references/audit-guardrails.md:16-21]().
- **Recommendation Safety**: Emphasizes checking conditions (sample size, conversion lag, margin) before recommending changes. Prohibits common pitfalls like pausing ads solely on fixed CPA multiples or inventing negative keywords without data [skills/ads/references/audit-guardrails.md:40-49]().
- **Facts, Hypotheses, Missing Data**: Every recommendation or diagnosis must end with these three labeled lists to clarify certainty and data gaps [skills/ads/references/audit-guardrails.md:51-58]().
- **Hard Stops**: Specific user requests that trigger a refusal and an explanation of the correct alternative (e.g., refusing to sum conversions with different attribution windows) [skills/ads/references/audit-guardrails.md:61-70]().
- **Benchmark Discipline**: Benchmarks are comparison evidence, not pass/fail thresholds. Requires labeling provenance, checking cohort fit, and using the narrowest defensible comparison [skills/ads/references/audit-guardrails.md:72-84]().

**Sources:** [skills/ads/SKILL.md:58](), [skills/ads/references/audit-guardrails.md:1-87]()

### Google Ads Audit Checklist
The `google-ads-audit-checklist.md` provides an itemized, ecommerce-oriented audit of a live Google Ads + Merchant Center account. It includes 32 checks across 11 categories, covering tracking, targeting, campaign structure, Merchant Center, Shopping, bidding, Search, Performance Max, and landing pages [skills/ads/SKILL.md:60](). Each check is scored using the `audit-guardrails.md` semantics [skills/ads/references/google-ads-audit-checklist.md:3-5]().

**Sources:** [skills/ads/SKILL.md:60](), [skills/ads/references/google-ads-audit-checklist.md:1-63]()

### Payback Period Budgeting
The `payback-period.md` reference provides a framework for budgeting and channel decisions based on payback period, arguing against the use of LTV:CAC.
- **Kill LTV:CAC First**: Highlights four flaws of LTV:CAC (assumes all customers churn, assumes churn is evenly timed, hides per-plan variance, ignores revenue delay) [skills/ads/references/payback-period.md:6-12]().
- **Replacement: Payback Period**: Defines revenue-only ratio (`CAC / monthly ARPU`) and gross-margin payback (`CAC / (monthly ARPU × gross margin)`). A 3–12 month target is a planning reference. Emphasizes computing recovery per plan or cohort to expose what LTV:CAC hides [skills/ads/references/payback-period.md:16-36]().
- **Cohort Recovery**: Explains how to calculate cumulative recovery through month `n` to account for when churn happens, using `sum(ARPU_t × gross_margin_t × retained_fraction_t)` [skills/ads/references/payback-period.md:38-48]().
- **Channel Gate**: Outlines a process for using payback period as a channel gate: compute CAC, gross-margin payback, compare recovery with runway, and re-run monthly [skills/ads/references/payback-period.md:57-62]().

**Sources:** [skills/ads/SKILL.md:50](), [skills/ads/references/payback-period.md:1-73]()

---

## Tool Integration Workflow

The skill integrates with zero-dependency CLI tools for campaign management and performance reporting.

### CLI Tool Entity Mapping

```mermaid
graph TD
    A[Paid Ads Strategy] --> B{Platform-Specific Operations}
    B --> B1[Google Ads Operations]
    B --> B2[Meta Ads Operations]
    B --> B3[LinkedIn Ads Operations]
    B --> B4[TikTok Ads Operations]
    B --> B5[Twitter/X Ads Operations]

    B1 --> G_CLI[tools/clis/google-ads.js]
    B2 --> M_CLI[tools/clis/meta-ads.js]
    B3 --> L_CLI[tools/clis/linkedin-ads.js]
    B4 --> T_CLI[tools/clis/tiktok-ads.js]
    B5 --> X_CLI[tools/clis/twitter-ads.js]

    G_CLI --> G_API["google-ads.js: gaql(query)"]
    M_CLI --> M_API["meta-ads.js: api(method, path, body)"]
    L_CLI --> L_API["linkedin-ads.js: api(method, path, body)"]
    T_CLI --> T_API["tiktok-ads.js: api(method, path, body)"]
    X_CLI --> X_API["twitter-ads.js: api(method, path, body)"]

    subgraph "Core CLI Functions"
        G_API
        M_API
        L_API
        T_API
        X_API
    end

    style G_CLI fill:#ccf,stroke:#333,stroke-width:2px
    style M_CLI fill:#ccf,stroke:#333,stroke-width:2px
    style L_CLI fill:#ccf,stroke:#333,stroke-width:2px
    style T_CLI fill:#ccf,stroke:#333,stroke-width:2px
    style X_CLI fill:#ccf,stroke:#333,stroke-width:2px
```

**Sources:**
[tools/clis/google-ads.js]()
[tools/clis/meta-ads.js]()
[tools/clis/linkedin-ads.js]()
[tools/clis/tiktok-ads.js]()
[tools/clis/twitter-ads.js]()

### CLI Command Reference

| Platform | Command Example | Purpose |
|----------|-----------------|---------|
| **Meta** | `meta-ads.js campaigns insights --id <id>` | Fetch impressions, clicks, spend, and actions. |
| **Google** | `google-ads.js keywords performance --days 30` | Query keyword metrics via SearchStream. |
| **LinkedIn** | `linkedin-ads.js campaigns analytics --id <id>` | Get conversion and cost data. |

**Sources:**
[tools/clis/meta-ads.js]()
[tools/clis/google-ads.js]()
[tools/clis/linkedin-ads.js]()

---

## Related Skills

- **Ad Creative**: For generating the assets defined in the strategy [skills/ads/SKILL.md:3](). The `ad-creative` skill includes references like `hook-system.md` for generating, diagnosing, and iterating hooks, which are crucial for ad performance [skills/ad-creative/references/hook-system.md:1-91]().
- **CRO**: For optimizing the landing pages that receive the traffic [skills/ads/SKILL.md:3]().
- **Marketing Loops**: For setting up recurring ad-fatigue and budget-watch loops. The `marketing-loops` skill can schedule the agent-default check loop [skills/ai-seo/references/agent-defaults.md:18]().
- **Customer Research**: For defining the ICP data that feeds into targeting filters.

**Sources:** [skills/ads/SKILL.md:1-10](), [skills/ad-creative/references/hook-system.md:1-91](), [skills/ai-seo/references/agent-defaults.md:18]()

---

