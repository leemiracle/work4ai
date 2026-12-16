<!-- source: DeepWiki mcp.deepwiki.com · repo nexscope-ai/eCommerce-Skills · page 5 Platform-Specific Skill Collections · fetched 2026-11-17 -->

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

