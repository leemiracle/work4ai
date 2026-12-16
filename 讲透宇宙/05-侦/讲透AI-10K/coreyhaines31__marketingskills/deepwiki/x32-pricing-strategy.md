<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Pricing Strategy · fetched 2026-11-19 -->

# Pricing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/pricing/SKILL.md](skills/pricing/SKILL.md)
- [skills/pricing/evals/evals.json](skills/pricing/evals/evals.json)
- [skills/pricing/references/pricing-models.md](skills/pricing/references/pricing-models.md)
- [skills/pricing/references/pricing-page-teardown.md](skills/pricing/references/pricing-page-teardown.md)
- [skills/pricing/references/research-methods.md](skills/pricing/references/research-methods.md)
- [skills/prospecting/references/demand-signals.md](skills/prospecting/references/demand-signals.md)
- [skills/public-relations/references/newsjacking.md](skills/public-relations/references/newsjacking.md)

</details>



## Purpose and Scope

This page documents the `pricing-strategy` skill (`pricing`), which provides expertise in SaaS pricing and monetization strategy. The skill guides users through initial pricing bets, pricing research methods, tier structure design, value metric selection, price point optimization, and pricing page teardowns. It emphasizes value-based pricing methodology and helps align pricing with customer willingness to pay. [skills/pricing/SKILL.md:8-10]()

For in-app upgrade moments and paywall optimization, see [Paywall & Upgrade CRO (4.2.3)](/skills/paywall-upgrade-cro/SKILL.md). For cancel flow discounting and save offers, see [Churn Prevention (4.3.1)](/skills/churn-prevention/SKILL.md). For public pricing page conversion optimization, see [Page CRO (4.2.1)](/skills/page-cro/SKILL.md). For offer construction (bonuses, guarantees, scarcity) on services or high-ticket B2B, see [Offer Design (4.3.3)](/skills/offers/SKILL.md). [skills/pricing/SKILL.md:3-3]()

Sources: [skills/pricing/SKILL.md:3-10]()

---

## Skill Definition

The `pricing` skill is a markdown-based knowledge module designed to guide AI agents through complex pricing and packaging decisions. It operates on business context, competitive analysis, and customer willingness-to-pay frameworks. [skills/pricing/SKILL.md:1-10]()

**Skill Location:** `skills/pricing/SKILL.md` [skills/pricing/SKILL.md:1-6]()

**Trigger Phrases:** The skill activates when users mention `"pricing,"` `"pricing tiers,"` `"freemium,"` `"free trial,"` `"packaging,"` `"price increase,"` `"value metric,"` `"Van Westendorp,"` `"willingness to pay,"` `"monetization,"` `"pricing page teardown,"` or `"is my pricing page AI-readable."` [skills/pricing/SKILL.md:3-3]()

**Primary Outputs:**
- Initial pricing recommendations using order-of-magnitude rules.
- Value metric evaluation and selection.
- Good-Better-Best tier architectures.
- Pricing research plans (Van Westendorp, MaxDiff, Gabor-Granger).
- Dual-axis pricing page teardowns (human UX and AI-agent readiness).

Sources: [skills/pricing/SKILL.md:1-10]()

---

## Architecture Context

### Position in Skill Hierarchy

The `pricing` skill sits in the **Retention & Monetization** category within the Skills Layer. It coordinates with conversion, strategy, and testing skills across the repository.

