<!-- source: DeepWiki mcp.deepwiki.com · repo coreyhaines31/marketingskills · extra page Industry Packs · fetched 2026-11-19 -->

# Industry Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineer-marketing/references/industries/agencies-b2b-services.md](skills/reverse-engineer-marketing/references/industries/agencies-b2b-services.md)
- [skills/reverse-engineer-marketing/references/industries/automotive.md](skills/reverse-engineer-marketing/references/industries/automotive.md)
- [skills/reverse-engineer-marketing/references/industries/care-services.md](skills/reverse-engineer-marketing/references/industries/care-services.md)
- [skills/reverse-engineer-marketing/references/industries/cpg-food-beverage.md](skills/reverse-engineer-marketing/references/industries/cpg-food-beverage.md)
- [skills/reverse-engineer-marketing/references/industries/crypto-web3.md](skills/reverse-engineer-marketing/references/industries/crypto-web3.md)
- [skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md](skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md)
- [skills/reverse-engineer-marketing/references/industries/education.md](skills/reverse-engineer-marketing/references/industries/education.md)
- [skills/reverse-engineer-marketing/references/industries/events-entertainment.md](skills/reverse-engineer-marketing/references/industries/events-entertainment.md)
- [skills/reverse-engineer-marketing/references/industries/finance.md](skills/reverse-engineer-marketing/references/industries/finance.md)
- [skills/reverse-engineer-marketing/references/industries/fitness-wellness.md](skills/reverse-engineer-marketing/references/industries/fitness-wellness.md)
- [skills/reverse-engineer-marketing/references/industries/franchising.md](skills/reverse-engineer-marketing/references/industries/franchising.md)
- [skills/reverse-engineer-marketing/references/industries/gambling-betting.md](skills/reverse-engineer-marketing/references/industries/gambling-betting.md)
- [skills/reverse-engineer-marketing/references/industries/govtech-public-sector.md](skills/reverse-engineer-marketing/references/industries/govtech-public-sector.md)
- [skills/reverse-engineer-marketing/references/industries/healthcare.md](skills/reverse-engineer-marketing/references/industries/healthcare.md)
- [skills/reverse-engineer-marketing/references/industries/hospitality-travel.md](skills/reverse-engineer-marketing/references/industries/hospitality-travel.md)
- [skills/reverse-engineer-marketing/references/industries/insurance.md](skills/reverse-engineer-marketing/references/industries/insurance.md)
- [skills/reverse-engineer-marketing/references/industries/legal-professional-services.md](skills/reverse-engineer-marketing/references/industries/legal-professional-services.md)
- [skills/reverse-engineer-marketing/references/industries/local-services.md](skills/reverse-engineer-marketing/references/industries/local-services.md)
- [skills/reverse-engineer-marketing/references/industries/logistics-transportation.md](skills/reverse-engineer-marketing/references/industries/logistics-transportation.md)
- [skills/reverse-engineer-marketing/references/industries/manufacturing-industrial.md](skills/reverse-engineer-marketing/references/industries/manufacturing-industrial.md)
- [skills/reverse-engineer-marketing/references/industries/marketplaces.md](skills/reverse-engineer-marketing/references/industries/marketplaces.md)
- [skills/reverse-engineer-marketing/references/industries/media-creators.md](skills/reverse-engineer-marketing/references/industries/media-creators.md)
- [skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md](skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md)
- [skills/reverse-engineer-marketing/references/industries/nonprofit.md](skills/reverse-engineer-marketing/references/industries/nonprofit.md)
- [skills/reverse-engineer-marketing/references/industries/real-estate.md](skills/reverse-engineer-marketing/references/industries/real-estate.md)
- [skills/reverse-engineer-marketing/references/industries/regulated-goods.md](skills/reverse-engineer-marketing/references/industries/regulated-goods.md)
- [skills/reverse-engineer-marketing/references/industries/retail.md](skills/reverse-engineer-marketing/references/industries/retail.md)

</details>



This page catalogs the industry reference packs used by the `reverse-engineer-marketing` skill. These packs provide specialized knowledge for analyzing growth strategies across various industries. It details how the `INDUSTRY_RULES` detection mechanism selects an appropriate pack and outlines the typical contents of each pack.

## Purpose and Scope

The `reverse-engineer-marketing` skill leverages industry-specific knowledge to provide more accurate and relevant teardowns of competitor marketing strategies. Industry packs are markdown files located in `skills/reverse-engineer-marketing/references/industries/` that contain heuristics, signals, and rules tailored to a particular industry. This page serves as a comprehensive reference for these packs, explaining their structure, content, and how they are applied during a marketing teardown.

## Industry Pack Structure and Content

Each industry pack is a markdown file (e.g., `ecommerce-dtc.md`, `saas.md`, `finance.md`) that follows a consistent structure. This structure helps the AI agent understand and apply the industry-specific context.

### Common Sections in an Industry Pack

Each industry pack typically includes the following sections:

