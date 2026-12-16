# Page: Overview — eCommerce-Skills by Nexscope AI

# Overview — eCommerce-Skills by Nexscope AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The **eCommerce-Skills** library is a collection of 142 specialized AI agent skills designed to provide expert-level analysis and execution for e-commerce businesses across platforms like Amazon, Shopify, eBay, Etsy, TikTok Shop, and Walmart [README.md:5-11](). These skills are plain-text instruction files (`SKILL.md`) that give AI agents (such as Claude Code, Cursor, and OpenClaw) the specialized knowledge required to handle complex tasks like growth strategy, PPC planning, and listing optimization without the need for API keys or complex setup [README.md:47-51]().

### Core Capabilities
The library covers the entire e-commerce lifecycle, from strategic planning to operational execution:
*   **Strategic Growth**: Diagnosing business health via unit economics and building 90-day roadmaps [README.md:59-60]().
*   **Marketing & Ads**: Planning cross-platform PPC (Google, Meta, TikTok) and building automated email flows [README.md:65-72]().
*   **Listing Optimization**: Generating SEO-optimized product descriptions and titles for multiple marketplaces [README.md:74-75]().
*   **Operational Intelligence**: Calculating profit margins, tracking competitors, and monitoring brand protection [README.md:85-108]().

---

### System Architecture: From Natural Language to Skill Execution

The following diagram illustrates how a user's natural language request is processed by an AI agent using the skill definitions within the codebase.

**Diagram: Skill Execution Lifecycle**
```mermaid
graph TD
    User["User Prompt (e.g., 'How do I grow my Shopify store?')"] --> Agent["AI Agent (Claude Code / Cursor / OpenClaw)"]
    
    subgraph "Code Entity Space: Skill Definition"
        Manifest["SKILL.md (e.g., ecommerce-growth-strategy/SKILL.md)"]
        YAML["YAML Frontmatter (Metadata/Name/Description)"]
        Workflow["Execution Workflow (Steps 1-4)"]
        Modes["Modes (Mode A: Build / Mode B: Optimize)"]
    end

    Agent -- "Matches Intent to" --> Manifest
    Manifest -- "Defines" --> YAML
    Manifest -- "Directs" --> Workflow
    Workflow -- "Triggers" --> Modes
    
    Modes -- "Step 1: Extraction" --> Logic["Logic & Frameworks (e.g., Ansoff Matrix, ROAS Formulas)"]
    Logic -- "Step 3: Research" --> Tools["web_search / web_fetch"]
    Tools -- "Step 4: Synthesis" --> Final["Expert Report / Action Plan"]
```
Sources: [README.md:47-51](), [ecommerce-ppc-strategy-planner/SKILL.md:1-23](), [product-description-generator/SKILL.md:1-28]()

---

### Navigating the Skill Library

The library is organized into functional domains, each containing a suite of related skills.

| Domain | Key Skills | Primary Purpose |
| :--- | :--- | :--- |
| **Strategy & Growth** | `ecommerce-growth-strategy`, `cross-border-ecommerce` | High-level planning and market expansion. |
| **Marketing & PPC** | `ecommerce-ppc-strategy-planner`, `ecommerce-email-marketing-builder` | Traffic acquisition and customer retention. |
| **Content & SEO** | `product-description-generator`, `ecommerce-content-marketing` | Organic visibility and conversion optimization. |
| **Profit & Analysis** | `profit-margin-calculator-amazon`, `amazon-review-checker` | Financial health and competitive intelligence. |
| **Brand & Operations** | `brand-protection-amazon`, `warehouse-optimization` | Risk mitigation and supply chain efficiency. |

Sources: [README.md:57-123]()

---

### Technical Integration: Linking Intent to Code Entities

The skills operate by mapping specific e-commerce frameworks to structured prompts. For example, the `ecommerce-ppc-strategy-planner` uses financial formulas to determine ad spend.

**Diagram: PPC Strategy Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Intent"
        Req["'Plan my ad budget'"]
    end

    subgraph "Code Entity: ecommerce-ppc-strategy-planner/SKILL.md"
        Step1["Step 1: Extract Product/Margin"]
        Step2["Step 2: Identify Gaps"]
        Logic["ROAS Financial Framework"]
        Formula["Break-even ROAS = 1 / Profit Margin"]
    end

    Req --> Step1
    Step1 --> Step2
    Step2 --> Logic
    Logic --> Formula
```
Sources: [ecommerce-ppc-strategy-planner/SKILL.md:64-127]()

---

### Wiki Navigation

This wiki is structured to help you both use existing skills and understand their underlying architecture:

*   **[Getting Started — Installation & Usage](#1.1)**: Learn how to install the library via `npx skills add` and use it with your preferred AI agent. Covers the "One Follow-up" pattern and Mode A/B usage.
*   **[Skill Architecture — How SKILL.md Files Work](#1.2)**: A deep dive into the four-step lifecycle (Extraction, Gap Identification, Research, Synthesis) and how the YAML manifest controls agent behavior.
*   **Growth & Strategy Skills**: Detailed guides on business diagnosis and cross-border expansion.
*   **Marketing & Advertising Skills**: Deep dives into PPC, email automation, and content strategy.
*   **Listing Optimization & SEO Skills**: Reference for platform-specific SEO (Etsy, Amazon, etc.) and product description generation.
*   **Platform-Specific Skill Collections**: Complete catalogues for Shopify, Etsy, TikTok Shop, eBay, and Walmart.
*   **Pricing & Profitability Skills**: Tools for margin calculation and competitor intelligence.
*   **Operations & Supply Chain Skills**: Guides for warehouse optimization and inventory management.
*   **Brand Protection & Monitoring Skills**: Frameworks for IP enforcement and reputation management.
*   **Monitoring & Technical Skills**: Infrastructure monitoring and technical SEO tools.
*   **Glossary**: Definitions of terms and frameworks used throughout the codebase.

For details on how to get running immediately, see **[Getting Started — Installation & Usage](#1.1)**.

---

# Page: Getting Started — Installation & Usage

# Getting Started — Installation & Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This page provides a technical guide for installing and deploying the eCommerce-Skills library. It covers the CLI-based installation process, integration with various AI agent environments, and the structural manifest format that governs skill execution.

## 1. Installation via CLI

The eCommerce-Skills library is distributed as a collection of specialized markdown manifests that can be injected into any "Skills-compatible" AI agent. The primary method for installation is via the `npx skills` command-line interface.

### Global Installation
To install the entire suite of 142 skills into your global agent environment:
```bash
npx skills add nexscope-ai/eCommerce-Skills -g
```
[README.md:23-27]()

### Specific Skill Installation
To minimize context window usage, you can install individual skills by name:
```bash
npx skills add nexscope-ai/eCommerce-Skills --skill <skill-name> -g
```
[README.md:29-33]()

**Example: Growth Strategy Skill**
```bash
npx skills add nexscope-ai/eCommerce-Skills --skill ecommerce-growth-strategy -g
```
[README.md:35-39]()

### Technical Requirements
- **Node.js/npm**: Required to run the `npx` installer.
- **Agent Compatibility**: Supports **OpenClaw**, **Claude Code**, **Cursor**, **Windsurf**, and **Codex**.
- **No API Keys**: Skills are plain-text instruction sets; they do not require external API credentials for basic operation.

Sources: [README.md:15-39](), [README.md:47-51]()

---

## 2. The SKILL.md Manifest Format

Each skill is defined by a `SKILL.md` file. This file acts as a system prompt extension that provides the LLM with domain-specific logic, workflow constraints, and data extraction patterns.

### YAML Frontmatter
Every `SKILL.md` begins with a YAML block that defines the skill's identity for the agent's registry.
- `name`: The unique identifier used in `npx skills add`.
- `description`: A high-level summary used by the agent to decide when to activate the skill.
- `metadata`: Contains UI-specific data like emojis and categories.

[ecommerce-ppc-strategy-planner/SKILL.md:1-5](), [ecommerce-email-marketing-builder/SKILL.md:1-8]()

### Mode A/B Architecture
Most skills implement a dual-mode pattern to handle different user intents (Creation vs. Optimization).

| Mode | Pattern | Typical Input | Typical Output |
| :--- | :--- | :--- | :--- |
| **Mode A** | **Build/Create** | Raw product specs, brand info | New strategy, copy, or roadmap |
| **Mode B** | **Optimize/Audit** | Existing URLs, performance data | Gap analysis, reallocation, improvements |

[ecommerce-ppc-strategy-planner/SKILL.md:17-22](), [product-description-generator/SKILL.md:23-28]()

### The One Follow-up Pattern
To ensure high-quality output without overwhelming the user, skills are programmed to follow a specific interaction flow:
1. **Extraction**: Parse the initial user prompt for available variables.
2. **Gap Identification**: Compare extracted data against "Critical Info" requirements.
3. **The One Follow-up**: Ask for all missing critical items in a single, often multiple-choice, message.

[ecommerce-ppc-strategy-planner/SKILL.md:64-86](), [ecommerce-email-marketing-builder/SKILL.md:57-68]()

Sources: [ecommerce-ppc-strategy-planner/SKILL.md:1-118](), [product-description-generator/SKILL.md:1-93](), [ecommerce-email-marketing-builder/SKILL.md:1-118]()

---

## 3. Data Flow & Execution Lifecycle

The following diagrams illustrate how a user's natural language request is transformed into a structured e-commerce output through the skill's internal logic.

### Skill Activation and Data Extraction
This diagram shows how the system bridges a natural language prompt to the internal `SKILL.md` logic components.

Title: Prompt-to-Skill Mapping Lifecycle
```mermaid
graph TD
    UserPrompt["User Natural Language Prompt"] -->|Activated by| Description["SKILL.md 'description' field"]
    Description -->|Triggers| ExtractionStep["Step 1: Extract from Prompt"]
    
    subgraph "Internal SKILL.md Logic"
        ExtractionStep -->|Identifies| ModeSelection{"Mode Selection (A or B?)"}
        ModeSelection -->|A: Create| CriticalInfoA["Critical Info Requirements"]
        ModeSelection -->|B: Optimize| CriticalInfoB["Critical Info Requirements"]
        
        CriticalInfoA -->|Missing Data| OneFollowUp["'Step 3: One follow-up' logic"]
        CriticalInfoB -->|Missing Data| OneFollowUp
    end
    
    OneFollowUp -->|User Response| Synthesis["Final Output Generation"]
```
Sources: [ecommerce-ppc-strategy-planner/SKILL.md:64-106](), [product-description-generator/SKILL.md:97-101](), [ecommerce-email-marketing-builder/SKILL.md:57-118]()

### Research and Synthesis Workflow
This diagram illustrates the "Code Entity Space" where the skill interacts with web tools (like `web_fetch` or `web_search`) to gather competitive intelligence.

Title: Competitive Intelligence Data Flow
```mermaid
graph LR
    subgraph "External Tools"
        WF["web_fetch (URL)"]
        WS["web_search (Query)"]
    end

    subgraph "SKILL.md Processing"
        Step2["'Step 2: Gather Keywords'"]
        Step3["'Step 3: Score and Prioritize'"]
        
        Step2 -->|Fetch Competitors| WF
        Step2 -->|Fallback/Discovery| WS
        
        WF -->|Extract Content| Step3
        WS -->|Extract Content| Step3
    end

    subgraph "Output Components"
        Step3 -->|High Score| Primary["Primary Keywords (Title)"]
        Step3 -->|Mid Score| Secondary["Secondary Keywords (Bullets)"]
        Step3 -->|Low Score| Backend["Backend Terms (Tags)"]
    end
```
Sources: [product-description-generator/SKILL.md:113-173](), [ecommerce-content-marketing/SKILL.md:139-170]()

---

## 4. Usage Examples

### PPC Strategy Planning
Users can trigger the `ecommerce-ppc-strategy-planner` by providing budget and margin details.
- **Input**: "I sell handmade candles on Shopify. Price $34, cost $8. Monthly ad budget $2,000. Help me plan." [ecommerce-ppc-strategy-planner/SKILL.md:40-42]()
- **Internal Logic**: The skill calculates **Break-even ROAS** ($1 \div \text{Margin}$) and recommends platforms based on **Buyer behavior type** (Search vs. Visual vs. Demo). [ecommerce-ppc-strategy-planner/SKILL.md:108-135]()

### Email Automation Setup
The `ecommerce-email-marketing-builder` manages 10 core flows.
- **Input**: "I'm launching a Shopify store selling dog treats. Using Klaviyo, 500 subscribers." [ecommerce-email-marketing-builder/SKILL.md:28-31]()
- **Internal Logic**: It recommends an ESP based on list size (e.g., Omnisend for <2,500) and generates a flow diagram (Trigger → Delay → Split → Email). [ecommerce-email-marketing-builder/SKILL.md:120-149]()

### Product Listing Generation
The `product-description-generator` uses a scoring system (1-9 points) to prioritize keywords.
- **Input**: "Create a listing for my yoga mat on eBay UK. Competitor: [URL]." [product-description-generator/SKILL.md:46-51]()
- **Internal Logic**: It assigns keywords to **🔴 Primary**, **🟡 Secondary**, or **🟢 Tertiary** tiers based on Frequency, Relevance, and Opportunity. [product-description-generator/SKILL.md:157-173]()

Sources: [ecommerce-ppc-strategy-planner/SKILL.md:36-60](), [ecommerce-email-marketing-builder/SKILL.md:24-53](), [product-description-generator/SKILL.md:44-68]()

---

# Page: Skill Architecture — How SKILL.md Files Work

# Skill Architecture — How SKILL.md Files Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



This page provides a deep technical dive into the internal structure and execution logic of `SKILL.md` files. These files serve as the "brain" for AI agents, transforming raw LLMs into specialized e-commerce experts without requiring external API integrations or complex codebases.

## 1. The Anatomy of a SKILL.md File

Each skill is defined by a single `SKILL.md` file located within its own directory (e.g., `ecommerce-ppc-strategy-planner/SKILL.md`). The file is divided into two primary sections: the YAML Frontmatter (metadata) and the Instruction Body (logic).

### YAML Metadata Fields
The YAML block at the top of the file defines the identity and categorization of the skill.

| Field | Purpose | Example |
| :--- | :--- | :--- |
| `name` | Unique identifier for the skill used by the `npx skills` installer. | `ecommerce-ppc-strategy-planner` |
| `description` | A high-level summary of capabilities, modes, and supported platforms. | "Cross-platform PPC strategy planner..." |
| `metadata` | Contains UI-specific data like `emoji` and `category` for marketplace rendering. | `{"nexscope":{"emoji":"📊","category":"ecommerce"}}` |
| `version` | (Optional) Tracks the iteration of the skill logic. | `1.0.0` |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:1-5](), [product-description-generator/SKILL.md:1-5]()

---

## 2. The Four-Step Execution Lifecycle

The core of every skill is a standardized four-step lifecycle. This ensures that the AI agent does not "hallucinate" a response immediately but instead follows a rigorous diagnostic path.

### Lifecycle Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input Prompt"]
    end

    subgraph "Skill Execution Lifecycle (Code Logic)"
        Step1["Step 1: Extraction (Entity Parsing)"]
        Step2["Step 2: Gap Identification"]
        Step3["Step 3: One Follow-up Pattern"]
        Step4["Step 4: Synthesis & Output"]
    end

    UserPrompt --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    style Step1 stroke-dasharray: 5 5
    style Step2 stroke-dasharray: 5 5
    style Step3 stroke-dasharray: 5 5
    style Step4 stroke-dasharray: 5 5
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:64-118](), [ecommerce-email-marketing-builder/SKILL.md:57-156]()

### Step-by-Step Implementation Detail

1.  **Extraction:** The skill instructs the LLM to parse specific entities from the user's prompt (e.g., `product_type`, `price`, `margins`, `budget`). [ecommerce-ppc-strategy-planner/SKILL.md:66-66]()
2.  **Gap Identification:** The LLM compares extracted data against a "Critical Info" table. If `Mode A` (Build) is detected, it checks for price and budget; if `Mode B` (Optimize), it checks for ROAS/CPA data. [ecommerce-ppc-strategy-planner/SKILL.md:68-83]()
3.  **Research (One Follow-up):** To minimize friction, skills are restricted to **one** follow-up interaction. The instructions provide exact templates for these questions, often using multiple-choice (a/b/c) to simplify the user's reply. [ecommerce-email-marketing-builder/SKILL.md:65-118]()
4.  **Synthesis:** The final output combines user data with embedded frameworks (e.g., Ansoff Matrix, ROAS formulas). If data is still missing, the skill uses "Category Benchmarks" marked with a ⚠️ symbol. [ecommerce-ppc-strategy-planner/SKILL.md:114-118]()

---

## 3. Mode A/B Patterns

Most skills implement a dual-mode architecture to handle different business stages.

*   **Mode A (Build/Create):** For users starting from scratch. Focuses on research, competitor analysis, and initial setup. [product-description-generator/SKILL.md:97-177]()
*   **Mode B (Optimize/Audit):** For users with existing data. Focuses on gap analysis, performance auditing, and iterative improvement. [product-description-generator/SKILL.md:181-200]()

### Logic Branching Diagram

```mermaid
flowchart LR
    Start["User Prompt"] --> DetectMode{"Detect Mode"}
    
    DetectMode -- "No existing listing/data" --> ModeA["Mode A: Create/Build"]
    DetectMode -- "URL or existing copy provided" --> ModeB["Mode B: Optimize/Audit"]
    
    subgraph "Mode A: Logic Space"
        A1["web_search: Competitors"]
        A2["Keyword Scoring (1-9 pts)"]
        A3["Tiered Prioritization"]
    end
    
    subgraph "Mode B: Logic Space"
        B1["web_fetch: Current Listing"]
        B2["Gap Analysis"]
        B3["Rewrite vs Original"]
    end
    
    ModeA --> A1
    ModeB --> B1
```
**Sources:** [product-description-generator/SKILL.md:23-30](), [ecommerce-content-marketing/SKILL.md:17-23]()

---

## 4. Technical Infrastructure: Cache & Tests

The repository includes hidden infrastructure to ensure skill reliability and performance.

### Skill Cache
The `.skill-cache/` directory (ignored by git) stores temporary data during local development and agent execution to prevent redundant `web_fetch` calls. [ .gitignore:51-51]()

### Test Infrastructure (`evals.json`)
Skills like `warehouse-optimization` include an `evals/evals.json` file. This is used by automated CI/CD pipelines to verify that the skill's logic correctly handles specific prompts.

| Key | Description |
| :--- | :--- |
| `id` | Unique test case ID. |
| `prompt` | The simulated user input (e.g., "My IPI score dropped to 450"). |
| `expected_output` | Keywords or frameworks that MUST be present in the AI's response. |

**Sources:** [warehouse-optimization/evals/evals.json:1-35]()

---

## 5. Implementation Example: The ROAS Framework

Skills often embed mathematical logic directly into the markdown instructions to guide the LLM's calculations.

```markdown
### Break-even ROAS Formula
Break-even ROAS = 1 ÷ Profit Margin

| Profit Margin | Break-even ROAS |
| :--- | :--- |
| 25% | 4.0x |
| 50% | 2.0x |
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:126-135]()

### Data Flow: From Prompt to Financial Output

```mermaid
sequenceDiagram
    participant U as User
    participant S as SKILL.md Logic
    participant LLM as LLM Engine
    
    U->>LLM: "I sell $34 candles, cost is $8."
    LLM->>S: Apply Extraction Step
    S-->>LLM: Identify Margin: 76.5%
    LLM->>S: Apply Step 2 (Gap Check)
    S-->>LLM: Missing: Monthly Budget?
    LLM->>U: "What is your monthly budget?"
    U->>LLM: "$2,000"
    LLM->>S: Apply Step 4 (Synthesis)
    S-->>LLM: Calculate Break-even ROAS (1.31x)
    LLM->>U: Final Strategy Report with 1.31x Target
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:64-118](), [ecommerce-ppc-strategy-planner/SKILL.md:150-155]()

---

# Page: Growth & Strategy Skills

# Growth & Strategy Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cross-border-ecommerce/SKILL.md](cross-border-ecommerce/SKILL.md)
- [ecommerce-growth-strategy/SKILL.md](ecommerce-growth-strategy/SKILL.md)
- [ecommerce-marketing-strategy-builder/SKILL.md](ecommerce-marketing-strategy-builder/SKILL.md)

</details>



The Growth & Strategy layer of the eCommerce-Skills library provides high-level diagnostic and planning capabilities. These skills are designed to sit above tactical execution, helping merchants and developers identify business bottlenecks, evaluate expansion opportunities, and coordinate multi-channel marketing efforts.

## Strategic Hierarchy

The library organizes strategy into three primary domains: **Diagnosis & Roadmap**, **Global Expansion**, and **Omnichannel Coordination**. These skills interact to move a business from its current state to a defined growth target using data-driven frameworks like the Ansoff Matrix and Unit Economics analysis.

### System Overview Diagram
This diagram illustrates how the strategic skills interact with each other and the external business data provided by the user.

```mermaid
graph TD
    subgraph "Strategic Layer"
        GS["ecommerce-growth-strategy"]
        CB["cross-border-ecommerce"]
        MSB["ecommerce-marketing-strategy-builder"]
    end

    subgraph "Execution Layer"
        PPC["ecommerce-ppc-strategy-planner"]
        EM["ecommerce-email-marketing-builder"]
        SEO["product-page-seo"]
    end

    User(["User Input / Business Data"]) --> GS
    GS -- "Identifies Expansion Need" --> CB
    GS -- "Identifies Marketing Gap" --> MSB
    MSB -- "Generates Briefs" --> PPC
    MSB -- "Defines Flows" --> EM
    MSB -- "Sets Keywords" --> SEO
    
    CB -- "Market Specific SEO" --> SEO
```
**Sources:** [ecommerce-growth-strategy/SKILL.md:14-18](), [ecommerce-marketing-strategy-builder/SKILL.md:28-33]()

---

## 2.1 E-Commerce Growth Strategy Skill
The `ecommerce-growth-strategy` skill acts as the primary diagnostic tool. It evaluates the health of an e-commerce business using unit economics and identifies which of the five growth levers (Traffic, Conversion, AOV, Retention, Expansion) will yield the highest ROI.

*   **Diagnosis:** Calculates LTV:CAC ratios, Contribution Margin, and Payback Periods [ecommerce-growth-strategy/SKILL.md:132-137]().
*   **Frameworks:** Utilizes an e-commerce-adapted Ansoff Matrix to categorize growth into Market Penetration, Channel Expansion, Product Expansion, or Diversification [ecommerce-growth-strategy/SKILL.md:146-150]().
*   **Output:** Generates a prioritized 90-day growth roadmap based on an Impact vs. Effort matrix [ecommerce-growth-strategy/SKILL.md:153-158]().

For details, see [E-Commerce Growth Strategy Skill](#2.1).

**Sources:** [ecommerce-growth-strategy/SKILL.md:2-3](), [ecommerce-growth-strategy/SKILL.md:49-58]()

---

## 2.2 Cross-Border E-Commerce Expansion Skill
The `cross-border-ecommerce` skill manages the complexity of international scaling. It focuses on the "6 Pillars" of expansion: Market Selection, Logistics, Compliance, Payments, Localization, and Risk Management.

*   **Market Selection Matrix:** Scores target countries across 8 weighted dimensions, including e-commerce penetration and regulatory complexity [cross-border-ecommerce/SKILL.md:167-175]().
*   **Compliance & Tax:** Provides country-specific guides for EU VAT/IOSS, UK VAT, and US Sales Tax [cross-border-ecommerce/SKILL.md:46-47]().
*   **Landed Cost Framework:** Analyzes the margin impact of duties, taxes, and international shipping [cross-border-ecommerce/SKILL.md:50-51]().

For details, see [Cross-Border E-Commerce Expansion Skill](#2.2).

**Sources:** [cross-border-ecommerce/SKILL.md:2-3](), [cross-border-ecommerce/SKILL.md:44-54]()

---

## 2.3 Marketing Strategy Builder & Omnichannel Skills
The `ecommerce-marketing-strategy-builder` is a full-stack coordinator that builds omnichannel plans. It bridges the gap between high-level growth goals and specific channel execution.

*   **Omnichannel Coordination:** Allocates budgets across Paid Ads, SEO, Email/SMS, and Influencer channels based on business stage benchmarks [ecommerce-marketing-strategy-builder/SKILL.md:144-150]().
*   **Audience Personas:** Develops target demographics and pain points to inform creative direction [ecommerce-marketing-strategy-builder/SKILL.md:22-23]().
*   **Platform Support:** Coordinates strategies across Shopify, Amazon, Etsy, and TikTok Shop [ecommerce-marketing-strategy-builder/SKILL.md:3-8]().

For details, see [Marketing Strategy Builder & Omnichannel Skills](#2.3).

**Sources:** [ecommerce-marketing-strategy-builder/SKILL.md:22-33](), [ecommerce-marketing-strategy-builder/SKILL.md:153-155]()

---

## Technical Mapping: Logic to Frameworks
This diagram maps the internal logic steps defined in the `SKILL.md` files to the strategic frameworks they employ.

```mermaid
graph LR
    subgraph "Code Execution Steps"
        S1["Step 1: Extraction"]
        S2["Step 2: Gap Identification"]
        S3["Step 3: Scoring/Diagnosis"]
        S4["Step 4: Roadmap Synthesis"]
    end

    subgraph "Strategic Entities"
        UE["Unit Economics Engine"]
        AM["Ansoff Matrix"]
        MSM["Market Selection Matrix"]
        GOM["Growth Opportunity Matrix"]
    end

    S3 -- "Calculates LTV/CAC" --> UE
    S3 -- "Categorizes Path" --> AM
    S3 -- "Weights Dimensions" --> MSM
    S4 -- "Prioritizes Tasks" --> GOM
```
**Sources:** [ecommerce-growth-strategy/SKILL.md:129-158](), [cross-border-ecommerce/SKILL.md:139-157]()

### Key Performance Benchmarks (2025-2026)
The strategy skills use the following internal benchmarks to evaluate business health:

| Metric | Healthy Benchmark | Source |
| :--- | :--- | :--- |
| **LTV:CAC Ratio** | 3:1 or higher | [ecommerce-growth-strategy/SKILL.md:135]() |
| **Email ROI** | $36-$40 per $1 spent | [ecommerce-marketing-strategy-builder/SKILL.md:134]() |
| **Marketing Budget** | 7-12% of Revenue (Growing stage) | [ecommerce-marketing-strategy-builder/SKILL.md:148]() |
| **SEO ROI** | ~$7.48 per $1 spent | [ecommerce-marketing-strategy-builder/SKILL.md:136]() |

**Sources:** [ecommerce-growth-strategy/SKILL.md:132-137](), [ecommerce-marketing-strategy-builder/SKILL.md:132-150]()

---

# Page: E-Commerce Growth Strategy Skill

# E-Commerce Growth Strategy Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecommerce-growth-strategy/SKILL.md](ecommerce-growth-strategy/SKILL.md)

</details>



The `ecommerce-growth-strategy` skill serves as the high-level strategic advisor within the Nexscope AI ecosystem. It is designed to diagnose business health, identify growth bottlenecks, and generate a prioritized 90-day execution roadmap. While other skills focus on tactical execution (e.g., PPC management or SEO), this skill operates at the strategy layer to determine **what** a business should do next and **why** [ecommerce-growth-strategy/SKILL.md:14-14]().

## Diagnosis-to-Roadmap Lifecycle

The skill follows a structured four-step execution lifecycle to move from raw user data to a strategic plan.

### 1. Data Extraction & Gap Identification
The system first extracts core business parameters from the initial user prompt, including product category, current platforms, revenue stage, and specific goals [ecommerce-growth-strategy/SKILL.md:64-70]().

### 2. The One Follow-up Pattern
To minimize friction while maximizing data density, the skill uses a standardized "One Follow-up" prompt. This prompt asks for missing details across seven categories: business stage, growth bottlenecks, marketing channels, growth direction preference, budget, unit economics (AOV, Margin, LTV), and competitors [ecommerce-growth-strategy/SKILL.md:71-127]().

### 3. Business Health Diagnosis
Using the provided metrics, the skill calculates the "Growth Equation" and "Unit Economics Health Check."

**The Growth Equation:**
`Revenue = Traffic × Conversion Rate × AOV × Purchase Frequency` [ecommerce-growth-strategy/SKILL.md:140-140]()

**Unit Economics Health Check:**
| Metric | Calculation / Definition |
| :--- | :--- |
| **LTV** | $AOV \times Purchase Frequency \times Customer Lifespan \times Gross Margin$ |
| **LTV:CAC Ratio** | Lifetime Value divided by Customer Acquisition Cost |
| **Contribution Margin** | $Revenue - (COGS + Shipping + Processing + Packaging + Returns)$ |
| **Payback Period** | $CAC \div (AOV \times Margin)$ |

Sources: [ecommerce-growth-strategy/SKILL.md:132-140]()

### 4. Strategy Synthesis & Roadmap
The final stage maps opportunities to the Ansoff Matrix and generates a 90-day roadmap divided into three 30-day sprints [ecommerce-growth-strategy/SKILL.md:162-175]().

---

## Strategic Frameworks

The skill utilizes two primary frameworks to categorize and prioritize growth initiatives.

### The 5 Growth Levers
The skill evaluates opportunities across five specific levers to identify where a 20% improvement yields the highest ROI [ecommerce-growth-strategy/SKILL.md:50-50](), [ecommerce-growth-strategy/SKILL.md:142-142]():
1. **Traffic:** Increasing the volume of qualified visitors.
2. **Conversion:** Reducing friction in the buying journey.
3. **AOV (Average Order Value):** Increasing the basket size per transaction.
4. **Retention:** Increasing repeat purchase frequency and LTV.
5. **Expansion:** Entering new channels or product categories.

### E-Commerce Ansoff Matrix
This matrix guides the "Growth Direction" by weighing risk against market familiarity [ecommerce-growth-strategy/SKILL.md:144-150]().

| | Existing Products | New Products |
| :--- | :--- | :--- |
| **Existing Markets** | **Penetrate:** Optimize conversion, AOV, and retention. | **Product Expansion:** Adjacent categories, bundles, subscriptions. |
| **New Markets** | **Channel Expansion:** New platforms (Amazon, TikTok Shop), new countries. | **Diversification:** New products in new markets (Highest Risk). |

Sources: [ecommerce-growth-strategy/SKILL.md:50-51](), [ecommerce-growth-strategy/SKILL.md:144-150]()

---

## Implementation & Data Flow

The following diagrams illustrate how the skill processes natural language input into structured strategic output.

### Logic Flow: Natural Language to Strategy
This diagram shows how the user's business context is transformed into the Growth Opportunity Matrix.

```mermaid
graph TD
    UserPrompt["User Prompt (Revenue, Platform, Goals)"] --> Step1["Step 1: Extract Business Stage"]
    Step1 --> Step2["Step 2: Follow-up (Key Numbers: AOV, Margin, CAC)"]
    Step2 --> Step3["Step 3: Health Check (Unit Economics Calculation)"]
    
    subgraph "Internal Strategy Engine"
        Step3 --> Ansoff["Ansoff Matrix Analysis"]
        Ansoff --> LeverAnalysis["5 Growth Levers Evaluation"]
        LeverAnalysis --> PriorityMatrix["Growth Opportunity Matrix (Impact vs Effort)"]
    end
    
    PriorityMatrix --> Roadmap["90-Day Roadmap (Month 1-3)"]
    Roadmap --> SkillLinks["Cross-Skill Linking (e.g., ecommerce-marketing-strategy-builder)"]