```mermaid
graph TB
    subgraph "Conversion_Stage"
        PAGECRO["page-cro (4.2.1)<br/>Public pricing page optimization"]
        PAYWALL["paywall-upgrade-cro (4.2.3)<br/>In-app upgrade moments"]
        PRICING["pricing (4.3.2)<br/>Tier structure & price points"]
        OFFERS["offers (4.3.3)<br/>Bonuses, Guarantees, Scarcity"]
    end
    
    subgraph "Retention_Stage"
        CHURN["churn-prevention (4.3.1)<br/>Cancel flow discounts<br/>Save offer pricing"]
    end
    
    subgraph "Strategy_Layer"
        MKTPSYCH["marketing-psychology (4.8.3)<br/>Pricing psychology principles"]
        COPYWRITING["copywriting (4.4.1)<br/>Pricing page copy"]
    end
    
    subgraph "Testing_Layer"
        ABTEST["ab-testing (4.7.4)<br/>Price change experiments"]
    end
    
    subgraph "Discovery_Layer"
        AISEO["ai-seo (4.5.2)<br/>AI agent crawlability & llms.txt"]
        SCHEMA["schema (4.5.4)<br/>Product/Offer JSON-LD markup"]
    end
    
    PRICING -->|"Informs"| PAGECRO
    PRICING -->|"Defines tiers for"| PAYWALL
    PRICING -->|"Sets discount bounds for"| CHURN
    OFFERS -->|"Wraps around"| PRICING
    MKTPSYCH -->|"Provides psychology for"| PRICING
    COPYWRITING -->|"Writes copy for"| PAGECRO
    PRICING -->|"Tests via"| ABTEST
    PRICING -->|"Handoffs teardown AI-readiness to"| AISEO
    PRICING -->|"Handoffs schema markup to"| SCHEMA
    
    USER["User Request: 'pricing tiers'"]
    USER -->|"Triggers skills/pricing/SKILL.md"| PRICING
```

**Integration Points:**
- **Downstream:** Pricing structure informs `page-cro` for conversion optimization and `paywall-upgrade-cro` for in-app upgrade flows [skills/pricing/SKILL.md:3-3](). Teardown AI-readiness findings hand off to `schema` and `ai-seo` [skills/pricing/references/pricing-page-teardown.md:39-39]().
- **Coordination:** Works with `churn-prevention` to set discount boundaries and save offer limits. [skills/pricing/SKILL.md:3-3]()
- **Support:** Uses `marketing-psychology` for anchoring and framing principles. [skills/pricing/SKILL.md:3-3]()

Sources: [skills/pricing/SKILL.md:1-10](), [skills/pricing/references/pricing-page-teardown.md:39-40]()

---

## Core Concepts

### Initial Pricing: "Pick a Price You Can Learn From"

For early-stage products without historical data, pricing is a bet rather than an optimization problem [skills/pricing/SKILL.md:74-76]().
- **The $10 / $100 / $1,000 Rule of Thumb:** Match order of magnitude to the target buyer:
  - **~$10/mo:** Prosumer / individual, high volume, low touch [skills/pricing/SKILL.md:82-82]().
  - **~$100/mo:** SMB / team tool, SaaS default [skills/pricing/SKILL.md:83-83]().
  - **~$1,000/mo:** Mid-market / business-critical / sales-assisted [skills/pricing/SKILL.md:84-84]().
- **Avoid the $9 Trap:** Ultra-low pricing creates false traction and attracts the least committed customers who churn at higher rates [skills/pricing/SKILL.md:88-92](). Round-and-slightly-higher beats clever-and-cheap [skills/pricing/SKILL.md:94-94]().

Sources: [skills/pricing/SKILL.md:74-95]()

---

### The Three Pricing Axes and 8 Pricing Models

