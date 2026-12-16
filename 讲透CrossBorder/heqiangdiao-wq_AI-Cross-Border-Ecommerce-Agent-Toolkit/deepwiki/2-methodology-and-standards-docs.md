<!-- source: DeepWiki mcp.deepwiki.com · repo heqiangdiao-wq/AI-Cross-Border-Ecommerce-Agent-Toolkit · page 2 Methodology and Standards (docs/) · fetched 2026-11-17 -->

# Methodology and Standards (docs/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/00_Architecture_SOP_to_Agent.md](docs/00_Architecture_SOP_to_Agent.md)

</details>



This page provides a high-level overview of the foundational documentation that governs the design and operation of all AI agents within the toolkit. It outlines the architectural principles, prompt design conventions, output specifications, and compliance requirements that ensure consistency, quality, and adherence to business objectives.

The toolkit's methodology is rooted in transforming a comprehensive 38-page Standard Operating Procedure (SOP) manual into a modular, AI-driven system. This involves a systematic decomposition of operational tasks into agent modules, defining clear data contracts between them, and establishing closed-loop feedback mechanisms for continuous improvement.

## SCOPING: This page has child pages

This is a PARENT page. The following child pages exist and will cover their topics in detail:
- [SOP-to-Agent Architecture](#2.1) — How the 38-page SOP manual is decomposed into 7 agent modules, data contracts, and the closed-loop feedback design.
- [Prompt Design Guide](#2.2) — Conventions for 00_system vs numbered task prompts, input contracts, [INPUT_MISSING] handling, 【数据】/【判断】/【待确认】 segregation.
- [Platform Output Specification](#2.3) — Shopee Brazil / Mercado Livre output format rules, native-language requirements, field limits.
- [Compliance Guard and Result Checklist](#2.4) — M1–M5 compliance red lines, compliant alternatives, and the output self-inspection checklist used before publishing.

## SOP-to-Agent Architecture

The core of this toolkit is the systematic transformation of a detailed SOP manual into a set of AI agents. Not all SOP content is suitable for AI; a three-stage judgment process (reliance on "judgment" vs. "data", enumerability of input, and verifiability of output) is used to classify SOP sections into A (direct Agent-ification), B (Agent-assisted), and C (not Agent-ifiable) levels. This classification guides the development of seven distinct agent modules.

For details, see [SOP-to-Agent Architecture](#2.1).

### SOP to Agent Mapping

The 38-page SOP manual is meticulously mapped to specific agent modules, indicating which parts are handled by AI, which require human assistance, and which remain manual. This mapping defines the scope and responsibility of each agent.

#### SOP Chapter 1: Market Analysis (SOP 1.1 – 1.10)

This chapter primarily involves data-driven analysis, making most sections suitable for `01 Market Research Agent` with human assistance for data feeding. Key outputs include market capacity, concentration, price range, and configuration analysis. `02 Product Strategy Agent` and `03 Listing Creative Agent` also play roles in defining product strategy and generating keywords.

Sources: [docs/00_Architecture_SOP_to_Agent.md:29-43]()

#### SOP Chapter 2: Store Operations (SOP 2.1 – 2.5)

This chapter includes a mix of manual tasks (C-level) and AI-assisted tasks. For instance, store layout and tone can leverage the visual description capabilities of `03 Listing Creative Agent`.

Sources: [docs/00_Architecture_SOP_to_Agent.md:45-53]()

#### SOP Chapter 3: Single Product Operations (SOP 3.1 – 3.9)

This is a core chapter, with many sections directly handled by AI agents. `02 Product Strategy Agent` handles pre-listing preparations and SKU strategy. `03 Listing Creative Agent` and `04 Product Image Agent` are central to listing creation, including title generation, image planning, and detailed page structure. `06 Advertising Optimization Agent` and `07 Review Analysis Agent` handle post-listing optimization and feedback.

Sources: [docs/00_Architecture_SOP_to_Agent.md:55-67]()

#### SOP Chapter 4: Daily Backend and System Operations (SOP 4.1 – 4.3)

This chapter largely consists of manual or RPA-suitable tasks (C-level), though customer service scripts can be Agent-ified.

Sources: [docs/00_Architecture_SOP_to_Agent.md:69-76]()

### Agent Module Boundaries and Data Flow

The agents are organized into three main clusters: Analysis, Creative, and Operations. These clusters represent distinct phases of the e-commerce workflow and have defined hand-off points and data contracts.

#### Diagram: Agent Clusters and Data Flow

```mermaid
graph TD
    subgraph "Phase 1: Analysis Cluster"
        A[Category Export Data] --> B(scripts/shaduola_parser.py);
        B --> C(scripts/market_metrics.py);
        C --> D("01 Market Research Agent");
        D --> E("02 Product Strategy Agent");
    end

    subgraph "Phase 2: Creative Cluster"
        E --> F("03 Listing Creative Agent");
        SOP1_8["SOP 1.8 Keywords"] --> F;
        SOP3_3["SOP 3.3 Listing"] --> F;
        SOP2_3["SOP 2.3 Differentiation"] --> F;
        F --> G("04 Product Image Agent");
        G --> H("05 Product Video Agent");
    end

    subgraph "Phase 3: Operations Cluster"
        I[Ad Data] --> J("06 Advertising Optimization Agent");
        K[Review Data] --> L("07 Review Analysis Agent");
        J --> M{Iterate 03/04};
        L --> M;
    end

    E -- "Product Requirement" --> F;
    F -- "Title / Description / Keywords" --> G;
    G -- "9 Image Plan / Prompts" --> H;
    J -- "Diagnosis / Action List" --> M;
    L -- "Attribution / Suggestions" --> M;

    D -- "Output: To do / Price / Config" --> E;
    E -- "Output: Product Requirement Table" --> F;
    F -- "Output: Title / Description / Keywords" --> G;
    G -- "Output: 9 Image Plan / Prompts" --> H;
    H -- "Output: Script / Storyboard / Prompts" --> N[Listing];

    N -- "On Shelf" --> J;
    N -- "On Shelf" --> L;

    M -- "Correction" --> F;
    M -- "Correction" --> G;
```
Sources: [docs/00_Architecture_SOP_to_Agent.md:81-133]()

This architecture emphasizes a closed-loop system where operational feedback from `06 Advertising Optimization Agent` and `07 Review Analysis Agent` feeds back into the creative agents (`03 Listing Creative Agent`, `04 Product Image Agent`) for continuous improvement. This distinguishes the toolkit from one-off content generation tools.

Sources: [docs/00_Architecture_SOP_to_Agent.md:135-149]()

### Agent Responsibilities and Contracts

Each agent has clearly defined responsibilities (`✅ 负责`) and non-responsibilities (`❌ 不负责`), ensuring modularity and preventing scope creep. Critical hand-off contracts are established to ensure data integrity and proper sequencing of agent operations. For example, `01 Market Research Agent` provides foundational analysis, but `02 Product Strategy Agent` makes the final product positioning decisions. The `product_brief_template.md` serves as a standard intermediate product for communication between modules.

#### Diagram: Agent Responsibilities and Key Contracts

```mermaid
graph TD
    subgraph "Agent Responsibilities"
        A["01 Market Research"]
        A -- "✅ Pre-judgment, Capacity, Concentration, Price Range, Config Combo, Shallow Competitor Analysis, Metric Calculation Scripts" --> A_RESP;
        A -- "❌ Selection Decision, Pricing, Keywords (to 03), Deep Review Attribution (to 07)" --> A_NO_RESP;

        B["02 Product Strategy"]
        B -- "✅ Product Positioning, Core Config, Selling Point Convergence, Risk Avoidance, Pricing Model, SKU Roles" --> B_RESP;
        B -- "❌ Selection Decision (Human Confirm), Costing, Platform Rules, Actual Procurement" --> B_NO_RESP;

        C["03 Listing Creative"]
        C -- "✅ Keyword Classification, Title Gen, 7-Section Detail Page, Selling Point Extraction, Parameter Table, Compliance Self-check" --> C_RESP;
        C -- "❌ Selection Decision, Pricing, Ad Bidding" --> C_NO_RESP;

        D["04 Product Image"]
        D -- "✅ 9-Image Plan, Composition/Copy/Prompt for each image, White Background/Compliance Check" --> D_RESP;
        D -- "❌ Actual Image Rendering (ImageGen/Midjourney), Post-rendering Quality Check" --> D_NO_RESP;

        E["05 Product Video"]
        E -- "✅ 15s/30s Script, Storyboard, Shot Prompts, Voiceover Script, Subtitles" --> E_RESP;
        E -- "❌ Actual Editing/Synthesis, BGM Copyright Purchase" --> E_NO_RESP;

        F["06 Advertising"]
        F -- "✅ Funnel Diagnosis, Action List, Breakeven ROAS, Budget/ROI Targets, Budget Rhythm" --> F_RESP;
        F -- "❌ Actual Price/Image Changes, Backend Operations, Real-time Bidding" --> F_NO_RESP;

        G["07 Review Analysis"]
        G -- "✅ Classification Attribution, Misunderstanding ID, Selling Point Ranking, Parameter Redlines, Repair Suggestions, CS Scripts" --> G_RESP;
        G -- "❌ Actual Listing Modification, Backend Operations, Contact Buyers" --> G_NO_RESP;
    end

    subgraph "Key Inter-Module Contracts"
        MR["01 Market Research"] --> PS["02 Product Strategy"]
        PS -- "Requires: opportunity_config, cost_floor_price" --> PS_REQ;

        PS --> LC["03 Listing Creative"]
        LC -- "Requires: core_selling_point (unique sentence)" --> LC_REQ;

        LC --> PI["04 Product Image"]
        LC --> PV["05 Product Video"]
        PI -- "Requires: core_selling_point, forbidden_words" --> PI_REQ;
        PV -- "Requires: core_selling_point, forbidden_words" --> PV_REQ;

        AD["06 Advertising"] --> LC_ITERATE["03 Listing Creative (Iterate)"]
        AD --> PI_ITERATE["04 Product Image (Iterate)"]
        AD -- "Output: 'Symptom -> Link -> Specific Object'" --> AD_OUT;

        RA["07 Review Analysis"] --> LC_ITERATE
        RA --> PI_ITERATE
        RA -- "Output: 'Symptom -> Link -> Specific Object'" --> RA_OUT;
    end
```
Sources: [docs/00_Architecture_SOP_to_Agent.md:151-169]()

The `product_brief_template.md` [Templates/product_brief_template.md]() defines the standard intermediate product for communication between modules. Key fields like `core_selling_point` are critical blocking items, ensuring downstream agents do not proceed without essential information.

Sources: [docs/00_Architecture_SOP_to_Agent.md:173-181]()

## Prompt Design Guide

A consistent prompt design methodology is crucial for effective AI agent operation. This guide establishes conventions for structuring prompts, handling missing inputs, and segregating different types of information within the prompt. This ensures clarity, reduces ambiguity, and improves the reliability of agent outputs.

For details, see [Prompt Design Guide](#2.2).

## Platform Output Specification

To ensure that agent outputs are directly usable on e-commerce platforms like Shopee Brazil and Mercado Livre, strict output specifications are enforced. These include native-language requirements, field limits, and specific formatting rules. Adherence to these specifications is critical for seamless integration and compliance with platform guidelines.

For details, see [Platform Output Specification](#2.3).

## Compliance Guard and Result Checklist

Compliance is a paramount concern in cross-border e-commerce. This section outlines the M1–M5 compliance red lines, which define critical non-negotiable rules. It also provides compliant alternatives and a comprehensive output self-inspection checklist. This checklist is used to validate agent outputs before publishing, ensuring that all generated content meets regulatory and platform-specific requirements.

For details, see [Compliance Guard and Result Checklist](#2.4).

---