*   **How to Recognize It**: Describes common characteristics, technologies, and language used by businesses in that industry. This helps in initial identification.
*   **What Drives Growth Here**: Explains the primary growth levers and economic drivers specific to the industry.
*   **Signals to Collect**: A table detailing specific data points to look for, where to find them, and what they indicate about growth. This often includes commands for `teardown.mjs`.
*   **Going Inside**: Guidelines and ethical considerations for deeper investigation, such as making test purchases or signing up for services.
*   **Rules That Limit Copying**: Regulatory, platform, or legal constraints that impact marketing strategies in the industry.
*   **Plays That Usually Transfer**: A table of common marketing tactics that are effective in the industry, along with the `marketingskills` skills that can execute them.
*   **Metrics to Ask About**: Key performance indicators (KPIs) relevant to the industry.

### Example Pack Structure (Ecommerce and DTC)

```markdown
# Ecommerce and DTC: Teardown Pack

Load this pack when the target sells physical products online, direct to consumers...

## Contents
- How to recognize it
- What drives growth here
- Signals to collect
- Going inside
- Rules that limit copying
- Plays that usually transfer
- Metrics to ask about

---

## How to Recognize It
- `/products/`, `/collections/`, and `/cart` paths in the sitemap; a `myshopify.com` CNAME or Shopify scripts (`cdn.shopify.com`).
- Ecommerce apps in `teardown.mjs stack <domain>`: Klaviyo, Attentive, Postscript, Yotpo, Okendo, Recharge, Rebuy, Gorgias.
...
```
Sources: [skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md:1-12]()

## Industry Pack Detection (`INDUSTRY_RULES`)

The selection of an industry pack is driven by a set of detection rules, often referred to as `INDUSTRY_RULES`. These rules analyze various signals from a target domain to determine the most appropriate industry. The `teardown.mjs detect <domain>` command plays a crucial role in this process by identifying industry-specific patterns.

### Detection Signals

The `teardown.mjs detect` command looks for various indicators to classify an industry. These can include:

*   **Footer Disclosures**: For finance, "Member FDIC", "Equal Housing Lender", "NMLS ID", "Securities offered through", "Member SIPC" [skills/reverse-engineer-marketing/references/industries/finance.md:20-20]().
*   **Page Paths**: For e-commerce, `/products/`, `/collections/`, and `/cart` paths [skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md:18-18]().
*   **Meta Tags**: For mobile apps, `apple-itunes-app` meta tag [skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md:21-21]().
*   **CNAME Records and Scripts**: For e-commerce, `myshopify.com` CNAME or Shopify scripts (`cdn.shopify.com`) [skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md:18-18]().
*   **App Store Listings**: For finance, app store listings in the Finance category [skills/reverse-engineer-marketing/references/industries/finance.md:24-24]().
*   **Specific Keywords**: For finance, "APY", "APR", "check your rate", "get a quote" [skills/reverse-engineer-marketing/references/industries/finance.md:22-22]().
*   **Well-known Files**: For mobile apps, `/.well-known/apple-app-site-association` and `/.well-known/assetlinks.json` [skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md:24-24]().
*   **Booking Engines/Widgets**: For hospitality, a booking engine, reservation widget, or "Order online" button [skills/reverse-engineer-marketing/references/industries/hospitality-travel.md:18-18]().
*   **Phone Numbers/CTAs**: For local services, a phone number in the header, often with "24/7" or "same-day" copy [skills/reverse-engineer-marketing/references/industries/local-services.md:18-18]().
*   **Wallet Connection Libraries**: For crypto/Web3, WalletConnect, RainbowKit, wagmi, ethers, web3.js [skills/reverse-engineer-marketing/references/industries/crypto-web3.md:18-18]().

### Industry Detection Flow

The following diagram illustrates a simplified flow of how `teardown.mjs detect` might identify an industry and select a pack.

```mermaid
graph TD
    A[Start: teardown.mjs detect <domain>] --> B{Analyze Domain Signals};
    B --> C{Check for Finance Keywords/Disclosures?};
    C -- Yes --> D[Load Finance Pack];
    C -- No --> E{Check for E-commerce Paths/Scripts?};
    E -- Yes --> F[Load Ecommerce-DTC Pack];
    E -- No --> G{Check for Mobile App Meta Tags/Files?};
    G -- Yes --> H[Load Mobile Apps/Games Pack];
    G -- No --> I{Check for Real Estate Listings/CRMs?};
    I -- Yes --> J[Load Real Estate Pack];
    I -- No --> K{Check for Healthcare Booking/HIPAA Signals?};
    K -- Yes --> L[Load Healthcare Pack];
    K -- No --> M{Check for Local Services Phone/City Pages?};
    M -- Yes --> N[Load Local Services Pack];
    M -- No --> O{Check for Hospitality Booking/Location Pages?};
    O -- Yes --> P[Load Hospitality/Travel Pack];
    O -- No --> Q{Check for Crypto Wallet/On-chain Signals?};
    Q -- Yes --> R[Load Crypto/Web3 Pack];
    Q -- No --> S[Default or No Specific Pack];
```
**Diagram: Industry Pack Detection Flow**
Sources:
[skills/reverse-engineer-marketing/references/industries/finance.md:20-25]()
[skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md:18-22]()
[skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md:20-26]()
[skills/reverse-engineer-marketing/references/industries/real-estate.md:18-22]()
[skills/reverse-engineer-marketing/references/industries/healthcare.md:18-22]()
[skills/reverse-engineer-marketing/references/industries/local-services.md:18-23]()
[skills/reverse-engineer-marketing/references/industries/hospitality-travel.md:18-23]()
[skills/reverse-engineer-marketing/references/industries/crypto-web3.md:18-23]()