Pricing structure is divided into three distinct axes: **Packaging** (what's included), **Pricing Metric** (what you charge for), and **Price Point** (the dollar amount) [skills/pricing/SKILL.md:43-55]().

```mermaid
graph LR
    DECISION["Pricing Decision"]
    
    DECISION --> PACKAGING["Axis 1: Packaging<br/>What's included at each tier?"]
    DECISION --> METRIC["Axis 2: Pricing Metric<br/>What do you charge for?"]
    DECISION --> PRICE["Axis 3: Price Point<br/>How much do you charge?"]
    
    PACKAGING --> PACKOUT["• Feature gates<br/>• Usage limits<br/>• Support level<br/>• Access controls"]
    METRIC --> METRICOUT["• Per user/seat<br/>• Per usage<br/>• Per feature<br/>• Flat fee<br/>• Credits / Outcomes"]
    PRICE --> PRICEOUT["• Dollar amounts<br/>• Perceived value<br/>• Competitive position"]
```

The repository catalogs **eight core pricing models** defining *how* to charge:
1. **Flat-rate:** One price, one product, everyone pays the same (e.g., Basecamp) [skills/pricing/references/pricing-models.md:17-17]().
2. **Usage-based:** Pay for what you consume / metered (e.g., AWS, Twilio) [skills/pricing/references/pricing-models.md:18-18]().
3. **Tier-based:** Good-better-best packages at set prices (e.g., Kinsta) [skills/pricing/references/pricing-models.md:19-19]().
4. **User-based:** Price per seat/user for collaboration tools (e.g., Notion) [skills/pricing/references/pricing-models.md:20-20]().
5. **Feature-based:** Price gated by unlocked capabilities (e.g., Intercom) [skills/pricing/references/pricing-models.md:21-21]().
6. **Credit-based:** Buy a bucket of credits for bursty actions (e.g., Audible) [skills/pricing/references/pricing-models.md:22-22]().
7. **Outcome-based:** Pay per result delivered, common in AI agents (e.g., Intercom Fin, Zapier) [skills/pricing/references/pricing-models.md:23-23]().
8. **Hybrid:** Deliberate mix, such as platform fee + usage or seats + credits (e.g., Drift) [skills/pricing/references/pricing-models.md:24-24]().

Sources: [skills/pricing/SKILL.md:41-56](), [skills/pricing/references/pricing-models.md:13-36]()

---

### Value Metrics & The 10:1 Value/Price Ratio

The value metric defines the unit of charge. A valid value metric scales proportionally with the customer's perceived value [skills/pricing/SKILL.md:107-113]().

**Value Metric Decision Tree:**

```mermaid
graph TD
    START["Value Metric Selection"]
    
    START --> Q1{"Does value scale<br/>with team size?"}
    Q1 -->|"Yes"| PERSEAT["Per user/seat"]
    Q1 -->|"No"| Q2{"Does value scale<br/>with usage volume?"}
    
    Q2 -->|"Yes"| Q3{"Is usage<br/>predictable?"}
    Q3 -->|"Yes"| PERUSAGE["Per usage units"]
    Q3 -->|"No, highly variable"| PERUSAGE
    
    Q2 -->|"No"| Q4{"Modular product<br/>with add-ons?"}
    Q4 -->|"Yes"| PERFEATURE["Per feature/add-on"]
    Q4 -->|"No"| Q5{"Value tied to<br/>data size?"}
    
    Q5 -->|"Yes (contacts, records)"| PERRECORD["Per contact/record"]
    Q5 -->|"No"| Q6{"Processing<br/>transactions?"}
    
    Q6 -->|"Yes"| PERTX["Per transaction %"]
    Q6 -->|"No"| FLAT["Flat fee"]
```

**The 10:1 Value/Price Ratio:** Aim for customers to perceive roughly 10x more value than they pay, creating headroom for future price increases and making the purchase decision frictionless [skills/pricing/references/pricing-models.md:52-56]().
**The Low-Price Retention Counterpoint:** Underpriced customers churn at higher rates because low pricing signals low quality and attracts price-sensitive buyers [skills/pricing/references/pricing-models.md:60-66]().

Sources: [skills/pricing/SKILL.md:107-134](), [skills/pricing/references/pricing-models.md:52-66]()

---

## Pricing Research Methods

The skill details quantitative and qualitative methods for uncovering willingness to pay:
1. **Van Westendorp Price Sensitivity Meter:** Asks four threshold questions (*Too cheap, Cheap/bargain, Expensive, Too expensive*) to map acceptable price ranges using intersections like Point of Marginal Cheapness (PMC) and Point of Marginal Expensiveness (PME) [skills/pricing/references/research-methods.md:11-40]().
2. **MaxDiff Analysis (Best-Worst Scaling):** Presents feature subsets to respondents to determine utility rankings, separating table stakes features (top 20%) from differentiators and premium additions [skills/pricing/references/research-methods.md:70-110]().
3. **Gabor-Granger & Conjoint Analysis:** Directly measures purchase probability across varied single price points or multi-attribute bundles [skills/pricing/references/research-methods.md:113-126]().
4. **Usage-Value Correlation Analysis:** Correlates telemetry data with customer retention and expansion to establish usage thresholds for pricing tiers [skills/pricing/references/research-methods.md:129-166]().

Sources: [skills/pricing/references/research-methods.md:1-166]()

---

## Pricing Page Teardown

The skill includes a dedicated auditing protocol for live pricing pages, scoring **two axes**: human buyer experience and AI-agent readiness [skills/pricing/references/pricing-page-teardown.md:1-6]().

### The Two-Axis Framework

```mermaid
graph TB
    SUB["Pricing Page Teardown"]
    
    SUB --> AXIS1["Axis 1: Human Buyer Experience"]
    SUB --> AXIS2["Axis 2: AI-Agent Readiness"]
    
    AX1_1["1. Value-prop clarity"]
    AX1_2["2. Plan clarity / differentiation"]
    AX1_3["3. Cognitive load (<30s decision)"]
    AX1_4["4. Trust signals & guarantees"]
    AX1_5["5. Pricing psychology & anchoring"]
    AX1_6["6. Transparency (no hidden fees)"]
    
    AX2_1["7. Machine-readable pricing (text/HTML)"]
    AX2_2["8. FAQ & objection coverage"]
    AX2_3["9. Per-tier depth in text"]
    AX2_4["10. Structured data schema & bot access"]
    
    AXIS1 --> AX1_1
    AXIS1 --> AX1_2
    AXIS1 --> AX1_3
    AXIS1 --> AX1_4
    AXIS1 --> AX1_5
    AXIS1 --> AX1_6
    
    AXIS2 --> AX2_1
    AXIS2 --> AX2_2
    AXIS2 --> AX2_3
    AXIS2 --> AX2_4
```

- **The 30-Second Paste Test:** Provide the pricing URL to a browsing-capable LLM and ask *"What are the plans and prices?"*. If it fails, AI search agents fetching the page will also fail to quote the product [skills/pricing/references/pricing-page-teardown.md:11-13]().
- **Common Failure Patterns:** Image-based pricing graphics, "Contact us" everywhere, checkmark-only feature matrices without text labels, and blocking AI *search* crawlers (`PerplexityBot`, `Claude-SearchBot`, `OAI-SearchBot`) in `robots.txt` [skills/pricing/references/pricing-page-teardown.md:75-81]().

Sources: [skills/pricing/references/pricing-page-teardown.md:1-87]()

---

## Context Gathering Pattern

Before executing pricing advice, the skill checks for `.agents/product-marketing.md` to load positioning, ICP, and business context automatically, only prompting the user for missing details [skills/pricing/SKILL.md:12-38]().

```mermaid
sequenceDiagram
    participant User
    participant Agent as "AI Agent"
    participant Skill as "skills/pricing/SKILL.md"
    participant PMC as ".agents/product-marketing.md"
    
    User->>Agent: "Help with pricing"
    Agent->>Skill: Load skill trigger
    Skill->>PMC: Read context if exists
    
    alt Context file exists
        PMC-->>Skill: Business Context, Value, Goals
        Skill->>Skill: Filter known info
        Skill->>User: Ask missing specific questions [skills/pricing/SKILL.md:17-38]
    else No context file
        Skill->>User: Ask full Business Context questions [skills/pricing/SKILL.md:17-38]
    end
    
    User-->>Skill: Provide details
    Skill->>Skill: Apply Three Axes / Pricing Models
    Skill-->>Agent: Generate Recommendations
    Agent-->>User: Present Pricing Strategy
```

Sources: [skills/pricing/SKILL.md:12-38]()

---

