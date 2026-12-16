<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 1 Overview — eCommerce-Skills by Nexscope AI · fetched 2026-11-17 -->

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