```
Sources: [ecommerce-growth-strategy/SKILL.md:62-178]()

### Entity Mapping: Strategic Frameworks to Code Concepts
This diagram bridges the strategic concepts mentioned in `SKILL.md` to the operational logic the AI follows.

```mermaid
graph LR
    subgraph "Natural Language Space"
        GrowthGoal["Growth Goal"]
        Bottleneck["Bottleneck (e.g., 'Low Conversion')"]
        Channels["Current Channels"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        direction TB
        Step_3_Diagnosis["Step 3: Diagnose current state"]
        Growth_Equation["Revenue = Traffic * CR * AOV * Freq"]
        Ansoff_Matrix["Ansoff Matrix Quadrants"]
        Roadmap_Structure["90-day growth roadmap"]
    end

    GrowthGoal --> Step_3_Diagnosis
    Bottleneck --> Growth_Equation
    Channels --> Ansoff_Matrix
    Step_3_Diagnosis --> Roadmap_Structure
```
Sources: [ecommerce-growth-strategy/SKILL.md:129-175]()

---

## Multichannel Readiness Assessment

A core capability of the skill is determining when a business is ready to expand beyond its primary platform. It evaluates readiness for the following platforms [ecommerce-growth-strategy/SKILL.md:20-20](), [ecommerce-growth-strategy/SKILL.md:53-53]():

*   **Amazon:** Focused on search-intent volume and FBA logistics readiness.
*   **TikTok Shop:** Focused on content creation capacity and viral potential.
*   **Walmart:** Focused on established US-based brands with existing traction.
*   **Etsy:** Focused on unique, handmade, or vintage product fit.
*   **DTC (Shopify/WooCommerce):** Focused on brand ownership and first-party data (Email/SMS) maturity.

The assessment uses a **Growth Opportunity Matrix** to rank expansion efforts based on a 1-5 scale of Impact vs. Effort [ecommerce-growth-strategy/SKILL.md:151-158]().

| Opportunity | Impact (1-5) | Effort (1-5) | Priority |
| :--- | :---: | :---: | :---: |
| Add email abandoned cart flow | 5 | 2 | 🔴 High |
| Expand to Amazon | 4 | 4 | 🟡 Medium |
| Launch subscription model | 3 | 5 | 🟢 Low |

Sources: [ecommerce-growth-strategy/SKILL.md:53-57](), [ecommerce-growth-strategy/SKILL.md:151-158]()

---

# Page: Cross-Border E-Commerce Expansion Skill

# Cross-Border E-Commerce Expansion Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cross-border-ecommerce/SKILL.md](cross-border-ecommerce/SKILL.md)

</details>



The `cross-border-ecommerce` skill serves as a strategic advisor for international e-commerce expansion. It is designed to guide sellers through the complexities of global scaling by scoring target markets, calculating landed costs, navigating tax compliance (VAT/IOSS/Nexus), and architecting fulfillment routes. It functions as an orchestration layer that connects high-level strategy to market-specific execution skills [cross-border-ecommerce/SKILL.md:10-15]().

## The 6 Pillars Architecture

The skill is built upon six foundational pillars that categorize the technical and operational requirements of international expansion [cross-border-ecommerce/SKILL.md:163-164]().

1.  **Market Selection & Prioritization**: Data-driven ranking of potential regions [cross-border-ecommerce/SKILL.md:165-166]().
2.  **Tax & Compliance**: Legal frameworks including EU VAT, UK VAT, and US Sales Tax [cross-border-ecommerce/SKILL.md:204-205]().
3.  **Logistics & Fulfillment**: Routing logic for getting products to international customers [cross-border-ecommerce/SKILL.md:246-247]().
4.  **Payments & Localization**: Currency management and local payment method adoption [cross-border-ecommerce/SKILL.md:310-311]().
5.  **Marketing & Channel Strategy**: Adapting brand presence to local consumer behavior [cross-border-ecommerce/SKILL.md:364-365]().
6.  **Operations & Customer Service**: Managing returns, support, and language barriers [cross-border-ecommerce/SKILL.md:394-395]().

**Sources:** [cross-border-ecommerce/SKILL.md:163-404]()

## Market Selection Matrix

The skill utilizes a composite scoring system to rank target markets. Each market is evaluated on eight weighted dimensions [cross-border-ecommerce/SKILL.md:167-170]().

| Dimension | Weight | Description |
| :--- | :---: | :--- |
| **Market Size** | 20% | Total e-commerce revenue and category-specific demand [cross-border-ecommerce/SKILL.md:171-171](). |
| **Competition** | 15% | Saturation of local vs. international sellers [cross-border-ecommerce/SKILL.md:173-173](). |
| **Regulatory Complexity** | 15% | Difficulty of tax, customs, and product compliance [cross-border-ecommerce/SKILL.md:174-174](). |
| **Logistics Infrastructure** | 15% | Quality of last-mile delivery and 3PL availability [cross-border-ecommerce/SKILL.md:175-175](). |
| **E-commerce Penetration** | 10% | Percentage of retail occurring online [cross-border-ecommerce/SKILL.md:172-172](). |
| **Payment Ecosystem** | 10% | Ease of local payment integration [cross-border-ecommerce/SKILL.md:176-176](). |
| **Cultural Distance** | 10% | Language barriers and consumer behavior alignment [cross-border-ecommerce/SKILL.md:177-177](). |
| **IP Protection** | 5% | Strength of trademark and brand enforcement [cross-border-ecommerce/SKILL.md:178-178](). |

**Sources:** [cross-border-ecommerce/SKILL.md:167-179]()

## Landed Cost Calculator

A critical component of the skill is the **Landed Cost Calculator**, which determines the true margin impact of international sales [cross-border-ecommerce/SKILL.md:50-50]().

### The Formula
The skill calculates the final cost per unit using the following logic:
`Landed Cost = COGS + International Freight + Customs Duties + Import VAT/GST + Brokerage Fees + Last-Mile Delivery` [cross-border-ecommerce/SKILL.md:288-295]().

### Margin Impact Analysis
The skill evaluates three pricing scenarios:
1.  **Absorption**: Seller keeps domestic price and absorbs extra costs (lower margin) [cross-border-ecommerce/SKILL.md:298-298]().
2.  **Pass-through**: Seller adds all cross-border costs to the customer price (potential conversion drop) [cross-border-ecommerce/SKILL.md:299-299]().
3.  **Hybrid**: Strategic price adjustment combined with logistics optimization [cross-border-ecommerce/SKILL.md:300-300]().

**Sources:** [cross-border-ecommerce/SKILL.md:288-305]()

## Fulfillment Model Routing

The skill routes users toward specific fulfillment models based on volume, product weight, and target market [cross-border-ecommerce/SKILL.md:248-249]().

### Decision Logic: Code to Strategy Mapping

```mermaid
graph TD
    A["User Input: Product & Market"] --> B{"Volume & Weight?"}
    B -- "Low Volume / Light" --> C["Model: Direct-to-Consumer (DTC) Shipping"]
    B -- "High Volume / Heavy" --> D{"Platform?"}
    
    D -- "Amazon" --> E["Model: FBA Global (NARF / Pan-EU)"]
    D -- "Shopify/Independent" --> F["Model: Regional 3PL Hub"]
    
    C --> G["Skill Output: Carrier Selection (DHL/UPS/FedEx)"]
    E --> H["Skill Output: Inventory Placement Strategy"]
    F --> I["Skill Output: Localized Warehouse Recommendations"]
```

### Fulfillment Models Comparison
| Model | Speed | Cost | Complexity | Best For |
| :--- | :--- | :--- | :--- | :--- |
| **Direct Ship** | Slow (7-14 days) | High per unit | Low | Testing new markets [cross-border-ecommerce/SKILL.md:251-255](). |
| **Regional 3PL** | Fast (1-3 days) | Low per unit | High | Scaled markets (UK/DE/AU) [cross-border-ecommerce/SKILL.md:256-260](). |
| **Platform (FBA/WFS)** | Fastest | Moderate | Medium | Amazon/Walmart sellers [cross-border-ecommerce/SKILL.md:261-265](). |
| **Consolidation** | Medium | Medium | Medium | Shipping multiple orders at once [cross-border-ecommerce/SKILL.md:266-270](). |

**Sources:** [cross-border-ecommerce/SKILL.md:248-275]()

## Compliance Sub-systems

The skill provides specific technical guides for major economic zones [cross-border-ecommerce/SKILL.md:46-46]().

*   **EU VAT & IOSS**: Guidance on the Import One-Stop Shop (IOSS) for orders under €150 and standard VAT registration for local warehousing [cross-border-ecommerce/SKILL.md:210-215]().
*   **UK VAT**: Post-Brexit requirements for HMRC registration and the £135 threshold [cross-border-ecommerce/SKILL.md:216-220]().
*   **US Sales Tax (Nexus)**: Identifying economic nexus triggers across different states for international entities [cross-border-ecommerce/SKILL.md:221-225]().
*   **APAC (JP/AU)**: Consumption tax (JCT) for Japan and GST requirements for Australia [cross-border-ecommerce/SKILL.md:226-235]().

**Sources:** [cross-border-ecommerce/SKILL.md:204-245]()

## 4-Phase Expansion Roadmap

The skill generates a phased execution plan to mitigate risk during the transition from domestic to global operations [cross-border-ecommerce/SKILL.md:410-411]().

### Phase 1: Preparation & Testing (Month 1)
*   **Focus**: Landed cost modeling and legal check [cross-border-ecommerce/SKILL.md:413-413]().
*   **Action**: Enable international shipping on current site; test demand via direct-ship [cross-border-ecommerce/SKILL.md:414-416]().

### Phase 2: Localization (Month 2-3)
*   **Focus**: Improving conversion in top-performing test markets [cross-border-ecommerce/SKILL.md:418-418]().
*   **Action**: Currency switching, local payment methods (e.g., Klarna, iDEAL), and translated SEO [cross-border-ecommerce/SKILL.md:419-421]().

### Phase 3: Operational Scaling (Month 4-6)
*   **Focus**: Margin optimization and delivery speed [cross-border-ecommerce/SKILL.md:423-423]().
*   **Action**: Move inventory to regional 3PLs or FBA; register for local VAT/GST [cross-border-ecommerce/SKILL.md:424-426]().

### Phase 4: Market Dominance (Month 6+)
*   **Focus**: Brand building and local marketing [cross-border-ecommerce/SKILL.md:428-428]().
*   **Action**: Local influencer campaigns, country-specific domains (.co.uk, .de), and local customer support [cross-border-ecommerce/SKILL.md:429-431]().

**Sources:** [cross-border-ecommerce/SKILL.md:410-435]()

## Implementation Data Flow

The skill follows a strict sequence to move from "Natural Language Space" to "Expansion Strategy Space."

```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User Message"] -- "Extract" --> Entity_Extraction["Product, Revenue, Target Markets"]
    end

    subgraph "Execution Logic (SKILL.md)"
        Entity_Extraction --> FollowUp["One Follow-up Pattern (Step 2)"]
        FollowUp --> Scoring["Market Selection Matrix (Step 3)"]
        Scoring --> Readiness["Readiness Assessment (Step 4)"]
    end

    subgraph "Strategy Synthesis"
        Readiness --> LandedCost["Landed Cost Calculator"]
        LandedCost --> Compliance["Tax/Duty Sub-system"]
        Compliance --> Roadmap["4-Phase Roadmap Output"]
    end
```

**Sources:** [cross-border-ecommerce/SKILL.md:58-160]()

---

# Page: Marketing Strategy Builder & Omnichannel Skills

# Marketing Strategy Builder & Omnichannel Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecommerce-marketing-strategy-builder/SKILL.md](ecommerce-marketing-strategy-builder/SKILL.md)
- [multichannel-ecommerce/SKILL.md](multichannel-ecommerce/SKILL.md)
- [omnichannel-ecommerce/SKILL.md](omnichannel-ecommerce/SKILL.md)

</details>



The `ecommerce-marketing-strategy-builder` and its associated omnichannel skills provide a comprehensive framework for planning, executing, and synchronizing marketing efforts across multiple digital storefronts and marketplaces. This suite coordinates high-level strategy (budgeting, persona building) with tactical channel execution (Paid Ads, SEO, Email, Social).

## 1. Core Skill: Marketing Strategy Builder

The `ecommerce-marketing-strategy-builder` functions as the central orchestrator for an e-commerce brand's growth engine. It analyzes product economics and market position to generate a 90-day action plan [ecommerce-marketing-strategy-builder/SKILL.md:2-3]().

### Strategy Execution Lifecycle
The skill follows a strict four-step lifecycle to ensure data-driven recommendations:

1.  **Extraction**: Parses the initial prompt for variables like Price/AOV, Margin, Budget, and Stage [ecommerce-marketing-strategy-builder/SKILL.md:57-70]().
2.  **Gap Identification**: Compares extracted data against the "Critical Info" matrix (e.g., if Margin is missing, it cannot calculate CAC thresholds) [ecommerce-marketing-strategy-builder/SKILL.md:59-71]().
3.  **One Follow-up**: Consolidates all missing data points into a single, multi-choice questionnaire to minimize friction [ecommerce-marketing-strategy-builder/SKILL.md:72-120]().
4.  **Synthesis & Estimation**: Generates the strategy using 2025-2026 benchmarks, marking any assumed data with a `⚠️` symbol [ecommerce-marketing-strategy-builder/SKILL.md:121-125]().

### Technical Data Flow: Strategy Generation
The following diagram illustrates how the `ecommerce-marketing-strategy-builder` processes user input into a multi-channel roadmap.

**Diagram: Marketing Strategy Synthesis Flow**
```mermaid
graph TD
    UserPrompt["User Prompt"] --> Extractor["Step 1: Information Extraction"]
    Extractor --> GapCheck{"Step 2: Gap Identification"}
    
    GapCheck -- "Missing Critical Data" --> FollowUp["Step 3: One Follow-up Questionnaire"]
    FollowUp --> UserResponse["User Response"]
    UserResponse --> Synthesis["Step 4: Strategy Synthesis"]
    
    GapCheck -- "Data Complete" --> Synthesis
    
    subgraph "Synthesis Engine"
        Synthesis --> Benchmarks["Apply 2025-2026 ROI Benchmarks"]
        Synthesis --> Allocation["Budget Allocation Framework"]
        Synthesis --> Roadmap["90-Day Action Plan Generator"]
    end
    
    Roadmap --> FinalReport["Full-Stack Marketing Plan"]
```
Sources: [ecommerce-marketing-strategy-builder/SKILL.md:55-125]()

## 2. Omnichannel & Multichannel Coordination

While the Strategy Builder creates the plan, the `omnichannel-ecommerce` and `multichannel-ecommerce` skills focus on the operational synchronization of those plans across platforms like Shopify, Amazon, Walmart, and TikTok Shop [omnichannel-ecommerce/SKILL.md:1-3]().

### Functional Comparison

| Capability | `multichannel-ecommerce` | `omnichannel-ecommerce` |
| :--- | :--- | :--- |
| **Primary Focus** | Marketplace expansion & operational efficiency [multichannel-ecommerce/SKILL.md:3]() | Unified customer experience & brand consistency [omnichannel-ecommerce/SKILL.md:3]() |
| **Inventory** | Sync & oversell prevention [multichannel-ecommerce/SKILL.md:8]() | Cross-platform real-time synchronization [omnichannel-ecommerce/SKILL.md:8]() |
| **Data** | Unified analytics and reporting [multichannel-ecommerce/SKILL.md:12]() | CRM integration & customer data unification [omnichannel-ecommerce/SKILL.md:13]() |
| **Content** | Listing adaptation by channel [multichannel-ecommerce/SKILL.md:10]() | Unified branding & PIM management [omnichannel-ecommerce/SKILL.md:9]() |

Sources: [multichannel-ecommerce/SKILL.md:7-14](), [omnichannel-ecommerce/SKILL.md:7-14]()

## 3. Implementation Logic: Budget & ROI Benchmarks

The skills utilize a "Channel ROI" matrix to prioritize marketing spend. This logic is embedded in the `ecommerce-marketing-strategy-builder` to ensure budget is allocated to the highest-leverage channels first [ecommerce-marketing-strategy-builder/SKILL.md:128-140]().

### Decision Logic for Budget Allocation
The system uses the following hierarchy based on business stage:
*   **New/Pre-launch**: Allocates 15-20% of revenue to marketing, prioritizing awareness and prospecting [ecommerce-marketing-strategy-builder/SKILL.md:146]().
*   **Growing ($500K-$5M/yr)**: Shifts to 7-12% of revenue, focusing on optimizing and scaling what works [ecommerce-marketing-strategy-builder/SKILL.md:148]().
*   **Established ($5M+/yr)**: Focuses on efficiency and retention with a 5-8% allocation [ecommerce-marketing-strategy-builder/SKILL.md:149]().

**Diagram: Logic Space to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Inputs"
        Budget["'Budget: $3,000/mo'"]
        Margin["'Margin: 65%'"]
        Platform["'Selling on Shopify'"]
    end

    subgraph "Code Entity: ecommerce-marketing-strategy-builder"
        Logic_A["Step 1: Extract from Prompt"]
        Logic_B["Step 3: One Follow-up Pattern"]
        Logic_C["Key Benchmarks (2025-2026)"]
        Logic_D["90-day action plan"]
    end

    Budget --> Logic_A
    Margin --> Logic_A
    Platform --> Logic_A
    
    Logic_A --> Logic_B
    Logic_B --> Logic_C
    Logic_C --> Logic_D
    
    subgraph "Output Components"
        Persona["Target audience persona"]
        Channels["Channel prioritization"]
        Email["Email & SMS strategy"]
    end
    
    Logic_D --> Persona
    Logic_D --> Channels
    Logic_D --> Email
```
Sources: [ecommerce-marketing-strategy-builder/SKILL.md:22-33](), [ecommerce-marketing-strategy-builder/SKILL.md:57-72](), [ecommerce-marketing-strategy-builder/SKILL.md:128-150]()

## 4. Expansion Skills

Additional skills provide deep-dives into specific strategic domains:

*   **`ecommerce-business-plan`**: Focuses on the structural foundation of the business, including financial modeling and executive summaries.
*   **`ecommerce-personalization`**: Enhances the `omnichannel-ecommerce` flow by implementing dynamic content, product recommendations, and personalized email/SMS triggers based on unified customer data [omnichannel-ecommerce/SKILL.md:13]().

### Integration with Execution Skills
The Marketing Strategy Builder acts as a "Parent" skill that frequently refers users to "Execution" skills for specific implementation:
*   **PPC**: Refers to `ecommerce-ppc-strategy-planner` for detailed campaign setup [ecommerce-marketing-strategy-builder/SKILL.md:28]().
*   **Email**: Integrates with `ecommerce-email-marketing-builder` for the 10 core automation flows.

Sources: [ecommerce-marketing-strategy-builder/SKILL.md:26-28](), [omnichannel-ecommerce/SKILL.md:1-15]()

---

# Page: Marketing & Advertising Skills

# Marketing & Advertising Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-marketing-strategy-builder/SKILL.md](ecommerce-marketing-strategy-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The Marketing & Advertising Skills suite provides high-level strategic planning and execution frameworks for e-commerce growth. These skills bridge the gap between financial unit economics (ROAS, CAC, Margins) and creative execution (Ad copy, Email flows, Content pillars). 

The primary coordinator for this domain is the `ecommerce-marketing-strategy-builder`, which synthesizes data from individual execution skills to create a unified 90-day action plan [ecommerce-marketing-strategy-builder/SKILL.md:33-34]().

## Marketing Execution Ecosystem

The ecosystem is divided into three major pillars: Paid Acquisition, Retention, and Organic/Social. Each pillar uses the **One Follow-up pattern** [ecommerce-ppc-strategy-planner/SKILL.md:85-106]() to minimize friction while collecting critical business data like product margins and target audience.

### System Flow: Strategy to Execution
The following diagram illustrates how a user request flows through the marketing skills to produce actionable outputs.

**Marketing Skill Coordination Map**
```mermaid
graph TD
    User["User Request"] --> MSB["ecommerce-marketing-strategy-builder"]
    
    subgraph "Execution Layer"
        MSB --> PPC["ecommerce-ppc-strategy-planner"]
        MSB --> EMB["ecommerce-email-marketing-builder"]
        MSB --> CMP["ecommerce-content-marketing"]
    end
    
    subgraph "Code Entity Space"
        PPC -- "calculates" --> ROAS["Break-even ROAS Formula"]
        EMB -- "generates" --> Flows["10 Core Automation Flows"]
        CMP -- "mines" --> Reviews["Review Insight Mining"]
    end
    
    ROAS --> Output["Campaign Briefs"]
    Flows --> Output
    Reviews --> Output
```
Sources: [ecommerce-marketing-strategy-builder/SKILL.md:21-34](), [ecommerce-ppc-strategy-planner/SKILL.md:126-128](), [ecommerce-email-marketing-builder/SKILL.md:45-46](), [ecommerce-content-marketing/SKILL.md:139-141]()

---

## 3.1 PPC & Paid Advertising Skills
The `ecommerce-ppc-strategy-planner` serves as the financial engine for paid media. It calculates the **Break-even ROAS** ($1 \div \text{Profit Margin}$) and **Max CPA** ($\text{AOV} \times \text{Profit Margin}$) to ensure ad spend remains profitable [ecommerce-ppc-strategy-planner/SKILL.md:126-151]().

*   **Platform Logic:** It maps buyer behavior to platforms: Search-intent triggers Google Ads, Visual-impulse triggers Meta, and Demo-driven triggers TikTok [ecommerce-ppc-strategy-planner/SKILL.md:108-112]().
*   **Deliverables:** Platform-specific campaign briefs, budget splits, and ad copy [ecommerce-ppc-strategy-planner/SKILL.md:28-33]().

For details, see [PPC & Paid Advertising Skills](#3.1).

---

## 3.2 Email Marketing & Retention Skills
The `ecommerce-email-marketing-builder` focuses on the highest-ROI channel (averaging $36-$40 per $1 spent) [ecommerce-marketing-strategy-builder/SKILL.md:134](). It automates the setup of 10 core lifecycle flows, including Welcome, Cart Abandonment, and Post-Purchase [ecommerce-email-marketing-builder/SKILL.md:45]().

*   **ESP Integration:** Generates instructions specifically for Klaviyo, Omnisend, and Mailchimp [ecommerce-email-marketing-builder/SKILL.md:149]().
*   **Copywriting:** Includes 3-5 A/B test variants for subject lines and full body copy [ecommerce-email-marketing-builder/SKILL.md:144-146]().

For details, see [Email Marketing & Retention Skills](#3.2).

---

## 3.3 Content, Social Media & Influencer Skills
This section covers organic growth and brand authority through the `ecommerce-content-marketing` skill and related influencer tools. It uses **Customer Insight Mining** to extract pain points from Amazon, Reddit, and TikTok reviews to fuel content ideas [ecommerce-content-marketing/SKILL.md:143-154]().

*   **Content Pillars:** Organizes strategy across TikTok, Instagram, YouTube, and Pinterest [ecommerce-content-marketing/SKILL.md:26-35]().
*   **Influencer Strategy:** Integrated into the broader marketing plan to handle partnerships and affiliate structures [ecommerce-marketing-strategy-builder/SKILL.md:30]().

For details, see [Content, Social Media & Influencer Skills](#3.3).

---

## Marketing Benchmarks (2025-2026)
The skills use the following internal benchmarks to validate strategy recommendations:

| Channel | Avg ROI | Purpose |
| :--- | :--- | :--- |
| **Email Marketing** | $36-$40 : 1 | Retention & Repeat Purchases |
| **Google Ads (Search)** | $8 : 1 | High-intent Acquisition |
| **Paid Social** | $2.5 : 1 | Awareness & Prospecting |
| **SEO** | $7.48 : 1 | Long-term Sustainability |

Sources: [ecommerce-marketing-strategy-builder/SKILL.md:132-140]()

**Technical Architecture: Skill Metadata**
The following diagram shows how the `SKILL.md` manifest files are categorized within the repository structure.

```mermaid
classDiagram
    class SkillManifest {
        +String name
        +String description
        +Object metadata
        +String emoji
        +String category
    }
    class PPC_Planner {
        +Mode A: Build
        +Mode B: Optimize
    }
    class Email_Builder {
        +10 Core Flows
        +ESP logic
    }
    class Content_Planner {
        +Review Mining
        +Platform Matrix
    }

    SkillManifest <|-- PPC_Planner : ecommerce-ppc-strategy-planner
    SkillManifest <|-- Email_Builder : ecommerce-email-marketing-builder
    SkillManifest <|-- Content_Planner : ecommerce-content-marketing
```
Sources: [ecommerce-ppc-strategy-planner/SKILL.md:1-5](), [ecommerce-email-marketing-builder/SKILL.md:1-8](), [ecommerce-content-marketing/SKILL.md:1-5]()

---

# Page: PPC & Paid Advertising Skills

# PPC & Paid Advertising Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ebay-advertising/SKILL.md](ebay-advertising/SKILL.md)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The PPC & Paid Advertising skills provide a comprehensive financial and strategic framework for managing paid traffic across search engines, social media, and marketplaces. These skills automate the transition from raw product margins to platform-specific campaign structures, ensuring that ad spend is mathematically tethered to profitability.

### Purpose and Scope
The primary engine, `ecommerce-ppc-strategy-planner`, handles cross-platform budget allocation and brief generation for Google, Meta, and TikTok [ecommerce-ppc-strategy-planner/SKILL.md:2-3](). This is supplemented by platform-specific execution skills for marketplaces including `ebay-advertising` [ebay-advertising/SKILL.md:1-3]() and `walmart-advertising-strategy`.

---

## ROAS Financial Framework

All advertising decisions in this library are rooted in a "Profit-First" financial model. The system calculates critical thresholds before recommending any ad spend to ensure the AI agent does not suggest loss-making strategies.

### Key Metrics & Calculations
The skills use the following logic to establish guardrails:

*   **Break-even ROAS**: The absolute minimum return needed to cover product and platform costs.
    *   *Formula*: `1 / Profit Margin` [ecommerce-ppc-strategy-planner/SKILL.md:127-128]()
*   **Target ROAS**: The "Success" metric, typically 1.5x to 2x the break-even ROAS [ecommerce-ppc-strategy-planner/SKILL.md:137-138]().
*   **Max CPA (Cost Per Acquisition)**: The maximum allowable spend to acquire a single customer.
    *   *Formula*: `Average Order Value (AOV) * Profit Margin` [ecommerce-ppc-strategy-planner/SKILL.md:151-151]()

### ROAS Benchmarks (2025-2026)
The system references industry-standard benchmarks to audit performance in "Mode B" (Optimize) [ecommerce-ppc-strategy-planner/SKILL.md:140-149]():

| Platform | Avg ROAS | Top Quartile | Best For |
| :--- | :--- | :--- | :--- |
| **Google Shopping** | 4.5x | 6x+ | High-intent searchers |
| **Meta (FB/IG)** | 2.2x | 4-5x | Visual/Impulse buys |
| **TikTok Ads** | 1.4x | 2x+ | Demo-driven/Viral content |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:121-151]()

---

## Platform Selection Decision Matrix

The `ecommerce-ppc-strategy-planner` utilizes a "Buyer Behavior" logic gate to determine primary channel allocation. This bridges the gap between a user's product description and the technical campaign setup.

### Behavior-to-Platform Routing
| Buyer Behavior | Primary Platform | Logic |
| :--- | :--- | :--- |
| **Search Intent** | Google Ads | Users know what they want; capturing existing demand [ecommerce-ppc-strategy-planner/SKILL.md:109-109](). |
| **Visual Discovery** | Meta Ads | Users discover via lifestyle/aesthetic appeal [ecommerce-ppc-strategy-planner/SKILL.md:110-110](). |
| **Demo/Novelty** | TikTok Ads | Product requires "action" or "transformation" video to sell [ecommerce-ppc-strategy-planner/SKILL.md:111-111](). |

### System Data Flow: Intent to Execution
The following diagram illustrates how the `ecommerce-ppc-strategy-planner` processes input to generate platform-specific outputs.

**Data Flow: PPC Strategy Generation**
```mermaid
graph TD
    subgraph "Natural Language Input"
        Input["User Prompt: Product + Margin + Budget"]
    end

    subgraph "Skill Logic: ecommerce-ppc-strategy-planner"
        Extract["Step 1: Information Extraction"]
        Gap["Step 2: Gap Identification"]
        Behavior["Step 3: Buyer Behavior Analysis"]
        Calc["Step 4: ROAS & CPA Calculation"]
    end

    subgraph "Platform Output Entities"
        Google["Google Ads Brief: PMax & Shopping"]
        Meta["Meta Ads Brief: Creative Hooks"]
        TikTok["TikTok Ads Brief: Spark Ads"]
    end

    Input --> Extract
    Extract --> Gap
    Gap -- "Missing Data" --> FollowUp["One Follow-up Pattern"]
    FollowUp --> Behavior
    Gap -- "Complete" --> Behavior
    Behavior --> Calc
    Calc --> Google
    Calc --> Meta
    Calc --> TikTok
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:64-118]()

---

## Marketplace Advertising

Beyond external traffic, the library includes specialized skills for marketplace-internal advertising (Retail Media Networks).

### eBay Advertising (`ebay-advertising`)
Focuses on the eBay "Promoted Listings" ecosystem [ebay-advertising/SKILL.md:1-3]():
*   **Promoted Listings Standard**: Cost-per-sale model based on ad rate percentages [ebay-advertising/SKILL.md:7-7]().
*   **Promoted Listings Advanced**: Keyword-driven CPC (Cost-per-click) bidding [ebay-advertising/SKILL.md:8-8]().
*   **Offsite Ads**: External traffic management and fee calculation [ebay-advertising/SKILL.md:9-9]().

### Walmart & Amazon
*   **Walmart Advertising Strategy**: Covers Walmart Connect, including Sponsored Products and Search Brand Amplifiers.
*   **Amazon PPC**: (Managed via the `Amazon-Skills` repository) focuses on Sponsored Products, Brands, and Display, utilizing the Cosmo algorithm for keyword relevance [product-description-generator/SKILL.md:17-21]().

---

## Implementation Detail: Campaign Brief Generation

When the system moves to "Synthesis" (Step 4), it generates technical briefs that can be handed to a media buyer or implemented directly.

### Brief Components
The output for each platform includes:
1.  **Structure**: Campaign type (e.g., Performance Max for Google, Advantage+ for Meta) [ecommerce-ppc-strategy-planner/SKILL.md:29-31]().
2.  **Copy**: Headlines, descriptions, and CTAs [ecommerce-ppc-strategy-planner/SKILL.md:32-32]().
3.  **Creative Direction**: Image/video specs and "Hook" angles (e.g., "The Problem/Solution Hook") [ecommerce-ppc-strategy-planner/SKILL.md:33-33]().
4.  **Targeting**: Audience segments and keyword direction [ecommerce-ppc-strategy-planner/SKILL.md:29-31]().

### Code-to-Logic Mapping
This diagram maps the internal logic of the `SKILL.md` files to the resulting campaign architecture.

**Entity Mapping: Strategy to Campaign**
```mermaid
classDiagram
    class UserInput {
        +product_type
        +margins
        +monthly_budget
    }
    class PPCStrategyPlanner {
        +calculateBreakEvenROAS()
        +determinePrimaryPlatform()
        +allocateBudget()
    }
    class GoogleAdsBrief {
        +shopping_structure
        +pmax_assets
        +keyword_intent
    }
    class MetaAdsBrief {
        +audience_targeting
        +creative_hooks
        +retargeting_logic
    }
    class TikTokAdsBrief {
        +spark_ads_strategy
        +video_concepts
    }

    UserInput --> PPCStrategyPlanner : "Step 1: Extract"
    PPCStrategyPlanner --> GoogleAdsBrief : "Generate Brief"
    PPCStrategyPlanner --> MetaAdsBrief : "Generate Brief"
    PPCStrategyPlanner --> TikTokAdsBrief : "Generate Brief"
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:24-35](), [ecommerce-ppc-strategy-planner/SKILL.md:64-66]()

---

## Usage Patterns

### Mode A: Build (New Strategy)
Used when launching a new product or platform. The skill requires product price, cost, and budget to function [ecommerce-ppc-strategy-planner/SKILL.md:70-76]().
*   **Example Prompt**: *"I'm launching a fitness resistance band set, $29.99, 60% margin. $5,000/month budget. Where should I advertise?"* [ecommerce-ppc-strategy-planner/SKILL.md:45-45]()

### Mode B: Optimize (Audit)
Used for existing accounts to reallocate budget from low-performing to high-performing channels [ecommerce-ppc-strategy-planner/SKILL.md:22-22]().
*   **Example Prompt**: *"Running Google Shopping (ROAS 3.2x, $3,000/mo) and Facebook ($1,800/mo, ROAS 1.4x). Margin is 45%. Should I shift budget?"* [ecommerce-ppc-strategy-planner/SKILL.md:55-55]()

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:17-23](), [ecommerce-ppc-strategy-planner/SKILL.md:38-60]()

---

# Page: Email Marketing & Retention Skills

# Email Marketing & Retention Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-customer-retention/SKILL.md](ecommerce-customer-retention/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This page provides a technical reference for the `ecommerce-email-marketing-builder` and `ecommerce-customer-retention` skills. These tools automate the creation of high-conversion email lifecycles, segmentation logic, and retention frameworks tailored for e-commerce platforms including Shopify, WooCommerce, and marketplaces like Etsy or TikTok Shop.

## 1. Core Automation Flows

The system is designed around 10 essential automation flows. Each flow includes specific trigger logic, delay timing, and branching conditions designed to maximize Customer Lifetime Value (LTV).

| Flow Name | Trigger Event | Primary Goal | Key Components |
|:---|:---|:---|:---|
| **Welcome Series** | New Subscriber | Brand Indoctrination | Hook, Value, Social Proof, First Purchase Discount |
| **Cart Abandonment** | Added to Cart (No Purchase) | Recovery | Urgency, Objection Handling, Reminder |
| **Browse Abandonment** | Viewed Product (No Add to Cart) | Discovery | Recommendation, Benefit-driven copy |
| **Post-Purchase** | Order Placed | Satisfaction | Thank you, Shipping info, Brand story |
| **Review Request** | Order Delivered + X Days | Social Proof | Feedback loop, Incentivized reviews |
| **Cross-Sell** | Purchase of Category X | Increase AOV | Complementary product recommendations |
| **Win-Back** | No Purchase for 90-180 Days | Re-engagement | "We miss you" offer, New arrivals |
| **VIP/Loyalty** | Reached Spend Threshold | Retention | Exclusive access, Early bird drops |
| **Replenishment** | Consumable Life Cycle End | Repeat Sales | Convenience, "Running low?" reminder |
| **Sunset Flow** | Unengaged for 180+ Days | List Hygiene | Final re-engagement or Unsubscribe |

Sources: [ecommerce-email-marketing-builder/SKILL.md:45-52](), [ecommerce-customer-retention/SKILL.md:8-12]()

## 2. Implementation & Data Flow

The `ecommerce-email-marketing-builder` follows a four-step execution lifecycle to move from natural language requirements to copy-paste ready ESP (Email Service Provider) configurations.

### Data Flow Architecture
The following diagram illustrates how user inputs are transformed into platform-specific automation instructions.

**Email Strategy Generation Lifecycle**
```mermaid
graph TD
    UserPrompt["User Prompt (Brand, Product, ESP)"] --> Step1["Extraction (Step 1)"]
    Step1 --> GapID["Gap Identification (Step 2)"]
    GapID --> FollowUp["One Follow-up Pattern"]
    FollowUp --> Synthesis["Synthesis (Step 5 & 6)"]
    
    subgraph "Synthesis Engine"
        Synthesis --> FlowDiagrams["Flow Diagrams (Mermaid)"]
        Synthesis --> Copywriting["Copywriting (Subject Lines, Body, CTA)"]
        Synthesis --> ESPConfig["ESP Setup Instructions (Klaviyo/Omnisend/Mailchimp)"]
        Synthesis --> SegRules["Segmentation Rules"]
    end
    
    ESPConfig --> Output["Copy-Paste Ready Flow"]
```
Sources: [ecommerce-email-marketing-builder/SKILL.md:57-156]()

### The One Follow-up Pattern
To minimize friction, the skill uses a consolidated follow-up mechanism. Instead of multiple back-and-forth interactions, it presents a multiple-choice questionnaire covering:
1. **Business Stage**: (Pre-launch to Established) [ecommerce-email-marketing-builder/SKILL.md:70-74]()
2. **Flow Selection**: (Specific flows or "All") [ecommerce-email-marketing-builder/SKILL.md:76-88]()
3. **Brand Voice**: (Professional, Playful, Premium, etc.) [ecommerce-email-marketing-builder/SKILL.md:90-96]()
4. **ESP Selection**: (Klaviyo, Omnisend, Mailchimp, Shopify Email) [ecommerce-email-marketing-builder/SKILL.md:98-105]()

## 3. ESP Integrations & Logic

The system translates strategy into technical instructions specific to the user's chosen Email Service Provider.

### ESP Recommendation Logic
If a user does not have an ESP, the skill applies the following logic based on list size and platform:

| List Size | Recommended ESP | Logic / Rationale |
|:---|:---|:---|
| 0 - 500 | Omnisend / Mailchimp | Free tier availability for startups. |
| 500 - 2,500 | Omnisend | Tight Shopify integration for early growth. |
| 2,500 - 10K+ | Klaviyo | Advanced segmentation and data science features. |

Sources: [ecommerce-email-marketing-builder/SKILL.md:120-131]()

### Mapping Natural Language to Code Entity Space
This diagram maps high-level marketing concepts to the specific technical configurations generated for ESPs.

**Marketing Concept to Technical Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Concept1["'Send a discount if they leave'"]
        Concept2["'Thank our best customers'"]
        Concept3["'Remind them to buy more soap'"]
    end

    subgraph "Code Entity Space (ESP Config)"
        Trigger1["Trigger: Checkout Started"]
        Filter1["Flow Filter: Has Not Placed Order"]
        Trigger2["Trigger: Placed Order"]
        Filter2["Flow Filter: CLV > $500"]
        Trigger3["Trigger: Placed Order"]
        Delay3["Delay: 30 Days"]
    end

    Concept1 -.-> Trigger1 & Filter1
    Concept2 -.-> Trigger2 & Filter2
    Concept3 -.-> Trigger3 & Delay3
```
Sources: [ecommerce-email-marketing-builder/SKILL.md:143-149](), [ecommerce-customer-retention/SKILL.md:8-14]()

## 4. Segmentation Strategy

Retention is driven by the `ecommerce-customer-retention` skill's RFM (Recency, Frequency, Monetary) analysis framework. The system defines 8 core segments with exact filter conditions:

1.  **New Subscribers**: `Subscribed to List` AND `Placed Order zero times`.
2.  **First-time Buyers**: `Placed Order equals 1`.
3.  **Repeat Customers**: `Placed Order > 1`.
4.  **VIPs**: `Revenue > [Top 10% Threshold]` OR `Placed Order > [X]`.
5.  **At-Risk**: `Placed Order > 0` AND `Last Order > 90 days ago`.
6.  **Lapsed**: `Placed Order > 0` AND `Last Order > 180 days ago`.

Sources: [ecommerce-email-marketing-builder/SKILL.md:151-156](), [ecommerce-customer-retention/SKILL.md:11]()

## 5. Content & Copywriting Framework

For every email generated, the system provides a structured output designed for immediate deployment:

*   **Subject Line Variants**: 3-5 A/B test options (Curiosity, Urgency, Benefit, Social Proof). [ecommerce-email-marketing-builder/SKILL.md:144]()
*   **Preview Text**: Complements the subject line without repetition. [ecommerce-email-marketing-builder/SKILL.md:145]()
*   **Body Copy**: Follows the `Hook → Value → Proof → CTA` architecture. [ecommerce-email-marketing-builder/SKILL.md:146]()
*   **CTA Logic**: Single primary action per email with specific button text recommendations. [ecommerce-email-marketing-builder/SKILL.md:147]()

Sources: [ecommerce-email-marketing-builder/SKILL.md:143-147](), [ecommerce-content-marketing/SKILL.md:170-176]()

---

# Page: Content, Social Media & Influencer Skills

# Content, Social Media & Influencer Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [affiliate-marketing-strategy/SKILL.md](affiliate-marketing-strategy/SKILL.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [ecommerce-video-marketing/SKILL.md](ecommerce-video-marketing/SKILL.md)
- [influencer-outreach/SKILL.md](influencer-outreach/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section provides a technical reference for the suite of skills dedicated to content creation, social media strategy, and influencer management. These skills enable AI agents to act as full-stack content strategists, generating platform-specific assets, recruitment workflows, and performance-driven content calendars.

## Core Skill Components

The content and social media ecosystem is built around several specialized skills that share a common execution lifecycle: Extraction, Gap Identification, Research, and Synthesis.

| Skill Name | Primary Purpose | Key Platforms |
|:---|:---|:---|
| `ecommerce-content-marketing` | Strategy planning and content calendars | TikTok, IG, YouTube, Blog, Amazon A+ |
| `ecommerce-social-media-marketing` | Platform-specific engagement and posting | Meta, TikTok, Pinterest, X |
| `ecommerce-video-marketing` | Video strategy and UGC frameworks | Reels, TikTok, YouTube Shorts |
| `influencer-outreach` | Creator discovery and partnership management | Instagram, TikTok, YouTube |
| `affiliate-marketing-strategy` | Commission structures and recruitment | Shopify, Amazon, ShareASale |
| `ecommerce-branding` | Visual identity and tone of voice | Cross-platform |

Sources: [README.md:65-66](), [ecommerce-content-marketing/SKILL.md:2-4](), [ecommerce-video-marketing/SKILL.md:1-3](), [influencer-outreach/SKILL.md:1-3]()

## Content Marketing Strategy (`ecommerce-content-marketing`)

The `ecommerce-content-marketing` skill operates in two primary modes: **Build** (Mode A) for new strategies and **Audit** (Mode B) for optimizing existing channels [ecommerce-content-marketing/SKILL.md:17-23]().

### Data Flow: Customer Insight Mining
A critical function of the Build mode is "Customer Insight Mining," which uses a prioritized search hierarchy to extract buyer language and pain points.

**Natural Language Space to Code Entity Space: Content Strategy**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Build a strategy for my portable blender'"]
        PainPoints["'Battery dies too fast'"]
        UseCases["'I use it at the gym'"]
    end

    subgraph "Code Entity Space (ecommerce-content-marketing)"
        ModeA["Mode A — Build Workflow"]
        Step1["Step 1: Collect Strategy Inputs"]
        Step2["Step 2: Customer Insight Mining"]
        WebSearch["web_search: site:amazon.com reviews"]
        Categorize["Extract & Categorize"]
        
        Step1 --> Step2
        Step2 --> WebSearch
        WebSearch --> Categorize
        Categorize --> PainPoints
        Categorize --> UseCases
    end

    UserPrompt --> ModeA
```
Sources: [ecommerce-content-marketing/SKILL.md:125-176]()

### Content Pillars and Platform Mapping
The skill maps product categories to specific content formats based on buyer behavior.

*   **TikTok/Reels**: Focuses on short-form video, trends, and "demo-driven" content [ecommerce-content-marketing/SKILL.md:28-29]().
*   **Blog/SEO**: Targets high-intent search terms through guides and comparison posts [ecommerce-content-marketing/SKILL.md:33]().
*   **Amazon A+**: Focuses on brand story and enhanced product descriptions [ecommerce-content-marketing/SKILL.md:34]().

Sources: [ecommerce-content-marketing/SKILL.md:26-35](), [ecommerce-ppc-strategy-planner/SKILL.md:108-112]()

## Influencer & Affiliate Infrastructure

The system provides specialized workflows for managing external creators and performance-based partners.

### Influencer Outreach (`influencer-outreach`)
This skill manages the lifecycle of creator partnerships, from discovery to contract execution. It includes specific capabilities for:
*   **Discovery**: Finding creators by niche and audience demographics [influencer-outreach/SKILL.md:7]().
*   **Outreach**: Generating cold/warm email and DM templates [influencer-outreach/SKILL.md:8]().
*   **Negotiation**: Using rate benchmarks for different platforms (e.g., TikTok creators with 50K followers) [influencer-outreach/SKILL.md:9, 27]().

### Affiliate Marketing Strategy (`affiliate-marketing-strategy`)
Focuses on the technical setup of commission-based programs.
*   **Platform Selection**: Recommending ShareASale, Impact, or Refersion based on store type [affiliate-marketing-strategy/SKILL.md:7]().
*   **Commission Design**: Structuring rates by product category [affiliate-marketing-strategy/SKILL.md:8]().

Sources: [influencer-outreach/SKILL.md:1-14](), [affiliate-marketing-strategy/SKILL.md:1-14]()

## Video & UGC Frameworks (`ecommerce-video-marketing`)

The `ecommerce-video-marketing` skill focuses on the "Hook Rule" and short-form video production.

**Natural Language Space to Code Entity Space: Video Workflow**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UGCRequest["'Build a UGC collection strategy'"]
        HookAngle["'Show the problem first'"]
    end

    subgraph "Code Entity Space (ecommerce-video-marketing)"
        VideoSkill["ecommerce-video-marketing"]
        FunnelStage["Funnel Stage Strategy"]
        UGCWorkflow["UGC Collection & Repurposing"]
        VideoSEO["Video SEO: Titles/Tags"]
        
        VideoSkill --> FunnelStage
        VideoSkill --> UGCWorkflow
        VideoSkill --> VideoSEO
    end

    UGCRequest --> UGCWorkflow
    HookAngle --> FunnelStage
```
Sources: [ecommerce-video-marketing/SKILL.md:5-14]()

### Platform-Specific Output Components
When generating content, the skills adhere to platform-specific constraints:

| Platform | Constraint / Component | Source |
|:---|:---|:---|
| **TikTok Shop** | Conversational tone, Title ≤255, Desc ≤1000 | [product-description-generator/SKILL.md:41]() |
| **Etsy** | 13 Tags (≤20 chars each), Title ≤140 | [product-description-generator/SKILL.md:40]() |
| **Instagram** | Reels, Stories, Carousels | [ecommerce-content-marketing/SKILL.md:29]() |
| **Pinterest** | Idea Pins, Product Pins, Boards | [ecommerce-content-marketing/SKILL.md:32]() |

## Implementation Patterns

### The One Follow-up Pattern
All content skills follow the "One Follow-up" pattern to minimize friction. If the user provides a vague request like "Create a content calendar," the skill responds with a structured list of required inputs (Product, Market, Platforms) and recommended inputs (Goal, Audience, Competitors).

Sources: [ecommerce-content-marketing/SKILL.md:83-101](), [ecommerce-email-marketing-builder/SKILL.md:65-118]()

### Integration with Paid Media
The content strategy is designed to feed into the `ecommerce-ppc-strategy-planner`. For example, a "demo-driven" product identified in the content strategy will trigger a recommendation for TikTok Ads as the primary ad channel in the PPC skill.

Sources: [ecommerce-ppc-strategy-planner/SKILL.md:108-112]()

---

# Page: Listing Optimization & SEO Skills

# Listing Optimization & SEO Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [etsy-seo/SKILL.md](etsy-seo/SKILL.md)
- [etsy-seo/scripts/analyzer.py](etsy-seo/scripts/analyzer.py)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section provides an overview of the skills designed to maximize product visibility and conversion rates across major e-commerce platforms. These tools bridge the gap between creative copywriting and algorithmic requirements (such as Amazon's Cosmo or eBay's Cassini).

## High-Level Overview

The Listing Optimization & SEO suite is divided into three primary functional areas:
1.  **Content Generation**: AI-driven creation of titles, bullet points, and descriptions using frameworks like FABE (Features, Advantages, Benefits, Evidence).
2.  **Technical SEO Auditing**: Programmatic analysis of existing listings to identify keyword gaps and scoring against platform-specific benchmarks.
3.  **Platform-Specific Optimization**: Tailoring content to the unique character limits, tag requirements, and metadata structures of platforms like Etsy, TikTok Shop, and Walmart.

### System Architecture: Content to Code

The following diagram illustrates how natural language product specifications are processed through the library's SEO engines into platform-ready entities.

**Diagram: Listing Optimization Pipeline**
```mermaid
graph TD
    User["User Prompt (Product Specs)"] -- "Mode A: Create" --> PDG["product-description-generator"]
    User -- "Mode B: Optimize" --> SEO_Audit["SEO Audit Skills"]

    subgraph "Natural Language Space"
        PDG -- "Extraction" --> Keywords["Keyword Tiers (Primary/Secondary/Tertiary)"]
        Keywords -- "Synthesis" --> FABE["FABE Copywriting Framework"]
    end

    subgraph "Code Entity Space"
        FABE -- "Format" --> Amazon["Amazon: Title ≤200, Backend ≤250 bytes"]
        FABE -- "Format" --> Etsy["Etsy: Title ≤140, 13 Tags ≤20 chars"]
        FABE -- "Format" --> TikTok["TikTok: Conversational Hook/Tone"]
        
        SEO_Audit -- "analyzer.py" --> Score["SEOScore (0-100)"]
        Score -- "Data Structure" --> Report["SEOReport / ListingInfo"]
    end

    Report -.-> |"Prioritized Action Plan"| User
```
**Sources:** [product-description-generator/SKILL.md:167-175](), [etsy-seo/scripts/analyzer.py:102-187](), [product-description-generator/SKILL.md:33-43]()

---

## Core Skill Domains

### [Product Description & Title Optimization Skills](#4.1)
The `product-description-generator` serves as the primary engine for creating high-converting copy. It supports a multi-tier keyword prioritization system:
*   **Primary (7-9 pts)**: Reserved for Titles.
*   **Secondary (4-6 pts)**: Used in Bullet Points and Features.
*   **Tertiary (2-3 pts)**: Integrated into Descriptions.
*   **Backend (1 pt)**: Mapped to hidden search terms and tags.

For details, see [Product Description & Title Optimization Skills](#4.1).
**Sources:** [product-description-generator/SKILL.md:1-43](), [product-description-generator/SKILL.md:157-174]()

### [Etsy SEO Analyzer & Listing Tools](#4.2)
The `etsy-seo` skill features a specialized Python engine, `analyzer.py`, which provides a 5-dimension scoring system to audit Etsy listings. It utilizes the `ETSY_KEYWORDS` library to validate relevance and suggests long-tail variations using `LONG_TAIL_TEMPLATES`.

| Dimension | Weight | Code Entity |
| :--- | :--- | :--- |
| Title | 30% | `TitleAnalysis` |
| Tags | 25% | `TagsAnalysis` |
| Description | 20% | `DescriptionAnalysis` |
| Attributes | 15% | `ListingInfo.attributes` |
| Images | 10% | `ListingInfo.images` |

For details, see [Etsy SEO Analyzer & Listing Tools](#4.2).
**Sources:** [etsy-seo/SKILL.md:29-38](), [etsy-seo/scripts/analyzer.py:41-95](), [etsy-seo/scripts/analyzer.py:138-173]()

### [Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)](#4.3)
Beyond Etsy and Amazon, the library provides targeted optimization for:
*   **Shopify/DTC**: Focuses on Meta Descriptions (≤160 chars) and SEO Titles (≤60 chars).
*   **eBay**: Optimizes for the Cassini algorithm and HTML descriptions.
*   **Walmart**: Manages the 10-feature limit and Content Quality Scores.
*   **TikTok Shop**: Emphasizes conversational tones and short-form video hooks.

For details, see [Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)](#4.3).
**Sources:** [product-description-generator/SKILL.md:33-43](), [README.md:123-130]()

---

## Technical Workflow: Extraction to Synthesis

All SEO skills follow a standardized four-step execution lifecycle to ensure data-driven outputs.

**Diagram: SEO Skill Execution Lifecycle**
```mermaid
sequenceDiagram
    participant U as User Prompt
    participant E as Extraction (Step 1)
    participant G as Gap Identification (Step 2)
    participant R as Research (Step 3)
    participant S as Synthesis (Step 4)

    U->>E: Provide URL or Specs
    E->>G: Parse Brand, Category, Features
    G->>R: Identify Missing Competitor Keywords
    R->>R: web_search (Reddit/Amazon/Forums)
    R->>S: Compile Keyword Tiers
    S->>U: Platform-Optimized Listing + Action Plan
```
**Sources:** [product-description-generator/SKILL.md:97-180](), [ecommerce-content-marketing/SKILL.md:139-177](), [ecommerce-ppc-strategy-planner/SKILL.md:64-118]()

---

## Related Skills
*   **PPC Strategy**: Once listings are optimized, use `ecommerce-ppc-strategy-planner` to drive traffic. [ecommerce-ppc-strategy-planner/SKILL.md:1-35]()
*   **Content Marketing**: Use `ecommerce-content-marketing` to build external SEO value through blogs and social media. [ecommerce-content-marketing/SKILL.md:24-35]()
*   **Email Marketing**: Convert SEO traffic using `ecommerce-email-marketing-builder`. [ecommerce-email-marketing-builder/SKILL.md:43-53]()

---

# Page: Product Description & Title Optimization Skills

# Product Description & Title Optimization Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This page provides a technical reference for the listing optimization suite, specifically the `product-description-generator`, `product-title-optimization`, and `product-page-seo` skills. These tools automate the generation of high-conversion, SEO-compliant product content across major e-commerce platforms including Amazon, eBay, Walmart, Shopify, Etsy, TikTok Shop, Lazada, and Shopee.

## Overview & Purpose

The optimization skills are designed to bridge the gap between raw product specifications and platform-specific algorithmic requirements (such as Amazon's Cosmo or eBay's Cassini). The system utilizes the **FABE (Features, Advantages, Benefits, Evidence)** framework to ensure copy is persuasive while maintaining strict character and byte limits required by marketplace APIs and search engines [product-description-generator/SKILL.md:1-5]().

### Core Capabilities
*   **Multi-Platform Compliance**: Automatically adjusts output components (titles, bullets, tags, backend keywords) based on the target platform's schema [product-description-generator/SKILL.md:32-43]().
*   **Competitor Gap Analysis**: Extracts keywords from competitor URLs to identify ranking opportunities [product-description-generator/SKILL.md:113-135]().
*   **Keyword Scoring Engine**: Prioritizes terms based on frequency, relevance, and opportunity scores (1-9 points) [product-description-generator/SKILL.md:157-173]().

---

## System Architecture & Data Flow

The skills follow a standardized four-step execution lifecycle: Extraction, Gap Identification, Research, and Synthesis.

### Listing Generation Logic
The diagram below illustrates how the `product-description-generator` processes user input and competitor data to produce optimized listings.

**Listing Optimization Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        UserPrompt["User Prompt (Specs/URL)"]
        CompURLs["Competitor URLs"]
    end

    subgraph "Processing Engine (product-description-generator)"
        Step1["web_fetch (Competitor Data)"]
        Step2["Keyword Extraction & Categorization"]
        Step3["Keyword Scoring (1-9 pts)"]
        Step4["FABE Framework Synthesis"]
    end

    subgraph "Output Space (Platform Specific)"
        Amazon["Amazon: Title/Bullets/Backend Keywords"]
        Etsy["Etsy: Title/Description/13 Tags"]
        TikTok["TikTok: Hook/Conversational Copy"]
        Walmart["Walmart: Short/Long Desc/Features"]
    end

    UserPrompt --> Step1
    CompURLs --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Amazon
    Step4 --> Etsy
    Step4 --> TikTok
    Step4 --> Walmart
```
**Sources:** [product-description-generator/SKILL.md:97-177](), [product-description-generator/SKILL.md:32-43]()

---

## Implementation Details

### Keyword Scoring & Tiering
The system scores keywords across three dimensions to determine their placement in the listing hierarchy [product-description-generator/SKILL.md:159-166]():

| Dimension | Scoring Criteria |
| :--- | :--- |
| **Frequency** | In 3+ competitors (3 pts) / 1-2 competitors (2 pts) / Bullets only (1 pt) |
| **Relevance** | Core descriptor (3 pts) / Feature (2 pts) / Peripheral (1 pt) |
| **Opportunity** | Unique to few competitors (3 pts) / Most use (2 pts) / All use (1 pt) |

**Placement Logic:**
*   **Primary (7-9 pts)**: Injected into the **Title**.
*   **Secondary (4-6 pts)**: Injected into **Bullet Points / Features**.
*   **Tertiary (2-3 pts)**: Injected into **Description**.
*   **Backend (1 pt)**: Reserved for **Tags / Search Terms**.

### Platform-Specific Components
Each platform has a unique output schema that the skill enforces [product-description-generator/SKILL.md:32-43]():

| Platform | Title Limit | Key Components | Technical Constraints |
| :--- | :--- | :--- | :--- |
| **Amazon** | ≤200 chars | 5 Bullets, Description, Backend Keywords | Backend Keywords ≤250 bytes |
| **Etsy** | ≤140 chars | Description, 13 Tags | Tags ≤20 chars each |
| **TikTok Shop** | ≤255 chars | Conversational Description | Hook-driven, ≤1000 chars total |
| **Walmart** | ≤75 chars | Short/Long Desc, 10 Features | Focus on Content Quality Score |
| **eBay** | ≤80 chars | HTML Description | Cassini algorithm optimization |

**Sources:** [product-description-generator/SKILL.md:32-43](), [product-description-generator/SKILL.md:167-173]()

---

## Code Entity Mapping

This section bridges the natural language requirements (e.g., "Write a TikTok hook") to the internal logic structures used by the AI agents.

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "User Intent"
        Create["Mode A: Create New"]
        Optimize["Mode B: Optimize Existing"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        WorkflowA["Mode A Workflow [line 97]"]
        WorkflowB["Mode B Workflow [line 181]"]
        Fetch["web_fetch [line 119]"]
        Search["web_search [line 138]"]
        Scoring["Keyword Scoring [line 157]"]
    end

    subgraph "Platform Rules"
        AMZ["Amazon Schema (Cosmo)"]
        ETS["Etsy Schema (Tags)"]
        TTS["TikTok Schema (Hooks)"]
    end

    Create --> WorkflowA
    Optimize --> WorkflowB
    WorkflowA --> Fetch
    WorkflowA --> Search
    WorkflowB --> Fetch
    Fetch --> Scoring
    Scoring --> AMZ
    Scoring --> ETS
    Scoring --> TTS
```
**Sources:** [product-description-generator/SKILL.md:23-30](), [product-description-generator/SKILL.md:97-200]()

---

## Platform Optimization Frameworks

### The FABE Framework
The `product-description-generator` applies the FABE framework to all descriptions to ensure they move beyond technical specs into persuasive sales copy:
1.  **Features**: Physical characteristics (e.g., "6mm TPE material").
2.  **Advantages**: What the feature does (e.g., "High-density cushioning").
3.  **Benefits**: Why it matters to the user (e.g., "Protects joints during intense sessions").
4.  **Evidence**: Proof points (e.g., "10,000+ 5-star reviews").

### Algorithm Specifics
*   **Amazon (Cosmo)**: Focuses on purchase intent and semantic relevance. The skill generates backend keywords limited to 250 bytes, excluding competitor brand names to avoid policy violations [product-description-generator/SKILL.md:92](), [product-description-generator/SKILL.md:155]().
*   **Etsy (Tags)**: Generates exactly 13 tags, each under 20 characters, focusing on long-tail "gift" and "occasion" keywords [product-description-generator/SKILL.md:40]().
*   **TikTok Shop**: Prioritizes "Hook" lines and a conversational, UGC-friendly tone to match the platform's content-driven discovery [product-description-generator/SKILL.md:41]().

**Sources:** [product-description-generator/SKILL.md:1-5](), [product-description-generator/SKILL.md:32-43](), [product-description-generator/SKILL.md:155]()

---

# Page: Etsy SEO Analyzer & Listing Tools

# Etsy SEO Analyzer & Listing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etsy-keyword-research/SKILL.md](etsy-keyword-research/SKILL.md)
- [etsy-seo-tags/SKILL.md](etsy-seo-tags/SKILL.md)
- [etsy-seo/SKILL.md](etsy-seo/SKILL.md)
- [etsy-seo/scripts/analyzer.py](etsy-seo/scripts/analyzer.py)

</details>



The `etsy-seo` skill provides a comprehensive engine for auditing and optimizing Etsy listings. It utilizes a multi-dimensional scoring algorithm to evaluate search visibility and provides actionable roadmaps for sellers to improve their rankings. This skill is supported by specialized companion skills for deep keyword research and tag strategy.

## Core Analyzer Engine (`analyzer.py`)

The heart of the Etsy SEO suite is the `analyzer.py` script, which processes listing data and generates a detailed `SEOReport`. It evaluates listings across five weighted dimensions to produce a final score (0-100) and a corresponding letter grade (A–F).

### 5-Dimension Scoring System

The engine applies specific weights to different listing components based on their impact on the Etsy search algorithm:

| Dimension | Weight | Max Score | Logic |
|-----------|--------|-----------|-------|
| **Title** | 30% | 100 | Length (40-140 chars), keyword placement, and category relevance. |
| **Tags** | 25% | 100 | Quantity (13 tags), character limits (20 chars), and long-tail usage. |
| **Description** | 20% | 100 | First 160 characters (meta description), keyword density, and CTA presence. |
| **Attributes** | 15% | 100 | Completeness of structured data fields. |
| **Images** | 10% | 100 | Quantity and Alt text optimization. |

### Grade Assignment
The `SEOGrade` Enum defines the threshold for listing quality:
*   **A (Excellent):** 90-100
*   **B (Good):** 70-89
*   **C (Average):** 50-69
*   **D (Poor):** 30-49
*   **F (Critical):** 0-29

**Sources:** [etsy-seo/SKILL.md:29-37](), [etsy-seo/scripts/analyzer.py:28-34](), [etsy-seo/scripts/analyzer.py:127-136]()

---

## Data Structures & Logic Flow

The analyzer uses several `dataclasses` to maintain state during the audit process.

### Logical Entity Mapping
This diagram bridges the Natural Language concepts (like "SEO Score") to the internal Python classes.

**Diagram: SEO Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Listing Data"]
        B["SEO Audit"]
        C["Scorecard"]
        D["Optimization Steps"]
    end

    subgraph "Code Entity Space (analyzer.py)"
        A --> LInfo["ListingInfo (class)"]
        B --> SReport["SEOReport (class)"]
        C --> SScore["SEOScore (class)"]
        D --> AItems["action_items (List[Dict])"]
    end

    LInfo --> SReport
    SScore --> SReport
    SReport --> AItems
```
**Sources:** [etsy-seo/scripts/analyzer.py:102-114](), [etsy-seo/scripts/analyzer.py:127-136](), [etsy-seo/scripts/analyzer.py:175-187]()

### Execution Flow
The `analyze_title` function demonstrates the granular scoring logic used across the engine.

**Diagram: Title Analysis Logic Flow**
```mermaid
graph TD
    Start["analyze_title(title, category)"] --> LenCheck["Check Length (len)"]
    LenCheck -- "< 40 chars" --> Short["Score -20; Issue: Too Short"]
    LenCheck -- "> 140 chars" --> Long["Score -30; Issue: Exceeds Limit"]
    LenCheck -- "80-140 chars" --> Ideal["Optimal Length"]

    Ideal --> KWCheck["Check ETSY_KEYWORDS"]
    KWCheck -- "0 Keywords Found" --> NoKW["Score -25; Issue: No Category KWs"]
    KWCheck -- "1 Keyword Found" --> LowKW["Score -10; Suggest: Add More"]
    
    NoKW --> ReadCheck["Readability Check (Word Count)"]
    LowKW --> ReadCheck
    
    ReadCheck --> Final["Return Tuple[Score, TitleAnalysis]"]
```
**Sources:** [etsy-seo/scripts/analyzer.py:193-232]()

---

## Keyword & Tag Libraries

The analyzer relies on a built-in library to suggest improvements without requiring external API calls.

### `ETSY_KEYWORDS` Library
The `ETSY_KEYWORDS` dictionary contains curated, high-intent phrases for major Etsy categories including:
*   `jewelry`: "personalized necklace", "birthstone ring", "minimalist earrings".
*   `home_decor`: "farmhouse decor", "personalized sign", "macrame".
*   `wedding`: "wedding invitation", "cake topper", "bridesmaid gift".
*   `default`: Generic high-traffic terms like "handmade", "custom", "gift".

### `LONG_TAIL_TEMPLATES`
To improve "Tags" and "Title" scores, the engine applies templates to core keywords to generate long-tail variations:
*   `{keyword} for her`
*   `personalized {keyword}`
*   `custom {keyword}`
*   `{keyword} gift`

**Sources:** [etsy-seo/scripts/analyzer.py:41-81](), [etsy-seo/scripts/analyzer.py:84-95]()

---

## Companion Skills

The `etsy-seo` core is supplemented by two specialized skills that provide deeper strategic guidance.

### 1. Etsy SEO Tags (`etsy-seo-tags`)
Focuses specifically on the **13-tag strategy**.
*   **Strategy:** Ensures all 13 slots are utilized.
*   **Rules:** Enforces the 20-character limit per tag.
*   **Optimization:** Focuses on attribute-based tagging (color, material, size) and synonym expansion.

### 2. Etsy Keyword Research (`etsy-keyword-research`)
Focuses on market trends and competitive positioning.
*   **Competitor Analysis:** Identifies keyword gaps relative to top-ranking listings.
*   **Seasonal Trends:** Frameworks for updating keywords for holidays (Mother's Day, Christmas).
*   **Action Plans:** Provides a 4-phase implementation timeline (Quick Wins → Long-term growth).

**Sources:** [etsy-seo-tags/SKILL.md:1-12](), [etsy-keyword-research/SKILL.md:1-12](), [etsy-keyword-research/SKILL.md:39-47]()

## Usage & Implementation

The tools can be invoked via CLI for individual listing audits or integrated into larger AI workflows.

### CLI Examples
*   **Full Audit:** `python3 scripts/analyzer.py '{"title": "...", "tags": [...]}'`
*   **Demo Mode:** `python3 scripts/analyzer.py --demo`

### Action Plan Output
The final `SEOReport` includes a prioritized `action_items` list:
1.  **High Priority:** Title rewrites and missing tag additions (highest impact on `SEOScore`).
2.  **Medium Priority:** First 160 characters of description and attribute filling.
3.  **Low Priority:** Image Alt text and secondary image additions.

**Sources:** [etsy-seo/SKILL.md:60-83](), [etsy-seo/SKILL.md:138-146](), [etsy-seo/scripts/analyzer.py:175-187]()

---

# Page: Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)

# 4.3 Platform-Specific SEO Skills (Shopify, eBay, WooCommerce, Walmart)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ebay-seo/SKILL.md](ebay-seo/SKILL.md)
- [ecommerce-feed-management/SKILL.md](ecommerce-feed-management/SKILL.md)

</details>



This page provides a technical reference for the platform-specific SEO skills within the eCommerce-Skills library. These skills are designed to move beyond generic SEO advice by targeting the unique algorithmic requirements of individual marketplaces and CMS platforms. This includes the **Cassini** algorithm for eBay, **Content Quality Scores** for Walmart, and technical schema/feed requirements for Shopify and WooCommerce.

## System Architecture: Multi-Platform SEO Logic

The SEO skills operate by mapping platform-specific ranking factors to a structured optimization pipeline. While the `ecommerce-feed-management` skill provides the data integrity foundation, individual SEO skills specialize in the synthesis of platform metadata.

### Data Flow for Listing Optimization

The following diagram illustrates how the system processes raw product data into platform-optimized listings.

**Title: Platform SEO Synthesis Workflow**
```mermaid
graph TD
    subgraph "Input Space"
        A["Raw Product Data"] --> B["ecommerce-keyword-research"]
        B --> C["Marketplace Context"]
    end

    subgraph "Logic Space (SKILL.md)"
        C --> D["ebay-seo (Cassini)"]
        C --> E["shopify-seo (Liquid/Schema)"]
        C --> F["walmart-listing-optimization"]
        C --> G["woocommerce-seo (WP Meta)"]
    end

    subgraph "Output Space"
        D --> H["Item Specifics & Best Match"]
        E --> I["JSON-LD & URL Structure"]
        F --> J["Content Quality Score"]
        G --> K["Product Schema & Meta Tags"]
    end

    subgraph "Monitoring Layer"
        H & I & J & K --> L["ecommerce-feed-management"]
    end
```
**Sources:** [ebay-seo/SKILL.md:1-15](), [ecommerce-feed-management/SKILL.md:18-27]()

---

## eBay SEO & The Cassini Algorithm

The `ebay-seo` skill focuses on the **Cassini** search engine, which prioritizes buyer engagement and listing completeness over simple keyword density.

### Key Ranking Factors
The skill implements optimization strategies for the following Cassini vectors:
1.  **Best Match Optimization:** Aligning listing data with the core algorithm that determines default search results [ebay-seo/SKILL.md:13-13]().
2.  **Item Specifics:** Generating comprehensive attribute sets to ensure visibility in filtered search results [ebay-seo/SKILL.md:9-9]().
3.  **Listing Quality Score:** Improving the ratio of impressions to conversions, a critical factor for eBay ranking [ebay-seo/SKILL.md:11-11]().

### Technical Implementation Patterns
| Feature | Implementation Focus |
| :--- | :--- |
| **Title Optimization** | 80-character limit, front-loading high-intent keywords [ebay-seo/SKILL.md:8-8](). |
| **Category Selection** | Strategic placement in primary and secondary categories to maximize reach [ebay-seo/SKILL.md:10-10](). |
| **Seller Performance** | Integrating account health metrics (Late Shipment Rate, Tracking Uploaded) into SEO strategy [ebay-seo/SKILL.md:12-12](). |

**Sources:** [ebay-seo/SKILL.md:1-15]()

---

## Walmart Listing Optimization

The Walmart SEO skill centers on the **Content Quality Score (CQS)**, a numerical representation of how well a listing meets Walmart's data standards.

### Content Quality Dimensions
The skill analyzes and generates content based on four primary pillars:
*   **Product Name:** Concise titles (50-75 characters) excluding promotional phrases.
*   **Description:** Use of high-value keywords within the "About This Item" section.
*   **Key Features:** Optimization of the 3-10 bullet points required for high CQS.
*   **Attributes:** Filling "Recommended" and "Additional" attributes to improve filter-based discoverability.

---

## Shopify & WooCommerce Technical SEO

Unlike marketplace-specific SEO, Shopify and WooCommerce skills focus on technical infrastructure and structured data.

### Shopify SEO Patterns
*   **Schema Markup:** Automated generation of `Product` and `BreadcrumbList` JSON-LD.
*   **URL Structure:** Optimization of handles and nested collection paths.
*   **Liquid Optimization:** Ensuring meta titles and descriptions are dynamically pulled from SEO fields rather than standard product titles.

### WooCommerce SEO Patterns
*   **WP Meta Integration:** Coordination with plugins (Yoast/RankMath) for XML sitemap generation.
*   **Product Tags & Categories:** Technical structuring of taxonomies to prevent keyword cannibalization.
*   **Breadcrumb Implementation:** Validating schema-compliant breadcrumb trails for Google Search Console.

---

## E-Commerce Feed Management

The `ecommerce-feed-management` skill serves as the technical auditor for all platform-specific SEO efforts. It ensures that the optimized content is correctly syndicated and indexed.

### Feed Health Audit Pipeline
The skill executes a four-step diagnostic process to maintain SEO integrity across channels:

1.  **Missing SKU Detection:** Identifying products that are live in the CMS but missing from the marketplace feed [ecommerce-feed-management/SKILL.md:20-20]().
2.  **Attribute Completeness Validation:** Checking for null values in critical SEO fields (GTIN, Brand, Color, Size) [ecommerce-feed-management/SKILL.md:20-20]().
3.  **Sync Error Diagnostics:** Parsing platform API errors to resolve feed rejection issues [ecommerce-feed-management/SKILL.md:41-41]().
4.  **Data Quality Benchmarking:** Comparing feed health against industry standards for the specific platform [ecommerce-feed-management/SKILL.md:26-26]().

**Title: Feed Management Logic Flow**
```mermaid
flowchart LR
    subgraph "Input"
        URL["Product Feed URL/File"]
        REQS["Marketplace Requirements"]
    end

    subgraph "ecommerce-feed-management (Core)"
        Audit["Attribute Completeness Audit"]
        Diag["Sync Error Diagnosis"]
        Health["Feed Health Report"]
    end

    subgraph "Platform Specifics"
        Audit --> Amazon["Amazon Flat File"]
        Audit --> Shopify["Shopify Product API"]
        Audit --> Walmart["Walmart Spec 4.0"]
    end

    URL & REQS --> Audit
    Audit --> Diag --> Health
```
**Sources:** [ecommerce-feed-management/SKILL.md:20-45]()

---

## Cross-Platform Keyword Research Methodology

The `ecommerce-keyword-research` skill provides the raw data utilized by the platform-specific SEO skills. It distinguishes between:

*   **Informational Keywords:** Targeted at Shopify/WooCommerce blog content.
*   **Transactional Keywords:** Targeted at eBay/Walmart listing titles and item specifics.
*   **Long-Tail Variations:** Used for Etsy tags and Amazon backend search terms.

### Usage Example: Integrating eBay SEO
To invoke the eBay-specific logic within an AI agent:
```bash
# Install the skill
npx skills add nexscope/ebay-seo

# Execute SEO Audit
"Analyze my eBay electronics listing. Optimize the item specifics for Cassini and check if my title meets the 80-character best practices."
```
**Sources:** [ebay-seo/SKILL.md:19-28]()

---

# Page: Platform-Specific Skill Collections

# Platform-Specific Skill Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section provides an overview of the specialized skill suites tailored for major e-commerce platforms: **Shopify**, **Etsy**, **TikTok Shop**, **eBay**, and **Walmart**. While the library contains many cross-platform strategic tools, these collections focus on the unique algorithms, technical requirements, and seller ecosystems of each specific marketplace.

## Overview of Platform Suites

The eCommerce-Skills library organizes its 142 skills into clusters that address the full lifecycle of a seller on a specific platform—from initial store setup and SEO to advanced advertising and brand protection [README.md:7-11]().

### Platform Capability Mapping
The following diagram illustrates how natural language requests are routed through the system's platform-specific logic.

**Platform Routing Logic**
```mermaid
graph TD
    UserPrompt["User Natural Language Input"] --> Extraction["Skill Extraction Logic"]
    Extraction --> PlatformID{"Identify Platform"}
    
    PlatformID -- "Shopify/DTC" --> ShopifySuite["Shopify Skills Suite"]
    PlatformID -- "Etsy" --> EtsySuite["Etsy Skills Suite"]
    PlatformID -- "TikTok Shop" --> TikTokSuite["TikTok Shop Skills Suite"]
    PlatformID -- "Marketplaces" --> MarketSuite["eBay & Walmart Suites"]

    subgraph "Code Entities"
        ShopifySuite --> S1["shopify-seo"]
        ShopifySuite --> S2["profit-margin-calculator-shopify"]
        EtsySuite --> E1["etsy-seo"]
        EtsySuite --> E2["etsy-keyword-research"]
        TikTokSuite --> T1["profit-margin-calculator-tiktok"]
        TikTokSuite --> T2["tiktok-influencer-marketing"]
        MarketSuite --> M1["walmart-review-checker"]
        MarketSuite --> M2["ebay-review-checker"]
    end
```
**Sources:** [README.md:102-105](), [README.md:123-127](), [ecommerce-ppc-strategy-planner/SKILL.md:27-31]()

---

## Shopify Skills Suite
The Shopify suite is designed for Direct-to-Consumer (DTC) brands. It focuses on the "full-stack" nature of owning a storefront, including theme optimization, conversion rate optimization (CRO), and email retention.

*   **Key Skills:** Includes `shopify-seo`, `profit-margin-calculator-shopify`, and `shopify-speed-optimization`.
*   **Focus:** Managing the entire customer journey, from external traffic acquisition to post-purchase email flows [ecommerce-email-marketing-builder/SKILL.md:14-16]().
*   **DTC Logic:** Uses metrics like CAC (Customer Acquisition Cost) and LTV (Lifetime Value) which are central to independent storefronts [README.md:103]().

For details, see [Shopify Skills Suite](#5.1).

**Sources:** [README.md:103](), [ecommerce-email-marketing-builder/SKILL.md:14-16]()

---

## Etsy Skills Suite
Etsy skills are specialized for the handmade, vintage, and creative goods market. The suite emphasizes visual storytelling and the platform's unique SEO requirements.

*   **Key Skills:** `etsy-seo`, `etsy-keyword-research`, and `etsy-seo-tags`.
*   **SEO Specifics:** Tailored to Etsy's 13-tag limit (≤20 characters each) and title constraints (≤140 characters) [product-description-generator/SKILL.md:40]().
*   **Strategy:** Focuses on "gift buyer" personas and luxury/friendly brand tones [product-description-generator/SKILL.md:54-56]().

For details, see [Etsy Skills Suite](#5.2).

**Sources:** [product-description-generator/SKILL.md:40](), [product-description-generator/SKILL.md:54-56]()

---

## TikTok Shop Skills Suite
The TikTok Shop suite addresses the "Social Commerce" model, where content and commerce are tightly integrated. It focuses on viral potential, creator partnerships, and rapid fulfillment.

*   **Key Skills:** `profit-margin-calculator-tiktok`, `tiktok-influencer-marketing`, and `brand-protection-tiktok`.
*   **Content Focus:** Optimizes for short-form video hooks and conversational descriptions [product-description-generator/SKILL.md:41]().
*   **Financials:** Includes logic for affiliate commissions and "Fulfilled by TikTok" (FBT) fees [README.md:104]().

For details, see [TikTok Shop Skills Suite](#5.3).

**Sources:** [README.md:104](), [product-description-generator/SKILL.md:41]()

---

## eBay & Walmart Skills Suites
These suites cover the traditional marketplace giants. They focus on algorithmic ranking (Cassini for eBay, Content Quality Score for Walmart) and high-volume retail operations.

*   **Key Skills:** `ebay-review-checker`, `walmart-review-checker`, and `walmart-listing-optimization`.
*   **Listing Constraints:** Handles specific character limits (e.g., Walmart's ≤75 character titles vs eBay's ≤80) [product-description-generator/SKILL.md:37-38]().
*   **Protection:** Includes specialized brand protection tools like `brand-protection-ebay` (VeRO) and `brand-protection-walmart` [README.md:119-122]().

For details, see [eBay & Walmart Skills Suites](#5.4).

**Sources:** [README.md:119-122](), [product-description-generator/SKILL.md:37-38]()

---

## Technical Integration Diagram
The following diagram shows how platform-specific metadata in the `SKILL.md` files interacts with the underlying Python analysis engines.

**Skill-to-Engine Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Optimize my Etsy tags'"]
        P2["'Calculate TikTok ROI'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        S_ETSY["etsy-seo/SKILL.md"]
        S_TT["profit-margin-calculator-tiktok/SKILL.md"]
    end

    subgraph "Code Entity Space (Python Engines)"
        E_ETSY["etsy-seo/analyzer.py"]
        E_TT["profit-margin-calculator/calculator.py"]
    end

    P1 --> S_ETSY
    P2 --> S_TT
    S_ETSY --> E_ETSY
    S_TT --> E_TT
```
**Sources:** [product-description-generator/SKILL.md:40-41](), [README.md:104]()

---

# Page: Shopify Skills Suite

# Shopify Skills Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [shopify-app-recommendations/SKILL.md](shopify-app-recommendations/SKILL.md)
- [shopify-blog-strategy/SKILL.md](shopify-blog-strategy/SKILL.md)
- [shopify-cart-abandonment/SKILL.md](shopify-cart-abandonment/SKILL.md)
- [shopify-checkout-customization/SKILL.md](shopify-checkout-customization/SKILL.md)
- [shopify-dropshipping/SKILL.md](shopify-dropshipping/SKILL.md)
- [shopify-email-flows/SKILL.md](shopify-email-flows/SKILL.md)
- [shopify-facebook-instagram-shop/SKILL.md](shopify-facebook-instagram-shop/SKILL.md)
- [shopify-google-channel/SKILL.md](shopify-google-channel/SKILL.md)
- [shopify-international/SKILL.md](shopify-international/SKILL.md)
- [shopify-inventory-management/SKILL.md](shopify-inventory-management/SKILL.md)
- [shopify-landing-page-builder/SKILL.md](shopify-landing-page-builder/SKILL.md)
- [shopify-loyalty-program/SKILL.md](shopify-loyalty-program/SKILL.md)
- [shopify-migration/SKILL.md](shopify-migration/SKILL.md)
- [shopify-page-speed/SKILL.md](shopify-page-speed/SKILL.md)
- [shopify-product-photography-guide/SKILL.md](shopify-product-photography-guide/SKILL.md)
- [shopify-speed-optimization/SKILL.md](shopify-speed-optimization/SKILL.md)
- [shopify-subscription-setup/SKILL.md](shopify-subscription-setup/SKILL.md)
- [shopify-tax-compliance/SKILL.md](shopify-tax-compliance/SKILL.md)
- [shopify-theme-optimization/SKILL.md](shopify-theme-optimization/SKILL.md)
- [shopify-upsell-cross-sell/SKILL.md](shopify-upsell-cross-sell/SKILL.md)
- [shopify-wholesale-channel/SKILL.md](shopify-wholesale-channel/SKILL.md)

</details>



The Shopify Skills Suite is a comprehensive collection of over 20 specialized AI skills designed to manage the entire lifecycle of a Shopify store. These skills range from technical performance audits and theme optimizations to strategic marketing integrations and international expansion frameworks. Each skill operates as a standalone expert module that can be invoked to diagnose, plan, and execute specific e-commerce operations.

## Architecture & Data Flow

The Shopify skills follow a standardized execution pattern. While they do not provide direct API integration (to maintain platform security and portability), they ingest store metadata (themes, apps, URLs) to generate structured implementation plans and diagnostic reports [shopify-app-recommendations/SKILL.md:50-51]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language requirements are routed to specific skill entities within the `nexscope-ai/eCommerce-Skills` repository.

**Skill Routing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Input"
        A["'My store is slow'"]
        B["'Need to sell in EU'"]
        C["'Recover lost sales'"]
        D["'Better product photos'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        direction LR
        S1["shopify-page-speed"]
        S2["shopify-international"]
        S3["shopify-cart-abandonment"]
        S4["shopify-product-photography-guide"]
    end

    subgraph "Execution Output"
        O1["Core Web Vitals Plan"]
        O2["Shopify Markets Config"]
        O3["Email/SMS Sequence"]
        O4["UGC/Studio Guidelines"]
    end

    A --> S1 --> O1
    B --> S2 --> O2
    C --> S3 --> O3
    D --> S4 --> O4
```
**Sources:** [shopify-page-speed/SKILL.md:20-27](), [shopify-international/SKILL.md:9-11](), [shopify-cart-abandonment/SKILL.md:9-11]().

---

## Core Performance & Technical Skills

These skills focus on the technical health of the Shopify Liquid environment and the optimization of the storefront's delivery.

### Shopify Page Speed & Theme Optimization
The `shopify-page-speed` skill focuses on Core Web Vitals (LCP, FID, CLS) by auditing the impact of third-party apps and Liquid code efficiency [shopify-page-speed/SKILL.md:18-20]().

*   **Key Function:** Diagnoses performance bottlenecks and provides theme-specific optimization guides [shopify-page-speed/SKILL.md:40-41]().
*   **Data Inputs:** Store URL, active theme name, and a list of installed apps [shopify-page-speed/SKILL.md:37-38]().

### App Stack & Infrastructure
The `shopify-app-recommendations` skill acts as a cost and performance auditor for the Shopify App Store ecosystem [shopify-app-recommendations/SKILL.md:2-3]().

| Skill Name | Primary Objective | Key Output |
| :--- | :--- | :--- |
| `shopify-app-recommendations` | Cost/Performance Audit | App stack ROI & conflict analysis [shopify-app-recommendations/SKILL.md:41-47]() |
| `shopify-migration` | Platform Transition | Data mapping and SEO preservation strategy |
| `shopify-tax-compliance` | Regulatory Safety | Nexus and VAT configuration frameworks |

**Sources:** [shopify-page-speed/SKILL.md:1-57](), [shopify-app-recommendations/SKILL.md:1-57]().

---

## Conversion & Retention Skills

This sub-suite targets the bottom of the funnel, focusing on reducing friction in the `checkout.liquid` (or Checkout Extensibility) and maximizing Customer Lifetime Value (LTV).

### Cart Recovery & Checkout Customization
The `shopify-cart-abandonment` skill designs multi-channel recovery flows involving Email, SMS, and exit-intent triggers [shopify-cart-abandonment/SKILL.md:9-11](). This is complemented by `shopify-checkout-customization`, which focuses on "Checkout Extensibility" to add trust elements and custom fields [shopify-checkout-customization/SKILL.md:9-11]().

**Conversion Data Flow**
```mermaid
sequenceDiagram
    participant User as "AI Agent"
    participant Skill as "shopify-cart-abandonment"
    participant Framework as "Recovery Logic"

    User->>Skill: "Analyze my 15% recovery rate"
    Skill->>Framework: "Identify Friction Points"
    Note right of Framework: "Audit checkout.liquid / Extensibility"
    Framework-->>Skill: "Sequence: Email 1 (1hr) -> SMS (24hr)"
    Skill-->>User: "Implementation Plan + App Recs"
```
**Sources:** [shopify-cart-abandonment/SKILL.md:17-22](), [shopify-checkout-customization/SKILL.md:9-11]().

### Loyalty & Subscriptions
*   **`shopify-loyalty-program`**: Designs points-based or tiered VIP systems to increase repeat purchase rates.
*   **`shopify-subscription-setup`**: Provides frameworks for recurring billing models using Shopify's native subscription APIs or third-party apps.
*   **`shopify-upsell-cross-sell`**: Focuses on Average Order Value (AOV) via post-purchase offers and "frequently bought together" logic.

---

## Channel & Growth Skills

These skills manage the integration of the Shopify store with external sales channels and international markets.

### Multi-Channel Integration
The suite includes dedicated skills for the major Shopify Sales Channels:
*   **`shopify-google-channel`**: Optimizes the Google Merchant Center (GMC) feed and Performance Max campaigns [shopify-google-channel/SKILL.md:9-11]().
*   **`shopify-facebook-instagram-shop`**: Manages product tagging, social catalog syncing, and social checkout [shopify-facebook-instagram-shop/SKILL.md:9-11]().
*   **`shopify-wholesale-channel`**: Configures B2B expansion via Shopify Plus Wholesale or specialized apps for tiered pricing.

### Internationalization (Shopify Markets)
The `shopify-international` skill utilizes the **Shopify Markets** framework to manage multi-currency, translation, and localized pricing strategies [shopify-international/SKILL.md:9-11](). It provides a "Market Selection Matrix" to prioritize expansion regions based on duties, taxes, and shipping logistics.

**Sources:** [shopify-google-channel/SKILL.md:1-57](), [shopify-facebook-instagram-shop/SKILL.md:1-57](), [shopify-international/SKILL.md:1-57]().

---

## Content & Marketing Execution

Skills dedicated to driving organic traffic and brand authority within the Shopify ecosystem.

*   **`shopify-blog-strategy`**: Focuses on internal linking, product education, and SEO-driven buying guides [shopify-blog-strategy/SKILL.md:9-11]().
*   **`shopify-landing-page-builder`**: Provides frameworks for high-converting seasonal promo pages and collection page optimization [shopify-landing-page-builder/SKILL.md:9-11]().
*   **`shopify-product-photography-guide`**: Establishes visual standards for UGC (User Generated Content) and studio shots to improve conversion rates.

**Sources:** [shopify-blog-strategy/SKILL.md:1-57](), [shopify-landing-page-builder/SKILL.md:1-57]().

---

## Operational Skills

Backend management skills for inventory and fulfillment.

*   **`shopify-inventory-management`**: Handles multi-location inventory logic, transfers, and demand forecasting using ABC analysis [shopify-inventory-management/SKILL.md:9-11]().
*   **`shopify-dropshipping`**: Specialized for supplier integration (e.g., DSers, CJ Dropshipping) and automated fulfillment workflows [shopify-dropshipping/SKILL.md:9-11]().

**Sources:** [shopify-inventory-management/SKILL.md:1-57](), [shopify-dropshipping/SKILL.md:1-57]().

---

# Page: Etsy Skills Suite

# Etsy Skills Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [etsy-advertising/SKILL.md](etsy-advertising/SKILL.md)
- [etsy-competitor-analysis/SKILL.md](etsy-competitor-analysis/SKILL.md)
- [etsy-custom-orders/SKILL.md](etsy-custom-orders/SKILL.md)
- [etsy-digital-products/SKILL.md](etsy-digital-products/SKILL.md)
- [etsy-listing-photography/SKILL.md](etsy-listing-photography/SKILL.md)
- [etsy-multi-shop/SKILL.md](etsy-multi-shop/SKILL.md)
- [etsy-offsite-ads/SKILL.md](etsy-offsite-ads/SKILL.md)
- [etsy-pricing-strategy/SKILL.md](etsy-pricing-strategy/SKILL.md)
- [etsy-print-on-demand/SKILL.md](etsy-print-on-demand/SKILL.md)
- [etsy-product-description/SKILL.md](etsy-product-description/SKILL.md)
- [etsy-review-strategy/SKILL.md](etsy-review-strategy/SKILL.md)
- [etsy-seasonal-strategy/SKILL.md](etsy-seasonal-strategy/SKILL.md)
- [etsy-seller-guide/SKILL.md](etsy-seller-guide/SKILL.md)
- [etsy-shipping-strategy/SKILL.md](etsy-shipping-strategy/SKILL.md)
- [etsy-shop-analytics/SKILL.md](etsy-shop-analytics/SKILL.md)
- [etsy-shop-branding/SKILL.md](etsy-shop-branding/SKILL.md)
- [etsy-shop-setup/SKILL.md](etsy-shop-setup/SKILL.md)
- [etsy-social-media-marketing/SKILL.md](etsy-social-media-marketing/SKILL.md)
- [etsy-star-seller/SKILL.md](etsy-star-seller/SKILL.md)

</details>



The Etsy Skills Suite is a comprehensive collection of over 20 specialized tools designed to manage the full lifecycle of an Etsy shop. These skills provide a structured framework for shop initialization, brand development, algorithmic optimization (SEO), and advanced operational strategies like Print-on-Demand (POD) and multi-shop scaling.

## Suite Architecture & Data Flow

The Etsy Skills Suite operates on a standardized execution pattern where the AI agent acts as a strategic consultant. Each skill follows a "Current State Assessment → Gap Identification → Implementation Roadmap" lifecycle.

### Skill-to-Platform Mapping
The following diagram illustrates how the natural language requirements of a seller map to specific code entities (SKILL.md manifests) within the repository.

**Diagram: Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Seller Objectives (Natural Language)"
        OBJ1["'I want to rank higher in search'"]
        OBJ2["'I need to scale production'"]
        OBJ3["'I want to manage multiple brands'"]
        OBJ4["'How do I handle custom requests?'"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        S1["etsy-seo/SKILL.md"]
        S2["etsy-keyword-research/SKILL.md"]
        S3["etsy-print-on-demand/SKILL.md"]
        S4["etsy-multi-shop/SKILL.md"]
        S5["etsy-custom-orders/SKILL.md"]
    end

    OBJ1 --> S1
    OBJ1 --> S2
    OBJ2 --> S3
    OBJ3 --> S4
    OBJ4 --> S5
```
**Sources:** [etsy-seo/SKILL.md:1-10](), [etsy-print-on-demand/SKILL.md:1-11](), [etsy-multi-shop/SKILL.md:1-11](), [etsy-custom-orders/SKILL.md:1-11]()

## Core Operational Skills

### Shop Initialization & Branding
The suite begins with foundational skills for shop setup and identity. These skills guide the user through the Etsy Seller Handbook standards for visual and structural shop integrity.

*   **`etsy-shop-setup`**: Handles the technical checklist for opening a shop, including payment settings and initial shop policies.
*   **`etsy-shop-branding`**: Focuses on visual identity, including shop banners, icons, and the "About" section storytelling.
*   **`etsy-seller-guide`**: A master reference skill that coordinates overall best practices for new and intermediate sellers.

**Sources:** [etsy-shop-setup/SKILL.md:1-10](), [etsy-shop-branding/SKILL.md:1-10](), [etsy-seller-guide/SKILL.md:1-10]()

### Algorithmic Optimization (SEO)
Etsy SEO is managed through a triad of skills that address the distinct components of the Etsy search algorithm (often referred to as "Cassini" or the Etsy Search Engine).

| Skill Name | Primary Function | Key Output |
| :--- | :--- | :--- |
| `etsy-seo` | Overall shop and listing audit | 5-dimension scoring report |
| `etsy-keyword-research` | High-volume/Low-competition discovery | Long-tail keyword clusters |
| `etsy-seo-tags` | Optimization of the 13-tag limit | Tag sets (≤20 chars per tag) |
| `etsy-product-description` | Conversion-focused copywriting | FABE-formatted descriptions |

**Sources:** [etsy-seo/SKILL.md:1-10](), [etsy-product-description/SKILL.md:1-11]()

## Marketing & Advertising Strategy

The advertising suite distinguishes between internal marketplace traffic and external acquisition.

### Advertising Logic Flow
The `etsy-advertising` and `etsy-offsite-ads` skills utilize a ROI-centric logic to determine budget allocation.

**Diagram: Advertising Decision Logic**
```mermaid
graph TD
    START["User Query: 'Optimize Ads'"] --> PROC["etsy-advertising/SKILL.md"]
    PROC --> DECIDE{"Is Profit Margin > 15%?"}
    DECIDE -- "Yes" --> OPT1["Scale Promoted Listings"]
    DECIDE -- "No" --> OPT2["etsy-offsite-ads/SKILL.md: Analyze Opt-out"]
    
    OPT1 --> ROAS["Calculate Target ROAS"]
    OPT2 --> MARGIN["Fee Impact Analysis"]
```
**Sources:** [etsy-advertising/SKILL.md:11-22](), [etsy-offsite-ads/SKILL.md:11-22]()

## Advanced Business Models

The suite provides specialized logic for modern Etsy business models that deviate from traditional handmade inventory.

*   **Digital Products (`etsy-digital-products`)**: Focuses on the "Create Once, Sell Forever" model. Implementation covers delivery setup, PDF templates, and printable optimization [etsy-digital-products/SKILL.md:1-11]().
*   **Print-on-Demand (`etsy-print-on-demand`)**: Manages the integration of 3rd party production partners like Printful and Printify. Key functions include niche selection and mockup strategy [etsy-print-on-demand/SKILL.md:1-11]().
*   **Custom Orders (`etsy-custom-orders`)**: Provides templates for communication and pricing frameworks for "Made to Order" items, ensuring timelines and return policies are clearly defined [etsy-custom-orders/SKILL.md:1-11]().

## Performance & Scaling

### Shop Analytics & Star Seller
For established shops, the suite focuses on maintenance and scaling through:
1.  **`etsy-shop-analytics`**: Interpreting traffic sources and conversion rates.
2.  **`etsy-star-seller`**: A dedicated skill for maintaining the Star Seller badge by optimizing response times, shipping speed, and review ratings.
3.  **`etsy-multi-shop`**: Logic for managing multiple Etsy storefronts, focusing on category separation and brand differentiation [etsy-multi-shop/SKILL.md:1-11]().

### Seasonal & Competitive Intelligence
*   **`etsy-seasonal-strategy`**: A calendar-based framework for holiday preparation and listing refreshes [etsy-seasonal-strategy/SKILL.md:1-11]().
*   **`etsy-competitor-analysis`**: Systematic research into competitor pricing, bestsellers, and market gaps [etsy-competitor-analysis/SKILL.md:1-11]().

## Implementation Details

All Etsy skills follow a uniform metadata structure in their `SKILL.md` files, ensuring compatibility with the Nexscope CLI and AI agents.

```yaml
name: etsy-skill-name
description: "Brief capability summary"
metadata:
  nexscope:
    category: etsy
```

### Key Functions across the Suite:
- **`Current state assessment`**: Extracts existing shop data provided by the user [etsy-advertising/SKILL.md:42-42]().
- **`Priority action items`**: Categorizes tasks into "Quick Wins" vs "Long-term" [etsy-pricing-strategy/SKILL.md:43-43]().
- **`KPIs to track`**: Defines success metrics specific to the skill (e.g., ROAS for ads, Conversion Rate for SEO) [etsy-seasonal-strategy/SKILL.md:46-46]().

**Sources:** [etsy-advertising/SKILL.md:1-7](), [etsy-pricing-strategy/SKILL.md:1-7](), [etsy-seasonal-strategy/SKILL.md:1-7]()

---

# Page: TikTok Shop Skills Suite

# TikTok Shop Skills Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tiktok-creator-marketplace/SKILL.md](tiktok-creator-marketplace/SKILL.md)
- [tiktok-shop-ads/SKILL.md](tiktok-shop-ads/SKILL.md)
- [tiktok-shop-affiliate-program/SKILL.md](tiktok-shop-affiliate-program/SKILL.md)
- [tiktok-shop-branding/SKILL.md](tiktok-shop-branding/SKILL.md)
- [tiktok-shop-compliance/SKILL.md](tiktok-shop-compliance/SKILL.md)
- [tiktok-shop-content-strategy/SKILL.md](tiktok-shop-content-strategy/SKILL.md)
- [tiktok-shop-conversion/SKILL.md](tiktok-shop-conversion/SKILL.md)
- [tiktok-shop-creator-management/SKILL.md](tiktok-shop-creator-management/SKILL.md)
- [tiktok-shop-cross-border/SKILL.md](tiktok-shop-cross-border/SKILL.md)
- [tiktok-shop-customer-service/SKILL.md](tiktok-shop-customer-service/SKILL.md)
- [tiktok-shop-fulfillment/SKILL.md](tiktok-shop-fulfillment/SKILL.md)
- [tiktok-shop-inventory/SKILL.md](tiktok-shop-inventory/SKILL.md)
- [tiktok-shop-listing-optimization/SKILL.md](tiktok-shop-listing-optimization/SKILL.md)
- [tiktok-shop-pricing/SKILL.md](tiktok-shop-pricing/SKILL.md)
- [tiktok-shop-product-research/SKILL.md](tiktok-shop-product-research/SKILL.md)
- [tiktok-shop-promotions/SKILL.md](tiktok-shop-promotions/SKILL.md)
- [tiktok-shop-returns/SKILL.md](tiktok-shop-returns/SKILL.md)
- [tiktok-shop-reviews/SKILL.md](tiktok-shop-reviews/SKILL.md)
- [tiktok-shop-shipping/SKILL.md](tiktok-shop-shipping/SKILL.md)
- [tiktok-shop-trending-products/SKILL.md](tiktok-shop-trending-products/SKILL.md)

</details>



The **TikTok Shop Skills Suite** is a comprehensive collection of over 20 specialized skills designed to navigate the unique intersection of social media and e-commerce. Unlike traditional marketplaces, TikTok Shop requires a tight coupling of content creation, creator management, and rapid-response logistics. This suite provides the strategic frameworks and implementation roadmaps necessary to manage the entire lifecycle of a TikTok Shop, from initial product research to viral inventory management.

## Suite Architecture & Data Flow

The TikTok Shop skills operate within the standard Nexscope Skill Lifecycle: **Extraction → Gap Identification → Research → Synthesis**. However, they are specifically tuned for the high-velocity nature of TikTok, emphasizing "viral readiness" and "creator-led growth."

### System Interaction Diagram: Natural Language to Code Entity
This diagram illustrates how a user's natural language request maps to specific TikTok Shop skill entities and their underlying metadata.

```mermaid
graph TD
    User["User Query (e.g., 'How do I find creators?')"] --> Router["Skill Router"]
    
    subgraph "TikTok Shop Skill Entities"
        Router --> TSCM["tiktok-creator-marketplace/SKILL.md"]
        Router --> TSCS["tiktok-shop-content-strategy/SKILL.md"]
        Router --> TSAP["tiktok-shop-affiliate-program/SKILL.md"]
    end

    subgraph "Metadata & Attributes"
        TSCM --- TSCM_Meta["category: tiktok-shop<br/>status: Beta"]
        TSCS --- TSCS_Meta["category: tiktok-shop<br/>status: Beta"]
        TSAP --- TSAP_Meta["category: tiktok-shop<br/>status: Beta"]
    end

    TSCM_Meta --> Framework["Nexscope Framework Engine"]
    Framework --> Output["Structured Implementation Plan"]
```

**Sources:** [tiktok-creator-marketplace/SKILL.md:1-15](), [tiktok-shop-content-strategy/SKILL.md:1-15](), [tiktok-shop-affiliate-program/SKILL.md:1-15]()

## Core Skill Domains

The suite is categorized into five functional pillars: Growth, Operations, Marketing, Compliance, and Analytics.

### 1. Growth & Product Strategy
These skills focus on identifying "TikTok-native" products and building a brand identity that resonates with the platform's demographic.

| Skill Name | Role | Key Functions |
|:---|:---|:---|
| `tiktok-shop-product-research` | Sourcing | Identifying high-margin, visually demonstrable products. |
| `tiktok-shop-trending-products` | Trend Analysis | Leveraging real-time hashtag and sound trends for product selection. |
| `tiktok-shop-branding` | Identity | Defining content pillars and brand storytelling [tiktok-shop-branding/SKILL.md:3](). |
| `tiktok-shop-pricing` | Revenue | Strategy for competitive pricing in a discovery-led environment. |

**Sources:** [tiktok-shop-branding/SKILL.md:1-15](), [tiktok-shop-pricing/SKILL.md:1-7]()

### 2. Marketing & Creator Ecosystem
The core of TikTok Shop's success lies in its creator-driven model. These skills manage the bridge between the seller and the audience.

```mermaid
graph LR
    subgraph "Creator Ecosystem Management"
        A["tiktok-creator-marketplace"] -- "Recruitment" --> B["tiktok-shop-creator-management"]
        B -- "Briefing & Approval" --> C["tiktok-shop-content-strategy"]
        C -- "Performance Data" --> D["tiktok-shop-affiliate-program"]
        D -- "Commission Payouts" --> A
    end
    
    subgraph "Paid Amplification"
        E["tiktok-shop-ads"] -- "Shopping Ads" --> C
    end
```

*   **`tiktok-creator-marketplace`**: Strategy for finding and negotiating with creators [tiktok-creator-marketplace/SKILL.md:3]().
*   **`tiktok-shop-creator-management`**: Managing relationships, briefs, and content approvals [tiktok-shop-creator-management/SKILL.md:3]().
*   **`tiktok-shop-affiliate-program`**: Commission structures and sample management [tiktok-shop-affiliate-program/SKILL.md:3]().
*   **`tiktok-shop-content-strategy`**: Trending formats, hooks, and hashtag strategies [tiktok-shop-content-strategy/SKILL.md:3]().
*   **`tiktok-shop-ads`**: Product, Video, and Live Shopping Ads bidding strategies [tiktok-shop-ads/SKILL.md:3]().

**Sources:** [tiktok-creator-marketplace/SKILL.md:9-11](), [tiktok-shop-creator-management/SKILL.md:9-11](), [tiktok-shop-affiliate-program/SKILL.md:9-11](), [tiktok-shop-content-strategy/SKILL.md:9-11](), [tiktok-shop-ads/SKILL.md:9-11]()

### 3. Operations & Fulfillment
TikTok Shop imposes strict SLAs. These skills ensure the backend can handle the "viral spike" common on the platform.

*   **`tiktok-shop-fulfillment`**: Configuration for Fulfilled by TikTok (FBT) vs. self-fulfillment [tiktok-shop-fulfillment/SKILL.md:3]().
*   **`tiktok-shop-inventory`**: Demand forecasting specifically for viral stock planning [tiktok-shop-inventory/SKILL.md:3]().
*   **`tiktok-shop-shipping` & `tiktok-shop-returns`**: Managing shipping templates and reverse logistics.
*   **`tiktok-shop-customer-service`**: Optimizing response times and dispute resolution to maintain shop health [tiktok-shop-customer-service/SKILL.md:3]().

**Sources:** [tiktok-shop-fulfillment/SKILL.md:9-11](), [tiktok-shop-inventory/SKILL.md:9-11](), [tiktok-shop-customer-service/SKILL.md:9-11]()

### 4. Compliance & Global Expansion
Navigating the regulatory landscape of social commerce.

*   **`tiktok-shop-compliance`**: Managing restricted products and intellectual property guidelines [tiktok-shop-compliance/SKILL.md:3]().
*   **`tiktok-shop-cross-border`**: Market selection and localization for international TikTok selling [tiktok-shop-cross-border/SKILL.md:3]().

**Sources:** [tiktok-shop-compliance/SKILL.md:9-11](), [tiktok-shop-cross-border/SKILL.md:9-11]()

## Technical Implementation

Each skill in this suite follows a standardized installation and output format.

### Installation
Skills are added globally via the Nexscope CLI:
```bash
npx skills add nexscope-ai/eCommerce-Skills --skill [skill-name] -g
```

### Execution Logic
When a skill is invoked (e.g., `tiktok-shop-conversion`), the AI agent executes the following internal logic:
1.  **Current State Assessment**: Analyzes existing PDPs, hooks, and checkout flows [tiktok-shop-conversion/SKILL.md:19-22]().
2.  **Gap Identification**: Compares the setup against TikTok best practices (e.g., 3-second hook rule).
3.  **Actionable Roadmap**: Generates priority items, ranging from "Quick Wins" to "Long-term" strategies [tiktok-shop-conversion/SKILL.md:41-46]().

### Constraints
*   **Strategic vs. API**: These skills provide expert guidance and frameworks; they do not perform direct TikTok API writes (e.g., they won't automatically upload a video) [tiktok-shop-ads/SKILL.md:50-52]().
*   **Validation**: Recommendations are based on platform-wide best practices and must be validated against specific shop metrics [tiktok-shop-fulfillment/SKILL.md:50-52]().

**Sources:** [tiktok-shop-conversion/SKILL.md:17-47](), [tiktok-shop-ads/SKILL.md:48-53](), [tiktok-shop-fulfillment/SKILL.md:48-53]()

---

# Page: eBay & Walmart Skills Suites

# eBay & Walmart Skills Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ebay-advertising/SKILL.md](ebay-advertising/SKILL.md)
- [ebay-product-research/SKILL.md](ebay-product-research/SKILL.md)
- [ebay-seller-guide/SKILL.md](ebay-seller-guide/SKILL.md)
- [ebay-seller-tools/SKILL.md](ebay-seller-tools/SKILL.md)
- [ebay-seo/SKILL.md](ebay-seo/SKILL.md)
- [walmart-price-tracker/SKILL.md](walmart-price-tracker/SKILL.md)

</details>



The eBay and Walmart Skills Suites provide a comprehensive set of AI-driven tools for marketplace management, focusing on platform-specific algorithms (Cassini, Walmart Connect), fee structures, and seller performance metrics. These skills enable sellers to optimize listings, manage advertising campaigns, and monitor competitive pricing dynamics.

## eBay Skill Suite Architecture

The eBay suite is centered around the **Cassini search algorithm** and the specific requirements of the eBay marketplace, including unique listing formats (Auction vs. Fixed Price) and the Top Rated Seller program.

### Core eBay Skills

| Skill Name | Purpose | Key Functions |
|:---|:---|:---|
| `ebay-seller-guide` | Marketplace fundamentals | Account setup, seller level progression, and Global Shipping Program [ebay-seller-guide/SKILL.md:7-14]() |
| `ebay-seo` | Cassini optimization | Item specifics completion, title keyword placement, and Best Match algorithm [ebay-seo/SKILL.md:7-14]() |
| `ebay-advertising` | Paid visibility | Promoted Listings (Standard/Advanced) and Offsite Ads fee calculation [ebay-advertising/SKILL.md:7-15]() |
| `ebay-product-research` | Market analysis | Sell-through rate calculation and completed listings analysis [ebay-product-research/SKILL.md:7-13]() |
| `ebay-seller-tools` | Automation & Scaling | Repricing software comparison and API integration strategy [ebay-seller-tools/SKILL.md:7-14]() |

### Data Flow: eBay Optimization
This diagram illustrates how the eBay skills interact with platform-specific data entities to drive seller performance.

**eBay Strategy Generation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Optimize for Cassini')"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        EB_SEO["ebay-seo/SKILL.md"]
        EB_ADV["ebay-advertising/SKILL.md"]
        EB_PR["ebay-product-research/SKILL.md"]
    end

    subgraph "Platform Logic"
        Cassini["Cassini Search Algorithm"]
        Promoted["Promoted Listings Standard/Advanced"]
        Metrics["Seller Performance Metrics"]
    end

    UserPrompt --> EB_SEO
    EB_SEO --> Cassini
    EB_SEO --> Metrics
    EB_PR --> EB_ADV
    EB_ADV --> Promoted
    Promoted -.->|"Organic Boost"| Cassini
```
**Sources:** [ebay-seo/SKILL.md:1-15](), [ebay-advertising/SKILL.md:1-15](), [ebay-product-research/SKILL.md:1-15]()

## Walmart Skill Suite Architecture

The Walmart suite focuses on the Walmart Marketplace ecosystem, specifically targeting listing quality scores, Walmart Connect advertising, and the Walmart Fulfillment Services (WFS) model.

### Walmart Price Tracker
The `walmart-price-tracker` skill is a specialized monitoring tool designed to analyze marketplace pricing trends and competitor positioning.

*   **Logic:** Analyzes price bands and competitor lists to generate repricing strategies [walmart-price-tracker/SKILL.md:37-41]().
*   **Benchmarks:** Utilizes US/EU market data to provide actionable pricing frameworks [walmart-price-tracker/SKILL.md:50-50]().

### Implementation Details: Price Tracking
The following diagram maps the monitoring and strategy generation process within the Walmart ecosystem.

**Walmart Price Monitoring Workflow**
```mermaid
graph LR
    subgraph "Input Data"
        URL["Product URL/Category"]
        CompList["Competitor List"]
    end

    subgraph "walmart-price-tracker/SKILL.md"
        TrendAnal["Price Trend Analysis"]
        BandAnal["Price Band Analysis"]
        StratGen["Repricing Strategy Generation"]
    end

    subgraph "Walmart Marketplace"
        BuyBox["Buy Box Competition"]
        WFS["WFS Fee Impact"]
    end

    URL --> TrendAnal
    CompList --> BandAnal
    TrendAnal --> StratGen
    BandAnal --> StratGen
    StratGen --> BuyBox
    StratGen -.-> WFS
```
**Sources:** [walmart-price-tracker/SKILL.md:20-41]()

## Platform-Specific Algorithms & Metrics

### eBay: Cassini & Seller Performance
The `ebay-seo` skill specifically addresses the **Cassini algorithm**, which prioritizes listing quality and seller reliability. Key factors addressed include:
*   **Item Specifics:** Mandatory and recommended attributes that drive search filter visibility [ebay-seo/SKILL.md:9-9]().
*   **Seller Performance:** Metrics such as defect rate and late shipment rate that directly impact Best Match ranking [ebay-seo/SKILL.md:12-13]().

### eBay Advertising Structure
The `ebay-advertising` skill manages three distinct ad types:
1.  **Promoted Listings Standard:** Cost-per-sale model based on category ad rates [ebay-advertising/SKILL.md:7-7]().
2.  **Promoted Listings Advanced:** CPC-based bidding for keyword targeting [ebay-advertising/SKILL.md:8-8]().
3.  **Offsite Ads:** External traffic acquisition with specific fee calculations [ebay-advertising/SKILL.md:9-9]().

### Walmart: Listing Quality & Price
The Walmart suite emphasizes the **Content Quality Score**, which is critical for winning the Buy Box. The `walmart-price-tracker` supports this by ensuring price competitiveness, a primary factor in Walmart's ranking logic [walmart-price-tracker/SKILL.md:20-20]().

## Installation and Setup

All skills in these suites can be installed via the `npx skills add` or `clawhub install` commands.

| Platform | Installation Command |
|:---|:---|
| eBay SEO | `npx skills add nexscope/ebay-seo` [ebay-seo/SKILL.md:19-19]() |
| eBay Advertising | `npx skills add nexscope/ebay-advertising` [ebay-advertising/SKILL.md:19-19]() |
| Walmart Price Tracker | `clawhub install walmart-price-tracker` [walmart-price-tracker/SKILL.md:32-32]() |

**Sources:** [ebay-seo/SKILL.md:17-20](), [walmart-price-tracker/SKILL.md:29-33](), [ebay-advertising/SKILL.md:17-20]()

---

# Page: Pricing, Profitability & Competitor Intelligence Skills

# Pricing, Profitability & Competitor Intelligence Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [competitive-pricing-strategy/SKILL.md](competitive-pricing-strategy/SKILL.md)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section covers the specialized skills used to manage the financial health and competitive positioning of an e-commerce business. These tools bridge the gap between raw market data and actionable pricing decisions by calculating platform-specific margins, monitoring competitor movements, and optimizing for both profitability and market share.

## System Architecture: Financial & Competitive Intelligence

The intelligence layer operates by ingesting product data (COGS, dimensions, platform) and competitive signals (competitor URLs, review clusters) to output financial roadmaps and pricing adjustments.

### Logic Flow: From Data to Decision
The following diagram illustrates how the skills process natural language inputs into structured financial and competitive outputs.

**Data Flow: Financial & Competitive Engine**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt: 'My product costs $8, I sell for $34 on Shopify...'"]
        CompInput["User Prompt: 'Check these Amazon competitor URLs...'"]
    end

    subgraph "Code Entity Space: Pricing & Profit"
        P_Calc["profit-margin-calculator-*"]
        D_Price["dynamic-pricing-ecommerce"]
        MAP["minimum-advertised-price"]
        
        Input --> P_Calc
        P_Calc -->|"Calculates"| BreakEven["Break-even ROAS & Max CPA"]
        BreakEven --> D_Price
    end

    subgraph "Code Entity Space: Intelligence"
        R_Check["review-checker-suite"]
        C_Price["competitor-price-analysis"]
        Diff["product-differentiation-*"]

        CompInput --> R_Check
        CompInput --> C_Price
        R_Check -->|"L1-L4 Analysis"| Authenticity["Authenticity Score"]
        C_Price -->|"Price Mapping"| Elasticity["Elasticity Signals"]
    end

    D_Price & Authenticity & Elasticity --> Final["Actionable Pricing Strategy"]
```
**Sources:** [README.md:85-108](), [ecommerce-ppc-strategy-planner/SKILL.md:26-34](), [competitive-pricing-strategy/SKILL.md:7-14]()

---

## [6.1] Profit Margin Calculator Skills
The profit margin calculators provide high-precision financial modeling tailored to the specific fee structures of major e-commerce platforms. These skills move beyond simple "Price - Cost" math by accounting for fulfillment overhead, platform-specific referral fees, and advertising limits.

*   **Platform Specifics:** Includes `profit-margin-calculator-amazon` for FBA/Referral fees, `profit-margin-calculator-shopify` for CAC/LTV analysis, `profit-margin-calculator-tiktok` for affiliate commissions, and `profit-margin-calculator-walmart` for WFS fees.
*   **Key Metrics:** Automatically calculates **Break-even ROAS** (1 / Profit Margin) and **Max CPA** (AOV × Profit Margin).

For details, see [Profit Margin Calculator Skills](#6.1).

**Sources:** [README.md:102-105](), [ecommerce-ppc-strategy-planner/SKILL.md:126-151]()

---

## [6.2] Pricing Strategy & Optimization Skills
These skills manage the "active" side of pricing—how to position products against the market and how to change prices dynamically based on demand and compliance.

*   **Strategic Positioning:** `competitive-pricing-strategy` handles price mapping (Premium vs. Value) and psychological techniques like charm pricing or anchoring.
*   **Compliance & Monitoring:** `minimum-advertised-price` (MAP) ensures brand integrity across multi-channel distributors, while `competitor-price-tracker` monitors for shifts in the competitive landscape.
*   **Optimization:** `price-optimization-tool` utilizes A/B testing and margin modeling to find the "sweet spot" for conversion versus profit.

For details, see [Pricing Strategy & Optimization Skills](#6.2).

**Sources:** [README.md:106-108](), [competitive-pricing-strategy/SKILL.md:1-14]()

---

## [6.3] Competitor Analysis & Review Intelligence Skills
Intelligence skills focus on "mining" the market for gaps and validating the competitive landscape. This includes the `review-checker` suite, which uses progressive levels of analysis (L1–L4) to detect fake feedback and suspicious time-clustering of reviews.

### Competitor Intelligence Mapping
This diagram shows how the `review-checker` and `differentiation` skills interact with web data to produce competitive reports.

**Logic Flow: Competitor Analysis Engine**
```mermaid
graph LR
    subgraph "Extraction"
        WF["web_fetch"]
        WS["web_search"]
    end

    subgraph "Code Entities"
        RC["amazon-review-checker"]
        PA["product-review-analysis"]
        PD["product-differentiation-amazon"]
    end

    WF --> RC
    WS --> PA
    RC -->|"Identifies"| Clusters["Time-Clustering Patterns"]
    PA -->|"Extracts"| PainPoints["Customer Pain Points"]
    PainPoints --> PD
    PD -->|"Generates"| USP["Unique Selling Propositions"]
```

*   **Review Integrity:** `amazon-review-checker`, `ebay-review-checker`, and `walmart-review-checker` assess authenticity and verified purchase validation.
*   **Market Gap Analysis:** `product-review-analysis` mines 1-star and 3-star reviews to identify common customer frustrations that can be solved by your product.
*   **Differentiation:** `product-differentiation` (available for Amazon, eBay, Shopify, TikTok) helps define USPs by comparing your specs against the top 5 competitors.

For details, see [Competitor Analysis & Review Intelligence Skills](#6.3).

**Sources:** [README.md:89-94](), [README.md:123-126](), [product-description-generator/SKILL.md:157-175](), [ecommerce-content-marketing/SKILL.md:143-176]()

---

# Page: Profit Margin Calculator Skills

# Profit Margin Calculator Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The Profit Margin Calculator skills provide platform-specific financial modeling for Amazon, Shopify, TikTok Shop, and Walmart. These tools move beyond simple arithmetic to incorporate complex platform-specific variables such as fulfillment fees (FBA/WFS/FBT), referral percentages, advertising costs (CAC), and return rates to determine true net profitability and break-even points.

## Platform-Specific Calculators

The system logic is divided into four specialized calculators, each tailored to the unique fee structures and data points of the respective platform.

### 1. Amazon (`profit-margin-calculator-amazon`)
Calculates net profit by accounting for the Amazon FBA (Fulfillment by Amazon) ecosystem. It breaks down referral fees (typically 8-15%), fulfillment fees based on size/weight tiers, and monthly storage costs.
*   **Key Output:** Break-even ROAS for PPC campaigns and pricing recommendations to maintain target margins [README.md:68-69]().

### 2. Shopify & DTC (`profit-margin-calculator-shopify`)
Focuses on the Direct-to-Consumer (DTC) unit economics. Unlike marketplace calculators, this focuses heavily on Customer Acquisition Cost (CAC) and Lifetime Value (LTV).
*   **Key Variables:** Ad spend, payment processing fees (Shopify Payments/PayPal), 3PL (Third Party Logistics) costs, and shipping rates [README.md:103]().

### 3. TikTok Shop (`profit-margin-calculator-tiktok`)
Optimized for the social commerce model where affiliate marketing and viral return rates significantly impact the bottom line.
*   **Key Variables:** Affiliate commissions, platform service fees, Fulfilled by TikTok (FBT) costs, and estimated return rates which are often higher in social commerce [README.md:104]().

### 4. Walmart (`profit-margin-calculator-walmart`)
Modeled on Walmart Marketplace and Walmart Fulfillment Services (WFS).
*   **Key Variables:** WFS fulfillment fees, storage fees, and referral fee categories [README.md:105]().

---

## Technical Architecture & Data Flow

The Profit Margin calculators follow a standardized execution lifecycle to ensure accuracy even when users provide incomplete financial data.

### System Entity Map: Natural Language to Financial Logic

The following diagram illustrates how natural language inputs are mapped to the internal calculation logic and platform-specific fee constants.

**Diagram: Financial Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Prompt: 'My product costs $10, I sell for $30 on Amazon'"]
    end

    subgraph "Code Entity Space: profit-margin-calculator-amazon"
        Extract["Step 1: Extraction Engine"]
        Gaps["Step 2: Gap Identification"]
        Logic["Step 3: Calculation Engine"]
        Output["Step 4: Synthesis (Report)"]
        
        FEES["FBA Fee Table"]
        REF["Referral Fee Rules"]
    end

    Input --> Extract
    Extract -->|"Price: $30, COGS: $10"| Gaps
    Gaps -->|"Missing: Weight/Dims"| Logic
    FEES -.-> Logic
    REF -.-> Logic
    Logic -->|"Net Margin %"| Output
```
**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:64-118](), [README.md:102-105]()

---

## Core Calculation Frameworks

The skills utilize several standardized financial frameworks to provide actionable advice beyond just "margin."

### ROAS & Break-even Analysis
The calculators integrate with the `ecommerce-ppc-strategy-planner` logic to define the relationship between margins and advertising viability.

| Metric | Formula | Description |
| :--- | :--- | :--- |
| **Break-even ROAS** | $1 \div \text{Profit Margin}$ | The minimum ROAS required to avoid a net loss on ad spend. |
| **Max CPA** | $\text{AOV} \times \text{Profit Margin}$ | The maximum dollar amount allowed to acquire a customer. |
| **Target ROAS** | $\text{Break-even ROAS} \times 1.5$ | A recommended target for sustainable scaling. |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:126-151]()

### Execution Lifecycle

The skills process data through a four-step pipeline:

1.  **Extraction:** Parsing the user prompt for `price`, `COGS` (Cost of Goods Sold), `shipping_cost`, and `ad_spend`.
2.  **Gap Identification:** Identifying missing critical variables (e.g., if a user mentions Amazon but forgets FBA dimensions).
3.  **Research & Estimation:** If data is missing, the skill uses `web_search` to find category benchmarks or platform fee schedules [product-description-generator/SKILL.md:136-150]().
4.  **Synthesis:** Generating a structured report including:
    *   Gross Margin vs. Net Margin.
    *   Contribution Margin (after variable costs).
    *   Pricing Recommendations (e.g., "Increase price by $2.50 to maintain 20% Net").

---

## Implementation Detail: Platform Fee Logic

The system distinguishes between fixed and variable platform costs during the `Logic` phase.

**Diagram: Data Flow for Net Profit Calculation**
```mermaid
flowchart LR
    subgraph "Inputs"
        Price["Retail Price"]
        COGS["Product Cost"]
        Ship["Inbound Shipping"]
    end

    subgraph "Platform_Specific_Logic"
        direction TB
        AMZ["Amazon: Referral + FBA + Storage"]
        SHP["Shopify: Gateway + App Fees + CAC"]
        TT["TikTok: Affiliate % + FBT + Returns"]
        WMT["Walmart: WFS + Referral"]
    end

    subgraph "Synthesis_Output"
        Net["Net Profit ($)"]
        Perc["Margin (%)"]
        BER["Break-even ROAS"]
    end

    Price --> AMZ & SHP & TT & WMT
    COGS --> AMZ & SHP & TT & WMT
    Ship --> AMZ & SHP & TT & WMT

    AMZ & SHP & TT & WMT --> Net
    Net --> Perc
    Perc --> BER
```
**Sources:** [README.md:102-105](), [ecommerce-ppc-strategy-planner/SKILL.md:123-135]()

### Batch SKU Analysis
While individual prompts are common, the skills are designed to handle batch analysis. Users can provide a list of SKUs with associated costs, and the skill will identify "Bleeders" (negative margin) vs. "Leaders" (high contribution margin) to suggest budget reallocation [ecommerce-ppc-strategy-planner/SKILL.md:22-35]().

**Sources:** [README.md:1-122](), [ecommerce-ppc-strategy-planner/SKILL.md:1-151](), [product-description-generator/SKILL.md:1-181]()

---

# Page: Pricing Strategy & Optimization Skills

# Pricing Strategy & Optimization Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [competitive-pricing-strategy/SKILL.md](competitive-pricing-strategy/SKILL.md)
- [dynamic-pricing-ecommerce/SKILL.md](dynamic-pricing-ecommerce/SKILL.md)
- [minimum-advertised-price/SKILL.md](minimum-advertised-price/SKILL.md)
- [walmart-price-tracker/SKILL.md](walmart-price-tracker/SKILL.md)

</details>



The Pricing Strategy & Optimization skills suite provides technical frameworks for data-driven price positioning, automated repricing logic, and compliance monitoring across e-commerce marketplaces. These skills bridge the gap between raw market data and actionable financial strategy by implementing models for price elasticity, psychological anchoring, and demand-based adjustments.

## Core Pricing Frameworks

The system utilizes several specialized skills to handle different aspects of the pricing lifecycle, from initial positioning to automated daily adjustments.

### Competitive Pricing Strategy
The `competitive-pricing-strategy` skill serves as the foundational layer for market positioning. It implements four primary positioning models: Premium, Value, Penetration, and Skimming [competitive-pricing-strategy/SKILL.md:8-8](). It also handles psychological pricing techniques such as charm pricing and anchoring [competitive-pricing-strategy/SKILL.md:9-9]().

### Dynamic Pricing & Repricing
The `dynamic-pricing-ecommerce` skill focuses on automated adjustments based on real-time signals. It supports both rule-based and algorithmic models, incorporating margin floor and ceiling guardrails to prevent "race to the bottom" scenarios [dynamic-pricing-ecommerce:7-12]().

### MAP Compliance
The `minimum-advertised-price` skill provides the legal and operational framework for brand protection. It generates MAP policy documents, dealer compliance checklists, and enforcement escalation procedures [minimum-advertised-price/SKILL.md:43-43]().

## System Architecture & Data Flow

The pricing skills operate by consuming market context and outputting structured implementation plans. The following diagram illustrates the flow from data extraction to strategy synthesis.

**Pricing Strategy Execution Flow**
```mermaid
graph TD
    subgraph "Input Layer"
        A["Product URL/Category"] --> D["Extraction Engine"]
        B["Competitor List"] --> D
        C["Margin Requirements"] --> D
    end

    subgraph "Processing Logic"
        D --> E["Price Elasticity Analysis"]
        D --> F["Competitor Price Mapping"]
        E --> G["Strategy Synthesis"]
        F --> G
        H["Margin Guardrails"] --> G
    end

    subgraph "Output Entities"
        G --> I["Repricing Rules"]
        G --> J["MAP Policy"]
        G --> K["Price Band Analysis"]
    end

    style G stroke-width:2px
```
Sources: [competitive-pricing-strategy/SKILL.md:7-14](), [dynamic-pricing-ecommerce/SKILL.md:7-14](), [minimum-advertised-price/SKILL.md:24-29]()

## Technical Implementation Details

### Competitor Tracking & Analysis
The `walmart-price-tracker` and `competitor-price-tracker` (generic) tools are designed to monitor marketplace trends. For Walmart specifically, the system analyzes price bands and competitor positioning to recommend specific repricing actions [walmart-price-tracker/SKILL.md:20-20,41-41]().

**Entity Association: Natural Language to Code**
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1["'Monitor Walmart prices'"]
        NL2["'Set a price floor'"]
        NL3["'Enforce MAP'"]
    end

    subgraph "Code Entity Space"
        CE1["walmart-price-tracker/SKILL.md"]
        CE2["dynamic-pricing-ecommerce/SKILL.md"]
        CE3["minimum-advertised-price/SKILL.md"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
Sources: [walmart-price-tracker/SKILL.md:3-15](), [dynamic-pricing-ecommerce/SKILL.md:12-12](), [minimum-advertised-price/SKILL.md:3-11]()

### Key Capabilities Matrix

| Skill | Key Functions | Target Platforms |
| :--- | :--- | :--- |
| `competitive-pricing-strategy` | A/B testing, psychological pricing, margin-based fee calc | Amazon, Shopify, Walmart, Etsy, TikTok Shop |
| `dynamic-pricing-ecommerce` | Demand-based pricing, price elasticity, repricer setup | Amazon, Walmart, Shopify |
| `minimum-advertised-price` | Policy generation, violation monitoring, dealer checklists | Multi-channel |
| `walmart-price-tracker` | Price band analysis, trend tracking, competitor comparison | Walmart |

Sources: [competitive-pricing-strategy/SKILL.md:7-14](), [dynamic-pricing-ecommerce/SKILL.md:7-14](), [minimum-advertised-price/SKILL.md:27-27](), [walmart-price-tracker/SKILL.md:25-25]()

## Operational Workflows

### 1. Dynamic Repricing Setup
To implement a dynamic model, the agent follows a sequence of defining guardrails before activating live adjustments:
1. **Extraction:** Identify current margins and platform fees [competitive-pricing-strategy/SKILL.md:10-10]().
2. **Gap Identification:** Compare current price against competitor price mapping [competitive-pricing-strategy/SKILL.md:7-7]().
3. **Synthesis:** Define `Margin Floor` and `Margin Ceiling` guardrails [dynamic-pricing-ecommerce/SKILL.md:12-12]().
4. **Execution:** Generate rules for time-based or competitor-responsive adjustments [dynamic-pricing-ecommerce/SKILL.md:7-7]().

### 2. MAP Enforcement Workflow
The `minimum-advertised-price` skill generates a structured escalation path:
* **Detection:** Monitoring violations across channels [minimum-advertised-price/SKILL.md:22-22]().
* **Documentation:** Generating the MAP policy document [minimum-advertised-price/SKILL.md:43-43]().
* **Enforcement:** Executing the escalation procedure (Warning -> Sanction -> Termination) [minimum-advertised-price/SKILL.md:43-43]().

## Limitations and Constraints
* **Data Dependency:** Accuracy is strictly dependent on the quality of provided business data (COGS, shipping costs, etc.) [minimum-advertised-price/SKILL.md:51-51]().
* **Regional Benchmarks:** Market data is primarily optimized for US/EU regions [walmart-price-tracker/SKILL.md:50-50]().
* **Strategic Focus:** These skills design the **strategy and framework**; they do not replace dedicated SaaS scrapers or API-based auto-repricers but provide the logic to configure them [minimum-advertised-price/SKILL.md:54-54](), [walmart-price-tracker/SKILL.md:52-52]().

Sources: [minimum-advertised-price/SKILL.md:49-54](), [walmart-price-tracker/SKILL.md:47-52]()

---

# Page: Competitor Analysis & Review Intelligence Skills

# Competitor Analysis & Review Intelligence Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The Competitor Analysis & Review Intelligence suite provides AI-driven tools for auditing market landscapes, verifying the authenticity of competitor feedback, and identifying product differentiation opportunities. These skills utilize multi-platform scraping (via `web_search` and `web_fetch`) and heuristic analysis to detect review manipulation, extract customer pain points, and map competitor pricing strategies.

## Review Checker Suite

The review checker suite consists of `amazon-review-checker`, `ebay-review-checker`, and `walmart-review-checker`. These skills perform deep forensic analysis of product reviews to determine authenticity and identify suspicious patterns.

### Progressive Analysis Levels (L1–L4)
The suite operates across four progressive depth levels:
*   **L1: Metadata Scan**: Analysis of basic review metadata (dates, verified purchase status, rating distribution) [README.md:89-91]().
*   **L2: Linguistic Analysis**: Detection of repetitive phrasing, unnatural tone, and "incentivized" language patterns.
*   **L3: Time-Clustering Detection**: Identifying "review bursts" where a high volume of positive reviews appears in a short window, often indicating a manipulation campaign.
*   **L4: Cross-Platform Verification**: Comparing review profiles across different marketplaces to find inconsistencies in brand reputation.

### Implementation Details: Review Authenticity
The system identifies red flags through specific data structures, similar to the logic found in the `detector.py` script for brand protection [brand-protection/brand-protection-amazon/scripts/detector.py:183-212]().

**Review Forensic Workflow**
1.  **Fetch**: Retrieve review content using `web_fetch` or `web_search` snippets [product-description-generator/SKILL.md:117-127]().
2.  **Filter**: Categorize reviews into 1-star (pain points), 3-star (balanced), and 5-star (praise patterns) [ecommerce-content-marketing/SKILL.md:155-160]().
3.  **Score**: Apply authenticity scoring based on "Verified Purchase" badges and time-stamps.

### Code Entity Space: Review Analysis Flow
The following diagram bridges the Natural Language requests to the internal logic of the review and competitor analysis skills.

**System Entity Mapping: Review & Competitor Analysis**
```mermaid
graph TD
    User["User Prompt"] -- "Analyze reviews/competitors" --> Controller["Skill Controller"]
    
    subgraph "Natural Language Space"
        User
    end

    subgraph "Code Entity Space (SKILL.md & Scripts)"
        Controller --> ModeA["Mode A: Build/Create"]
        Controller --> ModeB["Mode B: Audit/Optimize"]
        
        ModeA --> InsightMining["Customer Insight Mining"]
        ModeB --> GapAnalysis["Keyword/Feature Gap Analysis"]
        
        InsightMining --> ReviewSources["Review Sources (Amazon, Reddit, Trustpilot)"]
        GapAnalysis --> CompetitorScraper["web_fetch (Competitor URLs)"]
        
        ReviewSources --> SentimentLogic["SentimentKeywordsLibrary"]
        CompetitorScraper --> ScoreLogic["Keyword Scoring (1-9 pts)"]
    end
    
    SentimentLogic --> Output["Analysis Report (Pain Points/USPs)"]
    ScoreLogic --> Output
```
Sources: [ecommerce-content-marketing/SKILL.md:139-154](), [product-description-generator/SKILL.md:113-173](), [brand-protection/brand-protection-amazon/scripts/detector.py:183-201]()

---

## Product Differentiation & Market Gap Analysis

The `product-differentiation` suite (available for Amazon, eBay, Shopify, and TikTok) focuses on extracting Unique Selling Propositions (USPs) by analyzing competitor weaknesses.

### Pain Point Mining
The skills utilize a "Customer Insight Mining" workflow to identify what customers hate about existing products in the category [ecommerce-content-marketing/SKILL.md:139-176]().
*   **3-Star Reviews**: Targeted for balanced feedback on what is missing.
*   **Reddit & Forums**: Searched for "unfiltered" complaints using `site:reddit.com "[product]" review OR feedback` [ecommerce-content-marketing/SKILL.md:148]().
*   **Feature Highlights**: Extracted from competitor praise to define "table stakes" features.

### USP Extraction Framework
The `product-description-generator` uses a scoring dimension to prioritize features for differentiation [product-description-generator/SKILL.md:157-173]():

| Dimension | Scoring Logic | Application |
| :--- | :--- | :--- |
| **Frequency** | Found in 3+ competitors | Table Stakes (Required) |
| **Relevance** | Core descriptor of the product | Primary USP |
| **Opportunity** | Few competitors mention this | Differentiation Gap |

Sources: [product-description-generator/SKILL.md:157-173](), [ecommerce-content-marketing/SKILL.md:139-176]()

---

## Competitor Price & Strategy Analysis

The `competitor-price-analysis` and `ecommerce-competitor-analysis` skills map the financial and strategic positioning of rivals.

### Price Mapping & Elasticity
The skills analyze price points across the market to calculate:
*   **Price Gaps**: Identifying "white space" in pricing tiers (e.g., a gap between $15 budget items and $50 luxury items).
*   **MAP Compliance Monitoring**: Detecting if competitors are violating Minimum Advertised Price, which often signals desperation or liquidation [brand-protection/brand-protection-amazon/scripts/detector.py:152-180]().

### Strategic Positioning
The `ecommerce-competitor-analysis` skill evaluates multi-channel presence by searching for brand footprints across TikTok, Instagram, and Amazon [ecommerce-content-marketing/SKILL.md:24-35]().

**Data Flow: Competitor Strategy Audit**
```mermaid
graph LR
    Input["Competitor URL/Handle"] --> Fetcher["web_fetch / web_search"]
    
    subgraph "Analysis Engine"
        Fetcher --> ContentAudit["Content Strategy Audit (Frequency/Tone)"]
        Fetcher --> PriceAudit["Price Mapping (MAP/Discounts)"]
        Fetcher --> SentimentAudit["Sentiment Analysis (Pain Points)"]
    end
    
    ContentAudit --> Report["Competitor Intelligence Report"]
    PriceAudit --> Report
    SentimentAudit --> Report
    
    Report --> Action["USP & Differentiation Strategy"]
```
Sources: [ecommerce-content-marketing/SKILL.md:17-35](), [brand-protection/brand-protection-amazon/scripts/detector.py:152-180](), [product-description-generator/SKILL.md:113-142]()

### Key Functions and Classes
While many skills are defined in `SKILL.md` files, the logic follows the patterns established in the Python-based detector engines:
*   `detect_hijackers()`: Monitors seller counts and Buy Box ownership to identify unauthorized competitors [brand-protection/brand-protection-amazon/scripts/detector.py:119-149]().
*   `detect_price_violations()`: Compares current listing prices against a defined `min_price` (MAP) [brand-protection/brand-protection-amazon/scripts/detector.py:152-180]().
*   `ViolationType`: Enum used to categorize competitor threats (HIJACKER, COUNTERFEIT, PRICE_VIOLATION) [brand-protection/brand-protection-amazon/scripts/detector.py:34-42]().

Sources: [brand-protection/brand-protection-amazon/scripts/detector.py:34-180]()

---

# Page: Operations, Supply Chain & Inventory Skills

# Operations, Supply Chain & Inventory Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



The Operations, Supply Chain & Inventory skills provide a technical framework for managing the physical lifecycle of products. This domain covers everything from warehouse efficiency and inventory health to international supply chain logistics and fulfillment SLAs across major platforms like Amazon, Shopify, TikTok Shop, and Walmart.

## Core Operational Architecture

The system utilizes a structured diagnostic approach to identify bottlenecks in the fulfillment chain. By combining statistical formulas (such as Safety Stock calculations) with platform-specific constraints (like Amazon's IPI or TikTok Shop's shipping SLAs), these skills allow agents to act as operational consultants.

### Natural Language to Operational Logic Mapping

The following diagram illustrates how natural language queries are routed to specific code-defined workflows and calculation engines.

**Operational Routing Diagram**
```mermaid
graph TD
    User["User Prompt"] --> Router["Skill Router"]
    
    subgraph "Logic Engines"
        Audit["Audit Workflow"]
        ABC["ABC Analysis Engine"]
        Safety["Safety Stock Engine"]
        Cost["Cost Benchmark Tool"]
    end

    Router -- "Stockouts / Overstock" --> Audit
    Router -- "Prioritization" --> ABC
    Router -- "Reorder Logic" --> Safety
    Router -- "3PL vs FBA" --> Cost

    Audit --> W_OPT["warehouse-optimization/SKILL.md"]
    ABC --> W_OPT
    Safety --> W_OPT
    Cost --> SC_OPT["supply-chain-optimization skills"]
```
Sources: [warehouse-optimization/SKILL.md:98-160](), [warehouse-optimization/SKILL.md:17-30]()

## Operational Domains

### 1. Warehouse & Inventory Management
This domain focuses on the internal efficiency of storage and picking operations. It utilizes the `warehouse-optimization` skill to perform deep audits of inventory health using metrics like **Inventory Turnover Rate** and **Days of Inventory (DOI)**.

*   **ABC Analysis:** Automatically classifies SKUs into A (High Priority), B (Standard), and C (Low Priority) tiers to optimize warehouse placement and replenishment frequency.
*   **Safety Stock Engine:** Implements the statistical formula $Z \times \sigma d \times \sqrt{L}$ to calculate buffer stock based on lead time variability and desired service levels.
*   **Fulfillment Models:** Supports specialized logic for Self-Fulfillment, FBA, WFS, 3PL, and Hybrid setups.

For details, see [Warehouse Optimization & Inventory Management Skills](#7.1).

Sources: [warehouse-optimization/SKILL.md:114-144](), [warehouse-optimization/SKILL.md:145-160](), [warehouse-optimization/SKILL.md:162-180]()

### 2. Supply Chain Optimization
Supply chain skills are platform-specific, addressing the unique fee structures and logistics requirements of different marketplaces.

| Skill Name | Primary Focus | Key Metrics |
|:---|:---|:---|
| `supply-chain-optimization-amazon` | FBA Efficiency | IPI Score, Aged Inventory, Storage Fees |
| `supply-chain-optimization-shopify` | DTC Logistics | Cash Flow, 3PL Contract Terms, Shipping Zones |
| `supply-chain-optimization-tiktok` | Social Commerce | Viral Growth Scaling, Affiliate Payouts, SLAs |
| `supply-chain-optimization-walmart` | WFS Integration | Pro Seller Status, WFS Storage Limits |

For details, see [Supply Chain Optimization Skills](#7.2).

Sources: [README.md:102-108](), [warehouse-optimization/SKILL.md:198-206]()

### 3. Shipping, Returns & Fulfillment
This domain covers the "Last Mile" and "Reverse Logistics" aspects of e-commerce. It includes skills for optimizing shipping rates across carriers (UPS, FedEx, USPS, DHL) and managing the financial impact of returns.

*   **Returns Management:** Analyzes root causes of returns to reduce logistics overhead.
*   **Feed Management:** Handles the technical syndication of product data across multiple sales channels.
*   **Checkout Optimization:** Focuses on reducing friction during the fulfillment selection process at checkout.

For details, see [Shipping, Returns & Feed Management Skills](#7.3).

Sources: [README.md:123-130](), [warehouse-optimization/SKILL.md:205-206]()

## System Integration Diagram

This diagram bridges the gap between high-level operational concepts and the specific file entities that execute them within the library.

**Code Entity Space Bridge**
```mermaid
graph LR
    subgraph "Natural Language Space"
        P1["'Calculate my reorder point'"]
        P2["'Why is my IPI score low?'"]
        P3["'Compare 3PL vs FBA'"]
    end

    subgraph "Code Entity Space"
        ROP["Reorder Point Formula"]
        IPI["IPI Diagnostic Logic"]
        Bench["Cost Benchmarks"]
        
        SKILL_W["warehouse-optimization/SKILL.md"]
        EVALS["warehouse-optimization/evals/evals.json"]
    end

    P1 --> ROP
    P2 --> IPI
    P3 --> Bench

    ROP --> SKILL_W
    IPI --> SKILL_W
    Bench --> SKILL_W
    
    SKILL_W -. "Validated by" .-> EVALS
```
Sources: [warehouse-optimization/SKILL.md:177-194](), [warehouse-optimization/evals/evals.json:6-9](), [warehouse-optimization/evals/evals.json:11-15]()

---

# Page: Warehouse Optimization & Inventory Management Skills

# Warehouse Optimization & Inventory Management Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inventory-tracking-software/SKILL.md](inventory-tracking-software/SKILL.md)
- [restock-alert/SKILL.md](restock-alert/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



The Warehouse Optimization and Inventory Management suite provides technical frameworks for diagnosing warehouse efficiency, calculating replenishment metrics, and managing multi-channel fulfillment health. These skills automate the mathematical modeling of inventory flow and provide platform-specific logic for Amazon (IPI), TikTok Shop (SLAs), and 3PL contract management.

## 1. Warehouse Optimization Skill (`warehouse-optimization`)

The `warehouse-optimization` skill is a diagnostic and advisory tool designed to reduce stockouts and overstock through statistical modeling and operational audits [warehouse-optimization/SKILL.md:2-3]().

### Audit Workflow Pipeline
The skill follows a five-step pipeline to transform raw warehouse data into an optimization roadmap [warehouse-optimization/SKILL.md:98-206]().

1.  **Data Collection**: Gathers fulfillment model (FBA, 3PL, etc.), SKU count, and order volume [warehouse-optimization/SKILL.md:100-112]().
2.  **Metric Calculation**: Computes Inventory Turnover, Days of Inventory (DOI), and Stockout Rates [warehouse-optimization/SKILL.md:114-144]().
3.  **ABC Analysis**: Segments SKUs into tiers based on revenue contribution [warehouse-optimization/SKILL.md:145-159]().
4.  **Replenishment Modeling**: Calculates Safety Stock and Reorder Points (ROP) [warehouse-optimization/SKILL.md:160-194]().
5.  **Cost Benchmarking**: Compares storage and fulfillment costs against industry standards [warehouse-optimization/SKILL.md:196-206]().

### Statistical Safety Stock Engine
The engine utilizes a statistical formula to determine buffer stock levels based on demand variability and service level targets [warehouse-optimization/SKILL.md:162-170]().

**Formula:**
`Safety Stock = Z × σd × √L`

| Variable | Definition | Code/Logic Reference |
| :--- | :--- | :--- |
| `Z` | Service level factor | 1.65 for 95%, 2.33 for 99% [warehouse-optimization/SKILL.md:167]() |
| `σd` | Standard deviation | Daily demand variability [warehouse-optimization/SKILL.md:168]() |
| `L` | Lead time | Total days from order to warehouse arrival [warehouse-optimization/SKILL.md:169]() |

**Reorder Point (ROP) Logic:**
`Reorder Point = (Avg Daily Sales × Lead Time) + Safety Stock` [warehouse-optimization/SKILL.md:179]()

### ABC Analysis Sub-system
The sub-system classifies inventory into three tiers to prioritize management efforts [warehouse-optimization/SKILL.md:149-154]().

| Class | SKU % | Revenue % | Strategy |
| :--- | :--- | :--- | :--- |
| **A** | ~20% | ~80% | Never stockout; 2-4 weeks safety stock [warehouse-optimization/SKILL.md:151-156]() |
| **B** | ~30% | ~15% | Standard replenishment; 2-3 weeks safety stock [warehouse-optimization/SKILL.md:152-157]() |
| **C** | ~50% | ~5% | Minimal safety stock; consider discontinuation [warehouse-optimization/SKILL.md:153-158]() |

**Sources:** [warehouse-optimization/SKILL.md:98-206]()

---

## 2. Platform-Specific Fulfillment Logic

The skill branches its recommendations based on the constraints of the specific fulfillment channel [warehouse-optimization/SKILL.md:17-30]().

### Amazon FBA & IPI Management
Focuses on the Inventory Performance Index (IPI) and aged inventory mitigation [warehouse-optimization/SKILL.md:22]().
*   **IPI Score Recovery**: Strategies to improve scores above the 500 threshold to avoid storage limits [warehouse-optimization/evals/evals.json:6-7]().
*   **Aged Inventory**: Identification of stock sitting >90 days to reduce storage fee drains [warehouse-optimization/SKILL.md:129-130]().

### TikTok Shop & 3PL Optimization
*   **TikTok Shop**: Focuses on shipping SLAs and fulfillment speed requirements (7-10 day dropshipping vs. TikTok Fulfillment) [warehouse-optimization/evals/evals.json:30-31]().
*   **3PL/Contracting**: Benchmarks provider costs (e.g., ShipBob) against competitive rates for pick/pack and storage [warehouse-optimization/SKILL.md:50-52]().

**Fulfillment Model Comparison Mapping**
The system maps natural language fulfillment queries to specific optimization focus areas.

| User Query Context | Internal Fulfillment Branch | Code Entity/Logic |
| :--- | :--- | :--- |
| "Amazon storage limits" | `Amazon FBA` | IPI Score Analysis [warehouse-optimization/SKILL.md:22]() |
| "3PL monthly bill" | `3PL` | Contract Optimization [warehouse-optimization/SKILL.md:25]() |
| "TikTok shipping speed" | `TikTok Shop` | SLA Compliance [warehouse-optimization/SKILL.md:27]() |

**Sources:** [warehouse-optimization/SKILL.md:17-30](), [warehouse-optimization/evals/evals.json:1-35]()

---

## 3. Inventory Tracking & Restock Alerts

Two specialized skills extend the core optimization logic into software design and proactive alerting.

### Inventory Tracking Software (`inventory-tracking-software`)
This skill designs the architecture for multi-channel synchronization [inventory-tracking-software/SKILL.md:20]().
*   **Capabilities**: Multi-channel sync strategies and low-stock alert rule design [inventory-tracking-software/SKILL.md:22-27]().
*   **Output**: Inventory monitoring frameworks and reorder point calculations [inventory-tracking-software/SKILL.md:41]().

### Restock Alert (`restock-alert`)
Focuses on replenishment timing and stockout risk scoring [restock-alert/SKILL.md:20]().
*   **Logic**: Uses sales velocity and lead times to generate replenishment windows [restock-alert/SKILL.md:38-41]().
*   **Risk Scoring**: Calculates the probability of lost sales due to inventory gaps [restock-alert/SKILL.md:20]().

**Sources:** [inventory-tracking-software/SKILL.md:1-57](), [restock-alert/SKILL.md:1-57]()

---

## 4. System Architecture & Data Flow

The following diagram illustrates how natural language inputs are processed through the statistical engines and platform-specific branches.

**Inventory Management Logic Flow**
```mermaid
graph TD
    User["User Input (SKUs, Sales, Lead Time)"] --> Skill["warehouse-optimization Skill"]
    
    subgraph "Statistical Engine"
        Skill --> ABC["ABC Analysis (80/20 Rule)"]
        Skill --> SS["Safety Stock Formula (Z × σd × √L)"]
        Skill --> ROP["Reorder Point Logic"]
    end
    
    subgraph "Platform Logic Branches"
        ABC --> FBA["Amazon FBA (IPI Score Optimization)"]
        SS --> TKS["TikTok Shop (SLA Compliance)"]
        ROP --> TPL["3PL (Contract Benchmarking)"]
    end
    
    FBA --> Output["Optimization Roadmap"]
    TKS --> Output
    TPL --> Output
```
**Sources:** [warehouse-optimization/SKILL.md:98-206](), [warehouse-optimization/evals/evals.json:1-35]()

---

## 5. Testing & Evaluation

The `evals.json` suite validates the skill's ability to handle complex operational scenarios [warehouse-optimization/evals/evals.json:1-35]().

### Test Suite Coverage
*   **Scenario 1 (IPI Drop)**: Tests recovery strategies for an IPI score drop to 450 with 500 units of aged inventory [warehouse-optimization/evals/evals.json:4-9]().
*   **Scenario 2 (Safety Stock)**: Validates the statistical calculation for a product with 50 daily sales and a 14-day lead time with variability [warehouse-optimization/evals/evals.json:10-15]().
*   **Scenario 4 (ABC Prioritization)**: Tests the classification of 150 SKUs based on revenue contribution tiers [warehouse-optimization/evals/evals.json:23-27]().

**Skill Evaluation Mapping**
```mermaid
graph LR
    subgraph "evals.json Test Cases"
        ID1["ID 1: IPI Recovery"]
        ID2["ID 2: SS Calculation"]
        ID4["ID 4: ABC Analysis"]
        ID5["ID 5: TikTok Fulfillment"]
    end

    subgraph "SKILL.md Logic"
        Audit["Audit Workflow Step 2 (Metrics)"]
        Formula["Safety Stock Formula (Step 4)"]
        Classify["ABC Classification (Step 3)"]
        Models["Fulfillment Models Table"]
    end

    ID1 --> Audit
    ID2 --> Formula
    ID4 --> Classify
    ID5 --> Models
```
**Sources:** [warehouse-optimization/evals/evals.json:1-35](), [warehouse-optimization/SKILL.md:17-30](), [warehouse-optimization/SKILL.md:98-206]()

---

# Page: Supply Chain Optimization Skills

# Supply Chain Optimization Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



The Supply Chain Optimization skills provide platform-specific intelligence for managing inventory health, fulfillment costs, and logistics bottlenecks. These skills enable AI agents to diagnose supply chain inefficiencies across Amazon, Shopify, TikTok Shop, and Walmart, utilizing specific financial benchmarks and operational workflows.

### Platform-Specific Optimization Logic

The suite is divided into four primary skills, each addressing the unique constraints and fee structures of its respective platform.

| Skill Name | Primary Focus | Key Metrics Analyzed |
|:---|:---|:---|
| `supply-chain-optimization-amazon` | FBA Efficiency | IPI Score, Storage Fees, Aged Inventory [README.md:68-69]() |
| `supply-chain-optimization-shopify` | DTC Logistics | 3PL Performance, Cash Flow, Multi-location Inventory [README.md:103-103]() |
| `supply-chain-optimization-tiktok` | Viral Fulfillment | Affiliate Payouts, Viral Lifecycle, FBT (Fulfillment by TikTok) [README.md:104-104]() |
| `supply-chain-optimization-walmart` | WFS Management | WFS Costs, Referral Fees, Marketplace Compliance [README.md:105-105]() |

**Sources:** [README.md:68-105]()

---

### Bottleneck Diagnosis Workflow

All supply chain skills follow a standardized four-step execution lifecycle to move from raw data to operational recommendations.

#### Data Flow Diagram: Extraction to Synthesis
This diagram maps the transition from natural language inputs to the structured logic defined in the skill manifests.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: 'My FBA storage fees are too high'"]
    end

    subgraph "Code Entity Space: SKILL.md Logic"
        Step1["Step 1: Extraction<br/>(Parse Product, Margin, Budget)"]
        Step2["Step 2: Gap Identification<br/>(Check for missing IPI or 3PL data)"]
        Step3["Step 3: Research<br/>(web_search for platform benchmarks)"]
        Step4["Step 4: Synthesis<br/>(Generate Optimization Roadmap)"]
    end

    UserPrompt --> Step1
    Step1 --> Step2
    Step2 -- "Missing Info" --> FollowUp["One Follow-up Pattern"]
    Step2 -- "Data Complete" --> Step3
    Step3 --> Step4
```

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:64-118](), [ecommerce-content-marketing/SKILL.md:125-177]()

---

### Financial Benchmarks & Configuration

The skills utilize internal benchmark tables to calculate "Break-even" points and target efficiency ratios. For instance, the ROAS financial framework used in logistics planning calculates the maximum allowable cost per acquisition (Max CPA) to ensure supply chain costs do not erode margins.

#### Break-even ROAS Reference Table
Used to determine how much logistics and ad spend a product's margin can sustain.

| Profit Margin | Break-even ROAS | Operational Constraint |
|:---:|:---:|:---|
| 25% | 4.0x | High efficiency required; low tolerance for storage fees. |
| 50% | 2.0x | Moderate flexibility for 3PL or FBA overages. |
| 75% | 1.33x | High margin; can sustain aggressive viral fulfillment (TikTok). |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:126-135]()

---

### Platform Output Components

Each skill generates specific documentation required for operational execution. This is handled by the `Synthesis` step of the workflow.

| Platform | Output Components |
|:---|:---|
| **Amazon** | FBA Fee Breakdown, IPI Improvement Plan, Backend Keyword Updates [product-description-generator/SKILL.md:36-36]() |
| **Shopify** | 3PL Selection Matrix, Email Automation Flow (Replenishment) [ecommerce-email-marketing-builder/SKILL.md:45-45]() |
| **TikTok Shop** | Affiliate Commission Structure, Viral Trend Content Calendar [ecommerce-content-marketing/SKILL.md:28-28]() |
| **Walmart** | WFS Storage Optimization, Content Quality Score Audit [product-description-generator/SKILL.md:38-38]() |

**Sources:** [product-description-generator/SKILL.md:34-42](), [ecommerce-email-marketing-builder/SKILL.md:45-53](), [ecommerce-content-marketing/SKILL.md:26-35]()

---

### System Architecture: Calculator Interface

The supply chain skills interface with internal logic to process SKU-level data. While the `calculator.py` script (referenced in related documentation) handles the raw math, the `SKILL.md` files define the "Buyer Behavior" and "Market Logic" that feed into those calculations.

#### System Entity Mapping
This diagram bridges the conceptual "Modes" (A/B) to the functional execution within the skill environment.

```mermaid
graph LR
    subgraph "Skill Manifest (SKILL.md)"
        ModeA["Mode A: Build Strategy<br/>(Starting from scratch)"]
        ModeB["Mode B: Optimize<br/>(Auditing existing data)"]
    end

    subgraph "Execution Logic"
        ROAS_Calc["ROAS Financial Framework<br/>(1 / Margin)"]
        CPA_Calc["Max CPA Calculation<br/>(AOV * Margin)"]
        Benchmark_Ref["Platform Benchmarks<br/>(2025-2026 Data)"]
    end

    ModeA --> ROAS_Calc
    ModeB --> Benchmark_Ref
    ROAS_Calc --> CPA_Calc
    Benchmark_Ref --> CPA_Calc
```

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:17-35](), [ecommerce-ppc-strategy-planner/SKILL.md:123-151]()

---

# Page: Shipping, Returns & Feed Management Skills

# Shipping, Returns & Feed Management Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-feed-management/SKILL.md](ecommerce-feed-management/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)

</details>



This section covers the operational and logistical skills within the eCommerce-Skills library. These skills provide AI agents with the logic required to optimize shipping zones, manage reverse logistics (returns), syndicate product data via feeds, and streamline the checkout experience to reduce friction.

## Overview of Skills

The following skills manage the "last mile" and data syndication layers of an e-commerce business:

*   **`ecommerce-shipping-rates`**: Optimizes carrier selection (UPS, FedEx, USPS, DHL) and zone-based pricing strategies.
*   **`ecommerce-returns-management`**: Analyzes root causes for returns and designs reverse logistics workflows.
*   **`ecommerce-feed-management`**: Manages the health and synchronization of product catalogs across multiple sales channels.
*   **`ecommerce-checkout-optimization`**: Focuses on reducing cart abandonment through technical and psychological friction reduction.
*   **`dropshipping-product-research`**: Evaluates fulfillment viability and margin health for dropshipping models.

---

## E-Commerce Feed Management

The `ecommerce-feed-management` skill acts as a diagnostic and monitoring framework for product data quality across platforms like Amazon, Shopify, Walmart, and TikTok Shop [ecommerce-feed-management/SKILL.md:18-20](). It ensures that product attributes are complete and that sync errors between the source of truth (e.g., Shopify) and marketplaces are identified before they impact sales.

### Feed Health Monitoring Logic
The skill designs monitoring frameworks that focus on four key dimensions:
1.  **Sync Error Diagnostics**: Identifying why SKUs failed to push to a marketplace [ecommerce-feed-management/SKILL.md:20-20]().
2.  **Missing SKU Detection**: Auditing the delta between the master catalog and channel listings [ecommerce-feed-management/SKILL.md:41-41]().
3.  **Attribute Completeness**: Ensuring mandatory fields (GTIN, Category, Image Alt Text) meet platform-specific requirements [ecommerce-feed-management/SKILL.md:20-20]().
4.  **Data Quality Audit**: Benchmarking feed health against industry standards [ecommerce-feed-management/SKILL.md:41-41]().

**Sources:**
- [ecommerce-feed-management/SKILL.md:1-57]()

---

## Shipping & Returns Strategy

The system uses a financial framework to balance shipping costs against conversion rates. This is closely tied to the `ecommerce-ppc-strategy-planner` which calculates the impact of shipping on overall margins [ecommerce-ppc-strategy-planner/SKILL.md:26-28]().

### Fulfillment Model Selection
The skills assist in selecting the optimal fulfillment model based on product attributes and geographic target markets:

| Model | Best For | Key Metric |
| :--- | :--- | :--- |
| **FBA / WFS** | High-velocity, standard size | IPI (Inventory Performance Index) |
| **3PL** | Multi-channel, oversized, or fragile | Outbound cost per order |
| **In-House** | Low volume, custom/personalized | Labor cost per package |
| **Dropshipping** | Low risk, testing new categories | Supplier lead time |

### Returns Management Workflow
The `ecommerce-returns-management` skill implements a "Root Cause Analysis" (RCA) pattern. It cross-references customer feedback (mined via review analysis patterns) with return rates to identify if returns are caused by:
*   **Listing Mismatch**: (e.g., "Color is different than photo") handled by `product-description-generator` [product-description-generator/SKILL.md:139-139]().
*   **Quality Issues**: (e.g., "Arrived broken") triggering a warehouse audit [README.md:123-125]().
*   **Sizing/Fit**: Common in apparel, requiring "Size Guide" optimization.

**Sources:**
- [README.md:123-125]()
- [ecommerce-ppc-strategy-planner/SKILL.md:26-28]()
- [product-description-generator/SKILL.md:139-139]()

---

## Checkout & Conversion Optimization

The `ecommerce-checkout-optimization` skill focuses on the technical and psychological transition from cart to completed order. It works in tandem with the `ecommerce-email-marketing-builder` to handle the "Cart Abandonment" flow [ecommerce-email-marketing-builder/SKILL.md:45-45]().

### Technical Flow to Code Space

The following diagram illustrates how the natural language request for checkout optimization maps to specific code entities and automated flows.

**Diagram: Checkout Optimization Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Reduce my cart abandonment rate'"]
    end

    subgraph "Code Entity Space (SKILL.md Logic)"
        CO["ecommerce-checkout-optimization"]
        EMB["ecommerce-email-marketing-builder"]
        
        CO_Logic["Step 1: Friction Audit"]
        CO_Logic2["Step 2: Trust Signal Injection"]
        
        EMB_Flow["Cart Abandonment Flow"]
        EMB_Logic["Trigger: Checkout Started"]
        EMB_Logic2["Filter: Has Not Purchased"]
    end

    UserRequest --> CO
    CO --> CO_Logic
    CO --> CO_Logic2
    CO_Logic2 -- "If Friction Persists" --> EMB
    EMB --> EMB_Flow
    EMB_Flow --> EMB_Logic
    EMB_Logic --> EMB_Logic2
```

**Sources:**
- [ecommerce-email-marketing-builder/SKILL.md:45-45]()
- [ecommerce-email-marketing-builder/SKILL.md:143-149]()

---

## Data Flow: Feed & Logistics Integration

Product data flows from the source catalog through the feed management skill to various advertising and sales channels. The logistics layer then manages the physical fulfillment of those products.

**Diagram: Feed and Logistics Data Flow**
```mermaid
graph LR
    subgraph "Source Data"
        Catalog["Product Catalog (Shopify/ERP)"]
    end

    subgraph "Feed Management Skill"
        FMS["ecommerce-feed-management"]
        HealthCheck["Attribute Audit"]
        SyncLogic["Sync Error Diagnosis"]
    end

    subgraph "Downstream Channels"
        Google["Google Shopping Feed"]
        Amazon["Amazon Seller Central"]
        TikTok["TikTok Shop Catalog"]
    end

    subgraph "Logistics Execution"
        ShipSkill["ecommerce-shipping-rates"]
        ReturnSkill["ecommerce-returns-management"]
    end

    Catalog --> FMS
    FMS --> HealthCheck
    HealthCheck --> SyncLogic
    SyncLogic --> Google
    SyncLogic --> Amazon
    SyncLogic --> TikTok
    
    Amazon -. "Fulfillment Data" .-> ShipSkill
    TikTok -. "Return Data" .-> ReturnSkill
```

**Sources:**
- [ecommerce-feed-management/SKILL.md:20-27]()
- [README.md:104-105]()

---

## Logistics Cost Benchmarks

The shipping and returns skills use the following financial frameworks to evaluate fulfillment health:

### Shipping Margin Impact
As defined in the `ecommerce-ppc-strategy-planner`, shipping costs must be subtracted from the Gross Margin to find the "True Margin" used for ad spend calculations [ecommerce-ppc-strategy-planner/SKILL.md:151-155]().

| Metric | Calculation | Purpose |
| :--- | :--- | :--- |
| **Net Margin** | `(Price - COGS - Shipping - Fees) / Price` | Determines budget for marketing. |
| **Return Rate Threshold** | `Target Profit / (Loss per Return)` | Identifies when a SKU is no longer viable. |
| **Zone Optimization** | `Carrier Rate (Zone 1-4) vs Flat Rate` | Minimizes shipping variance. |

**Sources:**
- [ecommerce-ppc-strategy-planner/SKILL.md:126-138]()
- [ecommerce-ppc-strategy-planner/SKILL.md:151-155]()

---

# Page: Brand Protection & Reputation Skills

# Brand Protection & Reputation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brand-monitoring/SKILL.md](brand-monitoring/SKILL.md)
- [brand-monitoring/scripts/monitor.py](brand-monitoring/scripts/monitor.py)
- [brand-monitoring/scripts/scrapers.py](brand-monitoring/scripts/scrapers.py)
- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)

</details>



The **Brand Protection & Reputation Skills** suite provides automated tools for safeguarding intellectual property (IP), enforcing Minimum Advertised Price (MAP) policies, and monitoring public sentiment across multiple platforms. These skills bridge the gap between passive monitoring and active enforcement, offering both detection engines and legal template generators.

### System Architecture: Detection to Enforcement

The brand safety ecosystem operates by ingesting data from social media and marketplace scrapers, processing them through sentiment and risk-scoring engines, and outputting actionable reports or legal documents.

**Brand Safety Logic Flow**

```mermaid
graph TD
    subgraph "Data Ingestion"
        A["BrandSearcher (scrapers.py)"] -->|"Mentions"| B["monitor.py"]
        C["Listing Scraper"] -->|"Seller Data"| D["detector.py"]
    end

    subgraph "Analysis Engines"
        B -->|"Sentiment Score"| E["SentimentKeywordsLibrary"]
        B -->|"Alerts"| F["CRISIS_KEYWORDS Detection"]
        D -->|"Risk Score"| G["RiskLevel Matrix"]
    end

    subgraph "Actionable Outputs"
        E --> H["MonitoringReport (format_report)"]
        G --> I["Complaint Templates (templates.py)"]
        F --> J["Crisis Alerts (AlertLevel)"]
    end

    style A stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
```
**Sources:** [brand-monitoring/scripts/monitor.py:7-13](), [brand-protection/brand-protection-amazon/scripts/detector.py:7-12](), [brand-monitoring/scripts/scrapers.py:182-191]()

---

## 8.1 Brand Protection Skills Suite

The Brand Protection suite consists of platform-specific skills designed to combat hijackers, counterfeits, and unauthorized sellers. Each skill utilizes a `detector.py` engine to evaluate marketplace data against a `BrandInfo` configuration.

### Key Capabilities
*   **Hijacker Detection**: Identifies unauthorized sellers winning the Buy Box or appearing on listings [brand-protection/brand-protection-amazon/scripts/detector.py:119-149]().
*   **MAP Enforcement**: Monitors pricing violations where sellers drop below the `min_price` threshold [brand-protection/brand-protection-amazon/scripts/detector.py:152-180]().
*   **Evidence Collection**: Guides users through "Test Buy" workflows to gather physical proof for IP complaints [brand-protection/brand-protection-amazon/SKILL.md:65-76]().

### Platform Coverage
| Skill | Primary Focus | Enforcement Tool |
|-------|---------------|-------------------|
| `brand-protection-amazon` | Hijackers & Brand Registry | `templates.py` (C&D, DMCA) |
| `brand-protection-ebay` | VeRO Program Compliance | IP Infringement Reporting |
| `brand-protection-shopify` | Counterfeit Store Takedowns | DMCA & Domain Disputes |
| `brand-protection-tiktok` | Creator IP Reporting | Content Takedown Requests |
| `brand-protection-walmart` | WFS & Pro-Seller Hijacking | Seller Performance Appeals |

For technical implementation details, risk matrices, and template generation logic, see **[Brand Protection Skills Suite](#8.1)**.

**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:20-25](), [brand-protection/brand-protection-amazon/scripts/detector.py:34-42]()

---

## 8.2 Brand Monitoring & Reputation Management Skills

The reputation management suite focuses on "Natural Language Space"—analyzing what customers and competitors are saying across the open web. This is powered by the `brand-monitoring` skill and its core Python engine.

### Reputation Analysis Engine
The system uses a `SentimentKeywordsLibrary` to score mentions as `POSITIVE`, `NEGATIVE`, or `NEUTRAL` [brand-monitoring/scripts/monitor.py:34-38](). It specifically watches for `CRITICAL` alert levels triggered by keywords like "lawsuit", "recall", or "scandal" [brand-monitoring/scripts/monitor.py:90-99]().

**Code Entity Relationship: Monitoring Engine**

```mermaid
classDiagram
    class BrandSearcher {
        +search_all()
        +reddit: RedditScraper
        +google_news: GoogleNewsScraper
    }
    class Mention {
        +content: str
        +sentiment: Sentiment
        +sentiment_score: float
        +is_influential: bool
    }
    class MonitoringReport {
        +metrics: BrandMetrics
        +alerts: List~Alert~
        +summary_zh: str
    }
    BrandSearcher --> Mention : generates
    Mention --> MonitoringReport : aggregated into
    MonitoringReport --> AlertLevel : triggers
```
**Sources:** [brand-monitoring/scripts/monitor.py:107-119](), [brand-monitoring/scripts/monitor.py:156-169](), [brand-monitoring/scripts/scrapers.py:182-191]()

### Core Components
*   **Multi-Platform Scrapers**: Integrated scrapers for Reddit (Public JSON), Google News (RSS), and DuckDuckGo [brand-monitoring/scripts/scrapers.py:6-10]().
*   **Crisis Detection**: Automated triggers for negative spikes (e.g., >40% negative sentiment) [brand-monitoring/SKILL.md:131-137]().
*   **Share of Voice**: Competitive analysis comparing brand mention volume against rivals [brand-monitoring/scripts/monitor.py:148-153]().

For details on the scraper suite, bilingual report formatting, and sentiment scoring algorithms, see **[Brand Monitoring & Reputation Management Skills](#8.2)**.

**Sources:** [brand-monitoring/SKILL.md:31-36](), [brand-monitoring/scripts/monitor.py:175-205]()

---

# Page: Brand Protection Skills Suite

# Brand Protection Skills Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)

</details>



The Brand Protection Skills Suite is a collection of platform-specific tools designed to safeguard intellectual property, monitor for unauthorized sellers (hijackers), and enforce Minimum Advertised Price (MAP) policies across major e-commerce marketplaces. The suite provides automated detection logic, risk assessment matrices, and standardized legal/administrative complaint templates.

## Platform Coverage

The suite consists of five primary skills, each tailored to the specific enforcement mechanisms of its platform:

| Skill ID | Primary Focus | Key Mechanism |
|----------|---------------|---------------|
| `brand-protection-amazon` | Hijackers, MAP, Counterfeit | Brand Registry, DMCA [brand-protection/brand-protection-amazon/SKILL.md:20-25]() |
| `brand-protection-ebay` | Intellectual Property | VeRO (Verified Rights Owner) Program |
| `brand-protection-shopify` | Counterfeit Stores | DMCA Takedowns, Host/Registrar reporting |
| `brand-protection-tiktok` | IP Reporting | TikTok Shop Intellectual Property Center |
| `brand-protection-walmart` | Authorized Resellers | Walmart Brand Portal |

**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:1-112]()

## Core Detection Engine (`detector.py`)

The detection logic is centralized in the `detector.py` script, which evaluates listing data against brand-defined parameters. It uses a structured data model to categorize violations and assign risk levels.

### Detection Logic Flow
The engine processes `BrandInfo` and `ListingInfo` objects to identify discrepancies in seller authorization and pricing.

Title: Brand Protection Detection Flow
```mermaid
graph TD
    subgraph "Input Data Space"
        BI["BrandInfo (Class)"]
        LI["ListingInfo (Class)"]
    end

    subgraph "Logic Space: detector.py"
        DH["detect_hijackers()"]
        DPV["detect_price_violations()"]
        DCS["detect_counterfeit_signals()"]
        RE["RiskEvaluate (Function)"]
    end

    BI --> DH
    LI --> DH
    BI --> DPV
    LI --> DPV
    LI --> DCS
    
    DH --> RE
    DPV --> RE
    DCS --> RE

    subgraph "Output Space"
        DR["DetectionResult (Class)"]
        V["Violation (Class)"]
    end

    RE --> V
    V --> DR
```
**Sources:** [brand-protection/brand-protection-amazon/scripts/detector.py:48-113]()

### Key Detection Functions
*   **`detect_hijackers`**: Compares `seller_id` from the listing against the `authorized_sellers` list in `BrandInfo`. It flags high risk if an unauthorized seller wins the Buy Box [brand-protection/brand-protection-amazon/scripts/detector.py:119-149]().
*   **`detect_price_violations`**: Calculates the percentage difference between the current listing price and the `min_price` (MAP). Violations are tiered by severity (e.g., >30% discount is `CRITICAL`) [brand-protection/brand-protection-amazon/scripts/detector.py:152-180]().
*   **`detect_counterfeit_signals`**: Performs keyword analysis on product reviews, searching for terms like "fake," "knockoff," or "not authentic" [brand-protection/brand-protection-amazon/scripts/detector.py:183-212]().

## Risk Level Matrix

The system assigns a `RiskLevel` to every detected violation to prioritize enforcement actions.

| Risk Level | Criteria | Recommended Action |
| :--- | :--- | :--- |
| `CRITICAL` | MAP discount > 30% or multiple counterfeit reviews | Immediate Brand Registry complaint [brand-protection/brand-protection-amazon/scripts/detector.py:163,206]() |
| `HIGH` | Unauthorized seller in Buy Box or MAP discount > 15% | Send Cease & Desist (C&D) within 24h [brand-protection/brand-protection-amazon/scripts/detector.py:131,163]() |
| `MEDIUM` | Unauthorized seller (not Buy Box) or MAP discount < 15% | Monitor and verify seller identity [brand-protection/brand-protection-amazon/scripts/detector.py:131,163]() |
| `LOW` | Minor listing discrepancies | Routine monitoring [brand-protection/brand-protection-amazon/SKILL.md:42]() |

**Sources:** [brand-protection/brand-protection-amazon/scripts/detector.py:26-31](), [brand-protection/brand-protection-amazon/SKILL.md:36-42]()

## Complaint Template Generator (`templates.py`)

Once a violation is detected, the `templates.py` script generates platform-ready documentation based on the `Violation` type.

### Template Mapping
The generator supports several standardized outputs:
*   **Brand Registry**: Formatted for Amazon's internal reporting tool [brand-protection/brand-protection-amazon/SKILL.md:68-69]().
*   **Cease & Desist**: A legal notice sent directly to the seller via the marketplace messaging system [brand-protection/brand-protection-amazon/SKILL.md:71-72]().
*   **Test Buy Guide**: Instructions for purchasing a suspected counterfeit item to gather physical evidence [brand-protection/brand-protection-amazon/SKILL.md:74-75]().
*   **DMCA Takedown**: Specifically for copyright/image theft violations [brand-protection/brand-protection-amazon/SKILL.md:112]().

**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:105-112]()

## Test Buy Evidence Workflow

For counterfeit enforcement, marketplaces require proof of purchase and physical inspection. The suite provides a structured workflow for this evidence collection.

Title: Evidence Collection & Enforcement Workflow
```mermaid
sequenceDiagram
    participant D as detector.py
    participant T as templates.py
    participant S as Seller (Marketplace)
    participant B as Brand Registry / VeRO

    D->>D: detect_counterfeit_signals()
    D->>T: Trigger "testbuy" Template
    T-->>D: Evidence Collection Checklist
    Note over D: Purchase item from unauthorized seller
    D->>D: Document Photos & Batch Codes
    D->>T: Trigger "complaint" Template
    T->>B: Submit Formal Violation Report
    B->>S: Take Down Listing / Suspend Seller
```
**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:114-128](), [brand-protection/brand-protection-amazon/scripts/detector.py:183-212]()

## Implementation Details

### Data Structures
The suite relies on `dataclasses` for type-safe brand and seller information management:
*   `BrandInfo`: Stores `trademark_number`, `authorized_sellers`, and `protected_asins` [brand-protection/brand-protection-amazon/scripts/detector.py:48-58]().
*   `SellerInfo`: Tracks `seller_id`, `is_fba` status, and current `price` [brand-protection/brand-protection-amazon/scripts/detector.py:60-71]().
*   `Violation`: Links a specific `ViolationType` to a `SellerInfo` and provides `evidence` strings [brand-protection/brand-protection-amazon/scripts/detector.py:88-99]().

### Configuration Example
Input for the protection suite is provided via a JSON configuration:
```json
{
  "brand_name": "YourBrand",
  "trademark_number": "US12345678",
  "brand_registry": true,
  "authorized_sellers": ["A1B2C3D4E5F6G7"],
  "protected_asins": ["B08XXXXXX1"],
  "min_price": 29.99
}
```
**Sources:** [brand-protection/brand-protection-amazon/SKILL.md:46-55](), [brand-protection/brand-protection-amazon/scripts/detector.py:48-71]()

---

# Page: Brand Monitoring & Reputation Management Skills

# Brand Monitoring & Reputation Management Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [brand-monitoring/SKILL.md](brand-monitoring/SKILL.md)
- [brand-monitoring/scripts/monitor.py](brand-monitoring/scripts/monitor.py)
- [brand-monitoring/scripts/scrapers.py](brand-monitoring/scripts/scrapers.py)
- [customer-feedback-analysis/SKILL.md](customer-feedback-analysis/SKILL.md)
- [online-reputation-management/SKILL.md](online-reputation-management/SKILL.md)

</details>



The Brand Monitoring & Reputation Management suite provides tools for tracking brand sentiment, detecting crises, and managing online presence across multiple e-commerce and social platforms. The core of this system is the `brand-monitoring` skill, supported by a Python-based analysis engine that scrapes and evaluates mentions from Reddit, Google News, YouTube, and DuckDuckGo.

## Brand Monitoring Engine (`brand-monitoring`)

The `brand-monitoring` skill is designed to track mentions, analyze sentiment, and provide competitive benchmarking without requiring expensive API keys for basic operations [brand-monitoring/SKILL.md:2-5](). It utilizes a modular scraper architecture to gather data and a keyword-based library to assess brand health.

### Core Data Structures
The engine uses several dataclasses to manage the flow of monitoring data:

*   **`Mention`**: Represents a single instance of a brand mention, including engagement metrics and sentiment scores [brand-monitoring/scripts/monitor.py:107-119]().
*   **`BrandMetrics`**: Aggregates data into totals, sentiment distributions, and daily trends [brand-monitoring/scripts/monitor.py:122-133]().
*   **`MonitoringReport`**: The final data structure containing metrics, alerts, competitor comparisons, and bilingual summaries [brand-monitoring/scripts/monitor.py:156-169]().

### Analysis Logic
The system employs a `SentimentKeywordsLibrary` for bilingual (English/Chinese) analysis:
*   **Positive/Negative Keywords**: Used to calculate a sentiment score ranging from -1.0 to +1.0 [brand-monitoring/scripts/monitor.py:66-88]().
*   **Crisis Keywords**: Specifically monitored to trigger immediate alerts for legal issues, recalls, or safety concerns [brand-monitoring/scripts/monitor.py:90-99]().

### Crisis Detection Levels
The system classifies brand health into three distinct tiers based on negative sentiment percentage [brand-monitoring/SKILL.md:133-138]():

| Alert Level | Trigger | Action |
| :--- | :--- | :--- |
| `🟢 Normal` | < 20% negative sentiment | Continue monitoring |
| `🟡 Warning` | 20-40% negative sentiment | Investigate sources |
| `🔴 Crisis` | > 40% negative sentiment | Immediate response needed |

### Technical Architecture: Natural Language to Code Entity Space

The following diagram illustrates how natural language brand queries are transformed into structured data through the `BrandSearcher` suite and the `analyze_sentiment` logic.

**Brand Analysis Pipeline**
```mermaid
graph TD
    User["User Query (Brand Name)"] --> BS["BrandSearcher (scrapers.py)"]
    
    subgraph "Scraper Suite"
        BS --> RS["RedditScraper"]
        BS --> GNS["GoogleNewsScraper"]
        BS --> DDGS["DuckDuckGoScraper"]
        BS --> YTS["YouTubeScraper"]
    end
    
    RS & GNS & DDGS & YTS --> SR["SearchResult Objects"]
    SR --> AM["analyze_sentiment() (monitor.py)"]
    
    subgraph "Sentiment Analysis"
        AM --> PK["POSITIVE_KEYWORDS"]
        AM --> NK["NEGATIVE_KEYWORDS"]
        AM --> CK["CRISIS_KEYWORDS"]
    end
    
    PK & NK & CK --> M["Mention (dataclass)"]
    M --> MR["MonitoringReport (dataclass)"]
    MR --> Output["format_report() Output"]
```
Sources: [brand-monitoring/scripts/scrapers.py:182-191](), [brand-monitoring/scripts/monitor.py:63-104](), [brand-monitoring/scripts/monitor.py:175-205]()

---

## Data Collection & Scrapers

The `BrandSearcher` class acts as a unified interface for multiple platform-specific scrapers [brand-monitoring/scripts/scrapers.py:182-191]().

### Supported Platforms
The system targets high-signal platforms for e-commerce sentiment [brand-monitoring/SKILL.md:31-36]():

1.  **Reddit**: Uses the public `.json` interface to fetch posts and comments, tracking scores and comment counts as engagement [brand-monitoring/scripts/scrapers.py:40-72]().
2.  **Google News**: Monitors RSS feeds for brand mentions in news articles and blogs [brand-monitoring/scripts/scrapers.py:82-111]().
3.  **DuckDuckGo**: Utilizes the Instant Answer API for quick brand summaries [brand-monitoring/scripts/scrapers.py:114-147]().
4.  **YouTube**: Tracks video titles and descriptions for reviews [brand-monitoring/scripts/scrapers.py:150-162]().

### Share of Voice (SoV) Calculation
When competitors are provided in the input JSON [brand-monitoring/SKILL.md:59-64](), the engine calculates **Share of Voice** by comparing the `total_mentions` of the primary brand against the aggregate mentions of all competitors [brand-monitoring/scripts/monitor.py:148-153]().

---

## Reputation & Feedback Skills

Beyond active monitoring, the suite includes specialized skills for strategic reputation management and feedback loop optimization.

### Online Reputation Management (`online-reputation-management`)
This skill focuses on the "Response" phase of the monitoring lifecycle. It generates:
*   **Rating Recovery Roadmaps**: Plans to improve aggregate scores across Amazon, Shopify, and Walmart [online-reputation-management/SKILL.md:20-25]().
*   **Negative Review Response Strategies**: Frameworks for addressing customer dissatisfaction professionally [online-reputation-management/SKILL.md:41]().

### Customer Feedback Analysis (`customer-feedback-analysis`)
This skill processes raw review data to extract actionable insights [customer-feedback-analysis/SKILL.md:19-22]():
*   **Pain Point Extraction**: Identifying recurring issues in product quality or shipping.
*   **Feature Request Ranking**: Prioritizing what customers want based on mention frequency.
*   **Improvement Priority Matrix**: A 2x2 matrix mapping impact vs. effort for product changes [customer-feedback-analysis/SKILL.md:42]().

### System Data Flow: Monitoring to Synthesis

This diagram bridges the gap between raw data collection and the synthesis provided by the `customer-feedback-analysis` and `online-reputation-management` skills.

**Reputation Synthesis Workflow**
```mermaid
graph LR
    subgraph "Data Input Space"
        R["Raw Reviews/Mentions"]
        B["Business Context"]
    end

    subgraph "Code Entity Space"
        R --> EK["extract_keywords() (monitor.py)"]
        EK --> BM["BrandMetrics (dataclass)"]
        BM --> DC["detect_crisis() (monitor.py)"]
        
        DC -- "If Crisis" --> CP["Crisis Response Playbook"]
        DC -- "If Normal" --> RR["Rating Recovery Roadmap"]
    end

    subgraph "Skill Output Space"
        CP --> ORM["online-reputation-management"]
        RR --> CFA["customer-feedback-analysis"]
    end
```
Sources: [brand-monitoring/scripts/monitor.py:208-219](), [brand-monitoring/scripts/monitor.py:221-228](), [online-reputation-management/SKILL.md:41](), [customer-feedback-analysis/SKILL.md:42]()

## Usage Examples

### Running a Competitor Comparison
The engine supports complex JSON inputs to compare multiple brands simultaneously.
```bash
python3 scripts/monitor.py '{
  "brand": "Nexscope",
  "competitors": ["CompetitorA", "CompetitorB"],
  "platforms": ["reddit", "google_news"]
}'
```
Sources: [brand-monitoring/SKILL.md:59-64]()

### Crisis Alert Triggering
The `detect_crisis` function scans content for specific legal or safety triggers [brand-monitoring/scripts/monitor.py:221-228](). If a match is found, the system generates an `Alert` object with `AlertLevel.CRITICAL` [brand-monitoring/scripts/monitor.py:55-59](), which is then formatted into the final report output [brand-monitoring/SKILL.md:124-129]().

Sources: [brand-monitoring/SKILL.md:1-158](), [brand-monitoring/scripts/monitor.py:1-232](), [brand-monitoring/scripts/scrapers.py:1-217](), [customer-feedback-analysis/SKILL.md:1-58](), [online-reputation-management/SKILL.md:1-57]()

---

# Page: Monitoring, Testing & Technical Skills

# Monitoring, Testing & Technical Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-monitoring/SKILL.md](api-monitoring/SKILL.md)
- [domain-monitoring/SKILL.md](domain-monitoring/SKILL.md)

</details>



This section provides a high-level overview of the technical infrastructure skills within the `eCommerce-Skills` library. These skills are designed to ensure the reliability, security, and performance of e-commerce storefronts and backend integrations. Unlike general-purpose monitoring, these skills are specialized for the unique demands of e-commerce, such as platform-specific API health (Shopify, Amazon, etc.), visual regression on product pages, and localization accuracy for cross-border sales.

The technical skills are divided into two primary domains:
1.  **Infrastructure Monitoring**: Focuses on uptime, security, and API reliability.
2.  **Testing & Optimization**: Focuses on user experience, speed, and conversion performance.

### System Architecture: Strategy vs. Execution

The monitoring and testing suite operates on a "Strategy Generation" model. While the skills provide the logic, thresholds, and implementation plans, they are designed to be integrated into existing technical stacks via the `clawhub` interface.

**Monitoring Skill Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: 'Setup API monitoring for Shopify'"]
        Context["Business Context & SLA Requirements"]
    end

    subgraph "Code Entity Space (SKILL.md)"
        SkillAPI["api-monitoring/SKILL.md"]
        SkillDomain["domain-monitoring/SKILL.md"]
        Extraction["Extraction: Identify Endpoints/SLA"]
        Synthesis["Synthesis: Generate Alerting Rules"]
    end

    subgraph "Technical Implementation"
        Clawhub["'clawhub install api-monitoring'"]
        Output["Health Check Framework & Alerting Rules"]
    end

    UserPrompt --> SkillAPI
    Context --> SkillAPI
    SkillAPI --> Extraction
    Extraction --> Synthesis
    Synthesis --> Output
    Clawhub -.-> SkillAPI
```
Sources: [api-monitoring/SKILL.md:1-21](), [domain-monitoring/SKILL.md:1-22]()

---

## 9.1 API, Domain & Infrastructure Monitoring Skills

Infrastructure monitoring skills focus on the "invisible" layer of e-commerce operations. This includes ensuring that third-party integrations (like ERPs or shipping carriers) are communicating correctly and that the primary storefront remains secure and accessible.

*   **API Monitoring**: Specialized in designing health check systems for e-commerce webhooks and endpoints. It generates SLA reporting templates and integration validation checklists for platforms like Shopify, Amazon, Walmart, and TikTok Shop [api-monitoring/SKILL.md:21-28]().
*   **Domain & SSL Monitoring**: Focuses on preventing downtime caused by expired certificates or DNS anomalies. It provides frameworks for SSL expiry alerts and security rating assessments [domain-monitoring/SKILL.md:21-29]().
*   **File Integrity & Synthetic Monitoring**: Ensures that critical checkout files haven't been tampered with and that simulated user journeys (synthetic tests) are passing across different geographic regions.

For details, see [API, Domain & Infrastructure Monitoring Skills](#9.1).

**Key Monitoring Components**
| Skill | Primary Focus | Key Output |
| :--- | :--- | :--- |
| `api-monitoring` | Webhooks & Endpoints | Health check framework & Alerting rules |
| `domain-monitoring` | DNS & SSL Security | Expiry alerts & DNS anomaly detection |
| `file-integrity-monitoring` | Code Security | Tamper detection & checksum validation |
| `synthetic-monitoring` | Uptime/Flows | Simulated checkout & login tests |

Sources: [api-monitoring/SKILL.md:38-43](), [domain-monitoring/SKILL.md:39-44]()

---

## 9.2 Testing, Analytics & Optimization Skills

While monitoring ensures the site is *up*, the Testing and Optimization skills ensure the site is *performing*. These skills bridge the gap between technical metrics (like Time to First Byte) and business outcomes (Conversion Rate).

*   **Visual & Localization Testing**: Automated checks to ensure that UI elements render correctly across devices and that translated content does not break layout or lose context in international markets.
*   **Performance Optimization**: Specifically targeted at Shopify via `shopify-page-speed` and `shopify-speed-optimization`, these skills provide actionable roadmaps to improve Core Web Vitals.
*   **Conversion Rate Optimization (CRO)**: Frameworks for A/B testing and sales tracking that align technical changes with revenue growth.

For details, see [Testing, Analytics & Optimization Skills](#9.2).

**Optimization Logic Flow**
```mermaid
graph LR
    subgraph "Code Entities"
        Speed["shopify-page-speed"]
        AB["shopify-ab-testing"]
        CRO["conversion-rate-optimization"]
    end

    subgraph "Technical Metrics"
        LCP["Largest Contentful Paint"]
        CLS["Cumulative Layout Shift"]
    end

    subgraph "Business Impact"
        CVR["Conversion Rate"]
        AOV["Average Order Value"]
    end

    Speed --> LCP
    Speed --> CLS
    LCP --> CVR
    AB --> CVR
    CRO --> AOV
```
Sources: [api-monitoring/SKILL.md:25-27](), [domain-monitoring/SKILL.md:26-28]()

---

# Page: API, Domain & Infrastructure Monitoring Skills

# API, Domain & Infrastructure Monitoring Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api-monitoring/SKILL.md](api-monitoring/SKILL.md)
- [domain-monitoring/SKILL.md](domain-monitoring/SKILL.md)
- [file-integrity-monitoring/SKILL.md](file-integrity-monitoring/SKILL.md)
- [public-status-page/SKILL.md](public-status-page/SKILL.md)
- [synthetic-monitoring/SKILL.md](synthetic-monitoring/SKILL.md)

</details>



The Monitoring & Alerts skill suite provides AI-powered strategic frameworks for maintaining the technical health and security of e-commerce operations. These skills bridge the gap between high-level business requirements and technical implementation by designing health check systems, alerting strategies, and incident response procedures across multiple platforms including Shopify, Amazon, Walmart, WooCommerce, Etsy, and TikTok Shop.

## Strategic Framework vs. Execution

A core architectural principle across these skills is the **Separation of Concerns between Strategy Generation and Monitoring Execution**. The skills do not act as the monitoring agent themselves; instead, they function as an architect that designs the implementation plan for dedicated SaaS tools or custom infrastructure.

| Skill Component | Role |
| :--- | :--- |
| **Strategy Generation** | AI analyzes business context, SLA requirements, and platform architecture to output rules and configs. |
| **Monitoring Execution** | External tools (e.g., Datadog, New Relic, UptimeRobot) execute the generated checks and trigger alerts. |

### System Data Flow: Strategy to Implementation

The following diagram illustrates how the `clawhub` installation interface provides the skill to the AI agent, which then processes user input to generate technical configurations.

**Strategy Generation Workflow**
```mermaid
graph TD
    subgraph "User_Space"
        A["User Context & Requirements"]
    end

    subgraph "AI_Agent_Space"
        B["clawhub install [skill-name]"]
        C["SKILL.md Manifest"]
        D["AI Logic (Strategy Designer)"]
    end

    subgraph "Output_Entities"
        E["Health Check Framework"]
        F["Alerting Rules (YAML/JSON)"]
        G["SLA Report Templates"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
```
Sources: [api-monitoring/SKILL.md:25-34](), [domain-monitoring/SKILL.md:26-35](), [synthetic-monitoring/SKILL.md:25-34]()

---

## API & Webhook Monitoring

The `api-monitoring` skill focuses on the reliability of e-commerce integrations. It is designed to handle the complexity of multi-platform API endpoints and webhook delivery validation.

### Key Capabilities
* **Health Check Frameworks:** Designs periodic polling strategies for critical endpoints (e.g., Inventory Sync, Order Import) [api-monitoring/SKILL.md:21-25]().
* **SLA Reporting:** Generates templates for tracking uptime and latency against industry benchmarks [api-monitoring/SKILL.md:41-43]().
* **Integration Validation:** Checklists for ensuring webhooks from platforms like Shopify or TikTok Shop are correctly received and processed [api-monitoring/SKILL.md:21-21]().

**Implementation Details**
* **Inputs:** API endpoints, Webhook URLs, SLA requirements [api-monitoring/SKILL.md:38-39]().
* **Outputs:** Actionable alerting rules and validation checklists [api-monitoring/SKILL.md:41-42]().

Sources: [api-monitoring/SKILL.md:1-58]()

---

## Domain & Infrastructure Health

These skills monitor the foundational layers of the e-commerce storefront, focusing on availability, security certificates, and file integrity.

### Domain Monitoring (`domain-monitoring`)
This skill manages the lifecycle of domain health and security ratings.
* **SSL Expiry Alerts:** Designs notification schedules to prevent storefront downtime due to expired certificates [domain-monitoring/SKILL.md:22-22]().
* **DNS Anomaly Detection:** Rules for identifying unauthorized changes to DNS records [domain-monitoring/SKILL.md:43-43]().
* **Security Rating Assessment:** Frameworks for evaluating the public security posture of the domain [domain-monitoring/SKILL.md:22-22]().

### File Integrity Monitoring (`file-integrity-monitoring`)
Focuses on the security of the server or platform hosting the e-commerce application.
* **Tamper Detection:** Defines rules for identifying unauthorized modifications to critical system files or theme files [file-integrity-monitoring/SKILL.md:20-20]().
* **Security Baselines:** Establishes the "known-good" state for the file system [file-integrity-monitoring/SKILL.md:41-41]().

Sources: [domain-monitoring/SKILL.md:1-59](), [file-integrity-monitoring/SKILL.md:1-57]()

---

## Synthetic Monitoring & Public Status

Synthetic monitoring simulates user behavior to ensure the most critical business paths (checkout/payment) are functional, while the status page manages communication during failures.

### Synthetic Monitoring (`synthetic-monitoring`)
* **User Journey Tests:** Designs automated flows for "Add to Cart" and "Checkout" [synthetic-monitoring/SKILL.md:21-22]().
* **Performance Baselines:** Sets expected timing for page loads and transaction completions [synthetic-monitoring/SKILL.md:42-42]().

### Public Status Page (`public-status-page`)
* **Incident Communication:** Provides templates for communicating downtime to customers and partners [public-status-page/SKILL.md:20-20]().
* **Uptime Reporting:** Architecture for displaying real-time system health transparently [public-status-page/SKILL.md:41-41]().

**Mapping Code Entities to Monitoring Functions**
```mermaid
graph LR
    subgraph "SKILL.md_Definitions"
        API["api-monitoring"]
        DOM["domain-monitoring"]
        SYN["synthetic-monitoring"]
        FIM["file-integrity-monitoring"]
    end

    subgraph "Technical_Execution_Logic"
        HC["HealthCheckFramework"]
        AL["AlertingRules"]
        BT["BaselineTemplates"]
        IR["IncidentRecovery"]
    end

    API --> HC
    API --> AL
    DOM --> AL
    SYN --> BT
    FIM --> IR
```
Sources: [api-monitoring/SKILL.md:41-43](), [domain-monitoring/SKILL.md:42-43](), [synthetic-monitoring/SKILL.md:41-42](), [file-integrity-monitoring/SKILL.md:40-41]()

---

## Installation and Usage via Clawhub

All skills in this section are installed using the `clawhub` CLI. This provides the AI agent with the necessary context and metadata to perform the monitoring design.

| Skill | Installation Command | Key Keywords |
| :--- | :--- | :--- |
| API Monitoring | `clawhub install api-monitoring` | `webhook`, `sla`, `integration` |
| Domain Monitoring | `clawhub install domain-monitoring` | `ssl`, `dns`, `security-rating` |
| File Integrity | `clawhub install file-integrity-monitoring` | `tamper-alerts`, `security-baseline` |
| Synthetic Monitoring | `clawhub install synthetic-monitoring` | `checkout-flow`, `uptime-testing` |
| Public Status Page | `clawhub install public-status-page` | `incident-communication`, `transparency` |

### Limitations and Constraints
* **Data Dependency:** Accuracy is dependent on the specific business data provided (e.g., critical file paths, API URLs) [file-integrity-monitoring/SKILL.md:49-49]().
* **Regional Variation:** Benchmarks are primarily based on US/EU data and may require adjustment for other markets [api-monitoring/SKILL.md:51-51]().
* **Tool Agnostic:** These skills design the *strategy* but do not replace the need for a dedicated monitoring SaaS provider [synthetic-monitoring/SKILL.md:53-53]().

Sources: [api-monitoring/SKILL.md:30-34](), [domain-monitoring/SKILL.md:31-35](), [file-integrity-monitoring/SKILL.md:29-33](), [public-status-page/SKILL.md:29-33](), [synthetic-monitoring/SKILL.md:30-34]()

---

# Page: Testing, Analytics & Optimization Skills

# Testing, Analytics & Optimization Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conversion-rate-optimization/SKILL.md](conversion-rate-optimization/SKILL.md)
- [ecommerce-ab-testing/SKILL.md](ecommerce-ab-testing/SKILL.md)
- [ecommerce-subscription-model/SKILL.md](ecommerce-subscription-model/SKILL.md)
- [localization-testing/SKILL.md](localization-testing/SKILL.md)
- [share-of-shelf/SKILL.md](share-of-shelf/SKILL.md)
- [shopify-page-speed/SKILL.md](shopify-page-speed/SKILL.md)
- [visual-regression-testing/SKILL.md](visual-regression-testing/SKILL.md)

</details>



This section covers the technical infrastructure and methodology for validating, measuring, and optimizing e-commerce performance. These skills provide the frameworks for visual and functional quality assurance, site speed diagnostics, conversion rate optimization (CRO), and advanced analytics like Share of Shelf and subscription modeling.

## 1. Quality Assurance & Testing Frameworks

The testing suite focuses on maintaining UI integrity and functional correctness across international markets and various device viewports.

### Visual Regression Testing
The `visual-regression-testing` skill designs screenshot comparison workflows to detect conversion-killing UI bugs. It focuses on critical path pages (Home, Product, Cart, Checkout) across desktop and mobile viewports.

**Core Components:**
*   **Comparison Rules:** Defines sensitivity thresholds for pixel-by-pixel comparisons.
*   **Device Targets:** Configures viewport dimensions for responsive design validation.
*   **Anomaly Alerting:** Integration patterns for notifying teams of visual shifts.

### Localization Testing
The `localization-testing` skill provides a QA framework for internationalized (i18n) e-commerce sites. It ensures that regional versions of a store maintain functional and cultural accuracy.

**Key Validation Areas:**
*   **Currency & Pricing:** Verification of multi-currency display and conversion logic.
*   **Regional Compliance:** Auditing legal requirements (e.g., GDPR, VAT display).
*   **Shipping Verification:** Validating that shipping rules and estimates update correctly based on the selected region.

### System Flow: QA Testing Execution
The following diagram illustrates how the testing skills generate implementation plans for external monitoring tools.

**Testing Strategy Data Flow**
```mermaid
graph TD
    subgraph "Input Space"
        URL["Site URL/Critical Pages"]
        Target["Target Markets/Devices"]
    end

    subgraph "Code Entity Space (Skills)"
        VRT["visual-regression-testing"]
        LT["localization-testing"]
    end

    subgraph "Output Frameworks"
        VSuite["Visual Test Suite Design"]
        LPlan["Localization Test Plan"]
        Rules["Screenshot Comparison Rules"]
        Audit["Regional Compliance Audit"]
    end

    URL --> VRT
    Target --> VRT
    URL --> LT
    Target --> LT

    VRT --> VSuite
    VRT --> Rules
    LT --> LPlan
    LT --> Audit
```
Sources: [visual-regression-testing/SKILL.md:19-43](), [localization-testing/SKILL.md:19-43]()

---

## 2. Performance & Speed Optimization

Site speed is a primary driver of conversion. These skills focus on technical diagnostics and remediation specifically for the Shopify ecosystem.

### Shopify Page Speed & Optimization
The `shopify-page-speed` and `shopify-speed-optimization` skills analyze performance bottlenecks through the lens of Core Web Vitals (LCP, FID, CLS).

**Diagnostic Capabilities:**
*   **App Performance Audit:** Identifies third-party scripts that bloat the DOM or block the main thread.
*   **Theme Optimization:** Provides specific guidance on Liquid file efficiency and image lazy-loading.
*   **Implementation Guide:** Outputs ready-to-implement plans for developers to reduce Time to Interactive (TTI).

Sources: [shopify-page-speed/SKILL.md:18-41]()

---

## 3. Conversion Rate Optimization (CRO) & A/B Testing

This layer transitions from technical stability to revenue growth through systematic experimentation.

### CRO Frameworks
The `conversion-rate-optimization` and `shopify-conversion-optimization` skills utilize heuristic evaluations to identify friction points in the customer journey.

*   **LIFT & ResearchXL:** Standard frameworks used to evaluate relevance, clarity, urgency, and anxiety.
*   **Funnel Mapping:** Analysis of drop-off points from Product Detail Page (PDP) to Checkout.
*   **Mobile Optimization:** Specific focus on "thumb-zone" UI and mobile payment friction.

### A/B Testing Methodology
The `ecommerce-ab-testing` and `shopify-ab-testing` skills provide the statistical rigor required for valid experiments.

**Testing Infrastructure:**
*   **Prioritization (ICE/PIE/RICE):** Scoring tests based on Impact, Confidence, and Ease.
*   **Statistical Significance:** Logic for calculating required sample sizes and confidence intervals.
*   **Platform Integration:** Guidance for Amazon Experiments, Shopify, and third-party tools.

**A/B Testing Implementation Logic**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Goal["'Increase Cart Additions'"]
        Context["'Shopify Store, 50k visitors/mo'"]
    end

    subgraph "Skill Logic (ecommerce-ab-testing)"
        ICE["ICE Prioritization"]
        SSC["Sample Size Calculator"]
        Hierarchy["Testing Hierarchy"]
    end

    subgraph "Code-Ready Outputs"
        Roadmap["Testing Roadmap"]
        Config["Statistical Guardrails"]
        Variant["Variant Design (A/B)"]
    end

    Goal --> ICE
    Context --> SSC
    ICE --> Roadmap
    SSC --> Config
    Hierarchy --> Variant
```
Sources: [conversion-rate-optimization/SKILL.md:1-14](), [ecommerce-ab-testing/SKILL.md:1-14]()

---

## 4. Advanced Analytics & Models

Beyond standard traffic metrics, these skills analyze market positioning and recurring revenue health.

### Share of Shelf
The `share-of-shelf` skill measures digital visibility within a category. It benchmarks brand presence against competitors on marketplaces like Amazon and Walmart.
*   **Category Positioning Map:** Visual representation of where a brand sits in search results.
*   **Trend Tracking:** Monitoring shelf position shifts over time.

### Subscription Model Analytics
The `ecommerce-subscription-model` skill focuses on the unit economics of recurring revenue.
*   **Key Metrics:** Monthly Recurring Revenue (MRR), Churn Rate, and Average Revenue Per User (ARPU).
*   **Model Types:** Replenishment (consumables), Curation (boxes), and Access (memberships).

### Analytics & Sales Tracking
The `shopify-analytics-guide` and `sales-tracking-tool` provide the implementation logic for tracking attribution and revenue accuracy across platforms.

| Skill | Key Output | Use Case |
| :--- | :--- | :--- |
| `share-of-shelf` | Visibility Score | Competitor benchmarking on marketplaces |
| `ecommerce-subscription-model` | Churn Reduction Plan | Scaling recurring revenue stores |
| `sales-tracking-tool` | Attribution Framework | Tracking ROI across marketing channels |

Sources: [share-of-shelf/SKILL.md:18-41](), [ecommerce-subscription-model/SKILL.md:1-14]()

---

# Page: Glossary — Key Terms, Frameworks & Abbreviations

# Glossary — Key Terms, Frameworks & Abbreviations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [banner.png](banner.png)
- [brand-monitoring/SKILL.md](brand-monitoring/SKILL.md)
- [brand-monitoring/scripts/monitor.py](brand-monitoring/scripts/monitor.py)
- [brand-monitoring/scripts/scrapers.py](brand-monitoring/scripts/scrapers.py)
- [brand-protection/brand-protection-amazon/SKILL.md](brand-protection/brand-protection-amazon/SKILL.md)
- [brand-protection/brand-protection-amazon/scripts/detector.py](brand-protection/brand-protection-amazon/scripts/detector.py)
- [cross-border-ecommerce/SKILL.md](cross-border-ecommerce/SKILL.md)
- [ecommerce-content-marketing/SKILL.md](ecommerce-content-marketing/SKILL.md)
- [ecommerce-email-marketing-builder/SKILL.md](ecommerce-email-marketing-builder/SKILL.md)
- [ecommerce-growth-strategy/SKILL.md](ecommerce-growth-strategy/SKILL.md)
- [ecommerce-ppc-strategy-planner/SKILL.md](ecommerce-ppc-strategy-planner/SKILL.md)
- [etsy-seo/SKILL.md](etsy-seo/SKILL.md)
- [etsy-seo/scripts/analyzer.py](etsy-seo/scripts/analyzer.py)
- [product-description-generator/SKILL.md](product-description-generator/SKILL.md)
- [warehouse-optimization/SKILL.md](warehouse-optimization/SKILL.md)
- [warehouse-optimization/evals/evals.json](warehouse-optimization/evals/evals.json)

</details>



This page provides technical definitions and implementation details for the core terminology, frameworks, and abbreviations used throughout the eCommerce-Skills library. It serves as a bridge between high-level e-commerce strategy and the specific code entities (classes, scripts, and logic) that execute these strategies.

## Core Frameworks & Strategic Terms

### 5 Growth Levers
A mathematical framework used by the `ecommerce-growth-strategy` skill to decompose revenue into five actionable variables: **Traffic, Conversion Rate (CVR), Average Order Value (AOV), Retention (Purchase Frequency), and Expansion**.
*   **Implementation:** The skill calculates which variable offers the highest ROI based on user-provided unit economics [ecommerce-growth-strategy/SKILL.md:47-58]().
*   **Revenue Formula:** $Revenue = Traffic \times CVR \times AOV \times Frequency$ [ecommerce-growth-strategy/SKILL.md:139-142]().

### Ansoff Matrix (E-commerce Adapted)
A strategic tool for evaluating growth risk. The library adapts this to e-commerce by mapping existing/new products against existing/new channels or markets [ecommerce-growth-strategy/SKILL.md:144-150]().
*   **Penetration:** Optimizing current products on current platforms.
*   **Market Expansion:** Moving existing products to new platforms (e.g., Shopify to Amazon) or countries.
*   **Product Expansion:** Launching new SKUs to the existing customer base.

### ABC Analysis
An inventory categorization technique used in the `warehouse-optimization` skill to prioritize stock management based on revenue contribution [warehouse-optimization/SKILL.md:145-159]().
*   **Class A:** Top ~20% of SKUs generating ~80% of revenue. Requires high safety stock and frequent replenishment.
*   **Class B:** Middle ~30% of SKUs generating ~15% of revenue.
*   **Class C:** Bottom ~50% of SKUs generating ~5% of revenue. Candidates for discontinuation or dropshipping.

### FABE Copywriting
A structured copywriting framework used by the `product-description-generator` to create persuasive listings [product-description-generator/SKILL.md:1-4]().
*   **F**eatures: Technical specs.
*   **A**dvantages: What the features do.
*   **B**enefits: How it improves the buyer's life.
*   **E**vidence: Social proof, certifications, or warranties.

---

## Technical & Financial Abbreviations

| Abbreviation | Full Term | Definition & Code Context |
| :--- | :--- | :--- |
| **ROAS** | Return on Ad Spend | Revenue / Ad Spend. Used as the primary KPI in `ecommerce-ppc-strategy-planner` [ecommerce-ppc-strategy-planner/SKILL.md:123-125](). |
| **IPI** | Inventory Performance Index | A metric used by Amazon to measure inventory health. Monitored in `warehouse-optimization` [warehouse-optimization/SKILL.md:22-23](). |
| **CAC** | Customer Acquisition Cost | Total Marketing Spend / New Customers. Used to calculate the LTV:CAC health ratio [ecommerce-growth-strategy/SKILL.md:132-135](). |
| **LTV** | Lifetime Value | The total projected revenue from a customer over their lifespan [ecommerce-growth-strategy/SKILL.md:134-135](). |
| **IOSS** | Import One-Stop Shop | EU VAT collection portal for sellers. Handled in `cross-border-ecommerce` [cross-border-ecommerce/SKILL.md:3-4](). |
| **DOI** | Days of Inventory | A metric calculating how long current stock will last. Target is usually 30-60 days [warehouse-optimization/SKILL.md:124-130](). |
| **WFS** | Walmart Fulfillment Services | Walmart's equivalent to Amazon FBA. Analyzed for profitability [profit-margin-calculator-walmart/SKILL.md:1-5](). |

**Sources:** [ecommerce-ppc-strategy-planner/SKILL.md:123-151](), [warehouse-optimization/SKILL.md:124-130](), [ecommerce-growth-strategy/SKILL.md:132-138]().

---

## Code Entity Space: Natural Language to Logic

The following diagrams illustrate how natural language concepts mentioned in a `SKILL.md` manifest are mapped to specific Python classes and logic within the `scripts/` directory.

### Mapping: Etsy SEO Analysis Logic
This diagram bridges the SEO requirements defined in the Etsy skill to the `analyzer.py` engine.

Title: "Etsy SEO Logic Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        A["SEO Score (0-100)"]
        B["13 Tag Rules"]
        C["Title Best Practices"]
    end

    subgraph "Code Entity Space (analyzer.py)"
        A --> D["class SEOScore"]
        B --> E["class TagsAnalysis"]
        C --> F["def analyze_title()"]
        
        D --> G["SEOGrade (Enum)"]
        E --> H["ETSY_KEYWORDS (Dict)"]
        F --> I["LONG_TAIL_TEMPLATES (List)"]
    end
```
**Sources:** [etsy-seo/SKILL.md:21-48](), [etsy-seo/scripts/analyzer.py:28-112](), [etsy-seo/scripts/analyzer.py:193-210]().

### Mapping: Brand Monitoring & Crisis Detection
This diagram shows how the `brand-monitoring` skill identifies market sentiment and risks.

Title: "Brand Monitoring System Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space (SKILL.md)"
        J["Sentiment Analysis"]
        K["Crisis Detection"]
        L["Platform Monitoring"]
    end

    subgraph "Code Entity Space (monitor.py)"
        J --> M["def analyze_sentiment()"]
        K --> N["def detect_crisis()"]
        L --> O["class Platform (Enum)"]
        
        M --> P["POSITIVE_KEYWORDS"]
        M --> Q["NEGATIVE_KEYWORDS"]
        N --> R["CRISIS_KEYWORDS"]
    end
```
**Sources:** [brand-monitoring/SKILL.md:21-37](), [brand-monitoring/scripts/monitor.py:34-99](), [brand-monitoring/scripts/monitor.py:175-228]().

---

## Inventory & Logistics Formulas

The library utilizes specific statistical formulas to provide expert-level operational advice.

### Safety Stock Formula
Used in `warehouse-optimization` to prevent stockouts during lead time variability [warehouse-optimization/SKILL.md:162-170]().
$$Safety Stock = Z \times \sigma_d \times \sqrt{L}$$
*   **Z:** Service level factor (e.g., 1.65 for 95% service level).
*   **$\sigma_d$:** Standard deviation of daily demand.
*   **L:** Lead time in days.

### Break-even ROAS
Used in `ecommerce-ppc-strategy-planner` to determine the minimum advertising performance required for profitability [ecommerce-ppc-strategy-planner/SKILL.md:126-135]().
$$Break-even ROAS = \frac{1}{Profit Margin}$$
*   Example: At a 25% margin, the break-even ROAS is 4.0x.

### Landed Cost
The total price of a product or shipment once it has arrived at a buyer's doorstep, including the original price, transportation fees, customs, duties, taxes, and insurance. Calculated within the `cross-border-ecommerce` skill [cross-border-ecommerce/SKILL.md:50-51]().

**Sources:** [warehouse-optimization/SKILL.md:162-180](), [ecommerce-ppc-strategy-planner/SKILL.md:126-135](), [cross-border-ecommerce/SKILL.md:50-51]().