## Catalog of Industry Packs

The `marketingskills` repository includes over 30 industry packs, each tailored to specific business models and sectors. These packs are located in `skills/reverse-engineer-marketing/references/industries/`.

Here is a catalog of some key industry packs and their primary focus:

| Industry Pack File | Primary Focus | Key Recognition Signals | Growth Drivers |
| :----------------- | :------------ | :---------------------- | :------------- |
| `ecommerce-dtc.md` | Online physical product sales, subscription brands, Amazon/TikTok Shop sellers. | `/products/`, `/collections/`, `myshopify.com`, Klaviyo, Meta/TikTok pixels. | Creative volume, offer/margin, repeat purchase, catalog, marketplaces. |
| `finance.md` | Fintech apps, banks, credit unions, lenders, insurers, wealth/brokerage firms. | "Member FDIC", "NMLS ID", APY/APR pages, Plaid/Socure, Finance app category. | Offers, comparison/affiliate sites, YMYL search, referrals, approval rates. |
| `healthcare.md` | Clinics, dental/dermatology, med spas, telehealth, medtech, pharma. | Booking widgets (Zocdoc), insurance pages, provider bios, "Important Safety Information". | Trust, insurance/price, provider credentials, constrained tracking, clinical gate. |
| `local-services.md` | Plumbing, HVAC, roofing, cleaning, pest control, multi-location franchises. | Phone number in header, city/service-area pages, ServiceTitan, CallRail. | Calls as conversion, Google local surfaces, average ticket, roll-ups, lead marketplaces. |
| `real-estate.md` | Brokerages, agents, proptech, home builders, property managers. | IDX/MLS data, `/listings`, Follow Up Boss, "What's my home worth" pages. | Agents, portals, rates/inventory cycles, NAR settlement changes, seller leads. |
| `mobile-apps-games.md` | Consumer mobile apps and games. | App Store/Google Play badges, Smart App Banner, deep link subdomains, attribution links. | Store page, paid UA, featuring/charts, monetization model, soft launch. |
| `crypto-web3.md` | Exchanges, wallets, DeFi protocols, layer-1/2 networks, NFT/token projects. | WalletConnect, "Connect wallet", token tickers, Discord/Telegram links. | Incentives (airdrops, points), market cycles, community, integrations, listings. |
| `hospitality-travel.md` | Hotels, vacation rentals, restaurants, travel brands, tour operators. | Booking engine, reservation widget, "Order online", loyalty programs, location pages. | Direct vs third-party mix, metasearch/Google, reviews/photos, seasonality, loyalty. |
| `education.md` | Edtech, online courses, bootcamps, colleges, schools. | "Apply now", "Request info", program pages, Teachable/Thinkific, `.edu` domains. | Seasonal intakes, info sessions, financing, outcomes, partnerships. |
| `cpg-food-beverage.md` | Consumer packaged goods sold through retailers (grocery, drug, club). | Store locator, "Where to buy", UPCs, retailer logos, job posts for "category manager". | Distribution, velocity, trade spend, retail media, brand demand. |
| `legal-professional-services.md` | Law firms, accounting/tax firms, consultancies, financial advisory. | Practice area pages, attorney bios, "free consultation", Clio Grow, "attorney advertising". | Reputation + intake, case value, fast intake, referral networks, rankings/directories. |
| `automotive.md` | Dealers, OEMs, EV brands, auto service/repair, parts retailers. | Inventory pages (VINs), Dealer.com, CarNow, "Schedule service", phone tracking. | Inventory, third-party marketplaces, co-op money, service, direct sales (EV). |

Sources:
[skills/reverse-engineer-marketing/references/industries/ecommerce-dtc.md]()
[skills/reverse-engineer-marketing/references/industries/finance.md]()
[skills/reverse-engineer-marketing/references/industries/healthcare.md]()
[skills/reverse-engineer-marketing/references/industries/local-services.md]()
[skills/reverse-engineer-marketing/references/industries/real-estate.md]()
[skills/reverse-engineer-marketing/references/industries/mobile-apps-games.md]()
[skills/reverse-engineer-marketing/references/industries/crypto-web3.md]()
[skills/reverse-engineer-marketing/references/industries/hospitality-travel.md]()
[skills/reverse-engineer-marketing/references/industries/education.md]()
[skills/reverse-engineer-marketing/references/industries/cpg-food-beverage.md]()
[skills/reverse-engineer-marketing/references/industries/legal-professional-services.md]()
[skills/reverse-engineer-marketing/references/industries/automotive.md]()

---

