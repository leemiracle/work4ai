<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 3 Marketing & Advertising Skills · fetched 2026-11-17 -->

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

