<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 1 Home · fetched 2026-11-17 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the **API Mega List** repository, a comprehensive catalog of 10,498 production-ready APIs from the Apify platform, organized into 18 functional categories. This wiki covers the repository's structure, automated documentation generation system, and navigation patterns for discovering and utilizing APIs across domains including automation, lead generation, social media data extraction, e-commerce analytics, and AI-powered tools.

For detailed information about the automated documentation pipeline, see [Documentation System](#3). For specific category overviews, refer to sections [4](#4) through [14](#14).

**Sources:** [README.md:1-96]()

---

## Repository Overview

The API Mega List serves as a centralized catalog for discovering and accessing APIs hosted on the Apify platform. Each API (referred to as an "Actor" in Apify terminology) provides specific functionality for data extraction, automation, or processing across various platforms and use cases.

### Key Statistics

| Metric | Value |
|--------|-------|
| **Total APIs** | 10,498 |
| **Total Categories** | 18 |
| **Raw Actors (Pre-Filter)** | 10,577 |
| **Filtered Out (Test/Placeholder)** | 79 |
| **Last Updated** | 2025-12-09 |
| **Update Frequency** | Daily |

The repository maintains current API listings by fetching data directly from Apify's platform API and regenerating documentation automatically.

**Sources:** [README.md:11-52]()

---

## Repository Structure

The repository follows a three-tier architecture: root documentation, generation scripts, and category-specific directories.

```mermaid
graph TB
    subgraph Root["Root Level Files"]
        README["README.md<br/>(Main Catalog)"]
        FOLLOW["FOLLOW_CREATOR.md<br/>(Promotional)"]
    end
    
    subgraph Scripts["Generation Scripts"]
        FETCH["fetch_apify_actors.js"]
        GENERATE["generate_readme_clean.js"]
        JSON["apify_actors.json"]
        ACTORS_MD["APIFY_ACTORS.md"]
        SETTINGS["settings/ directory"]
    end
    
    subgraph Categories["Category Directories (18)"]
        direction LR
        AUTO["automation-apis-4825/"]
        LEAD["lead-generation-apis-3452/"]
        SOCIAL["social-media-apis-3268/"]
        DEV["developer-tools-apis-2652/"]
        ECOM["ecommerce-apis-2440/"]
        OTHER["...13 more categories"]
    end
    
    FETCH -->|"HTTP GET"| JSON
    JSON -->|"reads"| GENERATE
    GENERATE -->|"generates"| README
    GENERATE -->|"generates"| AUTO
    GENERATE -->|"generates"| LEAD
    GENERATE -->|"generates"| SOCIAL
    GENERATE -->|"generates"| DEV
    GENERATE -->|"generates"| ECOM
    GENERATE -->|"generates"| OTHER
    
    README -.->|"links to"| AUTO
    README -.->|"links to"| LEAD
    README -.->|"links to"| SOCIAL
```

### Core Components

**Documentation Entry Point**
- `README.md`: Main catalog file containing statistics, table of contents, and API listings [README.md:1-10498]()

**Generation System**
- `fetch_apify_actors.js`: Retrieves actor data from Apify platform API via paginated requests
- `generate_readme_clean.js`: Processes JSON data to generate main and category-specific README files
- `apify_actors.json`: Raw data store containing complete actor metadata from Apify API
- `APIFY_ACTORS.md`: Full actor listing (10,577 entries including test actors)

**Category Directories**
Each category contains its own `README.md` with filtered API listings specific to that domain.

**Sources:** [README.md:1-10](), Diagram 1 from high-level architecture

---

## Category Distribution

The 18 categories represent distinct functional domains, ranging from large-scale automation to specialized MCP server integrations.

| Category | API Count | Percentage | Directory Path |
|----------|-----------|------------|----------------|
| **Automation** | 4,825 | 46.0% | `automation-apis-4825/` |
| **Lead Generation** | 3,452 | 32.9% | `lead-generation-apis-3452/` |
| **Social Media** | 3,268 | 31.1% | `social-media-apis-3268/` |
| **Developer Tools** | 2,652 | 25.3% | `developer-tools-apis-2652/` |
| **Ecommerce** | 2,440 | 23.2% | `ecommerce-apis-2440/` |
| **Other** | 1,297 | 12.4% | `other-apis-1297/` |
| **AI** | 1,208 | 11.5% | `ai-apis-1208/` |
| **Videos** | 979 | 9.3% | `videos-apis-979/` |
| **Integrations** | 890 | 8.5% | `integrations-apis-890/` |
| **Real Estate** | 851 | 8.1% | `real-estate-apis-851/` |
| **Jobs** | 848 | 8.1% | `jobs-apis-848/` |
| **Open Source** | 768 | 7.3% | `open-source-apis-768/` |
| **SEO Tools** | 710 | 6.8% | `seo-tools-apis-710/` |
| **Agents** | 697 | 6.6% | `agents-apis-697/` |
| **News** | 590 | 5.6% | `news-apis-590/` |
| **Travel** | 397 | 3.8% | `travel-apis-397/` |
| **MCP Servers** | 131 | 1.2% | `mcp-servers-apis-131/` |
| **Business** | 2 | 0.02% | `business-apis-2/` |

**Note:** Percentages may exceed 100% due to APIs appearing in multiple categories.

**Sources:** [README.md:46-96](), Diagram 5 from high-level architecture

---

## Documentation Generation Workflow

The repository maintains synchronized documentation through an automated pipeline connecting the Apify platform to generated markdown files.

```mermaid
sequenceDiagram
    participant Apify as api.apify.com/v2/store
    participant Fetch as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant Output as README.md + Category READMEs
    
    Note over Apify: 10,577 actors available
    
    Fetch->>Apify: GET request (paginated, 100/batch)
    Apify-->>Fetch: Actor metadata (JSON)
    
    loop Until all pages retrieved
        Fetch->>Apify: Next page request
        Apify-->>Fetch: More actor data
    end
    
    Fetch->>JSON: Write complete dataset
    
    Note over JSON: Raw actor data<br/>All metadata included
    
    Gen->>JSON: Read actor dataset
    JSON-->>Gen: Actor array
    
    Gen->>Gen: Filter test actors<br/>Organize by category<br/>Sort alphabetically
    
    Gen->>Output: Generate main README.md
    Gen->>Output: Generate 18 category README files
    
    Note over Output: 10,498 APIs documented<br/>Ready for consumption
```

### Pipeline Stages

1. **Data Fetching** (`fetch_apify_actors.js`)
   - Makes paginated HTTP requests to `api.apify.com/v2/store`
   - Retrieves 100 actors per batch
   - Aggregates all results into single JSON file

2. **Data Storage** (`apify_actors.json`)
   - Stores complete actor metadata
   - Includes categories, descriptions, stats, pricing
   - Contains 10,577 raw entries before filtering

3. **Documentation Generation** (`generate_readme_clean.js`)
   - Reads raw actor data from JSON
   - Filters out ~79 test/placeholder actors
   - Organizes remaining 10,498 actors by category
   - Generates main `README.md` with statistics and TOC
   - Creates 18 category-specific README files

4. **Output Files**
   - Main catalog: `README.md`
   - Category catalogs: `{category-name}/README.md` (18 files)

**Sources:** [README.md:1-96](), Diagram 2 from high-level architecture

---

## Category Functional Domains

APIs are organized into five high-level functional domains, each containing related categories.

```mermaid
graph TB
    subgraph Data["Data Collection Domain"]
        SOCIAL["social-media-apis-3268<br/>(Instagram, LinkedIn, TikTok, etc.)"]
        ECOM["ecommerce-apis-2440<br/>(Amazon, eBay, Shopify, etc.)"]
        JOBS["jobs-apis-848<br/>(LinkedIn Jobs, Indeed, etc.)"]
        NEWS["news-apis-590<br/>(Google News, RSS feeds, etc.)"]
        TRAVEL["travel-apis-397<br/>(Airbnb, Booking.com, etc.)"]
    end
    
    subgraph Business["Business Intelligence Domain"]
        LEAD["lead-generation-apis-3452<br/>(Contact discovery, email extraction)"]
        RE["real-estate-apis-851<br/>(Zillow, property data, etc.)"]
        SEO["seo-tools-apis-710<br/>(Keyword research, SERP analysis)"]
        BIZ["business-apis-2<br/>(Real estate intel, SaaS pricing)"]
    end
    
    subgraph AutoDev["Automation & Development Domain"]
        AUTO["automation-apis-4825<br/>(Traffic gen, web scraping, etc.)"]
        DEV["developer-tools-apis-2652<br/>(Data extraction, conversion, etc.)"]
        INT["integrations-apis-890<br/>(Database connectors, API wrappers)"]
        MCP["mcp-servers-apis-131<br/>(AI model integrations)"]
    end
    
    subgraph AI["AI & Intelligence Domain"]
        AICAT["ai-apis-1208<br/>(Content gen, LLM integration, etc.)"]
        AGENTS["agents-apis-697<br/>(AI agents, smart scrapers, etc.)"]
    end
    
    subgraph Special["Specialized Domain"]
        OPEN["open-source-apis-768<br/>(GitHub tools, developer resources)"]
        VIDEO["videos-apis-979<br/>(YouTube, TikTok, video processing)"]
        OTHER["other-apis-1297<br/>(Miscellaneous tools)"]
    end
```

### Domain Descriptions

**Data Collection** (5,543 APIs total)
- Focuses on extracting data from external platforms
- Primary targets: social media, e-commerce, job boards, news sites, travel platforms

**Business Intelligence** (5,015 APIs total)
- Emphasizes lead generation and market analysis
- Use cases: B2B prospecting, real estate investment, SEO optimization, competitive research

**Automation & Development** (8,497 APIs total)
- Largest domain focused on developer tooling and automation
- Infrastructure: workflow automation, API integrations, AI model connectivity

**AI & Intelligence** (1,905 APIs total)
- AI-powered content generation and autonomous agents
- Applications: content creation, data analysis, automated decision-making

**Specialized** (3,044 APIs total)
- Niche and miscellaneous APIs
- Coverage: open-source tools, video processing, uncategorized utilities

**Sources:** [README.md:76-96](), Diagram 3 from high-level architecture

---

## Navigation Guide

### Accessing API Information

**Main Catalog Access**
1. Open `README.md` in repository root
2. Review statistics table [README.md:44-52]()
3. Navigate via table of contents [README.md:76-96]()

**Category Navigation**
```
README.md → Category Link → {category-name}/README.md → Individual API Details
```

**Direct Category Access**
Each category directory follows the naming pattern: `{category-name}-apis-{count}/`

Example paths:
- Automation: `automation-apis-4825/README.md`
- Lead Generation: `lead-generation-apis-3452/README.md`
- Social Media: `social-media-apis-3268/README.md`

### API Entry Structure

Each API listing in the README files contains:

| Field | Description | Example |
|-------|-------------|---------|
| **API Name** | Display name with link to Apify platform | `✨ YouTube Transcript Scraper` |
| **Description** | Brief functional summary | "Scrape youtube transcripts in bulk..." |
| **Apify URL** | Direct link to actor page | `https://apify.com/supreme_coder/...` |
| **Referral Parameter** | Tracking code for attribution | `?fpr=p2hrc6` |

**Example Entry Format:**
```markdown
| [✨ YouTube Transcript Scraper](https://apify.com/supreme_coder/youtube-transcript-scraper?fpr=p2hrc6) | Scrape youtube transcripts in bulk. Provides videos details and transcript in different formats |
```

**Sources:** [README.md:107-805]()

---

## API Discovery Patterns

### By Use Case

**Data Scraping & Extraction**
- Social Media: [Social Media APIs](#6)
- E-commerce: [E-commerce APIs](#8)
- Job Listings: [Employment & Travel APIs](#12)

**Lead Generation & Business Intelligence**
- Contact Discovery: [Lead Generation APIs](#5)
- Property Data: [Real Estate APIs](#10.1)
- SEO Analysis: [SEO Tools APIs](#10.2)

**Automation & Integration**
- Web Automation: [Automation APIs](#4)
- Development Tools: [Developer Tools APIs](#7)
- System Integration: [Infrastructure & Integration APIs](#13)

**AI & Content Generation**
- AI-Powered Tools: [AI APIs](#9.1)
- Autonomous Agents: [Agents APIs](#9.2)
- Model Integration: [MCP Servers APIs](#13.3)

### Search Strategy

1. **Keyword Search**: Use browser search (Ctrl+F / Cmd+F) within README files
2. **Category Browsing**: Navigate to relevant category README for focused exploration
3. **Alphabetical Listing**: APIs are sorted alphabetically within each category
4. **Cross-Reference**: Some APIs appear in multiple categories based on functionality

**Sources:** [README.md:56-74](), [README.md:99-105]()

---

## Quick Reference

### Repository URLs

| Resource | Location |
|----------|----------|
| **GitHub Repository** | `https://github.com/cporter202/API-mega-list` |
| **Main Catalog** | `/README.md` |
| **Raw Actor Data** | `/apify_actors.json` |
| **Full Actor List** | `/APIFY_ACTORS.md` |

### Key Metrics Summary

- **Total Documented APIs**: 10,498
- **Categories**: 18
- **Largest Category**: Automation (4,825 APIs)
- **Data Source**: Apify Platform (`api.apify.com/v2/store`)
- **Update Mechanism**: Automated via `fetch_apify_actors.js` and `generate_readme_clean.js`

### Related Documentation

- **Getting Started**: [Getting Started](#2) - How to use APIs and navigate the catalog
- **Documentation System**: [Documentation System](#3) - Technical details of generation pipeline
- **Category Guides**: Sections [4](#4) through [14](#14) - Detailed category overviews
- **Technical Architecture**: [Technical Architecture](#15) - Deep dive into system design

**Sources:** [README.md:1-96](), All high-level architecture diagrams

---

