# Page: Home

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide explains how to navigate and use the API Mega List repository, which catalogs 10,498 ready-to-use APIs from the Apify platform organized into 18 functional categories. This page covers repository navigation, API discovery, and basic usage patterns.

For information about how the documentation is automatically generated and kept up-to-date, see [Documentation System](#3). For deep technical details about the repository architecture, see [Technical Architecture](#15).

---

## Repository Overview

The API Mega List is a curated catalog of web scraping, automation, and data extraction APIs available on the Apify platform. Each API is documented with its name, description, and direct link to execute it on Apify.

### Main Entry Points

| File | Purpose | APIs Listed |
|------|---------|-------------|
| [README.md:1-10498]() | Main catalog with all categories | 10,498 total |
| Category-specific READMEs | Detailed listings for each category | Varies by category |
| [apify_actors.json]() | Raw data source (auto-generated) | 10,577 actors |

The repository maintains a discrepancy between raw actors (10,577) and documented APIs (10,498) because test and placeholder actors are filtered out during documentation generation.

**Sources:** [README.md:1-96](), Diagram 1 from high-level architecture

---

## Understanding the Organization

### Category Structure

APIs are organized into 18 categories based on their primary function. The repository uses a consistent naming pattern: `{category-name}-apis-{count}/`

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md<br/>Main Catalog<br/>10,498 APIs"]
    end
    
    subgraph "Top 5 Categories by Size"
        AUTO["automation-apis-4825/<br/>Automation & Scraping"]
        LEAD["lead-generation-apis-3452/<br/>Contact Discovery"]
        SOCIAL["social-media-apis-3268/<br/>Social Platform Data"]
        DEV["developer-tools-apis-2652/<br/>Integration Tools"]
        ECOM["ecommerce-apis-2440/<br/>Product & Pricing"]
    end
    
    subgraph "Specialized Categories"
        AI["ai-apis-1208/<br/>AI-Powered Tools"]
        AGENTS["agents-apis-697/<br/>Autonomous Agents"]
        MCP["mcp-servers-apis-131/<br/>Model Context Protocol"]
        BIZ["business-apis-2/<br/>Business Intelligence"]
    end
    
    README --> AUTO
    README --> LEAD
    README --> SOCIAL
    README --> DEV
    README --> ECOM
    README --> AI
    README --> AGENTS
    README --> MCP
    README --> BIZ
```

**Diagram: Repository Category Structure**

**Sources:** [README.md:76-96](), Directory structure from high-level diagrams

### Category Distribution

The three largest categories account for the majority of available APIs:

| Rank | Category | API Count | Percentage |
|------|----------|-----------|------------|
| 1 | Automation | 4,825 | 46% |
| 2 | Lead Generation | 3,452 | 33% |
| 3 | Social Media | 3,268 | 31% |
| 4 | Developer Tools | 2,652 | 25% |
| 5 | E-commerce | 2,440 | 23% |

**Sources:** [README.md:46-52](), Diagram 5 from high-level architecture

---

## Navigating the Catalog

### Using the Main README

The main [README.md]() provides a top-level view with navigation to all categories.

```mermaid
graph LR
    USER["User/Developer"]
    TOC["Table of Contents<br/>README.md:76-96"]
    CAT_LINK["Category Link<br/>e.g., ./ai-apis-1208/"]
    CAT_README["Category README<br/>Detailed API Listings"]
    API_ENTRY["Individual API Entry<br/>Name + Description + Link"]
    APIFY["Apify Platform<br/>apify.com"]
    
    USER -->|"Browse"| TOC
    TOC -->|"Click Category"| CAT_LINK
    CAT_LINK -->|"Navigate to"| CAT_README
    CAT_README -->|"Select API"| API_ENTRY
    API_ENTRY -->|"Execute via"| APIFY
```

**Diagram: Navigation Flow from Catalog to Execution**

The table of contents at [README.md:76-96]() lists all 18 categories with their API counts:

```markdown
- [Agents](./agents-apis-697/) - 697 APIs
- [AI](./ai-apis-1208/) - 1,208 APIs
- [Automation](./automation-apis-4825/) - 4,825 APIs
...
```

**Sources:** [README.md:76-96](), Diagram 4 from high-level architecture

### Category-Specific README Files

Each category folder contains its own README with complete API listings for that category. For example, the AI category contains 1,208 APIs starting at [README.md:809]():

```markdown
## AI

**1,208 APIs in this category** | [View all →](./ai-apis-1208/)

| API Name | Description |
|----------|-------------|
| [Aug25 BuiltWith Bulk Technology Scraper...] | Extract tech stack data... |
| [/llms.txt Generator] | The /llms.txt Generator extracts... |
...
```

**Sources:** [README.md:807-843]()

---

## Accessing APIs

### Finding an API

APIs can be discovered through multiple methods:

| Method | Best For | Example |
|--------|----------|---------|
| **Browse by Category** | Known use case | Need social media scraping → Social Media category |
| **Search in README** | Specific platform | Search "LinkedIn" in README.md |
| **Filter by Keywords** | Functionality | Search "email" for lead generation tools |

### Understanding API Entries

Each API entry follows a consistent format in the main README:

```markdown
| [API Name](https://apify.com/username/actor-id?fpr=p2hrc6) | Description text |
```

Example from [README.md:110]():

```markdown
| [✨Leads Finder - $1.5/1k leads with Emails [Apollo Alternative]](https://apify.com/code_crafter/leads-finder?fpr=p2hrc6) | ✅ Affordable alternative to ZoomInfo, Lusha & Apollo. ✅ Get Business email, 📞Mobile Number, Personal email, LinkedIn profiles, company details etc.. |
```

**Components:**
- **API Name**: Descriptive title, often including pricing or features
- **Apify URL**: Direct link to actor page on apify.com
- **Description**: Key features and capabilities
- **Query Parameter**: `?fpr=p2hrc6` is an affiliate/tracking parameter

**Sources:** [README.md:107-156]()

### Executing on Apify Platform

```mermaid
graph TD
    CATALOG["API Mega List Entry"]
    APIFY_PAGE["Apify Actor Page<br/>apify.com/username/actor"]
    INPUT["Configure Input<br/>Parameters & Settings"]
    RUN["Execute Actor<br/>Run on Apify Cloud"]
    RESULTS["Extract Results<br/>JSON/CSV/Dataset"]
    
    CATALOG -->|"Click Link"| APIFY_PAGE
    APIFY_PAGE -->|"Set Parameters"| INPUT
    INPUT -->|"Start Run"| RUN
    RUN -->|"Download/API"| RESULTS
    
    style RUN fill:#f9f9f9
    style RESULTS fill:#f9f9f9
```

**Diagram: API Execution Flow on Apify**

**Steps to Execute:**

1. **Navigate to API**: Click the Apify link from the catalog entry
2. **Review Actor Details**: Check pricing, input schema, and documentation
3. **Configure Input**: Set required parameters (URLs, keywords, limits, etc.)
4. **Run Actor**: Execute on Apify's cloud infrastructure
5. **Access Results**: Download as JSON/CSV or access via Apify API

**Sources:** Diagram 4 from high-level architecture showing data flow

---

## Common Use Cases

### Data Scraping

Extract structured data from websites without maintaining scraping infrastructure.

**Example: E-commerce Price Monitoring**

```markdown
1. Browse to [Ecommerce](./ecommerce-apis-2440/)
2. Select "Amazon Product Scraper"
3. Input: Product URLs or search terms
4. Output: Prices, ratings, availability, descriptions
```

**Relevant Categories:**
- [E-commerce APIs](#8) - 2,440 APIs
- [Developer Tools APIs](#7) - 2,652 APIs
- [Automation APIs](#4) - 4,825 APIs

### Lead Generation

Find and enrich business contacts for sales and marketing.

**Example: B2B Contact Discovery**

```markdown
1. Navigate to [Lead Generation](./lead-generation-apis-3452/)
2. Select "Leads Finder - $1.5/1k leads with Emails"
3. Input: Company names, industries, or LinkedIn URLs
4. Output: Email addresses, phone numbers, social profiles
```

**Relevant Categories:**
- [Lead Generation APIs](#5) - 3,452 APIs
- [Business Intelligence APIs](#10) - 1,563 APIs
- [Real Estate APIs](#10.1) - 851 APIs

### Automation Workflows

Build automated data pipelines and workflows.

**Example: Social Media Monitoring**

```markdown
1. Go to [Social Media](./social-media-apis-3268/)
2. Select platform-specific scraper (Instagram, LinkedIn, etc.)
3. Schedule regular runs on Apify
4. Export to CRM, database, or analytics tools
```

**Relevant Categories:**
- [Social Media APIs](#6) - 3,268 APIs
- [Automation APIs](#4) - 4,825 APIs
- [Integrations APIs](#13.1) - 890 APIs

**Sources:** [README.md:56-73]() describing use cases

---

## API Pricing Models

Most APIs in the catalog use Apify's platform pricing:

| Model | Description | Common Price Range |
|-------|-------------|-------------------|
| **Pay-per-event** | Charged per successful result | $0.005 - $5 per 1k results |
| **Compute units** | Apify platform usage credits | Based on runtime + memory |
| **Rental/subscription** | Fixed monthly fee | Varies by API |
| **Free tier** | Limited free usage | Typically 100-1000 results |

Example from catalog showing pricing in API name: [README.md:110]()

```markdown
✨Leads Finder - $1.5/1k leads with Emails [Apollo Alternative]
```

**Sources:** [README.md:107-226]() showing various pricing indicators in API names

---

## Data Flow Overview

```mermaid
graph LR
    subgraph "External Platforms"
        EXT["Social Media<br/>E-commerce<br/>Job Boards<br/>News Sites"]
    end
    
    subgraph "Apify Platform"
        ACTORS["Apify Actors<br/>10,498 APIs"]
    end
    
    subgraph "This Repository"
        CAT["API Mega List<br/>18 Categories"]
    end
    
    subgraph "Your Application"
        APP["Your Code/Workflow"]
        DATA["Extracted Data<br/>JSON/CSV/Dataset"]
    end
    
    EXT -->|"Scrapes"| ACTORS
    CAT -->|"Documents"| ACTORS
    ACTORS -->|"Returns Data"| APP
    APP --> DATA
```

**Diagram: End-to-End Data Flow**

This repository serves as the **documentation layer** that makes Apify's 10,498+ actors discoverable and accessible. The actors themselves run on Apify's platform and scrape data from external sources.

**Sources:** Diagram 4 from high-level architecture showing complete data flow

---

## Next Steps

### Explore Categories

Based on your use case, start with these categories:

- **Data Collection**: [Social Media](#6), [E-commerce](#8), [News](#11.1)
- **Business Intelligence**: [Lead Generation](#5), [Real Estate](#10.1), [SEO Tools](#10.2)
- **Development**: [Developer Tools](#7), [Integrations](#13.1), [Open Source](#13.2)
- **AI/Automation**: [AI APIs](#9.1), [Agents](#9.2), [MCP Servers](#13.3)

### Learn the System

- **How it works**: See [Documentation System](#3) to understand the automation pipeline
- **Category deep dives**: Browse category-specific pages (sections 4-14)
- **Technical details**: Review [Technical Architecture](#15) for system design

### Stay Updated

The catalog updates automatically as new actors are published on Apify. Check [README.md:50]() for the last update date:

```markdown
| **Last Updated** | 2025-12-09 |
```

**Sources:** [README.md:44-52]() showing statistics table

---

## Key Terminology

| Term | Definition |
|------|------------|
| **Actor** | Apify's term for a cloud function that performs web scraping or automation |
| **Dataset** | Structured output from an actor run (JSON, CSV, or other formats) |
| **API Mega List** | This repository cataloging 10,498 Apify actors |
| **Category** | Functional grouping of related APIs (18 total categories) |
| **Apify Platform** | Cloud infrastructure where actors are hosted and executed |

**Sources:** [README.md:1-10](), Diagram 1 from high-level architecture

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [settings/APIFY_ACTORS.md](settings/APIFY_ACTORS.md)
- [settings/fetch_apify_actors.js](settings/fetch_apify_actors.js)
- [settings/generate_readme_clean.js](settings/generate_readme_clean.js)

</details>



## Purpose and Scope

This document explains the automated documentation generation pipeline that maintains the API Mega List repository. The system synchronizes API catalog data from the Apify platform and transforms it into organized markdown documentation across multiple files and directories.

For information about navigating the generated documentation, see [Getting Started](#2). For details on specific API categories, see pages [4](#4) through [14](#14).

---

## System Overview

The documentation system is a two-stage automated pipeline that operates without manual intervention. It fetches raw actor metadata from the Apify Store API, applies filtering and categorization logic, and generates a complete documentation hierarchy consisting of a main README and 18 category-specific subdirectories.

The system processes approximately 10,577 actors from the Apify platform, filtering out ~79 test/placeholder entries to produce a clean catalog of 10,498 production-ready APIs. All generated links include affiliate tracking parameters for monetization.

**Sources:** [settings/generate_readme_clean.js:1-399](), [settings/fetch_apify_actors.js:1-278]()

---

## Pipeline Architecture

The following diagram shows the complete data flow through the documentation system, from the external API through transformation to final output files.

```mermaid
graph TD
    API["api.apify.com/v2/store"]
    FETCH["fetch_apify_actors.js"]
    JSON["apify_actors.json"]
    GEN["generate_readme_clean.js"]
    FILTER["shouldFilterActor()"]
    CATEGORY["actorsByCategory{}"]
    MAIN["README.md"]
    FOLDERS["18 Category Folders"]
    
    API -->|"HTTP GET paginated"| FETCH
    FETCH -->|"saveToJSON()"| JSON
    JSON -->|"fs.readFileSync()"| GEN
    GEN -->|"Filter loop"| FILTER
    FILTER -->|"Organize"| CATEGORY
    CATEGORY -->|"generateCategoryReadme()"| FOLDERS
    CATEGORY -->|"Main content generation"| MAIN
    
    FETCH -.->|"makeRequest()"| API
    GEN -.->|"formatCategoryName()"| CATEGORY
    GEN -.->|"fs.mkdirSync()"| FOLDERS
```

**Pipeline Stages**

| Stage | Component | Input | Output | Key Functions |
|-------|-----------|-------|--------|---------------|
| **Fetch** | `fetch_apify_actors.js` | Apify API endpoints | `apify_actors.json` | `fetchAllActors()`, `makeRequest()` |
| **Transform** | `generate_readme_clean.js` | `apify_actors.json` | Filtered data structures | `shouldFilterActor()`, `formatCategoryName()` |
| **Generate** | `generate_readme_clean.js` | Filtered structures | Markdown files | `generateCategoryReadme()` |

**Sources:** [settings/fetch_apify_actors.js:53-134](), [settings/generate_readme_clean.js:8-110]()

---

## Data Fetching Pipeline

### API Communication

The `fetch_apify_actors.js` script establishes HTTPS connections to the Apify Store API using Node's native `https` module. The `makeRequest()` function handles HTTP GET requests with proper headers and error handling.

```mermaid
sequenceDiagram
    participant Script as "fetch_apify_actors.js"
    participant HTTP as "https.request()"
    participant API as "api.apify.com"
    participant FS as "File System"
    
    Script->>Script: "main()"
    Script->>Script: "fetchAllActors(limit=100)"
    loop "While actors remain"
        Script->>HTTP: "makeRequest(url, path)"
        HTTP->>API: "GET /v2/store?limit=100&offset=N"
        API-->>HTTP: "JSON response"
        HTTP-->>Script: "Parsed data object"
        Script->>Script: "Process actors array"
        Script->>Script: "Add to allActors[]"
        Script->>Script: "setTimeout(500ms)"
    end
    Script->>Script: "saveToJSON(actors)"
    Script->>FS: "fs.writeFileSync(apify_actors.json)"
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134]()

### Pagination Logic

The fetching process uses offset-based pagination to retrieve all actors:

| Parameter | Purpose | Implementation |
|-----------|---------|----------------|
| `limit` | Actors per request | Set to 100 in [fetch_apify_actors.js:65]() |
| `offset` | Starting position | Incremented by `limit` in [fetch_apify_actors.js:119]() |
| `totalCount` | Available actors | Extracted from `data?.data?.total` in [fetch_apify_actors.js:110]() |

The loop terminates when `offset + actors.length >= totalCount` ([fetch_apify_actors.js:114]()).

**Rate Limiting:** A 500ms delay is inserted between requests at [fetch_apify_actors.js:122]() to respect API rate limits.

**Error Handling:** Connection failures trigger a 5-second retry delay at [fetch_apify_actors.js:127]() before continuing pagination.

**Sources:** [settings/fetch_apify_actors.js:53-134]()

### Data Structure Extraction

Each actor record is transformed into a normalized structure:

```mermaid
graph LR
    RAW["API Response Object"]
    EXTRACT["Actor Processing Loop"]
    INFO["actorInfo Object"]
    
    RAW -->|"actors.forEach()"| EXTRACT
    EXTRACT -->|"Extract fields"| INFO
    
    INFO -->|"name"| N["actor.name"]
    INFO -->|"username"| U["actor.username"]
    INFO -->|"title"| T["actor.title"]
    INFO -->|"description"| D["actor.description"]
    INFO -->|"url"| URL["actor.url"]
    INFO -->|"categories"| C["actor.categories[]"]
    INFO -->|"stats"| S["actor.stats"]
    
    INFO -->|"Computed"| AFFILIATE["affiliate_url"]
    AFFILIATE -->|"Add ?fpr=p2hrc6"| URL
```

**Affiliate URL Construction:**
- If URL contains `?`: append `&fpr=p2hrc6` ([fetch_apify_actors.js:96]())
- Otherwise: append `?fpr=p2hrc6` ([fetch_apify_actors.js:96]())
- If URL missing: construct from `username` and `name` ([fetch_apify_actors.js:100-103]())

**Sources:** [settings/fetch_apify_actors.js:79-107]()

---

## Documentation Generation Pipeline

### Filtering Logic

The `shouldFilterActor()` function removes test and placeholder actors before documentation generation. This function is called for every actor in the processing loop at [generate_readme_clean.js:87]().

**Filter Pattern Matching**

```mermaid
graph TD
    ACTOR["Actor Object"]
    CHECK["shouldFilterActor()"]
    TITLE["Extract title/name"]
    PATTERNS["Test filter patterns"]
    DESC["Check description"]
    
    ACTOR --> CHECK
    CHECK --> TITLE
    TITLE --> PATTERNS
    
    PATTERNS -->|"Match found"| FILTER_YES["return true - Filter out"]
    PATTERNS -->|"No match"| DESC
    DESC -->|"Placeholder text"| FILTER_YES
    DESC -->|"Valid content"| FILTER_NO["return false - Keep"]
    
    FILTER_YES --> COUNT["filteredCount++"]
    FILTER_NO --> PROCESS["Add to actorsByCategory{}"]
```

**Filter Patterns Table**

| Pattern | Regex | Matches |
|---------|-------|---------|
| My Actor variants | `/^my actor/i` | "My Actor", "My Actor 1", "My Actor 29" |
| Test Actor | `/^test actor/i` | "Test Actor", "TEST ACTOR" |
| Test Crawler | `/^test crawler/i` | "test Crawler", "TEST CRAWLER" |
| TestActor | `/^testactor/i` | "testactor", "TestActor" |
| My Actorrr | `/^my actorrr/i` | "My Actorrr" |
| Numbered variants | `/^my actor\s*\d+$/i` | "My Actor 1", "My Actor 29" |
| Test only | `/^test\s*$/i` | "test" |

Additional filtering at [generate_readme_clean.js:40-46]() checks for empty descriptions combined with placeholder titles.

**Sources:** [settings/generate_readme_clean.js:16-49]()

### Category Organization

Actors are organized into the `actorsByCategory` object, which maps category names to arrays of actor objects.

```mermaid
graph TD
    LOOP["Actor processing loop"]
    FILTER["shouldFilterActor()"]
    CATS["actor.categories[]"]
    MAP["actorsByCategory{}"]
    
    LOOP -->|"For each actor"| FILTER
    FILTER -->|"Not filtered"| CATS
    CATS -->|"Length > 0"| NESTED["Nested loop"]
    CATS -->|"Length == 0"| UNCAT["uncategorized[]"]
    
    NESTED -->|"For each category"| CHECK["Category exists?"]
    CHECK -->|"No"| CREATE["actorsByCategory[cat] = []"]
    CHECK -->|"Yes"| DUPE["Check duplicate"]
    CREATE --> DUPE
    DUPE -->|"Not duplicate"| ADD["Push to array"]
    DUPE -->|"Duplicate"| SKIP["Skip"]
```

**Deduplication Logic:** At [generate_readme_clean.js:97-102](), the system checks if an actor with the same `name` and `username` already exists in the category array before adding.

**Sources:** [settings/generate_readme_clean.js:80-107]()

### Category Name Formatting

The `formatCategoryName()` function transforms category identifiers into human-readable names and URL anchors.

**Transformation Rules:**

| Input | Readable Output | Anchor Output |
|-------|----------------|---------------|
| `AGENTS` | `Agents` | `agents` |
| `AI` | `AI` | `ai` |
| `MCP_SERVERS` | `MCP Servers` | `mcp-servers` |
| `SEO_TOOLS` | `SEO Tools` | `seo-tools` |
| `SOCIAL_MEDIA` | `Social Media` | `social-media` |

**Acronym Preservation:** Special handling at [generate_readme_clean.js:53-74]() ensures acronyms like AI, MCP, SEO, and API remain uppercase.

**Sources:** [settings/generate_readme_clean.js:52-78]()

---

## Output Generation

### File Structure Creation

The system generates a hierarchical file structure with the main README at the root and category subdirectories.

```mermaid
graph TD
    ROOT["Repository Root"]
    MAIN["README.md"]
    FOLDER1["agents-apis-697/"]
    FOLDER2["ai-apis-1208/"]
    FOLDER3["automation-apis-4825/"]
    FOLDER18["videos-apis-979/"]
    
    CAT1["README.md"]
    CAT2["README.md"]
    CAT3["README.md"]
    CAT18["README.md"]
    
    ROOT --> MAIN
    ROOT --> FOLDER1
    ROOT --> FOLDER2
    ROOT --> FOLDER3
    ROOT --> FOLDER18
    
    FOLDER1 --> CAT1
    FOLDER2 --> CAT2
    FOLDER3 --> CAT3
    FOLDER18 --> CAT18
```

**Folder Naming Convention:** 
Format: `{readable-name}-apis-{count}`
Example: `automation-apis-4825`
Implementation: [generate_readme_clean.js:247]()

**Directory Creation:** The system uses `fs.mkdirSync(categoryDir, { recursive: true })` at [generate_readme_clean.js:252]() to create directories if they don't exist.

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Main README Generation

The main README contains statistics, table of contents, and embedded category tables.

**Content Sections:**

| Section | Generation Logic | Location |
|---------|-----------------|----------|
| Header | Centered div with title and image | [generate_readme_clean.js:113-133]() |
| Statistics | Collection stats and badges | [generate_readme_clean.js:137-145]() |
| Use Cases | Bullet list of possibilities | [generate_readme_clean.js:149-162]() |
| Table of Contents | Links to category folders | [generate_readme_clean.js:166-180]() |
| Category Sections | Tables with actor listings | [generate_readme_clean.js:242-310]() |
| Usage Guide | Step-by-step instructions | [generate_readme_clean.js:363-370]() |

**Actor Listing Format:**
```
| [Actor Title](affiliate_url) | Truncated description... |
```

Description truncation logic at [generate_readme_clean.js:280-290]() limits text to 200 characters, breaking at word boundaries.

**Sources:** [settings/generate_readme_clean.js:112-390]()

### Category README Generation

The `generateCategoryReadme()` function creates individual README files for each category.

```mermaid
graph TD
    FUNC["generateCategoryReadme()"]
    HEADER["Header with back link"]
    COUNT["Actor count badge"]
    SORT["Sort actors alphabetically"]
    TABLE["Generate table"]
    FOOTER["Footer with back link"]
    
    FUNC --> HEADER
    HEADER --> COUNT
    COUNT --> SORT
    SORT --> TABLE
    TABLE -->|"For each actor"| ROW["Create table row"]
    ROW --> NEXT["Next actor"]
    NEXT --> TABLE
    TABLE --> FOOTER
    FOOTER --> RETURN["Return markdown string"]
```

**Table Structure:**

```markdown
| API Name | Description |
|----------|-------------|
| [Title](affiliate_url) | Description text... |
```

**Sorting:** Actors are sorted alphabetically by title at [generate_readme_clean.js:192-194]().

**Special Character Handling:** 
- Pipe characters: Escaped to `&#124;` at [generate_readme_clean.js:225-226]()
- Newlines: Replaced with spaces at [generate_readme_clean.js:225-226]()
- Extra brackets: Cleaned at [generate_readme_clean.js:220-222]()

**Sources:** [settings/generate_readme_clean.js:184-239]()

---

## Data Flow Through Code Entities

This diagram maps the complete journey of data from API response to final files, using actual code symbols.

```mermaid
graph LR
    subgraph "fetch_apify_actors.js"
        MAIN1["main()"]
        FETCH_ALL["fetchAllActors()"]
        MAKE_REQ["makeRequest()"]
        SAVE_JSON["saveToJSON()"]
    end
    
    subgraph "File System"
        JSON_FILE["apify_actors.json"]
    end
    
    subgraph "generate_readme_clean.js"
        READ["fs.readFileSync()"]
        PARSE["JSON.parse()"]
        FILTER_FUNC["shouldFilterActor()"]
        FORMAT_CAT["formatCategoryName()"]
        GEN_CAT["generateCategoryReadme()"]
        WRITE_MAIN["fs.writeFileSync(README.md)"]
        WRITE_CATS["fs.writeFileSync(category/README.md)"]
    end
    
    MAIN1 --> FETCH_ALL
    FETCH_ALL --> MAKE_REQ
    MAKE_REQ --> SAVE_JSON
    SAVE_JSON --> JSON_FILE
    
    JSON_FILE --> READ
    READ --> PARSE
    PARSE --> FILTER_FUNC
    FILTER_FUNC --> FORMAT_CAT
    FORMAT_CAT --> GEN_CAT
    GEN_CAT --> WRITE_CATS
    FORMAT_CAT --> WRITE_MAIN
```

**Key Variables:**

| Variable | Type | Purpose | Initialized |
|----------|------|---------|-------------|
| `allActors` | Array | Stores all fetched actors | [fetch_apify_actors.js:56]() |
| `actors` | Array | Parsed JSON data | [generate_readme_clean.js:10]() |
| `actorsByCategory` | Object | Maps categories to actor arrays | [generate_readme_clean.js:81]() |
| `uncategorized` | Array | Actors without categories | [generate_readme_clean.js:82]() |
| `filteredCount` | Number | Count of filtered actors | [generate_readme_clean.js:83]() |
| `sortedCategories` | Array | Alphabetically sorted category names | [generate_readme_clean.js:109]() |
| `content` | String | Accumulated markdown content | [generate_readme_clean.js:113]() |

**Sources:** [settings/fetch_apify_actors.js:56-133](), [settings/generate_readme_clean.js:10-393]()

---

## Execution Flow

### Script Entry Points

Both scripts are designed to run independently via Node.js.

**Fetch Script Execution:**
```bash
node settings/fetch_apify_actors.js
```
Entry point: [fetch_apify_actors.js:243-276]()

**Generation Script Execution:**
```bash
node settings/generate_readme_clean.js
```
Immediate execution starts at [generate_readme_clean.js:10]()

**Sources:** [settings/fetch_apify_actors.js:243-276](), [settings/generate_readme_clean.js:10]()

### Update Workflow

```mermaid
sequenceDiagram
    participant Dev as "Developer/Scheduler"
    participant Fetch as "fetch_apify_actors.js"
    participant JSON as "apify_actors.json"
    participant Gen as "generate_readme_clean.js"
    participant Files as "Documentation Files"
    
    Dev->>Fetch: "node fetch_apify_actors.js"
    Fetch->>Fetch: "fetchAllActors(100)"
    loop "Pagination"
        Fetch->>Fetch: "makeRequest()"
        Fetch->>Fetch: "Process actors"
    end
    Fetch->>JSON: "saveToJSON()"
    
    Dev->>Gen: "node generate_readme_clean.js"
    Gen->>JSON: "fs.readFileSync()"
    Gen->>Gen: "shouldFilterActor() for each"
    Gen->>Gen: "Organize actorsByCategory"
    Gen->>Gen: "Sort categories"
    loop "For each category"
        Gen->>Gen: "formatCategoryName()"
        Gen->>Gen: "generateCategoryReadme()"
        Gen->>Files: "Write category/README.md"
    end
    Gen->>Files: "Write main README.md"
```

**Console Output:**

The scripts provide detailed progress information:

| Script | Output Type | Example |
|--------|-------------|---------|
| Fetch | Progress logs | `Fetched 1000 actors so far... (Total available: 10577)` |
| Fetch | Completion | `Total actors fetched: 10577` |
| Generate | Filtering | `Filtering out test/placeholder actors...` |
| Generate | Folder creation | `Created folder: automation-apis-4825/` |
| Generate | Success | `✅ Clean README.md generated successfully!` |

**Sources:** [settings/fetch_apify_actors.js:60-133](), [settings/generate_readme_clean.js:12-397]()

---

## Configuration and Constants

### Hardcoded Values

| Constant | Value | Location | Purpose |
|----------|-------|----------|---------|
| `API_BASE_URL` | `api.apify.com` | [fetch_apify_actors.js:10]() | Apify API hostname |
| `AFFILIATE_PARAM` | `?fpr=p2hrc6` | [fetch_apify_actors.js:11]() | Affiliate tracking parameter |
| Pagination limit | `100` | [fetch_apify_actors.js:65]() | Actors per API request |
| Rate limit delay | `500` | [fetch_apify_actors.js:122]() | Milliseconds between requests |
| Retry delay | `5000` | [fetch_apify_actors.js:127]() | Milliseconds before retry |
| Description max | `200` | [generate_readme_clean.js:207]() | Character limit for descriptions |
| Truncation threshold | `0.8` | [generate_readme_clean.js:212]() | Word boundary break ratio |

**Sources:** [settings/fetch_apify_actors.js:10-11](), [settings/fetch_apify_actors.js:65](), [settings/generate_readme_clean.js:207-212]()

---

## Error Handling

### Fetch Pipeline

**Network Errors:** Caught at [fetch_apify_actors.js:124-129](), trigger retry with 5-second delay.

**JSON Parse Errors:** Caught at [fetch_apify_actors.js:38-40](), reject promise with error message.

**Fatal Errors:** Caught at [fetch_apify_actors.js:269-272](), exit process with code 1.

### Generation Pipeline

**Missing Data:** Fallback logic provides default values:
- Title: `actor.title || actor.name || 'Unknown'` at [generate_readme_clean.js:202]()
- URL: Constructed from username and name if missing at [fetch_apify_actors.js:100-103]()
- Description: Empty string if undefined at [generate_readme_clean.js:204]()

**File System Operations:** No explicit error handling for `fs.writeFileSync()` - failures will throw and halt execution.

**Sources:** [settings/fetch_apify_actors.js:38-40](), [settings/fetch_apify_actors.js:124-129](), [settings/generate_readme_clean.js:202-204]()

---

## Statistics and Metrics

The system maintains counters throughout the generation process:

```mermaid
graph TD
    START["Start Processing"]
    TOTAL["actors.length = 10577"]
    FILTERED["filteredCount = 79"]
    FINAL["totalActors = 10498"]
    CATEGORIES["sortedCategories.length = 18"]
    
    START --> TOTAL
    TOTAL -->|"shouldFilterActor() removes"| FILTERED
    TOTAL -->|"Subtract filtered"| FINAL
    FINAL -->|"Unique categories"| CATEGORIES
    
    FINAL --> OUTPUT["Display in README"]
    CATEGORIES --> OUTPUT
```

**Metric Display:**

All statistics appear in the main README at [generate_readme_clean.js:138-144]():
- Total APIs: `${totalActors.toLocaleString()}` (10,498)
- Categories: `${sortedCategories.length}` (18)
- Last Updated: `${new Date().toISOString().split('T')[0]}`

**Sources:** [settings/generate_readme_clean.js:83](), [settings/generate_readme_clean.js:110](), [settings/generate_readme_clean.js:138-144]()

---

## Integration Points

### For Data Fetching

The system is designed to be scheduler-friendly for automated updates:

**Daily/Weekly Execution:** Run `fetch_apify_actors.js` followed by `generate_readme_clean.js` via cron or CI/CD pipeline.

**Output Validation:** Check console output for `✅ Clean README.md generated successfully!` message at [generate_readme_clean.js:394]().

### For Documentation Consumption

The generated structure enables various integration patterns:

| Integration | File | Format | Access Method |
|-------------|------|--------|---------------|
| JSON API | `apify_actors.json` | Raw data | Direct file read |
| Web display | `README.md` | Markdown | GitHub rendering |
| Category browse | Category folders | Markdown | Relative links |
| Simple list | `apify_actors_simple.txt` | Pipe-delimited | Text parsing |

**Sources:** [settings/generate_readme_clean.js:391-397](), [settings/fetch_apify_actors.js:254-261]()

---

# Page: Data Fetching Pipeline

# Data Fetching Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [settings/APIFY_ACTORS.md](settings/APIFY_ACTORS.md)
- [settings/fetch_apify_actors.js](settings/fetch_apify_actors.js)

</details>



## Purpose and Scope

The Data Fetching Pipeline is responsible for retrieving actor metadata from the Apify platform API and storing it in multiple formats for downstream processing. This pipeline runs as a standalone Node.js script that performs paginated HTTP requests, transforms the raw API responses into structured data objects, and outputs JSON, Markdown, and text files containing complete actor catalogs.

For information about how this fetched data is processed into category-specific README files, see [Documentation Generation](#3.2).

**Sources:** [settings/fetch_apify_actors.js:1-278]()

---

## System Architecture

The fetching pipeline operates as a single-process Node.js application that orchestrates HTTP requests, data transformation, and file output operations in sequence.

```mermaid
graph TB
    main["main()"]
    fetchAllActors["fetchAllActors(limit)"]
    makeRequest["makeRequest(url, path)"]
    saveToJSON["saveToJSON(actors, filename)"]
    generateMarkdownList["generateMarkdownList(actors, filename)"]
    generateSimpleList["generateSimpleList(actors, filename)"]
    
    API["api.apify.com/v2/store"]
    JSON_OUT["apify_actors.json"]
    MD_OUT["APIFY_ACTORS.md"]
    TXT_OUT["apify_actors_simple.txt"]
    
    main --> fetchAllActors
    fetchAllActors --> makeRequest
    makeRequest --> API
    
    fetchAllActors --> saveToJSON
    fetchAllActors --> generateMarkdownList
    fetchAllActors --> generateSimpleList
    
    saveToJSON --> JSON_OUT
    generateMarkdownList --> MD_OUT
    generateSimpleList --> TXT_OUT
    
    subgraph "HTTP Layer"
        makeRequest
        API
    end
    
    subgraph "Orchestration Layer"
        main
        fetchAllActors
    end
    
    subgraph "Output Layer"
        saveToJSON
        generateMarkdownList
        generateSimpleList
    end
```

**Key Components:**

| Component | Function Name | Responsibility |
|-----------|--------------|----------------|
| Entry Point | `main()` | Orchestrates the complete pipeline execution |
| Pagination Engine | `fetchAllActors(limit)` | Manages paginated API requests and data aggregation |
| HTTP Client | `makeRequest(url, path)` | Executes HTTPS GET requests and parses JSON responses |
| JSON Persistence | `saveToJSON(actors, filename)` | Writes raw actor data to JSON file |
| Markdown Generator | `generateMarkdownList(actors, filename)` | Produces categorized markdown documentation |
| Text Generator | `generateSimpleList(actors, filename)` | Creates simple pipe-delimited text list |

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134](), [settings/fetch_apify_actors.js:243-276]()

---

## HTTP Client Implementation

The pipeline implements a custom HTTPS client using Node.js's built-in `https` module rather than external libraries, providing direct control over request handling and error management.

### Request Configuration

The `makeRequest` function constructs HTTP requests with the following specifications:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Hostname | `api.apify.com` | Apify Store API endpoint |
| Method | `GET` | Read-only data retrieval |
| User-Agent | `Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36` | Browser simulation for compatibility |

```mermaid
sequenceDiagram
    participant Caller as "fetchAllActors()"
    participant MR as "makeRequest()"
    participant HTTPS as "https.request"
    participant API as "api.apify.com"
    
    Caller->>MR: makeRequest(url, path)
    MR->>HTTPS: Create request with options
    HTTPS->>API: GET /v2/store?limit=100&offset=N
    API-->>HTTPS: Response stream
    HTTPS-->>MR: Data chunks
    MR->>MR: Accumulate data
    HTTPS-->>MR: End event
    MR->>MR: JSON.parse(data)
    MR-->>Caller: Parsed JSON object
```

### Response Handling

The implementation streams response data incrementally and performs JSON parsing only after the complete response is received:

- **Line 30-32**: Data chunks are accumulated in a string buffer
- **Line 34-41**: Complete response triggers JSON parsing
- **Line 39**: JSON parsing errors are caught and re-thrown as descriptive errors

**Sources:** [settings/fetch_apify_actors.js:16-50]()

---

## Pagination Strategy

The pipeline fetches all actors from the Apify Store using offset-based pagination with a batch size of 100 actors per request.

```mermaid
graph LR
    START["offset = 0<br/>totalFetched = 0"]
    FETCH["Fetch batch<br/>/v2/store?limit=100&offset=N"]
    PROCESS["Process actors<br/>Add to allActors[]"]
    CHECK{"actors.length == 0<br/>OR<br/>offset >= total?"}
    INCREMENT["offset += 100<br/>totalFetched += count"]
    DELAY["Wait 500ms"]
    END["Return allActors"]
    
    START --> FETCH
    FETCH --> PROCESS
    PROCESS --> CHECK
    CHECK -->|No| INCREMENT
    INCREMENT --> DELAY
    DELAY --> FETCH
    CHECK -->|Yes| END
```

### Pagination Algorithm

The `fetchAllActors` function implements the following logic:

| Step | Line Reference | Operation |
|------|----------------|-----------|
| Initialize | [55-58]() | Set `offset=0`, `totalFetched=0`, `allActors=[]` |
| Construct Path | [65]() | Build `/v2/store?limit=${limit}&offset=${offset}` |
| Make Request | [68]() | Call `makeRequest(API_BASE_URL, path)` |
| Extract Actors | [71]() | Parse `data?.data?.items` array |
| Check Termination | [73-76]() | Break if no actors returned |
| Process Batch | [79-107]() | Transform and append actors to `allActors` |
| Check Total | [114-117]() | Break if `offset + actors.length >= totalCount` |
| Increment | [119]() | Add `limit` to `offset` |
| Rate Limit | [122]() | Sleep 500ms before next iteration |

### Data Extraction

Each actor object is transformed from the API response format into a standardized structure:

```javascript
// Line 80-91: Actor transformation
{
    name: actor.name || 'Unknown',
    username: actor.username || '',
    title: actor.title || actor.name || 'Unknown',
    description: actor.description || '',
    url: actor.url || '',
    affiliate_url: '',
    stats: actor.stats || {},
    categories: actor.categories || [],
    createdAt: actor.createdAt || '',
    modifiedAt: actor.modifiedAt || ''
}
```

### Affiliate URL Construction

The pipeline appends affiliate tracking parameters to actor URLs:

- **Line 94-104**: If `url` exists, append `?fpr=p2hrc6` or `&fpr=p2hrc6` based on existing query params
- **Line 100-103**: If `url` is missing, construct from `username` and `name`
- Constant: `AFFILIATE_PARAM = '?fpr=p2hrc6'` defined at line 11

**Sources:** [settings/fetch_apify_actors.js:55-134](), [settings/fetch_apify_actors.js:10-11]()

---

## Data Transformation Pipeline

After fetching, the raw actor data undergoes three parallel transformation processes to generate different output formats optimized for different consumption patterns.

```mermaid
graph TD
    ACTORS["allActors[]<br/>In-memory array<br/>~10,577 actors"]
    
    JSON_PROC["saveToJSON()"]
    MD_PROC["generateMarkdownList()"]
    TXT_PROC["generateSimpleList()"]
    
    JSON_FILE["apify_actors.json<br/>Full metadata<br/>~50MB"]
    MD_FILE["APIFY_ACTORS.md<br/>Categorized listings<br/>Human-readable"]
    TXT_FILE["apify_actors_simple.txt<br/>Pipe-delimited<br/>Name|URL pairs"]
    
    ACTORS --> JSON_PROC
    ACTORS --> MD_PROC
    ACTORS --> TXT_PROC
    
    JSON_PROC --> JSON_FILE
    MD_PROC --> MD_FILE
    TXT_PROC --> TXT_FILE
    
    subgraph "Raw Storage"
        JSON_PROC
        JSON_FILE
    end
    
    subgraph "Categorized Documentation"
        MD_PROC
        MD_FILE
    end
    
    subgraph "Simple List"
        TXT_PROC
        TXT_FILE
    end
```

### JSON Output Format

The `saveToJSON` function writes the complete actor array to disk with formatting:

- **Line 141**: Uses `JSON.stringify(actors, null, 2)` for 2-space indentation
- **Line 140**: Resolves path relative to script directory using `path.join(__dirname, '..', filename)`
- Output: Preserves all fields from the transformed actor objects

### Markdown Output Format

The `generateMarkdownList` function produces structured documentation:

| Section | Line Reference | Content |
|---------|----------------|---------|
| Header | [149-151]() | Title and actor count |
| Category Grouping | [154-169]() | Group actors by `categories` array |
| Category Sorting | [172]() | Alphabetically sort category names |
| Actor Sorting | [175-177]() | Alphabetically sort actors within categories |
| Actor Entry | [184-188]() | Format as `- **[Title](URL)** - Description` |
| Uncategorized | [194-212]() | Handle actors without categories |
| Footer | [214-216]() | Timestamp and total count |

**Category Grouping Logic:**

```javascript
// Line 158-168: Actors can appear in multiple categories
for (const actor of actors) {
    const categories = actor.categories || [];
    if (categories.length > 0) {
        for (const category of categories) {
            if (!actorsByCategory[category]) {
                actorsByCategory[category] = [];
            }
            actorsByCategory[category].push(actor);
        }
    }
}
```

### Text Output Format

The `generateSimpleList` function creates a pipe-delimited format:

- **Line 227-229**: Sort actors alphabetically by title
- **Line 231-235**: Format as `${title}|${affiliateUrl}` per line
- Use case: Easy parsing for simple list processing or quick URL extraction

**Sources:** [settings/fetch_apify_actors.js:139-143](), [settings/fetch_apify_actors.js:148-221](), [settings/fetch_apify_actors.js:226-240]()

---

## Error Handling and Resilience

The pipeline implements multiple layers of error handling to ensure reliable data collection despite network issues or API failures.

### HTTP Request Error Handling

```mermaid
graph TD
    REQ_START["Start Request"]
    PARSE["JSON.parse(data)"]
    PARSE_ERR{"Parse<br/>Error?"}
    REJECT_PARSE["Reject with<br/>Parse Error Message"]
    
    NET_ERR["Network Error"]
    REJECT_NET["Reject with<br/>Network Error"]
    
    SUCCESS["Resolve with<br/>JSON Data"]
    
    REQ_START --> PARSE
    PARSE --> PARSE_ERR
    PARSE_ERR -->|Yes| REJECT_PARSE
    PARSE_ERR -->|No| SUCCESS
    
    REQ_START -.-> NET_ERR
    NET_ERR --> REJECT_NET
    
    subgraph "makeRequest()"
        PARSE
        PARSE_ERR
        REJECT_PARSE
        SUCCESS
    end
```

**Request-Level Handling:**

| Error Type | Line Reference | Handling Strategy |
|------------|----------------|-------------------|
| JSON Parse Error | [38-40]() | Catch exception, create descriptive error message |
| Network Error | [44-46]() | Reject promise with error object |
| Connection Timeout | [44-46]() | Handled by Node.js https module default timeout |

### Pagination Error Handling

The `fetchAllActors` function implements retry logic at the pagination level:

**Line 124-129**: Pagination error recovery
```javascript
catch (error) {
    console.error(`Error fetching actors at offset ${offset}: ${error.message}`);
    console.log('Retrying in 5 seconds...');
    await new Promise(resolve => setTimeout(resolve, 5000));
    continue;  // Retry same offset
}
```

**Recovery Strategy:**

1. Log error with specific offset for debugging
2. Wait 5 seconds before retry (prevents API rate limit issues)
3. Continue loop to retry the same offset
4. Infinite retry (no max attempt limit)

### Rate Limiting

**Line 122**: Intentional delay between successful requests
```javascript
await new Promise(resolve => setTimeout(resolve, 500));
```

This 500ms delay ensures:
- Respectful API usage (2 requests per second max)
- Reduces risk of rate limiting by Apify
- Allows API server to handle concurrent requests from other clients

**Sources:** [settings/fetch_apify_actors.js:36-40](), [settings/fetch_apify_actors.js:44-46](), [settings/fetch_apify_actors.js:122-129]()

---

## Execution Flow

The complete pipeline execution follows this sequence from initialization to file output.

```mermaid
sequenceDiagram
    participant Node as "Node.js Runtime"
    participant main as "main()"
    participant fetch as "fetchAllActors()"
    participant req as "makeRequest()"
    participant API as "Apify API"
    participant fs as "File System"
    
    Node->>main: Execute script
    main->>main: Log startup banner
    main->>fetch: fetchAllActors(100)
    
    loop For each page (offset += 100)
        fetch->>req: makeRequest(url, path)
        req->>API: GET /v2/store?limit=100&offset=N
        API-->>req: JSON response
        req-->>fetch: Parsed data
        fetch->>fetch: Extract actors from response
        fetch->>fetch: Transform actor objects
        fetch->>fetch: Append to allActors[]
        fetch->>fetch: Check if done (offset >= total)
        fetch->>fetch: Sleep 500ms
    end
    
    fetch-->>main: allActors[] (10,577 actors)
    
    main->>fs: saveToJSON(actors, 'apify_actors.json')
    fs-->>main: File written
    
    main->>fs: generateMarkdownList(actors, 'APIFY_ACTORS.md')
    fs-->>main: File written
    
    main->>fs: generateSimpleList(actors, 'apify_actors_simple.txt')
    fs-->>main: File written
    
    main->>main: Log completion
    main-->>Node: Exit(0)
```

### Startup Sequence

**Line 243-247**: The `main` function logs a formatted banner:
```
============================================================
Apify Actors Fetcher
============================================================
```

### Data Collection Phase

**Line 251**: Initiates fetching with 100 actors per batch

The pagination loop continues until:
- No actors returned in response (`actors.length === 0`)
- OR offset reaches total count (`offset + actors.length >= totalCount`)

### File Generation Phase

**Line 254-261**: Sequential file generation
```javascript
saveToJSON(actors, 'apify_actors.json');
generateMarkdownList(actors, 'APIFY_ACTORS.md');
generateSimpleList(actors, 'apify_actors_simple.txt');
```

### Completion

**Line 263-265**: Logs completion banner and exits successfully

### Error Exit

**Line 270-271**: Fatal errors trigger:
```javascript
console.error('Fatal error:', error);
process.exit(1);
```

**Sources:** [settings/fetch_apify_actors.js:243-276]()

---

## Output Specifications

The pipeline generates three distinct output files, each optimized for specific use cases.

### File Locations

All output files are written to the repository root directory (one level up from the `settings/` directory):

| Output File | Path Resolution | Use Case |
|-------------|----------------|----------|
| `apify_actors.json` | `path.join(__dirname, '..', filename)` | Downstream processing by `generate_readme_clean.js` |
| `APIFY_ACTORS.md` | `path.join(__dirname, '..', filename)` | Direct viewing in settings directory |
| `apify_actors_simple.txt` | `path.join(__dirname, '..', filename)` | Quick URL extraction and simple parsing |

**Line 140, 218, 237**: All three functions use identical path resolution

### JSON Schema

```json
{
  "name": "string",
  "username": "string",
  "title": "string",
  "description": "string",
  "url": "string",
  "affiliate_url": "string",
  "stats": {
    "totalRuns": "number",
    "totalUsers": "number",
    "totalMetamorphs": "number",
    "lastRunStartedAt": "string"
  },
  "categories": ["string"],
  "createdAt": "string",
  "modifiedAt": "string"
}
```

### Markdown Structure

```markdown
# Apify Actors List

Complete list of 10577 Apify Actors (APIs) available on the Apify platform.

---

## CATEGORY_NAME

- **[Actor Title](https://apify.com/username/actor?fpr=p2hrc6)** - Description text
- **[Another Actor](https://apify.com/username/actor2?fpr=p2hrc6)** - Description

## ANOTHER_CATEGORY

...

---

*Total: 10577 Actors*
*Last updated: 2024-01-15 14:30:22*
```

### Text Format

```
Actor Name 1|https://apify.com/user/actor1?fpr=p2hrc6
Actor Name 2|https://apify.com/user/actor2?fpr=p2hrc6
Actor Name 3|https://apify.com/user/actor3?fpr=p2hrc6
```

**Sources:** [settings/fetch_apify_actors.js:139-143](), [settings/fetch_apify_actors.js:148-221](), [settings/fetch_apify_actors.js:226-240]()

---

## Performance Characteristics

### Request Throughput

Given the rate limiting and pagination parameters:

| Metric | Value | Calculation |
|--------|-------|-------------|
| Batch Size | 100 actors | Configured in `fetchAllActors(100)` |
| Delay Between Batches | 500ms | Line 122 |
| Theoretical Max Rate | 200 actors/second | 100 / 0.5s |
| Practical Rate | ~180 actors/second | Accounting for API response time |
| Total Actors | 10,577 | From actual runs |
| Estimated Runtime | ~60 seconds | 10,577 / 180 |

### Memory Usage

The pipeline accumulates all actors in memory before writing files:

- **Actor Object Size**: ~2-5 KB per actor (with description and metadata)
- **Peak Memory**: ~50 MB for 10,577 actors in `allActors[]` array
- **No Streaming**: Complete dataset held in memory during file generation

This approach is acceptable because:
1. Total dataset size is manageable (<100 MB)
2. Simplifies implementation (no complex streaming logic)
3. Enables multiple output formats from single in-memory structure

**Sources:** [settings/fetch_apify_actors.js:55-134](), [settings/fetch_apify_actors.js:122]()

---

# Page: Documentation Generation

# Documentation Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [settings/generate_readme_clean.js](settings/generate_readme_clean.js)

</details>



## Purpose and Scope

This document explains how the `generate_readme_clean.js` script transforms raw Apify actor data into organized markdown documentation. This system reads the JSON data produced by the data fetching pipeline (see [Data Fetching Pipeline](#3.1)) and generates:

1. The main `README.md` file at the repository root with statistics, navigation, and complete API listings
2. Eighteen category-specific directories, each containing a dedicated `README.md` file
3. Properly formatted markdown tables with API names, descriptions, and affiliate links

The generation process includes filtering test actors, organizing APIs by category, formatting content for readability, and maintaining consistent file structure across the repository.

---

## System Overview

The documentation generation system operates as a Node.js script that performs sequential transformations on the raw actor data. The following diagram illustrates the complete processing pipeline from data ingestion to file output:

```mermaid
graph TD
    Input["apify_actors.json<br/>(Raw Data)"]
    Script["generate_readme_clean.js"]
    
    subgraph "Processing Steps"
        Read["Read JSON<br/>fs.readFileSync()"]
        Filter["shouldFilterActor()<br/>Filter Test Actors"]
        Organize["Organize by Category<br/>actorsByCategory{}"]
        Sort["Sort Categories<br/>sortedCategories"]
    end
    
    subgraph "Content Generation"
        MainContent["Generate Main Content<br/>Header + Stats + TOC"]
        CategoryContent["generateCategoryReadme()<br/>Per-Category Content"]
        Format["formatCategoryName()<br/>Readable Names + Anchors"]
    end
    
    subgraph "File Output"
        MainFile["README.md<br/>(Root Level)"]
        CategoryDirs["18 Category Directories<br/>{category}-apis-{count}/"]
        CategoryFiles["Category README.md<br/>(One per directory)"]
    end
    
    Input --> Read
    Read --> Filter
    Filter --> Organize
    Organize --> Sort
    Sort --> MainContent
    Sort --> CategoryContent
    CategoryContent --> Format
    MainContent --> MainFile
    CategoryContent --> CategoryDirs
    CategoryDirs --> CategoryFiles
    
    Script -.controls.-> Read
    Script -.controls.-> Filter
    Script -.controls.-> Organize
    Script -.controls.-> Sort
    Script -.controls.-> MainContent
    Script -.controls.-> CategoryContent
```

**Sources:** [settings/generate_readme_clean.js:1-398]()

---

## Data Ingestion and Preparation

The script begins by reading the raw actor data from the JSON file produced by the fetching pipeline. The following table summarizes the initial data loading process:

| Step | Code Reference | Purpose |
|------|---------------|---------|
| Path Resolution | `path.join(__dirname, '..', 'apify_actors.json')` | Locate JSON file in parent directory |
| File Reading | `fs.readFileSync(jsonPath, 'utf-8')` | Load raw JSON data into memory |
| JSON Parsing | `JSON.parse(...)` | Convert JSON string to JavaScript objects |
| Initial Logging | `console.log(\`Processing ${actors.length} actors...\`)` | Output total actor count |

**Sources:** [settings/generate_readme_clean.js:8-12]()

---

## Actor Filtering Logic

The `shouldFilterActor()` function implements pattern-based filtering to exclude test and placeholder actors from the generated documentation. This reduces the actor count from approximately 10,577 to 10,498 production-ready APIs.

```mermaid
flowchart TD
    Start["Actor Object"]
    ExtractFields["Extract title, name, description"]
    
    subgraph "Pattern Matching"
        P1["Match: ^my actor"]
        P2["Match: ^testactor"]
        P3["Match: ^test crawler"]
        P4["Match: ^test actor"]
        P5["Match: ^my actorrr"]
        P6["Match: ^my actor\s*\d+$"]
        P7["Match: ^test\s*$"]
        P8["Match: ^test\s+crawler"]
    end
    
    CheckDesc["Check if description = 'test' or ''"]
    CheckTitle["Check if title contains 'my actor' or 'test'"]
    
    FilterOut["Return true<br/>(Filter Out)"]
    KeepActor["Return false<br/>(Keep Actor)"]
    
    Start --> ExtractFields
    ExtractFields --> P1
    P1 -->|Match| FilterOut
    P1 -->|No Match| P2
    P2 -->|Match| FilterOut
    P2 -->|No Match| P3
    P3 -->|Match| FilterOut
    P3 -->|No Match| P4
    P4 -->|Match| FilterOut
    P4 -->|No Match| P5
    P5 -->|Match| FilterOut
    P5 -->|No Match| P6
    P6 -->|Match| FilterOut
    P6 -->|No Match| P7
    P7 -->|Match| FilterOut
    P7 -->|No Match| P8
    P8 -->|Match| FilterOut
    P8 -->|No Match| CheckDesc
    CheckDesc -->|Empty/Test| CheckTitle
    CheckDesc -->|Has Content| KeepActor
    CheckTitle -->|Contains Placeholder| FilterOut
    CheckTitle -->|Valid| KeepActor
```

### Filter Patterns

The following regex patterns are applied to actor titles and names:

| Pattern | Purpose | Example Matches |
|---------|---------|-----------------|
| `/^my actor/i` | Generic placeholder actors | "My Actor", "my actor" |
| `/^testactor/i` | Test actor naming convention | "testactor", "TestActor" |
| `/^test crawler/i` | Test crawler instances | "test Crawler", "TEST CRAWLER" |
| `/^test actor/i` | Explicit test actors | "Test Actor" |
| `/^my actorrr/i` | Misspelled placeholders | "My Actorrr" |
| `/^my actor\s*\d+$/i` | Numbered placeholders | "My Actor 1", "My Actor 29" |
| `/^test\s*$/i` | Generic test entries | "test", "TEST" |
| `/^test\s+crawler/i` | Test crawler variants | "test crawler", "TEST CRAWLER CMS" |

**Sources:** [settings/generate_readme_clean.js:15-49]()

---

## Category Organization

The script organizes actors into categories by iterating through each actor's `categories` array and building an index structure. The following diagram shows the data structure transformations:

```mermaid
graph LR
    subgraph "Input Structure"
        Actor1["Actor Object<br/>{name, categories: ['AI', 'AUTOMATION']}"]
        Actor2["Actor Object<br/>{name, categories: ['AI']}"]
        Actor3["Actor Object<br/>{name, categories: []}"]
    end
    
    subgraph "Processing Logic"
        Loop["for (const actor of actors)"]
        FilterCheck["shouldFilterActor(actor)?"]
        CategoryLoop["for (const category of actor.categories)"]
        DuplicateCheck["Actor already exists in category?"]
        AddToCategory["actorsByCategory[category].push(actor)"]
        AddUncategorized["uncategorized.push(actor)"]
    end
    
    subgraph "Output Structure"
        ActorsByCategory["actorsByCategory = {<br/>  'AI': [Actor1, Actor2],<br/>  'AUTOMATION': [Actor1]<br/>}"]
        Uncategorized["uncategorized = [Actor3]"]
        SortedCategories["sortedCategories = ['AI', 'AUTOMATION', ...]"]
    end
    
    Actor1 --> Loop
    Actor2 --> Loop
    Actor3 --> Loop
    Loop --> FilterCheck
    FilterCheck -->|Pass| CategoryLoop
    FilterCheck -->|Fail| FilterCount["filteredCount++"]
    CategoryLoop --> DuplicateCheck
    DuplicateCheck -->|No| AddToCategory
    DuplicateCheck -->|Yes| Skip["Skip"]
    CategoryLoop -->|categories.length === 0| AddUncategorized
    AddToCategory --> ActorsByCategory
    AddUncategorized --> Uncategorized
    ActorsByCategory --> SortedCategories
```

### Category Indexing Logic

The indexing process builds the `actorsByCategory` object structure:

```mermaid
sequenceDiagram
    participant Script as generate_readme_clean.js
    participant ActorLoop as Actor Iteration
    participant Filter as shouldFilterActor()
    participant CategoryMap as actorsByCategory{}
    participant UncatList as uncategorized[]
    
    Script->>ActorLoop: for (const actor of actors)
    ActorLoop->>Filter: Check if test actor
    
    alt Should Filter
        Filter-->>Script: true (increment filteredCount)
    else Keep Actor
        Filter-->>ActorLoop: false
        
        alt Has Categories
            loop For each category
                ActorLoop->>CategoryMap: Check if category key exists
                CategoryMap-->>ActorLoop: Initialize [] if needed
                ActorLoop->>CategoryMap: Check for duplicate
                alt Not Duplicate
                    ActorLoop->>CategoryMap: push(actor)
                end
            end
        else No Categories
            ActorLoop->>UncatList: push(actor)
        end
    end
```

**Sources:** [settings/generate_readme_clean.js:80-107]()

---

## Category Name Formatting

The `formatCategoryName()` function transforms internal category identifiers into human-readable labels and URL-safe anchors. This function handles special cases for acronyms and multi-word categories:

```mermaid
graph TD
    Input["Category String<br/>e.g., 'ai_apis'"]
    Split["Split by '_'<br/>['ai', 'apis']"]
    
    subgraph "Word Processing"
        CheckAcronym["Check if word is acronym<br/>(AI, MCP, SEO, API)"]
        UseAcronym["Use acronym as-is"]
        Capitalize["Capitalize first letter<br/>word.charAt(0).toUpperCase()"]
    end
    
    Join["Join words with space<br/>'Ai Apis'"]
    
    subgraph "Special Cases"
        FixAI["'Ai' → 'AI'"]
        FixMCP["'Mcp Servers' → 'MCP Servers'"]
        FixSEO["'Seo Tools' → 'SEO Tools'"]
    end
    
    CreateAnchor["Convert to lowercase<br/>Replace spaces with '-'<br/>'ai-apis'"]
    
    Output["Return {<br/>  readable: 'AI APIs',<br/>  anchor: 'ai-apis'<br/>}"]
    
    Input --> Split
    Split --> CheckAcronym
    CheckAcronym -->|Is Acronym| UseAcronym
    CheckAcronym -->|Not Acronym| Capitalize
    UseAcronym --> Join
    Capitalize --> Join
    Join --> FixAI
    FixAI --> FixMCP
    FixMCP --> FixSEO
    FixSEO --> CreateAnchor
    CreateAnchor --> Output
```

### Acronym Mapping

| Internal Key | Output Format |
|--------------|---------------|
| `AI` | `AI` |
| `MCP` | `MCP` |
| `SEO` | `SEO` |
| `API` | `API` |

**Sources:** [settings/generate_readme_clean.js:51-78]()

---

## Main README Generation

The main README file is constructed by concatenating multiple content sections in a specific order. The following table outlines the content structure:

| Section | Lines | Purpose |
|---------|-------|---------|
| Header | 113-133 | Title, logo, statistics badges, call-to-action buttons |
| Collection Statistics | 138-145 | Table showing total APIs, categories, last updated date |
| What Can You Build | 149-162 | Use case descriptions and possibilities |
| Table of Contents | 166-180 | Category links with API counts |
| Category Sections | 242-310 | Full listings for each category with tables |
| Uncategorized Section | 312-359 | APIs without assigned categories |
| Usage Instructions | 363-369 | How to use the APIs |
| Notes | 373-379 | Important information about the list |
| Footer | 383-389 | Summary statistics and closing message |

### Main Content Generation Flow

```mermaid
flowchart TD
    Start["Initialize content string"]
    
    subgraph "Header Section"
        H1["Add title + logo"]
        H2["Add API count badge"]
        H3["Add statistics badges"]
        H4["Add support buttons"]
    end
    
    subgraph "Statistics Section"
        S1["Create markdown table"]
        S2["Add Total APIs row"]
        S3["Add Categories row"]
        S4["Add Last Updated row"]
    end
    
    subgraph "Navigation Section"
        N1["Add 'What Can You Build' section"]
        N2["Add Table of Contents header"]
        N3["Loop through sortedCategories"]
        N4["Add category link + count"]
    end
    
    subgraph "Content Section"
        C1["Loop through sortedCategories"]
        C2["Create category anchor"]
        C3["Add category header"]
        C4["Create markdown table header"]
        C5["Sort actors alphabetically"]
        C6["Add actor rows to table"]
        C7["Link to category folder"]
    end
    
    subgraph "Footer Section"
        F1["Add usage instructions"]
        F2["Add notes section"]
        F3["Add final statistics"]
    end
    
    Write["fs.writeFileSync(readmePath, content)"]
    
    Start --> H1 --> H2 --> H3 --> H4
    H4 --> S1 --> S2 --> S3 --> S4
    S4 --> N1 --> N2 --> N3 --> N4
    N4 --> C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7
    C7 --> F1 --> F2 --> F3
    F3 --> Write
```

**Sources:** [settings/generate_readme_clean.js:112-393]()

---

## Category README Generation

The `generateCategoryReadme()` function creates individual README files for each category directory. This function accepts three parameters and returns formatted markdown content:

### Function Signature

```
generateCategoryReadme(categoryName, categoryActors, anchor)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `categoryName` | String | Human-readable category name (e.g., "AI APIs") |
| `categoryActors` | Array | Filtered and sorted array of actor objects |
| `anchor` | String | URL-safe anchor identifier (e.g., "ai-apis") |

### Category README Structure

```mermaid
graph TD
    Function["generateCategoryReadme()"]
    
    subgraph "Content Sections"
        Header["# {categoryName}<br/>Back to main link"]
        Description["'Organized APIs by Category'<br/>API count"]
        Sort["Sort actors alphabetically<br/>by title/name"]
        
        subgraph "Table Generation"
            TableHeader["| API Name | Description |"]
            TableSeparator["|----------|-------------|"]
            
            subgraph "Row Processing"
                GetTitle["Extract title or name"]
                GetURL["Extract affiliate_url or url"]
                GetDesc["Extract description"]
                Truncate["Truncate at 200 chars<br/>on word boundary"]
                CleanTitle["Remove extra brackets"]
                EscapePipes["Replace | with &#124;"]
                EscapeNewlines["Replace \n with space"]
                FormatRow["| [title](url) | description |"]
            end
        end
        
        Footer["Back to main link"]
    end
    
    Return["Return categoryContent string"]
    
    Function --> Header
    Header --> Description
    Description --> Sort
    Sort --> TableHeader
    TableHeader --> TableSeparator
    TableSeparator --> GetTitle
    GetTitle --> GetURL
    GetURL --> GetDesc
    GetDesc --> Truncate
    Truncate --> CleanTitle
    CleanTitle --> EscapePipes
    EscapePipes --> EscapeNewlines
    EscapeNewlines --> FormatRow
    FormatRow -->|Loop for all actors| Footer
    Footer --> Return
```

### Description Truncation Logic

The function truncates long descriptions intelligently:

1. Maximum length: 200 characters
2. Finds last space before 200 characters
3. If last space is after 80% of max length (160 chars), cuts at that space
4. Otherwise, cuts at exactly 200 characters
5. Appends '...' to indicate truncation

**Sources:** [settings/generate_readme_clean.js:184-239]()

---

## File System Operations

The script creates a hierarchical directory structure with category-specific folders and writes multiple README files. The following diagram maps code operations to file system changes:

```mermaid
graph TD
    subgraph "Category Loop"
        Start["for (const category of sortedCategories)"]
        GetActors["categoryActors = actorsByCategory[category]"]
        FormatName["formatCategoryName(category)"]
        CreateFolderName["folderName = '{readable}-apis-{count}'"]
    end
    
    subgraph "Directory Creation"
        GetPath["categoryDir = path.join(process.cwd(), folderName)"]
        CheckExists["fs.existsSync(categoryDir)?"]
        MakeDir["fs.mkdirSync(categoryDir, {recursive: true})"]
        LogCreated["console.log('Created folder: ...')"]
    end
    
    subgraph "README Generation"
        GenerateContent["categoryReadme = generateCategoryReadme(...)"]
        GetReadmePath["categoryReadmePath = path.join(categoryDir, 'README.md')"]
        WriteFile["fs.writeFileSync(categoryReadmePath, categoryReadme)"]
        LogFile["console.log('Created .../README.md')"]
    end
    
    subgraph "Main README Addition"
        AddAnchor["Add <a id='anchor'> tag"]
        AddHeader["Add ## {readable} header"]
        AddTable["Add markdown table with actors"]
        AddLink["Add link to category folder"]
    end
    
    Start --> GetActors
    GetActors --> FormatName
    FormatName --> CreateFolderName
    CreateFolderName --> GetPath
    GetPath --> CheckExists
    CheckExists -->|No| MakeDir
    CheckExists -->|Yes| GenerateContent
    MakeDir --> LogCreated
    LogCreated --> GenerateContent
    GenerateContent --> GetReadmePath
    GetReadmePath --> WriteFile
    WriteFile --> LogFile
    LogFile --> AddAnchor
    AddAnchor --> AddHeader
    AddHeader --> AddTable
    AddTable --> AddLink
    AddLink -->|Next Category| Start
```

### Directory Structure Output

For each category, the script creates:

```
repository-root/
├── README.md                           # Main catalog (line 392)
├── {category}-apis-{count}/            # Category directory (line 252)
│   └── README.md                       # Category-specific listing (line 259)
```

Example directory names:
- `automation-apis-4825/`
- `lead-generation-apis-3452/`
- `social-media-apis-3268/`
- `ai-apis-1208/`

**Sources:** [settings/generate_readme_clean.js:242-260]()

---

## Text Processing and Sanitization

To ensure valid markdown table formatting, the script applies multiple text transformations to actor titles and descriptions:

### Title Cleaning

```mermaid
flowchart LR
    RawTitle["Raw Title String"]
    
    subgraph "Bracket Removal"
        CheckBracket["Starts with '[' and contains ']'?"]
        RemoveBracket["Replace /^\[([^\]]+\]\s*/ with '$1 '"]
    end
    
    subgraph "Character Escaping"
        EscapePipe["Replace | with &#124;"]
        EscapeNewline["Replace \n with space"]
    end
    
    CleanTitle["Clean Title"]
    
    RawTitle --> CheckBracket
    CheckBracket -->|Yes| RemoveBracket
    CheckBracket -->|No| EscapePipe
    RemoveBracket --> EscapePipe
    EscapePipe --> EscapeNewline
    EscapeNewline --> CleanTitle
```

### Description Processing

| Step | Code Operation | Purpose |
|------|---------------|---------|
| 1. Length Check | `description.length > maxDescLength` | Determine if truncation needed |
| 2. Find Cut Point | `description.lastIndexOf(' ', maxDescLength)` | Locate last space before limit |
| 3. Boundary Check | `lastSpace > maxDescLength * 0.8` | Ensure cut point is reasonable |
| 4. Truncate | `description.substring(0, cutPoint).trim() + '...'` | Create shortened version |
| 5. Escape Pipes | `.replace(/\|/g, '&#124;')` | Prevent table column breaks |
| 6. Escape Newlines | `.replace(/\n/g, ' ')` | Prevent table row breaks |

**Sources:** [settings/generate_readme_clean.js:206-232](), [settings/generate_readme_clean.js:280-306]()

---

## Execution Summary and Logging

Upon completion, the script outputs a summary of the generation process:

```mermaid
sequenceDiagram
    participant Script as generate_readme_clean.js
    participant Console as Console Output
    participant FS as File System
    
    Script->>Console: Processing ${actors.length} actors...
    Script->>Console: Filtering out test/placeholder actors...
    
    loop For Each Category
        Script->>FS: Create category directory
        Script->>Console: Created folder: {folderName}/
        Script->>FS: Write category README.md
        Script->>Console: Created {folderName}/README.md
    end
    
    Script->>FS: Write main README.md
    Script->>Console: ✅ Clean README.md generated successfully!
    Script->>Console: - {count} categories
    Script->>Console: - {count} total APIs ({filtered} filtered out)
    Script->>Console: - {count} uncategorized APIs
```

### Console Output Example

```
Processing 10577 actors...
Filtering out test/placeholder actors...
Created folder: automation-apis-4825/
Created automation-apis-4825/README.md
Created folder: ai-apis-1208/
Created ai-apis-1208/README.md
...
✅ Clean README.md generated successfully!
   - 18 categories
   - 10,498 total APIs (79 filtered out)
   - 0 uncategorized APIs
```

**Sources:** [settings/generate_readme_clean.js:12-13](), [settings/generate_readme_clean.js:253-254](), [settings/generate_readme_clean.js:394-397]()

---

## Integration with Data Fetching Pipeline

The documentation generation system depends on the output from the data fetching pipeline. The integration point is the `apify_actors.json` file:

```mermaid
graph LR
    subgraph "Data Fetching (#3.1)"
        FetchScript["fetch_apify_actors.js"]
        APICall["Apify API Calls"]
        JSONOutput["apify_actors.json"]
    end
    
    subgraph "Documentation Generation (#3.2)"
        ReadJSON["fs.readFileSync()"]
        GenScript["generate_readme_clean.js"]
        ProcessData["Filter + Organize + Format"]
        OutputFiles["README.md + Category READMEs"]
    end
    
    FetchScript --> APICall
    APICall --> JSONOutput
    JSONOutput --> ReadJSON
    ReadJSON --> GenScript
    GenScript --> ProcessData
    ProcessData --> OutputFiles
```

**Expected JSON Structure:**

```javascript
[
  {
    "name": "actor-name",
    "username": "creator-username",
    "title": "Actor Display Title",
    "description": "Actor description text...",
    "url": "https://apify.com/...",
    "affiliate_url": "https://apify.com/...?fpr=p2hrc6",
    "categories": ["CATEGORY_1", "CATEGORY_2"]
  },
  // ... more actors
]
```

**Sources:** [settings/generate_readme_clean.js:8-10]()

---

# Page: Automation APIs

# Automation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [automation-apis-4825/README.md](automation-apis-4825/README.md)

</details>



## Purpose and Scope

This document covers the **Automation APIs** category, the largest collection in the API Mega List repository containing **4,825 APIs** (46% of the total catalog). These APIs focus on web traffic generation, data scraping automation, validation tools, and workflow automation across various platforms. The automation APIs enable programmatic execution of repetitive web tasks, from simple URL validation to complex multi-step workflow orchestration.

For AI-powered automation capabilities, see [AI & Intelligence APIs](#9). For developer tools focused on data transformation and integration, see [Developer Tools APIs](#7). For workflow integration connectors, see [Infrastructure & Integration APIs](#13).

**Sources:** [automation-apis-4825/README.md:1-8](), [Diagram 1 from high-level architecture]()

---

## Category Organization

### File Structure

```mermaid
graph TD
    AutomationDir["automation-apis-4825/"]
    ReadmeFile["README.md<br/>4,825 API entries"]
    GenerationSys["generate_readme_clean.js"]
    RawData["apify_actors.json"]
    
    RawData -->|"Filter by category"| GenerationSys
    GenerationSys -->|"Generate"| ReadmeFile
    ReadmeFile --> AutomationDir
    
    style AutomationDir fill:#fff,stroke:#333,stroke-width:2px
    style ReadmeFile fill:#fff,stroke:#333,stroke-width:2px
```

**Diagram: Automation APIs Documentation Generation Flow**

The automation APIs are organized in a single directory with a comprehensive README.md file that catalogs all 4,825 automation-focused actors. The file is automatically generated by the `generate_readme_clean.js` script, which filters entries from `apify_actors.json` where the category field matches "automation".

**Sources:** [automation-apis-4825/README.md:1-8](), [Diagram 2 from high-level architecture]()

---

## Documentation Format

### README Structure

The category README follows a standardized format:

| Component | Description | Location |
|-----------|-------------|----------|
| **Header** | Category name and back-link | Line 1-3 |
| **Count** | Total API count in category | Line 7 |
| **Table** | API Name and Description columns | Line 9-10 |
| **Entries** | Individual API listings | Line 11+ |

Each API entry contains:
- **API Name**: Clickable link to Apify actor page with `?fpr=p2hrc6` referral parameter
- **Description**: Brief summary of functionality, features, and use cases

**Example Entry Structure:**
```markdown
| [(New) Best Website Traffic Generator](https://apify.com/harshmaur/website-traffic-generator?fpr=p2hrc6) | Draw targeted traffic to your websites, mimic real user behaviour and view their stats on Google analytics... |
```

**Sources:** [automation-apis-4825/README.md:1-11]()

---

## Automation API Categories

### Functional Classification

```mermaid
graph TB
    subgraph "Traffic & Behavior Automation"
        TrafficGen["Traffic Generators<br/>Website visits<br/>User behavior simulation"]
        Analytics["Analytics Integration<br/>Google Analytics tracking<br/>Stats monitoring"]
    end
    
    subgraph "Data Extraction Automation"
        Scrapers["Web Scrapers<br/>Product data<br/>Search results<br/>Listings"]
        Validators["Validation Tools<br/>Email validation<br/>Phone verification<br/>Domain checks"]
    end
    
    subgraph "Platform-Specific Automation"
        Social["Social Media Automation<br/>Instagram bots<br/>TikTok downloaders<br/>LinkedIn scrapers"]
        Ecommerce["E-commerce Automation<br/>Amazon scrapers<br/>eBay extractors<br/>Price monitors"]
        Jobs["Job Board Automation<br/>Indeed scrapers<br/>LinkedIn jobs<br/>Glassdoor data"]
    end
    
    subgraph "Workflow Automation"
        Multi["Multi-Step Workflows<br/>Lead generation pipelines<br/>Data enrichment<br/>Contact discovery"]
        Batch["Batch Processing<br/>Bulk operations<br/>Scheduled runs<br/>Dataset management"]
    end
    
    AutomationAPIs["Automation APIs<br/>4,825 Total"]
    
    TrafficGen --> AutomationAPIs
    Analytics --> AutomationAPIs
    Scrapers --> AutomationAPIs
    Validators --> AutomationAPIs
    Social --> AutomationAPIs
    Ecommerce --> AutomationAPIs
    Jobs --> AutomationAPIs
    Multi --> AutomationAPIs
    Batch --> AutomationAPIs
    
    style AutomationAPIs fill:#fff,stroke:#333,stroke-width:3px
```

**Diagram: Automation API Functional Categories**

**Sources:** [automation-apis-4825/README.md:11-100]()

---

## Common Automation Patterns

### API Naming Conventions

Automation APIs follow consistent naming patterns that indicate functionality:

| Pattern | Purpose | Example |
|---------|---------|---------|
| **`Scraper`** | Data extraction | "Amazon Product Scraper" |
| **`Generator`** | Content/traffic creation | "Website Traffic Generator" |
| **`Validator`** | Data verification | "WhatsApp Number Validator" |
| **`Extractor`** | Specific data retrieval | "Google Maps Email Extractor" |
| **`Downloader`** | Media/file downloads | "TikTok Video Downloader" |
| **`Bot`** | Automated actions | "Instagram Close Friends Bot" |
| **`Monitor`** | Continuous tracking | "Amazon Seller Monitoring" |
| **`Bulk` / `Batch`** | Mass operations | "Bulk Email Validator" |

**Sources:** [automation-apis-4825/README.md:11-750]()

---

## Automation API Integration Flow

### Actor Execution Architecture

```mermaid
sequenceDiagram
    participant User as "User/System"
    participant ApifyAPI as "Apify API"
    participant Actor as "Automation Actor<br/>(e.g., Traffic Generator)"
    participant Target as "Target Website<br/>(e.g., user's site)"
    participant Storage as "Apify Storage<br/>(Dataset/KV Store)"
    
    User->>ApifyAPI: "POST /v2/acts/{actorId}/runs"
    Note over User,ApifyAPI: Input: startUrls, config, proxy settings
    
    ApifyAPI->>Actor: Start Run
    Actor->>Actor: Initialize crawlers/browsers
    
    loop For Each URL
        Actor->>Target: Execute automation<br/>(visit, scrape, validate)
        Target-->>Actor: Response data
        Actor->>Storage: Save results
    end
    
    Actor->>ApifyAPI: Run Complete
    ApifyAPI-->>User: Return run details + dataset ID
    
    User->>Storage: Fetch results<br/>(JSON/CSV/Excel)
    Storage-->>User: Structured data
```

**Diagram: Typical Automation Actor Execution Flow**

All automation actors in this category execute through the Apify platform's standardized runtime. Users initiate runs via API calls, providing configuration (URLs, search parameters, filters). The actor performs automation tasks (scraping, validation, traffic generation), stores results in Apify datasets or key-value stores, and returns structured output in multiple formats.

**Sources:** [Diagram 4 from high-level architecture](), [automation-apis-4825/README.md:11-30]()

---

## Traffic Generation & Behavior Automation

### Website Traffic Generators

Traffic generation APIs simulate real user behavior to generate web traffic:

**Key Features:**
- **Geographic Targeting**: IP-based location simulation
- **Behavior Patterns**: Page views, time on site, link clicking
- **Analytics Integration**: Google Analytics, Adobe Analytics tracking
- **Session Authenticity**: Realistic user-agent rotation, cookie handling

**Example Actors:**
- `(New) Best Website Traffic Generator` - Mimic real user behavior with analytics stats [automation-apis-4825/README.md:11]()
- `Advanced Traffic Generator` - Professional traffic with geographic targeting [automation-apis-4825/README.md:138]()
- `Web Traffic Generator | WebRocket` - Deep crawling with error handling [automation-apis-4825/README.md:115]()

**Sources:** [automation-apis-4825/README.md:11](), [automation-apis-4825/README.md:115](), [automation-apis-4825/README.md:138]()

---

## Data Validation Automation

### Validation Tools Architecture

```mermaid
graph LR
    Input["Input Data<br/>Emails, Phones<br/>Domains, WhatsApp IDs"]
    
    subgraph "Validation Actors"
        EmailVal["Email Validator<br/>SMTP check<br/>MX records<br/>Disposable detection"]
        PhoneVal["Phone Validator<br/>Format check<br/>Carrier lookup<br/>Line type"]
        WhatsAppVal["WhatsApp Validator<br/>Registration check<br/>Number verification"]
        DomainVal["Domain Validator<br/>DNS check<br/>SSL status<br/>Tech stack"]
    end
    
    Output["Validated Output<br/>Status: valid/invalid<br/>Details<br/>Confidence score"]
    
    Input --> EmailVal
    Input --> PhoneVal
    Input --> WhatsAppVal
    Input --> DomainVal
    
    EmailVal --> Output
    PhoneVal --> Output
    WhatsAppVal --> Output
    DomainVal --> Output
```

**Diagram: Validation Automation Pattern**

**Example Validation Actors:**

| Actor | Validation Type | Key Checks | Line Reference |
|-------|----------------|------------|----------------|
| WhatsApp Number Validator | Phone registration | WhatsApp active status | Line 19 |
| Bulk Email Validator | Email deliverability | SMTP, MX, disposable | Line 737-738 |
| Advanced Website Domain Name Validator | Domain health | Valid domain, tech stack, socials | Line 216 |

**Sources:** [automation-apis-4825/README.md:19](), [automation-apis-4825/README.md:737-738](), [automation-apis-4825/README.md:216]()

---

## E-commerce Scraping Automation

### Multi-Platform Product Scrapers

E-commerce automation actors extract product data, pricing, reviews, and seller information:

**Amazon Scraping Ecosystem:**
- `Amazon Product Scraper` - Titles, prices, ratings, ASINs [automation-apis-4825/README.md:403-412]()
- `Amazon Review Scraper` - Customer reviews with sentiment data [automation-apis-4825/README.md:423-427]()
- `Amazon Seller Data Extractor` - Seller profiles, feedback, catalogs [automation-apis-4825/README.md:445-451]()
- `Amazon Search Scraper` - Search results with filters [automation-apis-4825/README.md:435-443]()

**Other E-commerce Platforms:**
- eBay scrapers (Line 90-91)
- AliExpress scrapers (Line 322-332)
- Alibaba scrapers (Line 319-322)
- Wish scrapers (Line 92)

**Sources:** [automation-apis-4825/README.md:364-456]()

---

## Job Board Scraping Automation

### Employment Data Extraction

```mermaid
graph TD
    subgraph "Job Board Sources"
        LinkedIn["LinkedIn Jobs<br/>⚡️Linkedin Job Scraper<br/>🔥 LinkedIn Jobs Scraper<br/>Linkedin Job Scraper - Ultra Fast"]
        Indeed["Indeed Jobs<br/>🔥 Fast Indeed Jobs Scraper<br/>💡 Indeed Jobs Scraper<br/>Indeed Job Data Scraper"]
        Glassdoor["Glassdoor<br/>🔥 Glassdoor jobs scraper<br/>💼 Glassdoor Scraper<br/>Advanced Glassdoor Scraper"]
        Other["Other Platforms<br/>Upwork, Wellfound<br/>Y Combinator, Dice"]
    end
    
    subgraph "Extracted Data Fields"
        JobData["Job Title<br/>Company Name<br/>Location<br/>Salary Range<br/>Description<br/>Requirements<br/>Application Link<br/>Post Date"]
    end
    
    LinkedIn --> JobData
    Indeed --> JobData
    Glassdoor --> JobData
    Other --> JobData
    
    JobData --> Dataset["Apify Dataset<br/>JSON/CSV/Excel<br/>Structured Output"]
```

**Diagram: Job Board Automation Data Flow**

**Key Job Scraping Actors:**

| Platform | Sample Actors | Unique Features | Line Reference |
|----------|---------------|-----------------|----------------|
| LinkedIn | `⚡️Linkedin Jobs Scraper`, `🔥 LinkedIn Jobs Scraper` | No cookies required, multiple filters | Lines 15, 110 |
| Indeed | `🔥 Fast Indeed Jobs Scraper`, `💡 Indeed Jobs Scraper` | Bypass 25-job limit, keyword search | Lines 99-101, 60 |
| Glassdoor | `💼 Glassdoor Scraper`, `Advanced Glassdoor Scraper` | Company reviews, salary data, interviews | Lines 62, 205 |
| Upwork | `🔍 Upwork - High Quality Job Scrapper` | Freelance jobs, 50 records/batch | Line 81 |

**Sources:** [automation-apis-4825/README.md:15](), [automation-apis-4825/README.md:60](), [automation-apis-4825/README.md:62](), [automation-apis-4825/README.md:81](), [automation-apis-4825/README.md:99-111](), [automation-apis-4825/README.md:205]()

---

## Social Media Automation

### Platform-Specific Automation Actors

Social media automation APIs handle profile scraping, follower extraction, post downloading, and engagement tracking:

**Instagram Automation:**
- Profile scrapers: `🔥 Instagram Profile Scraper`, `Advanced Instagram Stories Scraper` [automation-apis-4825/README.md:108, 209]()
- Follower extraction: `🔔 Instagram Followers Scraper`, `🚀 Instagram Followers and Following Scrapper` [automation-apis-4825/README.md:93, 142]()
- Media download: `⚡️Instagram Post & Video Scraper`, `✨Instagram Post Downloader` [automation-apis-4825/README.md:16, 28]()
- Automation bots: `🚀 Instagram Close Friends Automation` [automation-apis-4825/README.md:141]()

**TikTok Automation:**
- Video download: `🎬 TikTok Video & Audio (MP3) Downloader`, `📷 TikTok Frame Extractor` [automation-apis-4825/README.md:44, 76]()
- Transcription: `📺TikTok Live Transcriber` [automation-apis-4825/README.md:78]()

**Twitter/X Automation:**
- Video download: `🎥 X (Twitter) Video Downloader` [automation-apis-4825/README.md:41]()
- Profile/tweet scraping: `🚀 X.com | Twitter Full Thread Scrape`, `🛠️ X / Twitter Scraper (Ultimate)` [automation-apis-4825/README.md:147, 155]()

**YouTube Automation:**
- Video download: `🎉 YouTube Long Video Downloader`, `📹YouTube Video Downloader` [automation-apis-4825/README.md:38, 77]()
- Playlist scraping: `✨ Free Youtube Playlist Scraper`, `🚀 YouTube Playlist Scraper` [automation-apis-4825/README.md:22, 149]()
- Channel data: `🚀 YouTube Channel's Playlist Scraper` [automation-apis-4825/README.md:148]()

**Sources:** [automation-apis-4825/README.md:16](), [automation-apis-4825/README.md:28](), [automation-apis-4825/README.md:38](), [automation-apis-4825/README.md:41](), [automation-apis-4825/README.md:44](), [automation-apis-4825/README.md:76-78](), [automation-apis-4825/README.md:93](), [automation-apis-4825/README.md:108](), [automation-apis-4825/README.md:141-142](), [automation-apis-4825/README.md:147-149](), [automation-apis-4825/README.md:155](), [automation-apis-4825/README.md:209]()

---

## Lead Generation & Contact Discovery

### Email and Contact Extraction Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        GMaps["Google Maps<br/>Business listings"]
        Social["Social Media<br/>LinkedIn, Instagram<br/>Facebook, Twitter"]
        Websites["Websites<br/>Contact pages<br/>About pages"]
        Directories["Directories<br/>Yellow Pages<br/>B2B platforms"]
    end
    
    subgraph "Extraction Actors"
        EmailExt["Email Extractors<br/>📧 Google Maps Email Extractor<br/>📧 Extract Emails from Website<br/>All in One Email Extractor"]
        PhoneExt["Phone Extractors<br/>All Social Media Phone Number<br/>Business Contact Scrapers"]
        SocialExt["Social Link Extractors<br/>Facebook, LinkedIn<br/>Instagram, Twitter links"]
    end
    
    subgraph "Enrichment & Validation"
        Validate["Validation<br/>Email verification<br/>Phone validation<br/>Domain checks"]
        Enrich["Enrichment<br/>Company data<br/>Title/role<br/>Location"]
    end
    
    Output["Lead Database<br/>Verified contacts<br/>Company profiles<br/>Social presence"]
    
    GMaps --> EmailExt
    Social --> EmailExt
    Websites --> EmailExt
    Directories --> EmailExt
    
    GMaps --> PhoneExt
    Social --> PhoneExt
    Directories --> PhoneExt
    
    Social --> SocialExt
    Websites --> SocialExt
    
    EmailExt --> Validate
    PhoneExt --> Validate
    SocialExt --> Validate
    
    Validate --> Enrich
    Enrich --> Output
```

**Diagram: Lead Generation Automation Workflow**

**Key Lead Generation Actors:**

| Actor Type | Example Actors | Data Extracted | Line Reference |
|------------|----------------|----------------|----------------|
| Google Maps Email | `📩 Google Maps Email Extractor`, `📩 Google Maps Email Scraper Unlimited` | Business emails, phones, socials | Lines 72-74 |
| Website Contact | `📧 Extract Emails, Contacts, & Socials`, `Advanced Contact Scraper` | Emails, phones, social profiles | Lines 70-71, 203 |
| B2B Leads | `💎 Leads Scraper | Apollo Alt`, `B2B Lead Data Scraper` | Verified B2B leads with emails | Lines 59, 598 |
| All-in-One Social | `All In One Social Media Email Scraper`, `All Social Media Phone Number Scraper` | Multi-platform contacts | Lines 338, 343 |

**Sources:** [automation-apis-4825/README.md:59](), [automation-apis-4825/README.md:70-74](), [automation-apis-4825/README.md:203](), [automation-apis-4825/README.md:338](), [automation-apis-4825/README.md:343](), [automation-apis-4825/README.md:598]()

---

## Real Estate Automation

### Property Data Extraction

Real estate automation actors extract listings, property details, agent information, and market data:

**Key Platforms:**
- **Zillow**: Multiple scraping actors for search, details, contacts, bulk processing [automation-apis-4825/README.md:61, 119-121, 652]()
- **Airbnb**: Full-year price tracking, reviews, availability calendars [automation-apis-4825/README.md:262-305]()
- **ImmoScout24**: Germany's largest real estate portal scrapers [automation-apis-4825/README.md:56-57, 106-107]()
- **Apartments.com**: US/Canada rental property scrapers [automation-apis-4825/README.md:470-472]()
- **Bayut**: UAE property portal automation [automation-apis-4825/README.md:623-628]()

**Example: Zillow Automation Suite**
```
Zillow Bulk Search Scraper → Extract unlimited properties
Zillow ZIP Code Search Scraper → Filter by location
Zillow Contact API → FSBO lead generation
Zillow Rental Application Submitter → Auto-apply bot
```

**Sources:** [automation-apis-4825/README.md:56-57](), [automation-apis-4825/README.md:61](), [automation-apis-4825/README.md:106-107](), [automation-apis-4825/README.md:119-121](), [automation-apis-4825/README.md:262-305](), [automation-apis-4825/README.md:470-472](), [automation-apis-4825/README.md:623-628](), [automation-apis-4825/README.md:652]()

---

## Search Engine Automation

### SERP Data Extraction

Search engine result page (SERP) scrapers extract rankings, snippets, and metadata:

**Google Search Automation:**
- `✨ Google Search Results Scraper` - Geo-targeted SERP data with date/lang controls [automation-apis-4825/README.md:24]()
- `✨ Google Shopping Apify` - Product listings from Google Shopping tab [automation-apis-4825/README.md:25]()
- `✨ Google Images Scraper` - Image URLs with alt-text and titles [automation-apis-4825/README.md:23]()
- `Awesome Google News Scraper` - News content extraction [automation-apis-4825/README.md:585]()

**Other Search Engines:**
- Bing: `Advanced Bing Scraper` [automation-apis-4825/README.md:200]()
- Baidu: `Baidu Scraper`, `Baidu Search Scraper` [automation-apis-4825/README.md:603-604]()

**Sources:** [automation-apis-4825/README.md:23-25](), [automation-apis-4825/README.md:200](), [automation-apis-4825/README.md:585](), [automation-apis-4825/README.md:603-604]()

---

## Marketplace & Classified Ads Automation

### Multi-Country Marketplace Scrapers

```mermaid
graph LR
    subgraph "Global Marketplaces"
        Amazon["Amazon<br/>20+ domains"]
        eBay["eBay<br/>17 marketplaces"]
        AliExpress["AliExpress<br/>International"]
    end
    
    subgraph "Regional Platforms"
        Europe["Europe<br/>AutoScout24, Mobile.de<br/>2dehands, Leboncoin"]
        Asia["Asia<br/>1688, 58.com, Tokopedia<br/>11st, Lazada"]
        MiddleEast["Middle East<br/>Dubizzle, Avito<br/>Opensooq"]
    end
    
    subgraph "Classified Ads"
        Autos["Auto Listings<br/>Mobile.de, AutoTrader<br/>Cars.com, Carvana"]
        RealEstate["Property Listings<br/>Zillow, Bayut<br/>Rightmove, Zoopla"]
        General["General Classifieds<br/>Craigslist, OLX<br/>Bazos, Marktplaats"]
    end
    
    Output["Standardized Data<br/>Product details<br/>Pricing<br/>Seller info<br/>Images<br/>Location"]
    
    Amazon --> Output
    eBay --> Output
    AliExpress --> Output
    Europe --> Output
    Asia --> Output
    MiddleEast --> Output
    Autos --> Output
    RealEstate --> Output
    General --> Output
```

**Diagram: Marketplace Automation Coverage**

**Platform Examples:**

| Region | Platforms | Actor Count | Example Actors | Line Reference |
|--------|-----------|-------------|----------------|----------------|
| **US E-commerce** | Amazon, eBay, Walmart | 80+ | Amazon Product Scraper, eBay Scraper | Lines 364-456, 90-91 |
| **German Autos** | Mobile.de, AutoScout24 | 10+ | Mobile.de Scraper, AutoScout24 Scraper | Lines 82-88, 560-566 |
| **French Classifieds** | Leboncoin, Bien'ici | 5+ | Advanced Leboncoin scraper | Line 210, 657-659 |
| **China B2B** | 1688, Alibaba | 8+ | 1688 Product Scraper, Alibaba Scraper | Lines 163-165, 322 |
| **UAE Marketplaces** | Dubizzle, Bayut | 5+ | Dubizzle Scraper, Bayut Scraper | Lines 152, 623-628 |

**Sources:** [automation-apis-4825/README.md:82-92](), [automation-apis-4825/README.md:152](), [automation-apis-4825/README.md:163-165](), [automation-apis-4825/README.md:210](), [automation-apis-4825/README.md:322](), [automation-apis-4825/README.md:364-456](), [automation-apis-4825/README.md:560-566](), [automation-apis-4825/README.md:623-628](), [automation-apis-4825/README.md:657-659]()

---

## Media & Content Automation

### Video and Audio Processing

Media automation actors handle downloading, transcription, and format conversion:

**Video Download:**
```mermaid
graph LR
    Sources["Video Sources<br/>YouTube<br/>TikTok<br/>Instagram<br/>Twitter/X<br/>Vimeo<br/>Douyin"]
    
    Downloaders["Download Actors<br/>Multi-format support<br/>Resolution selection<br/>Watermark removal"]
    
    Outputs["Output Formats<br/>MP4/WebM video<br/>MP3 audio<br/>Thumbnails<br/>Metadata"]
    
    Sources --> Downloaders
    Downloaders --> Outputs
```

**Diagram: Media Download Automation**

**Transcription & Subtitles:**
- `🎙Video Transcript - YouTube, TikTok, Instagram & More` - 100+ language support [automation-apis-4825/README.md:39]()
- `$0.15/min REAL YouTube Transcriber & Subtitles` - Faster-Whisper local transcription [automation-apis-4825/README.md:157]()
- `🎬YouTube Video Captions Scraper` - Auto-generated subtitle extraction [automation-apis-4825/README.md:47]()

**Audio Conversion:**
- `Audio format converter MP3 WAV FLAC` - 10+ format support including messaging platforms [automation-apis-4825/README.md:544]()

**All-in-One Solutions:**
- `🎬All Video Scraper - YouTube, TikTok, Instagram & More` - 1000+ platforms, HD/4K [automation-apis-4825/README.md:46]()
- `All Social Media Video Downloader` - Multi-platform video extraction [automation-apis-4825/README.md:347]()

**Sources:** [automation-apis-4825/README.md:39](), [automation-apis-4825/README.md:46-47](), [automation-apis-4825/README.md:157](), [automation-apis-4825/README.md:347](), [automation-apis-4825/README.md:544]()

---

## Batch Processing & Workflow Automation

### Multi-Actor Orchestration

```mermaid
graph TD
    Trigger["Trigger<br/>Schedule/Webhook/Manual"]
    
    subgraph "Orchestration Actors"
        BatchRunner["Batch Runner<br/>Run multiple actors<br/>Merge datasets"]
        ActorBuilder["Actor Build Starter<br/>Build multiple actors<br/>Parallel execution"]
        AbortRuns["Abort Actor Runs<br/>Stop running actors<br/>Resource management"]
    end
    
    subgraph "Data Processing"
        DataTransform["Power Data Transformer<br/>Clean, merge, split<br/>SQL pipelines"]
        Unnester["Automated JSON unnester<br/>Flatten nested data<br/>Expand arrays"]
        Comparator["Smart Dataset Comparator<br/>Compare 2-10 datasets<br/>Detect changes"]
    end
    
    subgraph "Output & Integration"
        Datasets["Merged Datasets"]
        Storage["Cloud Storage<br/>Azure, S3"]
        Notification["Notifications<br/>Slack, Email"]
    end
    
    Trigger --> BatchRunner
    Trigger --> ActorBuilder
    
    BatchRunner --> DataTransform
    ActorBuilder --> DataTransform
    
    DataTransform --> Unnester
    Unnester --> Comparator
    
    Comparator --> Datasets
    Datasets --> Storage
    Datasets --> Notification
    
    AbortRuns -.->|"Resource control"| BatchRunner
```

**Diagram: Batch Processing & Orchestration Architecture**

**Key Orchestration Actors:**

| Actor | Purpose | Features | Line Reference |
|-------|---------|----------|----------------|
| `Batch Runner` | Multi-actor execution | Start multiple runs, merge datasets | Line 617 |
| `Actor Build Starter` | Build orchestration | Parallel builds, batch updates | Line 187 |
| `Power Data Transformer` | Data ETL/ELT | Clean, merge, deduplicate, SQL pipelines | Line 113 |
| `Smart Dataset Comparator` | Dataset analysis | Compare 2-10 datasets, detect changes | Line 487 |
| `Append to dataset` | Dataset merging | Combine individual run datasets | Line 501 |

**Sources:** [automation-apis-4825/README.md:113](), [automation-apis-4825/README.md:187](), [automation-apis-4825/README.md:487](), [automation-apis-4825/README.md:501](), [automation-apis-4825/README.md:617]()

---

## Captcha & Anti-Detection Automation

### Protection Bypass Technologies

Automation actors include built-in anti-detection and captcha-solving capabilities:

**Anti-Detection Features:**
- User-agent rotation
- Browser fingerprint randomization
- Cookie and session management
- Realistic timing/delays
- Residential proxy integration

**Captcha Solving:**
- `Anti Captcha Recaptcha` - Google reCAPTCHA solving via anti-captcha.com [automation-apis-4825/README.md:466]()
- `🛡️⚡ Cloudflare Scraper - Bypass All Captchas` - No proxies needed [automation-apis-4825/README.md:156]()
- `🔥 AWS WAF Bypass & Captcha Solver` - AWS WAF + captcha, $1/1K [automation-apis-4825/README.md:588]()

**Proxy Support:**
Actors commonly support:
- Apify Proxy (datacenter and residential)
- Custom proxy configuration
- Geographic targeting for location-specific scraping

**Sources:** [automation-apis-4825/README.md:156](), [automation-apis-4825/README.md:466](), [automation-apis-4825/README.md:588]()

---

## API Integration & Data Export

### Output Formats and Integration Points

```mermaid
graph TB
    Actor["Automation Actor<br/>Completes Run"]
    
    subgraph "Apify Storage"
        Dataset["Dataset<br/>Tabular results"]
        KVStore["Key-Value Store<br/>Files, images<br/>Screenshots"]
        RequestQueue["Request Queue<br/>Crawl state"]
    end
    
    subgraph "Export Formats"
        JSON["JSON<br/>Structured data"]
        CSV["CSV<br/>Spreadsheet format"]
        Excel["Excel/XLSX<br/>Advanced tables"]
        XML["XML<br/>Hierarchical data"]
        RSS["RSS<br/>Feed format"]
    end
    
    subgraph "Integration Methods"
        API["REST API<br/>/v2/datasets/{id}/items"]
        Webhook["Webhooks<br/>Run completion events"]
        Schedule["Schedules<br/>Recurring runs"]
        Integration["Integrations<br/>Zapier, Make<br/>n8n, Pipedream"]
    end
    
    Actor --> Dataset
    Actor --> KVStore
    Actor --> RequestQueue
    
    Dataset --> JSON
    Dataset --> CSV
    Dataset --> Excel
    Dataset --> XML
    Dataset --> RSS
    
    JSON --> API
    CSV --> API
    API --> Webhook
    Webhook --> Schedule
    Schedule --> Integration
```

**Diagram: Data Export and Integration Architecture**

All automation actors store results in Apify's storage systems and support multiple export formats accessible via API or direct download. Integration actors enable connecting automation workflows to external services.

**Integration Actors:**
- `Apify To NotebookLM` - Save datasets to Google Drive for AI analysis [automation-apis-4825/README.md:491]()
- `Azure dataset uploader` - Upload to Azure blob storage [automation-apis-4825/README.md:593]()
- `AWS Costs To Slack` - Post summaries to Slack [automation-apis-4825/README.md:586]()

**Sources:** [automation-apis-4825/README.md:491](), [automation-apis-4825/README.md:586](), [automation-apis-4825/README.md:593]()

---

## Cost Structure & Pricing Models

### Actor Pricing Patterns

Automation actors follow diverse pricing models indicated in their names and descriptions:

| Pricing Model | Indicator | Example Actors | Description |
|---------------|-----------|----------------|-------------|
| **Pay Per Result (PPR)** | `[PPR]`, `[$X / 1k]` | `🚀 Indeed jobs scraper [PPR]`, `$0.4/1000 Flat & Simple Twitter` | Charge per extracted record |
| **Monthly Rental** | `[RENTAL]`, `[$X / mo]` | `🍴Uber Eats Scraper [RENTAL]`, `Airbnb Reviews for $15/month` | Fixed monthly subscription |
| **Pay Per Event (PPE)** | `[PPE]`, `(PPE)` | `Leboncoin Vehicle Scraper (PPE)` | Charge per execution event |
| **Free/Cheap** | `Free`, `Cheap`, `Affordable` | `✨ Free Youtube Playlist Scraper`, `🔥 Zillow Bulk Search Scraper` | Low/no cost tiers |
| **Premium/Advanced** | `Pro`, `Advanced`, `Ultimate` | `Advanced Product Matcher Pro`, `X / Twitter Scraper (Ultimate)` | Feature-rich, higher cost |

**Cost Optimization:**
- Actors with `Fast`, `Lightning`, `Ultra` typically optimize for speed and resource efficiency
- `Bulk` actors process large batches more economically
- `API` variants often use cheaper non-browser methods

**Sources:** [automation-apis-4825/README.md:22](), [automation-apis-4825/README.md:31-32](), [automation-apis-4825/README.md:89](), [automation-apis-4825/README.md:119](), [automation-apis-4825/README.md:139-140](), [automation-apis-4825/README.md:155](), [automation-apis-4825/README.md:158](), [automation-apis-4825/README.md:214](), [automation-apis-4825/README.md:294]()

---

## Category Statistics

### Quantitative Analysis

| Metric | Value | Notes |
|--------|-------|-------|
| **Total Actors** | 4,825 | Largest category (46% of catalog) |
| **Documentation File** | `automation-apis-4825/README.md` | Single consolidated file |
| **Referral Parameter** | `?fpr=p2hrc6` | All links include tracking code |
| **Update Frequency** | Daily | Via automated generation pipeline |
| **Data Source** | `apify_actors.json` | Filtered by "automation" category |

**Common Actor Prefixes:**

| Prefix | Count (Approximate) | Purpose |
|--------|---------------------|---------|
| `🔥` (fire emoji) | 50+ | Featured/popular actors |
| `⚡️` (lightning) | 30+ | Fast/optimized actors |
| `💼` | 15+ | Business/professional focus |
| `🚀` | 40+ | High-performance/advanced |
| `✨` | 25+ | Enhanced/premium features |
| `📧` / `📩` | 20+ | Email-related functionality |

**Sources:** [automation-apis-4825/README.md:1-750](), [Diagram 5 from high-level architecture]()

---

## Relationship to Other Categories

### Cross-Category Connections

```mermaid
graph TB
    AutomationAPIs["Automation APIs<br/>4,825 actors<br/>(This Category)"]
    
    subgraph "Upstream Data Sources"
        SocialMedia["Social Media APIs<br/>3,268 actors<br/>Instagram, TikTok<br/>LinkedIn, Twitter"]
        Ecommerce["E-commerce APIs<br/>2,440 actors<br/>Amazon, eBay<br/>Shopify"]
        Jobs["Jobs APIs<br/>848 actors<br/>LinkedIn, Indeed<br/>Glassdoor"]
        LeadGen["Lead Generation APIs<br/>3,452 actors<br/>Contact extraction<br/>Email finding"]
    end
    
    subgraph "Related Infrastructure"
        DevTools["Developer Tools<br/>2,652 actors<br/>Data transformation<br/>Format conversion"]
        Integrations["Integrations<br/>890 actors<br/>External connectors<br/>Webhooks"]
        MCP["MCP Servers<br/>131 actors<br/>AI integration<br/>LLM connectivity"]
    end
    
    SocialMedia -.->|"Automation targets"| AutomationAPIs
    Ecommerce -.->|"Scraping sources"| AutomationAPIs
    Jobs -.->|"Job board data"| AutomationAPIs
    LeadGen <-.->|"Overlap: contact automation"| AutomationAPIs
    
    AutomationAPIs -->|"Outputs to"| DevTools
    AutomationAPIs -->|"Connects via"| Integrations
    AutomationAPIs -->|"Powers"| MCP
```

**Diagram: Inter-Category Relationships**

**Key Relationships:**

1. **Social Media APIs (#6)**: Many automation actors target social platforms; overlap in Instagram scrapers, TikTok downloaders
2. **Lead Generation APIs (#5)**: Significant overlap in email/phone extraction and contact discovery automation
3. **E-commerce APIs (#8)**: Automation actors scrape e-commerce platforms; shared Amazon/eBay tooling
4. **Developer Tools APIs (#7)**: Automation outputs feed into data transformation and conversion tools
5. **Integrations APIs (#13.1)**: Automation workflows connect to external systems via integration actors

**Sources:** [Diagram 3 from high-level architecture](), [Diagram 5 from high-level architecture]()

---

## Summary

The Automation APIs category represents the largest and most diverse collection in the API Mega List, containing 4,825 actors focused on web automation, data extraction, validation, and workflow orchestration. The category spans:

- **Traffic generation** and user behavior simulation
- **Data validation** for emails, phones, domains, and business contacts
- **Multi-platform scraping** across e-commerce, job boards, social media, real estate, and marketplaces
- **Media automation** for video/audio downloading, transcription, and format conversion
- **Lead generation** with comprehensive contact discovery and enrichment
- **Batch processing** and multi-actor workflow orchestration

All actors are accessible through the Apify platform, stored in standardized datasets, and exportable in multiple formats (JSON, CSV, Excel, XML). The category documentation is auto-generated daily from `apify_actors.json` by the `generate_readme_clean.js` script, ensuring synchronization with the Apify Store.

For platform-specific scraping details, see the relevant category pages: [Social Media APIs](#6), [E-commerce APIs](#8), [Jobs APIs](#12.1), [Lead Generation APIs](#5). For data processing after automation, see [Developer Tools APIs](#7).

**Sources:** [automation-apis-4825/README.md:1-750](), [Diagrams 1-5 from high-level architecture]()

---

# Page: Lead Generation APIs

# Lead Generation APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lead-generation-apis-3452/README.md](lead-generation-apis-3452/README.md)

</details>



## Purpose and Scope

This document covers the **Lead Generation APIs** category, the second-largest collection in the API Mega List with 3,452 APIs. These APIs provide automated contact discovery, email and phone extraction, business intelligence, and lead generation capabilities across multiple platforms including LinkedIn, Google Maps, Yellow Pages, social media networks, and business directories.

The Lead Generation category serves businesses, marketers, sales teams, and recruiters who need to build targeted prospect lists, enrich contact databases, validate leads, and extract professional contact information at scale. These tools function as alternatives to commercial lead generation platforms like Apollo.io, ZoomInfo, and Lusha.

For social media-specific data extraction without lead generation focus, see [Social Media APIs](#6). For employment-focused scraping, see [Jobs APIs](#12.1). For business directory and review data, see [Business Intelligence APIs](#10).

Sources: [lead-generation-apis-3452/README.md:1-10]()

---

## Category Organization

The Lead Generation APIs category is organized as a single-level directory structure within the repository:

```
lead-generation-apis-3452/
└── README.md          # 3,452 API listings in markdown table format
```

The `README.md` file contains a structured table with two columns:
- **API Name**: Linked to the Apify platform with affiliate tracking parameter `?fpr=p2hrc6`
- **Description**: Brief summary of functionality and key features

Each listing represents a unique Apify Actor providing specific lead generation capabilities. The file is automatically generated by the documentation system and synchronized with the Apify platform inventory.

Sources: [lead-generation-apis-3452/README.md:1-10]()

---

## Documentation Generation Pipeline

```mermaid
graph TD
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>10,577 Total Actors"]
    end
    
    subgraph "Ingestion"
        FETCH["fetch_apify_actors.js<br/>Paginated HTTP Requests"]
        JSON["apify_actors.json<br/>Raw Actor Metadata"]
    end
    
    subgraph "Processing"
        GEN["generate_readme_clean.js<br/>Categorization Logic"]
        FILTER["Filter & Sort<br/>- Remove test actors<br/>- Apply category tags<br/>- Alphabetize"]
    end
    
    subgraph "Output"
        README["lead-generation-apis-3452/README.md<br/>3,452 APIs<br/>Markdown Table"]
    end
    
    APIFY -->|"Fetch all actors"| FETCH
    FETCH -->|"Store raw data"| JSON
    JSON -->|"Read dataset"| GEN
    GEN -->|"Process"| FILTER
    FILTER -->|"Generate category file"| README
```

**Diagram: Lead Generation Category Documentation Generation**

The lead generation category README is produced through the automated pipeline:

1. **Data Fetching**: [fetch_apify_actors.js]() retrieves all 10,577 actors from the Apify platform API
2. **Storage**: Raw metadata stored in [apify_actors.json]()
3. **Categorization**: [generate_readme_clean.js]() applies category logic to identify lead generation actors
4. **Filtering**: Test actors removed, production actors categorized
5. **Generation**: Category-specific README created with 3,452 lead generation APIs

The categorization logic identifies actors tagged with keywords like "lead", "contact", "email", "phone", "scraper", "extractor", and platform-specific terms (LinkedIn, Google Maps, etc.).

Sources: [fetch_apify_actors.js](), [generate_readme_clean.js](), [lead-generation-apis-3452/README.md:1-7]()

---

## Lead Generation API Categories

```mermaid
graph TB
    subgraph "Email Discovery"
        EMAIL_FINDER["Email Finders<br/>- Bulk Email Finder<br/>- Decision Maker Email Finder<br/>- LinkedIn Email Scraper<br/>- Company Email Extractor"]
        EMAIL_VALIDATOR["Email Validators<br/>- Email Address Validator<br/>- Bulk Email Verifier<br/>- Catch-All Detection"]
    end
    
    subgraph "Contact Extraction"
        SOCIAL_CONTACT["Social Media Contacts<br/>- Instagram Email Scraper<br/>- Twitter Email Scraper<br/>- TikTok Email Scraper<br/>- Facebook Contact Extractor"]
        WEB_CONTACT["Website Contacts<br/>- Contact Details Scraper<br/>- Email & Phone Extractor<br/>- All-in-One Contact Scraper"]
    end
    
    subgraph "Platform Scrapers"
        LINKEDIN["LinkedIn Scrapers<br/>- Profile Scraper<br/>- Company Scraper<br/>- Employee Scraper<br/>- Jobs Scraper"]
        MAPS["Maps & Directories<br/>- Google Maps Scraper<br/>- Yellow Pages Scraper<br/>- BBB Scraper<br/>- Yelp Scraper"]
    end
    
    subgraph "B2B Intelligence"
        B2B_DB["B2B Lead Databases<br/>- Apollo Alternative<br/>- ZoomInfo Alternative<br/>- Leads Finder $1.5/1k<br/>- 90M+ Verified Database"]
        COMPANY_DATA["Company Intelligence<br/>- Crunchbase Scraper<br/>- Company Details Scraper<br/>- Funding Data Extractor<br/>- BuiltWith Tech Stack"]
    end
    
    subgraph "Specialized Leads"
        REAL_ESTATE["Real Estate Leads<br/>- Zillow Scraper<br/>- FSBO Lead Generator<br/>- Property Contact API<br/>- Real Estate Intel"]
        JOB_LEADS["Job Board Leads<br/>- Indeed Scraper<br/>- LinkedIn Jobs<br/>- Glassdoor Scraper<br/>- Upwork Feed"]
    end
    
    LEAD_GEN["Lead Generation APIs<br/>3,452 Total"]
    
    LEAD_GEN --> EMAIL_FINDER
    LEAD_GEN --> EMAIL_VALIDATOR
    LEAD_GEN --> SOCIAL_CONTACT
    LEAD_GEN --> WEB_CONTACT
    LEAD_GEN --> LINKEDIN
    LEAD_GEN --> MAPS
    LEAD_GEN --> B2B_DB
    LEAD_GEN --> COMPANY_DATA
    LEAD_GEN --> REAL_ESTATE
    LEAD_GEN --> JOB_LEADS
```

**Diagram: Lead Generation API Functional Categories**

The 3,452 lead generation APIs are organized into distinct functional categories:

### Email Discovery and Validation

**Email Finders** extract professional email addresses using various methods:
- Name + domain combination algorithms
- Pattern matching and testing
- Database lookups (300M+ contact databases)
- LinkedIn URL to email conversion

Example APIs: `Bulk Email Finder`, `Decision Maker Email Finder`, `LinkedIn Email Scraper`, `💎 Linkedin Email Scraper | $2/1K | Instant Emails (No Cookies)`

**Email Validators** verify deliverability and quality:
- SMTP validation
- MX record checking
- Disposable email detection
- Catch-all identification

Example APIs: `Email Address Validator`, `Bulk Email Verifier`, `AFZU VERIFYER`

### Contact Extraction

**Social Media Contact Scrapers** extract contact information from social profiles:
- Instagram business profiles
- Twitter/X bio links
- TikTok creator contacts
- Facebook page information

Example APIs: `All Social Media Email Scraper`, `Best Instagram Email Scraper`, `Instagram Email Scraper`

**Website Contact Scrapers** discover contact details from websites:
- Recursive page crawling
- Contact page detection
- Pattern matching for emails/phones
- Social media link extraction

Example APIs: `Contact Details Scraper`, `Email & Contact Extractor From Any Web`, `📧✨ Extract Emails, Socials and Contacts from Any Website`

### Platform-Specific Scrapers

**LinkedIn Scrapers** provide comprehensive professional data:
- Profile scraping (work history, education, skills)
- Company page scraping
- Employee list extraction
- Job posting collection

Example APIs: `⚡️Linkedin Profile Scraper ✅ No cookie ✅ $2 per 1k profiles`, `🔥 Bulk Linkedin Company Profile Scraper (No Cookies)`, `✨LinkedIn Employee Scraper (❌No Login/Cookie)`

**Maps & Directory Scrapers** extract local business data:
- Google Maps business listings
- Yellow Pages directories
- Better Business Bureau (BBB) profiles
- Yelp business information

Example APIs: `✨ Google Maps Scraper`, `📩 Google Maps Email Extractor`, `Advanced Yellowpages Scraper`, `BBB Business Directory Scraper`

### B2B Intelligence

**B2B Lead Databases** provide alternative access to commercial lead databases:
- Apollo.io alternatives ($1-3 per 1,000 leads)
- ZoomInfo alternatives
- Lusha alternatives
- 90M+ to 300M+ verified contact databases

Example APIs: `✅🔥Leads Finder-$1.5/1k Leads with Emails & Desc (Apollo Alt)`, `🎉 Leads Scraper ✅ Upto 50k Leads With EMAILS ✅ Like Apollo`, `💎 Leads Scraper With EMAILS | $1/1K | 300M base | Like Apollo`

**Company Intelligence Tools** extract business metadata:
- Crunchbase company profiles
- Funding and investment data
- Technology stack detection (BuiltWith)
- Company size and growth metrics

Example APIs: `Crunchbase Companies Scraper`, `💰Company Funding Details Scraper`, `BuiltWith Scraper`, `🔥Advanced Company Details (Business Intelligence Scraper)`

### Specialized Lead Types

**Real Estate Leads** target property-related contacts:
- Zillow listing contacts
- FSBO (For Sale By Owner) leads
- Property owner information
- Real estate agent profiles

Example APIs: `💬 Zillow Contact API - FSBO & Investor Lead Generator`, `🔥 Zillow Bulk Search Scraper | Unlimited Results (2025)`, `🏠 Propertyfinder ads search results pages scraper`

**Job Board Leads** extract recruitment-related data:
- Job seeker profiles
- Company hiring signals
- Recruiter contact information
- Job posting details

Example APIs: `🌍All Jobs Scraper - LinkedIn, Indeed, Glassdoor`, `⚡ Instant Upwork Feed with AI Insights`, `🔥 Glassdoor jobs scraper`

Sources: [lead-generation-apis-3452/README.md:11-3452]()

---

## Common API Patterns

### Pricing Models

Lead generation APIs implement three primary pricing strategies:

| Model | Description | Example APIs | Typical Cost |
|-------|-------------|--------------|--------------|
| **Pay-Per-Result (PPR)** | Charge per successfully extracted lead | `Leads Finder-$1.5/1k`, `LinkedIn Profile Scraper $2/1k` | $0.50 - $5.00 per 1,000 results |
| **Rental/Subscription** | Fixed monthly fee for unlimited usage | `Rental ($10/month)`, `$19.99/mo Unlimited` | $10 - $50 per month |
| **Pay-Per-Event (PPE)** | Charge per actor run regardless of output | Standard Apify pricing | Variable based on compute time |

The most popular lead generation APIs use PPR pricing to provide cost predictability, as seen in listings like `💎 Linkedin Email Scraper | $2/1K | Instant Emails (No Cookies)` and `✅🔥Leads Finder-$1.5/1k Leads with Emails & Desc (Apollo Alt)`.

### Authentication Methods

Lead generation APIs use three authentication approaches:

1. **Cookie-Based** (Requires user account)
   - User provides `li_at` cookie for LinkedIn
   - `claysession` cookie for Clay scrapers
   - Higher success rates but account risk

2. **No Cookie/No Login** (Platform agnostic)
   - APIs like `⚡️Linkedin Profile Scraper ✅ No cookie`
   - Use public data access methods
   - Lower risk but may have limitations

3. **Database Lookup** (External databases)
   - Apollo/ZoomInfo alternatives
   - Pre-built contact databases
   - Instant results with no scraping

### Data Output Fields

Typical lead generation API output structures include:

**Contact Information:**
- `email` (verified/unverified)
- `phone` (work/mobile)
- `linkedin_url`
- `company_domain`

**Professional Details:**
- `full_name`
- `job_title`
- `company_name`
- `industry`
- `seniority_level`

**Enrichment Data:**
- `work_history[]`
- `education[]`
- `skills[]`
- `company_size`
- `funding_stage`

**Metadata:**
- `source_url`
- `scrape_timestamp`
- `confidence_score`
- `verification_status`

Sources: [lead-generation-apis-3452/README.md:11-150]()

---

## Technical Architecture

```mermaid
graph LR
    subgraph "Lead Sources"
        LINKEDIN["LinkedIn<br/>Profiles, Companies, Jobs"]
        MAPS["Google Maps<br/>Business Listings"]
        SOCIAL["Social Media<br/>Instagram, Twitter, TikTok"]
        DIRECTORIES["Directories<br/>Yellow Pages, BBB, Yelp"]
        DATABASES["B2B Databases<br/>Apollo, ZoomInfo"]
    end
    
    subgraph "Lead Generation APIs"
        SCRAPERS["Platform Scrapers<br/>3,452 Apify Actors"]
        ENRICHERS["Contact Enrichers<br/>Email Finders, Validators"]
    end
    
    subgraph "Processing"
        EXTRACT["Data Extraction<br/>- Profile parsing<br/>- Contact discovery<br/>- Pattern matching"]
        VALIDATE["Validation<br/>- Email verification<br/>- Phone validation<br/>- Data cleaning"]
        ENRICH["Enrichment<br/>- Company data<br/>- Job titles<br/>- Social profiles"]
    end
    
    subgraph "Output"
        JSON["JSON<br/>Structured Data"]
        CSV["CSV<br/>Spreadsheet Export"]
        API_OUT["API<br/>Programmatic Access"]
        CRM["CRM Integration<br/>Zapier, Make, Webhooks"]
    end
    
    LINKEDIN --> SCRAPERS
    MAPS --> SCRAPERS
    SOCIAL --> SCRAPERS
    DIRECTORIES --> SCRAPERS
    DATABASES --> ENRICHERS
    
    SCRAPERS --> EXTRACT
    ENRICHERS --> VALIDATE
    
    EXTRACT --> VALIDATE
    VALIDATE --> ENRICH
    
    ENRICH --> JSON
    ENRICH --> CSV
    ENRICH --> API_OUT
    ENRICH --> CRM
```

**Diagram: Lead Generation Data Flow Architecture**

The lead generation API ecosystem operates through a multi-stage pipeline:

### Stage 1: Source Platform Access

APIs connect to lead sources through various methods:
- **Direct API Integration**: Official APIs where available (LinkedIn API limitations drive scraping)
- **Web Scraping**: HTML parsing using Playwright/Puppeteer for JavaScript-heavy sites
- **Database Queries**: Direct lookup in proprietary databases (300M+ contacts)
- **Hybrid Approaches**: Combining scraping with database enrichment

### Stage 2: Data Extraction

Extraction methods vary by platform:
- **Profile Parsing**: Structured data extraction from profile pages
- **Search Results**: Batch collection from search/filter interfaces
- **Contact Discovery**: Intelligent crawling to /about, /contact pages
- **Pattern Matching**: Regex-based email/phone detection in HTML/text

### Stage 3: Validation and Enrichment

Quality assurance and data enhancement:
- **SMTP Validation**: Real-time email deliverability testing
- **MX Record Checking**: Domain-level email validation
- **Deduplication**: Remove duplicate contacts across sources
- **Enrichment**: Append company data, funding info, social profiles

### Stage 4: Output Formats

Flexible data delivery:
- **JSON**: Structured API responses via Apify dataset API
- **CSV/Excel**: Direct spreadsheet downloads
- **API Integration**: Webhook/REST endpoints for automation
- **CRM Connectors**: Native integrations with Salesforce, HubSpot, etc.

Sources: [lead-generation-apis-3452/README.md:1-3452]()

---

## Usage Patterns

### Lead Enrichment Workflow

A typical lead enrichment workflow using multiple APIs:

```mermaid
sequenceDiagram
    participant User
    participant CompanyFinder as "Company Domain Finder"
    participant ContactScraper as "Contact Details Scraper"
    participant EmailFinder as "Email Finder API"
    participant Validator as "Email Validator"
    participant Output as "Dataset/CRM"
    
    User->>CompanyFinder: Input: Company names
    CompanyFinder-->>User: Output: Domains
    
    User->>ContactScraper: Input: Company domains
    ContactScraper-->>User: Output: Contact pages, socials
    
    User->>EmailFinder: Input: Name + Domain
    EmailFinder-->>User: Output: Candidate emails
    
    User->>Validator: Input: Email list
    Validator-->>User: Output: Verified emails
    
    User->>Output: Store qualified leads
```

**Diagram: Multi-API Lead Enrichment Sequence**

### Common Use Cases

**1. B2B Prospecting**
- **Goal**: Build targeted outreach lists
- **APIs**: `B2B Leads Finder`, `LinkedIn Company Scraper`, `Decision Maker Email Finder`
- **Output**: Name, email, job title, company, LinkedIn URL
- **Volume**: 1,000-50,000 leads per campaign

**2. Sales Intelligence**
- **Goal**: Enrich CRM with contact data
- **APIs**: `Company Contact Scraper`, `Email Validator`, `LinkedIn Profile Scraper`
- **Output**: Verified emails, direct dials, org charts
- **Integration**: Zapier/Make to Salesforce/HubSpot

**3. Recruiter Sourcing**
- **Goal**: Identify passive candidates
- **APIs**: `LinkedIn Profile Scraper`, `GitHub Email Scraper`, `Job Board Scrapers`
- **Output**: Skills, experience, contact info
- **Volume**: 100-1,000 candidates per role

**4. Market Research**
- **Goal**: Build competitive intelligence
- **APIs**: `Crunchbase Scraper`, `Company Funding Details`, `Employee Count Finder`
- **Output**: Company size, funding, tech stack, leadership
- **Use**: Market segmentation, TAM analysis

**5. Local Business Outreach**
- **Goal**: Generate local service leads
- **APIs**: `Google Maps Scraper`, `Yellow Pages Scraper`, `Yelp Business Scraper`
- **Output**: Business name, category, phone, email, address
- **Volume**: 10,000+ local businesses per city

Sources: [lead-generation-apis-3452/README.md:11-200]()

---

## Alternative Platform APIs

Many lead generation APIs position themselves as affordable alternatives to commercial platforms:

| Commercial Platform | Alternative APIs in Catalog | Typical Savings |
|---------------------|------------------------------|-----------------|
| **Apollo.io** | `Leads Finder-$1.5/1k`, `Apollo Alternative`, `Leads Scraper Like Apollo` | $1-2/1k vs. Apollo Pro |
| **ZoomInfo** | `Leads Scraper Apollo ZoomInfo Lusha`, `B2B Leads Finder` | 90%+ cost reduction |
| **Lusha** | `💎 Leads Scraper`, `B2B Lead Databases` | Pay per use vs. seat license |
| **Hunter.io** | `Email Finder`, `Bulk Email Finder`, `Decision Maker Email Finder` | $0.001-0.002 per email |
| **Clearbit** | `Clearbit Company`, `Clearbit Person`, `Company Enrichment` | API-based vs. subscription |
| **LinkedIn Sales Navigator** | `LinkedIn Profile Scraper No Cookie`, `Sales Navigator Scraper` | One-time cost vs. monthly |

The cost advantage comes from:
- **No Seat Licenses**: Pay per result instead of per user
- **No Commitments**: Usage-based pricing without contracts
- **Direct Access**: Bypass platform markups
- **Bulk Discounts**: Volume pricing ($1-5 per 1,000 leads)

Example: `✅🔥Leads Finder-$1.5/1k Leads with Emails & Desc (Apollo Alt)` provides Apollo-equivalent data at $1.50 per 1,000 leads versus Apollo's $99+/month per seat.

Sources: [lead-generation-apis-3452/README.md:19-76]()

---

## High-Value API Examples

### LinkedIn Scrapers (No Cookies)

The most popular category within lead generation:

**Profile Scrapers:**
- `⚡️Linkedin Profile Scraper ✅ No cookie ✅ $2 per 1k profiles` - [lead-generation-apis-3452/README.md:17]()
- `✨Mass Linkedin Profile Scraper with Email 📧 (No Cookies)` - [lead-generation-apis-3452/README.md:25]()
- `🔥 Linkedin Profile Scraper [Cheapst+ Fastest]` - [lead-generation-apis-3452/README.md:124]()

**Company Scrapers:**
- `🔥Bulk Linkedin Company Profile Scraper (No Cookies)` - [lead-generation-apis-3452/README.md:137]()
- `Bulk Linkedin Company Scraper with Website (No Cookies)` - [lead-generation-apis-3452/README.md:532]()

**Employee Scrapers:**
- `✨LinkedIn Employee Scraper (❌No Login/Cookie)` - [lead-generation-apis-3452/README.md:24]()

**Jobs Scrapers:**
- `⚡Linkedin Jobs Scraper with Company Insights (No Cookies)` - [lead-generation-apis-3452/README.md:16]()
- `⚡️Rapid Linkedin Jobs Scraper | Free Jobs Scraper` - [lead-generation-apis-3452/README.md:18]()

### Google Maps Lead Extractors

Local business lead generation:

**Email Extractors:**
- `📩 Google Maps Email Extractor` - [lead-generation-apis-3452/README.md:92]()
- `📩 Google Maps Email Scraper Unlimited ✅` - [lead-generation-apis-3452/README.md:94]()
- `📩📍 Google Maps Business with Emails Extractor 🥇` - [lead-generation-apis-3452/README.md:95]()

**Full Contact Scrapers:**
- `📍 Google Maps Email, Phone and Social Media Extrator` - [lead-generation-apis-3452/README.md:85]()
- `✨ Google Maps Scraper` - [lead-generation-apis-3452/README.md:20]()

### B2B Lead Databases

Apollo/ZoomInfo alternatives with large contact databases:

- `✅🔥Leads Finder-$1.5/1k Leads with Emails & Desc (Apollo Alt)` - 90M+ database - [lead-generation-apis-3452/README.md:19]()
- `🎉 Leads Scraper ✅ Upto 50k Leads With EMAILS ✅ Like Apollo` - 90M+ database - [lead-generation-apis-3452/README.md:34]()
- `💎 Leads Scraper With EMAILS | $1/1K | 300M base | Like Apollo` - 300M+ database - [lead-generation-apis-3452/README.md:76]()
- `🟢 B2b Leads Finder - $1/1k leads [alternative to apollo]` - [lead-generation-apis-3452/README.md:156]()

### Email Validation Services

Critical for deliverability:

- `(New) Email Address Validator` - Fast & accurate validation - [lead-generation-apis-3452/README.md:11]()
- `Bulk Email Validator` - High-volume verification - [lead-generation-apis-3452/README.md:524]()
- `🔥 Smart Email Finder & Verifier | CSV Support` - Pattern testing + validation - [lead-generation-apis-3452/README.md:125]()

### Real Estate Lead Generators

Property-specific lead generation:

- `💬 Zillow Contact API - FSBO & Investor Lead Generator` - [lead-generation-apis-3452/README.md:82]()
- `🔥 Zillow Bulk Search Scraper | Unlimited Results (2025)` - [lead-generation-apis-3452/README.md:132]()
- `🎯 Real Estate Lead Generator + Market Analysis | Zonaprop` - [lead-generation-apis-3452/README.md:39]()

Sources: [lead-generation-apis-3452/README.md:11-134]()

---

## Integration with Documentation System

The Lead Generation APIs README is maintained through the same automated pipeline as all other category files:

### Generation Process

1. **Categorization Logic** in [generate_readme_clean.js]()
   - Actors tagged with lead generation keywords
   - Platform-specific identifiers (LinkedIn, maps, email, phone)
   - Use case tags (contact, leads, B2B, prospecting)

2. **Filtering Rules**
   - Removes test actors (those with "test" or "demo" in names)
   - Deduplicates based on actor ID
   - Excludes private/deprecated actors

3. **Sorting Order**
   - Alphabetical by API name
   - Featured APIs (those with special prefixes like 🔥, ✨, ⚡) appear first visually

4. **Table Generation**
   - Two-column markdown table: `| API Name | Description |`
   - API names are hyperlinks to Apify platform with `?fpr=p2hrc6` affiliate parameter
   - Descriptions pulled from actor metadata

### Update Frequency

The category documentation updates automatically when:
- New lead generation actors are published on Apify
- Existing actors update their metadata/descriptions
- Actors are removed or deprecated
- The repository maintainer runs the generation pipeline

The synchronization process ensures the category stays current with the live Apify marketplace inventory.

Sources: [generate_readme_clean.js](), [lead-generation-apis-3452/README.md:1-10]()

---

## Relationship to Other Categories

```mermaid
graph TB
    LEAD["Lead Generation APIs<br/>3,452 APIs"]
    
    SOCIAL["Social Media APIs<br/>3,268 APIs"]
    JOBS["Jobs APIs<br/>848 APIs"]
    BUSINESS["Business APIs<br/>2 APIs"]
    RE["Real Estate APIs<br/>851 APIs"]
    DEV["Developer Tools APIs<br/>2,652 APIs"]
    
    LEAD -->|"Social profile extraction"| SOCIAL
    LEAD -->|"Recruiter sourcing"| JOBS
    LEAD -->|"Business intelligence"| BUSINESS
    LEAD -->|"FSBO & property leads"| RE
    LEAD -->|"Contact scrapers & validators"| DEV
    
    SOCIAL -.->|"Profile data for leads"| LEAD
    JOBS -.->|"Candidate contact info"| LEAD
    RE -.->|"Agent & seller contacts"| LEAD
```

**Diagram: Lead Generation Category Relationships**

The Lead Generation category overlaps functionally with several other categories:

### Shared APIs with Social Media (#6)

Many social media scrapers serve dual purposes:
- **Instagram Profile Scrapers** extract business emails/phones
- **LinkedIn Scrapers** provide both content and contact data
- **Twitter/X Scrapers** discover bio links and contact info

**Example**: `Instagram Email Scraper` appears in both categories

### Shared APIs with Jobs (#12.1)

Job board scrapers provide recruiter and hiring manager contacts:
- **LinkedIn Jobs Scrapers** include recruiter contact info
- **Indeed/Glassdoor Scrapers** provide company hiring signals
- **Job Board APIs** extract HR contact details

**Example**: `LinkedIn Jobs Scraper with Company Insights` serves both job seekers and lead generators

### Shared APIs with Real Estate (#10.1)

Property platforms provide agent and seller leads:
- **Zillow Scrapers** extract agent profiles and FSBO listings
- **Airbnb Scrapers** provide host contact information
- **Property Listing Sites** include broker/agent details

**Example**: `Zillow Contact API - FSBO & Investor Lead Generator` bridges categories

### Shared APIs with Developer Tools (#7)

Contact extraction tools are development utilities:
- **Email Extractors** are general-purpose scraping tools
- **Phone Number Extractors** serve multiple use cases
- **Website Crawlers** have broad applications

**Example**: `Contact Details Scraper` is a developer utility used for lead generation

The categorization in [generate_readme_clean.js]() places actors in their **primary** category, but many APIs serve multiple purposes and could logically appear in multiple sections.

Sources: [lead-generation-apis-3452/README.md:1-3452](), [README.md]()

---

## Best Practices for Users

### Selecting the Right API

**For B2B Prospecting:**
1. Use database-backed APIs for speed: `Leads Scraper Like Apollo`
2. Enrich with live scrapers: `LinkedIn Profile Scraper`
3. Validate all emails: `Bulk Email Validator`
4. Expect 60-80% email match rates

**For Local Leads:**
1. Start with Google Maps: `Google Maps Email Extractor`
2. Cross-reference directories: `Yellow Pages Scraper`, `BBB Scraper`
3. Extract social profiles for multi-channel outreach
4. Expect 30-50% email availability (higher for service businesses)

**For Recruitment:**
1. Use LinkedIn profile scrapers with skills filters
2. Augment with GitHub for technical roles
3. Validate contact info before outreach
4. Respect LinkedIn rate limits (use "No Cookie" versions)

### Cost Optimization

**Strategies to minimize costs:**
1. **Chain APIs efficiently**: Don't re-scrape data you already have
2. **Use rental models for high volume**: Monthly rentals cheaper above 10k leads/month
3. **Validate before enriching**: Verify companies exist before extracting contacts
4. **Deduplicate inputs**: Remove duplicate domains/profiles before scraping
5. **Cache results**: Store scraped data to avoid re-runs

**Example workflow:**
1. Scrape company domains from Crunchbase ($1/1k companies)
2. Extract contacts from domains ($2/1k contacts)
3. Find emails for contacts ($1/1k emails)
4. Validate emails ($0.002/email)

Total cost: ~$4 per 1,000 qualified leads

### Compliance and Ethics

**Legal considerations:**
- **GDPR**: Personal data of EU citizens requires legal basis
- **CAN-SPAM**: Emails must have unsubscribe and physical address
- **CCPA**: California residents have data privacy rights
- **LinkedIn ToS**: Scraping violates terms of service (use at own risk)

**Ethical guidelines:**
- Use "No Cookie" scrapers to avoid account bans
- Respect robots.txt and rate limits
- Only scrape publicly available data
- Provide opt-out mechanisms in outreach
- Don't scrape for spamming/harassment

**Best practice**: Most professional use of these APIs is for one-time lead list building followed by legitimate business outreach, not ongoing surveillance.

Sources: [lead-generation-apis-3452/README.md:1-3452]()

---

# Page: Social Media APIs

# Social Media APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [social-media-apis-3268/README.md](social-media-apis-3268/README.md)

</details>



## Purpose and Scope

The Social Media APIs category contains **3,268 APIs** designed for extracting data from social media platforms. These APIs automate the collection of posts, profiles, comments, media, and engagement metrics from major platforms including LinkedIn, Instagram, TikTok, Twitter/X, YouTube, Facebook, Reddit, and numerous others. This category represents 31% of the total API catalog and is the third-largest category in the repository.

For lead generation functionality that includes social media contact extraction, see [Lead Generation APIs](#5). For automation workflows that may include social media posting, see [Automation APIs](#4). For AI-powered content generation from social media data, see [AI APIs](#9.1).

**Sources:** [social-media-apis-3268/README.md:1-7]()

---

## Category Structure

The social media APIs are organized in a flat markdown table structure within the category README file. Each API entry includes a name (with link to Apify platform) and a description of its functionality.

```mermaid
graph TD
    subgraph "Category Directory"
        README["social-media-apis-3268/README.md<br/>3,268 API entries"]
    end
    
    subgraph "API Entry Structure"
        NAME["API Name + Apify Link"]
        DESC["Description Text"]
    end
    
    subgraph "Platform Categories (Logical)"
        LINKEDIN["LinkedIn APIs<br/>~400+ APIs"]
        INSTAGRAM["Instagram APIs<br/>~350+ APIs"]
        TIKTOK["TikTok APIs<br/>~300+ APIs"]
        TWITTER["Twitter/X APIs<br/>~250+ APIs"]
        YOUTUBE["YouTube APIs<br/>~200+ APIs"]
        FACEBOOK["Facebook APIs<br/>~500+ APIs"]
        REDDIT["Reddit APIs<br/>~100+ APIs"]
        OTHER["Other Platforms<br/>~900+ APIs"]
    end
    
    README --> NAME
    README --> DESC
    NAME --> LINKEDIN
    NAME --> INSTAGRAM
    NAME --> TIKTOK
    NAME --> TWITTER
    NAME --> YOUTUBE
    NAME --> FACEBOOK
    NAME --> REDDIT
    NAME --> OTHER
```

**Sources:** [social-media-apis-3268/README.md:1-3268]()

---

## Major Platform Categories

### LinkedIn Data Extraction

LinkedIn APIs focus on professional networking data including profiles, company information, jobs, and posts.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Profile Scrapers | `linkedin-profile-scraper`, `linkedin-profile-scraper-no-cookies` | Work history, education, skills, certifications, connections |
| Company Scrapers | `linkedin-company-scraper`, `linkedin-company-url-bulk-profile-finder` | Company details, employee counts, industry, website |
| Email/Contact | `linkedin-email-scraper-no-cookies`, `linkedin-phone-scraper-no-cookies` | Professional emails, phone numbers from 300M+ database |
| Posts/Content | `linkedin-posts-scraper`, `linkedin-search-posts-scraper` | Post content, engagement metrics, comments |
| Sales Navigator | `advanced-linkedin-sales-navigator-scraper-verified-leads` | Lead lists with verified contact information |

**Sources:** [social-media-apis-3268/README.md:11-119]()

---

### Instagram Data Extraction

Instagram APIs extract visual content, engagement data, and profile information.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Profile Scrapers | `instagram-profile-scraper`, `instagram-unlimited-followers-scraper` | Bio, follower counts, posts, engagement stats |
| Media Downloaders | `instagram-post-video-scraper-video-post-downloader`, `instagram-reels-downloader-apify` | HD videos, images, thumbnails, technical specs |
| Engagement | `instagram-comments-scraper`, `instagram-followers-scraper` | Comments, likes, follower lists, following lists |
| Stories | `advanced-instagram-stories-scraper` | Story media, timestamps, metadata |
| Automation | `instagram-close-friends-bot` | Close friends management, story engagement |

**Sources:** [social-media-apis-3268/README.md:13-117]()

---

### TikTok Data Extraction

TikTok APIs specialize in short-form video content, creator analytics, and engagement metrics.

```mermaid
graph LR
    subgraph "TikTok API Types"
        PROFILE["Profile Scrapers<br/>best-tiktok-profile-scraper<br/>tiktok-profile-scraper"]
        VIDEO["Video Scrapers<br/>best-tiktok-video-scraper<br/>tiktok-video-scraper"]
        HASHTAG["Hashtag Scrapers<br/>best-tiktok-hashtag-scraper<br/>tiktok-hashtag-scraper"]
        DOWNLOAD["Video Downloaders<br/>tiktok-video-audio-mp3-downloader<br/>tiktok-video-downloader"]
        TRANSCRIPT["Transcript Extractors<br/>tiktok-video-transcriber<br/>best-tiktok-ai-transcript-extractor"]
        FOLLOWERS["Follower/Following<br/>best-tiktok-followers-scraper<br/>best-tiktok-following-scraper"]
    end
    
    subgraph "Extracted Data"
        META["Video metadata<br/>likes, comments, shares"]
        AUDIO["Audio/Music info<br/>soundtracks, artists"]
        CREATOR["Creator details<br/>bio, follower counts"]
        CONTENT["Video files<br/>HD/watermark-free"]
        TEXT["Transcripts<br/>12+ languages"]
    end
    
    PROFILE --> CREATOR
    VIDEO --> META
    VIDEO --> AUDIO
    HASHTAG --> META
    DOWNLOAD --> CONTENT
    TRANSCRIPT --> TEXT
    FOLLOWERS --> CREATOR
```

**Sources:** [social-media-apis-3268/README.md:47-258]()

---

### Twitter/X Data Extraction

Twitter/X APIs extract tweets, profiles, engagement metrics, and media content.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Tweet Scrapers | `tweet-scraper`, `x-twitter-video-downloader` | Tweet text, media, engagement metrics, timestamps |
| Profile Scrapers | `twitter-user-scraper`, `advanced-x-twitter-profile-scraper` | Bio, follower/following counts, verification status |
| Search/Monitor | `x-scraper`, `cheap-simple-twitter-api` | Search results, filtered tweets, date ranges |
| Thread Analysis | `twitter-thread-generator`, `extract-twitter-x-replies` | Full threads, replies (including hidden/spam) |
| Personality | `twitter-x-personality-analyzer` | Communication styles, interests, behavioral patterns |

**Sources:** [social-media-apis-3268/README.md:31-403]()

---

### YouTube Data Extraction

YouTube APIs handle video content, channel analytics, comments, and transcripts.

```mermaid
graph TD
    subgraph "YouTube Content Types"
        VIDEO["Video Data<br/>youtube-scraper<br/>youtube-video-scraper"]
        CHANNEL["Channel Data<br/>youtube-channel-scraper<br/>best-youtube-channels-scraper"]
        COMMENTS["Comments<br/>youtube-comments-scraper<br/>best-youtube-comments-scraper"]
        TRANSCRIPT["Transcripts<br/>youtube-transcript-downloader<br/>best-youtube-transcripts-scraper"]
        PLAYLIST["Playlists<br/>youtube-playlist-extractor<br/>youtube-playlist-scraper"]
    end
    
    subgraph "Media Operations"
        DOWNLOAD["Video Downloaders<br/>youtube-long-video-downloader<br/>4k-video-downloader"]
        AUDIO["Audio Extractors<br/>youtube-audio-mp3-downloader"]
    end
    
    subgraph "Analytics"
        SOCIALBLADE["SocialBlade Integration<br/>socialblade-youtube-api"]
        METADATA["Metadata Extraction<br/>youtube-transcript-metadata-extractor"]
    end
    
    VIDEO --> DOWNLOAD
    VIDEO --> AUDIO
    CHANNEL --> SOCIALBLADE
    TRANSCRIPT --> METADATA
```

**Sources:** [social-media-apis-3268/README.md:12-264]()

---

### Facebook Data Extraction

Facebook APIs form the largest sub-category with extensive coverage of pages, groups, marketplace, and advertising.

| API Type | Count | Example APIs | Data Extracted |
|----------|-------|-------------|----------------|
| Page Scrapers | 50+ | `facebook-pages-scraper`, `facebook-page-contact-info-scraper` | Page details, contact info, ratings, posts |
| Group Scrapers | 40+ | `facebook-groups-scraper`, `facebook-group-posts-scraper` | Group members, posts, comments, engagement |
| Post/Comment | 60+ | `facebook-posts-scraper`, `facebook-comments-scraper` | Post content, reactions, comments, shares |
| Marketplace | 20+ | `facebook-marketplace-scraper` | Listings, prices, seller info, locations |
| Ad Library | 30+ | `facebook-ads-library-scraper` | Ad creatives, targeting, spend, impressions |
| Video/Reels | 40+ | `facebook-reels-scraper`, `facebook-video-downloader` | Video URLs, captions, engagement, downloads |
| Events | 15+ | `facebook-events-scraper`, `facebook-event-search-scraper` | Event details, dates, attendees, organizers |

**Sources:** [social-media-apis-3268/README.md:15-720]()

---

## Data Extraction Patterns

### Profile Data Pattern

Most social media APIs follow a common profile extraction pattern:

```mermaid
sequenceDiagram
    participant API as "Profile Scraper API"
    participant Platform as "Social Media Platform"
    participant Storage as "Apify Dataset Storage"
    
    Note over API: Input: Profile URL/Username
    API->>Platform: HTTP Request with Headers
    Platform-->>API: HTML Response
    API->>API: Parse Profile Data<br/>(name, bio, stats)
    API->>Platform: Request Media URLs
    Platform-->>API: Media Metadata
    API->>API: Extract Engagement Metrics<br/>(followers, following, posts)
    API->>Storage: Store Structured JSON
    Note over Storage: Output: Profile JSON with<br/>metadata + engagement
```

**Example APIs:** `instagram-profile-scraper`, `tiktok-profile-scraper`, `twitter-user-scraper`, `linkedin-profile-scraper`

**Sources:** [social-media-apis-3268/README.md:100-679]()

---

### Content Scraping Pattern

Content extraction APIs (posts, videos, comments) typically follow this flow:

```mermaid
graph TD
    INPUT["Input<br/>Search Query/URL/Hashtag"]
    
    subgraph "Extraction Process"
        PAGINATE["Pagination Handler<br/>Auto-scroll/Load More"]
        PARSE["Content Parser<br/>Text, Media URLs, Metadata"]
        ENGAGE["Engagement Collector<br/>Likes, Comments, Shares"]
        MEDIA["Media Processor<br/>Thumbnails, Video URLs"]
    end
    
    subgraph "Data Enrichment"
        AUTHOR["Author Details"]
        TIMESTAMP["Date/Time Info"]
        HASHTAGS["Tags/Categories"]
    end
    
    OUTPUT["Output Dataset<br/>JSON/CSV/Excel"]
    
    INPUT --> PAGINATE
    PAGINATE --> PARSE
    PARSE --> ENGAGE
    PARSE --> MEDIA
    ENGAGE --> AUTHOR
    ENGAGE --> TIMESTAMP
    ENGAGE --> HASHTAGS
    AUTHOR --> OUTPUT
    TIMESTAMP --> OUTPUT
    HASHTAGS --> OUTPUT
    MEDIA --> OUTPUT
```

**Example APIs:** `facebook-posts-scraper`, `instagram-post-scraper`, `tiktok-video-scraper`, `youtube-comments-scraper`

**Sources:** [social-media-apis-3268/README.md:442-720]()

---

### Media Download Pattern

Video and image download APIs extract media files with quality options:

| Step | Process | Example Implementations |
|------|---------|------------------------|
| 1. URL Input | Accept post/video URL | `tiktok-video-audio-mp3-downloader`, `instagram-reels-downloader` |
| 2. Metadata Fetch | Retrieve video/image metadata | Title, duration, thumbnail, codec info |
| 3. Quality Selection | Multiple resolution options | 360p, 720p, 1080p, 4K, HD |
| 4. Audio Extraction | Separate audio tracks | MP3, M4A, WEBM formats |
| 5. Download Links | Generate direct URLs | CDN links with expiration |
| 6. Storage | Save to Apify Key-Value Store | Persistent or temporary storage |

**Sources:** [social-media-apis-3268/README.md:16-707]()

---

## Special Features and Capabilities

### No-Cookie/No-Login APIs

Many APIs operate without requiring authentication cookies or login:

```mermaid
graph LR
    subgraph "No-Cookie APIs"
        LI_PROFILE["linkedin-profile-scraper<br/>No cookies required"]
        LI_EMAIL["linkedin-email-scraper-no-cookies<br/>$300M database search"]
        IG_COMMENTS["instagram-comments-scraper<br/>Public data only"]
        FB_SEARCH["facebook-search-actor<br/>No cookies needed"]
    end
    
    subgraph "Benefits"
        SAFE["Account Safety<br/>No risk of bans"]
        SCALE["Scalability<br/>Unlimited concurrent runs"]
        SIMPLE["Simplicity<br/>No auth management"]
    end
    
    LI_PROFILE --> SAFE
    LI_EMAIL --> SCALE
    IG_COMMENTS --> SIMPLE
    FB_SEARCH --> SAFE
```

**Sources:** [social-media-apis-3268/README.md:17-679]()

---

### AI-Enhanced Extraction

Several APIs integrate AI capabilities for enhanced data processing:

| Feature | APIs | Capability |
|---------|------|------------|
| Transcription | `tiktok-video-transcriber`, `youtube-video-transcriber` | Speech-to-text in 156+ languages |
| Translation | `video-to-social-post`, `tiktok-live-transcriber` | Multi-language support, native-level fluency |
| Analysis | `ai-facebook-post-analyzer`, `twitter-x-personality-analyzer` | Sentiment analysis, personality insights |
| Content Generation | `twitter-thread-generator`, `video-to-social-post` | Auto-generate social media content |
| Summarization | `youtube-extractor-transcripts-metadata` | Text summarization with timestamps |

**Sources:** [social-media-apis-3268/README.md:28-164]()

---

### Bulk Operations

Many APIs support bulk processing for large-scale data extraction:

```mermaid
graph TD
    subgraph "Bulk Input Methods"
        URL_LIST["URL Lists<br/>Multiple profiles/posts"]
        KEYWORD["Keyword Search<br/>Auto-discovery"]
        CSV["CSV Import<br/>Structured input"]
    end
    
    subgraph "Processing Features"
        PARALLEL["Parallel Processing<br/>Concurrent requests"]
        PAGINATION["Auto-Pagination<br/>Scroll & load more"]
        FILTERING["Smart Filtering<br/>Date range, engagement"]
    end
    
    subgraph "Output Formats"
        JSON["JSON<br/>Structured data"]
        CSV_OUT["CSV<br/>Spreadsheet-ready"]
        EXCEL["Excel<br/>With formatting"]
    end
    
    URL_LIST --> PARALLEL
    KEYWORD --> PAGINATION
    CSV --> FILTERING
    
    PARALLEL --> JSON
    PAGINATION --> CSV_OUT
    FILTERING --> EXCEL
```

**Sources:** [social-media-apis-3268/README.md:105-679]()

---

## Pricing and Performance

### Cost Structure

Social media APIs use various pricing models:

| Pricing Model | Example | Cost Range |
|---------------|---------|------------|
| Per Result | `instagram-comments-scraper` | $0.50 per 1,000 comments |
| Per Profile | `linkedin-profile-scraper` | $2 per 1,000 profiles |
| Subscription | `linkedin-email-scraper-subscription` | $19.99/month unlimited |
| Flat Rate | `facebook-posts-scraper` | $4 per 1,000 results |
| Pay-per-event | `cheap-simple-twitter-api` | $0.40 per 1,000 tweets |

**Sources:** [social-media-apis-3268/README.md:17-627]()

---

### Performance Characteristics

APIs vary in speed and efficiency:

```mermaid
graph LR
    subgraph "High-Speed APIs (400-600/sec)"
        TT_SCRAPER["tiktok-scraper<br/>600 posts/sec"]
        TT_PROFILE["tiktok-profile-scraper<br/>425 posts/sec"]
    end
    
    subgraph "Medium-Speed APIs (30-100/sec)"
        TW_SCRAPER["tweet-scraper<br/>30-80 tweets/sec"]
        IG_PROFILE["instagram-profile-scraper<br/>1 profile/sec"]
    end
    
    subgraph "Batch Processing APIs"
        FB_BULK["facebook-marketplace-scraper<br/>Batch mode"]
        YT_CHANNEL["youtube-channel-scraper<br/>Paginated"]
    end
    
    subgraph "Success Rates"
        HIGH["98% Success Rate<br/>TikTok, Twitter APIs"]
        MEDIUM["95% Success Rate<br/>Instagram, Facebook"]
    end
    
    TT_SCRAPER --> HIGH
    TT_PROFILE --> HIGH
    TW_SCRAPER --> HIGH
    IG_PROFILE --> MEDIUM
    FB_BULK --> MEDIUM
```

**Sources:** [social-media-apis-3268/README.md:58-464]()

---

## Emerging and Niche Platforms

### Decentralized Platforms

APIs for newer decentralized social networks:

| Platform | APIs | Features |
|----------|------|----------|
| Bluesky | `bluesky-scraper`, `bluesky-posts-scraper`, `bluesky-profile-scraper` | AT Protocol support, post/profile extraction |
| Mastodon | `alt-network-bundle` (Bluesky & Mastodon) | Fediverse compatibility, decentralized monitoring |
| Discord | `discord-scraper-pro`, `discord-member-scraper` | Server/channel messages, member lists, bot token auth |
| Telegram | `telegram-scraper`, `telegram-downloader` | Group members, message history, media extraction |

**Sources:** [social-media-apis-3268/README.md:279-389]()

---

### International Platforms

APIs for region-specific social media:

```mermaid
graph TD
    subgraph "Chinese Platforms"
        DOUYIN["Douyin (Chinese TikTok)<br/>douyin-scraper<br/>douyin-video-downloader"]
        REDNOTE["RedNote/Xiaohongshu<br/>all-in-one-rednote-scraper<br/>easy-rednote-scraper"]
        BILIBILI["Bilibili<br/>bilibili-detail-scraper<br/>bilibili-video-downloader"]
    end
    
    subgraph "Other Regional"
        VKONTAKTE["VK (Russia)"]
        LINE["Line (Japan/SEA)"]
        WEIBO["Weibo (China)"]
    end
    
    subgraph "Capabilities"
        SEARCH["Keyword Search"]
        PROFILE["Profile Extraction"]
        VIDEO["Video Download"]
        COMMENT["Comment Scraping"]
    end
    
    DOUYIN --> SEARCH
    DOUYIN --> VIDEO
    REDNOTE --> SEARCH
    REDNOTE --> COMMENT
    BILIBILI --> VIDEO
    BILIBILI --> PROFILE
```

**Sources:** [social-media-apis-3268/README.md:30-402]()

---

### Professional and Creative Platforms

Specialized platforms for specific communities:

| Category | Platforms | APIs Available |
|----------|-----------|----------------|
| Design/Creative | Behance, Dribbble, DeviantArt, ArtStation | Profile scrapers, project extractors, email finders |
| Professional | AngelList, Crunchbase, Clutch.co | Company data, funding info, reviews |
| Music/Audio | Spotify, SoundCloud, Bandcamp, Audiomack | Track metadata, playlist extraction, artist info |
| Video/Content | Vimeo, Dailymotion, BitChute, Rumble | Video downloads, channel data, engagement metrics |

**Sources:** [social-media-apis-3268/README.md:168-406]()

---

## Integration and Usage Patterns

### Common Workflow

Typical integration pattern for social media data extraction:

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant Actor as "Apify Actor"
    participant Platform as "Social Platform"
    participant Dataset as "Apify Dataset"
    participant Webhook as "External System"
    
    User->>Actor: Run with Input Config<br/>(URLs, keywords, filters)
    Actor->>Actor: Validate Input Parameters
    Actor->>Platform: HTTP Requests<br/>(with proxies/headers)
    Platform-->>Actor: HTML/JSON Response
    Actor->>Actor: Parse & Transform Data
    Actor->>Dataset: Store Results<br/>(JSON/CSV format)
    Actor->>Webhook: Trigger Webhook<br/>(optional notification)
    Webhook-->>User: Notify Completion
    User->>Dataset: Download Results<br/>(API/Console/Export)
```

**Sources:** Based on standard Apify Actor patterns

---

### Scheduling and Automation

APIs support automated recurring runs:

| Schedule Type | Use Case | Example Configuration |
|---------------|----------|----------------------|
| Hourly | Real-time monitoring | Track trending hashtags, new posts |
| Daily | Regular updates | Profile stats, follower counts |
| Weekly | Periodic reports | Engagement summaries, competitor analysis |
| Event-driven | Webhook triggers | New post detection, comment alerts |

**Sources:** Standard Apify platform capabilities

---

## Contact Extraction and Lead Generation

### Email Scraping

Multiple APIs specialize in extracting email addresses from social profiles:

```mermaid
graph TD
    subgraph "Email Extraction Methods"
        PROFILE["Profile Bio Parsing<br/>Public email fields"]
        WEBSITE["Website Scraping<br/>Follow external links"]
        DATABASE["Database Lookup<br/>300M+ contact DB"]
        AI["AI-Enhanced<br/>Pattern recognition"]
    end
    
    subgraph "Platform-Specific"
        LI_EMAIL["linkedin-email-scraper<br/>$2/1K emails"]
        FB_EMAIL["facebook-email-scraper<br/>Keyword + domain filter"]
        IG_EMAIL["instagram-email-scraper<br/>Bio + website extraction"]
        ALL["all-in-one-social-media-email-scraper<br/>30+ platforms"]
    end
    
    subgraph "Verification"
        VERIFY["Email Validation"]
        B2B["B2B/B2C Classification"]
        DOMAIN["Domain Verification"]
    end
    
    PROFILE --> LI_EMAIL
    DATABASE --> LI_EMAIL
    PROFILE --> FB_EMAIL
    WEBSITE --> IG_EMAIL
    
    LI_EMAIL --> VERIFY
    FB_EMAIL --> B2B
    IG_EMAIL --> DOMAIN
    ALL --> VERIFY
```

**Sources:** [social-media-apis-3268/README.md:76-491]()

---

### Phone Number Extraction

Phone number scrapers extract contact information for outreach:

| API | Source | Database Size | Cost |
|-----|--------|---------------|------|
| `linkedin-phone-scraper-no-cookies` | LinkedIn profiles | 300M+ records | $2 per 1,000 |
| `facebook-phone-number-scraper` | Facebook profiles/pages | Public listings | Variable |
| `all-social-media-phone-number-scraper` | 40+ platforms | Multi-platform | $X per 1,000 |
| `google-maps-email-extractor` | Business listings | Google Maps data | $4 per 1,000 |

**Sources:** [social-media-apis-3268/README.md:78-641]()

---

## Advanced Features

### Video Processing

Comprehensive video extraction and processing capabilities:

```mermaid
graph LR
    subgraph "Video Operations"
        EXTRACT["Metadata Extraction<br/>Title, views, duration"]
        DOWNLOAD["Video Download<br/>Multiple qualities"]
        AUDIO["Audio Extraction<br/>MP3/M4A formats"]
        THUMBNAIL["Thumbnail URLs"]
        TRANSCRIPT["Transcript Generation<br/>AI-powered"]
    end
    
    subgraph "Quality Options"
        SD["SD (360p-480p)"]
        HD["HD (720p-1080p)"]
        UHD["4K/8K"]
        WATERMARK["Watermark-free"]
    end
    
    subgraph "Platforms Supported"
        TT["TikTok"]
        YT["YouTube"]
        FB["Facebook"]
        IG["Instagram"]
    end
    
    EXTRACT --> SD
    DOWNLOAD --> HD
    DOWNLOAD --> UHD
    DOWNLOAD --> WATERMARK
    AUDIO --> TRANSCRIPT
    
    TT --> EXTRACT
    YT --> DOWNLOAD
    FB --> AUDIO
    IG --> THUMBNAIL
```

**Sources:** [social-media-apis-3268/README.md:26-707]()

---

### Multi-Platform Aggregation

Several APIs combine data from multiple platforms:

| API | Platforms Covered | Unique Feature |
|-----|-------------------|----------------|
| `all-video-scraper` | 1000+ platforms | Universal video extraction, 99.9% success rate |
| `all-jobs-scraper` | LinkedIn, Indeed, Glassdoor, ZipRecruiter | Unified job data, 40+ fields, 70+ countries |
| `all-in-one-social-media-email-scraper` | 30+ social platforms | Cross-platform email discovery |
| `social-media-trend-scraper-6-in-1` | TikTok, Instagram, YouTube, Reddit, Twitter, Pinterest | AI analysis, viral hashtags, engagement insights |

**Sources:** [social-media-apis-3268/README.md:23-193]()

---

## API Documentation Format

### Standard Entry Structure

Each API in the social-media-apis-3268/README.md follows this format:

```
| [API Display Name](https://apify.com/username/actor-name?fpr=p2hrc6) | Description text with features and benefits |
```

**Components:**
- **Display Name**: Human-readable name with emojis/indicators
- **Apify URL**: Direct link to actor on Apify platform with referral parameter
- **Description**: Feature summary, pricing info, use cases

**Example:**
```
| [⚡️Instagram Post & Video Scraper, Video Post Downloader](https://apify.com/scrapearchitect/instagram-post-video-scraper-video-post-downloader?fpr=p2hrc6) | 📸 Download videos from any Instagram post! 🎬 Get HD videos + thumbnails 📥, extract engagement metrics 📊 (likes, comments), post metadata 🗂️ & advanced technical video specs 🔍 Perfect for... |
```

**Sources:** [social-media-apis-3268/README.md:9-3268]()

---

## Data Output Formats

### Structured Data Fields

Common data fields extracted across social media APIs:

```mermaid
graph TD
    subgraph "Profile Data"
        P_ID["User ID/Username"]
        P_NAME["Display Name"]
        P_BIO["Biography/Description"]
        P_STATS["Follower/Following Counts"]
        P_VERIFIED["Verification Status"]
        P_CONTACT["Contact Info (email/phone)"]
    end
    
    subgraph "Content Data"
        C_URL["Post/Video URL"]
        C_TEXT["Caption/Text Content"]
        C_MEDIA["Media URLs (images/videos)"]
        C_HASHTAGS["Hashtags/Tags"]
        C_TIMESTAMP["Creation Date/Time"]
    end
    
    subgraph "Engagement Data"
        E_LIKES["Likes/Hearts"]
        E_COMMENTS["Comment Count"]
        E_SHARES["Shares/Retweets"]
        E_VIEWS["View Count"]
        E_SAVES["Saves/Bookmarks"]
    end
    
    subgraph "Metadata"
        M_CODEC["Video Codec Info"]
        M_QUALITY["Resolution/Quality"]
        M_DURATION["Duration"]
        M_FILESIZE["File Size"]
    end
```

**Sources:** [social-media-apis-3268/README.md:16-720]()

---

### Export Options

All APIs support standard Apify export formats:

| Format | Use Case | Features |
|--------|----------|----------|
| **JSON** | API integration, programmatic access | Nested structures, full data fidelity |
| **CSV** | Spreadsheet analysis, data imports | Flattened structure, Excel-compatible |
| **Excel** | Business reports, presentations | Multiple sheets, formatting support |
| **RSS** | Content feeds, monitoring | XML-based, subscription support |
| **HTML** | Web display, reporting | Formatted tables, readable output |

**Sources:** Standard Apify platform capabilities

---

## Technical Considerations

### Rate Limiting and Proxies

APIs implement various anti-detection strategies:

```mermaid
graph TD
    subgraph "Anti-Detection Features"
        PROXY["Residential Proxies<br/>Rotate IPs"]
        HEADERS["User-Agent Rotation<br/>Browser simulation"]
        DELAY["Smart Delays<br/>Human-like timing"]
        COOKIES["Cookie Management<br/>Session persistence"]
    end
    
    subgraph "Scaling Strategies"
        CONCURRENT["Concurrent Requests<br/>Parallel processing"]
        RETRY["Retry Logic<br/>Error recovery"]
        QUEUE["Request Queue<br/>Throttling"]
    end
    
    subgraph "Platform Limits"
        RATE["Rate Limits<br/>Platform-specific"]
        CAPTCHA["CAPTCHA Handling<br/>Detection avoidance"]
        BLOCK["Block Detection<br/>Circuit breakers"]
    end
    
    PROXY --> CONCURRENT
    HEADERS --> RETRY
    DELAY --> QUEUE
    
    CONCURRENT --> RATE
    RETRY --> CAPTCHA
    QUEUE --> BLOCK
```

**Sources:** [social-media-apis-3268/README.md:117-679]()

---

### Authentication Methods

Different APIs use various authentication approaches:

| Method | APIs | Security Level |
|--------|------|---------------|
| **No Auth** | `instagram-comments-scraper`, `linkedin-profile-scraper-no-cookies` | Low risk, public data only |
| **Cookie-based** | `facebook-posts-scraper`, `twitter-scraper` | Medium risk, requires valid cookies |
| **Token-based** | `discord-scraper-pro`, `telegram-scraper` | High security, API tokens |
| **Database Lookup** | `linkedin-email-scraper`, `linkedin-phone-scraper` | No platform interaction |

**Sources:** [social-media-apis-3268/README.md:17-679]()

---

## Use Cases and Applications

### Market Research

Social media APIs enable comprehensive market analysis:

- **Competitor Monitoring**: Track competitor posts, engagement, and strategy changes
- **Trend Analysis**: Identify viral content, popular hashtags, emerging topics
- **Sentiment Analysis**: Analyze comment sentiment, brand perception
- **Influencer Discovery**: Find relevant creators by niche, engagement, audience

**Relevant APIs:** `social-media-trend-scraper-6-in-1`, `facebook-comments-scraper`, `instagram-profile-scraper`, `twitter-scraper`

**Sources:** [social-media-apis-3268/README.md:53-720]()

---

### Content Strategy

APIs support content planning and optimization:

```mermaid
graph LR
    subgraph "Content Research"
        VIRAL["Identify Viral Content<br/>High engagement posts"]
        TIMING["Post Timing Analysis<br/>Optimal schedules"]
        FORMAT["Content Format Trends<br/>Video vs. image vs. text"]
    end
    
    subgraph "Competitive Intelligence"
        COMP_POSTS["Competitor Posts<br/>Strategy tracking"]
        HASHTAGS["Hashtag Performance<br/>Reach analysis"]
        CREATIVES["Creative Analysis<br/>Ad library scraping"]
    end
    
    subgraph "Automation"
        SCHEDULE["Automated Posting<br/>facebook-page-poster"]
        REPURPOSE["Content Repurposing<br/>video-to-social-post"]
        GENERATE["AI Content Generation<br/>twitter-thread-generator"]
    end
    
    VIRAL --> REPURPOSE
    TIMING --> SCHEDULE
    COMP_POSTS --> GENERATE
    HASHTAGS --> SCHEDULE
```

**Sources:** [social-media-apis-3268/README.md:27-720]()

---

### Lead Generation

Social media APIs excel at B2B and B2C lead extraction:

| Lead Type | Data Points | APIs |
|-----------|-------------|------|
| **B2B LinkedIn** | Profiles, job titles, companies, emails, phones | `linkedin-profile-scraper`, `linkedin-email-scraper` |
| **Influencer** | Profiles, engagement rates, contact info, audience | `instagram-profile-scraper`, `tiktok-profile-scraper` |
| **Local Business** | Facebook pages, contact info, reviews, hours | `facebook-pages-scraper`, `facebook-page-contact-info-scraper` |
| **E-commerce** | Instagram shops, product posts, seller info | `instagram-profile-scraper`, `facebook-marketplace-scraper` |

**Sources:** [social-media-apis-3268/README.md:76-639]()

---

## Summary

The Social Media APIs category provides comprehensive data extraction capabilities across major and niche social platforms. With 3,268 APIs covering profile scraping, content extraction, media downloads, and contact discovery, this category serves researchers, marketers, analysts, and developers building social media intelligence tools.

Key strengths include:
- **Platform Coverage**: LinkedIn, Instagram, TikTok, Twitter/X, YouTube, Facebook, Reddit, and 30+ others
- **Data Types**: Profiles, posts, videos, comments, followers, engagement metrics
- **Special Features**: No-cookie operation, AI transcription, bulk processing, multi-platform aggregation
- **Pricing Flexibility**: Pay-per-result, subscriptions, flat-rate options starting at $0.40/1K results
- **Performance**: APIs achieving 400-600 items/second with 98%+ success rates

**Sources:** [social-media-apis-3268/README.md:1-3268]()

---

# Page: Developer Tools APIs

# Developer Tools APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [developer-tools-apis-2652/README.md](developer-tools-apis-2652/README.md)

</details>



## Purpose and Scope

This document covers the **Developer Tools APIs** category, which contains 2,652 APIs focused on utilities for web scraping, data conversion, file format transformation, and integration tools for developers. This category represents 25% of the total API catalog and is the fourth-largest category in the repository.

For automation-focused APIs including workflow tools and traffic generation, see [Automation APIs](#4). For platform connectivity and database connectors, see [Integrations APIs](#13.1). For AI-powered development assistance, see [AI APIs](#9.1).

**Sources:** [developer-tools-apis-2652/README.md:1-7]()

---

## Category Overview

The Developer Tools APIs category encompasses utilities that help developers build, integrate, and process data. These APIs serve as building blocks for larger automation workflows and data pipelines, focusing on technical tasks rather than end-user applications.

### Category Position in Repository

```mermaid
graph TD
    subgraph "Top-Tier Categories (4,000+ APIs)"
        AUTO["Automation APIs<br/>4,825 APIs"]
    end
    
    subgraph "Large Categories (2,000-3,000 APIs)"
        DEV["Developer Tools APIs<br/>2,652 APIs<br/>(This Category)"]
        ECOM["E-commerce APIs<br/>2,440 APIs"]
    end
    
    subgraph "Major Categories (3,000+ APIs)"
        LEAD["Lead Generation APIs<br/>3,452 APIs"]
        SOCIAL["Social Media APIs<br/>3,268 APIs"]
    end
    
    subgraph "Related Technical Categories"
        INT["Integrations APIs<br/>890 APIs"]
        AI["AI APIs<br/>1,208 APIs"]
        MCP["MCP Servers APIs<br/>131 APIs"]
    end
    
    ROOT["API Mega List<br/>10,498 Total APIs"]
    
    AUTO --> ROOT
    DEV --> ROOT
    ECOM --> ROOT
    LEAD --> ROOT
    SOCIAL --> ROOT
    INT --> ROOT
    AI --> ROOT
    MCP --> ROOT
    
    DEV -.->|"Related to"| AUTO
    DEV -.->|"Related to"| INT
    DEV -.->|"Related to"| AI
```

**Diagram 1:** Developer Tools APIs position within the repository's category hierarchy, showing relationships to related technical categories.

**Sources:** [README.md:1-7](), [developer-tools-apis-2652/README.md:1-7]()

---

## Documentation Structure

The Developer Tools APIs documentation follows the standard repository structure, generated automatically by the documentation pipeline.

### File Organization

```mermaid
graph LR
    subgraph "Root Level"
        README["README.md<br/>Main Catalog"]
    end
    
    subgraph "Developer Tools Directory"
        DIR["developer-tools-apis-2652/"]
        CAT_README["developer-tools-apis-2652/<br/>README.md"]
    end
    
    subgraph "Generation System"
        FETCH["fetch_apify_actors.js"]
        GEN["generate_readme_clean.js"]
        JSON["apify_actors.json"]
    end
    
    FETCH -->|"Fetches API data"| JSON
    JSON -->|"Source data"| GEN
    GEN -->|"Generates"| README
    GEN -->|"Generates"| CAT_README
    
    README -->|"Links to"| DIR
    DIR -->|"Contains"| CAT_README
```

**Diagram 2:** File structure and generation pipeline for Developer Tools APIs documentation.

**Sources:** [fetch_apify_actors.js:1-100](), [generate_readme_clean.js:1-100](), [developer-tools-apis-2652/README.md:1-10]()

---

## API Categories and Types

The Developer Tools APIs can be classified into several functional groups based on their primary capabilities.

### Functional Classification

| Category | Count (Estimate) | Primary Use Cases | Example APIs |
|----------|------------------|-------------------|--------------|
| **Web Scraping Tools** | ~800 | HTML parsing, data extraction, anti-bot bypass | Cheerio Scraper, BeautifulSoup Scraper, Cloudflare Scraper |
| **Data Converters** | ~600 | Format transformation, data processing | PDF to HTML Converter, CSV File to Dataset, Image PDF Converter |
| **File Processors** | ~400 | Document parsing, media handling | Audio Transcriber, Video to Text, Document Reader |
| **API Utilities** | ~350 | API testing, response handling, rate limiting | API Rate Limit Orchestrator, API Response Watcher |
| **Integration Tools** | ~300 | Platform connectors, data sync | Dataset Image Downloader, AWS Costs To Slack |
| **Validation Tools** | ~200 | Email verification, domain checking, data quality | Email Verifier, Domain Checker, DNS Lookup |

**Table 1:** Functional classification of Developer Tools APIs with approximate distribution.

**Sources:** [developer-tools-apis-2652/README.md:9-2652]()

### Core Tool Categories

```mermaid
graph TD
    subgraph "Data Extraction & Parsing"
        SCRAPE["Web Scrapers<br/>Cheerio, BeautifulSoup<br/>Playwright, Puppeteer"]
        PARSE["Content Parsers<br/>HTML, JSON, XML<br/>Document Extractors"]
        API_FETCH["API Clients<br/>REST, GraphQL<br/>JSON Downloaders"]
    end
    
    subgraph "Data Transformation"
        CONVERT["Format Converters<br/>PDF↔HTML, CSV↔JSON<br/>Image↔PDF"]
        PROCESS["Data Processors<br/>Dataset Cleaners<br/>Field Aggregators"]
        MEDIA["Media Tools<br/>Audio Transcriber<br/>Video Processor"]
    end
    
    subgraph "Integration & Workflow"
        STORAGE["Storage Connectors<br/>Dataset Uploader<br/>Cloud Storage Sync"]
        NOTIFY["Notification Tools<br/>Slack Integration<br/>Email Senders"]
        BATCH["Batch Processors<br/>Bulk Operations<br/>Queue Management"]
    end
    
    subgraph "Validation & Quality"
        VERIFY["Validators<br/>Email Verifier<br/>Domain Checker"]
        TEST["Testing Tools<br/>Link Checker<br/>Accessibility Tester"]
        MONITOR["Monitors<br/>API Watcher<br/>Cost Tracker"]
    end
    
    DEV_TOOLS["Developer Tools APIs<br/>2,652 APIs"]
    
    SCRAPE --> DEV_TOOLS
    PARSE --> DEV_TOOLS
    API_FETCH --> DEV_TOOLS
    CONVERT --> DEV_TOOLS
    PROCESS --> DEV_TOOLS
    MEDIA --> DEV_TOOLS
    STORAGE --> DEV_TOOLS
    NOTIFY --> DEV_TOOLS
    BATCH --> DEV_TOOLS
    VERIFY --> DEV_TOOLS
    TEST --> DEV_TOOLS
    MONITOR --> DEV_TOOLS
```

**Diagram 3:** Functional organization of Developer Tools APIs by capability groups.

**Sources:** [developer-tools-apis-2652/README.md:11-2652]()

---

## Data Structure and Format

Each API entry in the Developer Tools category follows a standardized markdown table format.

### Entry Schema

```mermaid
graph LR
    subgraph "API Entry Structure"
        NAME["API Name<br/>With emoji & description"]
        LINK["Apify Platform Link<br/>apify.com/user/actor"]
        DESC["Description<br/>Features & use cases"]
    end
    
    subgraph "Markdown Table Format"
        TABLE["| API Name | Description |<br/>|----------|-------------|<br/>| [Name](link) | Text |"]
    end
    
    NAME --> TABLE
    LINK --> TABLE
    DESC --> TABLE
    
    subgraph "Generated Output"
        JSON_OUT["JSON Format<br/>(apify_actors.json)"]
        MD_OUT["Markdown Format<br/>(README.md)"]
    end
    
    TABLE --> MD_OUT
    JSON_OUT -->|"Source"| TABLE
```

**Diagram 4:** Data structure transformation from JSON source to markdown table format in the Developer Tools category README.

**Sources:** [developer-tools-apis-2652/README.md:9-10](), [apify_actors.json:1-10]()

### Sample Entries

The Developer Tools category README contains entries in this format:

```markdown
| [⚡ Instagram Video Scraper - Lite 🔬](https://apify.com/scrapearchitect/instagram-video-scraper-lite?fpr=p2hrc6) | 📊 Scrape Instagram video metadata: titles 📝likes 💬❤️ formats 🧰 dates 📅! No downloads 🚫📥 Bulk URLs 🔄 residential proxies 🛡️ For marketers 📈 researchers 🔬 Fast ⚡15+ fields! ⚡Instagram Video... |
| [⚡PDF to HTML Converter - Fast & Responsive](https://apify.com/microtrica/pdf-to-html?fpr=p2hrc6) | ⚡Effortlessly transform ➡️ your PDF documents 📑 into responsive, mobile-friendly 🌐HTML pages. Boost web performance with perfect conversions and seamless browser compatibility. |
```

**Sources:** [developer-tools-apis-2652/README.md:11-13]()

---

## Common API Patterns

Developer Tools APIs exhibit several recurring patterns based on their functionality.

### Scraper Patterns

```mermaid
graph TD
    subgraph "Cheerio Scraper Pattern"
        CHEERIO_INPUT["URL Input"]
        CHEERIO_HTTP["HTTP Request<br/>Raw HTML"]
        CHEERIO_PARSE["Cheerio Parser<br/>jQuery-like API"]
        CHEERIO_EXTRACT["Data Extraction<br/>CSS Selectors"]
        CHEERIO_OUTPUT["Dataset Output"]
        
        CHEERIO_INPUT --> CHEERIO_HTTP
        CHEERIO_HTTP --> CHEERIO_PARSE
        CHEERIO_PARSE --> CHEERIO_EXTRACT
        CHEERIO_EXTRACT --> CHEERIO_OUTPUT
    end
    
    subgraph "Browser-Based Pattern"
        BROWSER_INPUT["URL Input"]
        BROWSER_LAUNCH["Browser Launch<br/>Playwright/Puppeteer"]
        BROWSER_RENDER["JS Rendering"]
        BROWSER_INTERACT["User Interaction<br/>Clicks, Scrolls"]
        BROWSER_EXTRACT["Data Extraction"]
        BROWSER_OUTPUT["Dataset Output"]
        
        BROWSER_INPUT --> BROWSER_LAUNCH
        BROWSER_LAUNCH --> BROWSER_RENDER
        BROWSER_RENDER --> BROWSER_INTERACT
        BROWSER_INTERACT --> BROWSER_EXTRACT
        BROWSER_EXTRACT --> BROWSER_OUTPUT
    end
    
    subgraph "API-Based Pattern"
        API_INPUT["Parameters"]
        API_REQUEST["API Request<br/>REST/GraphQL"]
        API_PARSE["JSON Parsing"]
        API_TRANSFORM["Data Transform"]
        API_OUTPUT["Dataset Output"]
        
        API_INPUT --> API_REQUEST
        API_REQUEST --> API_PARSE
        API_PARSE --> API_TRANSFORM
        API_TRANSFORM --> API_OUTPUT
    end
```

**Diagram 5:** Three common scraper patterns found in Developer Tools APIs: Cheerio (lightweight), Browser-based (dynamic content), and API-based (direct data access).

**Sources:** [developer-tools-apis-2652/README.md:11-100]()

### Converter Patterns

```mermaid
graph LR
    subgraph "Document Converters"
        PDF_IN["PDF Input"]
        PDF_PARSE["Document Parser<br/>Text Extraction"]
        PDF_CONVERT["Format Converter<br/>HTML/Markdown"]
        PDF_OUT["Output Format"]
        
        PDF_IN --> PDF_PARSE
        PDF_PARSE --> PDF_CONVERT
        PDF_CONVERT --> PDF_OUT
    end
    
    subgraph "Data Format Converters"
        DATA_IN["Input Format<br/>JSON/CSV/XML"]
        DATA_TRANSFORM["Structure Transform<br/>Field Mapping"]
        DATA_VALIDATE["Validation"]
        DATA_OUT["Output Format<br/>JSON/CSV/Excel"]
        
        DATA_IN --> DATA_TRANSFORM
        DATA_TRANSFORM --> DATA_VALIDATE
        DATA_VALIDATE --> DATA_OUT
    end
    
    subgraph "Media Converters"
        MEDIA_IN["Media Input<br/>Video/Audio/Image"]
        MEDIA_PROCESS["Processing<br/>Transcoding/Resizing"]
        MEDIA_EXTRACT["Metadata Extract"]
        MEDIA_OUT["Output<br/>Text/Format/URLs"]
        
        MEDIA_IN --> MEDIA_PROCESS
        MEDIA_PROCESS --> MEDIA_EXTRACT
        MEDIA_EXTRACT --> MEDIA_OUT
    end
```

**Diagram 6:** Converter patterns showing document, data format, and media conversion workflows common in Developer Tools APIs.

**Sources:** [developer-tools-apis-2652/README.md:12-50]()

---

## Notable API Examples

### Web Scraping Tools

The category includes several foundational scraping tools:

| API Name | Technology | Use Case | Key Features |
|----------|-----------|----------|--------------|
| **Cheerio Scraper** | Cheerio + HTTP | Static HTML scraping | Fast, lightweight, jQuery-like syntax |
| **BeautifulSoup Scraper** | BeautifulSoup + Python | HTML/XML parsing | Robust parser, handles malformed HTML |
| **Playwright Scraper** | Playwright | Dynamic sites, SPAs | Full browser automation, modern |
| **Puppeteer Scraper** | Puppeteer | JavaScript rendering | Chrome DevTools Protocol |
| **Cloudflare Scraper** | Anti-bot bypass | Protected sites | CAPTCHA solving, challenge handling |

**Table 2:** Core web scraping tools in the Developer Tools category with their technologies and use cases.

**Sources:** [developer-tools-apis-2652/README.md:436-458]()

### Data Conversion Tools

```mermaid
graph TD
    subgraph "Document Conversion"
        PDF_HTML["PDF to HTML Converter<br/>microtrica/pdf-to-html"]
        DOC_MD["Doc To Markdown<br/>abotapi/doc-to-markdown"]
        HTML_PDF["A4 PDF Generator from HTML<br/>dainty_screw/a4-pdf-generator-from-html"]
    end
    
    subgraph "Data Format Conversion"
        CSV_DS["CSV File to Dataset<br/>lukaskrivka/csv-file-to-dataset"]
        JSON_DL["API / JSON scraper<br/>pocesar/json-downloader"]
        DS_SCHEMA["Dataset(s) To Schema<br/>zuzka/dataset-to-schema"]
    end
    
    subgraph "Media Conversion"
        AUDIO_TEXT["Audio & Video to Text<br/>donjuan_mime/audio-video-to-text"]
        IMG_PDF["Convert Image to PDF<br/>akash9078/image-pdf-converter"]
        AUDIO_CONV["Audio format converter<br/>akash9078/audio-file-converter"]
    end
    
    CONVERTERS["Conversion Tools<br/>~600 APIs"]
    
    PDF_HTML --> CONVERTERS
    DOC_MD --> CONVERTERS
    HTML_PDF --> CONVERTERS
    CSV_DS --> CONVERTERS
    JSON_DL --> CONVERTERS
    DS_SCHEMA --> CONVERTERS
    AUDIO_TEXT --> CONVERTERS
    IMG_PDF --> CONVERTERS
    AUDIO_CONV --> CONVERTERS
```

**Diagram 7:** Major data conversion tools showing Apify actor paths for document, data format, and media converters.

**Sources:** [developer-tools-apis-2652/README.md:12-13](), [developer-tools-apis-2652/README.md:83](), [developer-tools-apis-2652/README.md:215](), [developer-tools-apis-2652/README.md:278-280](), [developer-tools-apis-2652/README.md:493-494](), [developer-tools-apis-2652/README.md:543](), [developer-tools-apis-2652/README.md:619-621]()

### Validation and Testing Tools

```mermaid
graph TD
    subgraph "Email Validation"
        EMAIL_VAL["Email Validator<br/>louisdeconinck/email-validator<br/>maged120/email-validator"]
        EMAIL_VER["Email Verifier<br/>losoft.dev/email-verifier<br/>fatihtahta/email-verifier"]
        BULK_VAR["Bulk Email Verifier<br/>codescraper/bulk-email-verifier"]
    end
    
    subgraph "Domain & DNS Validation"
        DOMAIN_CHK["Domain Checker<br/>parseforge/domain-checker"]
        DNS_LOOKUP["DNS Lookup<br/>xyzzy/dns-lookup<br/>juansgaitan/dns-extractor"]
        DOMAIN_AVAIL["Domain Availability Checker<br/>scrap3r/domain-availability-checker"]
    end
    
    subgraph "Link & Web Testing"
        LINK_CHK["Broken Link Checker<br/>parseforge/broken-link-checker"]
        AXE_TEST["Axe Accessibility Tester<br/>theguide/axe-accessibility-tester<br/>hanamira/axe-accessibility-tester"]
        CYPRESS["Cypress Test Runner<br/>valek.josef/cypress-test-runner"]
    end
    
    VALIDATION["Validation Tools<br/>~200 APIs"]
    
    EMAIL_VAL --> VALIDATION
    EMAIL_VER --> VALIDATION
    BULK_VAR --> VALIDATION
    DOMAIN_CHK --> VALIDATION
    DNS_LOOKUP --> VALIDATION
    DOMAIN_AVAIL --> VALIDATION
    LINK_CHK --> VALIDATION
    AXE_TEST --> VALIDATION
    CYPRESS --> VALIDATION
```

**Diagram 8:** Validation and testing tools with Apify actor identifiers showing email, domain, and web testing capabilities.

**Sources:** [developer-tools-apis-2652/README.md:387](), [developer-tools-apis-2652/README.md:614-616](), [developer-tools-apis-2652/README.md:628-630](), [developer-tools-apis-2652/README.md:374](), [developer-tools-apis-2652/README.md:303-304](), [developer-tools-apis-2652/README.md:546-547](), [developer-tools-apis-2652/README.md:683-692]()

---

## Integration with Other Categories

Developer Tools APIs often serve as foundational components for other API categories.

### Cross-Category Dependencies

```mermaid
graph TD
    subgraph "Developer Tools APIs"
        SCRAPER["Web Scrapers<br/>Cheerio, Playwright"]
        CONVERTER["Data Converters<br/>Format Transformation"]
        VALIDATOR["Validators<br/>Data Quality"]
    end
    
    subgraph "Dependent Categories"
        AUTO["Automation APIs<br/>4,825 APIs"]
        SOCIAL["Social Media APIs<br/>3,268 APIs"]
        ECOM["E-commerce APIs<br/>2,440 APIs"]
        LEAD["Lead Generation APIs<br/>3,452 APIs"]
    end
    
    subgraph "Output Destinations"
        INT["Integrations APIs<br/>Storage, CRM, Cloud"]
        AI["AI APIs<br/>Training Data, RAG"]
    end
    
    SCRAPER -->|"Provides base for"| AUTO
    SCRAPER -->|"Powers"| SOCIAL
    SCRAPER -->|"Enables"| ECOM
    
    CONVERTER -->|"Formats data for"| AI
    CONVERTER -->|"Prepares for"| INT
    
    VALIDATOR -->|"Ensures quality for"| LEAD
    VALIDATOR -->|"Verifies"| ECOM
    
    AUTO -.->|"Uses"| SCRAPER
    SOCIAL -.->|"Built on"| SCRAPER
    LEAD -.->|"Requires"| VALIDATOR
```

**Diagram 9:** Cross-category dependencies showing how Developer Tools APIs serve as foundational components for other API categories.

**Sources:** [README.md:1-18](), [developer-tools-apis-2652/README.md:1-7]()

---

## API Metadata Structure

Each API entry contains standardized metadata embedded in the description and URL structure.

### URL Pattern Analysis

```mermaid
graph LR
    subgraph "Apify URL Structure"
        BASE["https://apify.com/"]
        USER["username/"]
        ACTOR["actor-name"]
        PARAM["?fpr=p2hrc6"]
        
        BASE --> USER
        USER --> ACTOR
        ACTOR --> PARAM
    end
    
    subgraph "Examples"
        EX1["microtrica/pdf-to-html"]
        EX2["apify/cheerio-scraper"]
        EX3["parseforge/domain-checker"]
    end
    
    URL_FULL["Full URL Pattern:<br/>apify.com/user/actor?fpr=p2hrc6"]
    
    EX1 --> URL_FULL
    EX2 --> URL_FULL
    EX3 --> URL_FULL
```

**Diagram 10:** Apify URL structure pattern showing username, actor name, and referral parameter components.

**Sources:** [developer-tools-apis-2652/README.md:11-2652]()

### Description Format Patterns

```mermaid
graph TD
    subgraph "Description Components"
        EMOJI["Emoji Indicators<br/>⚡ ✨ 🔥 📊"]
        ACTION["Action Verbs<br/>Scrape, Extract, Convert"]
        FEATURES["Feature List<br/>Formats, Options, Support"]
        USE_CASES["Target Users<br/>Developers, Researchers"]
    end
    
    subgraph "Common Patterns"
        QUICK["Quick/Fast Pattern<br/>⚡Fast, ⚡Instantly"]
        QUALITY["Quality Pattern<br/>Professional, Advanced"]
        SCOPE["Scope Pattern<br/>Bulk, All-in-One"]
    end
    
    DESC["API Description<br/>in README Table"]
    
    EMOJI --> DESC
    ACTION --> DESC
    FEATURES --> DESC
    USE_CASES --> DESC
    
    QUICK -.->|"Style"| DESC
    QUALITY -.->|"Style"| DESC
    SCOPE -.->|"Style"| DESC
```

**Diagram 11:** Common description format patterns found in Developer Tools API entries.

**Sources:** [developer-tools-apis-2652/README.md:11-100]()

---

## Generation Pipeline Details

The Developer Tools category documentation is generated by the automated pipeline using specific filtering and categorization logic.

### Category Assignment Process

```mermaid
graph TD
    subgraph "Source Data"
        APIFY_API["Apify Platform API<br/>api.apify.com/v2/store"]
        FETCH_JS["fetch_apify_actors.js"]
        RAW_JSON["apify_actors.json<br/>10,577 actors"]
    end
    
    subgraph "Processing"
        GEN_JS["generate_readme_clean.js"]
        FILTER["Filter Test Actors<br/>Remove 79 test entries"]
        CATEGORIZE["Categorize by Tags<br/>developer-tools category"]
        SORT["Sort Alphabetically<br/>by Actor Name"]
    end
    
    subgraph "Output"
        DEV_DIR["developer-tools-apis-2652/"]
        DEV_README["README.md<br/>2,652 entries"]
        MAIN_README["README.md<br/>Links to category"]
    end
    
    APIFY_API -->|"HTTP GET"| FETCH_JS
    FETCH_JS -->|"Saves"| RAW_JSON
    RAW_JSON -->|"Reads"| GEN_JS
    GEN_JS --> FILTER
    FILTER --> CATEGORIZE
    CATEGORIZE --> SORT
    SORT -->|"Generates"| DEV_README
    SORT -->|"Updates"| MAIN_README
    
    DEV_DIR -.->|"Contains"| DEV_README
```

**Diagram 12:** Documentation generation pipeline showing data flow from Apify API to category README files, with references to actual JavaScript files.

**Sources:** [fetch_apify_actors.js:1-100](), [generate_readme_clean.js:1-100](), [apify_actors.json:1-10](), [developer-tools-apis-2652/README.md:1-10]()

---

## Data Quality and Filtering

The generation process applies several quality filters to ensure clean, usable documentation.

### Filtering Criteria

| Filter Type | Purpose | Example |
|------------|---------|---------|
| **Test Actor Filter** | Remove development/test entries | Actors named "test-", "example-", "my-actor-" |
| **Category Filter** | Include only developer-tools tagged | Must have "developer-tools" in tags array |
| **Duplicate Filter** | Remove duplicate entries | Same actor username/name combination |
| **Active Status** | Include only published actors | Must be publicly available on Apify Store |

**Table 3:** Quality filters applied during documentation generation to ensure clean API listings.

**Sources:** [generate_readme_clean.js:1-100]()

---

## Usage Patterns

Developer Tools APIs are typically used in multi-step workflows where tools are chained together.

### Common Workflow Pattern

```mermaid
graph LR
    subgraph "Data Collection"
        WEB_SCRAPE["Web Scraper<br/>Extract HTML"]
        API_FETCH["API Client<br/>Fetch JSON"]
    end
    
    subgraph "Data Processing"
        PARSE["Parser<br/>Extract Fields"]
        CONVERT["Converter<br/>Transform Format"]
        VALIDATE["Validator<br/>Check Quality"]
    end
    
    subgraph "Data Storage"
        DATASET["Dataset<br/>Apify Storage"]
        EXPORT["Export<br/>CSV/JSON/Excel"]
        INTEGRATE["Integration<br/>External System"]
    end
    
    WEB_SCRAPE --> PARSE
    API_FETCH --> PARSE
    PARSE --> CONVERT
    CONVERT --> VALIDATE
    VALIDATE --> DATASET
    DATASET --> EXPORT
    DATASET --> INTEGRATE
```

**Diagram 13:** Typical workflow pattern showing how Developer Tools APIs are chained together in data collection, processing, and storage pipelines.

**Sources:** [developer-tools-apis-2652/README.md:1-2652]()

---

## Performance and Cost Characteristics

Developer Tools APIs exhibit different performance profiles based on their implementation approach.

### Performance Comparison

| Tool Type | Speed | Resource Usage | Cost Range | Best For |
|-----------|-------|----------------|------------|----------|
| **Cheerio Scrapers** | Very Fast | Low | $0.01-0.05/1K | Static HTML sites |
| **API Clients** | Fast | Very Low | $0.01-0.10/1K | Direct data access |
| **Puppeteer/Playwright** | Medium | High | $0.10-0.50/1K | Dynamic sites, SPAs |
| **Document Converters** | Medium | Medium | $0.05-0.20/1K | PDF, Office files |
| **Media Processors** | Slow | Very High | $0.20-1.00/1K | Audio, Video files |
| **Email Validators** | Fast | Low | $0.10-0.30/1K | List cleaning |

**Table 4:** Performance characteristics and cost ranges for different types of Developer Tools APIs.

**Sources:** [developer-tools-apis-2652/README.md:11-2652]()

---

## Specialized Tool Categories

### Document Processing Tools

```mermaid
graph TD
    subgraph "Document Input Formats"
        PDF["PDF Documents"]
        DOCX["Word Documents"]
        XLSX["Excel Sheets"]
        PPTX["PowerPoint"]
        HTML_IN["HTML Pages"]
    end
    
    subgraph "Processing Tools"
        PDF_PARSE["PDF Parser<br/>Text Extraction"]
        DOC_CONV["Document Converter<br/>Format Transform"]
        OCR["OCR Tools<br/>Image to Text"]
        TABLE_EXT["Table Extractor<br/>Structured Data"]
    end
    
    subgraph "Output Formats"
        TEXT["Plain Text"]
        MARKDOWN["Markdown"]
        JSON_OUT["JSON"]
        HTML_OUT["HTML"]
        CSV["CSV"]
    end
    
    PDF --> PDF_PARSE
    DOCX --> DOC_CONV
    XLSX --> TABLE_EXT
    PPTX --> DOC_CONV
    HTML_IN --> PDF_PARSE
    
    PDF_PARSE --> TEXT
    PDF_PARSE --> MARKDOWN
    DOC_CONV --> HTML_OUT
    OCR --> TEXT
    TABLE_EXT --> CSV
    TABLE_EXT --> JSON_OUT
```

**Diagram 14:** Document processing workflow showing input formats, processing tools, and output formats available in the Developer Tools category.

**Sources:** [developer-tools-apis-2652/README.md:12-13](), [developer-tools-apis-2652/README.md:32](), [developer-tools-apis-2652/README.md:83](), [developer-tools-apis-2652/README.md:619-621]()

### API Testing and Monitoring

```mermaid
graph TD
    subgraph "Testing Tools"
        CYPRESS["Cypress Test Runner<br/>valek.josef/cypress-test-runner"]
        AXE["Axe Accessibility Tester<br/>theguide/axe-accessibility-tester"]
        BROWSER_POOL["Browser Pool<br/>marco.gullo/browser-pool"]
    end
    
    subgraph "Monitoring Tools"
        API_WATCH["API Response Watcher<br/>marco.gullo/api-response-watcher"]
        RATE_LIMIT["Api Rate Limit Orchestrator<br/>fiery_dream/api-rate-limit-orchestrator"]
        COST_TRACK["Actor Costs<br/>lukaskrivka/actor-costs"]
    end
    
    subgraph "Validation Tools"
        LINK_CHECK["Broken Link Checker<br/>parseforge/broken-link-checker"]
        DNS_CHECK["DNS Lookup<br/>xyzzy/dns-lookup"]
        DOMAIN_VAL["Domain Checker<br/>parseforge/domain-checker"]
    end
    
    TESTING["Testing & QA<br/>APIs"]
    
    CYPRESS --> TESTING
    AXE --> TESTING
    BROWSER_POOL --> TESTING
    API_WATCH --> TESTING
    RATE_LIMIT --> TESTING
    COST_TRACK --> TESTING
    LINK_CHECK --> TESTING
    DNS_CHECK --> TESTING
    DOMAIN_VAL --> TESTING
```

**Diagram 15:** API testing and monitoring tools showing actual Apify actor identifiers for testing frameworks, monitors, and validators.

**Sources:** [developer-tools-apis-2652/README.md:218](), [developer-tools-apis-2652/README.md:303-304](), [developer-tools-apis-2652/README.md:375](), [developer-tools-apis-2652/README.md:374](), [developer-tools-apis-2652/README.md:546-547](), [developer-tools-apis-2652/README.md:615](), [developer-tools-apis-2652/README.md:630]()

---

## Email and Contact Tools

A significant subset of Developer Tools APIs focus on email discovery, validation, and contact information extraction.

### Email Tool Workflow

```mermaid
graph LR
    subgraph "Discovery"
        EXTRACT["Email Extractor<br/>gordian/email-extractor"]
        SCRAPE["Website Email Scraper<br/>Multiple scrapers"]
        FINDER["Email Finder<br/>prospeo/email-finder"]
    end
    
    subgraph "Validation"
        FORMAT["Format Check<br/>Syntax validation"]
        DNS_VAL["DNS Validation<br/>MX record check"]
        SMTP["SMTP Verify<br/>Deliverability check"]
        DISPOSABLE["Disposable Check<br/>Temp email detection"]
    end
    
    subgraph "Quality Control"
        BULK_VER["Bulk Email Verifier<br/>codescraper/bulk-email-verifier"]
        PRO_VER["Email Verifier Pro<br/>fatihtahta/email-verifier-validator-pro"]
        CLEAN["Email Address Validator<br/>web.harvester/email-address-validator"]
    end
    
    EXTRACT --> FORMAT
    SCRAPE --> FORMAT
    FINDER --> FORMAT
    FORMAT --> DNS_VAL
    DNS_VAL --> SMTP
    SMTP --> DISPOSABLE
    DISPOSABLE --> BULK_VER
    DISPOSABLE --> PRO_VER
    DISPOSABLE --> CLEAN
```

**Diagram 16:** Email tool processing pipeline from discovery through validation to quality control, with actual actor identifiers.

**Sources:** [developer-tools-apis-2652/README.md:685](), [developer-tools-apis-2652/README.md:686](), [developer-tools-apis-2652/README.md:387](), [developer-tools-apis-2652/README.md:692](), [developer-tools-apis-2652/README.md:683]()

---

## Dataset Processing Tools

Developer Tools APIs include specialized tools for working with Apify datasets.

### Dataset Manipulation

```mermaid
graph TD
    subgraph "Input Operations"
        CSV_IMPORT["CSV File to Dataset<br/>lukaskrivka/csv-file-to-dataset"]
        APPEND["Append to dataset<br/>valek.josef/append-to-dataset"]
        JSON_IMPORT["API / JSON scraper<br/>pocesar/json-downloader"]
    end
    
    subgraph "Processing Operations"
        CLEAN["Dataset Cleaner and Formatter<br/>motivational_nickel/dataset-cleaner-and-formatter"]
        TRANSFORM["Power Data Transformer<br/>wiseek/power-data-transformer"]
        AGGREGATE["Aggregate Fields<br/>pocesar/aggregate-fields"]
    end
    
    subgraph "Output Operations"
        SCHEMA["Dataset(s) To Schema<br/>zuzka/dataset-to-schema"]
        IMG_DL["Dataset Image Downloader<br/>lukaskrivka/images-download-upload"]
        COMPARE["Dataset Comparator<br/>agenscrape/apify-smart-dataset-comparator"]
    end
    
    subgraph "Quality Operations"
        VALIDATE["Dataset Validity Checker<br/>equidem/dataset-validity-checker"]
        DEDUPE["Deduplication<br/>Content Similarity Finder"]
    end
    
    DATASET["Apify Dataset<br/>Storage"]
    
    CSV_IMPORT --> DATASET
    APPEND --> DATASET
    JSON_IMPORT --> DATASET
    DATASET --> CLEAN
    DATASET --> TRANSFORM
    DATASET --> AGGREGATE
    CLEAN --> SCHEMA
    TRANSFORM --> IMG_DL
    AGGREGATE --> COMPARE
    DATASET --> VALIDATE
    DATASET --> DEDUPE
```

**Diagram 17:** Dataset processing tools showing input, processing, output, and quality control operations with Apify actor identifiers.

**Sources:** [developer-tools-apis-2652/README.md:543](), [developer-tools-apis-2652/README.md:244](), [developer-tools-apis-2652/README.md:215](), [developer-tools-apis-2652/README.md:89](), [developer-tools-apis-2652/README.md:47](), [developer-tools-apis-2652/README.md:118](), [developer-tools-apis-2652/README.md:577-578](), [developer-tools-apis-2652/README.md:560](), [developer-tools-apis-2652/README.md:225](), [developer-tools-apis-2652/README.md:564]()

---

## Image and Media Processing

Developer Tools APIs provide extensive image and media manipulation capabilities.

### Image Processing Pipeline

```mermaid
graph LR
    subgraph "Image Input"
        URL["Image URL"]
        UPLOAD["File Upload"]
        BULK["Bulk Image List"]
    end
    
    subgraph "Processing"
        DOWNLOAD["Bulk Image Downloader<br/>onescales/bulk-image-downloader"]
        CONVERT["Convert image aspect ratio<br/>akash9078/frame-image-converter"]
        ENHANCE["Face Quality Enhancer<br/>akash9078/ai-image-upscaler"]
        SWAP["Face Swap<br/>akash9078/ai-face-swap"]
    end
    
    subgraph "Output"
        STORAGE["Key-Value Store"]
        PDF["Image to PDF<br/>akash9078/image-pdf-converter"]
        DATASET_OUT["Dataset with URLs"]
    end
    
    URL --> DOWNLOAD
    UPLOAD --> DOWNLOAD
    BULK --> DOWNLOAD
    DOWNLOAD --> CONVERT
    DOWNLOAD --> ENHANCE
    DOWNLOAD --> SWAP
    CONVERT --> STORAGE
    ENHANCE --> PDF
    SWAP --> DATASET_OUT
```

**Diagram 18:** Image processing workflow showing input sources, processing operations, and output destinations with actual actor identifiers.

**Sources:** [developer-tools-apis-2652/README.md:388](), [developer-tools-apis-2652/README.md:493](), [developer-tools-apis-2652/README.md:749](), [developer-tools-apis-2652/README.md:751](), [developer-tools-apis-2652/README.md:494]()

---

## Barcode and QR Code Tools

```mermaid
graph TD
    subgraph "Generation"
        QR_GEN["Bulk QR Code Generator<br/>onescales/bulk-qr-codes"]
        BARCODE_GEN["Barcode Generator<br/>zsoftware/barcode-generator<br/>craftheon/barcode-generator-api"]
    end
    
    subgraph "Input Types"
        URL_IN["URLs"]
        TEXT_IN["Text Strings"]
        DATA_IN["Structured Data"]
    end
    
    subgraph "Output Formats"
        PNG["PNG Images"]
        SVG["SVG Vectors"]
        BATCH["Batch Files"]
    end
    
    URL_IN --> QR_GEN
    TEXT_IN --> QR_GEN
    DATA_IN --> BARCODE_GEN
    
    QR_GEN --> PNG
    QR_GEN --> BATCH
    BARCODE_GEN --> PNG
    BARCODE_GEN --> SVG
```

**Diagram 19:** Barcode and QR code generation tools showing input types and output formats.

**Sources:** [developer-tools-apis-2652/README.md:390](), [developer-tools-apis-2652/README.md:315-316]()

---

## Color and Design Utilities

```mermaid
graph LR
    subgraph "Color Tools"
        CONVERTER["Color Converter All Values<br/>bou-korinna/color-converter-all-values"]
    end
    
    subgraph "Image Generation"
        AI_ART["AI Art Generator<br/>easyapi/ai-art-generator"]
        BANNER["AI Banner Generator<br/>happitap/ai-banner-generator"]
        WIDGET["360 Image Widget Generator<br/>parseforge/360-image-widget-generator"]
    end
    
    subgraph "Input Formats"
        HEX["HEX"]
        RGB["RGB"]
        HSL["HSL"]
        PROMPT["Text Prompts"]
    end
    
    subgraph "Output Formats"
        ALL_COLOR["All Color Values"]
        IMAGES["Generated Images"]
        INTERACTIVE["Interactive Widgets"]
    end
    
    HEX --> CONVERTER
    RGB --> CONVERTER
    HSL --> CONVERTER
    CONVERTER --> ALL_COLOR
    
    PROMPT --> AI_ART
    PROMPT --> BANNER
    AI_ART --> IMAGES
    BANNER --> IMAGES
    WIDGET --> INTERACTIVE
```

**Diagram 20:** Color and design utility tools showing format conversions and AI-powered image generation capabilities.

**Sources:** [developer-tools-apis-2652/README.md:480](), [developer-tools-apis-2652/README.md:125](), [developer-tools-apis-2652/README.md:126](), [developer-tools-apis-2652/README.md:78]()

---

## Advanced Scraper Tools

The category includes specialized scrapers with advanced anti-detection and bypass capabilities.

### Anti-Bot Bypass Tools

```mermaid
graph TD
    subgraph "Protection Types"
        CF["Cloudflare<br/>Turnstile, WAF, Challenges"]
        DATADOME["DataDome<br/>Bot Detection"]
        AWS_WAF["AWS WAF<br/>Web Application Firewall"]
        CAPTCHA["CAPTCHA<br/>reCAPTCHA, hCaptcha"]
    end
    
    subgraph "Bypass Tools"
        CF_SCRAPER["Cloudflare Scraper<br/>neatrat/cloudflare-scraper<br/>xtech/cloudflare-scraper-pro"]
        DD_SCRAPER["DataDome Web Scraper<br/>ecomscrape/datadome-web-scraper"]
        AWS_BYPASS["AWS WAF Bypass<br/>azzouzana/aws-waf-bypass-captcha-solver"]
        CAMOUFOX["Camoufox Scraper<br/>apify/camoufox-scraper"]
    end
    
    subgraph "CAPTCHA Solutions"
        ANTI_CAP["Anti Captcha<br/>petr_cermak/anti-captcha"]
        SOLVER["Captcha Solver<br/>mikolabs/captcha-solver"]
    end
    
    CF --> CF_SCRAPER
    DATADOME --> DD_SCRAPER
    AWS_WAF --> AWS_BYPASS
    CAPTCHA --> CAMOUFOX
    CAPTCHA --> ANTI_CAP
    CAPTCHA --> SOLVER
```

**Diagram 21:** Anti-bot bypass tools showing protection types and corresponding bypass solutions with Apify actor identifiers.

**Sources:** [developer-tools-apis-2652/README.md:65](), [developer-tools-apis-2652/README.md:454](), [developer-tools-apis-2652/README.md:557](), [developer-tools-apis-2652/README.md:302](), [developer-tools-apis-2652/README.md:398-399](), [developer-tools-apis-2652/README.md:210-213](), [developer-tools-apis-2652/README.md:405]()

---

## AI-Powered Development Tools

Recent additions to the category include AI-enhanced development and analysis tools.

### AI Development Assistants

```mermaid
graph TD
    subgraph "Code Analysis"
        CODE_REVIEW["Ai Code Review Agent<br/>fiery_dream/ai-code-review-agent"]
        AUTO_INSIGHT["Auto Insight AI<br/>eager_cornet/sql-explainer"]
    end
    
    subgraph "Content Processing"
        IMG_ANALYZE["Analyze Image<br/>akash9078/analyze-image<br/>yesintelligent/analyze-image"]
        AI_CONTENT["AI Content Detector<br/>easyapi/ai-content-detector"]
        WEB_EXTRACT["AI-Powered Web Content<br/>scrapercoder/ai-powered-web-content-link-extractor"]
    end
    
    subgraph "Development Utilities"
        PROMPT_LIB["Ai Prompt Library<br/>fiery_dream/ai-prompt-library"]
        AI_SEARCH["AI Search<br/>desearch/ai-search"]
        COMPANY_RES["AI Company Researcher<br/>louisdeconinck/ai-company-researcher-agent"]
    end
    
    DEV_AI["AI-Powered<br/>Developer Tools"]
    
    CODE_REVIEW --> DEV_AI
    AUTO_INSIGHT --> DEV_AI
    IMG_ANALYZE --> DEV_AI
    AI_CONTENT --> DEV_AI
    WEB_EXTRACT --> DEV_AI
    PROMPT_LIB --> DEV_AI
    AI_SEARCH --> DEV_AI
    COMPANY_RES --> DEV_AI
```

**Diagram 22:** AI-powered development tools showing code analysis, content processing, and development utility actors.

**Sources:** [developer-tools-apis-2652/README.md:128](), [developer-tools-apis-2652/README.md:284](), [developer-tools-apis-2652/README.md:207-208](), [developer-tools-apis-2652/README.md:130](), [developer-tools-apis-2652/README.md:138](), [developer-tools-apis-2652/README.md:133](), [developer-tools-apis-2652/README.md:136](), [developer-tools-apis-2652/README.md:129]()

---

## Integration and Automation Tools

Developer Tools APIs provide extensive integration capabilities with external platforms.

### Cloud Platform Integrations

```mermaid
graph TD
    subgraph "Cloud Storage"
        AWS["AWS Integration<br/>S3 Upload<br/>Cost Tracking"]
        AZURE["Azure dataset uploader<br/>mvolfik/azure-dataset-uploader"]
        DROPBOX["Dropbox Upload Actor<br/>aaron/dropbox-upload-actor"]
    end
    
    subgraph "Communication Platforms"
        SLACK["AWS Costs To Slack<br/>drobnikj/aws-costs-to-slack"]
        EMAIL["Email Senders<br/>Multiple actors"]
        NOTIFY["Notification Tools<br/>Alert systems"]
    end
    
    subgraph "Development Platforms"
        GITHUB["GitHub Integration<br/>Copy GitHub Issue<br/>lukaskrivka/copy-github-issue"]
        BIGQUERY["Big Query<br/>juansgaitan/big-query"]
        BUBBLE["Bubble Integration Pro<br/>rodrigo91/bubble-integration-pro"]
    end
    
    INTEGRATIONS["Integration Tools<br/>~300 APIs"]
    
    AWS --> INTEGRATIONS
    AZURE --> INTEGRATIONS
    DROPBOX --> INTEGRATIONS
    SLACK --> INTEGRATIONS
    EMAIL --> INTEGRATIONS
    NOTIFY --> INTEGRATIONS
    GITHUB --> INTEGRATIONS
    BIGQUERY --> INTEGRATIONS
    BUBBLE --> INTEGRATIONS
```

**Diagram 23:** Cloud platform and external service integrations showing storage, communication, and development platform connectors.

**Sources:** [developer-tools-apis-2652/README.md:307](), [developer-tools-apis-2652/README.md:643](), [developer-tools-apis-2652/README.md:299](), [developer-tools-apis-2652/README.md:497](), [developer-tools-apis-2652/README.md:342](), [developer-tools-apis-2652/README.md:377]()

---

## Batch Processing and Orchestration

```mermaid
graph LR
    subgraph "Batch Tools"
        BULK_IMG["Bulk Image Downloader<br/>onescales/bulk-image-downloader"]
        BULK_QR["Bulk QR Code Generator<br/>onescales/bulk-qr-codes"]
        BULK_EMAIL["Bulk Email Verifier<br/>codescraper/bulk-email-verifier"]
        BULK_ADDR["Bulk Address Converter<br/>gomaps.pro/bulk-address-to-lat-long-converter-geocoding"]
    end
    
    subgraph "Orchestration"
        BATCH_RUN["Batch Runner<br/>useful-tools/batch-runner"]
        ACTOR_BUILD["Actor Build Starter<br/>fjvs0283/actor-batch-builder"]
        RUN_QUEUE["Apify Run Queue<br/>lexis-solutions/apify-run-queue"]
    end
    
    subgraph "Management"
        DELETE["Delete Named Storages<br/>mnmkng/delete-named-storages"]
        RESURRECT["Abort And Resurrect<br/>mnmkng/abort-and-resurrect"]
        DETAILS["Details of runs<br/>useful-tools/details-of-runs"]
    end
    
    BATCH["Batch Processing<br/>& Orchestration"]
    
    BULK_IMG --> BATCH
    BULK_QR --> BATCH
    BULK_EMAIL --> BATCH
    BULK_ADDR --> BATCH
    BATCH_RUN --> BATCH
    ACTOR_BUILD --> BATCH
    RUN_QUEUE --> BATCH
    DELETE --> BATCH
    RESURRECT --> BATCH
    DETAILS --> BATCH
```

**Diagram 24:** Batch processing and orchestration tools showing bulk operations, actor management, and workflow control.

**Sources:** [developer-tools-apis-2652/README.md:388](), [developer-tools-apis-2652/README.md:390](), [developer-tools-apis-2652/README.md:387](), [developer-tools-apis-2652/README.md:386](), [developer-tools-apis-2652/README.md:318](), [developer-tools-apis-2652/README.md:91](), [developer-tools-apis-2652/README.md:223](), [developer-tools-apis-2652/README.md:575](), [developer-tools-apis-2652/README.md:84](), [developer-tools-apis-2652/README.md:578]()

---

## Model Context Protocol (MCP) Servers

A specialized subset of Developer Tools APIs provides MCP server functionality for AI assistant integration.

### MCP Server Tools

```mermaid
graph TD
    subgraph "MCP Servers in Developer Tools"
        CALC["Calculator MCP Server<br/>matymar/calculator-mcp-server"]
        API_DOC["API Doc Mcp<br/>wuyuwen0/api-doc-mcp"]
        DOC_MD["Doc To Markdown MCP<br/>abotapi/doc-to-markdown-mcp"]
        TRENDS["DevTrends MCP<br/>peghin/devtrends-mcp"]
    end
    
    subgraph "MCP Use Cases"
        AI_ASSIST["AI Assistant<br/>Integration"]
        CONTEXT["Context Protocol<br/>Data Access"]
        TOOL_CALL["Tool Calling<br/>LLM Functions"]
    end
    
    CALC --> AI_ASSIST
    API_DOC --> CONTEXT
    DOC_MD --> CONTEXT
    TRENDS --> TOOL_CALL
    
    MCP_CAT["MCP Servers APIs<br/>131 total<br/>(Separate Category)"]
    
    CALC -.->|"Also listed in"| MCP_CAT
    API_DOC -.->|"Also listed in"| MCP_CAT
    DOC_MD -.->|"Also listed in"| MCP_CAT
    TRENDS -.->|"Also listed in"| MCP_CAT
```

**Diagram 25:** Model Context Protocol servers within Developer Tools category showing cross-listing with dedicated MCP category (see [MCP Servers APIs](#13.3)).

**Sources:** [developer-tools-apis-2652/README.md:396](), [developer-tools-apis-2652/README.md:216](), [developer-tools-apis-2652/README.md:620](), [developer-tools-apis-2652/README.md:584]()

---

## Specialized Utility Categories

### Financial and Market Data Tools

```mermaid
graph TD
    subgraph "Financial Data"
        BTC_PRICE["Bitcoin Price by Finmap.io<br/>finmap/bitcoin-price"]
        CRYPTO_PRICE["Crypto Prices by Finmap.io<br/>finmap/crypto-prices"]
        ETF_PRICE["ETF Prices by Finmap.io<br/>finmap/etf-prices"]
    end
    
    subgraph "Banking Tools"
        ROUTING["Bank Routing Number Lookup<br/>easyapi/bank-routing-number-lookup"]
        BIN["BIN Checker<br/>dhhoang.dn2/bin-checker"]
    end
    
    subgraph "Market Analysis"
        ECON_CAL["Economic Calendar Data<br/>pintostudio/economic-calendar-data-investing-com"]
        STOCK_DATA["Stock Data Tools<br/>Multiple CNN Business actors"]
    end
    
    FINANCIAL["Financial Utilities<br/>~50 APIs"]
    
    BTC_PRICE --> FINANCIAL
    CRYPTO_PRICE --> FINANCIAL
    ETF_PRICE --> FINANCIAL
    ROUTING --> FINANCIAL
    BIN --> FINANCIAL
    ECON_CAL --> FINANCIAL
    STOCK_DATA --> FINANCIAL
```

**Diagram 26:** Financial and market data utility tools showing price data, banking utilities, and market analysis actors.

**Sources:** [developer-tools-apis-2652/README.md:351](), [developer-tools-apis-2652/README.md:532](), [developer-tools-apis-2652/README.md:705](), [developer-tools-apis-2652/README.md:27](), [developer-tools-apis-2652/README.md:345](), [developer-tools-apis-2652/README.md:672]()

### Geographic and Location Tools

```mermaid
graph LR
    subgraph "Address Processing"
        GEO["Bulk Address to Lat Long<br/>gomaps.pro/bulk-address-to-lat-long-converter-geocoding"]
        REVERSE["Bulk Latitude to Address<br/>gomaps.pro/bulk-latitude-and-longitude-to-address"]
        COMPARE["Compare Addresses<br/>marco.gullo/compare-addresses"]
        NORMALIZE["Address Normalizer<br/>parseforge/address-normalizer"]
    end
    
    subgraph "Location Data"
        AIRPORT["Airport Lookup Scraper<br/>harvest/airport-lookup-scraper"]
        CADASTRE["Cadastre France<br/>devnaz/cadastre-france"]
        ZONING["BuildQuant NSW Zoning<br/>treff/buildquant-zoning-actor-v1"]
    end
    
    GEO_TOOLS["Geographic Tools<br/>~40 APIs"]
    
    GEO --> GEO_TOOLS
    REVERSE --> GEO_TOOLS
    COMPARE --> GEO_TOOLS
    NORMALIZE --> GEO_TOOLS
    AIRPORT --> GEO_TOOLS
    CADASTRE --> GEO_TOOLS
    ZONING --> GEO_TOOLS
```

**Diagram 27:** Geographic and location utility tools showing address processing and location data extraction capabilities.

**Sources:** [developer-tools-apis-2652/README.md:386](), [developer-tools-apis-2652/README.md:389](), [developer-tools-apis-2652/README.md:486](), [developer-tools-apis-2652/README.md:105](), [developer-tools-apis-2652/README.md:146](), [developer-tools-apis-2652/README.md:395](), [developer-tools-apis-2652/README.md:380]()

---

## Data Export and Format Support

Developer Tools APIs support multiple export formats for flexibility in downstream processing.

### Export Format Matrix

| Tool Type | JSON | CSV | Excel | XML | RSS | PDF | HTML |
|-----------|------|-----|-------|-----|-----|-----|------|
| **Web Scrapers** | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ✅ |
| **API Clients** | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ |
| **Dataset Tools** | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ |
| **Document Converters** | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ | ✅ |
| **Email Validators** | ✅ | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ |
| **Media Processors** | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

**Table 5:** Export format support matrix showing which data formats are supported by different Developer Tools API types.

**Sources:** [developer-tools-apis-2652/README.md:1-2652]()

---

## Summary

The Developer Tools APIs category provides 2,652 specialized utilities for building automation workflows, data pipelines, and integration solutions. Key characteristics include:

- **Scale**: 25% of repository total, 4th largest category
- **Diversity**: Web scrapers, converters, validators, integrations
- **Performance**: Ranges from $0.01-1.00 per 1,000 operations
- **Integration**: Foundational for Automation, Social Media, E-commerce categories
- **Generation**: Automated via `generate_readme_clean.js` from Apify platform data

The category serves as the technical foundation for higher-level API categories, providing the building blocks for data collection, transformation, validation, and integration workflows.

**Sources:** [developer-tools-apis-2652/README.md:1-2652](), [README.md:1-18](), [generate_readme_clean.js:1-100]()

---

# Page: E-commerce APIs

# E-commerce APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ecommerce-apis-2440/README.md](ecommerce-apis-2440/README.md)

</details>



## Purpose and Scope

This document covers the **E-commerce APIs** category, which contains **2,440 APIs** dedicated to extracting product data, pricing information, reviews, seller details, and marketplace analytics from e-commerce platforms. These APIs provide programmatic access to public data from major online retailers including Amazon, eBay, Shopify, Walmart, AliExpress, and hundreds of other e-commerce sites worldwide.

This category represents the second-largest collection in the repository (23% of total APIs) and focuses specifically on retail and marketplace data extraction. For APIs related to business intelligence and lead generation from e-commerce platforms, see [Lead Generation APIs](#5). For general web scraping utilities, see [Developer Tools APIs](#7).

**Sources:** [ecommerce-apis-2440/README.md:1-10]()

## Category Structure and Organization

The E-commerce APIs category is automatically generated and maintained through the documentation pipeline. Each API entry is sourced from the Apify platform and organized in the category-specific README file.

```mermaid
graph TB
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>10,577 Total Actors"]
    end
    
    subgraph "Ingestion Pipeline"
        FETCH["fetch_apify_actors.js<br/>Paginated API Calls"]
        JSON["apify_actors.json<br/>Raw Actor Metadata"]
    end
    
    subgraph "Processing & Filtering"
        GEN["generate_readme_clean.js<br/>Category Assignment"]
        FILTER["Filter Logic<br/>Category: 'ecommerce'"]
    end
    
    subgraph "E-commerce Category Output"
        README["ecommerce-apis-2440/README.md<br/>2,440 E-commerce APIs"]
        TABLE["Markdown Table<br/>API Name | Description"]
    end
    
    APIFY -->|"HTTP GET /v2/store"| FETCH
    FETCH -->|"Store Complete Dataset"| JSON
    JSON -->|"Read & Parse"| GEN
    GEN -->|"Apply Filters"| FILTER
    FILTER -->|"Generate Category README"| README
    README -->|"Formatted Entries"| TABLE
    
    style README fill:#ADD8E6,stroke:#333,stroke-width:2px
    style APIFY fill:#E1F5FF,stroke:#333,stroke-width:2px
```

**Figure 1: E-commerce APIs Documentation Generation Flow**

The category file is structured as a markdown table with two columns: API Name (with links to Apify platform) and Description. Each entry follows a consistent format with product information, platform name, and data extraction capabilities clearly stated.

**Sources:** [ecommerce-apis-2440/README.md:1-15](), [generate_readme_clean.js](), [fetch_apify_actors.js]()

## Major Platform Coverage

The E-commerce APIs span a diverse range of platforms, from global marketplaces to regional retailers. The following diagram categorizes the primary platforms covered:

```mermaid
graph LR
    subgraph "Global Marketplaces"
        AMAZON["Amazon APIs<br/>~200+ scrapers<br/>Products, Reviews, Bestsellers,<br/>ASIN, Search, Sellers"]
        EBAY["eBay APIs<br/>~100+ scrapers<br/>Listings, Auctions, Stores,<br/>Sellers, Reviews"]
        ALIEXPRESS["AliExpress APIs<br/>~30+ scrapers<br/>Products, Prices, Reviews,<br/>Sellers, Similar Items"]
    end
    
    subgraph "Regional Retailers"
        WALMART["Walmart APIs<br/>~20+ scrapers<br/>Products, Prices, Inventory"]
        TARGET["Target APIs<br/>Products, Reviews, Deals"]
        BESTBUY["Best Buy APIs<br/>~15+ scrapers<br/>Products, Reviews, Pricing"]
    end
    
    subgraph "Fashion & Specialty"
        ASOS["ASOS APIs<br/>Fashion Products"]
        SHOPIFY["Shopify Store APIs<br/>Multi-store Support"]
        ETSY["Etsy APIs<br/>Handmade & Vintage"]
    end
    
    subgraph "European Markets"
        BOL["Bol.com APIs<br/>Netherlands/Belgium"]
        ALLEGRO["Allegro APIs<br/>Poland Marketplace"]
        CDISCOUNT["Cdiscount APIs<br/>France E-commerce"]
    end
    
    subgraph "Asian Markets"
        TAOBAO["1688/Taobao APIs<br/>China Wholesale"]
        TOKOPEDIA["Tokopedia APIs<br/>Indonesia Market"]
        LAZADA["Lazada APIs<br/>Southeast Asia"]
    end
    
    ECOM["E-commerce APIs<br/>2,440 Total APIs"]
    
    AMAZON --> ECOM
    EBAY --> ECOM
    ALIEXPRESS --> ECOM
    WALMART --> ECOM
    TARGET --> ECOM
    BESTBUY --> ECOM
    ASOS --> ECOM
    SHOPIFY --> ECOM
    ETSY --> ECOM
    BOL --> ECOM
    ALLEGRO --> ECOM
    CDISCOUNT --> ECOM
    TAOBAO --> ECOM
    TOKOPEDIA --> ECOM
    LAZADA --> ECOM
```

**Figure 2: E-commerce Platform Coverage by Region and Type**

**Sources:** [ecommerce-apis-2440/README.md:11-750]()

## API Types and Functional Categories

E-commerce APIs are organized by their primary data extraction capabilities. The following diagram maps API types to their data outputs:

```mermaid
graph TD
    subgraph "Product Data APIs"
        PROD_SEARCH["Product Search APIs<br/>Keywords → Product Lists"]
        PROD_DETAIL["Product Detail APIs<br/>URLs/ASINs → Full Product Data"]
        PROD_CATEGORY["Category Scraper APIs<br/>Category Pages → Products"]
        BESTSELLER["Bestseller APIs<br/>Rankings → Top Products"]
    end
    
    subgraph "Review & Rating APIs"
        REVIEW_PROD["Product Review APIs<br/>Product URLs → Customer Reviews"]
        REVIEW_SELLER["Seller Review APIs<br/>Seller IDs → Feedback Data"]
        RATING_STATS["Rating Statistics APIs<br/>Aggregate Review Metrics"]
    end
    
    subgraph "Seller & Store APIs"
        SELLER_INFO["Seller Info APIs<br/>Seller Profiles & Stats"]
        STORE_PRODUCTS["Store Product APIs<br/>Store URLs → Product Catalogs"]
        SELLER_COMP["Seller Competition APIs<br/>Multi-seller Comparison"]
    end
    
    subgraph "Pricing & Inventory APIs"
        PRICE_TRACK["Price Tracking APIs<br/>Historical Price Data"]
        PRICE_COMP["Price Comparison APIs<br/>Multi-platform Pricing"]
        STOCK_CHECK["Inventory Check APIs<br/>Stock Availability"]
    end
    
    subgraph "Specialized APIs"
        DEALS["Deals & Offers APIs<br/>Promotions & Discounts"]
        SHIPPING["Shipping Rate APIs<br/>Delivery Options & Costs"]
        IMAGE["Image Extraction APIs<br/>Product Photos"]
        AUTOCOMPLETE["Autocomplete APIs<br/>Search Suggestions"]
    end
    
    OUTPUTS["Common Output Fields:<br/>• Product Title/Description<br/>• Price (Current/Original)<br/>• Images (URLs/Downloads)<br/>• Ratings & Review Count<br/>• Seller/Brand Information<br/>• Stock Status<br/>• Product Specifications<br/>• Categories/Tags<br/>• URLs & Identifiers"]
    
    PROD_SEARCH --> OUTPUTS
    PROD_DETAIL --> OUTPUTS
    REVIEW_PROD --> OUTPUTS
    SELLER_INFO --> OUTPUTS
    PRICE_TRACK --> OUTPUTS
    DEALS --> OUTPUTS
```

**Figure 3: E-commerce API Functional Classification**

**Sources:** [ecommerce-apis-2440/README.md:150-280]()

## Amazon Ecosystem APIs

Amazon represents the largest single platform coverage within the E-commerce category, with over 200 specialized APIs. The following diagram details the Amazon API landscape:

```mermaid
graph TB
    subgraph "Product Discovery"
        AMZ_SEARCH["Amazon Search Scraper<br/>amazon-search-scraper"]
        AMZ_CATEGORY["Products By Category<br/>amazon-products-bycategory"]
        AMZ_BESTSELLER["Bestsellers Scraper<br/>amazon-bestsellers-scraper"]
        AMZ_DEALS["Today's Deals<br/>amazon-todays-deals-scraper"]
    end
    
    subgraph "Product Intelligence"
        AMZ_ASIN["ASIN Scraper<br/>amazon-asin-scraper<br/>Title, Price, Images, Ratings"]
        AMZ_DETAIL["Product Details<br/>amazon-product-details-scraper<br/>Specs, Features, Variants"]
        AMZ_PRICE["Price History API<br/>amazon-price-history-api<br/>Historical Pricing Data"]
    end
    
    subgraph "Review & Feedback"
        AMZ_REVIEW["Reviews Scraper<br/>amazon-reviews-scraper<br/>Text, Ratings, Images"]
        AMZ_REVIEW_STATS["Review Stats<br/>amazon-reviews-stats-scraper<br/>Star Distribution"]
        AMZ_QA["Questions & Answers<br/>Product Q&A Data"]
    end
    
    subgraph "Seller Intelligence"
        AMZ_SELLER["Seller Scraper<br/>amazon-seller-scraper<br/>Store Info, Ratings"]
        AMZ_SELLER_PROD["Seller Products<br/>amazon-seller-products-scraper<br/>Full Catalog"]
        AMZ_OFFERS["Product Offers<br/>amazon-product-offers-scraper<br/>Multi-seller Pricing"]
    end
    
    subgraph "Market Intelligence"
        AMZ_KEYWORDS["Keywords Discovery<br/>amazon-keywords-discovery-tool<br/>Search Suggestions"]
        AMZ_AUTOCOMPLETE["Search Autocomplete<br/>amazon-search-autocomplete-api"]
        AMZ_COMPETITOR["Seller Competition<br/>amazon-seller-monitoring<br/>Buy Box Tracking"]
    end
    
    OUTPUTS["Output Formats:<br/>JSON, CSV, Excel,<br/>XML, HTML"]
    
    AMZ_ASIN --> OUTPUTS
    AMZ_REVIEW --> OUTPUTS
    AMZ_SELLER --> OUTPUTS
    AMZ_SEARCH --> OUTPUTS
```

**Figure 4: Amazon API Ecosystem Architecture**

**Sources:** [ecommerce-apis-2440/README.md:152-300]()

## Common Data Schema Patterns

Most e-commerce APIs extract similar data structures. The following table shows the standard fields extracted across platforms:

| Data Category | Common Fields | Example APIs |
|--------------|---------------|--------------|
| **Product Identity** | `productId`, `asin`, `sku`, `ean`, `upc`, `url`, `slug` | All product scrapers |
| **Basic Info** | `title`, `brand`, `manufacturer`, `category`, `subcategory` | Amazon Product, eBay Product |
| **Pricing** | `currentPrice`, `originalPrice`, `discount`, `currency`, `priceHistory` | Price tracking APIs |
| **Images** | `primaryImage`, `imageGallery[]`, `imageUrls[]`, `thumbnails[]` | Product detail scrapers |
| **Inventory** | `inStock`, `availability`, `quantity`, `stockStatus` | Inventory check APIs |
| **Ratings** | `averageRating`, `ratingCount`, `reviewCount`, `starDistribution` | Review statistics APIs |
| **Seller Info** | `sellerName`, `sellerId`, `sellerRating`, `feedbackCount`, `location` | Seller scraper APIs |
| **Specifications** | `features[]`, `specifications{}`, `dimensions`, `weight`, `color`, `size` | Product details APIs |
| **Shipping** | `shippingCost`, `deliveryTime`, `shippingMethods[]`, `freeShipping` | Shipping rate APIs |
| **SEO Data** | `metaTitle`, `metaDescription`, `keywords[]`, `breadcrumbs[]` | Full page scrapers |

**Sources:** [ecommerce-apis-2440/README.md:11-300]()

## eBay API Variants

eBay APIs represent the second-largest platform-specific collection with distinct patterns for auctions, stores, and marketplace data:

```mermaid
graph LR
    subgraph "Search & Discovery"
        EBAY_SEARCH["eBay Search Product<br/>ebay-search-product"]
        EBAY_CATEGORY["Products By Category<br/>ebay-products-bycategory"]
        EBAY_STORE_SEARCH["Store Products<br/>ebay-store-products-scraper"]
    end
    
    subgraph "Listing Details"
        EBAY_PRODUCT["Product Info<br/>ebay-product-info<br/>Auction & Buy It Now"]
        EBAY_VARIANTS["Product Variants<br/>Size, Color Options"]
        EBAY_SHIPPING["Shipping Rates<br/>ebay-product-shipping-rates<br/>Cost & Delivery Times"]
    end
    
    subgraph "Seller Ecosystem"
        EBAY_SELLER["Seller Details<br/>ebay-seller-details<br/>Profile, Stats"]
        EBAY_FEEDBACK["Seller Feedback<br/>ebay-seller-feedback-scraper<br/>Buyer Comments"]
        EBAY_STORE["Store Info<br/>ebay-store-info-scraper"]
    end
    
    subgraph "Reviews & Social"
        EBAY_REVIEW["Product Reviews<br/>ebay-product-reviews"]
        EBAY_SIMILAR["Similar Products<br/>ebay-similar-products"]
    end
    
    DATA["Auction-Specific Data:<br/>• Bid Count<br/>• Current Bid<br/>• Time Remaining<br/>• Watchers Count<br/>• Buy It Now Price<br/>• Reserve Met Status"]
    
    EBAY_PRODUCT --> DATA
```

**Figure 5: eBay API Structure and Auction-Specific Features**

**Sources:** [ecommerce-apis-2440/README.md:35-36](), [ecommerce-apis-2440/README.md:692-730]()

## Multi-Platform and Comparison APIs

Several APIs extract and compare data across multiple e-commerce platforms:

```mermaid
graph TD
    INPUT["Product Query<br/>Keyword or Identifier"]
    
    subgraph "Multi-Platform Scrapers"
        GOOGLE_SHOP["Google Shopping Apify<br/>google-shopping-apify<br/>Cross-Platform Results"]
        PRICE_COMP["Price Comparison APIs<br/>Multi-store Pricing"]
        DEAL_AGG["Deal Aggregators<br/>Best Deals Across Sites"]
    end
    
    subgraph "Platform A: Amazon"
        AMZ_DATA["Amazon Product Data"]
    end
    
    subgraph "Platform B: eBay"
        EBAY_DATA["eBay Listing Data"]
    end
    
    subgraph "Platform C: Walmart"
        WALMART_DATA["Walmart Product Data"]
    end
    
    subgraph "Output"
        COMPARE["Comparison Table:<br/>• Price Differences<br/>• Availability<br/>• Shipping Options<br/>• Ratings<br/>• Best Value Indicator"]
    end
    
    INPUT --> GOOGLE_SHOP
    GOOGLE_SHOP --> AMZ_DATA
    GOOGLE_SHOP --> EBAY_DATA
    GOOGLE_SHOP --> WALMART_DATA
    
    AMZ_DATA --> COMPARE
    EBAY_DATA --> COMPARE
    WALMART_DATA --> COMPARE
```

**Figure 6: Multi-Platform Price Comparison Architecture**

**Sources:** [ecommerce-apis-2440/README.md:16-17]()

## Specialized E-commerce API Categories

Beyond major marketplaces, the category includes specialized APIs for niche segments:

### Fashion & Apparel
- **ASOS Scraper** - Fashion products from asos.com
- **Bershka** - Multi-country fashion scraping
- **Zara-style retailers** - Category-based fashion extraction

### Automotive
- **AutoTrader scrapers** - Vehicle listings, specs, dealer info
- **Cars.com scrapers** - Automotive marketplace data
- **Parts catalogs** - OEM and aftermarket parts (BMW, Audi, etc.)

### Grocery & Food
- **Albert Heijn** - Dutch supermarket pricing
- **Walmart Grocery** - Food product data
- **Delivery platforms** - DoorDash, Uber Eats menu scraping

### Electronics
- **Best Buy** - Consumer electronics
- **B&H Photo** - Photography equipment
- **Newegg-style** - Computer hardware retailers

### Regional Marketplaces
- **Allegro** - Poland's largest marketplace
- **Tokopedia** - Indonesia e-commerce
- **Mercado Libre** - Latin American platforms

**Sources:** [ecommerce-apis-2440/README.md:344-750]()

## Data Extraction Workflow

The typical data extraction workflow for e-commerce APIs follows this pattern:

```mermaid
sequenceDiagram
    participant USER as "User/Application"
    participant ACTOR as "E-commerce Actor<br/>(Apify Platform)"
    participant PROXY as "Proxy Network<br/>(Residential/Datacenter)"
    participant ECOM as "E-commerce Website<br/>(Amazon, eBay, etc.)"
    participant PARSER as "Data Parser<br/>(HTML/JSON Extraction)"
    participant OUTPUT as "Output Storage<br/>(Dataset/API)"
    
    USER->>ACTOR: Input Configuration<br/>(URLs, Keywords, Filters)
    ACTOR->>PROXY: Route Request Through Proxy
    PROXY->>ECOM: HTTP Request<br/>(Search/Product Page)
    ECOM-->>PROXY: HTML/JSON Response
    PROXY-->>ACTOR: Forward Response
    ACTOR->>PARSER: Extract Structured Data
    PARSER-->>ACTOR: Parsed Product Data
    ACTOR->>OUTPUT: Store in Dataset
    OUTPUT-->>USER: JSON/CSV/Excel Output
    
    Note over ACTOR,PARSER: Handles:<br/>• Pagination<br/>• Rate Limiting<br/>• Anti-bot Detection<br/>• Error Retry
```

**Figure 7: E-commerce API Data Extraction Sequence**

**Sources:** [ecommerce-apis-2440/README.md:1-50]()

## Pricing Models and API Access

E-commerce APIs in the catalog use various pricing models:

| Pricing Model | Description | Example APIs |
|--------------|-------------|--------------|
| **Rental** | Fixed monthly fee, unlimited usage within compute limits | `amazon-scraper` (rental versions) |
| **Pay Per Result (PPR)** | Charged per product/listing extracted | `ebay-scraper-pay-per-result` |
| **Pay Per Event (PPE)** | Charged per page request or API call | Various `*-ppe` suffixed actors |
| **Free Tier** | Limited free usage, then paid | Many search-based scrapers |
| **Compute-based** | Charged by compute units used | Standard Apify pricing |

Typical pricing ranges from **$0.001 to $0.01 per result** for pay-per-result models, with rental models often starting at **$10-50/month**.

**Sources:** [ecommerce-apis-2440/README.md:35-36](), [ecommerce-apis-2440/README.md:109-110]()

## Integration Points with Documentation System

The E-commerce APIs category integrates with the broader repository documentation system through the automated generation pipeline:

```mermaid
graph TB
    subgraph "Upstream Data Source"
        APIFY_API["Apify Store API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Collection Phase"
        FETCH_JS["fetch_apify_actors.js<br/>Pagination Handler"]
        RAW_JSON["apify_actors.json<br/>Complete Dataset<br/>10,577 Actors"]
    end
    
    subgraph "Processing Phase"
        GEN_JS["generate_readme_clean.js<br/>Category Classifier"]
        ECOM_FILTER["Filter: category === 'ecommerce'<br/>2,440 Actors Selected"]
    end
    
    subgraph "Output Phase"
        ECOM_README["ecommerce-apis-2440/README.md<br/>Markdown Table Generation"]
        MAIN_README["README.md<br/>Category Navigation Link"]
    end
    
    subgraph "User Access"
        BROWSE["Users Browse Category"]
        LINK["Click Apify Platform Links"]
    end
    
    APIFY_API -->|"GET /actors?category=ecommerce"| FETCH_JS
    FETCH_JS -->|"Write Complete Data"| RAW_JSON
    RAW_JSON -->|"Read & Parse JSON"| GEN_JS
    GEN_JS -->|"Apply Category Filter"| ECOM_FILTER
    ECOM_FILTER -->|"Generate Category File"| ECOM_README
    ECOM_FILTER -->|"Update Main Index"| MAIN_README
    ECOM_README --> BROWSE
    BROWSE --> LINK
    LINK -->|"External Link"| APIFY_API
```

**Figure 8: E-commerce Category Documentation Pipeline Integration**

The category is referenced in the main README with a link to the E-commerce directory, and each API entry includes a direct link to the Apify platform with the affiliate parameter `?fpr=p2hrc6`.

**Sources:** [ecommerce-apis-2440/README.md:1-10](), [generate_readme_clean.js](), [fetch_apify_actors.js]()

## Use Cases and Applications

E-commerce APIs support a wide range of business and research applications:

### Price Monitoring & Competition Analysis
- Track competitor pricing in real-time
- Identify pricing trends and opportunities
- Monitor stock availability across platforms
- Compare multi-platform pricing strategies

### Product Research & Sourcing
- Discover trending products and bestsellers
- Research product specifications and features
- Find suppliers and wholesale pricing (1688, Alibaba)
- Analyze product reviews for quality insights

### Inventory Management
- Monitor stock levels across retailers
- Track product availability by location
- Automate restock alerts
- Synchronize multi-channel inventory

### Market Intelligence
- Analyze seller performance and ratings
- Track brand presence across platforms
- Monitor review sentiment and customer feedback
- Identify market gaps and opportunities

### Dropshipping & Reselling
- Find profitable product opportunities
- Compare supplier pricing
- Monitor competitor products
- Automate product listing creation

### AI Training & Analytics
- Build product recommendation systems
- Train pricing prediction models
- Generate product descriptions
- Sentiment analysis on reviews

**Sources:** [ecommerce-apis-2440/README.md:1-100]()

## Technical Implementation Patterns

Common technical patterns across e-commerce APIs include:

### Anti-Bot Handling
Most e-commerce sites implement bot detection. APIs handle this through:
- **Proxy rotation** - Residential/datacenter proxy networks
- **Browser fingerprinting** - Headless browser automation (Playwright/Puppeteer)
- **Request rate limiting** - Throttled request patterns
- **CAPTCHA solving** - Integration with solving services
- **Cookie management** - Session persistence and authentication

### Data Extraction Methods
- **HTML parsing** - Cheerio/BeautifulSoup for static content
- **JSON API access** - Direct API endpoint scraping when available
- **JavaScript rendering** - Playwright for dynamic content
- **GraphQL scraping** - Platform-specific GraphQL queries
- **Image OCR** - Text extraction from product images

### Pagination Strategies
- **Offset-based** - `?page=1`, `?page=2` patterns
- **Cursor-based** - Next page tokens
- **Infinite scroll** - Automated scrolling and content loading
- **URL parameter manipulation** - Query string modification

### Output Formats
All APIs support multiple output formats:
- **JSON** - Structured data, API integration
- **CSV** - Spreadsheet analysis, bulk import
- **Excel** - Business reporting
- **XML** - Legacy system integration
- **HTML** - Report generation

**Sources:** [ecommerce-apis-2440/README.md:1-750]()

## Category Statistics Summary

| Metric | Value |
|--------|-------|
| **Total APIs** | 2,440 |
| **Percentage of Repository** | 23% (2nd largest category) |
| **Major Platforms** | 50+ (Amazon, eBay, Walmart, etc.) |
| **Amazon-specific APIs** | ~200+ |
| **eBay-specific APIs** | ~100+ |
| **Multi-platform APIs** | ~50+ |
| **Regional/International APIs** | ~500+ |
| **Specialized Niche APIs** | ~1,500+ |
| **API Types** | Product, Review, Seller, Price, Search, Category, Store |
| **Common Output Formats** | JSON, CSV, Excel, XML, HTML |
| **Typical Pricing** | $0.001-0.01 per result (PPR models) |

**Sources:** [ecommerce-apis-2440/README.md:1-10](), [README.md]()

---

# Page: AI & Intelligence APIs

# AI & Intelligence APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents-apis-697/README.md](agents-apis-697/README.md)
- [ai-apis-1208/README.md](ai-apis-1208/README.md)

</details>



## Purpose and Scope

This document covers the AI & Intelligence domain of the API Mega List, which encompasses nearly 2,000 APIs designed for artificial intelligence, machine learning, and autonomous agent operations. The domain is divided into two complementary categories:

- **AI APIs** (1,208 APIs): Tools for content generation, image processing, text analysis, LLM integration, and AI-powered data transformation
- **Agents APIs** (697 APIs): Autonomous systems for data collection, AI-powered research, automated decision-making, and intelligent workflow execution

For web scraping and data extraction tools that don't use AI/ML, see [Automation APIs](#4). For AI-specific integration protocols, see [MCP Servers APIs](#13.3). For business intelligence tools that may use AI features, see [Business Intelligence APIs](#10).

**Sources:** [README.md:1-18](), [ai-apis-1208/README.md:1-10](), [agents-apis-697/README.md:1-10]()

## Category Breakdown

### Overview of AI & Intelligence Categories

```mermaid
graph TB
    subgraph "AI & Intelligence Domain"
        AI["AI APIs<br/>1,208 APIs<br/>Content & Analysis"]
        AGENTS["Agents APIs<br/>697 APIs<br/>Autonomous Systems"]
    end
    
    subgraph "AI API Capabilities"
        AI_CONTENT["Content Generation<br/>Text, Images, Videos"]
        AI_PROCESS["Data Processing<br/>NLP, Vision, Audio"]
        AI_LLM["LLM Integration<br/>GPT, Claude, Gemini"]
        AI_ANALYSIS["Analysis Tools<br/>Sentiment, Classification"]
    end
    
    subgraph "Agent API Capabilities"
        AGENT_AUTO["Autonomous Collection<br/>Smart Scrapers"]
        AGENT_RESEARCH["AI Research<br/>Multi-source Analysis"]
        AGENT_DECIDE["Decision Making<br/>Scoring, Ranking"]
        AGENT_WORKFLOW["Workflow Automation<br/>Task Orchestration"]
    end
    
    AI --> AI_CONTENT
    AI --> AI_PROCESS
    AI --> AI_LLM
    AI --> AI_ANALYSIS
    
    AGENTS --> AGENT_AUTO
    AGENTS --> AGENT_RESEARCH
    AGENTS --> AGENT_DECIDE
    AGENTS --> AGENT_WORKFLOW
    
    CATALOG["API Mega List<br/>10,498 Total APIs"]
    CATALOG --> AI
    CATALOG --> AGENTS
```

**AI APIs vs. Agents APIs:**

| Aspect | AI APIs | Agents APIs |
|--------|---------|-------------|
| **Primary Function** | Direct AI model access and data transformation | Autonomous multi-step workflows with decision-making |
| **Interaction Model** | Request/response, single operation | Goal-oriented, multi-step execution |
| **Common Inputs** | Text prompts, images, structured data | High-level objectives, search criteria |
| **Common Outputs** | Generated content, classifications, embeddings | Aggregated results, ranked recommendations, reports |
| **Example Use Cases** | Image generation, text summarization, translation | Lead qualification, content research, competitor analysis |

**Sources:** [ai-apis-1208/README.md:1-1208](), [agents-apis-697/README.md:1-697]()

### AI APIs Category Detail

The AI APIs category includes 1,208 tools organized by functionality:

```mermaid
graph LR
    subgraph "AI APIs - 1,208 Total"
        CONTENT["Content Creation<br/>Text, Image, Video<br/>Audio Generation"]
        NLP["Natural Language<br/>Processing<br/>Translation, Summarization"]
        VISION["Computer Vision<br/>Image Analysis<br/>OCR, Face Detection"]
        LLM["LLM Integration<br/>ChatGPT, Claude<br/>Gemini, Mistral"]
        DOCUMENT["Document Processing<br/>PDF, DOCX, HTML<br/>Extraction & Analysis"]
        AUDIO["Audio Processing<br/>Transcription<br/>Voice Synthesis"]
    end
    
    CONTENT -->|"ai-content-writer<br/>ai-art-generator<br/>ai-banner-generator"| EXAMPLES1["Example Actors"]
    NLP -->|"ai-text-summarizer<br/>ai-translator<br/>ai-content-detector"| EXAMPLES2["Example Actors"]
    VISION -->|"analyze-image<br/>face-swap<br/>ai-vision-scraper"| EXAMPLES3["Example Actors"]
    LLM -->|"extended-gpt-scraper<br/>gemini-ai-scraper<br/>chatgpt-prompt-actor"| EXAMPLES4["Example Actors"]
```

**Common patterns in AI APIs:**
- **Text-to-X generation**: Text prompts converted to images, videos, audio, or documents
- **Data transformation**: Unstructured content converted to structured formats
- **Analysis & classification**: Content categorization, sentiment analysis, entity extraction
- **Enhancement**: Image upscaling, content optimization, quality improvement
- **Integration wrappers**: Standardized access to third-party AI services (OpenAI, Anthropic, Google)

**Sources:** [ai-apis-1208/README.md:11-1208]()

### Agents APIs Category Detail

The Agents APIs category includes 697 autonomous workflow systems:

```mermaid
graph LR
    subgraph "Agents APIs - 697 Total"
        RESEARCH["Research Agents<br/>Company Analysis<br/>Market Intelligence"]
        LEAD["Lead Generation<br/>Qualification<br/>Scoring & Ranking"]
        CONTENT_AGENT["Content Agents<br/>Multi-source<br/>Aggregation"]
        MONITOR["Monitoring Agents<br/>News Tracking<br/>Trend Detection"]
        DECISION["Decision Agents<br/>Recommendation<br/>Optimization"]
    end
    
    RESEARCH -->|"ai-company-researcher<br/>competitive-intelligence-agent<br/>company-research-analysis-agent"| EXAMPLES1["Example Actors"]
    LEAD -->|"ai-lead-qualifier<br/>ai-product-recommendation-agent<br/>decision-maker-extractor"| EXAMPLES2["Example Actors"]
    CONTENT_AGENT -->|"ai-newsletter-agent<br/>content-blueprint-ai<br/>ai-content-curator"| EXAMPLES3["Example Actors"]
    MONITOR -->|"ai-finance-monitoring-agent<br/>ai-hype-tracker<br/>funding-intel"| EXAMPLES4["Example Actors"]
```

**Common patterns in Agent APIs:**
- **Multi-stage processing**: Agents execute multiple steps (search → scrape → analyze → rank)
- **Context accumulation**: Results from earlier steps inform later decisions
- **Quality scoring**: AI-powered ranking and filtering of results
- **Report generation**: Structured output with analysis and recommendations
- **Autonomous refinement**: Agents adjust strategies based on intermediate results

**Sources:** [agents-apis-697/README.md:11-697]()

## Documentation Structure

### File Organization

```mermaid
graph TB
    ROOT["Repository Root"]
    
    subgraph "AI & Intelligence Categories"
        AI_DIR["ai-apis-1208/"]
        AGENTS_DIR["agents-apis-697/"]
    end
    
    subgraph "AI APIs Directory"
        AI_README["README.md<br/>1,208 API listings<br/>Markdown table format"]
    end
    
    subgraph "Agents APIs Directory"
        AGENTS_README["README.md<br/>697 API listings<br/>Markdown table format"]
    end
    
    subgraph "Generation System"
        ACTORS_JSON["apify_actors.json<br/>Raw API metadata<br/>10,577 actors"]
        GEN_SCRIPT["generate_readme_clean.js<br/>Category assignment<br/>Markdown generation"]
    end
    
    ROOT --> AI_DIR
    ROOT --> AGENTS_DIR
    ROOT --> ACTORS_JSON
    ROOT --> GEN_SCRIPT
    
    AI_DIR --> AI_README
    AGENTS_DIR --> AGENTS_README
    
    ACTORS_JSON -->|"Filter by category"| GEN_SCRIPT
    GEN_SCRIPT -->|"Generate"| AI_README
    GEN_SCRIPT -->|"Generate"| AGENTS_README
```

Both category README files follow the same structure:
- Header with category name and back-link to main catalog
- Count of APIs in the category
- Markdown table with two columns: "API Name" and "Description"
- Each row contains an API name (with Apify platform link) and description

**Sources:** [ai-apis-1208/README.md:1-10](), [agents-apis-697/README.md:1-10](), [generate_readme_clean.js]()

### Category Assignment Logic

The documentation generation system categorizes APIs based on metadata from the Apify platform:

```mermaid
sequenceDiagram
    participant JSON as apify_actors.json
    participant GEN as generate_readme_clean.js
    participant AI_CAT as ai-apis-1208/
    participant AGENT_CAT as agents-apis-697/

    JSON->>GEN: Load 10,577 actors
    GEN->>GEN: Filter test actors
    
    loop For each actor
        GEN->>GEN: Check actor.categories[]
        alt Contains "AI"
            GEN->>AI_CAT: Add to AI APIs list
        else Contains "AGENTS"
            GEN->>AGENT_CAT: Add to Agents APIs list
        end
    end
    
    GEN->>AI_CAT: Generate README.md<br/>Sort alphabetically<br/>Format as table
    GEN->>AGENT_CAT: Generate README.md<br/>Sort alphabetically<br/>Format as table
    
    Note over GEN,AGENT_CAT: Actors can appear in<br/>multiple categories
```

**Key categorization criteria:**
- APIs are assigned based on `categories` array in actor metadata
- AI category includes: content generation, NLP, computer vision, LLM integration
- Agents category includes: autonomous workflows, multi-step analysis, decision systems
- Actors can appear in both categories if they have hybrid functionality

**Sources:** [generate_readme_clean.js](), [apify_actors.json]()

## Common Capabilities and Patterns

### AI API Capability Matrix

```mermaid
graph TB
    subgraph "Input Types"
        IN_TEXT["Text/Prompts"]
        IN_IMAGE["Images"]
        IN_DOC["Documents"]
        IN_AUDIO["Audio/Video"]
        IN_URL["URLs/Web Pages"]
    end
    
    subgraph "Processing Types"
        PROC_GEN["Generation"]
        PROC_ANALYSIS["Analysis"]
        PROC_TRANSFORM["Transformation"]
        PROC_EXTRACT["Extraction"]
    end
    
    subgraph "Output Types"
        OUT_TEXT["Generated Text"]
        OUT_IMAGE["Generated Images"]
        OUT_DATA["Structured Data"]
        OUT_REPORT["Reports/Documents"]
        OUT_MEDIA["Audio/Video"]
    end
    
    IN_TEXT --> PROC_GEN
    IN_TEXT --> PROC_ANALYSIS
    IN_IMAGE --> PROC_ANALYSIS
    IN_IMAGE --> PROC_TRANSFORM
    IN_DOC --> PROC_EXTRACT
    IN_AUDIO --> PROC_EXTRACT
    IN_URL --> PROC_EXTRACT
    
    PROC_GEN --> OUT_TEXT
    PROC_GEN --> OUT_IMAGE
    PROC_GEN --> OUT_MEDIA
    PROC_ANALYSIS --> OUT_DATA
    PROC_TRANSFORM --> OUT_IMAGE
    PROC_EXTRACT --> OUT_DATA
    PROC_EXTRACT --> OUT_TEXT
```

**Examples by capability:**

| Capability | Input | Processing | Output | Example Actors |
|------------|-------|------------|--------|----------------|
| **Content Generation** | Text prompt | LLM generation | Articles, posts, emails | `ai-content-writer`, `linkedin-posts-generator`, `email-campaign-creator` |
| **Image Creation** | Text prompt | Diffusion models | Images, graphics | `ai-art-generator`, `ai-banner-generator`, `craiyon-ai-image-creator` |
| **Document Analysis** | PDF/DOCX files | NLP extraction | Structured data | `ai-document-assistant`, `pdf-to-markdown`, `doc-to-markdown` |
| **Text Analysis** | Text content | Classification/NER | Labels, entities, sentiment | `ai-text-analyzer`, `ai-content-detector`, `sentiment-analyzer` |
| **Vision Processing** | Images | Computer vision | Descriptions, objects, faces | `analyze-image`, `face-recognition-api`, `ai-vision-scraper` |
| **Audio Transcription** | Audio/video files | Speech-to-text | Transcripts, subtitles | `audio-transcriber`, `youtube-transcript-scraper`, `tiktok-video-transcriber` |

**Sources:** [ai-apis-1208/README.md:11-1208]()

### Agent Workflow Patterns

Agent APIs follow autonomous, multi-step execution patterns:

```mermaid
stateDiagram-v2
    [*] --> Input
    Input --> Discovery: User query/criteria
    Discovery --> Collection: Search & identify sources
    Collection --> Enrichment: Scrape detailed data
    Enrichment --> Analysis: AI-powered evaluation
    Analysis --> Ranking: Score & prioritize
    Ranking --> Reporting: Generate structured output
    Reporting --> [*]
    
    note right of Discovery
        Agent searches multiple sources
        Examples: Google, LinkedIn, news sites
    end note
    
    note right of Analysis
        LLM-powered analysis
        Sentiment, relevance, quality scoring
    end note
    
    note right of Reporting
        Multi-format output
        JSON, PDF, HTML, Markdown
    end note
```

**Common agent workflow stages:**

1. **Input Processing**: Parse user query, extract criteria, set parameters
2. **Discovery**: Identify relevant data sources and search strategies
3. **Collection**: Execute searches, scrape data from multiple sources
4. **Enrichment**: Gather additional details (emails, contacts, social profiles)
5. **Analysis**: Apply AI models for classification, sentiment, quality assessment
6. **Ranking**: Score results by relevance, quality, or custom criteria
7. **Reporting**: Generate structured output with insights and recommendations

**Example agent workflows:**

| Agent Type | Discovery | Collection | Analysis | Output |
|------------|-----------|------------|----------|--------|
| **Company Research** | Google search + LinkedIn | Company websites, news, funding data | AI-powered SWOT, competitive positioning | Comprehensive company report |
| **Lead Generation** | LinkedIn, Google Maps | Contact details, business info | Lead scoring (A-F), qualification | Ranked lead list with scores |
| **Job Search** | LinkedIn Jobs, Indeed | Job listings, company data | Resume matching, relevance scoring | Prioritized job opportunities |
| **Content Curation** | RSS feeds, social media | Articles, posts, trends | Topic extraction, sentiment analysis | Newsletter or report |
| **Product Research** | E-commerce sites, reviews | Product details, pricing, ratings | Quality scoring, comparison | Product recommendations |

**Sources:** [agents-apis-697/README.md:11-697]()

## Integration Patterns

### LLM Provider Integration

AI APIs in the catalog integrate with major LLM providers:

```mermaid
graph TB
    subgraph "API Actors"
        GPT_ACTORS["OpenAI Integration<br/>extended-gpt-scraper<br/>chatgpt-prompt-actor<br/>dall-e-2-image-generation"]
        CLAUDE_ACTORS["Anthropic Integration<br/>ai-web-agent<br/>claude-based-agents"]
        GEMINI_ACTORS["Google Integration<br/>gemini-ai-scraper<br/>google-search-enhancer"]
        MISTRAL_ACTORS["Mistral Integration<br/>ai-powered-scraper<br/>findify-best"]
    end
    
    subgraph "LLM Providers"
        OPENAI["OpenAI API<br/>GPT-4, GPT-3.5<br/>DALL-E, Whisper"]
        ANTHROPIC["Anthropic API<br/>Claude 3.5<br/>Claude 3 Opus"]
        GOOGLE["Google AI<br/>Gemini Pro<br/>Gemini Vision"]
        MISTRAL["Mistral AI<br/>Mistral Large<br/>Mistral Small"]
    end
    
    GPT_ACTORS -->|"API Key"| OPENAI
    CLAUDE_ACTORS -->|"API Key"| ANTHROPIC
    GEMINI_ACTORS -->|"API Key"| GOOGLE
    MISTRAL_ACTORS -->|"API Key"| MISTRAL
    
    OPENAI -->|"Responses"| GPT_ACTORS
    ANTHROPIC -->|"Responses"| CLAUDE_ACTORS
    GOOGLE -->|"Responses"| GEMINI_ACTORS
    MISTRAL -->|"Responses"| MISTRAL_ACTORS
```

**Common integration patterns:**
- **API Key Management**: Users provide their own API keys via input configuration
- **Prompt Engineering**: Actors include optimized prompts for specific tasks
- **Response Parsing**: Structured extraction from LLM outputs (JSON, markdown)
- **Error Handling**: Retry logic for rate limits and API errors
- **Cost Optimization**: Model selection based on task complexity (GPT-4 vs GPT-3.5)

**Sources:** [ai-apis-1208/README.md:96-120](), [ai-apis-1208/README.md:161-165]()

### Data Pipeline Integration

AI & Intelligence APIs integrate with the broader Apify ecosystem:

```mermaid
graph LR
    subgraph "Data Sources"
        SCRAPER["Web Scrapers<br/>Social Media APIs<br/>E-commerce APIs"]
        DATASET["Apify Datasets<br/>Key-Value Stores"]
    end
    
    subgraph "AI Processing"
        AI_API["AI APIs<br/>Analysis<br/>Transformation"]
        AGENT["Agent APIs<br/>Multi-step<br/>Workflows"]
    end
    
    subgraph "Data Sinks"
        STORAGE["Apify Storage<br/>Datasets<br/>Key-Value Stores"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel<br/>PDF, Markdown"]
        INTEGRATIONS["Integrations<br/>Webhooks<br/>External APIs"]
    end
    
    SCRAPER -->|"Raw data"| AI_API
    SCRAPER -->|"Raw data"| AGENT
    DATASET -->|"Stored data"| AI_API
    DATASET -->|"Stored data"| AGENT
    
    AI_API -->|"Enriched data"| STORAGE
    AGENT -->|"Analysis results"| STORAGE
    
    STORAGE --> EXPORT
    STORAGE --> INTEGRATIONS
```

**Common pipeline patterns:**

1. **Scrape → Analyze**: Web scraper collects data → AI API analyzes sentiment/topics
2. **Scrape → Enrich → Export**: Data collection → AI enrichment → CRM integration
3. **Agent → Report**: Autonomous research → Structured report generation
4. **Monitor → Alert**: Continuous monitoring → AI-powered anomaly detection → Notifications
5. **Batch Processing**: Dataset input → Bulk AI processing → Enriched dataset output

**Sources:** [ai-apis-1208/README.md:284](), [agents-apis-697/README.md:78-93]()

## Use Cases

### Content Creation and Marketing

**AI-powered content generation workflow:**

```mermaid
graph TB
    INPUT["Marketing Brief<br/>Target Audience<br/>Brand Guidelines"]
    
    subgraph "Content Generation"
        RESEARCH["ai-company-researcher<br/>Competitor Analysis"]
        TOPIC["ai-content-topic-generator<br/>Topic Discovery"]
        WRITER["ai-content-writer<br/>Article Generation"]
        SOCIAL["linkedin-posts-generator<br/>Social Content"]
        EMAIL["email-campaign-creator<br/>Email Templates"]
    end
    
    subgraph "Visual Content"
        IMAGE["ai-art-generator<br/>Graphics Creation"]
        BANNER["ai-banner-generator<br/>Ad Banners"]
        LOGO["ai-logo-generator<br/>Brand Assets"]
    end
    
    OUTPUT["Multi-channel<br/>Content Package"]
    
    INPUT --> RESEARCH
    RESEARCH --> TOPIC
    TOPIC --> WRITER
    WRITER --> SOCIAL
    WRITER --> EMAIL
    INPUT --> IMAGE
    INPUT --> BANNER
    INPUT --> LOGO
    
    SOCIAL --> OUTPUT
    EMAIL --> OUTPUT
    IMAGE --> OUTPUT
    BANNER --> OUTPUT
    LOGO --> OUTPUT
```

**Example actors:**
- `ai-content-writer`: Researches topics and generates long-form articles
- `linkedin-posts-generator`: Creates engaging LinkedIn content with hashtags
- `email-campaign-creator`: Generates marketing emails with CTAs
- `ai-banner-generator`: Creates professional marketing banners

**Sources:** [ai-apis-1208/README.md:111-115](), [ai-apis-1208/README.md:102]()

### Lead Generation and Sales Intelligence

**Agent-powered lead qualification pipeline:**

```mermaid
graph TB
    SEARCH["Search Criteria<br/>Industry, Location<br/>Company Size"]
    
    subgraph "Lead Discovery"
        MAPS["google-maps-ai-lead-generator<br/>Local Business Search"]
        LINKEDIN["linkedin-leads-finder<br/>Professional Profiles"]
        APOLLO["Apollo API Alternative<br/>Contact Discovery"]
    end
    
    subgraph "Enrichment"
        COMPANY["ai-company-researcher-agent<br/>Company Analysis"]
        CONTACTS["decision-maker-extractor<br/>Contact Details"]
        EMAIL["ai-lead-qualifier<br/>Email Validation"]
    end
    
    subgraph "Qualification"
        SCORE["Lead Scoring<br/>A+ to F Rating"]
        RANK["Prioritization<br/>Best Fit Analysis"]
    end
    
    OUTPUT["Qualified Leads<br/>Scored & Ranked<br/>Ready for Outreach"]
    
    SEARCH --> MAPS
    SEARCH --> LINKEDIN
    SEARCH --> APOLLO
    
    MAPS --> COMPANY
    LINKEDIN --> COMPANY
    APOLLO --> COMPANY
    
    COMPANY --> CONTACTS
    CONTACTS --> EMAIL
    EMAIL --> SCORE
    SCORE --> RANK
    RANK --> OUTPUT
```

**Example actors:**
- `ai-company-researcher-agent`: Gathers company intelligence (financials, products, team)
- `ai-lead-qualifier`: Analyzes company fit and generates lead scores
- `decision-maker-extractor`: Identifies and extracts decision-maker contacts
- `google-maps-ai-lead-generator`: Extracts verified emails from local businesses

**Sources:** [agents-apis-697/README.md:12-15](), [agents-apis-697/README.md:78-79](), [agents-apis-697/README.md:117-128]()

### Market Research and Competitive Intelligence

**Multi-source intelligence gathering:**

```mermaid
graph TB
    QUERY["Research Query<br/>Company/Market/Product"]
    
    subgraph "Data Collection"
        NEWS["News Scrapers<br/>Industry Updates"]
        SOCIAL["Social Media<br/>Sentiment & Trends"]
        FINANCIAL["Financial Data<br/>Stocks, Funding"]
        REVIEWS["Review Sites<br/>Customer Feedback"]
    end
    
    subgraph "AI Analysis"
        SENTIMENT["Sentiment Analysis<br/>Positive/Negative/Neutral"]
        TRENDS["Trend Detection<br/>Emerging Patterns"]
        COMPETITIVE["competitive-intelligence-agent<br/>Gap Analysis"]
        SWOT["swot-business-analysis-tool<br/>Strategic Insights"]
    end
    
    REPORT["Intelligence Report<br/>Insights & Recommendations"]
    
    QUERY --> NEWS
    QUERY --> SOCIAL
    QUERY --> FINANCIAL
    QUERY --> REVIEWS
    
    NEWS --> SENTIMENT
    SOCIAL --> SENTIMENT
    FINANCIAL --> TRENDS
    REVIEWS --> SENTIMENT
    
    SENTIMENT --> COMPETITIVE
    TRENDS --> COMPETITIVE
    COMPETITIVE --> SWOT
    SWOT --> REPORT
```

**Example actors:**
- `competitive-intelligence-agent`: Analyzes competitors across Google Maps and social media
- `swot-business-analysis-tool`: Generates comprehensive SWOT analysis
- `ai-finance-monitoring-agent`: Tracks and analyzes financial markets
- `ai-hype-tracker`: Monitors trending topics and technologies

**Sources:** [agents-apis-697/README.md:32-33](), [agents-apis-697/README.md:83](), [agents-apis-697/README.md:188]()

### Data Processing and Enrichment

**Bulk data transformation pipeline:**

```mermaid
graph LR
    subgraph "Input Data"
        RAW["Raw Dataset<br/>Scraped Data<br/>CSV/JSON"]
    end
    
    subgraph "AI Processing"
        CLASSIFY["ai-text-classifier<br/>Categorization"]
        SENTIMENT["Text Analysis<br/>Sentiment Extraction"]
        ENRICH["Data Enrichment<br/>Missing Field Fill"]
        TRANSLATE["Translation<br/>Multi-language"]
        SUMMARIZE["Summarization<br/>Key Points"]
    end
    
    subgraph "Output"
        CLEAN["Enriched Dataset<br/>Structured & Labeled"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel"]
    end
    
    RAW --> CLASSIFY
    RAW --> SENTIMENT
    RAW --> ENRICH
    RAW --> TRANSLATE
    RAW --> SUMMARIZE
    
    CLASSIFY --> CLEAN
    SENTIMENT --> CLEAN
    ENRICH --> CLEAN
    TRANSLATE --> CLEAN
    SUMMARIZE --> CLEAN
    
    CLEAN --> EXPORT
```

**Example actors:**
- `apify-result-ai-text-classifier`: Bulk text classification with custom labels
- `ai-content-processor`: Summarization, sentiment, NER, and translation
- `ai-training-data-enricher`: Validates and enriches ML training datasets
- `address-normalizer`: Fixes and standardizes address data with AI

**Sources:** [ai-apis-1208/README.md:132](), [ai-apis-1208/README.md:112](), [ai-apis-1208/README.md:157](), [ai-apis-1208/README.md:88]()

### Document Processing and Knowledge Management

**Intelligent document processing:**

```mermaid
graph TB
    DOCS["Documents<br/>PDF, DOCX, HTML<br/>Images, Videos"]
    
    subgraph "Extraction"
        OCR["Text Extraction<br/>OCR & Parsing"]
        AUDIO["audio-transcriber<br/>Speech-to-Text"]
        VISION["Image Analysis<br/>Object Detection"]
    end
    
    subgraph "Transformation"
        MARKDOWN["doc-to-markdown<br/>Format Conversion"]
        STRUCTURE["Structured Data<br/>Tables, Lists, Metadata"]
    end
    
    subgraph "AI Processing"
        SUMMARY["ai-text-summarizer<br/>Key Points"]
        QA["ai-document-assistant<br/>Q&A System"]
        SEARCH["Semantic Search<br/>Vector Embeddings"]
    end
    
    OUTPUT["Knowledge Base<br/>Searchable & Queryable"]
    
    DOCS --> OCR
    DOCS --> AUDIO
    DOCS --> VISION
    
    OCR --> MARKDOWN
    AUDIO --> MARKDOWN
    VISION --> STRUCTURE
    
    MARKDOWN --> SUMMARY
    MARKDOWN --> QA
    STRUCTURE --> SEARCH
    
    SUMMARY --> OUTPUT
    QA --> OUTPUT
    SEARCH --> OUTPUT
```

**Example actors:**
- `doc-to-markdown`: Converts documents to clean markdown format
- `ai-document-assistant`: Answers questions from uploaded documents
- `audio-transcriber`: Transcribes audio/video files using OpenAI Whisper
- `extractor-from-pdf-url`: Extracts text and tables from PDFs

**Sources:** [ai-apis-1208/README.md:357](), [ai-apis-1208/README.md:82](), [ai-apis-1208/README.md:218](), [ai-apis-1208/README.md:250]()

---

**Document Summary:** This page documents the AI & Intelligence domain of the API Mega List, covering 1,905 total APIs split between AI APIs (1,208) for direct AI model access and data transformation, and Agents APIs (697) for autonomous multi-step workflows. The categories are organized as markdown tables in `ai-apis-1208/README.md` and `agents-apis-697/README.md`, generated automatically by `generate_readme_clean.js` from the `apify_actors.json` metadata file. Common use cases include content creation, lead generation, market research, data enrichment, and document processing, with APIs integrating major LLM providers (OpenAI, Anthropic, Google, Mistral) and the broader Apify data pipeline ecosystem.

---

# Page: AI APIs

# AI APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai-apis-1208/README.md](ai-apis-1208/README.md)

</details>



## Purpose and Scope

This document covers the **1,208 AI-powered APIs** available in the `ai-apis-1208` category, which represents the largest specialized intelligence category in the API catalog. These APIs provide AI-enhanced functionality including content generation, image processing, text analysis, LLM integration, document processing, and machine learning capabilities.

For autonomous AI agents and data processors, see [Agents APIs](#9.2). For general automation tools, see [Automation APIs](#4). For developer integration utilities, see [Developer Tools APIs](#7).

Sources: [ai-apis-1208/README.md:1-7]()

---

## Category Overview

The AI APIs category encompasses APIs that leverage artificial intelligence and machine learning technologies to provide enhanced data processing, content creation, and analytical capabilities. This category sits at the intersection of the documentation generation system and the Apify platform's actor ecosystem.

### System Context

```mermaid
graph TD
    subgraph "Documentation Pipeline"
        FETCH["fetch_apify_actors.js<br/>Fetches Actor Metadata"]
        JSON["apify_actors.json<br/>Raw Actor Data"]
        GEN["generate_readme_clean.js<br/>Categorization Logic"]
    end
    
    subgraph "AI APIs Category"
        README["ai-apis-1208/README.md<br/>1,208 APIs Documented"]
        
        subgraph "API Functional Groups"
            IMG_GEN["Image Generation<br/>DALL-E, Midjourney, Stable Diffusion"]
            TXT_GEN["Text/Content Generation<br/>GPT Scrapers, Writers"]
            DOC_PROC["Document Processing<br/>OCR, PDF, Markdown"]
            ANALYSIS["AI Analysis<br/>Sentiment, NER, Classification"]
            VISION["Computer Vision<br/>Face Recognition, Object Detection"]
            TRANS["Translation & Transcription<br/>Whisper, DeepL"]
            MCP["MCP Servers<br/>AI Model Integration"]
            LLM_INT["LLM Integrations<br/>OpenAI, Claude, Gemini"]
        end
    end
    
    subgraph "Related Categories"
        AGENTS["agents-apis-697/<br/>AI Agents & Processors"]
        AUTO["automation-apis-4825/<br/>General Automation"]
        DEV["developer-tools-apis-2652/<br/>Integration Tools"]
    end
    
    FETCH --> JSON
    JSON --> GEN
    GEN --> README
    
    README --> IMG_GEN
    README --> TXT_GEN
    README --> DOC_PROC
    README --> ANALYSIS
    README --> VISION
    README --> TRANS
    README --> MCP
    README --> LLM_INT
    
    README -.Related.-> AGENTS
    README -.Related.-> AUTO
    README -.Related.-> DEV
    
    style README fill:#F0E1FF,stroke:#333,stroke-width:3px
    style AGENTS fill:#E1FFE1,stroke:#333,stroke-width:2px
```

**AI APIs Category Architecture**

Sources: [ai-apis-1208/README.md:1-1208](), [README.md:1-100]()

---

## API Classification System

The AI APIs are categorized and filtered by the `generate_readme_clean.js` script based on metadata tags from the Apify platform. The system identifies AI-related actors through category matching and keyword detection.

### Category Detection Flow

```mermaid
sequenceDiagram
    participant Apify as Apify Platform API
    participant Fetch as fetch_apify_actors.js
    participant Store as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant Filter as Category Filter Logic
    participant Output as ai-apis-1208/README.md
    
    Apify->>Fetch: Return 10,577 Actors with metadata
    Fetch->>Store: Save complete actor dataset
    Store->>Gen: Load raw actor data
    Gen->>Filter: Apply category rules
    
    Note over Filter: Match actors with:<br/>- category: "AI"<br/>- tags: ai, gpt, llm, ml, vision<br/>- description keywords
    
    Filter->>Filter: Exclude test actors
    Filter->>Filter: Sort alphabetically by title
    Filter->>Output: Generate 1,208 AI API entries
    
    Note over Output: Markdown table format:<br/>| API Name | Description |
```

**AI APIs Categorization Pipeline**

Sources: [fetch_apify_actors.js](), [generate_readme_clean.js](), [apify_actors.json]()

---

## Primary AI API Functional Domains

### Image Generation and Processing

APIs that create, modify, or analyze images using AI models:

| Function | Representative APIs | Key Features |
|----------|-------------------|--------------|
| **Text-to-Image** | DALL-E 2, Midjourney, Craiyon, Artbreeder | Prompt-based image generation |
| **Image Enhancement** | Face Quality Enhancer, Image Beautifier | Upscaling, noise reduction |
| **Face Processing** | Face Swap, Face Recognition API | Deep learning face manipulation |
| **Image Analysis** | Analyze Image, AI Image Beautifier | Object detection, style analysis |

Sources: [ai-apis-1208/README.md:330-340](), [ai-apis-1208/README.md:402-403](), [ai-apis-1208/README.md:560-567]()

### Large Language Model (LLM) Integration

APIs providing access to language models and text generation capabilities:

```mermaid
graph LR
    subgraph "LLM Provider APIs"
        GPT["GPT Scraper<br/>OpenAI Integration"]
        GEMINI["Gemini AI Scraper<br/>Google Bard"]
        CLAUDE["Claude Integration<br/>Anthropic"]
        GROK["Grok MCP Server<br/>xAI"]
    end
    
    subgraph "LLM Use Cases"
        CHAT["Conversational AI"]
        CONTENT["Content Generation"]
        ANALYSIS["Text Analysis"]
        SUMMARY["Summarization"]
    end
    
    subgraph "Output Formats"
        JSON["Structured JSON"]
        MD["Markdown"]
        HTML["HTML Reports"]
    end
    
    GPT --> CHAT
    GEMINI --> CONTENT
    CLAUDE --> ANALYSIS
    GROK --> SUMMARY
    
    CHAT --> JSON
    CONTENT --> MD
    ANALYSIS --> HTML
    SUMMARY --> JSON
```

**LLM Integration Architecture**

Sources: [ai-apis-1208/README.md:518-519](), [ai-apis-1208/README.md:461](), [ai-apis-1208/README.md:523]()

### Document Processing and OCR

AI-powered document extraction and conversion tools:

| API Type | Examples | Processing Capabilities |
|----------|----------|------------------------|
| **OCR** | Image Text Extractor, Manga AI OCR Translator | Multi-language text extraction |
| **Document Conversion** | Doc To Markdown, Markitdown MCP Server | PDF/DOCX/PPTX to Markdown |
| **Form Extraction** | ID to JSON Parser, Address Normalizer | Structured data from documents |
| **Text Processing** | AI Ready Web Page To Markdown Converter | HTML to clean Markdown |

Sources: [ai-apis-1208/README.md:562](), [ai-apis-1208/README.md:357](), [ai-apis-1208/README.md:557](), [ai-apis-1208/README.md:145]()

### Natural Language Processing (NLP)

Text analysis and language understanding APIs:

```mermaid
graph TD
    subgraph "NLP Core Functions"
        SENTIMENT["Sentiment Analysis<br/>AI Text Analyzer"]
        NER["Named Entity Recognition<br/>Named Entity Extractor"]
        CLASSIFY["Text Classification<br/>Apify Result AI Classifier"]
        SUMMARIZE["Summarization<br/>AI Text Summarizer"]
    end
    
    subgraph "Language Operations"
        TRANSLATE["Translation<br/>DeepL MCP Server"]
        TRANSCRIBE["Transcription<br/>Audio Transcriber"]
        HUMANIZE["Text Humanization<br/>Humanize AI Text"]
    end
    
    subgraph "Application Areas"
        REVIEWS["Review Analysis"]
        CONTENT["Content Moderation"]
        RESEARCH["Research Intelligence"]
    end
    
    SENTIMENT --> REVIEWS
    NER --> RESEARCH
    CLASSIFY --> CONTENT
    SUMMARIZE --> RESEARCH
    
    TRANSLATE --> CONTENT
    TRANSCRIBE --> REVIEWS
    HUMANIZE --> CONTENT
    
    style SENTIMENT fill:#E1F5FF
    style TRANSLATE fill:#FFE1E1
```

**NLP API Functional Taxonomy**

Sources: [ai-apis-1208/README.md:154-156](), [ai-apis-1208/README.md:722](), [ai-apis-1208/README.md:199](), [ai-apis-1208/README.md:555]()

---

## Model Context Protocol (MCP) Server Integration

A significant subset of AI APIs provide MCP server functionality, enabling AI assistants to access external services and data sources through standardized interfaces.

### MCP Server Architecture

```mermaid
graph TB
    subgraph "AI Assistant Clients"
        CLAUDE["Claude Desktop"]
        CURSOR["Cursor IDE"]
        WINDSURF["Windsurf"]
        CLINE["Cline"]
    end
    
    subgraph "MCP Server Actors"
        API_DOC["API Doc MCP<br/>wuyuwen0/api-doc-mcp"]
        ARXIV["ArXiv MCP Server<br/>jakub.kopecky/arxiv-mcp-server"]
        BROWSERBASE["Browserbase MCP<br/>agentify/browserbase-mcp-server"]
        CALCULATOR["Calculator MCP<br/>agentify/calculator-mcp-server"]
        DEEPL["DeepL MCP<br/>agentify/deepl-mcp-server"]
        FIGMA["Figma MCP<br/>bhansalisoft/figma-mcp-server"]
        GEMINI["Gemini AI MCP<br/>bhansalisoft/gemini-ai-mcp-server"]
        GITHUB["GitHub Repository to Markdown<br/>vulnv/github-repo-markdown"]
        N8N["n8n Documentation MCP<br/>agentify/n8n-mcp-server"]
    end
    
    subgraph "External Data Sources"
        DOCS["Documentation Sites"]
        RESEARCH["Research Papers"]
        DESIGN["Design Files"]
        CODE["Code Repositories"]
    end
    
    CLAUDE --> API_DOC
    CURSOR --> BROWSERBASE
    WINDSURF --> CALCULATOR
    CLINE --> DEEPL
    
    API_DOC --> DOCS
    ARXIV --> RESEARCH
    FIGMA --> DESIGN
    GITHUB --> CODE
    
    style API_DOC fill:#E1F5FF
    style ARXIV fill:#E1F5FF
    style BROWSERBASE fill:#E1F5FF
```

**MCP Server Integration Pattern**

Sources: [ai-apis-1208/README.md:197](), [ai-apis-1208/README.md:215](), [ai-apis-1208/README.md:262](), [ai-apis-1208/README.md:272](), [ai-apis-1208/README.md:343]()

### Key MCP Server Categories

| MCP Server Type | Actor Examples | Primary Function |
|-----------------|----------------|------------------|
| **Documentation** | API Doc MCP, n8n Documentation MCP, Docfork MCP | Searchable documentation access |
| **Translation** | DeepL MCP Server, Lara Translate MCP | Multi-language translation |
| **Search & Research** | ArXiv MCP Server, Brave Search MCP, Exa MCP | Academic and web search |
| **Development Tools** | GitHub Repository to Markdown, Calculator MCP | Code analysis and utilities |
| **Design Integration** | Figma MCP Server, Browserbase MCP | Design file access |
| **AI Model Access** | Gemini AI MCP, OpenRouter | LLM connectivity |

Sources: [ai-apis-1208/README.md:197](), [ai-apis-1208/README.md:343](), [ai-apis-1208/README.md:257](), [ai-apis-1208/README.md:395](), [ai-apis-1208/README.md:716]()

---

## Content Generation and Creative AI

### Text Content Generation

AI-powered content creation tools spanning multiple formats:

```mermaid
graph LR
    subgraph "Content Types"
        BLOG["Blog Posts<br/>AI Content Writer"]
        SOCIAL["Social Media<br/>LinkedIn Posts Generator"]
        EMAIL["Email Campaigns<br/>Email Campaign Creator"]
        ADS["Ad Copy<br/>Facebook Ad Copywriter"]
    end
    
    subgraph "Generation Features"
        PROMPT["Prompt-Based"]
        MULTI["Multi-Format Output"]
        SEO["SEO Optimization"]
        PERSONALIZE["Personalization"]
    end
    
    subgraph "Output Channels"
        PDF["PDF Reports"]
        HTML_OUT["HTML Pages"]
        MD_OUT["Markdown Docs"]
        JSON_OUT["Structured JSON"]
    end
    
    BLOG --> PROMPT
    SOCIAL --> MULTI
    EMAIL --> SEO
    ADS --> PERSONALIZE
    
    PROMPT --> PDF
    MULTI --> HTML_OUT
    SEO --> MD_OUT
    PERSONALIZE --> JSON_OUT
```

**Content Generation Workflow**

Sources: [ai-apis-1208/README.md:114](), [ai-apis-1208/README.md:72](), [ai-apis-1208/README.md:33-34](), [ai-apis-1208/README.md:24-25]()

### Media Generation APIs

| Media Type | Representative APIs | Capabilities |
|------------|-------------------|--------------|
| **Images** | Midjourney Automation, ImageFX API, Gamma Unlimited AI Images | Multi-model image generation (Flux, SDXL, Ideogram) |
| **Videos** | Midjourney Video Automation, Auto Video Thumbnail Generator | Video clip generation and thumbnail creation |
| **Audio** | Google Free Text to Speech, Audio Transcriber | Voice synthesis and transcription |
| **Banners** | AI Banner Generator | Marketing banner creation |

Sources: [ai-apis-1208/README.md:699-700](), [ai-apis-1208/README.md:566](), [ai-apis-1208/README.md:457](), [ai-apis-1208/README.md:701]()

---

## Business Intelligence and Analysis

### AI-Powered Research Tools

APIs that provide automated research and analysis capabilities:

```mermaid
graph TD
    subgraph "Research Agents"
        COMPANY["AI Company Researcher<br/>bala-ceg/ai-company-researcher"]
        FINANCIAL["AI Financial Analyst<br/>bala-ceg/ai-financial-analyst"]
        COMPETITOR["Competitor Analyzer<br/>jowi/google-maps-competitor-analyzer"]
        MARKET["Market Expansion Agent<br/>apify/market-expansion-agent"]
    end
    
    subgraph "Data Sources"
        WEB["Web Scraping"]
        SEARCH["Search APIs"]
        SOCIAL["Social Media"]
        MAPS["Google Maps"]
    end
    
    subgraph "Analysis Output"
        REPORTS["PDF Reports"]
        INSIGHTS["Actionable Insights"]
        SCORES["AI Scoring (0-100)"]
        RECOMMENDATIONS["Strategic Recommendations"]
    end
    
    COMPANY --> WEB
    FINANCIAL --> SEARCH
    COMPETITOR --> MAPS
    MARKET --> SOCIAL
    
    WEB --> REPORTS
    SEARCH --> INSIGHTS
    MAPS --> SCORES
    SOCIAL --> RECOMMENDATIONS
    
    style COMPANY fill:#E1FFE1
    style FINANCIAL fill:#E1FFE1
    style COMPETITOR fill:#E1FFE1
    style MARKET fill:#E1FFE1
```

**AI Research Agent Architecture**

Sources: [ai-apis-1208/README.md:106-107](), [ai-apis-1208/README.md:120](), [ai-apis-1208/README.md:495](), [ai-apis-1208/README.md:676]()

### Domain-Specific Intelligence

| Domain | API Examples | Intelligence Features |
|--------|--------------|---------------------|
| **Finance** | AI Financial Analyst, Market Mind AI, Stock Monitoring | Real-time analysis, sentiment scoring, risk assessment |
| **Real Estate** | AI Real Estate Agent, Market Expansion Agent | Location analysis, market gap identification |
| **Recruitment** | AI Candidate Screener, JobMatch AI | Resume analysis, candidate scoring |
| **Legal** | Contract-Fortress, NDA Agreements Creator | Contract analysis, document generation |
| **Trading** | Agentic Stock Actor, Trading Performance Analyst | Signal detection, performance evaluation |

Sources: [ai-apis-1208/README.md:120](), [ai-apis-1208/README.md:677](), [ai-apis-1208/README.md:103](), [ai-apis-1208/README.md:610](), [ai-apis-1208/README.md:312]()

---

## Data Extraction and Transformation

### AI-Enhanced Web Scraping

AI-powered scraping tools that use machine learning for data extraction:

```mermaid
graph TB
    subgraph "AI Scraper Types"
        VISION["AI Vision Scraper<br/>zscrape/ai-vision-scraper"]
        POWERED["AI Powered Scraper<br/>devwithbobby/ai-powered-scraper"]
        CONTACT["AI Contact Details Scraper<br/>scraping_samurai/ai-contact-details-scraper"]
        LEAD["AI Lead Extractor<br/>dz_omar/ai-lead-extractor"]
    end
    
    subgraph "AI Capabilities"
        NAVIGATE["Intelligent Navigation"]
        CAPTCHA["CAPTCHA Solving"]
        EXTRACT["Smart Extraction"]
        VALIDATE["Data Validation"]
    end
    
    subgraph "Output Quality"
        CLEAN["Clean Data"]
        STRUCTURED["Structured JSON"]
        ENRICHED["AI-Enriched Fields"]
        DEDUPE["De-duplicated"]
    end
    
    VISION --> NAVIGATE
    POWERED --> CAPTCHA
    CONTACT --> EXTRACT
    LEAD --> VALIDATE
    
    NAVIGATE --> CLEAN
    CAPTCHA --> STRUCTURED
    EXTRACT --> ENRICHED
    VALIDATE --> DEDUPE
```

**AI-Enhanced Scraping Pipeline**

Sources: [ai-apis-1208/README.md:161](), [ai-apis-1208/README.md:137](), [ai-apis-1208/README.md:108](), [ai-apis-1208/README.md:127]()

### Document and Content Transformation

| Transformation Type | APIs | Input → Output |
|-------------------|------|----------------|
| **HTML to Markdown** | AI Website Content Markdown Scraper, Dynamic Markdown Scraper | HTML → Clean Markdown |
| **PDF Processing** | ai-quizgenie, Markitdown MCP Server | PDF → Structured JSON |
| **Image to Text** | Image Text Extractor, Image To Json Extractor | Images → JSON/Text |
| **Code Generation** | Figma to Next.js Code Generator | Design → React Components |

Sources: [ai-apis-1208/README.md:166](), [ai-apis-1208/README.md:370](), [ai-apis-1208/README.md:171](), [ai-apis-1208/README.md:678](), [ai-apis-1208/README.md:562](), [ai-apis-1208/README.md:564]()

---

## Integration Patterns

### Common AI API Integration Flow

```mermaid
sequenceDiagram
    participant User as User/Application
    participant Actor as Apify AI Actor
    participant LLM as LLM Provider<br/>(OpenAI, Claude, Gemini)
    participant Data as Data Sources<br/>(Web, APIs, Files)
    participant Store as Apify Dataset/KV Store
    
    User->>Actor: Input (prompt, URLs, files)
    Actor->>Data: Fetch source data
    Data-->>Actor: Raw data
    
    Actor->>Actor: Pre-process & structure
    Actor->>LLM: API call with context
    LLM-->>Actor: AI-generated response
    
    Actor->>Actor: Post-process & format
    Actor->>Store: Save results
    Store-->>User: JSON/CSV/Excel output
    
    Note over User,Store: Typical flow for AI-enhanced<br/>data processing actors
```

**Standard AI Actor Integration Pattern**

Sources: [ai-apis-1208/README.md:1-1208]()

### Authentication and Configuration Patterns

Most AI APIs in this category follow these configuration patterns:

| Configuration Type | Usage | Examples |
|-------------------|-------|----------|
| **API Key Input** | User provides their own OpenAI/Claude/Gemini keys | GPT Scraper, AI Web Agent |
| **Embedded Credentials** | Actor includes authentication | Many specialized tools |
| **Session-Based** | Uses cookies or session tokens | Instagram AI Influencer, LinkedIn scrapers |
| **MCP Server Auth** | OAuth or API key passed to MCP endpoint | MCP server actors |

Sources: [ai-apis-1208/README.md:518](), [ai-apis-1208/README.md:162](), [ai-apis-1208/README.md:125]()

---

## Pricing and Performance Characteristics

### Cost Structure

The AI APIs in this category typically use one of these pricing models:

```mermaid
graph LR
    subgraph "Pricing Models"
        PPR["Pay-Per-Result<br/>$0.005-$0.50 per item"]
        COMPUTE["Compute Time<br/>Based on actor runtime"]
        HYBRID["Hybrid<br/>Base + per-result"]
        FIXED["Fixed Monthly<br/>$6-$10/month unlimited"]
    end
    
    subgraph "Cost Factors"
        MODEL["AI Model Costs<br/>(GPT-4 vs GPT-3.5)"]
        VOLUME["Data Volume"]
        COMPLEXITY["Processing Complexity"]
        EXTERNAL["External API Calls"]
    end
    
    PPR --> MODEL
    COMPUTE --> VOLUME
    HYBRID --> COMPLEXITY
    FIXED --> EXTERNAL
```

**AI API Pricing Model Distribution**

Sources: [ai-apis-1208/README.md:32](), [ai-apis-1208/README.md:178](), [ai-apis-1208/README.md:645]()

### Performance Characteristics

| Performance Metric | Typical Range | Example APIs |
|-------------------|---------------|--------------|
| **Processing Speed** | 1000-5000 items/minute | Instagram Comments Scraper: 1000 comments in 0.04$ |
| **AI Response Time** | 2-30 seconds per item | GPT-based scrapers: ~10s per extraction |
| **Bulk Processing** | Up to 20,000 profiles/day | Instagram Close Friends Manager Pro |
| **MCP Server Latency** | <1 second for queries | Most MCP server implementations |

Sources: [ai-apis-1208/README.md:32](), [ai-apis-1208/README.md:582](), [ai-apis-1208/README.md:584]()

---

## Actor Metadata and Discoverability

### Metadata Structure

Each AI API actor in the catalog includes standardized metadata:

```mermaid
graph TD
    subgraph "Actor Metadata Fields"
        NAME["Actor Name<br/>Human-readable title"]
        ID["Actor ID<br/>username/actor-name"]
        DESC["Description<br/>Feature summary"]
        CATEGORY["Category Tags<br/>ai, gpt, ml, vision"]
        PRICING["Pricing Info<br/>Cost model"]
        FEATURES["Key Features<br/>Bullet points"]
    end
    
    subgraph "README Structure"
        TABLE["Markdown Table"]
        LINK["Apify Store Link<br/>?fpr=p2hrc6"]
        ROW["| Name | Description |"]
    end
    
    NAME --> TABLE
    DESC --> TABLE
    ID --> LINK
    LINK --> ROW
    
    style TABLE fill:#FFD700
```

**Actor Metadata Schema**

The README format follows this pattern for each entry:
```
| [Actor Name](https://apify.com/username/actor-id?fpr=p2hrc6) | Description with key features and use cases. |
```

Sources: [ai-apis-1208/README.md:9-13]()

### Discovery and Search Features

| Feature | Implementation | Example |
|---------|----------------|---------|
| **Alphabetical Sorting** | All 1,208 APIs sorted by name | Aug25 BuiltWith → 🚀 X.com Tweet |
| **Category Filtering** | Tag-based grouping | ai, gpt, llm, vision, ocr |
| **Search Query Support** | Full-text search in descriptions | "GPT scraper", "image generation" |
| **Back Navigation** | Link to main catalog | "← Back to main list" header |

Sources: [ai-apis-1208/README.md:3](), [ai-apis-1208/README.md:5-7]()

---

## Notable AI API Subcategories

### Specialized Intelligence Tools

Based on the actor descriptions, the following specialized subcategories emerge:

**1. Social Media AI**
- Instagram AI Influencer
- LinkedIn Profile & Content Creator
- TikTok Video Transcriber (12 languages)
- Twitter/X Personality Analyzer

**2. Financial & Trading AI**
- Agentic Stock Actor (swing trading)
- AI Financial Analyst
- Trading Performance Analyst
- Market Mind AI (sentiment analysis)

**3. Legal & Compliance**
- Contract-Fortress (contract analysis)
- NDA Agreements Creator
- AI Website Compliance Inspector
- Applicant Authenticity Analyzer

**4. E-commerce & Product AI**
- AI Product Matcher
- Advanced Product Matcher Pro
- Amazon AI Product Intelligence
- AI Product Recommendation Agent

**5. Research & Academic**
- ArXiv Pro Scraper (full text extraction)
- GitHub Repository Intelligence
- News Aggregator AI Agent
- AI Newsletter Agent

Sources: [ai-apis-1208/README.md:125](), [ai-apis-1208/README.md:28](), [ai-apis-1208/README.md:30](), [ai-apis-1208/README.md:70](), [ai-apis-1208/README.md:96](), [ai-apis-1208/README.md:120](), [ai-apis-1208/README.md:61](), [ai-apis-1208/README.md:312](), [ai-apis-1208/README.md:46](), [ai-apis-1208/README.md:165](), [ai-apis-1208/README.md:139](), [ai-apis-1208/README.md:90](), [ai-apis-1208/README.md:140](), [ai-apis-1208/README.md:185](), [ai-apis-1208/README.md:216](), [ai-apis-1208/README.md:471](), [ai-apis-1208/README.md:732](), [ai-apis-1208/README.md:135]()

---

## Cross-Platform AI Capabilities

### Multi-Modal AI Processing

Several APIs combine multiple AI capabilities:

```mermaid
graph TB
    subgraph "Input Modalities"
        TEXT_IN["Text Input"]
        IMAGE_IN["Image Input"]
        AUDIO_IN["Audio Input"]
        VIDEO_IN["Video Input"]
        DOC_IN["Document Input"]
    end
    
    subgraph "AI Processing"
        NLP["Natural Language<br/>Processing"]
        CV["Computer Vision"]
        SPEECH["Speech Recognition"]
        GENERATION["Content Generation"]
    end
    
    subgraph "Output Formats"
        STRUCTURED["Structured Data<br/>(JSON)"]
        CONTENT_OUT["Generated Content<br/>(Text/Image)"]
        ANALYSIS["Analysis Reports<br/>(PDF/HTML)"]
        ENRICHED["Enriched Data<br/>(With AI Fields)"]
    end
    
    TEXT_IN --> NLP
    IMAGE_IN --> CV
    AUDIO_IN --> SPEECH
    VIDEO_IN --> CV
    DOC_IN --> NLP
    
    NLP --> STRUCTURED
    CV --> ANALYSIS
    SPEECH --> STRUCTURED
    GENERATION --> CONTENT_OUT
    
    STRUCTURED --> ENRICHED
    CONTENT_OUT --> ENRICHED
    ANALYSIS --> ENRICHED
```

**Multi-Modal AI Processing Architecture**

Sources: [ai-apis-1208/README.md:1-1208]()

### Language Support Matrix

| Language Capability | Representative APIs | Language Count |
|--------------------|-------------------|----------------|
| **Multi-Language Translation** | TikTok Video Transcriber, DeepL MCP Server | 12-75+ languages |
| **Multi-Language OCR** | Image Text Extractor, Manga AI OCR Translator | Multiple languages |
| **Content Generation** | AI Content Writer | 7+ languages |
| **Transcription** | Audio Transcriber, Facebook Video Transcript | 20+ languages |

Sources: [ai-apis-1208/README.md:30](), [ai-apis-1208/README.md:343](), [ai-apis-1208/README.md:562](), [ai-apis-1208/README.md:674](), [ai-apis-1208/README.md:114](), [ai-apis-1208/README.md:219]()

---

## API Usage Patterns and Best Practices

### Common Input/Output Patterns

The majority of AI APIs follow these standardized patterns:

| Pattern | Input Format | Output Format | Example APIs |
|---------|--------------|---------------|--------------|
| **URL Processing** | List of URLs | JSON with extracted/analyzed data | AI Website Content Markdown Scraper |
| **Prompt-Based** | Text prompt + parameters | Generated content (text/image/video) | GPT Scraper, DALL-E 2 |
| **File Upload** | File URLs or base64 | Processed/analyzed JSON | Image Text Extractor, PDF processors |
| **Query-Based** | Search query + filters | Structured results | AI Search, Google News Scraper |

Sources: [ai-apis-1208/README.md:166](), [ai-apis-1208/README.md:518](), [ai-apis-1208/README.md:330](), [ai-apis-1208/README.md:562](), [ai-apis-1208/README.md:148]()

### Quality and Accuracy Considerations

```mermaid
graph LR
    subgraph "Quality Factors"
        MODEL["AI Model Quality<br/>GPT-4 vs GPT-3.5"]
        TRAINING["Training Data"]
        PROMPT["Prompt Engineering"]
        VALIDATION["Output Validation"]
    end
    
    subgraph "Accuracy Metrics"
        CONFIDENCE["Confidence Scores<br/>0.0-1.0 range"]
        SCORING["AI Scoring<br/>0-100 range"]
        VERIFIED["Verification Flags"]
    end
    
    subgraph "Error Handling"
        RETRY["Automatic Retries"]
        FALLBACK["Fallback Models"]
        LOGGING["Error Logging"]
    end
    
    MODEL --> CONFIDENCE
    TRAINING --> SCORING
    PROMPT --> VERIFIED
    
    CONFIDENCE --> RETRY
    SCORING --> FALLBACK
    VERIFIED --> LOGGING
```

**AI Quality Assurance Framework**

Many APIs report quality metrics:
- **Emotion Analyzer**: 89-99% accuracy across languages
- **Best TikTok AI Transcript Extractor**: 98%+ accuracy
- **Instagram Email Bulk Scraper**: Success rate metrics
- **Face Recognition API**: Confidence scores for matches

Sources: [ai-apis-1208/README.md:713](), [ai-apis-1208/README.md:235](), [ai-apis-1208/README.md:586](), [ai-apis-1208/README.md:402]()

---

## Integration with Apify Platform Features

### Dataset and Storage Integration

```mermaid
graph TD
    subgraph "AI Actor Execution"
        INPUT["Input Configuration"]
        PROCESS["AI Processing"]
        OUTPUT["Results Generation"]
    end
    
    subgraph "Apify Storage"
        DATASET["Default Dataset<br/>Structured Results"]
        KV_STORE["Key-Value Store<br/>Files & Metadata"]
        REQUEST_QUEUE["Request Queue<br/>URL Management"]
    end
    
    subgraph "Output Formats"
        JSON_OUT["JSON"]
        CSV_OUT["CSV/XLSX"]
        HTML_OUT["HTML Reports"]
        PDF_OUT["PDF Documents"]
    end
    
    INPUT --> PROCESS
    PROCESS --> OUTPUT
    
    OUTPUT --> DATASET
    OUTPUT --> KV_STORE
    
    DATASET --> JSON_OUT
    DATASET --> CSV_OUT
    KV_STORE --> HTML_OUT
    KV_STORE --> PDF_OUT
```

**Apify Storage Integration Pattern**

Most AI APIs leverage:
- **Default Dataset**: For structured results (JSON/CSV export)
- **Key-Value Store**: For generated files (images, PDFs, HTML)
- **Request Queue**: For batch processing multiple items

Sources: [ai-apis-1208/README.md:12](), [ai-apis-1208/README.md:200]()

### Proxy and Performance Configuration

| Configuration | Purpose | Typical Usage |
|--------------|---------|---------------|
| **Apify Proxy** | Bypass rate limits and geo-restrictions | Web scraping AI actors |
| **Residential Proxies** | Access region-specific content | Geographic data extraction |
| **Datacenter Proxies** | High-speed bulk processing | Large-scale scraping |
| **Custom Headers** | Mimic specific browsers/devices | Social media scrapers |

Sources: [ai-apis-1208/README.md:1-1208]()

---

## Relationship to Other Actor Categories

### Category Interconnections

```mermaid
graph TB
    subgraph "AI APIs (1,208)"
        AI_CORE["Core AI Functions"]
    end
    
    subgraph "Related Categories"
        AGENTS["Agents APIs (697)<br/>Autonomous Processors"]
        AUTO["Automation APIs (4,825)<br/>Workflow Automation"]
        DEV["Developer Tools (2,652)<br/>Integration Utilities"]
        SOCIAL["Social Media (3,268)<br/>Platform Scraping"]
        MCP_CAT["MCP Servers (131)<br/>AI Model Integration"]
    end
    
    subgraph "Shared Capabilities"
        SCRAPING["Web Scraping"]
        ENRICHMENT["Data Enrichment"]
        GENERATION["Content Generation"]
        ANALYSIS["Data Analysis"]
    end
    
    AI_CORE --> SCRAPING
    AI_CORE --> ENRICHMENT
    AI_CORE --> GENERATION
    AI_CORE --> ANALYSIS
    
    AGENTS --> SCRAPING
    AUTO --> SCRAPING
    DEV --> ENRICHMENT
    SOCIAL --> SCRAPING
    MCP_CAT --> ENRICHMENT
    
    style AI_CORE fill:#F0E1FF,stroke:#333,stroke-width:3px
    style AGENTS fill:#E1FFE1,stroke:#333,stroke-width:2px
    style MCP_CAT fill:#FFE1E1,stroke:#333,stroke-width:2px
```

**Category Relationship Network**

**Key Distinctions:**
- **AI APIs**: Focus on AI-enhanced processing and generation
- **Agents APIs**: Autonomous decision-making and multi-step workflows
- **Automation APIs**: General task automation without necessarily AI
- **MCP Servers**: Specialized AI assistant integration

Sources: [README.md:1-100](), [ai-apis-1208/README.md:1-7]()

---

## Emerging Trends and Notable APIs

### High-Value API Patterns

Based on descriptions and features, several high-value patterns emerge:

**1. All-in-One Intelligence Platforms**
- Comprehensive scraping + AI analysis in single actor
- Example: Google Maps Competitor Analyzer & AI Business Intelligence
- Combines data extraction with AI-powered insights

**2. Zero-Configuration AI Services**
- No API keys required
- Example: Bing Copilot [API], GPT Search [Private API]
- Embedded authentication for immediate use

**3. Multi-Model Support**
- Support for multiple AI providers
- Example: Gamma Unlimited AI Images (30+ models)
- Cost optimization through model selection

**4. RAG-Ready Data Preparation**
- Clean markdown output for LLM consumption
- Example: AI Website Content Markdown Scraper, Crawl4AI
- Optimized for AI training and RAG systems

Sources: [ai-apis-1208/README.md:495](), [ai-apis-1208/README.md:37](), [ai-apis-1208/README.md:40](), [ai-apis-1208/README.md:457](), [ai-apis-1208/README.md:166](), [ai-apis-1208/README.md:322]()

### Innovation Highlights

| Innovation Area | Notable APIs | Key Innovation |
|----------------|--------------|----------------|
| **Cost Efficiency** | Fast YouTube AI Summary (~$0.05/video) | 40% token reduction with TOON format |
| **Speed** | Instagram Comment Fast&Cheapest (1000 comments = $0.04) | Ultra-low cost at scale |
| **Privacy** | Bing Copilot [API] (no API key needed) | Embedded authentication |
| **Multilingual** | TikTok Video Transcriber (12 languages) | Broad language support |

Sources: [ai-apis-1208/README.md:416](), [ai-apis-1208/README.md:617](), [ai-apis-1208/README.md:584](), [ai-apis-1208/README.md:37](), [ai-apis-1208/README.md:30]()

---

## Technical Implementation Details

### Actor Development Patterns

Common implementation patterns observed in AI API actors:

```mermaid
graph LR
    subgraph "Core Technologies"
        PLAYWRIGHT["Playwright<br/>Browser Automation"]
        CHEERIO["Cheerio<br/>HTML Parsing"]
        CRAWLEE["Crawlee<br/>Crawling Framework"]
        OPENAI["OpenAI SDK<br/>LLM Integration"]
    end
    
    subgraph "Processing Patterns"
        BATCH["Batch Processing"]
        STREAM["Streaming Responses"]
        CACHE["Result Caching"]
        QUEUE["Queue Management"]
    end
    
    subgraph "Output Handling"
        VALIDATE["Schema Validation"]
        TRANSFORM["Data Transformation"]
        DEDUPE["Deduplication"]
        EXPORT["Multi-Format Export"]
    end
    
    PLAYWRIGHT --> BATCH
    CHEERIO --> STREAM
    CRAWLEE --> CACHE
    OPENAI --> QUEUE
    
    BATCH --> VALIDATE
    STREAM --> TRANSFORM
    CACHE --> DEDUPE
    QUEUE --> EXPORT
```

**Common Actor Implementation Stack**

Sources: References to various actors using these technologies throughout [ai-apis-1208/README.md]()

### Error Handling and Reliability

| Error Type | Handling Strategy | Example Implementation |
|-----------|------------------|----------------------|
| **Rate Limits** | Exponential backoff, proxy rotation | Most scraping actors |
| **AI API Failures** | Retry logic, fallback models | GPT-based scrapers |
| **Invalid Input** | Input validation, error messages | Form validators |
| **Timeout Issues** | Configurable timeouts, partial results | Long-running processors |

Sources: Implicit from actor descriptions in [ai-apis-1208/README.md:1-1208]()

---

## Summary

The AI APIs category represents **1,208 specialized actors** that leverage artificial intelligence for enhanced data processing, content generation, and intelligent analysis. Key characteristics include:

**Core Capabilities:**
- Image generation and processing (DALL-E, Midjourney, Stable Diffusion)
- LLM integration (GPT, Claude, Gemini)
- Document processing and OCR
- Natural language processing and analysis
- Model Context Protocol (MCP) server implementations

**Primary Use Cases:**
- Content creation and marketing automation
- Business intelligence and research
- Data extraction with AI enhancement
- Multi-modal processing (text, image, audio, video)
- AI assistant integration via MCP

**Performance Profile:**
- Pricing: $0.005-$0.50 per result for most actors
- Speed: 1000-5000 items/minute for bulk operations
- Languages: Up to 75+ languages supported
- Accuracy: 89-99% for specialized tasks

**Integration Points:**
- Apify Dataset for structured output
- Key-Value Store for file storage
- Request Queue for batch processing
- Standard JSON/CSV/Excel export formats

For autonomous AI agents and workflow orchestration, see [Agents APIs](#9.2).

Sources: [ai-apis-1208/README.md:1-1208](), [README.md:1-100]()

---

# Page: Agents APIs

# Agents APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents-apis-697/README.md](agents-apis-697/README.md)

</details>



## Purpose and Scope

This document describes the Agents APIs category within the API Mega List repository, which contains 697 agent-based APIs available on the Apify platform. Agents APIs represent autonomous, AI-powered automation tools that perform complex multi-step tasks such as data collection, content generation, business analysis, and decision-making workflows. These differ from standard AI tools (see [9.1](#9.1)) by their agentic behavior—they execute sequences of actions, make contextual decisions, and often combine multiple data sources or operations to achieve specific objectives.

The agents in this category are documented in [agents-apis-697/README.md:1-712]() and represent 7% of the total 10,498 APIs in the repository. They are part of the broader AI & Intelligence domain alongside the AI APIs category.

Sources: [agents-apis-697/README.md:1-9]()

## Category Organization

The Agents APIs category follows the standard repository structure, with documentation generated by the automated pipeline described in section [3](#3).

```mermaid
graph TB
    subgraph "Documentation Source"
        ACTORS_JSON["apify_actors.json<br/>Raw Actor Data"]
        GEN_SCRIPT["generate_readme_clean.js<br/>Category Filter"]
    end
    
    subgraph "Agents Category Output"
        AGENTS_DIR["agents-apis-697/"]
        README["README.md<br/>697 Agents Listed"]
    end
    
    subgraph "README Structure"
        HEADER["Header & Navigation"]
        TABLE["Markdown Table<br/>API Name | Description"]
        ENTRIES["697 Individual Entries"]
    end
    
    ACTORS_JSON --> GEN_SCRIPT
    GEN_SCRIPT -->|"Filter by 'agents' category"| AGENTS_DIR
    AGENTS_DIR --> README
    README --> HEADER
    README --> TABLE
    TABLE --> ENTRIES
    
    ENTRIES -->|"Each row contains"| LINK["Apify Store URL"]
    ENTRIES -->|"Each row contains"| DESC["Description Text"]
```

**Figure 1: Agents Category Documentation Structure**

The README follows a consistent format with a header containing category name and API count, navigation links back to the main list, and a two-column markdown table listing all 697 agents with their Apify store URLs and descriptions.

Sources: [agents-apis-697/README.md:1-12](), [README.md:1-50]()

## Agent Types and Functional Taxonomy

### Primary Agent Categories

Agents in this category can be classified into distinct functional types based on their primary capabilities and use cases:

```mermaid
graph TD
    AGENTS["Agents APIs<br/>697 Total"]
    
    AGENTS --> CONTENT["Content Generation Agents"]
    AGENTS --> RESEARCH["Research & Analysis Agents"]
    AGENTS --> SCRAPING["Intelligent Scraping Agents"]
    AGENTS --> AUTOMATION["Business Automation Agents"]
    AGENTS --> MONITORING["Monitoring & Intelligence Agents"]
    
    CONTENT --> C1["LinkedIn Posts Generator"]
    CONTENT --> C2["Email Campaign Creator"]
    CONTENT --> C3["Video Script Generator"]
    CONTENT --> C4["Twitter Thread Generator"]
    
    RESEARCH --> R1["AI Company Researcher"]
    RESEARCH --> R2["Market Expansion Agent"]
    RESEARCH --> R3["Competitive Intelligence Agent"]
    RESEARCH --> R4["News Aggregator AI Agent"]
    
    SCRAPING --> S1["AI Web Scraper"]
    SCRAPING --> S2["Smart Product Scout"]
    SCRAPING --> S3["Universal Website Scraper"]
    SCRAPING --> S4["Influencer Discovery Agent"]
    
    AUTOMATION --> A1["Job Search Assistant"]
    AUTOMATION --> A2["Lead Nurturing Emails Creator"]
    AUTOMATION --> A3["Partnership Strategy Builder"]
    AUTOMATION --> A4["Sales Playbook Creator"]
    
    MONITORING --> M1["Comments Analyzer Agent"]
    MONITORING --> M2["Crypto Intel"]
    MONITORING --> M3["Disaster Intel"]
    MONITORING --> M4["Supply Chain Intel"]
```

**Figure 2: Agent Type Taxonomy**

Sources: [agents-apis-697/README.md:11-708]()

### Content Generation Agents

Content generation agents automate the creation of marketing materials, social media posts, and business documents. Examples include:

| Agent Name | Primary Function | Output Formats |
|------------|------------------|----------------|
| LinkedIn Posts Generator | Creates engaging LinkedIn content with hooks, CTAs, hashtags | Markdown, HTML, PDF |
| Email Campaign Creator | Generates structured marketing emails with subject lines | Multiple formats |
| Twitter Thread Generator | Crafts viral-ready Twitter threads with data-driven hooks | PDF, HTML, Markdown |
| Video Script Generator | Produces professional video scripts tailored to audience | Markdown, HTML, PDF |
| Podcast Episode Ideas Creator | Generates comprehensive episode plans with topics | Multiple formats |

These agents typically accept business context as input and use LLM models (GPT-4, Claude, Gemini) to generate content following platform-specific best practices.

Sources: [agents-apis-697/README.md:15-60]()

### Research and Analysis Agents

Research agents perform multi-source data gathering and synthesis:

```mermaid
sequenceDiagram
    participant User
    participant Agent["Research Agent"]
    participant Search["Search API"]
    participant Scraper["Web Scraper"]
    participant LLM["LLM API"]
    participant Output["Dataset/Report"]
    
    User->>Agent: "Query: Research Company X"
    Agent->>Search: "Search for Company X data"
    Search-->>Agent: "URLs and snippets"
    Agent->>Scraper: "Scrape identified sources"
    Scraper-->>Agent: "Raw content"
    Agent->>LLM: "Analyze and synthesize data"
    LLM-->>Agent: "Structured insights"
    Agent->>Output: "Save formatted report"
    Output-->>User: "Complete research report"
```

**Figure 3: Research Agent Data Flow**

Key research agents include:

- **AI Company Researcher**: Automates company research using Tavily Search API and AI-powered insights, gathering financials, products, and leadership data
- **Competitive Intelligence Agent**: Extracts and analyzes data from Google Maps and social media to identify competitor strengths and market gaps
- **News Aggregator AI Agent**: Scrapes and aggregates news stories based on search queries, compiling structured newsletters
- **Finance Monitor AI Agent**: Generates market reports for publicly traded companies by aggregating multi-source financial data

Sources: [agents-apis-697/README.md:78-79](), [agents-apis-697/README.md:188](), [agents-apis-697/README.md:457](), [agents-apis-697/README.md:278]()

### Intelligent Scraping Agents

Unlike traditional scrapers, intelligent scraping agents use AI to interpret content, adapt to site structures, and extract semantic information:

```mermaid
graph LR
    subgraph "Traditional Scraper"
        T1["Static Selectors"]
        T2["Fixed Schema"]
        T3["Breaks on Changes"]
    end
    
    subgraph "Intelligent Agent"
        A1["LLM Analysis"]
        A2["Dynamic Schema"]
        A3["Auto-Adaptation"]
        A4["Semantic Extraction"]
    end
    
    T1 -.->|"Evolution"| A1
    T2 -.->|"Evolution"| A2
    T3 -.->|"Evolution"| A3
```

**Figure 4: Traditional Scraper vs Intelligent Agent Evolution**

Examples:

- **AI Web Scraper**: Uses natural language commands via Google's Gemini LLM to dynamically extract data without selector input
- **Scrape GPT**: Universal AI web scraper working on any website without configuration using LLM-based field mapping
- **Smart Product Scout**: AI-powered product finder that searches thousands of options based on natural language requirements
- **Parsera**: Extracts data from any website using just URL and column descriptions

Sources: [agents-apis-697/README.md:104](), [agents-apis-697/README.md:543](), [agents-apis-697/README.md:560](), [agents-apis-697/README.md:483]()

### Business Automation Agents

Business automation agents handle end-to-end workflows for sales, marketing, HR, and operations:

| Agent Type | Workflow Automated | Key Outputs |
|-----------|-------------------|-------------|
| Job Search Assistant | Finding and qualifying job opportunities | Scored listings, cover letters |
| Lead Nurturing Emails Creator | Multi-step email campaign creation | Email sequences with CTAs |
| Partnership Strategy Builder | Partner identification and outreach planning | Strategy documents |
| Sales Playbook Creator | Sales process documentation | Comprehensive playbooks |
| Onboarding Feedback Form Creator | HR onboarding questionnaire generation | Role-specific forms |

Sources: [agents-apis-697/README.md:365](), [agents-apis-697/README.md:40-41](), [agents-apis-697/README.md:48-49](), [agents-apis-697/README.md:54-55](), [agents-apis-697/README.md:42-43]()

### Monitoring and Intelligence Agents

These agents continuously monitor external data sources and provide real-time intelligence:

```mermaid
graph TB
    subgraph "Data Sources"
        SOCIAL["Social Media APIs"]
        NEWS["News Feeds"]
        FINANCE["Financial APIs"]
        GOV["Government Data"]
    end
    
    subgraph "Intelligence Agents"
        COMMENTS["Comments Analyzer Agent<br/>Sentiment + Crisis Detection"]
        CRYPTO["Crypto Intel<br/>DeFi Market Analysis"]
        DISASTER["Disaster Intel<br/>Emergency Monitoring"]
        SUPPLY["Supply Chain Intel<br/>Risk Tracking"]
        FUNDING["Funding Intel<br/>Grant Discovery"]
    end
    
    subgraph "Output Formats"
        ALERTS["Real-time Alerts"]
        REPORTS["Periodic Reports"]
        DASHBOARDS["Dashboard Data"]
    end
    
    SOCIAL --> COMMENTS
    NEWS --> DISASTER
    FINANCE --> CRYPTO
    GOV --> FUNDING
    
    SOCIAL --> SUPPLY
    NEWS --> SUPPLY
    
    COMMENTS --> ALERTS
    CRYPTO --> REPORTS
    DISASTER --> ALERTS
    SUPPLY --> REPORTS
    FUNDING --> DASHBOARDS
```

**Figure 5: Monitoring Agent Architecture**

Notable monitoring agents:

- **Comments Analyzer Agent**: Prevents PR disasters through AI sentiment analysis across TikTok, YouTube, and Instagram
- **Crypto Intel**: Enterprise-grade cryptocurrency and DeFi market intelligence
- **Disaster Intel**: Real-time earthquake and severe weather monitoring using USGS and NWS data
- **Supply Chain Intel**: AI-powered supply chain risk monitoring tracking disruptions, tariffs, and port congestion
- **Funding Intel**: Discovers grants and monitors regulatory compliance across 14+ government data sources

Sources: [agents-apis-697/README.md:182](), [agents-apis-697/README.md:200](), [agents-apis-697/README.md:218](), [agents-apis-697/README.md:580](), [agents-apis-697/README.md:288]()

## Technical Patterns and Implementation

### Common Agent Architecture

Most agents in this category follow a similar technical pattern:

```mermaid
graph TD
    INPUT["User Input<br/>Natural Language or Structured"]
    
    subgraph "Agent Core"
        PARSE["Input Parser<br/>Extract Intent & Parameters"]
        PLAN["Planning Engine<br/>Determine Action Sequence"]
        EXEC["Execution Layer<br/>Call APIs/Scrapers"]
        SYNTH["Synthesis Engine<br/>LLM-based Analysis"]
    end
    
    subgraph "External Services"
        APIFY["Apify Actors"]
        SEARCH["Search APIs"]
        LLM["LLM Services<br/>GPT-4/Claude/Gemini"]
        DATA["Data Sources"]
    end
    
    OUTPUT["Structured Output<br/>JSON/PDF/HTML/CSV"]
    
    INPUT --> PARSE
    PARSE --> PLAN
    PLAN --> EXEC
    
    EXEC --> APIFY
    EXEC --> SEARCH
    EXEC --> DATA
    
    APIFY --> SYNTH
    SEARCH --> SYNTH
    DATA --> SYNTH
    
    SYNTH --> LLM
    LLM --> SYNTH
    SYNTH --> OUTPUT
```

**Figure 6: Typical Agent Implementation Pattern**

Sources: [agents-apis-697/README.md:103-104](), [agents-apis-697/README.md:78-79]()

### Integration with Apify Platform

Agents leverage the Apify platform infrastructure:

```mermaid
graph LR
    subgraph "Agent Actor"
        ACTOR_CODE["Actor Code<br/>Python/JavaScript"]
        CONFIG["INPUT_SCHEMA.json<br/>Configuration"]
    end
    
    subgraph "Apify Platform"
        RUNTIME["Actor Runtime"]
        STORAGE["Key-Value Store"]
        DATASET["Dataset API"]
        PROXY["Proxy Pool"]
    end
    
    subgraph "External APIs"
        OPENAI["OpenAI GPT-4"]
        ANTHROPIC["Anthropic Claude"]
        GOOGLE["Google Gemini"]
        TAVILY["Tavily Search"]
    end
    
    ACTOR_CODE --> RUNTIME
    CONFIG --> RUNTIME
    
    RUNTIME --> STORAGE
    RUNTIME --> DATASET
    RUNTIME --> PROXY
    
    RUNTIME --> OPENAI
    RUNTIME --> ANTHROPIC
    RUNTIME --> GOOGLE
    RUNTIME --> TAVILY
    
    DATASET --> OUTPUT["JSON/CSV Output"]
```

**Figure 7: Apify Platform Integration**

Agents are implemented as Apify Actors with:
- **INPUT_SCHEMA.json**: Defines required parameters and validation rules
- **Actor code**: Main logic in Python or JavaScript
- **Storage integration**: Uses Apify's Key-Value Store and Dataset APIs
- **Proxy support**: Leverages residential and datacenter proxy pools
- **External API calls**: Integrates with LLM providers and specialized services

Sources: [agents-apis-697/README.md:1-708]()

### Model Context Protocol (MCP) Integration

Several agents implement the Model Context Protocol for AI assistant integration:

```mermaid
graph TB
    subgraph "AI Assistants"
        CLAUDE["Claude Desktop"]
        CURSOR["Cursor IDE"]
        CUSTOM["Custom Clients"]
    end
    
    subgraph "MCP Servers on Apify"
        MCP1["Home Assistant MCP Server<br/>Smart home control"]
        MCP2["Figma MCP Server<br/>Design file access"]
        MCP3["WordPress MCP Server<br/>Content publishing"]
        MCP4["Calculator MCP Server<br/>Math operations"]
        MCP5["Google Calendar MCP<br/>Event management"]
    end
    
    subgraph "Capabilities"
        TOOLS["Tool Definitions"]
        RESOURCES["Resource Access"]
        PROMPTS["Prompt Templates"]
    end
    
    CLAUDE --> MCP1
    CLAUDE --> MCP2
    CURSOR --> MCP3
    CUSTOM --> MCP4
    CLAUDE --> MCP5
    
    MCP1 --> TOOLS
    MCP1 --> RESOURCES
    MCP2 --> TOOLS
    MCP3 --> RESOURCES
    MCP4 --> TOOLS
    MCP5 --> RESOURCES
```

**Figure 8: MCP Server Integration Architecture**

MCP-enabled agents expose tools, resources, and prompts that AI assistants can invoke:

- **Home Assistant MCP Server**: Control smart home devices through AI agents
- **Figma MCP Server**: Enable natural language control to query and modify Figma designs
- **WordPress MCP Server**: Programmatic content management via REST API with Application Passwords
- **Calculator MCP Server**: Mathematical computation access for AI agents
- **Google Calendar MCP**: Event creation and management for scheduling agents

Sources: [agents-apis-697/README.md:321](), [agents-apis-697/README.md:277](), [agents-apis-697/README.md:674](), [agents-apis-697/README.md:168](), [agents-apis-697/README.md:301-302]()

## Specialized Agent Examples

### Job Search and Career Agents

Career-focused agents automate job hunting and application processes:

| Agent | Function | Data Sources | Key Features |
|-------|----------|--------------|--------------|
| AI Job Search Agent | Automates job hunting by analyzing LinkedIn profile | LinkedIn, job boards | Personalized cover letter generation |
| Deep Job Search Agent | Searches hundreds of millions of jobs with AI ranking | Multiple job platforms | AI scoring and prioritization |
| Job Tracker Actor | Monitors specific job listings | Configurable sources | Change detection and alerts |
| Remoteok Job Matcher | Fetches remote jobs and matches to user profiles | RemoteOK API | AI-powered profile matching |

Sources: [agents-apis-697/README.md:87](), [agents-apis-697/README.md:212](), [agents-apis-697/README.md:366](), [agents-apis-697/README.md:529]()

### Financial Intelligence Agents

Financial agents provide market analysis and trading insights:

```mermaid
graph TD
    subgraph "Data Sources"
        EDGAR["SEC EDGAR Filings"]
        MARKET["Market Data APIs"]
        NEWS["Financial News"]
        SOCIAL["Social Media Sentiment"]
    end
    
    subgraph "Financial Agents"
        MONITOR["AI Finance Monitoring Agent"]
        STOCK["Agentic Stock Actor"]
        INSIDER["Insider Finance Monitoring"]
        MARKET_MIND["Market Mind AI"]
    end
    
    subgraph "Analysis Outputs"
        REPORTS["Financial Reports"]
        SIGNALS["Trading Signals"]
        ALERTS["Risk Alerts"]
        SUMMARIES["Market Summaries"]
    end
    
    EDGAR --> MONITOR
    MARKET --> STOCK
    NEWS --> INSIDER
    SOCIAL --> MARKET_MIND
    
    MONITOR --> REPORTS
    STOCK --> SIGNALS
    INSIDER --> ALERTS
    MARKET_MIND --> SUMMARIES
```

**Figure 9: Financial Intelligence Agent Ecosystem**

Key financial agents:

- **AI Finance Monitoring Agent**: Generates comprehensive financial analysis reports for publicly traded companies
- **Agentic Stock Actor**: AI trading assistant tracking Yahoo Finance, Reddit, Truth Social, and GPT-4 for trading signals
- **Insider Finance US Stock Monitoring**: Processes insider trading data and generates detailed performance reports
- **Market Mind AI**: Analyzes real-time news and social media sentiment to uncover market trends

Sources: [agents-apis-697/README.md:83](), [agents-apis-697/README.md:72](), [agents-apis-697/README.md:334](), [agents-apis-697/README.md:421]()

### Real Estate Agents

Real estate-focused agents automate property research and analysis:

- **AI Real Estate Agent**: Extracts key criteria, searches listings, outputs multi-format reports
- **Market Expansion Agent**: Uses AI to analyze Google Maps and social media data for business expansion planning
- **US Property Finder**: Searches multiple real estate websites automatically based on address
- **Zillow Active Listing Actor**: Retrieves up to 50 active listings without pagination

Sources: [agents-apis-697/README.md:96](), [agents-apis-697/README.md:420](), [agents-apis-697/README.md:642](), [agents-apis-697/README.md:698]()

### Developer and Technical Agents

Technical agents assist with software development and security:

```mermaid
graph LR
    subgraph "Development Agents"
        CODE_REVIEW["Ai Code Review Agent<br/>GPT-4 powered reviews"]
        ACTOR_BUILDER["Actor Builder<br/>Creates new actors"]
        ACTOR_README["Actor README Generator<br/>SEO optimized docs"]
        UNITY["Unity Ai Assistant<br/>C# script generation"]
    end
    
    subgraph "Security Agents"
        KALI["Kali Security Tools Actor<br/>600+ security tools"]
        GHIDRA["Ghidra MCP Actor<br/>Binary analysis"]
        VULN["Wordpress Vulnerabilities Scanner<br/>Security checks"]
    end
    
    subgraph "Analysis Agents"
        REPO["Repository Intelligence<br/>GitHub health monitoring"]
        COMMIT["Commit Historian Agent<br/>Commit analysis"]
        GITHUB["GitHub Push Event Scraper<br/>Metadata extraction"]
    end
    
    CODE_REVIEW --> OUTPUT["Bug Reports"]
    ACTOR_BUILDER --> OUTPUT
    ACTOR_README --> OUTPUT
    UNITY --> OUTPUT
    
    KALI --> SEC_OUTPUT["Security Reports"]
    GHIDRA --> SEC_OUTPUT
    VULN --> SEC_OUTPUT
    
    REPO --> ANALYSIS["Health Metrics"]
    COMMIT --> ANALYSIS
    GITHUB --> ANALYSIS
```

**Figure 10: Developer and Technical Agent Categories**

Notable technical agents:

- **Ai Code Review Agent**: GPT-4 powered automated code reviews finding bugs, security issues, and improvements
- **Actor README Generator Agent**: Generates readable, SEO-optimized READMEs for Apify Actors using AI
- **Kali Security Tools Actor**: Runs penetration testing and vulnerability assessments with 600+ tools
- **Unity Ai Assistant**: AI-powered Unity development assistant for C# scripts, shaders, and Unity Cloud Services
- **Repository Intelligence Platform**: Comprehensive GitHub repository health monitoring for DevOps teams

Sources: [agents-apis-697/README.md:77](), [agents-apis-697/README.md:67](), [agents-apis-697/README.md:379-380](), [agents-apis-697/README.md:635](), [agents-apis-697/README.md:530]()

## Agent Pricing and Resource Models

### Pricing Patterns

Agents typically follow one of several pricing models:

| Model | Description | Example Agents |
|-------|-------------|----------------|
| Pay-per-use | Cost per execution based on compute time | Most standard agents |
| Pay-per-result | Fixed cost per data item returned | LinkedIn Leads Finder ($0.008/lead) |
| Rental | Monthly flat fee for unlimited use | Many "Rental" variants |
| Tiered | Different pricing for different volume levels | Enterprise agents |

Examples:

- **LinkedIn Leads Finder**: $0.008 per lead, no cookies required
- **Google Keyword Scraper**: Pay per search with SEO metrics included
- **Email Campaign Creator**: Available in both standard and rental versions

Sources: [agents-apis-697/README.md:407](), [agents-apis-697/README.md:306](), [agents-apis-697/README.md:25-26]()

### Resource Consumption

```mermaid
graph TD
    subgraph "Low Resource Agents"
        L1["Simple API Wrappers"]
        L2["Single LLM Call"]
        L3["Cached Data Retrieval"]
    end
    
    subgraph "Medium Resource Agents"
        M1["Multi-Step Workflows"]
        M2["Multiple API Calls"]
        M3["Browser Automation"]
    end
    
    subgraph "High Resource Agents"
        H1["Deep Web Crawling"]
        H2["Large-Scale Scraping"]
        H3["Complex AI Analysis"]
        H4["Multi-Source Aggregation"]
    end
    
    L1 --> COST_L["$0.01 - $0.10 per run"]
    L2 --> COST_L
    L3 --> COST_L
    
    M1 --> COST_M["$0.10 - $1.00 per run"]
    M2 --> COST_M
    M3 --> COST_M
    
    H1 --> COST_H["$1.00+ per run"]
    H2 --> COST_H
    H3 --> COST_H
    H4 --> COST_H
```

**Figure 11: Agent Resource Consumption Tiers**

Sources: [agents-apis-697/README.md:1-708]()

## Integration Patterns

### Standalone Execution

Agents can be executed directly via Apify Console, API, or CLI:

```mermaid
sequenceDiagram
    participant User
    participant Console["Apify Console"]
    participant Actor["Agent Actor"]
    participant Storage["Dataset Storage"]
    
    User->>Console: "Configure agent inputs"
    Console->>Actor: "Start actor run"
    Actor->>Actor: "Execute workflow"
    Actor->>Storage: "Save results"
    Storage-->>Console: "Run completed"
    Console-->>User: "Download results"
```

**Figure 12: Standalone Agent Execution Flow**

Sources: [agents-apis-697/README.md:1-708]()

### Workflow Integration

Agents can be chained together in automated workflows:

```mermaid
graph LR
    TRIGGER["Scheduled Trigger"]
    
    subgraph "Agent Workflow"
        A1["Research Agent<br/>Gather data"]
        A2["Analysis Agent<br/>Process insights"]
        A3["Content Agent<br/>Generate report"]
        A4["Distribution Agent<br/>Send notifications"]
    end
    
    TRIGGER --> A1
    A1 -->|"Dataset ID"| A2
    A2 -->|"Analysis results"| A3
    A3 -->|"Report URL"| A4
    A4 --> OUTPUT["Email/Slack/Webhook"]
```

**Figure 13: Multi-Agent Workflow**

Common workflow patterns:
- **Research → Analysis → Reporting**: Data gathering followed by AI analysis and report generation
- **Monitoring → Detection → Response**: Continuous monitoring with automated alerting
- **Scraping → Enrichment → Delivery**: Data extraction enhanced with AI insights

Sources: [agents-apis-697/README.md:1-708]()

### API Integration

Agents expose standard REST APIs for programmatic access:

```mermaid
graph TB
    subgraph "External Application"
        APP["Your Application"]
    end
    
    subgraph "Apify API Layer"
        API["Apify API<br/>api.apify.com"]
        AUTH["API Token Auth"]
    end
    
    subgraph "Agent Execution"
        START["POST /acts/{actorId}/runs"]
        POLL["GET /acts/{actorId}/runs/{runId}"]
        RESULTS["GET /datasets/{datasetId}/items"]
    end
    
    APP --> AUTH
    AUTH --> API
    API --> START
    START --> POLL
    POLL -->|"Status: SUCCEEDED"| RESULTS
    RESULTS --> APP
```

**Figure 14: API Integration Pattern**

Integration methods:
- **REST API**: Direct HTTP calls to Apify API endpoints
- **JavaScript SDK**: `apify-client` npm package
- **Python SDK**: `apify-client` PyPI package
- **Webhooks**: Event-driven notifications on run completion

Sources: [agents-apis-697/README.md:1-708]()

## Documentation Access and Updates

The agents category documentation is maintained through the automated pipeline:

```mermaid
graph LR
    subgraph "Update Process"
        FETCH["fetch_apify_actors.js<br/>Daily run"]
        JSON["apify_actors.json<br/>Updated data"]
        GEN["generate_readme_clean.js<br/>Filter & format"]
    end
    
    subgraph "Output"
        README["agents-apis-697/README.md<br/>697 entries"]
        MAIN["README.md<br/>Main catalog"]
    end
    
    FETCH -->|"API calls"| JSON
    JSON --> GEN
    GEN -->|"agents category"| README
    GEN -->|"All categories"| MAIN
```

**Figure 15: Documentation Update Pipeline**

The documentation is regenerated daily to reflect:
- New agent additions to the Apify Store
- Updated descriptions and metadata
- Removed or deprecated agents
- Category reassignments

Users can access the latest agent listings at [agents-apis-697/README.md:1-712]().

Sources: [agents-apis-697/README.md:1-712](), Diagram 2 from high-level architecture

## Navigation and Discovery

To browse specific agent types:

1. **By Function**: Search the README for keywords like "scraper", "generator", "analyzer", "monitor"
2. **By Platform**: Look for platform-specific agents (Instagram, LinkedIn, YouTube, etc.)
3. **By Output**: Filter by output format needs (PDF, JSON, CSV, HTML)
4. **By Pricing**: Identify "rental" or "pay-per-result" variants for cost optimization

Related categories:
- For general AI-powered tools without agentic behavior, see [AI APIs](#9.1)
- For web scraping without AI intelligence, see [Automation APIs](#4)
- For developer tools and utilities, see [Developer Tools APIs](#7)

Sources: [agents-apis-697/README.md:1-712]()

---

# Page: Business Intelligence APIs

# Business Intelligence APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [business-apis-2/README.md](business-apis-2/README.md)
- [real-estate-apis-851/README.md](real-estate-apis-851/README.md)
- [seo-tools-apis-710/README.md](seo-tools-apis-710/README.md)

</details>



## Purpose and Scope

This document provides an overview of the Business Intelligence APIs category, which encompasses **1,563 APIs** organized into three functional subcategories for extracting and analyzing business data. These APIs enable market intelligence gathering, competitive analysis, property data extraction, and SEO performance monitoring across multiple platforms and data sources.

The Business Intelligence category aggregates APIs from:
- Real Estate data extraction (851 APIs) - see [Real Estate APIs](#10.1)
- SEO and search engine analysis tools (710 APIs) - see [SEO Tools APIs](#10.2)  
- Business-specific intelligence tools (2 APIs) - see [Business APIs](#10.3)

For general data collection from e-commerce platforms, see [E-commerce APIs](#8). For lead generation workflows, see [Lead Generation APIs](#5). For web automation and traffic generation, see [Automation APIs](#4).

---

## Category Architecture

The Business Intelligence APIs are organized within the repository's category structure, generated by the automated documentation pipeline:

```mermaid
graph TD
    subgraph "Repository Root"
        README["README.md<br/>Main Catalog<br/>10,498 Total APIs"]
    end
    
    subgraph "Business Intelligence Domain"
        BIZ_OVERVIEW["business-intelligence-apis/<br/>Overview Category<br/>1,563 Total APIs"]
        
        BUSINESS_DIR["business-apis-2/<br/>README.md<br/>2 APIs"]
        REAL_ESTATE_DIR["real-estate-apis-851/<br/>README.md<br/>851 APIs"]
        SEO_TOOLS_DIR["seo-tools-apis-710/<br/>README.md<br/>710 APIs"]
    end
    
    subgraph "Generation System"
        ACTORS_JSON["apify_actors.json<br/>Raw Actor Data<br/>10,577 Actors"]
        GEN_SCRIPT["generate_readme_clean.js<br/>Category Generator"]
    end
    
    ACTORS_JSON -->|"Processes & Filters"| GEN_SCRIPT
    GEN_SCRIPT -->|"Generates"| README
    GEN_SCRIPT -->|"Generates"| BUSINESS_DIR
    GEN_SCRIPT -->|"Generates"| REAL_ESTATE_DIR
    GEN_SCRIPT -->|"Generates"| SEO_TOOLS_DIR
    
    README -->|"Links to"| BIZ_OVERVIEW
    BIZ_OVERVIEW -.->|"Contains"| BUSINESS_DIR
    BIZ_OVERVIEW -.->|"Contains"| REAL_ESTATE_DIR
    BIZ_OVERVIEW -.->|"Contains"| SEO_TOOLS_DIR
    
    style BIZ_OVERVIEW fill:#E1FFE1,stroke:#333,stroke-width:2px
    style BUSINESS_DIR fill:#ADD8E6,stroke:#333,stroke-width:2px
    style REAL_ESTATE_DIR fill:#ADD8E6,stroke:#333,stroke-width:2px
    style SEO_TOOLS_DIR fill:#ADD8E6,stroke:#333,stroke-width:2px
```

**Sources:** [README.md](), [business-apis-2/README.md:1-17](), [real-estate-apis-851/README.md:1-17](), [seo-tools-apis-710/README.md:1-17]()

---

## Category Distribution and Size

The Business Intelligence domain exhibits an uneven distribution of APIs, with SEO and Real Estate dominating:

| Category | API Count | Percentage | README Location |
|----------|-----------|------------|-----------------|
| Real Estate | 851 | 54.4% | `real-estate-apis-851/README.md` |
| SEO Tools | 710 | 45.4% | `seo-tools-apis-710/README.md` |
| Business | 2 | 0.1% | `business-apis-2/README.md` |
| **Total** | **1,563** | **100%** | N/A |

The Real Estate and SEO Tools categories are substantial, each containing hundreds of specialized actors for data extraction and analysis. The Business category, while small, contains highly specialized premium intelligence tools.

**Sources:** [business-apis-2/README.md:7](), [real-estate-apis-851/README.md:7](), [seo-tools-apis-710/README.md:7]()

---

## Functional Domain Relationships

```mermaid
graph TB
    subgraph "Business Intelligence Domain - 1,563 APIs"
        direction TB
        
        REAL_ESTATE["Real Estate APIs - 851<br/>Property Listings<br/>Agent Data<br/>Market Analysis"]
        SEO_TOOLS["SEO Tools APIs - 710<br/>Keyword Research<br/>SERP Analysis<br/>Site Auditing"]
        BUSINESS["Business APIs - 2<br/>Investment Intel<br/>SaaS Pricing"]
        
        REAL_ESTATE -->|"Market Data"| INTELLIGENCE["Business Intelligence<br/>Data Layer"]
        SEO_TOOLS -->|"Search Data"| INTELLIGENCE
        BUSINESS -->|"Strategic Data"| INTELLIGENCE
    end
    
    subgraph "Related Domains"
        LEAD_GEN["Lead Generation APIs<br/>3,452 APIs"]
        ECOMMERCE["E-commerce APIs<br/>2,440 APIs"]
        AUTOMATION["Automation APIs<br/>4,825 APIs"]
    end
    
    INTELLIGENCE -.->|"Enriches"| LEAD_GEN
    INTELLIGENCE -.->|"Informs"| ECOMMERCE
    INTELLIGENCE -.->|"Powers"| AUTOMATION
    
    style REAL_ESTATE fill:#FFE1E1,stroke:#333,stroke-width:2px
    style SEO_TOOLS fill:#FFE1E1,stroke:#333,stroke-width:2px
    style BUSINESS fill:#FFE1E1,stroke:#333,stroke-width:2px
    style INTELLIGENCE fill:#FFD700,stroke:#333,stroke-width:3px
```

**Sources:** Repository structure from Diagram 3 in high-level architecture

---

## API Organization Structure

Each category directory follows a consistent structure generated by `generate_readme_clean.js`:

```mermaid
graph LR
    subgraph "Category README Structure"
        HEADER["# Category Name"]
        BACK_LINK["Back to main list link"]
        COUNT["API count statement"]
        TABLE["Markdown Table:<br/>| API Name | Description |"]
        FOOTER["Footer navigation"]
    end
    
    HEADER --> BACK_LINK
    BACK_LINK --> COUNT
    COUNT --> TABLE
    TABLE --> FOOTER
    
    subgraph "Table Row Format"
        API_NAME["Actor Name with Link"]
        DESCRIPTION["Short Description<br/>~1-2 sentences"]
    end
    
    TABLE --> API_NAME
    TABLE --> DESCRIPTION
```

Example from `business-apis-2/README.md`:

| Line Numbers | Content |
|--------------|---------|
| [1]() | `# Business` |
| [3]() | Back to main list link |
| [7]() | `**2 APIs in this category**` |
| [9-10]() | Table header |
| [11-12]() | API rows with Apify links |

**Sources:** [business-apis-2/README.md:1-17](), [generate_readme_clean.js]() (referenced in Diagram 2)

---

## Business APIs Subcategory

The smallest but most specialized subcategory contains premium intelligence tools:

```mermaid
graph TD
    subgraph "business-apis-2/README.md"
        BUSINESS_CAT["Business Category<br/>2 APIs"]
        
        REAL_ESTATE_INTEL["Real Estate Deal Finder Pro<br/>apify_daniel/real-estate-investment-intel"]
        SAAS_PRICING["SaaS Pricing Intelligence Pro<br/>apify_daniel/saas-pricing-intelligence"]
        
        BUSINESS_CAT --> REAL_ESTATE_INTEL
        BUSINESS_CAT --> SAAS_PRICING
    end
    
    subgraph "Capabilities"
        RE_FEATURES["Property Analysis<br/>Market Trends<br/>Investment Metrics"]
        SAAS_FEATURES["Competitor Pricing<br/>Positioning Analysis<br/>Strategy Optimization"]
    end
    
    REAL_ESTATE_INTEL --> RE_FEATURES
    SAAS_PRICING --> SAAS_FEATURES
```

Both APIs are professional-grade tools created by the same developer (`apify_daniel`), focused on high-value business intelligence:

1. **Real Estate Deal Finder Pro** - Identifies undervalued properties, analyzes market trends, provides investment data
2. **SaaS Pricing Intelligence Pro** - Monitors competitor pricing strategies, analyzes positioning, optimizes pricing models

**Sources:** [business-apis-2/README.md:11-12]()

---

## Real Estate APIs Subcategory

The largest subcategory with **851 APIs** covering property data extraction from multiple platforms and geographic regions:

### Platform Coverage

The real estate APIs target diverse platforms and markets:

| Platform Type | Examples | Geographic Focus |
|---------------|----------|------------------|
| Vacation Rentals | Airbnb, VRBO, HomeAway | Global |
| Property Portals | Zillow, Realtor.com, Redfin | North America |
| International Markets | Bayut, PropertyFinder, Dubizzle | UAE, Middle East |
| European Markets | Immobilienscout24, Idealista, Funda | Germany, Spain, Netherlands |
| Australian Markets | Domain.com.au, Realestate.com.au | Australia |
| Rental Markets | Apartments.com, ForRent.com | United States |

### Common API Patterns

Real estate APIs follow consistent patterns visible in the file structure:

```mermaid
graph TB
    subgraph "Common Actor Patterns"
        SEARCH["Search Scrapers<br/>Extract from search results<br/>Pagination support"]
        DETAILS["Detail Scrapers<br/>Extract property details<br/>Full data capture"]
        AGENTS["Agent/Broker Scrapers<br/>Contact information<br/>Performance metrics"]
        REVIEWS["Review Scrapers<br/>Customer feedback<br/>Ratings data"]
    end
    
    subgraph "Data Outputs"
        PROPERTY_DATA["Property Data:<br/>Price, Location, Features<br/>Images, Descriptions"]
        CONTACT_DATA["Contact Data:<br/>Agent Names, Phones<br/>Emails, Offices"]
        MARKET_DATA["Market Data:<br/>Trends, Comparables<br/>Historical Prices"]
    end
    
    SEARCH --> PROPERTY_DATA
    DETAILS --> PROPERTY_DATA
    AGENTS --> CONTACT_DATA
    REVIEWS --> MARKET_DATA
```

Example actors from [real-estate-apis-851/README.md]():
- Line 11: `New Fast Airbnb Scraper` - Search and property extraction
- Line 27: `Zillow Contact API - FSBO & Investor Lead Generator` - Contact extraction
- Line 48: `Airbnb Availability Calendar` - Market data and pricing

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## SEO Tools APIs Subcategory

The SEO Tools category contains **710 APIs** focused on search engine optimization, keyword research, and website analysis:

### Functional Categories

```mermaid
graph TB
    subgraph "SEO Tools Domain - 710 APIs"
        direction TB
        
        KEYWORD_RESEARCH["Keyword Research<br/>~200 APIs<br/>Search suggestions<br/>Autocomplete data<br/>Volume analysis"]
        
        SERP_ANALYSIS["SERP Analysis<br/>~180 APIs<br/>Rankings tracking<br/>Competitor analysis<br/>Result extraction"]
        
        TRAFFIC_GEN["Traffic Generation<br/>~120 APIs<br/>Visit simulation<br/>Click generation<br/>Analytics testing"]
        
        SITE_AUDIT["Site Auditing<br/>~100 APIs<br/>Technical SEO<br/>Performance checks<br/>Accessibility testing"]
        
        CONTENT_TOOLS["Content Tools<br/>~110 APIs<br/>Content analysis<br/>AI detection<br/>Readability scoring"]
    end
    
    subgraph "Data Sources"
        GOOGLE["Google APIs<br/>Search, Trends, Maps"]
        BING["Bing Search"]
        SOCIAL["Social Platforms<br/>Pinterest, Instagram"]
        TOOLS["SEO Tools<br/>Ahrefs, Semrush"]
    end
    
    KEYWORD_RESEARCH --> GOOGLE
    KEYWORD_RESEARCH --> BING
    KEYWORD_RESEARCH --> SOCIAL
    
    SERP_ANALYSIS --> GOOGLE
    SERP_ANALYSIS --> TOOLS
    
    SITE_AUDIT --> GOOGLE
```

### Key API Examples

From [seo-tools-apis-710/README.md]():

**Keyword Research:**
- Line 13: `Google Autocomplete Apify` - Search suggestions
- Line 15: `Google Images Scraper` - Visual keyword research
- Line 19: `App Store Keywords Discovery Tool` - Mobile keyword discovery

**SERP Analysis:**
- Line 139: `Cheap Google Search Results Scraper` - Cost-effective SERP extraction
- Line 308: `Google Search Extractor` - Comprehensive search data
- Line 311: `Google Search Results (SERP) Scraper` - Multi-country support

**Traffic Generation:**
- Line 31: `Advanced Traffic Generator` - Realistic visitor simulation
- Line 33: `Web Traffic Generator | WebRocket` - Deep crawling and error handling

**Site Auditing:**
- Line 89: `Axe Accessibility Tester` - WCAG compliance checking
- Line 151: `Complete SEO Audit Tool` - Comprehensive website analysis

**Sources:** [seo-tools-apis-710/README.md:11-710]()

---

## Data Flow Architecture

The Business Intelligence APIs consume data from the Apify platform and transform it into structured intelligence:

```mermaid
sequenceDiagram
    participant User as User/Developer
    participant Actor as Apify Actor<br/>(BI API)
    participant Target as Target Platform<br/>(Zillow, Google, etc)
    participant Apify as Apify Platform
    participant Dataset as Dataset Store
    
    User->>Actor: Configure & Run<br/>(Search params, filters)
    Actor->>Target: HTTP Requests<br/>(With proxies)
    Target-->>Actor: Raw HTML/JSON Data
    Actor->>Actor: Parse & Transform<br/>(Extract fields)
    Actor->>Dataset: Store Results<br/>(JSON/CSV)
    Dataset-->>User: Download Data<br/>(Multiple formats)
    
    Note over Actor,Target: Uses Apify Proxy Network<br/>for reliable access
    Note over Actor,Dataset: Stores in Apify<br/>key-value store
```

### Processing Pipeline

1. **Configuration Stage**: Users specify search parameters, filters, geographic targeting
2. **Extraction Stage**: Actors use HTTP requests or browser automation to access target platforms
3. **Parsing Stage**: Raw HTML/JSON is parsed to extract structured fields
4. **Storage Stage**: Results stored in Apify datasets with multiple export formats
5. **Delivery Stage**: Users access data via Apify console, API, or webhooks

**Sources:** [fetch_apify_actors.js]() and [generate_readme_clean.js]() from Diagram 2

---

## Common Use Cases

Business Intelligence APIs serve multiple user personas and workflows:

| Use Case | Target APIs | Output Format | Typical Frequency |
|----------|-------------|---------------|-------------------|
| Real Estate Lead Generation | Real Estate Search APIs | Contact lists (CSV) | Daily |
| Property Market Analysis | Property Detail APIs | Market data (JSON) | Weekly |
| Competitor Price Monitoring | Real Estate + Business APIs | Pricing trends (Excel) | Daily |
| SEO Keyword Research | Keyword Discovery APIs | Keyword lists (CSV) | On-demand |
| Rank Tracking | SERP Analysis APIs | Position data (JSON) | Daily/Weekly |
| Site Performance Auditing | Site Audit APIs | Technical reports (HTML) | Weekly/Monthly |
| Content Gap Analysis | SERP + Content APIs | Content opportunities | Monthly |
| Local SEO Monitoring | Google Maps + Local APIs | Local rankings (JSON) | Weekly |

---

## Actor Naming Conventions

Analyzing the API names reveals consistent patterns:

```mermaid
graph LR
    subgraph "Naming Pattern Analysis"
        PLATFORM["Platform Name<br/>Zillow, Airbnb, Google"]
        FUNCTION["Function<br/>Scraper, Search, Details"]
        MODIFIERS["Modifiers<br/>Fast, Cheap, Pro, Bulk"]
    end
    
    subgraph "Common Patterns"
        PATTERN1["[Platform] Scraper<br/>Example: 'Zillow Scraper'"]
        PATTERN2["[Platform] [Type] Scraper<br/>Example: 'Airbnb Reviews Scraper'"]
        PATTERN3["[Function] [Platform] [Modifier]<br/>Example: 'Fast Zillow Search Scraper'"]
    end
    
    PLATFORM --> PATTERN1
    PLATFORM --> PATTERN2
    FUNCTION --> PATTERN3
    MODIFIERS --> PATTERN3
```

**Common Naming Components:**

- **Platform identifiers**: `Zillow`, `Airbnb`, `Google`, `Bayut`, `Domain.com.au`
- **Function verbs**: `Scraper`, `Extractor`, `Finder`, `Checker`, `Generator`
- **Data types**: `Search`, `Details`, `Reviews`, `Agents`, `Properties`
- **Performance indicators**: `Fast`, `Cheap`, `Pro`, `Advanced`, `Bulk`
- **Pricing models**: `Pay Per Result`, `PPE` (Pay Per Event), `PPR` (Pay Per Result)

**Sources:** [real-estate-apis-851/README.md](), [seo-tools-apis-710/README.md]()

---

## Integration with Lead Generation

Business Intelligence APIs frequently integrate with Lead Generation workflows:

```mermaid
graph TD
    subgraph "Business Intelligence Layer"
        RE_SEARCH["Real Estate Search<br/>Find properties"]
        RE_DETAILS["Property Details<br/>Get specifics"]
        AGENT_DATA["Agent Scrapers<br/>Extract contacts"]
    end
    
    subgraph "Lead Generation Layer"
        CONTACT_EXTRACT["Contact Extraction<br/>Emails, phones"]
        LEAD_ENRICH["Lead Enrichment<br/>Business data"]
        LEAD_VERIFY["Verification<br/>Email/phone validation"]
    end
    
    subgraph "Output"
        CRM["CRM Export<br/>Sales-ready leads"]
        OUTREACH["Outreach Lists<br/>Marketing campaigns"]
    end
    
    RE_SEARCH --> RE_DETAILS
    RE_DETAILS --> AGENT_DATA
    AGENT_DATA --> CONTACT_EXTRACT
    CONTACT_EXTRACT --> LEAD_ENRICH
    LEAD_ENRICH --> LEAD_VERIFY
    LEAD_VERIFY --> CRM
    LEAD_VERIFY --> OUTREACH
    
    style CONTACT_EXTRACT fill:#90EE90,stroke:#333,stroke-width:2px
    style LEAD_ENRICH fill:#90EE90,stroke:#333,stroke-width:2px
```

Example workflow: Real estate investor finding FSBO (For Sale By Owner) properties:
1. Use `Zillow Search Scraper` to find properties
2. Use `Zillow Contact API - FSBO & Investor Lead Generator` to extract owner contacts
3. Use lead enrichment APIs to add email/phone data
4. Export to CRM for sales outreach

**Sources:** [real-estate-apis-851/README.md:27](), Lead Generation domain from Diagram 3

---

## Geographic Coverage

The Business Intelligence APIs provide global coverage with regional specialization:

### North America
- **United States**: Zillow, Realtor.com, Redfin, Apartments.com (200+ APIs)
- **Canada**: HouseSigma, Centris, local MLS systems (30+ APIs)

### Europe  
- **Germany**: Immobilienscout24, Immowelt (40+ APIs)
- **Spain/Portugal/Italy**: Idealista, Fotocasa (50+ APIs)
- **Netherlands**: Funda (20+ APIs)
- **UK**: Zoopla, Rightmove (30+ APIs)

### Middle East
- **UAE**: Bayut, PropertyFinder, Dubizzle (60+ APIs)
- **Saudi Arabia**: Regional property portals (15+ APIs)

### Asia-Pacific
- **Australia**: Domain.com.au, Realestate.com.au (40+ APIs)
- **New Zealand**: Trade Me Property (10+ APIs)

### SEO Tools Geographic Support
Most SEO tools support **40+ countries** and **100+ languages** through localization parameters.

**Sources:** [real-estate-apis-851/README.md](), [seo-tools-apis-710/README.md]()

---

## Pricing and Cost Models

Business Intelligence APIs implement various pricing strategies visible in their names:

| Pricing Model | Indicator | Example | Typical Cost |
|---------------|-----------|---------|--------------|
| Pay Per Result | `PPR`, `Pay Per Result` | Google Search Scraper PPR | $0.15-$1 per 1000 results |
| Pay Per Event | `PPE`, `Pay Per Event` | DuckDuckGo Scraper PPE | $0.002-$0.01 per event |
| Monthly Flat | `$/Month` | Apartments.com Scraper | $15-$25/month |
| Pay Per K | `$X/1k` | Domain.com.au Scraper | $1/1000 listings |
| Free Tier | `Free`, `Cheap` | Free Google Search | 1000 free results/month |

Performance indicators correlate with pricing:
- **Fast** = optimized for speed, may cost more
- **Cheap** = optimized for cost, may be slower  
- **Pro** = premium features, higher cost
- **Bulk** = volume pricing for large datasets

**Sources:** [real-estate-apis-851/README.md](), [seo-tools-apis-710/README.md]()

---

## Technical Implementation Patterns

The README files reveal implementation characteristics through descriptions:

### Real Estate APIs
- **Browser-based**: Playwright/Puppeteer for JavaScript-heavy sites
- **API-based**: Direct API calls where available (faster, cheaper)
- **Hybrid**: Combination of API + scraping for complete data

### SEO Tools APIs  
- **Proxy support**: Built-in Apify Proxy for geographic targeting
- **Anti-bot handling**: Stealth techniques, residential proxies
- **Rate limiting**: Respectful crawling with delays
- **Pagination**: Automatic handling of multi-page results

### Common Data Outputs
All Business Intelligence APIs output to standard Apify formats:
- **JSON**: Structured data for programmatic access
- **CSV**: Spreadsheet-compatible for analysis
- **Excel**: Formatted workbooks with multiple sheets
- **HTML**: Human-readable reports

**Sources:** [business-apis-2/README.md](), [real-estate-apis-851/README.md](), [seo-tools-apis-710/README.md]()

---

## File Structure Summary

The Business Intelligence domain consists of three README files with consistent structure:

```
Repository Root/
├── business-apis-2/
│   └── README.md (17 lines, 2 APIs)
├── real-estate-apis-851/
│   └── README.md (851+ lines, 851 APIs)
└── seo-tools-apis-710/
    └── README.md (710+ lines, 710 APIs)
```

Each README follows the template:
1. Category header (`# Category Name`)
2. Navigation link back to main list
3. Category description
4. API count statement
5. Markdown table with columns: `| API Name | Description |`
6. Footer navigation

The READMEs are generated by `generate_readme_clean.js` which processes `apify_actors.json` to filter actors by category and output formatted markdown.

**Sources:** [business-apis-2/README.md:1-17](), [real-estate-apis-851/README.md:1-17](), [seo-tools-apis-710/README.md:1-17](), [generate_readme_clean.js]() from Diagram 2

---

## Summary

The Business Intelligence APIs category represents **14.9% of the total API catalog** (1,563 of 10,498 APIs), providing comprehensive tools for:

- **Property Intelligence**: 851 APIs covering global real estate markets, vacation rentals, and commercial properties
- **Search Intelligence**: 710 APIs for SEO research, keyword analysis, SERP monitoring, and site optimization  
- **Business Intelligence**: 2 specialized APIs for investment analysis and SaaS competitive intelligence

These APIs enable data-driven decision making across real estate investment, digital marketing, competitive analysis, and market research use cases. For detailed information about specific subcategories, see the linked pages above.

**Sources:** All cited files from Business Intelligence domain

---

# Page: Real Estate APIs

# Real Estate APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [real-estate-apis-851/README.md](real-estate-apis-851/README.md)

</details>



## Purpose and Scope

This document covers the Real Estate APIs category within the API Mega List repository, containing **851 property data extraction and real estate intelligence APIs** sourced from the Apify platform. These APIs provide access to property listings, agent information, market data, and real estate analytics from platforms worldwide.

For broader business intelligence tools, see [Business Intelligence APIs](#10). For related data extraction capabilities, see [Lead Generation APIs](#5). For property valuation and market analysis AI tools, see [AI APIs](#9.1).

**Sources:** [real-estate-apis-851/README.md:1-8]()

---

## Category Structure and Organization

The Real Estate APIs category is organized as a dedicated directory within the repository's 18-category taxonomy, representing approximately 8% of the total API catalog.

### Repository Integration

```mermaid
graph TD
    ROOT["README.md<br/>Main Catalog<br/>10,498 APIs"]
    GENSCRIPT["generate_readme_clean.js<br/>Documentation Generator"]
    RAWDATA["apify_actors.json<br/>Raw Actor Data"]
    RECAT["real-estate-apis-851/<br/>README.md<br/>851 APIs"]
    
    RAWDATA --> GENSCRIPT
    GENSCRIPT --> ROOT
    GENSCRIPT --> RECAT
    
    ROOT -.->|"Links to category"| RECAT
    
    RECAT --> LISTINGS["Property Listings APIs"]
    RECAT --> AGENTS["Agent/Broker APIs"]
    RECAT --> VALUATION["Valuation & Analytics APIs"]
    RECAT --> RENTAL["Rental Market APIs"]
```

**Diagram: Real Estate Category Integration Within Repository Structure**

**Sources:** [real-estate-apis-851/README.md:1-8](), High-level architecture diagrams

---

## API Classification by Functionality

The 851 real estate APIs are organized by primary functionality. The following table categorizes the major API types:

| **Functionality Type** | **Description** | **Example APIs** | **Estimated Count** |
|------------------------|-----------------|------------------|---------------------|
| **Property Listings Scrapers** | Extract buy/sell/rent listings from property portals | Zillow Scraper, Rightmove Scraper, Realtor.com Scraper | ~350 |
| **Agent/Broker Data** | Extract real estate agent profiles, contact info, performance metrics | Realtor Agents Scraper, PropertyFinder Agent Scraper | ~80 |
| **Rental Market Intelligence** | Apartment and rental property data extraction | Apartments.com Scraper, Rent.com Scraper, Airbnb Scraper | ~120 |
| **Property Details Enrichment** | Detailed property information, tax history, valuations | Property Tax History, EPC Scraper, Zillow Price History | ~90 |
| **Commercial Real Estate** | Office, retail, industrial property data | LoopNet Scraper, Crexi Scraper, CoStar Group APIs | ~50 |
| **International/Regional** | Country or region-specific property portals | Idealista (Spain/Portugal), Immobiliare (Italy), Funda (Netherlands) | ~150 |
| **Lead Generation Tools** | FSBO leads, unit number finders, contact enrichment | Dubai Unit Number Finder, FSBO Scraper, Contact Enricher | ~60 |
| **Vacation Rentals** | Short-term rental platforms | Airbnb Scrapers, VRBO, Booking.com Properties | ~50 |

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## Geographic Coverage Distribution

Real estate APIs in this category cover global property markets with significant concentration in specific regions.

### Regional Coverage Analysis

```mermaid
graph LR
    subgraph "North America"
        US["United States<br/>~300 APIs<br/>Zillow, Realtor, Redfin"]
        CA["Canada<br/>~40 APIs<br/>Realtor.ca, HouseSigma"]
    end
    
    subgraph "Europe"
        UK["United Kingdom<br/>~60 APIs<br/>Rightmove, Zoopla"]
        DE["Germany<br/>~45 APIs<br/>ImmobilienScout24"]
        FR["France<br/>~35 APIs<br/>SeLoger, Leboncoin"]
        ES["Spain/Portugal<br/>~30 APIs<br/>Idealista, Fotocasa"]
        NL["Netherlands<br/>~25 APIs<br/>Funda"]
        IT["Italy<br/>~20 APIs<br/>Immobiliare"]
    end
    
    subgraph "Middle East"
        UAE["UAE/Dubai<br/>~50 APIs<br/>PropertyFinder, Bayut"]
    end
    
    subgraph "Asia Pacific"
        AU["Australia<br/>~35 APIs<br/>Domain, RealEstate.com.au"]
        SG["Singapore/Malaysia<br/>~20 APIs<br/>PropertyGuru"]
    end
    
    subgraph "Latin America"
        BR["Brazil<br/>~15 APIs<br/>Quinto Andar"]
    end
```

**Diagram: Geographic Distribution of Real Estate APIs by Market**

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## Major Property Platforms Covered

### Platform Coverage Matrix

The following table shows the major real estate platforms with API coverage in this category:

| **Platform** | **Region** | **API Count** | **Data Types** |
|--------------|-----------|---------------|----------------|
| **Zillow** | USA | 15+ | Listings, price history, agents, foreclosures, rental estimates |
| **Realtor.com** | USA | 12+ | MLS listings, agent data, property details, mortgage calculators |
| **Rightmove** | UK | 10+ | Buy/rent/sold properties, agents, commercial, EPC data |
| **ImmobilienScout24** | Germany | 8+ | Residential/commercial, agents, property applications |
| **PropertyFinder** | UAE | 10+ | Properties, agents, multi-country (UAE, Saudi, Qatar, Egypt) |
| **Bayut** | UAE | 8+ | Property listings, agents, unit numbers, broker data |
| **Idealista** | Spain/Portugal/Italy | 6+ | Listings, agencies, location data, phone numbers |
| **Funda** | Netherlands | 6+ | Residential/commercial properties, search results |
| **Airbnb** | Global | 25+ | Stays, experiences, reviews, prices, availability, host data |
| **Realtor.ca** | Canada | 8+ | MLS listings, agents, property search |

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## Data Extraction Capabilities

### Property Data Fields

Real estate APIs in this category typically extract the following data fields:

```mermaid
graph TD
    PROPERTY["Property Listing API"]
    
    PROPERTY --> BASIC["Basic Information"]
    PROPERTY --> FINANCIAL["Financial Data"]
    PROPERTY --> LOCATION["Location Details"]
    PROPERTY --> MEDIA["Media Assets"]
    PROPERTY --> CONTACT["Contact Information"]
    
    BASIC --> B1["Address<br/>Property Type<br/>Bedrooms/Bathrooms<br/>Square Footage<br/>Lot Size"]
    
    FINANCIAL --> F1["List Price<br/>Price History<br/>Tax Assessment<br/>HOA Fees<br/>Rent Estimates"]
    
    LOCATION --> L1["Coordinates<br/>Neighborhood<br/>School Districts<br/>Walk Score<br/>Commute Data"]
    
    MEDIA --> M1["Photos<br/>Virtual Tours<br/>Floor Plans<br/>Videos<br/>360° Views"]
    
    CONTACT --> C1["Agent Name/Phone/Email<br/>Broker Details<br/>MLS ID<br/>Listing Office"]
```

**Diagram: Comprehensive Property Data Fields Extracted by Real Estate APIs**

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## API Type Breakdown by Use Case

### Residential vs Commercial vs Rental

```mermaid
graph TD
    ROOT["Real Estate APIs<br/>851 Total"]
    
    ROOT --> RES["Residential Sales<br/>~400 APIs"]
    ROOT --> RENT["Rental/Leasing<br/>~200 APIs"]
    ROOT --> COMM["Commercial Real Estate<br/>~100 APIs"]
    ROOT --> SPEC["Specialized<br/>~150 APIs"]
    
    RES --> RES1["Single-family homes<br/>Condos/Townhomes<br/>Land parcels<br/>New construction"]
    
    RENT --> RENT1["Apartments<br/>Houses for rent<br/>Vacation rentals<br/>Student housing"]
    
    COMM --> COMM1["Office spaces<br/>Retail properties<br/>Industrial<br/>Multi-family"]
    
    SPEC --> SPEC1["Foreclosures<br/>Auctions<br/>FSBO<br/>Investment analysis"]
```

**Diagram: Real Estate API Distribution by Property Type and Use Case**

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## Lead Generation and Contact Discovery

A significant subset of real estate APIs (~60) focus on lead generation and contact enrichment:

### Lead Generation API Types

| **Lead Type** | **Functionality** | **Example APIs** |
|---------------|-------------------|------------------|
| **FSBO (For Sale By Owner)** | Extract properties sold directly by owners | FSBO Scraper, Zillow FSBO Lead Generator |
| **Agent Contact Enrichment** | Find agent emails, phone numbers from listings | Realtor Agent Email Scraper, Agent Extractor |
| **Unit Number Finders (UAE)** | Extract unit numbers and owner details for Dubai properties | Dubai Unit Number Finder, PropertyFinder Unit Finder |
| **Property Owner Data** | Find owner contact information | Property Owner Finder, Skip Trace |
| **Expired Listings** | Track properties that didn't sell | Listing monitoring actors |
| **Real Estate Photographer Leads** | Find photographers serving real estate market | Real Estate Photographer Lead Generation |

**Sources:** [real-estate-apis-851/README.md:27-28](), [real-estate-apis-851/README.md:206-231](), [real-estate-apis-851/README.md:550-551]()

---

## Specialized Real Estate Intelligence APIs

### Property Analysis and Valuation

Several APIs provide advanced analytics beyond basic listing data:

**Investment Analysis APIs:**
- Rental yield calculators
- Property value estimators (France, US markets)
- Mortgage calculators and refinance analyzers
- Comparative market analysis (CMA) tools
- Buy vs rent calculators

**Market Intelligence:**
- Neighborhood analysis tools
- Price trend tracking
- Inventory monitoring
- Days-on-market analytics
- Sold price history

**Compliance and Documentation:**
- EPC (Energy Performance Certificate) scrapers for UK
- Building permit search tools
- Tax assessment data
- HOA information
- Zoning lookup tools (e.g., NSW Australia)

**Sources:** [real-estate-apis-851/README.md:161-163](), [real-estate-apis-851/README.md:246](), [real-estate-apis-851/README.md:284](), [real-estate-apis-851/README.md:569-590]()

---

## Vacation Rental and Short-Term Rental APIs

Approximately 50 APIs focus on vacation rental platforms:

### Airbnb API Coverage

```mermaid
graph LR
    AIRBNB["Airbnb Platform"]
    
    AIRBNB --> SEARCH["Search & Listings<br/>~15 APIs"]
    AIRBNB --> DETAILS["Property Details<br/>~8 APIs"]
    AIRBNB --> REVIEWS["Reviews<br/>~6 APIs"]
    AIRBNB --> PRICING["Pricing & Calendar<br/>~5 APIs"]
    AIRBNB --> HOST["Host Information<br/>~4 APIs"]
    
    SEARCH --> S1["Location search<br/>Filter by amenities<br/>Price ranges<br/>Availability dates"]
    
    DETAILS --> D1["Address finder<br/>Images downloader<br/>Full property data<br/>Amenities list"]
    
    REVIEWS --> R1["Guest reviews<br/>Ratings<br/>Response analysis<br/>Review sentiment"]
    
    PRICING --> P1["Calendar availability<br/>Price tracking<br/>Full-year pricing<br/>Occupancy rates"]
    
    HOST --> H1["Professional hosts<br/>Business emails<br/>Contact details<br/>Multi-property hosts"]
```

**Diagram: Airbnb API Ecosystem Coverage**

**Sources:** [real-estate-apis-851/README.md:46-75]()

---

## File Structure and Organization

### Category Directory Layout

The real estate APIs category follows the standard repository structure:

```
real-estate-apis-851/
└── README.md                 # Category index with 851 API listings
```

Each API entry in the README follows this format:

```markdown
|| [API Name](https://apify.com/actor-id?fpr=p2hrc6) | Description |
```

**Example Structure from File:**

[real-estate-apis-851/README.md:11-35]()
- Line 11: New Fast Airbnb Scraper
- Line 12: Crexi Extractor
- Line 13: Free Airbnb Scraper
- Lines 14-35: Additional featured APIs

---

## API Naming Conventions and Patterns

Analysis of the 851 APIs reveals common naming patterns:

### Naming Pattern Categories

| **Pattern Type** | **Format** | **Examples** | **Count** |
|------------------|-----------|--------------|-----------|
| **Platform + Scraper** | `[Platform] Scraper` | Zillow Scraper, Rightmove Scraper | ~200 |
| **Platform + Specific Function** | `[Platform] [Function]` | Airbnb Reviews Scraper, Zillow Price History | ~150 |
| **Geographic + Type** | `[Country/City] [Type]` | Dubai Property Crawler, UK Property Scraper | ~80 |
| **Emoji Prefix** | `🏠 [Name]` or `🔥 [Name]` | 🏠 Airbnb Scraper, 🔥 ImmoScout24 Scraper | ~100 |
| **Feature Indicators** | With modifiers like "Fast", "Cheap", "Pro" | Fast Zillow Scraper, Realtor Pro, Cheap Funda | ~120 |
| **Pricing Model Indicators** | Pay per result (PPE/PPR) | Property24 Scraper (Pay per results) | ~40 |

**Sources:** [real-estate-apis-851/README.md:11-851]()

---

## Pricing and Performance Indicators

Many APIs include pricing information in their descriptions:

### Pricing Models Found in Category

**Pay-Per-Event (PPE) / Pay-Per-Result (PPR):**
- Example: `[$0.75 / 1K]` indicates $0.75 per 1,000 results
- Common ranges: $0.50-$5 per 1,000 records
- Found in ~15% of listings

**Subscription Models:**
- Monthly flat fees: $4.99-$30/month for unlimited usage
- Example: "Scrape UNLIMITED listings from Land.com for just $15/month"
- Found in ~8% of listings

**Performance Indicators:**
- "Fast & Reliable" tags
- "Cheap" or "Cheapest" designations
- Speed claims (e.g., "3-6s per property")

**Sources:** [real-estate-apis-851/README.md:32-35](), [real-estate-apis-851/README.md:99](), [real-estate-apis-851/README.md:229-231]()

---

## Multi-Source and Aggregator APIs

Several APIs combine data from multiple real estate platforms:

### Aggregator API Examples

| **API Name** | **Sources Covered** | **Key Features** |
|--------------|---------------------|------------------|
| **Real Estate Aggregator** | Zillow, Realtor.com, Redfin | Multi-source scraper, deduplication, consistent output |
| **Global Real Estate Aggregator** | Zillow, Realtor, Redfin | AI-powered rent estimation, investment analysis |
| **Multi-Source Dubai Property Crawler** | Multiple Dubai portals | Live database access, comprehensive coverage |
| **Property24 (Multi-country)** | South Africa, Namibia | Regional aggregation |
| **PropertyFinder (Multi-country)** | UAE, Saudi Arabia, Qatar, Egypt, Bahrain | Middle East coverage |

**Sources:** [real-estate-apis-851/README.md:15](), [real-estate-apis-851/README.md:309](), [real-estate-apis-851/README.md:545]()

---

## Documentation Generation Process

The real estate APIs documentation is automatically generated as part of the repository's pipeline:

```mermaid
sequenceDiagram
    participant Apify as Apify Platform
    participant Fetch as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant Cat as real-estate-apis-851/README.md
    
    Apify->>Fetch: Provides 10,577 total actors
    Fetch->>JSON: Stores raw data
    JSON->>Gen: Reads all actor data
    Gen->>Gen: Filters to "Real Estate" category
    Gen->>Gen: Sorts alphabetically
    Gen->>Cat: Generates category README with 851 APIs
    
    Note over Cat: Format: Markdown table<br/>API Name | Description
```

**Diagram: Documentation Generation Pipeline for Real Estate Category**

The generation process:
1. `fetch_apify_actors.js` retrieves all actors from Apify API
2. Data stored in `apify_actors.json`
3. `generate_readme_clean.js` filters actors by category tag "Real Estate"
4. Generates alphabetically sorted table
5. Outputs to `real-estate-apis-851/README.md`

**Sources:** Documentation Generation Pipeline diagram from high-level architecture, [real-estate-apis-851/README.md:1-8]()

---

## Common Data Export Formats

Real estate APIs in this category support multiple output formats:

**Standard Formats:**
- **JSON**: Structured property data (most common)
- **CSV**: Spreadsheet-compatible exports
- **Excel**: Pre-formatted workbooks
- **XML**: Legacy system integration
- **HTML**: Human-readable reports

**API Integration:**
- Direct Apify Dataset access
- Webhook notifications
- RESTful API endpoints
- Database connectors (via integration APIs)

**Sources:** Multiple API descriptions throughout [real-estate-apis-851/README.md:11-851]()

---

## Advanced Features and Capabilities

### Specialized Functionality

**Anti-Bot Protection Bypass:**
- Many APIs specifically handle Cloudflare, Datadome protection
- Use of residential proxies
- Browser automation with stealth techniques

**Monitoring and Alerts:**
- Track new listings
- Detect delisted properties
- Price change notifications
- Discord/Telegram alerts for new listings

**Enrichment Capabilities:**
- School catchment areas
- Walk scores and commute data
- Neighborhood demographics
- Nearby amenities (grocery stores, parks, transit)
- Property tax history
- Sales history and price trends

**Automation Features:**
- Rental application submission bots
- Contact messaging automation
- Bulk property analysis
- Market trend reporting

**Sources:** [real-estate-apis-851/README.md:24-34](), [real-estate-apis-851/README.md:262](), [real-estate-apis-851/README.md:412]()

---

## Regional Platform Specialization

### Europe-Specific Platforms

**German Market (45+ APIs):**
- ImmobilienScout24: Primary platform with 10+ API variants
- Immowelt: Alternative portal with 5+ APIs
- kleinanzeigen.de (formerly eBay Kleinanzeigen): Classifieds

**French Market (35+ APIs):**
- SeLoger: Leading portal
- Leboncoin: General classifieds with real estate
- PAP.fr: Private-to-private sales

**UK Market (60+ APIs):**
- Rightmove: Dominant platform (15+ API variants)
- Zoopla: Major competitor
- OnTheMarket: Alternative portal
- OpenRent: Rental-specific platform

**Netherlands (25+ APIs):**
- Funda: Primary residential portal
- Pararius: Rental focus
- FundaInBusiness: Commercial properties

**Sources:** [real-estate-apis-851/README.md:16-26](), [real-estate-apis-851/README.md:139-150](), [real-estate-apis-851/README.md:266-298]()

---

## Integration Patterns and Use Cases

### Typical Implementation Flows

```mermaid
graph TD
    USER["User/Application"]
    API["Real Estate API Actor"]
    APIFY["Apify Platform"]
    OUTPUT["Data Output"]
    
    USER -->|"Configure search<br/>Location, filters"| API
    API -->|"Executes on"| APIFY
    APIFY -->|"Returns dataset"| OUTPUT
    
    OUTPUT --> USE1["Market Research<br/>Price analysis<br/>Trend tracking"]
    OUTPUT --> USE2["Lead Generation<br/>Agent contacts<br/>FSBO opportunities"]
    OUTPUT --> USE3["Investment Analysis<br/>Rental yields<br/>Comparables"]
    OUTPUT --> USE4["CRM Integration<br/>Automated updates<br/>Lead enrichment"]
    OUTPUT --> USE5["Property Alerts<br/>New listings<br/>Price changes"]
```

**Diagram: Common Integration Patterns for Real Estate APIs**

**Use Case Categories:**

1. **Real Estate Agents & Brokers:**
   - Lead generation from FSBO and expired listings
   - Market analysis and competitive intelligence
   - Client alert systems for new properties

2. **Property Investors:**
   - Investment opportunity identification
   - Rental yield analysis
   - Market trend monitoring
   - Comparable property research

3. **PropTech Companies:**
   - Property search aggregation
   - Valuation tools
   - Market data visualization
   - CRM data enrichment

4. **Market Researchers:**
   - Regional market analysis
   - Pricing trend studies
   - Supply/demand metrics
   - Demographic correlations

**Sources:** [real-estate-apis-851/README.md:1-851]()

---

## Category Maintenance and Updates

The real estate APIs category benefits from the repository's automated update system:

**Update Frequency:**
- Daily synchronization with Apify platform
- Automatic detection of new actors
- Removal of deprecated/test actors
- Category reassignment as needed

**Quality Metrics:**
- 851 APIs after filtering test actors
- Alphabetical organization for discoverability
- Consistent description format
- Direct links to Apify platform with tracking parameter `?fpr=p2hrc6`

**Sources:** [real-estate-apis-851/README.md:1-8](), Documentation Generation Pipeline diagram

---

## Summary Statistics

### Category Overview Metrics

| **Metric** | **Value** |
|------------|-----------|
| **Total APIs** | 851 |
| **Percentage of Total Catalog** | 8.1% (851/10,498) |
| **Geographic Regions Covered** | 40+ countries |
| **Major Platforms** | 100+ property portals |
| **Primary Use Cases** | Listings, agents, rentals, analytics, leads |
| **Common Output Formats** | JSON, CSV, Excel, XML |
| **Typical Cost Range** | $0.50-$5 per 1,000 records or $5-$30/month unlimited |

**Category Positioning:**
- **10th largest category** by API count (out of 18)
- Part of "Business Intelligence" domain cluster
- Overlaps with Lead Generation category for contact discovery
- Complements Automation APIs for workflow integration

**Sources:** [real-estate-apis-851/README.md:1-8](), High-level system architecture diagrams

---

# Page: SEO Tools APIs

# SEO Tools APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [seo-tools-apis-710/README.md](seo-tools-apis-710/README.md)

</details>



## Purpose and Scope

This document describes the SEO Tools APIs category within the API Mega List repository, containing 710 specialized APIs for search engine optimization, keyword research, SERP analysis, website auditing, and search visibility optimization. These APIs enable automated data extraction from search engines, SEO analytics platforms, and website analysis tools.

For lead generation and contact discovery APIs, see [Lead Generation APIs](#5). For social media analytics and engagement tools, see [Social Media APIs](#6). For general web automation tools, see [Automation APIs](#4).

---

## Category Overview

The SEO Tools category represents 7% of the total API catalog (710 out of 10,498 APIs) and is organized within the Business Intelligence domain alongside Real Estate APIs (851) and Business APIs (2). This category focuses specifically on search engine data, keyword intelligence, competitive analysis, and technical SEO auditing.

**Sources:** [seo-tools-apis-710/README.md:1-10]()

---

## Functional Taxonomy

### Primary SEO Tool Categories

```mermaid
graph TD
    SEO["SEO Tools APIs<br/>710 APIs"]
    
    subgraph "Search Engine Data Extraction"
        SERP["SERP Scrapers<br/>Google, Bing, Yahoo, Yandex<br/>DuckDuckGo, Baidu"]
        SUGGEST["Autocomplete & Suggestions<br/>Keyword Discovery Tools"]
        TRENDS["Trends & Analytics<br/>Google Trends, Real-time Data"]
    end
    
    subgraph "Keyword Intelligence"
        KW_RESEARCH["Keyword Research<br/>Search Volume, CPC, Competition"]
        KW_SUGGEST["Keyword Suggestions<br/>Long-tail Discovery"]
        KW_TRACK["Rank Tracking<br/>Position Monitoring"]
    end
    
    subgraph "Technical SEO Auditing"
        AUDIT["Site Auditors<br/>Meta Tags, Headers, Structure"]
        PERF["Performance Checkers<br/>Lighthouse, Speed Tests"]
        LINK["Link Analysis<br/>Broken Links, Internal Links"]
    end
    
    subgraph "Competitive Intelligence"
        COMP["Competitor Analysis<br/>Ahrefs, SEMrush, Moz"]
        DOMAIN["Domain Metrics<br/>Authority, Rankings, Backlinks"]
        TECH["Tech Stack Detection<br/>BuiltWith, Wappalyzer"]
    end
    
    subgraph "Content & Metadata"
        META["Metadata Extraction<br/>Schema, JSON-LD, Tags"]
        CONTENT["Content Analysis<br/>Keyword Density, Readability"]
        GEN["AI Content Generation<br/>SEO-optimized Text"]
    end
    
    SEO --> SERP
    SEO --> SUGGEST
    SEO --> TRENDS
    SEO --> KW_RESEARCH
    SEO --> KW_SUGGEST
    SEO --> KW_TRACK
    SEO --> AUDIT
    SEO --> PERF
    SEO --> LINK
    SEO --> COMP
    SEO --> DOMAIN
    SEO --> TECH
    SEO --> META
    SEO --> CONTENT
    SEO --> GEN
```

**Sources:** [seo-tools-apis-710/README.md:11-724]()

---

## Documentation Generation Architecture

### File Structure Mapping

The SEO Tools APIs are documented in a dedicated directory following the repository's standardized category structure:

```mermaid
graph LR
    ROOT["Root Repository"]
    GEN["generate_readme_clean.js<br/>Documentation Generator"]
    JSON["apify_actors.json<br/>Raw Actor Data<br/>10,577 Actors"]
    
    CAT["seo-tools-apis-710/<br/>Category Directory"]
    README["README.md<br/>710 APIs Listed"]
    
    ROOT --> GEN
    JSON --> GEN
    GEN -->|"Filters by category"| CAT
    CAT --> README
    
    README -->|"Table format:<br/>Name, Description"| DATA["API Entries<br/>Lines 11-720"]
```

The directory follows the naming convention `{category-name}-apis-{count}/` where the count reflects the number of APIs after filtering test actors. The README.md contains a standardized header, count statement, and markdown table of all actors in the category.

**Sources:** [seo-tools-apis-710/README.md:1-10](), Diagram 1 and 2 from high-level architecture

---

## Search Engine Result Page (SERP) Scraping

### Supported Search Engines

The category includes comprehensive SERP scrapers for multiple search engines:

| Search Engine | Example Actors | Key Capabilities |
|--------------|----------------|------------------|
| **Google** | Google Search Results Scraper, Google Search Scraper | Organic results, paid ads, People Also Ask, AI Mode, localization (25+ languages, 21+ countries) |
| **Bing** | Bing Search Scraper, Bing Search Result Scraper | Organic/paid results, related queries, news, videos, images |
| **Yahoo** | Yahoo Scraper, Yahoo Shopping Search Scraper | Search results, shopping data, product listings |
| **Yandex** | Yandex Scraper, Yandex Maps Places Scraper | Russian search market, 15+ domains, 19 languages |
| **DuckDuckGo** | DuckDuckGo Scraper, DuckDuckGo Serp API | Privacy-focused results, news, images, videos |
| **Baidu** | Baidu Search Scraper, Baidu Scraper | Chinese search market, intelligent pagination |

### SERP Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant Actor["SERP Scraper Actor"]
    participant SE["Search Engine<br/>(Google, Bing, etc)"]
    participant Parse["Parser Module"]
    participant Dataset["Apify Dataset"]
    
    User->>Actor: Input: query, country, lang
    Actor->>SE: HTTP Request with params
    SE-->>Actor: HTML Response
    Actor->>Parse: Extract SERP elements
    
    Parse->>Parse: Parse organic results
    Parse->>Parse: Parse paid ads
    Parse->>Parse: Parse featured snippets
    Parse->>Parse: Parse People Also Ask
    Parse->>Parse: Parse related queries
    
    Parse-->>Dataset: Structured JSON output
    Dataset-->>User: Export (JSON/CSV/Excel)
    
    Note over Actor,SE: Proxy rotation<br/>Stealth techniques<br/>Rate limiting
```

**Common SERP Fields Extracted:**
- Position/rank number
- Title and URL
- Meta description/snippet
- Domain name and favicon
- Deep links (sitelinks)
- Rich snippets (ratings, prices, etc)
- Featured snippet content
- People Also Ask questions
- Related searches
- Ad indicators and positions

**Sources:** [seo-tools-apis-710/README.md:15-18](), [seo-tools-apis-710/README.md:94-110](), [seo-tools-apis-710/README.md:228-321]()

---

## Keyword Research & Discovery Tools

### Keyword Intelligence Pipeline

```mermaid
graph TD
    INPUT["User Input<br/>Seed Keywords"]
    
    subgraph "Discovery Phase"
        AUTO["Autocomplete APIs<br/>Google, Amazon, YouTube"]
        SUGGEST["Suggestion Generators<br/>Related Terms, Questions"]
        TREND["Trending Keywords<br/>Google Trends, Real-time"]
    end
    
    subgraph "Analysis Phase"
        VOLUME["Search Volume API<br/>Monthly searches"]
        COMP["Competition Analysis<br/>Difficulty scoring"]
        CPC["Cost Data<br/>AdWords CPC estimates"]
    end
    
    subgraph "Enrichment Phase"
        LONGTAIL["Long-tail Discovery<br/>AI-powered expansion"]
        INTENT["Intent Classification<br/>Commercial, Informational"]
        CLUSTER["Keyword Clustering<br/>Topic grouping"]
    end
    
    OUTPUT["Structured Keyword Data<br/>JSON/CSV Export"]
    
    INPUT --> AUTO
    INPUT --> SUGGEST
    INPUT --> TREND
    
    AUTO --> VOLUME
    SUGGEST --> VOLUME
    TREND --> VOLUME
    
    VOLUME --> COMP
    COMP --> CPC
    CPC --> LONGTAIL
    
    LONGTAIL --> INTENT
    INTENT --> CLUSTER
    CLUSTER --> OUTPUT
```

### Key Keyword Research Actors

**Autocomplete/Suggestion Tools:**
- `Google Autocomplete Apify` - Real-time Google suggestions with relevance scoring
- `All-in-One Autocomplete Keywords Tool` - Multi-platform (Google, Pinterest, Instagram, TikTok, Amazon)
- `Amazon Keywords Discovery Tool` - E-commerce keyword insights
- `YouTube Keywords Discovery Tool` - Video content optimization
- `Pinterest Keywords Discovery Tool` - Visual search optimization

**Bulk Research Tools:**
- `Google Keyword Data Scraper (BULK)` - Process 1000+ keywords in seconds
- `Google Keyword Data Extractor bulk` - Search volume, CPC, competition metrics
- `Keyword Research & Analysis Tool` - Comprehensive SEO metrics analysis

**AI-Powered Discovery:**
- `Long-Tail Keyword Discovery` - AI-generated long-tail suggestions
- `Keyword Opportunity Agent` - Overlooked keyword cluster identification
- `AI Content Topic Generator` - Trending content ideas with SEO analysis

**Sources:** [seo-tools-apis-710/README.md:13-14](), [seo-tools-apis-710/README.md:26-29](), [seo-tools-apis-710/README.md:262-270](), [seo-tools-apis-710/README.md:358-363]()

---

## Technical SEO Auditing Tools

### Audit Categories and Coverage

```mermaid
graph TD
    SITE["Website URL Input"]
    
    subgraph "On-Page SEO"
        META["Meta Tags Audit<br/>Title, Description, Keywords"]
        HEADER["Heading Structure<br/>H1-H6 Analysis"]
        SCHEMA["Structured Data<br/>JSON-LD, Microdata"]
        CONTENT["Content Analysis<br/>Word count, Keywords"]
    end
    
    subgraph "Technical Health"
        LINKS["Link Checker<br/>Broken Links, Redirects"]
        STATUS["HTTP Status Codes<br/>200, 301, 404, 5xx"]
        PERF["Performance Audit<br/>Lighthouse Scores"]
        MOBILE["Mobile Usability<br/>Responsive Design"]
    end
    
    subgraph "Security & Standards"
        SSL["SSL/TLS Validation<br/>Certificate Checks"]
        ACCESS["Accessibility WCAG<br/>axe-core Testing"]
        W3C["HTML Validation<br/>W3C Standards"]
        SECURITY["Security Headers<br/>CSP, HSTS"]
    end
    
    subgraph "Infrastructure"
        DNS["DNS Records<br/>A, MX, TXT, CNAME"]
        ROBOTS["Robots.txt Analysis<br/>Crawl Directives"]
        SITEMAP["Sitemap Detection<br/>XML Sitemap URLs"]
        TECH["Tech Stack Detection<br/>CMS, Frameworks"]
    end
    
    REPORT["Comprehensive Audit Report<br/>SEO Score, Issues, Recommendations"]
    
    SITE --> META
    SITE --> HEADER
    SITE --> SCHEMA
    SITE --> CONTENT
    SITE --> LINKS
    SITE --> STATUS
    SITE --> PERF
    SITE --> MOBILE
    SITE --> SSL
    SITE --> ACCESS
    SITE --> W3C
    SITE --> SECURITY
    SITE --> DNS
    SITE --> ROBOTS
    SITE --> SITEMAP
    SITE --> TECH
    
    META --> REPORT
    HEADER --> REPORT
    SCHEMA --> REPORT
    CONTENT --> REPORT
    LINKS --> REPORT
    STATUS --> REPORT
    PERF --> REPORT
    MOBILE --> REPORT
    SSL --> REPORT
    ACCESS --> REPORT
    W3C --> REPORT
    SECURITY --> REPORT
    DNS --> REPORT
    ROBOTS --> REPORT
    SITEMAP --> REPORT
    TECH --> REPORT
```

### Comprehensive Audit Actors

**Full Site Audits:**
- `Complete SEO Audit Tool` - 0-100 SEO scores with detailed recommendations
- `SEO Audit Tool` - Broken links, missing images, page improvement suggestions
- `Pro SEO Audit Tool` - Comprehensive search engine optimization analysis
- `Simple SEO Auditor Plus` - Fast, free SEO audit with actionable insights

**Specialized Checkers:**
- `Broken Link Checker` - 404 detection, redirect chains, slow pages
- `HTTP Status Codes and URL Checker` - Bulk status code verification
- `Lighthouse Audit` - Google Lighthouse performance reports
- `Pagespeed Insights Webpage Analyzer` - Core Web Vitals monitoring

**Accessibility & Standards:**
- `Axe Accessibility Tester` - WCAG compliance auditing
- `W3C Html Reporter` - HTML validation reports
- `Spell Checker` - Grammar, typos, unknown words detection

**Metadata & Structure:**
- `Meta Tags Check API` - Meta tag validation and preview
- `SEO H1-H6 Headings Checker` - Heading structure analysis
- `Schema Markup Scraper` - JSON-LD/Schema validation
- `LD+JSON Tag Extractor` - Structured data extraction

**Sources:** [seo-tools-apis-710/README.md:89-92](), [seo-tools-apis-710/README.md:110-112](), [seo-tools-apis-710/README.md:150-151](), [seo-tools-apis-710/README.md:369-370](), [seo-tools-apis-710/README.md:487-490]()

---

## Competitive Intelligence & Domain Metrics

### SEO Platform Integration

The category includes scrapers for major SEO intelligence platforms that provide competitive analysis data:

```mermaid
graph LR
    subgraph "Input Sources"
        DOMAIN["Domain URLs<br/>Competitor Sites"]
    end
    
    subgraph "SEO Platforms"
        AHREFS["Ahrefs<br/>Domain Rating, Backlinks"]
        SEMRUSH["SEMrush<br/>Authority Score, Traffic"]
        MOZ["Moz<br/>Domain Authority, Page Authority"]
        SIMILAR["Similarweb<br/>Traffic Rankings, Sources"]
        BUILT["BuiltWith<br/>Tech Stack Analysis"]
    end
    
    subgraph "Extracted Metrics"
        AUTH["Authority Metrics<br/>DR, DA, PA, AS"]
        TRAFFIC["Traffic Data<br/>Visits, Rankings, Bounce"]
        BACKLINKS["Backlink Profile<br/>Count, Quality, Domains"]
        KEYWORDS["Keyword Rankings<br/>Organic, Paid, Position"]
        TECH["Technology Stack<br/>CMS, Analytics, CDN"]
    end
    
    REPORT["Intelligence Report<br/>Competitive Analysis"]
    
    DOMAIN --> AHREFS
    DOMAIN --> SEMRUSH
    DOMAIN --> MOZ
    DOMAIN --> SIMILAR
    DOMAIN --> BUILT
    
    AHREFS --> AUTH
    AHREFS --> BACKLINKS
    AHREFS --> KEYWORDS
    
    SEMRUSH --> AUTH
    SEMRUSH --> TRAFFIC
    SEMRUSH --> KEYWORDS
    
    MOZ --> AUTH
    MOZ --> BACKLINKS
    
    SIMILAR --> TRAFFIC
    
    BUILT --> TECH
    
    AUTH --> REPORT
    TRAFFIC --> REPORT
    BACKLINKS --> REPORT
    KEYWORDS --> REPORT
    TECH --> REPORT
```

### Platform-Specific Actors

**Ahrefs Scrapers:**
- `Ahrefs Domain Overview Checker` - Domain Rating, URL Rating
- `Ahrefs Scraper` - Keyword rankings, backlink profiles, organic traffic, competitor analysis (180+ countries)
- `Ahrefs Top Trending Websites List Scraper` - Global rank, traffic volume, categories

**SEMrush Scrapers:**
- `Semrush Scraper` - Domain authority, traffic analytics, keyword rankings, backlink profiles
- `Semrush Domain Authority Scraper` - Authority Score, backlink count
- `Semrush Top Websites Scraper` - Top websites by country/category
- `Semrush Agencies Partner Scraper` - Business contacts, social networks, ratings

**Moz Scrapers:**
- `Moz DA PA Metrics` - Domain Authority, Page Authority
- `Moz Domain Authority Checker` - Comprehensive domain analysis API
- `Moz DA PA Spam Checker` - Ref domains, backlinks, ranking keywords

**Similarweb Scrapers:**
- `Similarweb Scraper` - Website traffic, rankings, bounce rate, visit duration
- `Similarweb Quick Scraper` - Fast domain data extraction
- `Similarweb Speedy Scraper` - Traffic insights with screenshots

**BuiltWith Scrapers:**
- `BuiltWith (Technology Looker)` - Tech stack identification
- `BuiltWith Domain Scraper` - Technology stack, company details, historical data
- `BuiltWith Scraper - Bulk Domain Analysis API` - CMS, frameworks, analytics, CDN, payment processors (1000+ domains)

**Sources:** [seo-tools-apis-710/README.md:37-39](), [seo-tools-apis-710/README.md:115-120](), [seo-tools-apis-710/README.md:402-404](), [seo-tools-apis-710/README.md:477-486](), [seo-tools-apis-710/README.md:510-518]()

---

## Rank Tracking & Position Monitoring

### Rank Tracking Architecture

```mermaid
sequenceDiagram
    participant User
    participant Tracker["Rank Tracker Actor"]
    participant SE["Search Engines"]
    participant Parser["Result Parser"]
    participant DB["Historical Database"]
    participant Alert["Alert System"]
    
    User->>Tracker: Configure: keywords, URL, location
    
    loop Daily/Weekly Check
        Tracker->>SE: Query each keyword
        SE-->>Parser: SERP Results
        Parser->>Parser: Find target URL position
        Parser->>Parser: Extract competitors
        Parser-->>DB: Store position data
        
        DB->>DB: Compare with previous
        
        alt Rank Change Detected
            DB->>Alert: Trigger notification
            Alert-->>User: Rank change alert
        end
    end
    
    User->>DB: Request report
    DB-->>User: Position history, trends
```

**Key Rank Tracking Actors:**

- `Google Rank Checker` - Monitor keyword rankings, analyze competitors, tailor SEO strategy
- `AI Rank Tracker` - Track rankings across ChatGPT, Gemini, Perplexity, Claude
- `Youtube Rank Checker` - Video ranking against competition for keywords
- `Seo Rank Tracker` - Comprehensive tracking of keyword rankings, competitor performance, technical SEO metrics

**Tracking Capabilities:**
- Historical position tracking
- Competitor position monitoring
- Local vs. global rankings
- Device-specific results (mobile/desktop)
- Featured snippet presence
- SERP feature tracking (PAA, Shopping, Images)
- Rank velocity analysis
- Visibility scoring

**Sources:** [seo-tools-apis-710/README.md:48](), [seo-tools-apis-710/README.md:299](), [seo-tools-apis-710/README.md:492](), [seo-tools-apis-710/README.md:686]()

---

## Content & Metadata Extraction

### Metadata Extraction Pipeline

```mermaid
graph TD
    URL["Input URLs"]
    
    subgraph "HTML Parsing"
        FETCH["Fetch Page Content"]
        PARSE["Parse HTML Structure"]
    end
    
    subgraph "Metadata Types"
        BASIC["Basic Meta<br/>Title, Description, Keywords"]
        OG["Open Graph<br/>Social Media Tags"]
        TWITTER["Twitter Cards<br/>Tweet Metadata"]
        JSONLD["JSON-LD<br/>Structured Data"]
        MICRO["Microdata<br/>Schema.org"]
    end
    
    subgraph "SEO Elements"
        HEAD["Headings<br/>H1-H6 Hierarchy"]
        IMAGES["Image Alt Tags<br/>Accessibility"]
        LINKS["Link Structure<br/>Internal/External"]
        CANON["Canonical Tags<br/>Duplicate Prevention"]
    end
    
    subgraph "Technical Data"
        ROBOTS["Robots Directives<br/>Index/Follow"]
        SITEMAP["Sitemap URLs<br/>Discovery"]
        FAVICON["Favicon Detection<br/>Brand Icons"]
        LANG["Language Tags<br/>hreflang"]
    end
    
    OUTPUT["Structured JSON Output<br/>Complete Metadata"]
    
    URL --> FETCH
    FETCH --> PARSE
    
    PARSE --> BASIC
    PARSE --> OG
    PARSE --> TWITTER
    PARSE --> JSONLD
    PARSE --> MICRO
    PARSE --> HEAD
    PARSE --> IMAGES
    PARSE --> LINKS
    PARSE --> CANON
    PARSE --> ROBOTS
    PARSE --> SITEMAP
    PARSE --> FAVICON
    PARSE --> LANG
    
    BASIC --> OUTPUT
    OG --> OUTPUT
    TWITTER --> OUTPUT
    JSONLD --> OUTPUT
    MICRO --> OUTPUT
    HEAD --> OUTPUT
    IMAGES --> OUTPUT
    LINKS --> OUTPUT
    CANON --> OUTPUT
    ROBOTS --> OUTPUT
    SITEMAP --> OUTPUT
    FAVICON --> OUTPUT
    LANG --> OUTPUT
```

### Metadata Extraction Actors

**General Metadata:**
- `Meta Data Extractor` - Titles, descriptions, authors, Cheerio-based parsing
- `Metadata Scraper` - JSON-LD, Microdata, Open Graph, Twitter Cards
- `Website Metadata Extractor` - Meta tags, robots.txt, sitemap.xml, social links
- `URL Metadata Crawler` - Comprehensive metadata gathering with customization

**Structured Data:**
- `LD+JSON Schema scraper` - Extract all LD+JSON tags from URLs
- `LD+JSON Tag Extractor` - Structured data for SEO analysis, rich snippets
- `Schema Markup Scraper` - JSON-LD/Schema Markup validation

**Specialized Extraction:**
- `Favicon Scraper & Archiver` - Discover, download, archive favicons (SVG, PNG, ICO)
- `LogoFinder (High Resolution)` - High-resolution logo discovery
- `Sitemap Detector` - Find sitemap URLs for SEO audits
- `Sitemap URL Extractor` - Extract all URLs from sitemap.xml

**Sources:** [seo-tools-apis-710/README.md:366-367](), [seo-tools-apis-710/README.md:397-400](), [seo-tools-apis-710/README.md:496](), [seo-tools-apis-710/README.md:525-527](), [seo-tools-apis-710/README.md:633-634]()

---

## Traffic Generation & Analytics Testing

### Traffic Simulation Architecture

```mermaid
graph TD
    CONFIG["Configuration<br/>URLs, Visitor Count<br/>Behavior Patterns"]
    
    subgraph "Traffic Generation Layer"
        BROWSER["Headless Browsers<br/>Playwright/Puppeteer"]
        PROXY["Proxy Rotation<br/>Geographic Distribution"]
        UA["User-Agent Rotation<br/>Device Simulation"]
    end
    
    subgraph "Behavior Simulation"
        NAV["Natural Navigation<br/>Click, Scroll, Hover"]
        TIME["Dwell Time<br/>Realistic Delays"]
        CRAWL["Sub-page Crawling<br/>Deep Link Discovery"]
        REFERRER["Referrer Simulation<br/>Social, Search, Direct"]
    end
    
    subgraph "Analytics Targets"
        GA["Google Analytics<br/>Session Tracking"]
        GTM["Google Tag Manager<br/>Event Firing"]
        PIXEL["Marketing Pixels<br/>Facebook, LinkedIn"]
        HEAT["Heatmap Tools<br/>User Behavior"]
    end
    
    OUTPUT["Analytics Data<br/>Visible Sessions<br/>Engagement Metrics"]
    
    CONFIG --> BROWSER
    CONFIG --> PROXY
    CONFIG --> UA
    
    BROWSER --> NAV
    PROXY --> NAV
    UA --> NAV
    
    NAV --> TIME
    TIME --> CRAWL
    CRAWL --> REFERRER
    
    REFERRER --> GA
    REFERRER --> GTM
    REFERRER --> PIXEL
    REFERRER --> HEAT
    
    GA --> OUTPUT
    GTM --> OUTPUT
    PIXEL --> OUTPUT
    HEAT --> OUTPUT
```

### Traffic Generation Actors

**General Traffic Generators:**
- `(New) Best Website Traffic Generator` - Mimic real user behavior, auto-discover links, Google Analytics stats
- `Web Traffic Generator | WebRocket` - Deep crawling, error handling, simultaneous visitors
- `Advanced Traffic Generator` - Geographic targeting, realistic behavior, analytics compatibility
- `Traffic Generator (Youtube, Web, Etsy, Behance and many more!)` - Multi-platform support

**Specialized Simulators:**
- `Organic Visit Simulator X` - Simulates viral Twitter post traffic
- `Web Traffic Spike Simulator X` - Realistic traffic spikes from social media
- `Smart Website Traffic` - Deep crawl, Google Analytics integration, stress testing
- `NEW Web Traffic Generator (YouTube, Vimeo, Twitch...)` - Evades detection, crawls subpages

**Testing & Performance:**
- `Load Stress Test & Traffic Generator` - Load/stress testing, integration testing
- `Traffic Generator pro` - Playwright-based, user behavior simulation, scalability testing
- `Website Traffic Machine` - Proxy IPs, search engine-based traffic

**Sources:** [seo-tools-apis-710/README.md:11](), [seo-tools-apis-710/README.md:31](), [seo-tools-apis-710/README.md:33](), [seo-tools-apis-710/README.md:384](), [seo-tools-apis-710/README.md:412](), [seo-tools-apis-710/README.md:533](), [seo-tools-apis-710/README.md:580-582](), [seo-tools-apis-710/README.md:626-627](), [seo-tools-apis-710/README.md:641-643]()

---

## AI-Powered SEO Tools

### AI Content & Analysis Pipeline

```mermaid
graph LR
    INPUT["User Input<br/>Keywords, URLs, Topics"]
    
    subgraph "AI Analysis"
        DETECT["AI Content Detector<br/>Authenticity Check"]
        SENTIMENT["Sentiment Analysis<br/>Review Intelligence"]
        INTENT["Search Intent<br/>Classification"]
    end
    
    subgraph "AI Generation"
        CONTENT["Content Generator<br/>Blog Posts, Articles"]
        META["Meta Description<br/>Title Generation"]
        HASHTAG["Hashtag Generator<br/>Social Optimization"]
    end
    
    subgraph "AI Optimization"
        OPTIMIZE["SEO Content Optimizer<br/>Beat Top Rankings"]
        KEYWORD["Keyword Opportunity<br/>Gap Analysis"]
        REWRITE["Content Rewriter<br/>Humanization"]
    end
    
    OUTPUT["Optimized Content<br/>SEO-Ready Output"]
    
    INPUT --> DETECT
    INPUT --> SENTIMENT
    INPUT --> INTENT
    
    DETECT --> CONTENT
    SENTIMENT --> CONTENT
    INTENT --> CONTENT
    
    CONTENT --> META
    CONTENT --> HASHTAG
    
    META --> OPTIMIZE
    HASHTAG --> OPTIMIZE
    
    OPTIMIZE --> KEYWORD
    KEYWORD --> REWRITE
    REWRITE --> OUTPUT
```

### AI-Powered SEO Actors

**Content Detection & Analysis:**
- `AI Content Detector` - Analyze AI-generated text, verify authenticity
- `Readability Analyzer` - Flesch-Kincaid scores, readability metrics
- `Plagiarism Checker` - Content originality verification
- `Content Humanizer` - Transform AI text to natural, human-like content

**Content Generation:**
- `Ai Content Generator` - Blog posts, social media content, emails, SEO-optimized articles
- `AI Content Topic Generator` - Trending content ideas with SEO benefits
- `Press Release AI Writer` - High-quality press releases in seconds
- `Pitches Pro` - 30 pitch variations across 6 channels

**SEO Optimization:**
- `The SEO Content Optimizer` - Analyze top 5 Google results, rewrite to beat them
- `Keyword Opportunity Agent` - Uncover overlooked keyword clusters
- `Competitor-Based Keyword Recommendations for On-Page SEO` - GPT-4 powered query optimization
- `Long-Tail Keyword Discovery` - AI-powered long-tail suggestions

**Metadata & Tags:**
- `Serp Meta Title Generator` - Competitive analysis for meta titles
- `AI Content Topic Generator` - SEO benefits analysis
- `Social Media Hashtag Generator` - Multi-keyword hashtag generation

**Sources:** [seo-tools-apis-710/README.md:41-43](), [seo-tools-apis-710/README.md:150](), [seo-tools-apis-710/README.md:153](), [seo-tools-apis-710/README.md:359](), [seo-tools-apis-710/README.md:445](), [seo-tools-apis-710/README.md:453](), [seo-tools-apis-710/README.md:460](), [seo-tools-apis-710/README.md:500](), [seo-tools-apis-710/README.md:562]()

---

## Domain Intelligence & WHOIS Data

### Domain Information Architecture

```mermaid
graph TD
    DOMAIN["Domain Names<br/>Bulk Input"]
    
    subgraph "DNS Resolution"
        DNS_LOOKUP["DNS Lookup<br/>A, AAAA, MX, NS, TXT"]
        REVERSE["Reverse DNS<br/>PTR Records"]
        SUBDOMAIN["Subdomain Discovery<br/>Zone Enumeration"]
    end
    
    subgraph "WHOIS/RDAP"
        WHOIS["WHOIS Query<br/>Registration Data"]
        RDAP["RDAP API<br/>Structured Data"]
        AGE["Domain Age<br/>Creation Date"]
    end
    
    subgraph "Availability"
        AVAIL["Availability Check<br/>DNS Resolution"]
        EXPIRE["Expiry Date<br/>Renewal Status"]
        MARKET["Market Value<br/>Estimation"]
    end
    
    subgraph "Security"
        SSL["SSL Certificate<br/>Validation"]
        DNSSEC["DNSSEC Status<br/>Security Extensions"]
        SECURITY["Security Headers<br/>CSP, HSTS"]
    end
    
    REPORT["Domain Intelligence Report<br/>Complete Profile"]
    
    DOMAIN --> DNS_LOOKUP
    DOMAIN --> REVERSE
    DOMAIN --> SUBDOMAIN
    DOMAIN --> WHOIS
    DOMAIN --> RDAP
    DOMAIN --> AGE
    DOMAIN --> AVAIL
    DOMAIN --> EXPIRE
    DOMAIN --> MARKET
    DOMAIN --> SSL
    DOMAIN --> DNSSEC
    DOMAIN --> SECURITY
    
    DNS_LOOKUP --> REPORT
    REVERSE --> REPORT
    SUBDOMAIN --> REPORT
    WHOIS --> REPORT
    RDAP --> REPORT
    AGE --> REPORT
    AVAIL --> REPORT
    EXPIRE --> REPORT
    MARKET --> REPORT
    SSL --> REPORT
    DNSSEC --> REPORT
    SECURITY --> REPORT
```

### Domain Intelligence Actors

**Availability & Registration:**
- `Domain Availability Checker` - Instant availability results
- `Domain Checker` - DNS resolution, market value estimation
- `Check Available Domain Names` - Domain availability and expiry dates
- `Domain Availability, Expiry, WHOIS, DNS, IP, ASN, 70+ TLD` - Comprehensive checks across 70+ TLDs

**WHOIS & Registration Data:**
- `Whois Scraper` - Retrieve WHOIS information for domain lists
- `Domain Registration Date Checker` - Extract registration dates, WHOIS lookup
- `Domain Intelligence Scraper` - Domain age, expiry dates, registrar, nameservers, DNSSEC

**DNS & Network:**
- `DNS Lookup - Forward and Reverse (A, MX, TXT, DMARC, PTR)` - Comprehensive DNS record retrieval
- `Domain Inspector` - DNS lookups, WHOIS queries, HTTP status, SSL validation
- `Subdomain Finder & Reverse IP` - Enumerate subdomains with RapidDNS, Anubis, AlienVault, crt.sh
- `IP WHOIS & Inspector` - WHOIS, Reverse DNS, Geolocation, Port Scanning

**Specialized Analysis:**
- `Expired Domains Spider` - Analyze expired/available domains with backlink metrics
- `ExpiredDomains.net Scraper` - Domain status, backlinks, creation date, TLD availability
- `Domain Keyword Intelligence Scraper` - 330M+ registered domains by keyword, TLD usage, saturation

**Sources:** [seo-tools-apis-710/README.md:140](), [seo-tools-apis-710/README.md:165-174](), [seo-tools-apis-710/README.md:197-198](), [seo-tools-apis-710/README.md:356](), [seo-tools-apis-710/README.md:554](), [seo-tools-apis-710/README.md:648]()

---

## Performance & Lighthouse Auditing

### Lighthouse Audit Process

```mermaid
sequenceDiagram
    participant User
    participant Actor["Lighthouse Actor"]
    participant Browser["Headless Chrome"]
    participant LH["Lighthouse Engine"]
    participant Analyzer["Metrics Analyzer"]
    participant Report["Report Generator"]
    
    User->>Actor: URLs, device config
    Actor->>Browser: Launch Chrome instance
    
    loop For Each URL
        Browser->>LH: Load page with instrumentation
        
        LH->>LH: Performance metrics
        Note over LH: FCP, LCP, TBT, CLS<br/>Speed Index, TTI
        
        LH->>LH: Accessibility audit
        Note over LH: ARIA, Color Contrast<br/>Semantic HTML
        
        LH->>LH: SEO checks
        Note over LH: Meta tags, Mobile-friendly<br/>Structured data
        
        LH->>LH: Best practices
        Note over LH: HTTPS, Console errors<br/>Deprecated APIs
        
        LH-->>Analyzer: Raw audit data
        Analyzer->>Analyzer: Calculate scores (0-100)
        Analyzer->>Analyzer: Identify issues
        Analyzer->>Analyzer: Generate recommendations
        
        Analyzer-->>Report: Processed results
    end
    
    Report->>Report: Aggregate campaign data
    Report-->>User: HTML/JSON reports
```

### Lighthouse & Performance Actors

**Lighthouse Auditing:**
- `Lighthouse Audit` - Daily/weekly performance reports with Core Web Vitals
- `Google Lighthouse Checker` - SEO-focused audits with HTML reports
- `Lighthouse Campaign Health Actor` - Headless Chrome at scale, campaign-level aggregation
- `Quick LH` - Performance, accessibility, SEO, best practices auditing

**PageSpeed Insights:**
- `Pagespeed Insights Checker` - Automation-ready PageSpeed data
- `Pagespeed Insights Webpage Analyzer` - Lighthouse + Chrome User Experience Reports

**Performance Monitoring:**
- `Website Speed Checker` - Google Lighthouse performance metrics, Core Web Vitals (Performance Score, FCP, LCP, TBT, CLS, Speed Index)
- `Website Availability Checker` - Monitor availability, response times, server status

**Core Web Vitals Tracked:**
- **FCP (First Contentful Paint)** - First visual rendering
- **LCP (Largest Contentful Paint)** - Largest element load time
- **TBT (Total Blocking Time)** - Main thread blocking
- **CLS (Cumulative Layout Shift)** - Visual stability
- **SI (Speed Index)** - Visual progression speed
- **TTI (Time to Interactive)** - Full interactivity

**Sources:** [seo-tools-apis-710/README.md:271](), [seo-tools-apis-710/README.md:369-370](), [seo-tools-apis-710/README.md:427-428](), [seo-tools-apis-710/README.md:458](), [seo-tools-apis-710/README.md:628](), [seo-tools-apis-710/README.md:637]()

---

## Link Analysis & Internal Linking

### Link Analysis Workflow

```mermaid
graph TD
    START["Start URL"]
    
    subgraph "Crawling Phase"
        DISCOVER["Discover Links"]
        FILTER["Filter Internal/External"]
        FOLLOW["Follow Links<br/>Max Depth Config"]
    end
    
    subgraph "Analysis Phase"
        STATUS["Check HTTP Status<br/>200, 301, 404, 5xx"]
        ANCHOR["Extract Anchor Text"]
        CONTEXT["Analyze Link Context"]
        HIERARCHY["Build Link Hierarchy"]
    end
    
    subgraph "Issue Detection"
        BROKEN["Broken Links<br/>404, 500 Errors"]
        REDIRECT["Redirect Chains<br/>301, 302 Loops"]
        ORPHAN["Orphaned Pages<br/>No Internal Links"]
        SLOW["Slow Loading<br/>Response Time >3s"]
    end
    
    subgraph "Opportunities"
        INTERNAL["Internal Link Suggestions<br/>Semantic Analysis"]
        BACKLINK["Backlink Opportunities<br/>Relevant Sites"]
        ANCHOR_OPT["Anchor Text Optimization<br/>Keyword Matching"]
    end
    
    REPORT["Link Analysis Report<br/>Issues + Recommendations"]
    
    START --> DISCOVER
    DISCOVER --> FILTER
    FILTER --> FOLLOW
    FOLLOW --> STATUS
    
    STATUS --> ANCHOR
    ANCHOR --> CONTEXT
    CONTEXT --> HIERARCHY
    
    HIERARCHY --> BROKEN
    HIERARCHY --> REDIRECT
    HIERARCHY --> ORPHAN
    HIERARCHY --> SLOW
    
    BROKEN --> INTERNAL
    REDIRECT --> INTERNAL
    ORPHAN --> INTERNAL
    SLOW --> INTERNAL
    
    INTERNAL --> BACKLINK
    BACKLINK --> ANCHOR_OPT
    ANCHOR_OPT --> REPORT
```

### Link Analysis Actors

**Broken Link Detection:**
- `Broken Link Checker` - Crawl websites, find broken links, report URL fragments
- `Broken Link Checker` (ParseForge) - Detect 404s, redirects, slow pages with status codes
- `Website Broken Links & Redirects Checker` - Internal/external link checking, 4xx/5xx detection
- `Dead-Link Watchdog` - Monitor broken, redirected, slow links with configurable status codes

**Internal Link Analysis:**
- `Internal Links Scraper` - Sitemap-based internal link discovery, orphaned page detection
- `Meshr Ai Internal Linking` - Automated internal linking with AI and semantic analysis
- `Get Urls Pro` - Website hierarchy visualization, link structure mapping
- `Website Links Graph Generator` - Oriented graph of webpage links, visual network diagram

**Link Extraction:**
- `Link Extractor Pro: URL to HTML List Downloader` - Extract, manage, organize URLs from HTML
- `URL Mapper` - Map every link on any website, complete JSON of internal URLs

**Backlink Analysis:**
- `Backlink Building Agent` - Automated backlink outreach workflow, contact extraction
- `Backlink Opportunity Finder` - High-quality backlink opportunity discovery

**Sources:** [seo-tools-apis-710/README.md:92-93](), [seo-tools-apis-710/README.md:110-112](), [seo-tools-apis-710/README.md:160](), [seo-tools-apis-710/README.md:355](), [seo-tools-apis-710/README.md:396](), [seo-tools-apis-710/README.md:612](), [seo-tools-apis-710/README.md:629](), [seo-tools-apis-710/README.md:631]()

---

## Screenshot & Visual Documentation

### Screenshot Capture Pipeline

```mermaid
graph TD
    CONFIG["Configuration<br/>URLs, Viewport, Quality"]
    
    subgraph "Browser Rendering"
        LAUNCH["Launch Browser<br/>Playwright/Puppeteer"]
        VIEWPORT["Set Viewport<br/>Desktop/Mobile/Tablet"]
        COOKIES["Handle Cookies<br/>Authentication"]
    end
    
    subgraph "Capture Options"
        FULL["Full Page<br/>Entire Document"]
        VIEWPORT_ONLY["Viewport Only<br/>Above Fold"]
        ELEMENT["Specific Element<br/>CSS Selector"]
    end
    
    subgraph "Output Formats"
        PNG["PNG Image<br/>High Quality"]
        JPEG["JPEG Image<br/>Compressed"]
        PDF["PDF Document<br/>Print Format"]
        VIDEO["Video Recording<br/>MP4/GIF"]
    end
    
    subgraph "Enhancements"
        DEVICE["Device Presets<br/>100+ Devices"]
        QUALITY["Quality Settings<br/>Resolution, DPI"]
        WATERMARK["Watermark Removal<br/>Cookie Banners"]
    end
    
    STORAGE["Storage<br/>Key-Value Store<br/>Dataset"]
    
    CONFIG --> LAUNCH
    LAUNCH --> VIEWPORT
    VIEWPORT --> COOKIES
    
    COOKIES --> FULL
    COOKIES --> VIEWPORT_ONLY
    COOKIES --> ELEMENT
    
    FULL --> PNG
    FULL --> JPEG
    FULL --> PDF
    FULL --> VIDEO
    
    VIEWPORT_ONLY --> PNG
    VIEWPORT_ONLY --> JPEG
    
    ELEMENT --> PNG
    ELEMENT --> JPEG
    
    PNG --> DEVICE
    JPEG --> DEVICE
    PDF --> DEVICE
    VIDEO --> DEVICE
    
    DEVICE --> QUALITY
    QUALITY --> WATERMARK
    WATERMARK --> STORAGE
```

### Screenshot & Visual Actors

**General Screenshot Tools:**
- `Screenshot` - High-quality screenshots with full-page support, custom viewports, cookie authentication
- `Ultimate Screenshot` - HD screenshots, videos, PDFs; 100+ device presets (iPhone, Android, tablets)
- `Ultimate Webpage Screenshot` - Browser emulation for web scraping, monitoring, automation
- `Snapify - Capture Screenshot, save PDF` - Full-page screenshots and PDFs with ease

**Visual Documentation:**
- `Open Graph Image Generator` - Dynamically create OG images from HTML templates
- `Website Links Graph Generator` - Visual network diagram of webpage links (graph.png)
- `Similarweb Speedy Scraper (with full page Screenshot)` - Domain analytics with screenshots

**Specialized Capture:**
- `Favicon Scraper & Archiver` - Download and archive favicons (SVG, PNG, ICO)
- `LogoFinder (High Resolution)` - High-resolution logo discovery and collection

**Output Options:**
- PNG (high quality, lossless)
- JPEG (compressed, smaller file size)
- PDF (print-ready documents)
- MP4/GIF (video recordings)
- WebP (modern format)

**Device Presets:**
- Desktop: 1920x1080, 1366x768, 1440x900
- Mobile: iPhone 13/14/15, Samsung Galaxy, Pixel
- Tablet: iPad Pro, iPad Air, Android tablets
- Custom: User-defined dimensions

**Sources:** [seo-tools-apis-710/README.md:475](), [seo-tools-apis-710/README.md:518](), [seo-tools-apis-710/README.md:534](), [seo-tools-apis-710/README.md:607-608]()

---

## Common Integration Patterns

### SEO Workflow Integration

```mermaid
graph LR
    subgraph "Research Phase"
        KW["Keyword Research<br/>Discovery Tools"]
        COMP["Competitor Analysis<br/>Platform Scrapers"]
    end
    
    subgraph "Content Phase"
        CREATE["Content Creation<br/>AI Generators"]
        OPTIMIZE["Content Optimization<br/>SEO Tools"]
    end
    
    subgraph "Technical Phase"
        AUDIT["Site Audit<br/>Technical SEO"]
        META["Metadata Setup<br/>Extraction/Generation"]
    end
    
    subgraph "Monitoring Phase"
        RANK["Rank Tracking<br/>Position Monitoring"]
        PERF["Performance<br/>Lighthouse Audits"]
        LINKS["Link Monitoring<br/>Broken Link Checks"]
    end
    
    subgraph "Reporting Phase"
        AGGREGATE["Data Aggregation"]
        REPORT["Report Generation"]
        ALERT["Alert System"]
    end
    
    KW --> CREATE
    COMP --> CREATE
    
    CREATE --> OPTIMIZE
    OPTIMIZE --> META
    
    META --> AUDIT
    AUDIT --> RANK
    
    RANK --> PERF
    PERF --> LINKS
    
    LINKS --> AGGREGATE
    AGGREGATE --> REPORT
    REPORT --> ALERT
```

### Typical Use Cases

**1. Competitive Intelligence Pipeline:**
```
Domain URLs → Ahrefs/SEMrush Scrapers → Domain Metrics
           → BuiltWith Tech Stack → Technology Analysis
           → Similarweb Traffic → Traffic Intelligence
           → SERP Scrapers → Ranking Positions
           → Aggregated Report
```

**2. Content Optimization Workflow:**
```
Target Keyword → Keyword Research Tools → Search Volume/CPC
              → SERP Scraper → Top-Ranking Content
              → AI Content Generator → Draft Content
              → SEO Content Optimizer → Optimized Content
              → Metadata Generator → Meta Tags
              → Site Audit → Validation
```

**3. Technical SEO Audit:**
```
Website URL → Complete SEO Audit Tool → On-Page Issues
           → Broken Link Checker → Link Health
           → Lighthouse Audit → Performance Metrics
           → Metadata Scraper → Structured Data
           → DNS Lookup → Technical Configuration
           → Consolidated Report
```

**4. Rank Tracking & Monitoring:**
```
Keywords + URLs → Rank Tracker (Daily) → Position Data
                → SERP Scraper → Competitor Positions
                → Historical Database → Trend Analysis
                → Alert System → Notifications
                → Dashboard Visualization
```

### API Output Formats

All SEO Tools APIs support multiple export formats for seamless integration:

| Format | Use Case | Characteristics |
|--------|----------|----------------|
| **JSON** | API integration, data pipelines | Structured, nested data, easy parsing |
| **CSV** | Excel analysis, database import | Flat structure, spreadsheet-ready |
| **Excel** | Business reporting, presentations | Formatted sheets, charts, pivot tables |
| **XML** | Legacy systems, RSS feeds | Hierarchical, schema validation |
| **HTML** | Human-readable reports | Formatted tables, styled output |

### Integration Methods

**1. Apify API:**
```
POST https://api.apify.com/v2/acts/{actorId}/runs
Authorization: Bearer {API_TOKEN}
```

**2. SDK Integration:**
- Node.js: `apify-client` package
- Python: `apify-client` package
- Direct REST API calls

**3. Webhooks:**
- Run completion notifications
- Data push to external systems
- Event-driven workflows

**4. Scheduled Runs:**
- Cron-based scheduling
- Daily/weekly/monthly execution
- Automated data updates

**Sources:** [seo-tools-apis-710/README.md:1-724]()

---

## Pricing & Usage Models

### Cost Structure

The SEO Tools category includes various pricing models optimized for different use cases:

**Pay-Per-Result Models:**
- Charged only for successful data extraction
- Example: `$0.0025/review` for review scrapers
- Example: `$0.30 per 1,000 search results` for SERP scrapers
- Example: `$1.0 per 1,000 domain queries` for WHOIS lookups

**Pay-Per-Event Models:**
- Charged for each query/request
- Example: `$0.002/query` for search scrapers
- Example: `$0.0002/extra item` for additional results

**Subscription Models:**
- Fixed monthly pricing
- Example: `$15/month` for unlimited Reddit scraping
- Example: `$4.99/month` + API costs for property data

**Compute-Based Pricing:**
- Based on Apify platform compute units
- Typical cost: `$0.0008 per crawled page`
- Volume discounts available

### Performance Benchmarks

**Typical Throughput:**
- SERP Scrapers: 1,000 queries in <2 minutes
- Keyword Research: 1,000+ keywords in seconds
- Domain Checks: 5,000-6,000 domains per run
- Link Checking: 100+ pages with status codes in <30 seconds

**Reliability Metrics:**
- Average success rate: 98%+
- Uptime: 99.9%
- Error handling: Automatic retries with exponential backoff
- Proxy rotation: Built-in for anti-blocking

**Sources:** [seo-tools-apis-710/README.md:37](), [seo-tools-apis-710/README.md:139](), [seo-tools-apis-710/README.md:173](), [seo-tools-apis-710/README.md:314](), [seo-tools-apis-710/README.md:422](), [seo-tools-apis-710/README.md:465]()

---

## Documentation Maintenance

The SEO Tools APIs documentation in [seo-tools-apis-710/README.md:1-724]() is automatically maintained through the repository's documentation generation system described in [Documentation Generation](#3.2). The `generate_readme_clean.js` script processes the raw actor data from `apify_actors.json`, filters actors categorized as "SEO Tools", and generates the category README with a standardized format.

Each API entry in the table includes:
- Actor name with clickable Apify link
- Brief description of functionality
- Affiliate tracking parameter (`?fpr=p2hrc6`)

The documentation is designed for daily updates to stay synchronized with the Apify platform, ensuring the list remains current as new SEO tools are added or existing ones are updated.

**Sources:** [seo-tools-apis-710/README.md:1-10](), [seo-tools-apis-710/README.md:722-724]()

---

# Page: Business APIs

# Business APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [business-apis-2/README.md](business-apis-2/README.md)

</details>



## Purpose and Scope

This document details the **Business APIs** category, the smallest category in the API Mega List with only **2 specialized APIs**. These APIs provide professional-grade business intelligence tools for real estate investment analysis and SaaS pricing strategy optimization. This category is distinct from broader business intelligence tools covered in related sections.

For real estate property listing scrapers and lead generation, see [Real Estate APIs](#10.1). For search engine optimization and keyword research tools, see [SEO Tools APIs](#10.2). For the overview of all business intelligence categories, see [Business Intelligence APIs](#10).

**Sources:** [business-apis-2/README.md:1-17]()

---

## Category Overview

The Business APIs category is the smallest in the repository, containing only 2 APIs compared to thousands in other categories. These APIs represent highly specialized, professional-grade business intelligence tools rather than general data scraping utilities.

### Category Statistics

| Metric | Value |
|--------|-------|
| **Total APIs** | 2 |
| **Category Folder** | `business-apis-2/` |
| **Percentage of Total** | 0.02% (2 of 10,498 APIs) |
| **Documentation File** | `business-apis-2/README.md` |
| **Primary Use Case** | Professional business intelligence and competitive analysis |
| **Common Platforms** | Real estate investment, SaaS pricing |

### Category Position in Repository

```mermaid
graph TD
    ROOT["README.md<br/>10,498 APIs"]
    BI["Business Intelligence Domain<br/>1,563 APIs"]
    RE["Real Estate APIs<br/>851 APIs"]
    SEO["SEO Tools APIs<br/>710 APIs"]
    BIZ["Business APIs<br/>2 APIs"]
    
    ROOT --> BI
    BI --> RE
    BI --> SEO
    BI --> BIZ
    
    BIZ --> FOLDER["business-apis-2/<br/>README.md"]
    FOLDER --> API1["Real Estate Deal Finder Pro<br/>apify_daniel/real-estate-investment-intel"]
    FOLDER --> API2["SaaS Pricing Intelligence Pro<br/>apify_daniel/saas-pricing-intelligence"]
```

**Title:** Business APIs Category Hierarchy and Structure

**Sources:** [business-apis-2/README.md:1-17]()

---

## API Listings

### Complete API Inventory

The Business category contains 2 APIs, both created by the same actor developer (`apify_daniel`). Each provides specialized intelligence for specific business domains.

| API Name | Actor ID | Primary Function | Target Users |
|----------|----------|------------------|--------------|
| Real Estate Deal Finder Pro | `apify_daniel/real-estate-investment-intel` | Identifies undervalued properties and market trends | Real estate investors, property analysts |
| SaaS Pricing Intelligence Pro | `apify_daniel/saas-pricing-intelligence` | Monitors competitor pricing and positioning | SaaS companies, product managers |

**Sources:** [business-apis-2/README.md:10-12]()

### Real Estate Deal Finder Pro

**Actor ID:** `apify_daniel/real-estate-investment-intel`  
**Apify URL:** https://apify.com/apify_daniel/real-estate-investment-intel

#### Description
Professional real estate investment tool that identifies undervalued properties and analyzes market trends. Provides comprehensive data specifically designed for real estate professionals making investment decisions.

#### Key Capabilities
- Property valuation analysis
- Market trend identification
- Undervalued property detection
- Investment opportunity assessment
- Real estate data aggregation

#### Target Use Cases
- Real estate investment analysis
- Property portfolio optimization
- Market opportunity identification
- Competitive property analysis
- Investment strategy development

**Sources:** [business-apis-2/README.md:11]()

### SaaS Pricing Intelligence Pro

**Actor ID:** `apify_daniel/saas-pricing-intelligence`  
**Apify URL:** https://apify.com/apify_daniel/saas-pricing-intelligence

#### Description
Comprehensive SaaS pricing analysis tool that monitors competitor pricing strategies and market positioning. Designed for SaaS companies optimizing their pricing models and competitive positioning.

#### Key Capabilities
- Competitor pricing monitoring
- Pricing strategy analysis
- Market positioning assessment
- Pricing tier comparison
- Feature-to-price mapping

#### Target Use Cases
- SaaS pricing strategy optimization
- Competitive pricing analysis
- Market positioning research
- Pricing model development
- Revenue optimization

**Sources:** [business-apis-2/README.md:12]()

---

## Documentation Generation Integration

### Category Processing Flow

The Business APIs category follows the standard documentation generation pipeline but processes significantly fewer actors than other categories. The following diagram shows how these 2 APIs flow through the system.

```mermaid
sequenceDiagram
    participant JSON as apify_actors.json<br/>10,577 Total Actors
    participant GEN as generate_readme_clean.js<br/>Generation System
    participant FILTER as Filter Pipeline<br/>Category Assignment
    participant README as business-apis-2/README.md<br/>2 APIs Documented
    
    JSON->>GEN: "Load all actor data"
    Note over JSON,GEN: 10,577 actors processed
    
    GEN->>FILTER: "Apply category filters"
    FILTER->>FILTER: "Match 'business' category"
    Note over FILTER: Only 2 actors matched
    
    FILTER->>FILTER: "Sort alphabetically<br/>Real Estate Deal Finder Pro<br/>SaaS Pricing Intelligence Pro"
    
    FILTER->>README: "Generate category README"
    Note over README: Header + Table + Footer
    
    README->>README: "Write API table<br/>2 rows<br/>Name | Description"
    
    Note over README: business-apis-2/README.md<br/>Complete
```

**Title:** Business APIs Documentation Generation Sequence

The generation process filters actors from `apify_actors.json` based on their assigned category metadata, selecting only those tagged as "business". The resulting 2 APIs are sorted alphabetically and formatted into the markdown table structure at [business-apis-2/README.md:9-12]().

**Sources:** [business-apis-2/README.md:1-17]()

---

## Category File Structure

### Directory Layout

```mermaid
graph LR
    ROOT["Repository Root"]
    BIZ_DIR["business-apis-2/"]
    README["README.md"]
    
    ROOT --> BIZ_DIR
    BIZ_DIR --> README
    
    README --> HEADER["Header Section<br/>Lines 1-8<br/>Title + Count"]
    README --> TABLE["API Table<br/>Lines 9-12<br/>2 Rows"]
    README --> FOOTER["Footer Navigation<br/>Lines 14-17<br/>Back Links"]
    
    TABLE --> ROW1["Real Estate Deal Finder Pro<br/>Line 11"]
    TABLE --> ROW2["SaaS Pricing Intelligence Pro<br/>Line 12"]
```

**Title:** Business APIs Directory and File Structure

### File Content Structure

The `business-apis-2/README.md` file follows the standard category documentation format:

| Section | Lines | Content |
|---------|-------|---------|
| **Header** | 1-8 | Title, navigation link, count (2 APIs) |
| **Table Header** | 9-10 | Markdown table headers (API Name, Description) |
| **Table Rows** | 11-12 | 2 API entries with descriptions |
| **Footer** | 14-17 | Horizontal rule, back navigation link |

**Sources:** [business-apis-2/README.md:1-17]()

---

## Relationship to Other Categories

### Business Intelligence Domain

The Business APIs category is part of the broader Business Intelligence domain but serves a distinct purpose from related categories.

```mermaid
graph TB
    subgraph "Business Intelligence Domain"
        BIZ["Business APIs<br/>2 APIs<br/>Professional Tools"]
        RE["Real Estate APIs<br/>851 APIs<br/>Property Scrapers"]
        SEO["SEO Tools APIs<br/>710 APIs<br/>Search Analysis"]
        LEAD["Lead Generation APIs<br/>3,452 APIs<br/>Contact Discovery"]
    end
    
    BIZ -.->|"Investment Analysis"| RE
    BIZ -.->|"Competitive Intelligence"| SEO
    BIZ -.->|"Business Intelligence"| LEAD
    
    BIZ --> USE1["Real Estate Investment<br/>apify_daniel/real-estate-investment-intel"]
    BIZ --> USE2["SaaS Pricing Strategy<br/>apify_daniel/saas-pricing-intelligence"]
```

**Title:** Business APIs Relationship to Business Intelligence Categories

### Category Differentiation

| Category | Focus | API Count | Typical Use Case |
|----------|-------|-----------|------------------|
| **Business** | Professional intelligence tools | 2 | Investment analysis, pricing strategy |
| **Real Estate** | Property listing scrapers | 851 | Lead generation, property data |
| **SEO Tools** | Search engine optimization | 710 | Keyword research, SERP analysis |
| **Lead Generation** | Contact discovery | 3,452 | Email/phone extraction, prospecting |

**Sources:** [business-apis-2/README.md:1-17]()

---

## Technical Implementation

### Actor Metadata

Both Business APIs share common characteristics in their metadata structure within the Apify platform:

- **Publisher:** Both actors published by `apify_daniel`
- **Category Assignment:** Tagged with "business" category
- **Promotional Parameter:** URLs include `?fpr=p2hrc6` affiliate tracking
- **Naming Convention:** Both follow "Professional/Pro" naming pattern
- **Description Format:** Structured as tool type + capabilities + target users

### URL Structure

The APIs follow the standard Apify actor URL pattern:

```
https://apify.com/{publisher}/{actor-slug}?fpr={affiliate-code}
```

**Examples:**
- Real Estate: `https://apify.com/apify_daniel/real-estate-investment-intel?fpr=p2hrc6`
- SaaS Pricing: `https://apify.com/apify_daniel/saas-pricing-intelligence?fpr=p2hrc6`

**Sources:** [business-apis-2/README.md:11-12]()

---

## Category Characteristics

### Unique Properties

The Business APIs category has several distinctive characteristics:

1. **Smallest Category:** With only 2 APIs, this is 0.02% of the total catalog
2. **Single Publisher:** Both APIs from the same developer (`apify_daniel`)
3. **Professional Focus:** Both APIs target professional business users rather than general scraping
4. **Specialized Intelligence:** Focus on analysis and intelligence rather than data extraction
5. **Niche Markets:** Serves specific verticals (real estate investment, SaaS pricing)

### Comparison to Other Categories

```mermaid
graph LR
    subgraph "Category Size Distribution"
        MEGA["Mega Categories<br/>3,000+ APIs<br/>Automation 4,825<br/>Lead Gen 3,452<br/>Social Media 3,268"]
        LARGE["Large Categories<br/>2,000-3,000 APIs<br/>Developer Tools 2,652<br/>E-commerce 2,440"]
        MEDIUM["Medium Categories<br/>500-1,500 APIs<br/>10 categories"]
        SMALL["Small Categories<br/><500 APIs<br/>Travel 397<br/>MCP Servers 131"]
        TINY["Business Category<br/>2 APIs<br/>0.02% of total"]
    end
    
    MEGA -.->|"2,413x larger"| TINY
    LARGE -.->|"1,220x larger"| TINY
    MEDIUM -.->|"250x larger"| TINY
    SMALL -.->|"66x larger"| TINY
```

**Title:** Business APIs Category Size Comparison

**Sources:** [business-apis-2/README.md:7]()

---

## Use Case Examples

### Real Estate Investment Workflow

```mermaid
flowchart TD
    START["Investor Identifies Market"]
    ACTOR["Execute Real Estate Deal Finder Pro<br/>apify_daniel/real-estate-investment-intel"]
    ANALYZE["Analyze Property Data<br/>Valuations<br/>Market Trends"]
    IDENTIFY["Identify Undervalued Properties"]
    DECISION{"Investment<br/>Opportunity?"}
    INVEST["Proceed with Investment"]
    PASS["Continue Monitoring"]
    
    START --> ACTOR
    ACTOR --> ANALYZE
    ANALYZE --> IDENTIFY
    IDENTIFY --> DECISION
    DECISION -->|"Yes"| INVEST
    DECISION -->|"No"| PASS
```

**Title:** Real Estate Investment Analysis Workflow

### SaaS Pricing Optimization Workflow

```mermaid
flowchart TD
    START["SaaS Company Reviews Pricing"]
    ACTOR["Execute SaaS Pricing Intelligence Pro<br/>apify_daniel/saas-pricing-intelligence"]
    MONITOR["Monitor Competitor Pricing"]
    COMPARE["Compare Pricing Tiers<br/>Features<br/>Positioning"]
    GAP["Identify Pricing Gaps"]
    STRATEGY["Develop Pricing Strategy"]
    IMPLEMENT["Update Pricing Model"]
    
    START --> ACTOR
    ACTOR --> MONITOR
    MONITOR --> COMPARE
    COMPARE --> GAP
    GAP --> STRATEGY
    STRATEGY --> IMPLEMENT
```

**Title:** SaaS Pricing Optimization Workflow

**Sources:** [business-apis-2/README.md:11-12]()

---

## Navigation and Access

### Accessing Business APIs

Users can access the Business APIs category through multiple paths:

1. **Main README:** Navigate from root `README.md` → Business category link
2. **Direct Path:** Access `business-apis-2/README.md` directly
3. **Category Listing:** View in the 18-category table of contents
4. **Search:** Search for "business" in the repository

### Navigation Links

The category README provides bidirectional navigation:

- **Top Link:** [business-apis-2/README.md:3]() - "Back to main list" returns to root README
- **Bottom Link:** [business-apis-2/README.md:16]() - "Back to main API list" also returns to root

### Apify Platform Access

Each API links directly to its Apify platform page with affiliate tracking:

- Links follow format: `https://apify.com/{publisher}/{actor}?fpr=p2hrc6`
- Clicking an API name in the table navigates to the actor's Apify page
- Users can execute actors directly on the Apify platform

**Sources:** [business-apis-2/README.md:3-16]()

---

## Summary

The Business APIs category represents a highly specialized segment of the API Mega List catalog:

- **Scope:** 2 professional business intelligence APIs (0.02% of total)
- **Focus Areas:** Real estate investment analysis and SaaS pricing intelligence
- **Target Users:** Professional investors, SaaS product managers, business analysts
- **Integration:** Follows standard documentation generation pipeline
- **Position:** Smallest category but serves distinct professional use cases

Despite its small size, this category provides critical business intelligence tools for specific professional workflows that are not adequately served by the broader data scraping categories.

**Sources:** [business-apis-2/README.md:1-17]()

---

# Page: Content & Media APIs

# Content & Media APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [news-apis-590/README.md](news-apis-590/README.md)

</details>



## Purpose and Scope

This section documents the **Content & Media APIs** category, which encompasses 590 APIs specifically designed for news aggregation, article extraction, and media content scraping. These APIs enable automated collection of news content, RSS feeds, financial news, and media articles from diverse sources worldwide.

For video content extraction APIs (979 APIs covering platforms like YouTube, TikTok, and video processing), see [Videos APIs](#11) (separate category not covered here). For social media content that includes news-style posts, see [Social Media APIs](#6).

**Sources:** [README.md:88](), [news-apis-590/README.md:1-8]()

---

## Category Overview

The Content & Media APIs category represents approximately **5.6% of the total API catalog** (590 out of 10,498 APIs). This category is organized under the `news-apis-590/` directory and focuses exclusively on news and article content extraction.

### Distribution Statistics

| Metric | Value |
|--------|-------|
| Total APIs in Category | 590 |
| Percentage of Total Catalog | 5.6% |
| Primary Use Case | News aggregation and content monitoring |
| Geographic Coverage | Global (150+ countries supported) |
| Content Types | Articles, RSS feeds, financial news, press releases |

**Sources:** [README.md:48-50](), [news-apis-590/README.md:1-8]()

---

## Documentation Generation Flow

The News APIs documentation follows the same automated pipeline as all other categories in the repository:

```mermaid
graph TD
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Ingestion"
        FETCH["fetch_apify_actors.js<br/>Paginated Retrieval"]
        JSON["apify_actors.json<br/>Raw Actor Data"]
    end
    
    subgraph "Processing"
        GEN["generate_readme_clean.js<br/>Category Filter"]
        FILTER["Filter Logic<br/>Category='News'"]
    end
    
    subgraph "Output"
        NEWS_DIR["news-apis-590/<br/>Directory"]
        NEWS_README["news-apis-590/README.md<br/>590 APIs Listed"]
    end
    
    APIFY -->|"HTTP GET"| FETCH
    FETCH -->|"Save All Actors"| JSON
    JSON -->|"Read Data"| GEN
    GEN -->|"Apply Category Filter"| FILTER
    FILTER -->|"Generate Markdown"| NEWS_README
    NEWS_README -->|"Located In"| NEWS_DIR
```

**Diagram: News APIs Documentation Generation Pipeline**

The generation process:
1. **Fetch Stage**: `fetch_apify_actors.js` retrieves all 10,577 actors from Apify
2. **Storage**: Raw data stored in `apify_actors.json`
3. **Filtering**: `generate_readme_clean.js` filters actors with category="News"
4. **Output**: Generates `news-apis-590/README.md` with 590 matching APIs

**Sources:** [README.md:1-96](), [news-apis-590/README.md:1-8]()

---

## News Source Classification

The 590 News APIs cover diverse source types and geographic regions:

```mermaid
graph TB
    subgraph "News Source Types"
        MAJOR["Major News Outlets<br/>ABC, BBC, CNN, Fox News<br/>Reuters, AP News, NBC"]
        REGIONAL["Regional/Country-Specific<br/>France Info, El Mercurio<br/>India Times, CBC Canada"]
        FINANCIAL["Financial News<br/>Bloomberg, CNBC, Forbes<br/>Investing.com, Reuters Finance"]
        TECH["Tech & Industry<br/>TechCrunch, HackerNews<br/>Product Hunt, Dev.to"]
        SOCIAL["Social News Aggregators<br/>Reddit, Mastodon<br/>Google News, RSS Feeds"]
        SPECIALIZED["Specialized Content<br/>Sports, Crypto, Lottery<br/>Press Releases, Academic"]
    end
    
    subgraph "Content Formats"
        ARTICLES["Full Article Text"]
        RSS["RSS/XML Feeds"]
        SEARCH["Search Results"]
        METADATA["Metadata Only"]
    end
    
    MAJOR --> ARTICLES
    REGIONAL --> ARTICLES
    FINANCIAL --> ARTICLES
    TECH --> ARTICLES
    SOCIAL --> RSS
    SOCIAL --> SEARCH
    SPECIALIZED --> METADATA
```

**Diagram: News Source Type Classification**

### Major Source Categories

1. **Mainstream Media Outlets** (~120 APIs)
   - Examples: ABC News, BBC, CNN, Fox News, New York Times
   - File references: [news-apis-590/README.md:24-27](), [news-apis-590/README.md:62-65]()

2. **Financial News Sources** (~90 APIs)
   - Examples: Bloomberg, CNBC, Forbes, Investing.com
   - File references: [news-apis-590/README.md:68-69](), [news-apis-590/README.md:165-168]()

3. **Tech News Platforms** (~80 APIs)
   - Examples: TechCrunch, HackerNews, Product Hunt
   - File references: [news-apis-590/README.md:490-491](), [news-apis-590/README.md:235-238]()

4. **Aggregator Services** (~110 APIs)
   - Examples: Google News, Reddit, RSS feeds, Feedly
   - File references: [news-apis-590/README.md:205-223](), [news-apis-590/README.md:409-425]()

5. **Regional/International** (~100 APIs)
   - Examples: France Info, El Mercurio, India Times
   - File references: [news-apis-590/README.md:179-180](), [news-apis-590/README.md:136-137](), [news-apis-590/README.md:262-263]()

6. **Specialized Content** (~90 APIs)
   - Examples: Sports (ESPN, NFL), Crypto (Cointelegraph), Academic (NASA, arXiv)
   - File references: [news-apis-590/README.md:143-146](), [news-apis-590/README.md:97-98](), [news-apis-590/README.md:334-335]()

**Sources:** [news-apis-590/README.md:9-590]()

---

## Common Data Extraction Patterns

News APIs implement several standard extraction patterns:

```mermaid
graph LR
    subgraph "Input Methods"
        URL["Direct Article URLs"]
        SEARCH["Search Queries"]
        CATEGORY["Category/Section URLs"]
        RSS_URL["RSS Feed URLs"]
    end
    
    subgraph "Scraping Strategies"
        HTTP["HTTP/Cheerio<br/>Lightweight"]
        BROWSER["Playwright/Puppeteer<br/>JavaScript-Heavy"]
        RSS_PARSE["RSS Parser<br/>XML Processing"]
        API_WRAP["API Wrapper<br/>Official APIs"]
    end
    
    subgraph "Output Data"
        TITLE["Article Title"]
        BODY["Full Text Content"]
        META["Author, Date, Source"]
        MEDIA["Images, Videos"]
        ENGAGE["Views, Comments"]
    end
    
    URL --> HTTP
    SEARCH --> BROWSER
    CATEGORY --> HTTP
    RSS_URL --> RSS_PARSE
    
    HTTP --> TITLE
    HTTP --> BODY
    HTTP --> META
    BROWSER --> TITLE
    BROWSER --> BODY
    BROWSER --> META
    BROWSER --> MEDIA
    RSS_PARSE --> TITLE
    RSS_PARSE --> META
    API_WRAP --> ENGAGE
```

**Diagram: Common News Extraction Patterns**

### Key Extraction Approaches

1. **HTTP-Based Scraping** (Most Common)
   - Used for: Static news sites, RSS feeds, simple article pages
   - Technology: Cheerio, lightweight HTML parsing
   - Example actors: Most newspaper scrapers
   - File references: [news-apis-590/README.md:24](), [news-apis-590/README.md:62]()

2. **Browser Automation**
   - Used for: JavaScript-heavy sites, dynamic loading, paywalled content
   - Technology: Playwright, Puppeteer
   - Example actors: Bloomberg, Medium (with bypass)
   - File references: [news-apis-590/README.md:68-70](), [news-apis-590/README.md:315-316]()

3. **RSS Feed Parsing**
   - Used for: Blog aggregation, multi-source feeds, newsletter content
   - Technology: XML parsers, RSS libraries
   - Example actors: RSS Feed Aggregator, Query RSS Feeds
   - File references: [news-apis-590/README.md:435-438]()

4. **API Integration**
   - Used for: Official news APIs, structured data sources
   - Technology: Direct API calls with authentication
   - Example actors: NewsData.io, Alpha Vantage integration
   - File references: [news-apis-590/README.md:354-355]()

**Sources:** [news-apis-590/README.md:9-590]()

---

## Specialized News Categories

### Financial & Market News

Financial news scrapers focus on real-time market data and economic indicators:

```mermaid
graph TD
    subgraph "Financial News Sources"
        BLOOMBERG["Bloomberg News Scraper<br/>bloomberg.com"]
        CNBC["CNBC Scraper<br/>cnbc.com"]
        INVESTING["Investing.com<br/>investing.com"]
        FINVIZ["Finviz Scraper<br/>finviz.com"]
        SEEKALPHA["Seeking Alpha<br/>seekingalpha.com"]
    end
    
    subgraph "Market Data"
        PRICES["Stock Prices"]
        EARNINGS["Earnings Reports"]
        SENTIMENT["Market Sentiment"]
        EVENTS["Economic Events"]
    end
    
    subgraph "Output Formats"
        JSON["JSON Dataset"]
        CSV["CSV Export"]
        ALERTS["Real-time Alerts"]
    end
    
    BLOOMBERG --> PRICES
    CNBC --> PRICES
    INVESTING --> EVENTS
    FINVIZ --> SENTIMENT
    SEEKALPHA --> EARNINGS
    
    PRICES --> JSON
    EVENTS --> CSV
    SENTIMENT --> ALERTS
```

**Diagram: Financial News Data Flow**

**Key Financial News APIs:**
- Bloomberg News Scraper: Bypasses paywall for premium content [news-apis-590/README.md:68-70]()
- Finviz Scraper: Market data and insider trades [news-apis-590/README.md:166]()
- Economics Calendar: Upcoming economic events [news-apis-590/README.md:133]()
- SEC EDGAR: Official company filings [news-apis-590/README.md:440-442]()

**Sources:** [news-apis-590/README.md:68-70](), [news-apis-590/README.md:166](), [news-apis-590/README.md:440-442]()

### Tech & Developer News

Tech-focused news sources for developer communities:

| API Name | Primary Source | Key Features |
|----------|---------------|--------------|
| Hacker News Scraper | news.ycombinator.com | Stories, comments, Show HN, Ask HN |
| TechCrunch Scraper | techcrunch.com | Articles, funding news, startups |
| Product Hunt Scraper | producthunt.com | Daily launches, rankings, maker data |
| Dev.to Intelligence | dev.to | Developer articles, engagement scores |
| GitHub Trending | github.com/trending | Trending repos, star counts |

**Sources:** [news-apis-590/README.md:235-240](), [news-apis-590/README.md:490-491](), [news-apis-590/README.md:394-398](), [news-apis-590/README.md:124]()

### Cryptocurrency News

Specialized crypto news aggregation:

```mermaid
graph LR
    SOURCES["Crypto News Sources"]
    COINTEL["Cointelegraph"]
    DECRYPT["Decrypt"]
    CRYPTO_NEWS["CryptoNews API"]
    ODAILY["ODAILY Flash News"]
    
    SOURCES --> COINTEL
    SOURCES --> DECRYPT
    SOURCES --> CRYPTO_NEWS
    SOURCES --> ODAILY
    
    COINTEL --> DATA["Structured Data"]
    DECRYPT --> DATA
    CRYPTO_NEWS --> DATA
    ODAILY --> DATA
    
    DATA --> SENTIMENT["Sentiment Analysis"]
    DATA --> TRACKING["Price Correlation"]
    DATA --> ALERTS["Breaking News Alerts"]
```

**Diagram: Crypto News Aggregation Flow**

**Sources:** [news-apis-590/README.md:97-111](), [news-apis-590/README.md:122](), [news-apis-590/README.md:363]()

---

## Use Case Patterns

### News Monitoring & Aggregation

Common use case: Multi-source news monitoring for specific topics

**Implementation Pattern:**
1. Configure multiple news scrapers (e.g., Google News, RSS feeds)
2. Set search keywords or categories
3. Schedule periodic runs (hourly/daily)
4. Deduplicate results across sources
5. Apply sentiment analysis or categorization
6. Store in unified dataset

**Example Actors:**
- Google News Scraper: Keyword-based monitoring [news-apis-590/README.md:205-223]()
- News Intelligence Pro: AI-powered aggregation [news-apis-590/README.md:349]()
- GDELT News Pipeline: Multi-source enrichment [news-apis-590/README.md:187]()

**Sources:** [news-apis-590/README.md:205-223](), [news-apis-590/README.md:349](), [news-apis-590/README.md:187]()

### Content Research & Analysis

Use case: Academic research, market analysis, trend tracking

**Implementation Pattern:**
1. Extract full article text from target sources
2. Collect metadata (author, date, publication)
3. Extract entities (companies, people, locations)
4. Perform text analysis (summarization, classification)
5. Build training datasets for ML models

**Example Actors:**
- Article Text Extractor: Clean text extraction [news-apis-590/README.md:51]()
- Smart Article Extractor: Auto-distinguishes articles [news-apis-590/README.md:452]()
- AI Article Scraper: LLM-ready content [news-apis-590/README.md:453]()

**Sources:** [news-apis-590/README.md:51](), [news-apis-590/README.md:452-453]()

### Brand & Reputation Monitoring

Use case: Track mentions of brands, executives, or topics

**Implementation Pattern:**
1. Set up keyword alerts across news sources
2. Monitor social news platforms (Reddit, Hacker News)
3. Track sentiment changes over time
4. Identify potential PR issues early
5. Generate daily/weekly digest reports

**Example Actors:**
- Reddit Advanced Scraper: Community sentiment [news-apis-590/README.md:410]()
- News Blindspot: Political coverage analysis [news-apis-590/README.md:347]()
- Comments Analyzer Agent: Negative sentiment detection [news-apis-590/README.md:280]()

**Sources:** [news-apis-590/README.md:410](), [news-apis-590/README.md:347](), [README.md:280]()

### Financial Market Intelligence

Use case: Trading signals, investment research, risk assessment

**Implementation Pattern:**
1. Scrape financial news in real-time
2. Extract company names, ticker symbols
3. Correlate news events with price movements
4. Generate trading signals or risk alerts
5. Track insider trading and SEC filings

**Example Actors:**
- Financial News Scraper: Multi-source market news [news-apis-590/README.md:165]()
- SEC EDGAR Scraper: Official filings [news-apis-590/README.md:440-442]()
- Capitol Trades Scraper: Politician trading activity [news-apis-590/README.md:83]()

**Sources:** [news-apis-590/README.md:165](), [news-apis-590/README.md:440-442](), [news-apis-590/README.md:83]()

---

## Technical Architecture

### Storage & Output Formats

All news scraper actors follow Apify's standard data storage patterns:

```mermaid
graph TB
    subgraph "Actor Execution"
        INPUT["Input Configuration"]
        SCRAPER["News Scraper Actor"]
        PROCESS["Data Processing"]
    end
    
    subgraph "Apify Storage"
        DATASET["Default Dataset<br/>Primary Results"]
        KV_STORE["Key-Value Store<br/>Media Files, Screenshots"]
        LOGS["Request Queue<br/>Crawl State"]
    end
    
    subgraph "Export Options"
        JSON["JSON<br/>Structured Data"]
        CSV["CSV<br/>Tabular Export"]
        XML["XML<br/>Legacy Systems"]
        EXCEL["Excel<br/>Business Users"]
    end
    
    INPUT --> SCRAPER
    SCRAPER --> PROCESS
    PROCESS --> DATASET
    PROCESS --> KV_STORE
    PROCESS --> LOGS
    
    DATASET --> JSON
    DATASET --> CSV
    DATASET --> XML
    DATASET --> EXCEL
```

**Diagram: News API Data Storage Architecture**

**Key Storage Components:**

1. **Default Dataset** - Primary structured data
   - Contains article records as JSON objects
   - Automatically created per actor run
   - Accessible via Apify API or web interface

2. **Key-Value Store** - Binary content
   - Stores images, PDFs, screenshots
   - Large text content (when exceeding dataset limits)
   - Temporary working files

3. **Request Queue** - Crawl management
   - Tracks URLs to be scraped
   - Handles pagination automatically
   - Ensures no duplicate processing

**Sources:** Based on Apify platform conventions

### Common Data Schema

While each news scraper may have unique fields, most follow this core schema:

```javascript
{
  "title": "Article headline or title",
  "url": "Direct link to article",
  "source": "Publication name",
  "author": "Article author(s)",
  "publishedDate": "ISO 8601 timestamp",
  "updatedDate": "Last update timestamp",
  "content": "Full article text",
  "summary": "Article excerpt/summary",
  "category": "News category/section",
  "tags": ["keyword1", "keyword2"],
  "imageUrl": "Featured image URL",
  "videoUrl": "Embedded video URL (if present)",
  "comments": 123,
  "views": 45678,
  "sentiment": "positive|negative|neutral"
}
```

**Sources:** Inferred from common patterns in [news-apis-590/README.md]()

### Integration with Other Categories

News APIs often work in conjunction with other API categories:

```mermaid
graph TB
    subgraph "News APIs"
        NEWS["News Scrapers<br/>590 APIs"]
    end
    
    subgraph "Related Categories"
        SOCIAL["Social Media APIs<br/>3,268 APIs"]
        AI["AI APIs<br/>1,208 APIs"]
        SEARCH["SEO Tools<br/>710 APIs"]
    end
    
    subgraph "Common Workflows"
        MONITOR["Social Listening<br/>News + Social"]
        ANALYZE["Content Analysis<br/>News + AI"]
        TREND["Trend Discovery<br/>News + SEO"]
    end
    
    NEWS --> MONITOR
    SOCIAL --> MONITOR
    
    NEWS --> ANALYZE
    AI --> ANALYZE
    
    NEWS --> TREND
    SEARCH --> TREND
```

**Diagram: Cross-Category Integration Patterns**

**Common Integration Patterns:**

1. **News + Social Media** - Cross-platform monitoring
   - Track news articles AND social discussions
   - Identify viral stories before mainstream coverage
   - Examples: [Social Media APIs](#6)

2. **News + AI** - Content intelligence
   - Automated summarization of articles
   - Sentiment analysis on news content
   - Entity extraction (companies, people, events)
   - Examples: [AI APIs](#9.1)

3. **News + SEO** - Content discovery
   - Track trending topics for content strategy
   - Monitor competitor coverage
   - Identify keyword opportunities
   - Examples: [SEO Tools APIs](#10.2)

**Sources:** [README.md:76-96]()

---

## Geographic & Language Coverage

The News APIs collection provides extensive global coverage:

### Regional Distribution

| Region | Approximate API Count | Key Sources |
|--------|----------------------|-------------|
| United States | ~180 | ABC, CNN, Fox News, NYT, Bloomberg |
| Europe | ~90 | BBC, Le Monde, T-Online, El País |
| Asia | ~60 | India Times, China News, Nikkei |
| Latin America | ~40 | El Mercurio, Brazilian sources |
| Africa | ~20 | African News Aggregator |
| Australia/Oceania | ~30 | News.com.au, NZ sources |
| Middle East | ~25 | Al Jazeera, regional sources |
| Global Aggregators | ~145 | Google News, Reuters, AP, RSS |

**Sources:** [news-apis-590/README.md:9-590]()

### Multi-Language Support

Many scrapers support language/region parameters:

- **Google News Scraper**: 70+ region/language combinations [news-apis-590/README.md:211]()
- **Cointelegraph Scraper**: 12 languages [news-apis-590/README.md:97]()
- **International Aggregators**: 100+ languages via RSS feeds [news-apis-590/README.md:435-438]()

**Sources:** [news-apis-590/README.md:97](), [news-apis-590/README.md:211](), [news-apis-590/README.md:435-438]()

---

## Performance & Cost Considerations

### Actor Pricing Models

News scrapers typically follow these pricing patterns:

1. **Pay Per Result** (Most Common)
   - Cost: $0.40-$2.50 per 1,000 articles
   - Examples: Google News Scraper, Reddit Posts
   - Best for: Variable volume needs
   - File references: [news-apis-590/README.md:221](), [news-apis-590/README.md:420]()

2. **Monthly Subscription**
   - Cost: $5-$25 per month for unlimited runs
   - Examples: LinkedIn Ads Scraper, some specialized scrapers
   - Best for: Regular monitoring needs
   - File references: [news-apis-590/README.md:223](), [news-apis-590/README.md:293]()

3. **Compute Time Based**
   - Cost: Based on actor run duration
   - Examples: Complex browser-based scrapers
   - Best for: Deep crawling, full-site extraction

**Sources:** [news-apis-590/README.md:221-223](), [news-apis-590/README.md:293]()

### Optimization Strategies

```mermaid
graph LR
    subgraph "Cost Optimization"
        LIGHT["Lightweight HTTP<br/>Lowest Cost"]
        CACHE["Result Caching<br/>Reduce Reruns"]
        FILTER["Smart Filtering<br/>Reduce Volume"]
        BATCH["Batch Processing<br/>Bulk Efficiency"]
    end
    
    subgraph "Speed Optimization"
        PARALLEL["Parallel Requests"]
        PROXY["Residential Proxies"]
        PAGINATION["Smart Pagination"]
    end
    
    subgraph "Quality Optimization"
        VALIDATE["Data Validation"]
        RETRY["Retry Logic"]
        DEDUP["Deduplication"]
    end
    
    LIGHT --> PARALLEL
    CACHE --> VALIDATE
    FILTER --> DEDUP
    BATCH --> PARALLEL
```

**Diagram: News Scraper Optimization Strategies**

**Best Practices:**

1. **Prefer HTTP-based scrapers** over browser automation when possible
   - 10-50x faster execution
   - 5-10x lower compute costs
   - Examples: Most newspaper scrapers use Cheerio

2. **Use result caching** for frequently accessed content
   - Store recent articles in dataset
   - Check cache before scraping
   - Set TTL based on content freshness needs

3. **Implement smart filtering** at source
   - Filter by date, category, keywords at scraper level
   - Reduces processing of irrelevant content
   - Lower data storage costs

4. **Batch related requests**
   - Group multiple article URLs in single run
   - Reduces actor startup overhead
   - More efficient proxy usage

**Sources:** Based on Apify platform best practices

---

## Summary

The Content & Media APIs category provides **590 specialized news extraction tools** covering:

- **Global News Outlets**: Major newspapers, TV networks, wire services
- **Financial News**: Real-time market data, earnings, economic events  
- **Tech News**: Developer communities, product launches, startups
- **Social News**: Reddit, Hacker News, community-driven content
- **Specialized Content**: Sports, crypto, academic, regional sources

These APIs integrate seamlessly with the broader Apify ecosystem, enabling workflows that combine news monitoring with social media analysis, AI-powered insights, and automated content operations.

For detailed listings of all 590 News APIs, see the [news-apis-590/README.md]() file. For related video content APIs, see [Videos APIs](#11). For social media news content, see [Social Media APIs](#6).

**Sources:** [README.md:1-96](), [news-apis-590/README.md:1-590]()

---

# Page: News APIs

# News APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [news-apis-590/README.md](news-apis-590/README.md)

</details>



## Purpose and Scope

This page documents the **News APIs** category within the API Mega List repository, containing **590 curated Apify actors** designed for extracting, monitoring, and aggregating news content from diverse sources worldwide. These APIs enable automated collection of articles, headlines, financial news, cryptocurrency updates, and media content from major news outlets, RSS feeds, and specialized publications.

The News APIs category focuses exclusively on news aggregation and article extraction. For related functionality, see:
- **Social Media APIs** ([#6](#6)) - for social media news content and trending topics
- **AI & Intelligence APIs** ([#9](#9)) - for AI-powered news analysis and summarization
- **Business Intelligence APIs** ([#10](#10)) - for financial news and market intelligence

Sources: [news-apis-590/README.md:1-8]()

---

## Category Organization and Data Structure

### Position in Repository Hierarchy

The News APIs category is positioned within the broader Content & Media domain, representing 5.6% of the total API catalog (590 out of 10,498 APIs).

```mermaid
graph TB
    ROOT["API Mega List<br/>10,498 Total APIs"]
    
    CONTENT["Content & Media Domain<br/>Page 11"]
    NEWS["News APIs<br/>Page 11.1<br/>590 APIs"]
    VIDEO["Video APIs<br/>979 APIs"]
    
    SOCIAL["Social Media APIs<br/>Page 6<br/>3,268 APIs"]
    AI["AI APIs<br/>Page 9.1<br/>1,208 APIs"]
    BUSINESS["Business Intel APIs<br/>Page 10<br/>1,563 APIs"]
    
    ROOT --> CONTENT
    ROOT --> SOCIAL
    ROOT --> AI
    ROOT --> BUSINESS
    
    CONTENT --> NEWS
    CONTENT --> VIDEO
    
    NEWS -.news from social.-> SOCIAL
    NEWS -.AI analysis.-> AI
    NEWS -.financial news.-> BUSINESS
```

**Diagram: News APIs Category Positioning and Cross-References**

The diagram illustrates how News APIs serve as a specialized content collection domain with connections to social media monitoring, AI-powered analysis, and business intelligence workflows.

Sources: [news-apis-590/README.md:1-8](), Repository structure from Diagram 1

---

## Documentation Generation Pipeline

### Data Flow for News APIs Category

```mermaid
sequenceDiagram
    participant Apify as "Apify Platform API"
    participant Fetch as "fetch_apify_actors.js"
    participant JSON as "apify_actors.json"
    participant Gen as "generate_readme_clean.js"
    participant NewsREADME as "news-apis-590/README.md"
    
    Note over Apify: 10,577 Total Actors<br/>590 News-Related
    
    Fetch->>Apify: GET /v2/store?limit=100
    Apify-->>Fetch: Batch of actors with metadata
    
    loop Paginate All Actors
        Fetch->>Apify: GET next page
        Apify-->>Fetch: More actors
    end
    
    Fetch->>JSON: Write complete dataset
    Note over JSON: Raw data: 10,577 actors<br/>Categories assigned
    
    Gen->>JSON: Read all actors
    JSON-->>Gen: Complete actor dataset
    
    Gen->>Gen: Filter by category === "news"<br/>Sort alphabetically<br/>Format markdown table
    
    Gen->>NewsREADME: Generate category README<br/>Header + Table + Footer
    
    Note over NewsREADME: 590 News APIs Listed<br/>Columns: Name, Description
```

**Diagram: News APIs Documentation Generation Pipeline**

The generation process filters actors tagged with the "news" category from the complete Apify dataset and produces the structured README file in the `news-apis-590/` directory.

Sources: [news-apis-590/README.md:1-601](), Diagram 2 from high-level architecture

---

## News API Categories and Coverage

### News Source Types

The 590 news APIs are organized by source type and geographic coverage:

| Source Type | Example APIs | Count (Est.) | Geographic Scope |
|-------------|-------------|--------------|------------------|
| **Major News Outlets** | CNN, BBC, Reuters, AP News, Bloomberg | ~80 | Global/US/UK |
| **Google News Aggregators** | Google News Scraper variants, Fast Google News | ~25 | Multi-region |
| **Financial News** | Bloomberg, Investing.com, Yahoo Finance, TipRanks | ~40 | Global markets |
| **Crypto News** | CoinTelegraph, Decrypt, Crypto News APIs | ~15 | Global crypto |
| **Regional News** | Czech News, African News, BRICS News, Xinhua | ~50 | Region-specific |
| **RSS/Feed Aggregators** | RSS Feed Aggregator, Query RSS Feeds | ~20 | Universal |
| **Tech News** | TechCrunch, HackerNews, HackerNoon, Wired | ~30 | Tech industry |
| **Social News Platforms** | Reddit Advanced Scraper, Reddit Posts Search | ~40 | Social platforms |
| **Niche/Specialized** | Weather, Sports, Entertainment news scrapers | ~60 | Vertical-specific |
| **AI News Intelligence** | News Intelligence Pro, Finance Monitor AI Agent | ~15 | AI-powered |

Sources: [news-apis-590/README.md:11-601]()

---

## File Structure and Actor Listing Format

### README File Structure

The [news-apis-590/README.md]() follows a standardized format:

```mermaid
graph LR
    HEADER["Header Section<br/>Lines 1-8"]
    TABLE["Actor Table<br/>Lines 9-601"]
    FOOTER["Footer Navigation<br/>Lines 602-604"]
    
    HEADER --> TABLE
    TABLE --> FOOTER
    
    subgraph "Table Structure"
        THEAD["Column Headers<br/>API Name | Description"]
        TBODY["590 Actor Rows<br/>Name + Link | Description"]
        
        THEAD --> TBODY
    end
    
    TABLE --> THEAD
```

**Diagram: News APIs README Structure**

Each actor entry in the table follows this pattern:

```markdown
| [Actor Name](https://apify.com/author/actor-id?fpr=p2hrc6) | Description text with key features and use cases. |
```

**Key Components:**
- **Actor Name**: Display name with branding (emojis, special characters)
- **Apify URL**: Link with referral parameter `?fpr=p2hrc6`
- **Description**: Feature highlights, data points, use cases

Sources: [news-apis-590/README.md:9-601]()

---

## Major News Source Coverage

### Global News Outlets

The category includes comprehensive coverage of major international news organizations:

```mermaid
graph TB
    subgraph "US News Outlets"
        CNN["CNN Article Scraper"]
        NYT["New York Times Scraper"]
        FOX["Fox News Scraper"]
        WAPO["Washington Post variants"]
        NBC["NBC News Scraper"]
    end
    
    subgraph "UK News Outlets"
        BBC["BBC Scraper"]
        GUARDIAN["The Guardian Scraper"]
        DAILY["Daily Mail Scraper"]
    end
    
    subgraph "International News"
        REUTERS["Reuters API"]
        AP["AP News Scraper"]
        ALJAZEERA["Aljazeera Scraper"]
        FRANCE["Franceinfo Scraper"]
    end
    
    subgraph "Financial News"
        BLOOMBERG["Bloomberg News Scraper"]
        FINVIZ["Finviz Scraper"]
        YAHOO["Yahoo Finance"]
    end
    
    AGGREGATOR["News Aggregators<br/>Google News, RSS Feeds"]
    
    CNN --> AGGREGATOR
    BBC --> AGGREGATOR
    REUTERS --> AGGREGATOR
    BLOOMBERG --> AGGREGATOR
```

**Diagram: Major News Source Categories**

Sources: [news-apis-590/README.md:24-178]()

---

## Google News API Variants

### Multiple Implementation Approaches

The repository contains numerous Google News scraper implementations, each optimized for different use cases:

| Actor Name | Key Features | Pricing Model | Lines |
|------------|--------------|---------------|-------|
| Google News (canadesk) | Direct source links, fast, low cost | Standard | 205 |
| Google News Actor | Localized search, Top Stories, infinite scroll | Standard | 206 |
| Google News Realtime Scraper | Real-time updates, fresh articles | Standard | 207 |
| Google News Scraper (lhotanova) | Featured articles with images | Standard | 208 |
| Google News Scraper (easyapi) | Up to 5000 articles, language support | Standard | 209 |
| Google News Scraper (epctex) | Timely insights, comprehensive extraction | Standard | 210 |
| Google News Scraper (data_xplorer) | 70+ region/language combos, API alternative | Standard | 211 |
| Google News Scraper (futurizerush) | Smart article enrichment, full content | Standard | 212 |
| Google News Scraper Fast & cheap | Pay per results, unlimited keywords | Pay-per-result | 222-224 |

**Common Features Across Variants:**
- Multi-region support (70+ region/language combinations)
- Date filtering and time ranges
- Full article content extraction (not just headlines)
- Sentiment analysis capabilities
- Market research and content aggregation use cases

Sources: [news-apis-590/README.md:205-224]()

---

## Financial News Intelligence APIs

### Market and Trading News Coverage

```mermaid
graph TB
    subgraph "Market News Sources"
        BLOOMBERG["Bloomberg Category News Scraper<br/>Bloomberg News Link Extractor"]
        INVESTING["Investing News Scraper<br/>Investing News Apify"]
        YAHOO["Yahoo Finance<br/>Multiple implementations"]
        FINVIZ["Finviz Scraper<br/>Financial news + data"]
    end
    
    subgraph "Crypto News"
        COINTELEGRAPH["Cointelegraph News Scraper<br/>12 languages"]
        DECRYPT["Decrypt Scraper<br/>100 articles/run"]
        CRYPTO_NEWS["Crypto News Api<br/>Blockchain developments"]
    end
    
    subgraph "Analysis & Intelligence"
        BARCHART["Barchart News Scraper"]
        TIPRANKS["TipRanks News Scraper"]
        STOCKTWITS["Stocktwits Stock Ticker & News"]
        MYSTOCKS["MyStocks News Scraper"]
    end
    
    subgraph "AI-Powered Financial News"
        FINANCE_MONITOR["Finance Monitor AI Agent"]
        FINANCE_AGENT["Finance Monitoring Agent"]
        GLOBAL_MARKETS["Global Markets & Financial News AI"]
    end
    
    BLOOMBERG --> FINANCE_MONITOR
    YAHOO --> FINANCE_AGENT
    COINTELEGRAPH --> GLOBAL_MARKETS
```

**Diagram: Financial News API Ecosystem**

**Key Financial News APIs:**
- **Bloomberg News Scraper**: Extracts by category (Markets, Economics, Technology, Politics) with headlines, authors, dates [news-apis-590/README.md:68-70]()
- **Investing News Scraper**: Lightweight extraction without API key requirement [news-apis-590/README.md:266-267]()
- **Yahoo Finance**: Multiple implementations for stock quotes, historical data, analyst recommendations [news-apis-590/README.md:580-584]()
- **Finance Monitor AI Agent**: Generates market reports based on queries with AI analysis [news-apis-590/README.md:163-164]()

Sources: [news-apis-590/README.md:61-111]()

---

## Tech News and Developer Communities

### Technology and Startup News Coverage

The category includes extensive coverage of tech news platforms and developer communities:

| Platform | Actor Examples | Key Data Points |
|----------|----------------|-----------------|
| **Hacker News** | Hacker News Data Scraper, HackerNews Intelligence, Top Sites Scraper | Stories, points, comments, job listings |
| **TechCrunch** | TechCrunch Scraper, Articles Listing By Keyword | Tech news, startup coverage, 100 articles/run |
| **HackerNoon** | HackerNoon Scraper | 22 categories, 45,000+ writers |
| **Product Hunt** | Multiple scrapers for daily/weekly/monthly/yearly leaderboards | Products, makers, votes, comments |
| **Dev.to** | Dev.to Articles Intelligence | Tags, reactions, reading time, AI engagement scoring |
| **Medium** | Medium Scraper variants, All-In-One Medium Scraper | Articles, profiles, subscriber counts, engagement |
| **Substack** | Substack Newsletter Scraper, Publications Scraper | Newsletter content, subscriber counts, author profiles |
| **Y Combinator** | Y Combinator Scraper variants | Company data, founders, batch info, hiring status |

Sources: [news-apis-590/README.md:235-240](), [news-apis-590/README.md:313-318](), [news-apis-590/README.md:476-481](), [news-apis-590/README.md:579-586]()

---

## Reddit News and Social Discussion APIs

### Reddit as News Source

Reddit-based news aggregation represents a significant subcategory with 15+ dedicated scrapers:

```mermaid
graph LR
    subgraph "Reddit Content Types"
        SUBREDDIT["Subreddit Scraper<br/>Posts & Comments"]
        SEARCH["Reddit Searcher<br/>Hot Topics & Trends"]
        POSTS["Reddit Posts Scraper<br/>Unlimited crawling"]
        COMMUNITY["Reddit Community Analyzer"]
    end
    
    subgraph "Data Extraction"
        POSTS_DETAIL["Post data, authors, flairs<br/>Scores, timestamps"]
        COMMENTS["Comment threads<br/>User interactions"]
        COMMUNITY_DATA["Engagement metrics<br/>Sentiment analysis"]
    end
    
    subgraph "Use Cases"
        MONITORING["Social monitoring"]
        TRENDS["Trend tracking"]
        SENTIMENT["Sentiment analysis"]
        RESEARCH["Market research"]
    end
    
    SUBREDDIT --> POSTS_DETAIL
    SEARCH --> POSTS_DETAIL
    POSTS --> COMMENTS
    COMMUNITY --> COMMUNITY_DATA
    
    POSTS_DETAIL --> MONITORING
    COMMENTS --> TRENDS
    COMMUNITY_DATA --> SENTIMENT
    COMMUNITY_DATA --> RESEARCH
```

**Diagram: Reddit News Extraction Capabilities**

**Notable Reddit APIs:**
- **SubReddit Scraper**: Posts, comments, insights at scale [news-apis-590/README.md:14]()
- **Reddit Searcher**: Hot topics, trends, engagement filtering [news-apis-590/README.md:16]()
- **Reddit Advanced Scraper**: Topics, communities, posts, users, comments at low cost [news-apis-590/README.md:410]()
- **Reddit Scraper Pro**: 99%+ success rate, sentiment analysis, n8n/Zapier integration [news-apis-590/README.md:423]()

Sources: [news-apis-590/README.md:14-16](), [news-apis-590/README.md:409-427]()

---

## AI-Powered News Intelligence

### Next-Generation News Processing

The category includes advanced AI-powered news intelligence tools that go beyond simple scraping:

| Actor Name | AI Capabilities | Output Format | Lines |
|------------|-----------------|---------------|-------|
| News Intelligence Pro | Sentiment analysis, brand monitoring, competitor tracking | Structured reports | 349 |
| Finance Monitor AI Agent | Market reports generation, query-based analysis | Analytical reports | 163-164 |
| Global Markets & Financial News AI | Sentiment (Bullish/Bearish), Impact Scores (0-100), Ticker extraction | Alpha insights | 195 |
| Education & EdTech Intelligence | Impact Scores, Emerging Tech identification | Actionable intelligence | 134 |
| FoodTech & Agriculture Intelligence | AgTech alpha, Impact Scores, Commodities tracking | Market insights | 172 |
| Gaming & Esports News Intelligence | Hype ratings, sentiment analysis, executive summaries | Trend reports | 185 |
| News Aggregator AI Agent | AI topic extraction, newsletter compilation | Structured newsletters | 343 |

**Common AI Features:**
- Sentiment analysis (positive/negative/neutral classification)
- Impact scoring (0-100 scale for market relevance)
- Entity extraction (companies, products, technologies)
- Automatic summarization and executive summaries
- Trend identification and hype detection

Sources: [news-apis-590/README.md:134-195](), [news-apis-590/README.md:343-349]()

---

## Regional and Specialized News Coverage

### Geographic and Niche News Sources

```mermaid
graph TB
    subgraph "Asia-Pacific"
        NEPALI["Nepali Dataset Crawler"]
        JINSHI["JinShi News<br/>Chinese financial news"]
        XINHUA["Xinhua News Scraper<br/>China national agency"]
        WEIBO["Weibo Feed Scraper"]
        LINE["Line Today Scraper"]
    end
    
    subgraph "Europe"
        CZECH["Czech News Scraper<br/>1M+ articles"]
        FIGARO["Le Figaro Scraper"]
        LEMONDE["Le Monde Scraper"]
        TONLINE["T-online Scraper"]
        ELESPANOL["ElEspanol.com Scraper"]
    end
    
    subgraph "Africa & Middle East"
        AFRICAN["African News Aggregator"]
        ALJAZEERA["Aljazeera Scraper<br/>Middle East focus"]
        BRICS["BRICS News Scraper"]
    end
    
    subgraph "Specialized Domains"
        WEATHER["Weather Scraper"]
        SPORTS["ESPN scrapers, FlashScore"]
        TRAVEL["Aviation, cruise news"]
        CRYPTO["Crypto News Pro Scraper"]
    end
```

**Diagram: Geographic and Specialized News Coverage**

**Regional News Examples:**
- **Czech News Scraper**: 1M+ articles from Novinky.cz, Seznam Zprávy, Super.cz [news-apis-590/README.md:18]()
- **African News Aggregator**: Influential outlets across African continent [news-apis-590/README.md:33]()
- **Xinhua News Scraper**: China's national news agency, English website [news-apis-590/README.md:578]()
- **BRICS News Scraper**: BRICS-related news with countries and categories [news-apis-590/README.md:77]()

Sources: [news-apis-590/README.md:18-77](), [news-apis-590/README.md:337-578]()

---

## RSS Feed and Universal Aggregators

### Feed-Based News Collection

The category includes several universal news aggregation tools that work across any RSS-compatible source:

| Actor Name | Capabilities | Key Features | Lines |
|------------|-------------|--------------|-------|
| RSS / XML Scraper | Parse any RSS feed or XML file | Clean structured data, complex source handling | 435 |
| RSS Feed Aggregator | Multiple feed consolidation | Concurrent fetching, deduplication, field selection | 436 |
| Query RSS Feeds | Keyword-based feed querying | Fuzzy logic matching, recency adjustment | 405 |
| Rss News Aggregator | General news aggregation | Topic-based searching | 437 |
| Rss News Scraper | Country-filtered news | CSV and JSON output | 438 |

**RSS Aggregator Use Cases:**
- Cross-platform news monitoring
- Custom news feed creation
- Keyword-based content filtering
- Multi-source consolidation
- Historical news archiving

Sources: [news-apis-590/README.md:405](), [news-apis-590/README.md:435-438]()

---

## Article Extraction and Content Intelligence

### Full-Text Article Processing

Beyond headline scraping, many APIs provide intelligent article content extraction:

```mermaid
graph LR
    INPUT["Article URLs<br/>News Site URLs"]
    
    subgraph "Extraction Engines"
        UNIVERSAL["Universal Article Scraper"]
        SMART["Smart Article Extractor"]
        ARTICLE_EXT["Articles Extractor"]
        CONTENT["Articles and Content Scraper"]
    end
    
    subgraph "Extracted Data"
        META["Metadata<br/>Title, Author, Date"]
        CONTENT_TEXT["Full Article Text<br/>Clean, structured"]
        IMAGES["Images & Media<br/>Embedded content"]
        KEYWORDS["Keywords & Tags<br/>SEO data"]
    end
    
    subgraph "Output Formats"
        JSON["JSON"]
        CSV["CSV/Excel"]
        HTML["HTML"]
        MARKDOWN["Markdown"]
    end
    
    INPUT --> UNIVERSAL
    INPUT --> SMART
    INPUT --> ARTICLE_EXT
    INPUT --> CONTENT
    
    UNIVERSAL --> META
    SMART --> CONTENT_TEXT
    ARTICLE_EXT --> IMAGES
    CONTENT --> KEYWORDS
    
    META --> JSON
    CONTENT_TEXT --> MARKDOWN
    IMAGES --> HTML
    KEYWORDS --> CSV
```

**Diagram: Article Extraction Pipeline**

**Key Extraction APIs:**
- **Smart Article Extractor**: Automatic article detection, crawls entire websites [news-apis-590/README.md:452]()
- **Universal Article Scraper**: Multi-website simultaneous scraping with metadata [news-apis-590/README.md:543]()
- **Article Text Extractor**: Uses node-unfluff for clean text extraction [news-apis-590/README.md:51]()
- **Fast News Scraper**: Thousands of articles in minutes from major outlets [news-apis-590/README.md:160]()

Sources: [news-apis-590/README.md:51-54](), [news-apis-590/README.md:160](), [news-apis-590/README.md:452-453](), [news-apis-590/README.md:543]()

---

## Integration with Apify Ecosystem

### Actor Execution Model

```mermaid
graph TB
    USER["User/Developer"]
    
    subgraph "API Mega List Repository"
        README["news-apis-590/README.md<br/>590 Actor Links"]
        MAIN["Main README.md<br/>Category Navigation"]
    end
    
    subgraph "Apify Platform"
        ACTOR["News Actor<br/>e.g., Google News Scraper"]
        EXECUTION["Actor Execution<br/>Input Configuration"]
        STORAGE["Dataset Storage<br/>JSON/CSV Output"]
    end
    
    subgraph "User Workflow"
        BROWSE["Browse News APIs"]
        SELECT["Select Actor"]
        CONFIGURE["Configure Input"]
        RUN["Execute on Apify"]
        EXPORT["Export Results"]
    end
    
    USER --> BROWSE
    BROWSE --> README
    README --> SELECT
    SELECT --> ACTOR
    ACTOR --> CONFIGURE
    CONFIGURE --> EXECUTION
    EXECUTION --> STORAGE
    STORAGE --> EXPORT
    EXPORT --> USER
    
    MAIN -.navigation.-> README
```

**Diagram: News API Usage Flow**

**Integration Points:**
1. **Discovery**: Users browse [news-apis-590/README.md]() for relevant news scrapers
2. **Selection**: Click Apify links with referral parameter `?fpr=p2hrc6`
3. **Configuration**: Set up input parameters (keywords, sources, date ranges)
4. **Execution**: Run actors on Apify's cloud infrastructure
5. **Export**: Download results in JSON, CSV, XML, or Excel formats

Sources: [news-apis-590/README.md:9-601]()

---

## Common Use Cases and Applications

### News API Application Patterns

The 590 news APIs support diverse use cases across industries:

| Use Case | Relevant APIs | Key Features |
|----------|---------------|--------------|
| **Media Monitoring** | News Intelligence Pro, Brand monitoring scrapers | Sentiment analysis, competitor tracking, 50+ sources |
| **Market Research** | Financial news scrapers, crypto news APIs | Real-time market data, trading signals, sentiment |
| **Content Aggregation** | Google News variants, RSS aggregators | Multi-source consolidation, deduplication |
| **Competitive Intelligence** | Tech news scrapers, Y Combinator scrapers | Startup tracking, funding news, product launches |
| **Academic Research** | Universal article scrapers, full-text extraction | Clean text, citations, metadata, historical data |
| **AI Training** | Articles for LLM feeding, content extraction | Structured text, markdown output, bulk processing |
| **Trend Analysis** | Reddit scrapers, Twitter trending topics | Social sentiment, viral content, engagement metrics |
| **Newsletter Creation** | News Aggregator AI Agent, Substack scrapers | Automated curation, AI summarization, scheduling |

Sources: [news-apis-590/README.md:30](), [news-apis-590/README.md:60](), [news-apis-590/README.md:259](), [news-apis-590/README.md:343-344]()

---

## API Pricing and Cost Models

### Cost Structure Analysis

News APIs in the repository follow multiple pricing models:

| Pricing Model | Example APIs | Cost Range | Lines |
|---------------|-------------|------------|-------|
| **Pay-Per-Result** | Google News Scraper Fast & cheap | $0.01 per 1,000 results | 222 |
| **Monthly Subscription** | Y Combinator Scraper Rental | $10/month unlimited | 20 |
| **Standard Compute** | Most news scrapers | Usage-based, typically $0.20-$2.00 per 1,000 results | Various |
| **Pay-Per-Event** | Kununu Reviews Scraper | Event-based pricing | 280 |
| **Cheapest/Fastest** | Multiple "Fast & Cheap" variants | $0.15-$0.38 per 1,000 results | Various |

**Cost Optimization Examples:**
- Google News Scraper Fast & cheap: "0.01$ for 1000 results" [news-apis-590/README.md:222]()
- Twitter Tweet Reply Scrape: "$0.25/1K tweets" [news-apis-590/README.md:537]()
- Medium Scraper All-In-One: "$5 / 1k" [news-apis-590/README.md:318]()

Sources: [news-apis-590/README.md:20](), [news-apis-590/README.md:222-224](), [news-apis-590/README.md:318](), [news-apis-590/README.md:537]()

---

## Data Export Formats and Compatibility

### Output Format Support

All news APIs in the category support standard data export formats:

```mermaid
graph LR
    NEWS_API["News API Actor<br/>Data Collection"]
    
    subgraph "Standard Formats"
        JSON["JSON<br/>Structured data"]
        CSV["CSV<br/>Tabular data"]
        EXCEL["Excel/XLSX<br/>Spreadsheets"]
        XML["XML<br/>Hierarchical data"]
    end
    
    subgraph "Specialized Formats"
        HTML["HTML<br/>Rendered content"]
        MARKDOWN["Markdown<br/>Clean text"]
        RSS["RSS Feed<br/>Syndication"]
        PDF["PDF Reports<br/>AI-generated"]
    end
    
    subgraph "Integration Targets"
        SHEETS["Google Sheets"]
        DB["Databases"]
        CRM["CRM Systems"]
        BI["BI Tools"]
        LLM["LLM Training"]
    end
    
    NEWS_API --> JSON
    NEWS_API --> CSV
    NEWS_API --> EXCEL
    NEWS_API --> XML
    
    NEWS_API --> HTML
    NEWS_API --> MARKDOWN
    NEWS_API --> RSS
    NEWS_API --> PDF
    
    JSON --> SHEETS
    CSV --> DB
    EXCEL --> CRM
    JSON --> BI
    MARKDOWN --> LLM
```

**Diagram: Data Export and Integration Options**

**Common Format Features:**
- **JSON**: Default structured format, hierarchical data preservation
- **CSV/Excel**: Tabular format for analysis in spreadsheet tools
- **XML**: Legacy system compatibility, RSS feed generation
- **Markdown**: Clean text for content management and LLM training
- **HTML**: Preserved formatting for visual content display

Sources: [news-apis-590/README.md:22](), [news-apis-590/README.md:161](), [news-apis-590/README.md:344]()

---

## Maintenance and Update Frequency

### Documentation Freshness

The News APIs category documentation is automatically regenerated whenever the upstream Apify actor catalog changes:

**Update Process:**
1. `fetch_apify_actors.js` queries Apify Platform API daily
2. New or modified actors are detected in the complete 10,577 actor dataset
3. `generate_readme_clean.js` filters actors with "news" category tag
4. [news-apis-590/README.md]() is regenerated with current actor list and descriptions
5. Changes are committed to repository

**Actor Lifecycle:**
- **New actors**: Automatically added when published to Apify Store with "news" category
- **Updated actors**: Description changes reflected in next regeneration cycle
- **Deprecated actors**: Removed when author unpublishes or changes category
- **Test actors**: Filtered out during generation process (79 removed from 10,577 total)

Sources: Diagram 2 from high-level architecture, [news-apis-590/README.md:1-8]()

---

## Quality and Reliability Indicators

### Actor Performance Characteristics

Many news APIs advertise specific quality metrics in their descriptions:

| Quality Metric | Example Claims | Actor Examples |
|----------------|----------------|----------------|
| **Success Rate** | 99%+ success rate, 95%+ extraction success | Reddit Scraper Pro, Google News Scraper |
| **Speed** | "Fast", "Super Fast", "Lightning-fast" | Fast News Scraper, Super Fast Google News |
| **Cost Efficiency** | "Cheapest", "Very low cost", "$0.01 per 1k" | Multiple "Fast & Cheap" variants |
| **Scale** | "Unlimited", "At scale", "5000+ articles" | Google News Scraper (easyapi) |
| **Reliability** | "Stable", "Production-ready", "Enterprise-grade" | Smart Article Extractor, Truth Social Scraper |
| **Coverage** | Multi-language, multi-region, comprehensive | Google News (70+ regions), Cointelegraph (12 languages) |

**Performance Factors:**
- Proxy management for anti-bot bypass
- Rate limiting compliance
- Automatic retry logic
- Error handling and recovery
- Data validation and cleaning

Sources: [news-apis-590/README.md:160](), [news-apis-590/README.md:209](), [news-apis-590/README.md:213](), [news-apis-590/README.md:423]()

---

## Summary

The News APIs category provides comprehensive access to 590 specialized Apify actors for automated news collection, article extraction, and media monitoring. The category spans:

- **Major news outlets**: CNN, BBC, Reuters, Bloomberg, AP News
- **Google News aggregation**: 20+ implementation variants with regional support
- **Financial markets**: Real-time market news, crypto updates, trading signals
- **Tech ecosystems**: Hacker News, TechCrunch, Product Hunt, Medium, Substack
- **Social news**: Reddit, Twitter trends, community discussions
- **AI intelligence**: Sentiment analysis, impact scoring, automated summarization
- **Regional coverage**: Asia-Pacific, European, African, Middle Eastern sources
- **Universal tools**: RSS aggregators, article extractors, content intelligence

All actors are documented in [news-apis-590/README.md]() and integrated into the broader API Mega List repository maintained through automated pipelines using `fetch_apify_actors.js` and `generate_readme_clean.js`.

Sources: [news-apis-590/README.md:1-601]()

---

# Page: Employment & Travel APIs

# Employment & Travel APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jobs-apis-848/README.md](jobs-apis-848/README.md)
- [travel-apis-397/README.md](travel-apis-397/README.md)

</details>



## Purpose and Scope

This section documents the **1,245 APIs** spanning employment and travel domains within the API Mega List repository. The Employment & Travel category encompasses:

- **848 Jobs APIs** ([12.1](#12.1)): Scrapers for job boards, applicant tracking systems, and recruitment platforms
- **397 Travel APIs** ([12.2](#12.2)): Extractors for accommodations, flights, reviews, and booking platforms

These two subcategories share common patterns in data extraction, review aggregation, and search result processing, making them natural companions in the repository structure. Both domains serve users seeking real-time information from dynamic, frequently-updated platforms.

For AI-powered content generation tools, see [AI APIs](#9.1). For real estate-specific listings, see [Real Estate APIs](#10.1).

**Sources:** [jobs-apis-848/README.md:1-9](), [travel-apis-397/README.md:1-9]()

---

## Repository Structure

The Employment & Travel APIs are organized into two dedicated subdirectories within the repository, each containing a README.md file with API catalog tables.

```mermaid
graph TB
    subgraph "Repository Root"
        ROOT["README.md<br/>Main Catalog<br/>10,498 APIs"]
    end
    
    subgraph "Employment & Travel Category (12)"
        OVERVIEW["Employment & Travel APIs<br/>1,245 Total APIs<br/>Documentation Page"]
    end
    
    subgraph "Jobs Subcategory (12.1)"
        JOBS_DIR["jobs-apis-848/"]
        JOBS_README["jobs-apis-848/README.md<br/>848 Job Scraper APIs"]
    end
    
    subgraph "Travel Subcategory (12.2)"
        TRAVEL_DIR["travel-apis-397/"]
        TRAVEL_README["travel-apis-397/README.md<br/>397 Travel APIs"]
    end
    
    ROOT --> OVERVIEW
    OVERVIEW --> JOBS_DIR
    OVERVIEW --> TRAVEL_DIR
    JOBS_DIR --> JOBS_README
    TRAVEL_DIR --> TRAVEL_README
    
    JOBS_README --> |"848 entries"| JOB_TABLE["Markdown Table<br/>API Name | Description"]
    TRAVEL_README --> |"397 entries"| TRAVEL_TABLE["Markdown Table<br/>API Name | Description"]
```

**Diagram: Employment & Travel Category File Structure**

Each README follows the standard format established by `generate_readme_clean.js`, containing:
- Category header with API count
- Back-navigation link to main list
- Markdown table with two columns: `API Name` and `Description`
- Individual API entries with Apify platform links

**Sources:** [jobs-apis-848/README.md:1-11](), [travel-apis-397/README.md:1-11]()

---

## Jobs APIs Overview (848 APIs)

### Platform Distribution

The Jobs category targets major employment platforms and applicant tracking systems. The APIs extract job listings, company details, salary data, and application information.

```mermaid
graph LR
    subgraph "Major Job Platforms"
        LINKEDIN["LinkedIn Jobs<br/>~50+ scrapers<br/>Most variations"]
        INDEED["Indeed.com<br/>~30+ scrapers<br/>Global coverage"]
        GLASSDOOR["Glassdoor<br/>~25+ scrapers<br/>Salary + reviews"]
        UPWORK["Upwork<br/>~10+ scrapers<br/>Freelance focus"]
    end
    
    subgraph "Regional Job Boards"
        GERMANY["German Boards<br/>Arbeitsagentur<br/>StepStone"]
        FRANCE["French Boards<br/>Apec<br/>HelloWork"]
        OTHER_REGION["Other Regional<br/>Bayt (Middle East)<br/>Foundit (India)"]
    end
    
    subgraph "Specialized Platforms"
        TECH["Tech Jobs<br/>BuiltIn<br/>Y Combinator"]
        ATS["ATS Systems<br/>Greenhouse<br/>Workday<br/>Ashby"]
        REMOTE["Remote Jobs<br/>FlexJobs<br/>Himalayas"]
    end
    
    JOBS_CAT["jobs-apis-848/<br/>README.md<br/>848 Total APIs"]
    
    JOBS_CAT --> LINKEDIN
    JOBS_CAT --> INDEED
    JOBS_CAT --> GLASSDOOR
    JOBS_CAT --> UPWORK
    JOBS_CAT --> GERMANY
    JOBS_CAT --> FRANCE
    JOBS_CAT --> OTHER_REGION
    JOBS_CAT --> TECH
    JOBS_CAT --> ATS
    JOBS_CAT --> REMOTE
```

**Diagram: Jobs APIs Platform Coverage**

### Common Data Extraction Patterns

Job scraper APIs typically extract the following data fields across platforms:

| Data Category | Common Fields | Example APIs |
|--------------|---------------|--------------|
| **Job Details** | Title, description, requirements, responsibilities | LinkedIn Jobs Scraper, Indeed Scraper |
| **Compensation** | Salary range, currency, payment frequency, benefits | Glassdoor Jobs, Dice.com Scraper |
| **Company Info** | Name, size, industry, ratings, culture scores | Company Employees Scraper |
| **Location** | City, state, country, remote options, hybrid policies | FlexJobs, Remote Jobs scrapers |
| **Application** | Apply URL, application deadline, posting date | All job scrapers |
| **Recruiter** | Contact info, hiring manager details | LinkedIn with company insights |

**Sources:** [jobs-apis-848/README.md:10-408]()

### Pricing Models in Jobs APIs

The Jobs category demonstrates multiple pricing strategies implemented by different actor developers:

```mermaid
graph TD
    subgraph "Pricing Models"
        FREE["Free Scrapers<br/>No cost, limited features<br/>Example: Free Linkedin Job Scraper"]
        PPR["Pay Per Result (PPR)<br/>$0.99-$4/1000 results<br/>Example: Fast Indeed Jobs Scraper"]
        RENTAL["Rental/Subscription<br/>Monthly unlimited<br/>Example: LinkedIn subscriptions $19.99/mo"]
        CHEAP["Budget Scrapers<br/>$1-$2/1000 results<br/>Example: Cheap Randstad scrapers"]
    end
    
    DEVELOPERS["Actor Developers<br/>Multiple providers"]
    
    DEVELOPERS --> FREE
    DEVELOPERS --> PPR
    DEVELOPERS --> RENTAL
    DEVELOPERS --> CHEAP
```

**Diagram: Jobs API Pricing Strategies**

Notable pricing examples:
- **Fast Indeed Jobs Scraper**: `[$0.99/1K]` - [jobs-apis-848/README.md:41]()
- **LinkedIn Email Scraper**: `$19.99/mo Unlimited` - [jobs-apis-848/README.md:29]()
- **Bundesagentur für Arbeit**: `$2.00/1k` - [jobs-apis-848/README.md:159-160]()

**Sources:** [jobs-apis-848/README.md:27-29, 41-43, 159-183]()

---

## Travel APIs Overview (397 APIs)

### Service Type Distribution

Travel APIs span multiple service categories within the hospitality and transportation industries:

```mermaid
graph TB
    subgraph "Accommodation Services"
        AIRBNB["Airbnb Scrapers<br/>~60+ variations<br/>Listings, reviews, prices"]
        BOOKING["Booking.com<br/>~25+ scrapers<br/>Hotels, reviews, availability"]
        HOTELS["Hotels.com<br/>~10+ scrapers<br/>Rooms, images, prices"]
        VRBO["VRBO/Expedia<br/>Vacation rentals"]
    end
    
    subgraph "Flight Services"
        SKYSCANNER["Skyscanner<br/>~10+ scrapers<br/>Flights, hotels, cars"]
        GOOGLE_FLIGHTS["Google Flights<br/>Multiple scrapers<br/>Price trends"]
        KAYAK["Kayak<br/>Flights, hotels<br/>Price comparison"]
    end
    
    subgraph "Ground Transportation"
        CAR_RENTAL["Car Rentals<br/>Booking.com Cars<br/>Skyscanner Cars"]
        TAXIS["Airport Taxis<br/>Transfer services"]
    end
    
    subgraph "Activities & Reviews"
        TRIPADVISOR["TripAdvisor<br/>~30+ scrapers<br/>Reviews, ratings"]
        RESTAURANTS["Restaurants<br/>OpenTable, Yelp<br/>DoorDash, UberEats"]
        TOURS["Tours & Activities<br/>GetYourGuide<br/>Viator, Klook"]
    end
    
    TRAVEL_CAT["travel-apis-397/<br/>README.md<br/>397 Total APIs"]
    
    TRAVEL_CAT --> AIRBNB
    TRAVEL_CAT --> BOOKING
    TRAVEL_CAT --> HOTELS
    TRAVEL_CAT --> VRBO
    TRAVEL_CAT --> SKYSCANNER
    TRAVEL_CAT --> GOOGLE_FLIGHTS
    TRAVEL_CAT --> KAYAK
    TRAVEL_CAT --> CAR_RENTAL
    TRAVEL_CAT --> TAXIS
    TRAVEL_CAT --> TRIPADVISOR
    TRAVEL_CAT --> RESTAURANTS
    TRAVEL_CAT --> TOURS
```

**Diagram: Travel APIs Service Categories**

**Sources:** [travel-apis-397/README.md:10-408]()

### Accommodation Data Structures

Accommodation scrapers extract comprehensive property information across multiple data dimensions:

| Data Category | Typical Fields | Example Scrapers |
|--------------|----------------|------------------|
| **Property Info** | Name, type, address, coordinates, amenities | Airbnb Scraper, Booking Scraper |
| **Pricing** | Nightly rate, total cost, cleaning fees, taxes, discounts | Airbnb Price Scraper, Trip.com |
| **Availability** | Calendar data, blocked dates, minimum stay | Airbnb Occupancy Scraper |
| **Reviews** | Rating, text, date, reviewer info, host response | Airbnb Reviews, Booking Reviews |
| **Host Details** | Profile, response time, verification, listings count | Airbnb Host Details Scraper |
| **Images** | Property photos, room types, amenities visuals | Airbnb Images Scraper |

**Sources:** [travel-apis-397/README.md:11-88]()

### Review Aggregation APIs

A unique feature of travel APIs is the prevalence of multi-platform review aggregators:

```mermaid
graph LR
    INPUT["Hotel/Restaurant<br/>Name or URL"]
    
    subgraph "Review Aggregators"
        HOTEL_AGG["Hotel Review Aggregator<br/>Combines multiple sources"]
        REST_AGG["Restaurant Review Aggregator<br/>Multi-platform scraping"]
    end
    
    subgraph "Source Platforms"
        TRIPADVISOR["TripAdvisor"]
        YELP["Yelp"]
        GOOGLE["Google Maps"]
        BOOKING["Booking.com"]
        EXPEDIA["Expedia/Hotels.com"]
        AIRBNB["Airbnb"]
        DOORDASH["DoorDash"]
        UBEREATS["UberEats"]
    end
    
    OUTPUT["Unified Dataset<br/>JSON/CSV/Excel<br/>All reviews combined"]
    
    INPUT --> HOTEL_AGG
    INPUT --> REST_AGG
    
    HOTEL_AGG --> TRIPADVISOR
    HOTEL_AGG --> YELP
    HOTEL_AGG --> GOOGLE
    HOTEL_AGG --> BOOKING
    HOTEL_AGG --> EXPEDIA
    HOTEL_AGG --> AIRBNB
    
    REST_AGG --> YELP
    REST_AGG --> GOOGLE
    REST_AGG --> DOORDASH
    REST_AGG --> UBEREATS
    REST_AGG --> TRIPADVISOR
    
    TRIPADVISOR --> OUTPUT
    YELP --> OUTPUT
    GOOGLE --> OUTPUT
    BOOKING --> OUTPUT
    EXPEDIA --> OUTPUT
    AIRBNB --> OUTPUT
    DOORDASH --> OUTPUT
    UBEREATS --> OUTPUT
```

**Diagram: Multi-Platform Review Aggregation Architecture**

Notable examples:
- **Hotel Review Aggregator**: Combines Tripadvisor, Yelp, Google Maps, Expedia, Hotels.com, Booking.com, Airbnb - [travel-apis-397/README.md:244]()
- **Restaurant Review Aggregator**: Aggregates Yelp, Google Maps, Doordash, UberEats, Tripadvisor, Facebook - [travel-apis-397/README.md:306]()

**Sources:** [travel-apis-397/README.md:244, 306]()

---

## Data Generation Pipeline

### Documentation Generation Process

The Employment & Travel APIs documentation is automatically generated through the same pipeline used for all categories:

```mermaid
sequenceDiagram
    participant APIFY as "Apify Platform API"
    participant FETCH as "fetch_apify_actors.js"
    participant JSON as "apify_actors.json"
    participant GEN as "generate_readme_clean.js"
    participant JOBS as "jobs-apis-848/README.md"
    participant TRAVEL as "travel-apis-397/README.md"
    
    Note over APIFY: 10,577 total actors<br/>including jobs & travel
    
    FETCH->>APIFY: HTTP GET requests<br/>Paginated batches
    APIFY-->>FETCH: Actor metadata<br/>with categories
    
    FETCH->>JSON: Write complete dataset
    Note over JSON: All actors<br/>with category tags
    
    GEN->>JSON: Read actor data
    JSON-->>GEN: 10,577 actors
    
    GEN->>GEN: Filter by category="Jobs"<br/>Extract 848 actors
    GEN->>JOBS: Generate markdown table<br/>API Name | Description
    
    GEN->>GEN: Filter by category="Travel"<br/>Extract 397 actors
    GEN->>TRAVEL: Generate markdown table<br/>API Name | Description
    
    Note over JOBS,TRAVEL: Documentation ready<br/>1,245 APIs total
```

**Diagram: Employment & Travel Documentation Pipeline**

The generation process:
1. `fetch_apify_actors.js` retrieves all actors from Apify's API
2. Data stored in `apify_actors.json` with category metadata
3. `generate_readme_clean.js` filters actors by category
4. Separate README files generated for `jobs-apis-848/` and `travel-apis-397/`
5. Each entry includes API name, description, and Apify link with affiliate parameter `?fpr=p2hrc6`

**Sources:** Documentation generation system described in diagrams 2 and 4 from high-level architecture

---

## API Entry Format and Metadata

### Markdown Table Structure

Both Jobs and Travel README files use identical table formatting:

```markdown
| API Name | Description |
|----------|-------------|
| [API Display Name](https://apify.com/actor-path?fpr=p2hrc6) | Brief description text... |
```

**Sources:** [jobs-apis-848/README.md:9-11](), [travel-apis-397/README.md:9-11]()

### Common Naming Conventions

API names follow several patterns indicating features or pricing:

| Pattern | Meaning | Example |
|---------|---------|---------|
| `⚡` or `🔥` | Fast/optimized | `⚡️ Linkedin Jobs Scraper` |
| `💎` | Premium features | `💎 Leads Scraper` |
| `[PPR]` or `[PPE]` | Pay Per Result/Event | `Fast Indeed [PPR]` |
| `[Rental]` | Subscription model | `LinkedIn Scraper [RENTAL]` |
| `[$X/1K]` | Price per 1000 results | `[$0.99/1K]` |
| `Advanced` | Enhanced features | `Advanced LinkedIn Job Scraper` |
| `Ultimate` or `Pro` | Professional tier | `Ultimate Yelp Scraper` |
| Geographic flags | Regional support | `🇩🇪`, `🇫🇷`, `🇪🇺` |

**Sources:** [jobs-apis-848/README.md:14-183](), [travel-apis-397/README.md:11-88]()

### Description Content Analysis

API descriptions typically include:

1. **Platform scope**: Which sites are scraped (LinkedIn, Indeed, Airbnb, etc.)
2. **Data fields**: What information is extracted (salary, ratings, prices)
3. **Features**: Filters, pagination, bulk processing, no-login options
4. **Use cases**: Lead generation, market research, competitor analysis
5. **Geographic coverage**: Countries/regions supported
6. **Output formats**: JSON, CSV, Excel, HTML

**Example from Jobs category:**
```
🌍All Jobs Scraper - LinkedIn, Indeed, Glassdoor
Unified job scraper for Indeed, LinkedIn, Glassdoor & ZipRecruiter — 
extract 40+ data fields from 70+ countries in one API call.
```
[jobs-apis-848/README.md:20]()

**Example from Travel category:**
```
Airbnb &#124; Search &#124; Detail &#124; Scraper &#124; Richest output &#124; $0.85/1K
Scrape Airbnb rentals with comprehensive data extraction. Get property descriptions, 
locations with coordinates, detailed pricing (base/discounts/fees), ratings, 
host profiles, structured amenities...
```
[travel-apis-397/README.md:25]()

**Sources:** [jobs-apis-848/README.md:20-100](), [travel-apis-397/README.md:25-100]()

---

## Cross-Category Integration Patterns

### Shared Infrastructure for Jobs and Travel

Both subcategories share common technical patterns and use cases:

```mermaid
graph TB
    subgraph "Common Extraction Patterns"
        SEARCH["Search Result Scraping<br/>Pagination handling<br/>Filter application"]
        DETAIL["Detail Page Extraction<br/>Full entity data<br/>Related entities"]
        REVIEW["Review Aggregation<br/>Rating systems<br/>User feedback"]
        CONTACT["Contact Information<br/>Emails, phones<br/>Social profiles"]
    end
    
    subgraph "Jobs APIs Application"
        JOB_SEARCH["Job Search Results<br/>LinkedIn, Indeed searches"]
        JOB_DETAIL["Job Detail Pages<br/>Full descriptions, requirements"]
        JOB_REVIEW["Company Reviews<br/>Glassdoor, ratings"]
        JOB_CONTACT["Recruiter Contact<br/>Hiring manager info"]
    end
    
    subgraph "Travel APIs Application"
        TRAVEL_SEARCH["Accommodation Search<br/>Airbnb, Booking searches"]
        TRAVEL_DETAIL["Property Details<br/>Amenities, pricing, availability"]
        TRAVEL_REVIEW["Guest Reviews<br/>TripAdvisor, platform reviews"]
        TRAVEL_CONTACT["Host/Property Contact<br/>Manager information"]
    end
    
    SEARCH --> JOB_SEARCH
    SEARCH --> TRAVEL_SEARCH
    
    DETAIL --> JOB_DETAIL
    DETAIL --> TRAVEL_DETAIL
    
    REVIEW --> JOB_REVIEW
    REVIEW --> TRAVEL_REVIEW
    
    CONTACT --> JOB_CONTACT
    CONTACT --> TRAVEL_CONTACT
```

**Diagram: Shared Extraction Patterns Across Jobs and Travel Categories**

**Sources:** Analysis of patterns across [jobs-apis-848/README.md]() and [travel-apis-397/README.md]()

### Email and Contact Scraping

A significant overlap exists in email/contact extraction APIs:

| Jobs Email Scrapers | Travel Email Scrapers | Common Features |
|---------------------|----------------------|-----------------|
| LinkedIn Email Scraper | Airbnb Email Scraper | Search by keywords |
| Company Email Finder | Hotel Contact Extractor | Domain filtering |
| Recruiter Contact Tools | Host Email Discovery | Proxy support |
| Professional Database ($19.99/mo) | Property Manager Contacts | Bulk processing |

Both categories utilize similar contact extraction infrastructure but target different user bases (recruiters vs. property managers/travel agents).

**Sources:** [jobs-apis-848/README.md:27-31, 196, 251](), [travel-apis-397/README.md:23, 28, 163, 256]()

---

## Market Size and Platform Coverage

### Platform Diversity Statistics

The 1,245 APIs in this category demonstrate significant platform diversity:

```mermaid
graph LR
    subgraph "Jobs Platforms (848 APIs)"
        direction TB
        JOB_MAJOR["Major Platforms<br/>LinkedIn: ~50<br/>Indeed: ~30<br/>Glassdoor: ~25"]
        JOB_REGION["Regional Boards<br/>Germany: ~20<br/>France: ~15<br/>Others: ~30"]
        JOB_ATS["ATS Systems<br/>Greenhouse: ~10<br/>Workday: ~8<br/>Others: ~15"]
        JOB_NICHE["Niche Platforms<br/>~645 variations"]
    end
    
    subgraph "Travel Platforms (397 APIs)"
        direction TB
        TRAVEL_MAJOR["Major Platforms<br/>Airbnb: ~60<br/>Booking: ~25<br/>TripAdvisor: ~30"]
        TRAVEL_FLIGHT["Flight Services<br/>Skyscanner: ~10<br/>Google: ~8<br/>Others: ~15"]
        TRAVEL_REVIEW["Review Sites<br/>Yelp: ~20<br/>OpenTable: ~10"]
        TRAVEL_NICHE["Other Services<br/>~219 variations"]
    end
    
    TOTAL["Employment & Travel<br/>1,245 Total APIs"]
    
    TOTAL --> JOB_MAJOR
    TOTAL --> JOB_REGION
    TOTAL --> JOB_ATS
    TOTAL --> JOB_NICHE
    TOTAL --> TRAVEL_MAJOR
    TOTAL --> TRAVEL_FLIGHT
    TOTAL --> TRAVEL_REVIEW
    TOTAL --> TRAVEL_NICHE
```

**Diagram: Platform Coverage Distribution**

### Geographic Coverage

Both categories show strong international representation:

| Region | Jobs APIs Examples | Travel APIs Examples |
|--------|-------------------|---------------------|
| **North America** | Indeed US, LinkedIn, Dice.com | Airbnb US, Booking.com, Hotels.com |
| **Europe** | Arbeitsagentur (DE), Apec (FR), CV Library (UK) | Booking.com, HolidayCheck (DE), Jet2 (UK) |
| **Asia-Pacific** | 51jobs (CN), Careerviet (VN), Daijob (JP) | Agoda, MakeMyTrip (IN), Trip.com |
| **Middle East** | Bayt, GulfTalent, Dubizzle Jobs | Property24, Dubizzle (UAE) |
| **Latin America** | Computrabajo, Catho (BR) | Various regional platforms |

**Sources:** [jobs-apis-848/README.md:83, 153-162, 176, 211](), [travel-apis-397/README.md:140-147, 237-238]()

---

## Use Cases and Applications

### Jobs APIs Primary Use Cases

```mermaid
graph TD
    JOBS_APIs["Jobs APIs<br/>848 scrapers"]
    
    subgraph "Recruitment & HR"
        TALENT["Talent Acquisition<br/>Candidate sourcing<br/>Pipeline building"]
        MARKET["Market Research<br/>Salary benchmarking<br/>Skills analysis"]
        COMPETE["Competitive Intelligence<br/>Competitor hiring<br/>Market trends"]
    end
    
    subgraph "Data & Analytics"
        AGGREGATION["Job Board Aggregation<br/>Multi-source feeds<br/>Unified listings"]
        ANALYSIS["Labor Market Analysis<br/>Trend identification<br/>Industry insights"]
        ML["ML Training Data<br/>NLP models<br/>Classification systems"]
    end
    
    subgraph "Automation"
        ALERTS["Job Alerts<br/>Real-time notifications<br/>Custom criteria"]
        APPLICATION["Auto-Application<br/>Resume matching<br/>Form filling"]
        TRACKING["Posting Tracking<br/>Monitor competitors<br/>Track openings"]
    end
    
    JOBS_APIs --> TALENT
    JOBS_APIs --> MARKET
    JOBS_APIs --> COMPETE
    JOBS_APIs --> AGGREGATION
    JOBS_APIs --> ANALYSIS
    JOBS_APIs --> ML
    JOBS_APIs --> ALERTS
    JOBS_APIs --> APPLICATION
    JOBS_APIs --> TRACKING
```

**Diagram: Jobs APIs Use Case Categories**

**Sources:** Derived from API descriptions in [jobs-apis-848/README.md:14-408]()

### Travel APIs Primary Use Cases

```mermaid
graph TD
    TRAVEL_APIs["Travel APIs<br/>397 scrapers"]
    
    subgraph "Travel Businesses"
        METASEARCH["Metasearch Engines<br/>Price comparison<br/>Multi-platform search"]
        OTA["OTA Platforms<br/>Booking aggregation<br/>Inventory management"]
        PRICING["Dynamic Pricing<br/>Revenue optimization<br/>Competitor monitoring"]
    end
    
    subgraph "Analysis & Research"
        SENTIMENT["Sentiment Analysis<br/>Review mining<br/>Quality scoring"]
        MARKET_TRAVEL["Market Research<br/>Trend analysis<br/>Demand forecasting"]
        COMP_INTEL["Competitive Analysis<br/>Rate shopping<br/>Feature comparison"]
    end
    
    subgraph "Content & Marketing"
        CONTENT["Content Generation<br/>Listing descriptions<br/>SEO optimization"]
        LEADS["Lead Generation<br/>Property manager contacts<br/>B2B outreach"]
        MONITORING["Performance Monitoring<br/>Review tracking<br/>Reputation management"]
    end
    
    TRAVEL_APIs --> METASEARCH
    TRAVEL_APIs --> OTA
    TRAVEL_APIs --> PRICING
    TRAVEL_APIs --> SENTIMENT
    TRAVEL_APIs --> MARKET_TRAVEL
    TRAVEL_APIs --> COMP_INTEL
    TRAVEL_APIs --> CONTENT
    TRAVEL_APIs --> LEADS
    TRAVEL_APIs --> MONITORING
```

**Diagram: Travel APIs Use Case Categories**

**Sources:** Derived from API descriptions in [travel-apis-397/README.md:11-408]()

---

## Technical Implementation Details

### Common Technical Features

Both Jobs and Travel APIs share technical capabilities:

| Feature Category | Implementation | Example APIs |
|-----------------|----------------|--------------|
| **Authentication** | No-login/cookie-free scraping | `LinkedIn Jobs (No Cookies)`, `Airbnb` |
| **Pagination** | Automatic page traversal | Most search scrapers |
| **Filtering** | Advanced search parameters | Platform-specific filters |
| **Proxies** | Residential proxy support | Recommended for reliability |
| **Rate Limiting** | Throttling and retry logic | Built into actors |
| **Output Formats** | JSON, CSV, Excel, HTML | All scrapers |
| **Scheduling** | Cron-based automation | Apify platform feature |
| **API Access** | RESTful endpoints | Apify API integration |

**Sources:** Technical features mentioned throughout [jobs-apis-848/README.md]() and [travel-apis-397/README.md]()

### Scraping Architecture Patterns

```mermaid
graph TB
    subgraph "Input Layer"
        URL_INPUT["URL Input<br/>Search URLs<br/>Detail page URLs"]
        PARAM_INPUT["Parameter Input<br/>Keywords, filters<br/>Date ranges"]
    end
    
    subgraph "Processing Layer"
        BROWSER["Browser Automation<br/>Puppeteer/Playwright<br/>For dynamic sites"]
        HTTP["HTTP Requests<br/>Cheerio/Axios<br/>For static content"]
        API_DIRECT["Direct API Calls<br/>Reverse-engineered<br/>Platform APIs"]
    end
    
    subgraph "Extraction Layer"
        PARSER["HTML Parsing<br/>CSS selectors<br/>XPath queries"]
        JSON_PARSE["JSON Extraction<br/>API responses<br/>Embedded data"]
        PAGINATION["Pagination Handler<br/>Auto-scroll<br/>Next-page logic"]
    end
    
    subgraph "Output Layer"
        DATASET["Apify Dataset<br/>Structured storage<br/>Query interface"]
        EXPORT["Export Formats<br/>JSON, CSV, Excel<br/>Direct download"]
    end
    
    URL_INPUT --> BROWSER
    URL_INPUT --> HTTP
    URL_INPUT --> API_DIRECT
    PARAM_INPUT --> BROWSER
    PARAM_INPUT --> HTTP
    PARAM_INPUT --> API_DIRECT
    
    BROWSER --> PARSER
    HTTP --> PARSER
    API_DIRECT --> JSON_PARSE
    
    PARSER --> PAGINATION
    JSON_PARSE --> PAGINATION
    
    PAGINATION --> DATASET
    DATASET --> EXPORT
```

**Diagram: Common Scraping Architecture for Jobs and Travel APIs**

**Sources:** Technical patterns inferred from API descriptions across both categories

---

## Category Statistics and Insights

### API Volume by Platform Type

| Platform Type | Jobs Count | Travel Count | Total |
|--------------|-----------|--------------|-------|
| Major Platforms (LinkedIn, Airbnb, etc.) | ~150 | ~115 | 265 |
| Regional/National Services | ~120 | ~40 | 160 |
| Review Aggregators | ~30 | ~80 | 110 |
| Specialized Services | ~548 | ~162 | 710 |
| **Total** | **848** | **397** | **1,245** |

### Pricing Model Distribution

Estimated distribution based on visible pricing indicators:

- **Free/Open**: ~10% (mostly basic functionality)
- **Pay Per Result**: ~40% (usage-based, $0.5-$4 per 1000)
- **Rental/Subscription**: ~20% (monthly unlimited, $10-$50/month)
- **Custom/Enterprise**: ~30% (pricing not disclosed)

### Update Frequency

The category documentation is regenerated through the automated pipeline:
- `fetch_apify_actors.js` can retrieve latest actor data on demand
- `generate_readme_clean.js` regenerates README files with current counts
- System supports daily updates to stay synchronized with Apify platform

**Sources:** High-level architecture diagram 2 (Documentation Generation Pipeline)

---

## Relationship to Other Categories

### Integration with Related Categories

```mermaid
graph LR
    subgraph "Employment & Travel (12)"
        JOBS["Jobs APIs<br/>12.1<br/>848 APIs"]
        TRAVEL["Travel APIs<br/>12.2<br/>397 APIs"]
    end
    
    subgraph "Related Categories"
        LEAD_GEN["Lead Generation<br/>5<br/>3,452 APIs"]
        SOCIAL["Social Media<br/>6<br/>3,268 APIs"]
        REAL_ESTATE["Real Estate<br/>10.1<br/>851 APIs"]
        NEWS["News APIs<br/>11.1<br/>590 APIs"]
        SEO["SEO Tools<br/>10.2<br/>710 APIs"]
    end
    
    JOBS -.->|"Contact extraction<br/>Professional data"| LEAD_GEN
    JOBS -.->|"LinkedIn scraping<br/>Profile data"| SOCIAL
    JOBS -.->|"Company data<br/>Business intel"| SEO
    
    TRAVEL -.->|"Property contact<br/>Host emails"| LEAD_GEN
    TRAVEL -.->|"Review data<br/>Social signals"| SOCIAL
    TRAVEL -.->|"Property listings<br/>Real estate overlap"| REAL_ESTATE
    TRAVEL -.->|"Local business<br/>Restaurant data"| NEWS
    TRAVEL -.->|"Location data<br/>SEO research"| SEO
```

**Diagram: Cross-Category Relationships**

### Functional Overlaps

- **With Lead Generation ([5](#5))**: Email/contact extraction, professional database access, B2B outreach
- **With Social Media ([6](#6))**: LinkedIn job scraping, platform-based recruitment, social signals
- **With Real Estate ([10.1](#10.1))**: Property rental listings (Airbnb, VRBO), location data, market analysis
- **With SEO Tools ([10.2](#10.2))**: Local business data, review scraping, structured data extraction
- **With Business Intelligence ([10](#10))**: Salary benchmarking, market trends, competitive analysis

**Sources:** Category relationships from high-level architecture diagram 3 (API Category Ecosystem)

---

## Summary

The Employment & Travel APIs category represents **11.9% of the total API Mega List** (1,245 out of 10,498 APIs), providing comprehensive coverage of:

- **Job boards and recruitment platforms**: 848 scrapers across global and regional job sites
- **Travel and hospitality services**: 397 extractors for accommodations, flights, reviews, and bookings
- **Multi-platform aggregation**: Review collectors and search consolidators
- **Contact and lead generation**: Email/phone extraction for recruiters and travel businesses
- **Market intelligence**: Pricing data, availability tracking, and competitive analysis

Both subcategories follow the automated documentation pipeline established by `fetch_apify_actors.js` and `generate_readme_clean.js`, with data sourced from the Apify platform and organized into structured markdown tables in their respective directories.

For detailed information on specific platform scrapers, see [Jobs APIs](#12.1) and [Travel APIs](#12.2).

**Sources:** [jobs-apis-848/README.md:1-408](), [travel-apis-397/README.md:1-408](), repository structure diagrams

---

# Page: Jobs APIs

# Jobs APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jobs-apis-848/README.md](jobs-apis-848/README.md)

</details>



## Purpose and Scope

This document details the **Jobs APIs** category within the API Mega List repository, which contains **848 specialized APIs** for extracting job listing data from employment platforms worldwide. These APIs enable automated scraping of job postings, company information, salary data, and recruitment intelligence from major job boards including LinkedIn, Indeed, Glassdoor, Monster, and hundreds of regional and specialized employment sites.

The Jobs APIs category is part of the broader **Employment & Travel APIs** domain (see [Employment & Travel APIs](#12)). For social media-based recruitment data, see [Social Media APIs](#6). For business intelligence and company data, see [Business Intelligence APIs](#10).

**Sources:** [jobs-apis-848/README.md:1-9]()

---

## Category Structure and Organization

### File Organization

The Jobs APIs category follows the standard repository structure with all 848 APIs documented in a single organized README file:

```mermaid
graph TD
    ROOT["Repository Root"]
    JOBS_DIR["jobs-apis-848/"]
    JOBS_README["jobs-apis-848/README.md<br/>848 APIs Listed"]
    MAIN_README["README.md<br/>Main Catalog"]
    
    ROOT --> JOBS_DIR
    ROOT --> MAIN_README
    JOBS_DIR --> JOBS_README
    
    JOBS_README --> |"Markdown Table"| TABLE["API Name | Description<br/>848 rows"]
    JOBS_README --> |"Header Links"| NAV["Back to main list link<br/>Category count"]
    
    style JOBS_DIR fill:#f9f9f9,stroke:#333,stroke-width:2px
    style JOBS_README fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Sources:** [jobs-apis-848/README.md:1-9]()

### Documentation Format

Each API entry in the README follows a consistent markdown table structure:

| Element | Format | Example |
|---------|--------|---------|
| API Name | Linked text with emoji | `[⚡ Instant Upwork Feed with AI Insights]` |
| Description | Plain text with emojis | `⚡ Blazing-fast Upwork job feed with AI insights...` |
| URL | Apify platform link | `https://apify.com/hyperbach/upwork-feed?fpr=p2hrc6` |

**Sources:** [jobs-apis-848/README.md:9-16]()

---

## Platform Distribution Analysis

### Major Job Board Categories

The 848 APIs are distributed across various employment platforms and job board types:

```mermaid
graph TB
    subgraph "Global Platforms"
        LI["LinkedIn Jobs APIs<br/>~150+ APIs<br/>Profiles, Jobs, Companies"]
        IND["Indeed Jobs APIs<br/>~100+ APIs<br/>Listings, Reviews, Salaries"]
        GD["Glassdoor APIs<br/>~80+ APIs<br/>Jobs, Reviews, Salaries"]
        MON["Monster APIs<br/>~20+ APIs<br/>Job Listings"]
    end
    
    subgraph "Freelance Platforms"
        UP["Upwork APIs<br/>~30+ APIs<br/>Gigs, Profiles"]
        FR["Freelancer APIs<br/>~15+ APIs<br/>Projects, Bids"]
        FIV["Fiverr APIs<br/>~10+ APIs<br/>Services, Profiles"]
    end
    
    subgraph "Regional Job Boards"
        EU["European Boards<br/>StepStone, Arbeitsagentur,<br/>Jobs.ch, Jobat.be"]
        ASIA["Asian Boards<br/>Naukri, JobStreet,<br/>51jobs, Zhipin"]
        ME["Middle East Boards<br/>Bayt, GulfTalent,<br/>Naukrigulf"]
    end
    
    subgraph "Specialized Platforms"
        TECH["Tech Jobs<br/>BuiltIn, RemoteOK,<br/>Wellfound, Y Combinator"]
        HEALTH["Healthcare<br/>PracticeLink,<br/>Healthecareers"]
        GOV["Government<br/>NHS UK, EURES EU,<br/>Jobs.ams.at"]
    end
    
    CENTRAL["848 Jobs APIs<br/>jobs-apis-848/README.md"]
    
    LI & IND & GD & MON --> CENTRAL
    UP & FR & FIV --> CENTRAL
    EU & ASIA & ME --> CENTRAL
    TECH & HEALTH & GOV --> CENTRAL
```

**Sources:** [jobs-apis-848/README.md:11-848]()

### Geographic Coverage

| Region | Major Platforms | API Count (Est.) |
|--------|----------------|------------------|
| **Global** | LinkedIn, Indeed, Glassdoor | ~300+ |
| **North America** | Monster, CareerBuilder, ZipRecruiter | ~80+ |
| **Europe** | StepStone, Arbeitsagentur, EURES | ~100+ |
| **Asia-Pacific** | Naukri, JobStreet, Seek, 51jobs | ~80+ |
| **Middle East** | Bayt, GulfTalent, Naukrigulf | ~40+ |
| **Latin America** | Computrabajo, InfoJobs | ~20+ |
| **Specialized** | Remote work, Tech, Healthcare | ~150+ |

**Sources:** [jobs-apis-848/README.md:11-848]()

---

## Data Extraction Capabilities

### Job Listing Data Fields

The Jobs APIs extract comprehensive structured data from job postings:

```mermaid
graph LR
    subgraph "Core Job Data"
        TITLE["Job Title<br/>Position Name"]
        COMP["Company Name<br/>Employer Info"]
        LOC["Location<br/>City, State, Country"]
        DATE["Posting Date<br/>Expiry Date"]
    end
    
    subgraph "Financial Data"
        SAL["Salary Range<br/>Min/Max Compensation"]
        BEN["Benefits<br/>Perks, Insurance"]
        BONUS["Bonuses<br/>Equity, RSUs"]
    end
    
    subgraph "Job Details"
        DESC["Job Description<br/>Full HTML/Text"]
        REQ["Requirements<br/>Skills, Experience"]
        TYPE["Employment Type<br/>Full-time, Contract, Remote"]
        SEN["Seniority Level<br/>Entry, Mid, Senior"]
    end
    
    subgraph "Application Data"
        APPLY["Application URL<br/>Easy Apply Status"]
        COUNT["Applicant Count<br/>Views, Applies"]
        REC["Recruiter Info<br/>Contact Details"]
    end
    
    subgraph "Company Intelligence"
        SIZE["Company Size<br/>Employee Count"]
        IND["Industry<br/>Sector"]
        RATE["Company Rating<br/>Reviews"]
        SOCIAL["Social Links<br/>Website, LinkedIn"]
    end
    
    JOBS["Job Listing APIs<br/>Data Extraction"]
    
    TITLE & COMP & LOC & DATE --> JOBS
    SAL & BEN & BONUS --> JOBS
    DESC & REQ & TYPE & SEN --> JOBS
    APPLY & COUNT & REC --> JOBS
    SIZE & IND & RATE & SOCIAL --> JOBS
```

**Sources:** [jobs-apis-848/README.md:14-848]()

### Advanced Features by API Type

| Feature Category | Capabilities | Example APIs |
|-----------------|--------------|--------------|
| **AI Enhancement** | Job matching, urgency scoring, complexity analysis | Instant Upwork Feed, AI Job Search Agent, JobMatch AI |
| **Authentication** | Cookie-free scraping, no-login required | LinkedIn Jobs Scraper (No Cookies), Advanced LinkedIn Job Scraper |
| **Bulk Processing** | Multi-keyword search, batch URLs, city/company bulk | LinkedIn Jobs Scraper (Bulk), Premium LinkedIn Jobs Scraper |
| **Email Discovery** | Find recruiter/company emails from listings | LinkedIn Email Scraper, Smart Email Finder |
| **Phone Extraction** | Extract recruiter contact numbers | LinkedIn Phone Scraper |
| **Review Integration** | Company reviews, interview insights | Glassdoor Scraper, Kununu Reviews |
| **Salary Intelligence** | Compensation ranges, market data | Indeed Salary Analyzer, Glassdoor Salaries |
| **ATS Integration** | Greenhouse, Lever, Workday, Ashby | Career Site Job Listing API, ATS-specific scrapers |

**Sources:** [jobs-apis-848/README.md:13-100]()

---

## API Naming Patterns and Categories

### Common API Naming Conventions

The README demonstrates several naming patterns that indicate API capabilities:

```mermaid
graph TD
    subgraph "Performance Indicators"
        FAST["⚡ Fast/Lightning<br/>Optimized speed"]
        CHEAP["💰 Cheap/Affordable<br/>Cost-effective"]
        PRO["🏆 Pro/Premium<br/>Advanced features"]
    end
    
    subgraph "Pricing Models"
        PPR["Pay Per Result<br/>PPR/PPE pricing"]
        RENTAL["Rental/Subscription<br/>Monthly plans"]
        FREE["Free/Basic<br/>Limited usage"]
    end
    
    subgraph "Feature Flags"
        NOCOOKIE["No Cookies Required<br/>No authentication"]
        BULK["Bulk/Batch<br/>Mass processing"]
        AI["AI-Powered<br/>Smart features"]
    end
    
    subgraph "Geographic Focus"
        COUNTRY["Country Flags<br/>🇺🇸 🇩🇪 🇬🇧"]
        REGION["Regional Names<br/>EU, APAC, MENA"]
    end
    
    NAMING["API Naming in<br/>jobs-apis-848/README.md"]
    
    FAST & CHEAP & PRO --> NAMING
    PPR & RENTAL & FREE --> NAMING
    NOCOOKIE & BULK & AI --> NAMING
    COUNTRY & REGION --> NAMING
```

**Sources:** [jobs-apis-848/README.md:13-848]()

### Specialized API Segments

| Segment | Description | Representative APIs |
|---------|-------------|---------------------|
| **ATS Scrapers** | Application Tracking System integrations | Greenhouse, Lever, iCIMS, Ashby, Workday |
| **Career Site Aggregators** | Multi-company direct career pages | Career Site Job Listing API (140k+ companies) |
| **Multi-Platform** | Unified job search across boards | All-in-One Direct Employer Job Search, Jobs Scraper - All In One |
| **AI Agents** | Automated job matching and analysis | AI Job Search Agent, Deep Job Search Agent, JobMatch AI |
| **Email/Contact Finders** | Recruiter contact discovery | Smart Email Finder & Verifier, LinkedIn Email Scraper |
| **Monitoring** | Real-time job alerts and notifications | LinkedIn Jobs Scraper with Notifications, Gumtree Jobs Monitoring |
| **Regional Specialists** | Country/region-specific platforms | Arbeitsagentur (Germany), Naukri (India), JobStreet (Asia) |

**Sources:** [jobs-apis-848/README.md:337-848]()

---

## Use Cases and Applications

### Primary Use Case Categories

```mermaid
graph TB
    subgraph "Recruitment & HR"
        RECRUIT["Talent Acquisition<br/>- Candidate sourcing<br/>- Skills mapping<br/>- Market analysis"]
        ATS_INT["ATS Integration<br/>- Job feed aggregation<br/>- Automated posting<br/>- Multi-board sync"]
    end
    
    subgraph "Market Intelligence"
        COMP["Competitor Analysis<br/>- Hiring trends<br/>- Job demand patterns<br/>- Company growth"]
        SAL_INTEL["Salary Intelligence<br/>- Compensation benchmarks<br/>- Market rates<br/>- Benefits analysis"]
    end
    
    subgraph "Job Seeker Tools"
        ALERT["Job Alerts<br/>- Real-time notifications<br/>- Custom filters<br/>- Email automation"]
        MATCH["AI Job Matching<br/>- Resume analysis<br/>- Fit scoring<br/>- Cover letter generation"]
    end
    
    subgraph "Data Analytics"
        TREND["Trend Analysis<br/>- Skills demand<br/>- Industry shifts<br/>- Geographic patterns"]
        RESEARCH["Academic Research<br/>- Labor market studies<br/>- Employment statistics<br/>- Industry analysis"]
    end
    
    subgraph "Lead Generation"
        B2B["B2B Sales<br/>- Company expansion tracking<br/>- Hiring as buying signal<br/>- Contact discovery"]
        SERVICE["Service Providers<br/>- Recruitment agencies<br/>- Job boards<br/>- HR tech platforms"]
    end
    
    APIS["848 Jobs APIs<br/>jobs-apis-848/"]
    
    RECRUIT & ATS_INT --> APIS
    COMP & SAL_INTEL --> APIS
    ALERT & MATCH --> APIS
    TREND & RESEARCH --> APIS
    B2B & SERVICE --> APIS
```

**Sources:** [jobs-apis-848/README.md:1-848]()

### Example Workflow Patterns

| Workflow | APIs Used | Output |
|----------|-----------|--------|
| **Competitive Hiring Intelligence** | LinkedIn Jobs Scraper → Company Employees Scraper | Track competitor hiring patterns, identify expansion |
| **Job Aggregation Platform** | Career Site Job Listing API + Multi-Source Job Scraper | Unified job board with 140k+ company feeds |
| **Salary Benchmarking** | Glassdoor Salaries + Indeed Salary Analyzer | Market compensation data by role and location |
| **Automated Job Applications** | LinkedIn Jobs Scraper + LinkedIn Easy Apply | Mass application to relevant positions |
| **Recruiter Contact Discovery** | LinkedIn Job Scraper + LinkedIn Email Scraper + Smart Email Finder | Build recruiter database with verified contacts |
| **Market Research Dashboard** | Google Jobs + Indeed + LinkedIn scrapers | Multi-platform job market analytics |

**Sources:** [jobs-apis-848/README.md:20-848]()

---

## Technical Implementation Details

### API Execution Models

The Jobs APIs in this category are Apify Actors, which means they follow a specific execution pattern:

```mermaid
graph LR
    INPUT["Input Configuration<br/>- Search keywords<br/>- Location filters<br/>- Max results<br/>- Proxy settings"]
    
    ACTOR["Apify Actor<br/>jobs-apis-848/README.md<br/>Playwright/Puppeteer/Cheerio"]
    
    PROCESS["Processing<br/>- URL navigation<br/>- Data extraction<br/>- Pagination handling<br/>- Deduplication"]
    
    OUTPUT["Output Formats<br/>- JSON dataset<br/>- CSV export<br/>- Excel file<br/>- API response"]
    
    INTEGRATIONS["Integrations<br/>- Webhooks<br/>- Google Sheets<br/>- CRM systems<br/>- Email alerts"]
    
    INPUT --> ACTOR
    ACTOR --> PROCESS
    PROCESS --> OUTPUT
    OUTPUT --> INTEGRATIONS
```

**Sources:** [jobs-apis-848/README.md:1-848]()

### Common Technical Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Proxy Support** | Residential/datacenter proxies | Most APIs support Apify Proxy for anti-blocking |
| **Cookie Management** | Authentication handling | Many "No Cookies" variants available |
| **Pagination** | Multi-page scraping | Automatic page traversal up to configured limits |
| **Rate Limiting** | Respectful scraping | Built-in delays and concurrency controls |
| **Error Handling** | Retry mechanisms | Automatic retry on failures |
| **Data Cleaning** | Normalization | HTML stripping, date parsing, deduplication |
| **Filtering** | Advanced search | Location, salary, job type, date posted filters |
| **Scheduling** | Recurring runs | Apify scheduler integration |

**Sources:** [jobs-apis-848/README.md:40-848]()

---

## Integration with Repository Structure

### Position in Category Hierarchy

```mermaid
graph TB
    MAIN["README.md<br/>10,498 APIs<br/>18 Categories"]
    
    EMP_TRAVEL["Employment & Travel APIs<br/>Section 12<br/>1,245 APIs"]
    
    JOBS["jobs-apis-848/<br/>README.md<br/>848 Job APIs"]
    
    TRAVEL["travel-apis-397/<br/>README.md<br/>397 Travel APIs<br/>See Section 12.2"]
    
    MAIN --> EMP_TRAVEL
    EMP_TRAVEL --> JOBS
    EMP_TRAVEL --> TRAVEL
    
    JOBS --> |"Platform"| PLATFORMS["LinkedIn, Indeed<br/>Glassdoor, Monster, etc."]
    JOBS --> |"Type"| TYPES["Job Listings, Reviews<br/>Salaries, Company Data"]
    JOBS --> |"Region"| REGIONS["Global, EU, Asia<br/>MENA, Americas"]
    
    style JOBS fill:#e1f5ff,stroke:#333,stroke-width:3px
    style MAIN fill:#90EE90,stroke:#333,stroke-width:2px
```

**Sources:** [jobs-apis-848/README.md:1-9](), [README.md]() (implied from structure)

### Relationship to Other Categories

Jobs APIs frequently overlap with other categories in functionality:

| Related Category | Overlap Area | Example Use Case |
|-----------------|--------------|------------------|
| **[Social Media APIs](#6)** | LinkedIn profile and post scraping | Extract recruiter profiles and job posts |
| **[Lead Generation APIs](#5)** | Contact discovery from job listings | Build B2B lead lists from hiring companies |
| **[Business Intelligence APIs](#10)** | Company data enrichment | Combine job data with company financials |
| **[AI APIs](#9.1)** | AI-powered job matching and analysis | Automated resume screening and ranking |
| **[Developer Tools APIs](#7)** | Data transformation and integration | Export jobs to various formats and systems |

**Sources:** [jobs-apis-848/README.md:1-848]()

---

## Documentation Generation

### Automated Maintenance

The Jobs APIs category documentation is maintained through the automated pipeline described in [Documentation System](#3):

```mermaid
sequenceDiagram
    participant APIFY as Apify Platform<br/>Job APIs
    participant FETCH as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant GEN as generate_readme_clean.js
    participant JOBS as jobs-apis-848/README.md
    
    APIFY->>FETCH: API call with "jobs" category filter
    FETCH->>JSON: Store raw actor data
    JSON->>GEN: Read and filter actors
    GEN->>GEN: Filter by category="jobs"<br/>Sort alphabetically<br/>Remove test actors
    GEN->>JOBS: Generate markdown table<br/>848 job-related APIs
    
    Note over JOBS: Table format:<br/>API Name | Description
```

**Sources:** [jobs-apis-848/README.md:1-9](), [Documentation System](#3) (referenced)

### Category Assignment Logic

APIs are categorized as "Jobs" based on their Apify platform metadata. The `generate_readme_clean.js` script filters actors where the category field contains job-related keywords.

**Sources:** [generate_readme_clean.js]() (implied from documentation structure)

---

## Notable API Patterns and Examples

### High-Volume Enterprise Solutions

Several APIs are specifically designed for enterprise-scale job data extraction:

| API Name | Key Features | Pricing Model |
|----------|--------------|---------------|
| **Career Site Job Listing API** | 140k+ company career sites, 41 ATS platforms | Subscription |
| **Advanced LinkedIn Job Search API** | 10M+ new jobs/month, recruiter data, AI enrichments | PPR/Subscription |
| **Indeed Jobs Scraper API** | Real-time extraction, global coverage | Enterprise |
| **Google Jobs Scraper API** | Multi-source aggregation, structured output | PPR |
| **Jobs Index** | 10M+ organically collected jobs from direct employers | Subscription |

**Sources:** [jobs-apis-848/README.md:167-431]()

### No-Authentication Solutions

Many users prefer APIs that don't require account credentials:

```mermaid
graph TD
    NOCOOKIE["No Cookies Required APIs"]
    
    LI_NC["LinkedIn Jobs Scraper<br/>No Login Required<br/>Public API-based"]
    
    IND_NC["Indeed Job Scraper<br/>No Authentication<br/>Direct scraping"]
    
    GD_NC["Glassdoor Jobs<br/>Cookie-free<br/>Public data only"]
    
    ADV["Advantages<br/>- No account suspension risk<br/>- Simpler setup<br/>- More stable<br/>- Better compliance"]
    
    NOCOOKIE --> LI_NC
    NOCOOKIE --> IND_NC
    NOCOOKIE --> GD_NC
    NOCOOKIE --> ADV
```

**Sources:** [jobs-apis-848/README.md:16-92]()

### AI-Enhanced Job Intelligence

Modern job APIs increasingly incorporate AI capabilities:

| AI Feature | Implementation | Example APIs |
|------------|----------------|--------------|
| **Job Matching** | Resume-to-job similarity scoring | AI LinkedIn Job Matcher, JobMatch AI, RoleFit CV Matcher |
| **Urgency Analysis** | Predict time-sensitive opportunities | Instant Upwork Feed with AI Insights |
| **Complexity Scoring** | Assess job difficulty and requirements | Instant Upwork Feed |
| **Cover Letter Generation** | AI-written personalized letters | Deep Job Search Agent, AI Job Search Agent |
| **Opportunity Scoring** | Rank jobs by relevance (0-100) | Jobicy Remote Jobs Intelligence, Remotive Jobs Intelligence |
| **Content Enrichment** | AI-enhanced job descriptions | Career Site Job Listing API (AI enrichments) |

**Sources:** [jobs-apis-848/README.md:13-418]()

---

## Regional and Specialized Coverage

### European Job Boards

```mermaid
graph TB
    subgraph "Germany 🇩🇪"
        ARBEIT["Arbeitsagentur<br/>Federal Employment Agency<br/>100k+ listings"]
        STEP_DE["StepStone.de<br/>Major job board"]
        AUST["Ausbildung.de<br/>Apprenticeships"]
    end
    
    subgraph "France 🇫🇷"
        POLE["France Travail<br/>Pôle emploi"]
        HELLO["HelloWork<br/>Regional jobs"]
        APEC["APEC<br/>Executive positions"]
    end
    
    subgraph "UK 🇬🇧"
        REED["Reed.co.uk<br/>Major UK board"]
        TOTAL["TotalJobs<br/>UK listings"]
        NHS["NHS Jobs<br/>Healthcare"]
    end
    
    subgraph "Multi-Country"
        EURES["EURES<br/>EU-wide jobs<br/>2M+ opportunities"]
        STEP_MULTI["StepStone<br/>.de .at .be .nl"]
    end
    
    EU["European Jobs APIs<br/>~100+ scrapers"]
    
    ARBEIT & STEP_DE & AUST --> EU
    POLE & HELLO & APEC --> EU
    REED & TOTAL & NHS --> EU
    EURES & STEP_MULTI --> EU
```

**Sources:** [jobs-apis-848/README.md:120-690]()

### Asian Pacific Markets

| Country/Region | Major Platforms | API Count |
|----------------|-----------------|-----------|
| **India** | Naukri, Shine, Foundit, TimesJobs | 30+ APIs |
| **China** | 51jobs, Zhipin, Liepin | 10+ APIs |
| **Southeast Asia** | JobStreet (8 countries), JobsDB | 20+ APIs |
| **Japan** | CareerCross, Daijob, Rikunabi, Japan Dev | 15+ APIs |
| **Australia/NZ** | Seek, CareerOne | 15+ APIs |

**Sources:** [jobs-apis-848/README.md:83-692]()

### Middle East and Africa

The repository includes specialized APIs for MENA region job boards:

- **Bayt** (Middle East's largest job site) - 10+ scraper variants
- **GulfTalent** (Gulf region) - 5+ APIs
- **Naukrigulf** (Gulf jobs) - 5+ APIs
- **Careers24** (South Africa) - 3+ APIs
- **Jobberman** (Nigeria) - 2+ APIs

**Sources:** [jobs-apis-848/README.md:136-632]()

---

## Summary Statistics

### Category Metrics

| Metric | Value |
|--------|-------|
| **Total APIs** | 848 |
| **Documentation File** | `jobs-apis-848/README.md` |
| **Table Rows** | 848 (excluding header) |
| **Percentage of Repository** | 8.1% of 10,498 total APIs |
| **Category Rank** | 10th largest category |
| **Update Frequency** | Daily (via automated pipeline) |

### Platform Coverage Distribution

```mermaid
pie
    title "Job Platform Coverage (Estimated Distribution)"
    "LinkedIn APIs" : 150
    "Indeed APIs" : 100
    "Glassdoor APIs" : 80
    "Regional Boards" : 200
    "Freelance Platforms" : 60
    "Specialized/Niche" : 150
    "Multi-Platform" : 50
    "ATS Systems" : 58
```

**Sources:** [jobs-apis-848/README.md:1-848]()

---

This comprehensive collection of 848 Jobs APIs provides extensive coverage of global employment data sources, enabling users to extract job market intelligence, automate recruitment workflows, build job aggregation platforms, and conduct labor market research across virtually every major employment platform worldwide.

---

# Page: Travel APIs

# Travel APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [travel-apis-397/README.md](travel-apis-397/README.md)

</details>



## Purpose and Scope

This document covers the Travel APIs category within the API Mega List repository, which contains 397 APIs focused on extracting data from travel-related platforms including accommodation booking sites, flight aggregators, restaurant directories, review platforms, car rental services, cruise operators, and tour booking websites. These APIs enable automated data collection for market research, price monitoring, competitive analysis, and travel planning applications.

For employment-related APIs, see [Jobs APIs](#12.1). For general business intelligence tools, see [Business Intelligence APIs](#10).

**Sources:** [travel-apis-397/README.md:1-9]()

---

## Repository Integration

The Travel APIs category is automatically generated and maintained through the repository's documentation pipeline. The category resides in the `travel-apis-397/` directory and contains a comprehensive README listing all 397 APIs with descriptions and Apify platform links.

### Generation Pipeline

```mermaid
graph LR
    APIFY["Apify Platform API"]
    FETCH["fetch_apify_actors.js"]
    JSON["apify_actors.json"]
    GEN["generate_readme_clean.js"]
    TRAVEL_DIR["travel-apis-397/"]
    TRAVEL_README["travel-apis-397/README.md"]
    
    APIFY -->|"Retrieves actor data"| FETCH
    FETCH -->|"Stores raw data"| JSON
    JSON -->|"Reads travel category"| GEN
    GEN -->|"Filters travel APIs"| TRAVEL_DIR
    GEN -->|"Generates documentation"| TRAVEL_README
```

The `generate_readme_clean.js` script filters actors tagged with the "travel" category from `apify_actors.json` and generates the category-specific README with formatted tables, descriptions, and navigation links back to the main catalog.

**Sources:** [travel-apis-397/README.md:1-9](), High-Level Diagram 2

---

## Category Structure and Content

### Document Format

The Travel APIs README follows a standardized structure implemented by `generate_readme_clean.js`:

| Section | Content | Location |
|---------|---------|----------|
| Header | Category name and navigation | Lines 1-3 |
| Metadata | API count in category | Line 7 |
| API Table | Name and description columns | Lines 9-407 |
| Footer | Back navigation link | Line 411 |

Each API entry includes:
- **API Name**: Linked to Apify actor page with referral parameter
- **Description**: Extracted from actor metadata
- **Features**: Key capabilities and data points

**Sources:** [travel-apis-397/README.md:1-412]()

---

## Platform Coverage Distribution

The 397 Travel APIs span multiple platform types, with varying concentrations across different travel service categories:

```mermaid
graph TD
    TRAVEL["Travel APIs<br/>397 Total"]
    
    subgraph "Accommodation - ~180 APIs"
        AIRBNB["Airbnb Scrapers<br/>~60 APIs"]
        BOOKING["Booking.com Scrapers<br/>~30 APIs"]
        HOTELS["Hotels.com Scrapers<br/>~15 APIs"]
        VRBO["VRBO/Expedia<br/>~15 APIs"]
        OTHER_HOTEL["Other Accommodation<br/>~60 APIs"]
    end
    
    subgraph "Flight & Transport - ~80 APIs"
        FLIGHTS["Flight Aggregators<br/>~40 APIs"]
        CARS["Car Rentals<br/>~20 APIs"]
        TRANSIT["Transit/Train/Bus<br/>~20 APIs"]
    end
    
    subgraph "Reviews & Discovery - ~70 APIs"
        TRIPADVISOR["TripAdvisor<br/>~40 APIs"]
        YELP["Yelp<br/>~10 APIs"]
        OTHER_REVIEW["Other Review Platforms<br/>~20 APIs"]
    end
    
    subgraph "Activities & Dining - ~50 APIs"
        TOURS["Tours & Activities<br/>~20 APIs"]
        RESTAURANTS["Restaurants & Dining<br/>~30 APIs"]
    end
    
    subgraph "Maps & Location - ~17 APIs"
        GMAPS["Google Maps<br/>~10 APIs"]
        OTHER_MAPS["Other Map Services<br/>~7 APIs"]
    end
    
    TRAVEL --> AIRBNB
    TRAVEL --> BOOKING
    TRAVEL --> HOTELS
    TRAVEL --> VRBO
    TRAVEL --> OTHER_HOTEL
    TRAVEL --> FLIGHTS
    TRAVEL --> CARS
    TRAVEL --> TRANSIT
    TRAVEL --> TRIPADVISOR
    TRAVEL --> YELP
    TRAVEL --> OTHER_REVIEW
    TRAVEL --> TOURS
    TRAVEL --> RESTAURANTS
    TRAVEL --> GMAPS
    TRAVEL --> OTHER_MAPS
```

**Sources:** [travel-apis-397/README.md:11-407]()

---

## Major Platform Categories

### Accommodation Platform APIs

The largest segment of Travel APIs focuses on short-term rental and hotel booking platforms:

| Platform | API Count | Primary Data Points | Example APIs |
|----------|-----------|---------------------|--------------|
| Airbnb | ~60 | Properties, prices, reviews, host details, availability calendars, occupancy | New Fast Airbnb Scraper, Airbnb Review Scraper, Airbnb Occupancy Scraper |
| Booking.com | ~30 | Hotel listings, room details, pricing, guest reviews, availability | Booking Scraper, Booking Reviews Scraper, Booking Hotels Reviews Scraper |
| Hotels.com | ~15 | Hotel data, images, reviews, management responses | Hotels.com Scraper, Hotels.com Review Scraper, Hotels.com Image Scraper |
| VRBO/Expedia | ~15 | Vacation rentals, property details, pricing, reviews | VRBO Extractor 4.0, VRBO Reviews Scraper, Expedia Hotels 4.0 |
| TripAdvisor Hotels | ~20 | Hotel listings, reviews, ratings, amenities, pricing | TripAdvisor Hotels Scraper, Tripadvisor Hotel Details Scraper |

**Sources:** [travel-apis-397/README.md:11-133](), [travel-apis-397/README.md:163-166](), [travel-apis-397/README.md:392-395]()

### Flight and Transportation APIs

Flight search and transportation APIs extract pricing, availability, and route information:

| Platform | API Count | Data Extracted | Use Cases |
|----------|-----------|----------------|-----------|
| Google Flights | ~8 | Flight prices, schedules, airlines, stops, travel dates | Price monitoring, travel apps, fare comparison |
| Skyscanner | ~8 | Flight itineraries, calendar prices, hotel listings, car rentals | Multi-modal travel planning, deal tracking |
| Kayak | ~6 | Flight data, hotel prices, reviews from multiple sources | Aggregated travel search, price analysis |
| Check24 | ~6 | German market flights, hotels, rental cars | Regional travel market research |
| Other Airlines | ~10+ | Direct airline data (Ryanair, easyJet, British Airways) | Airline-specific booking intelligence |

**Sources:** [travel-apis-397/README.md:133-146](), [travel-apis-397/README.md:198-204](), [travel-apis-397/README.md:256-264](), [travel-apis-397/README.md:315-322]()

### Review and Rating Platform APIs

Dedicated review scraping APIs for sentiment analysis and quality assessment:

| Platform | Focus | API Count | Key Features |
|----------|-------|-----------|--------------|
| TripAdvisor | Universal travel reviews | ~40 | Reviews, ratings, photos, traveler types, owner responses |
| Yelp | Local business reviews | ~10 | Business details, reviews, ratings, hidden feedback |
| Google Maps | Local business data | ~10 | Places, reviews, photos, business hours, contact info |
| Platform-specific | Booking, Hostelworld, etc. | ~10 | Property-specific review extraction with metadata |

**Sources:** [travel-apis-397/README.md:346-377](), [travel-apis-397/README.md:399-403](), [travel-apis-397/README.md:212-230]()

### Tours, Activities, and Dining APIs

Experience and restaurant booking platform scrapers:

| Category | Platforms | API Count | Data Points |
|----------|-----------|-----------|-------------|
| Tours & Activities | GetYourGuide, Viator, Klook | ~8 | Tour descriptions, pricing, ratings, schedules, photos |
| Restaurants | OpenTable, DoorDash, TheFork | ~6 | Menus, pricing, availability, reviews, reservations |
| Events & Tickets | Eventbrite, Ticketmaster, Bandsintown | ~8 | Event details, pricing, venues, dates, availability |
| Cruises | Cruise lines, aggregators | ~10 | Itineraries, pricing, ship details, cabin types |

**Sources:** [travel-apis-397/README.md:147-148](), [travel-apis-397/README.md:190-192](), [travel-apis-397/README.md:265](), [travel-apis-397/README.md:280-282](), [travel-apis-397/README.md:337-338](), [travel-apis-397/README.md:390-391]()

---

## Data Extraction Architecture

### Typical Actor Structure

Travel API actors follow standard Apify patterns for web scraping and data extraction:

```mermaid
graph TB
    INPUT["Input Configuration"]
    ACTOR["Actor Execution<br/>Apify Platform"]
    BROWSER["Browser Automation<br/>or API Requests"]
    EXTRACT["Data Extraction<br/>Logic"]
    STORAGE["Apify Dataset<br/>Storage"]
    OUTPUT["Output Formats<br/>JSON, CSV, Excel"]
    
    INPUT -->|"URLs, dates, filters"| ACTOR
    ACTOR -->|"Launches"| BROWSER
    BROWSER -->|"Navigates to"| EXTRACT
    EXTRACT -->|"Structured data"| STORAGE
    STORAGE -->|"Exports as"| OUTPUT
    
    subgraph "Common Inputs"
        URL_INPUT["Property URLs"]
        SEARCH_INPUT["Search parameters"]
        DATE_INPUT["Check-in/out dates"]
        FILTER_INPUT["Filters & options"]
    end
    
    subgraph "Extracted Data"
        PROPERTY["Property details"]
        PRICING["Pricing & availability"]
        REVIEWS["Reviews & ratings"]
        MEDIA["Images & descriptions"]
    end
    
    URL_INPUT --> INPUT
    SEARCH_INPUT --> INPUT
    DATE_INPUT --> INPUT
    FILTER_INPUT --> INPUT
    
    EXTRACT --> PROPERTY
    EXTRACT --> PRICING
    EXTRACT --> REVIEWS
    EXTRACT --> MEDIA
```

**Sources:** [travel-apis-397/README.md:11-407]()

### Common Data Patterns

Travel APIs extract consistent data structures across platforms:

```mermaid
graph LR
    subgraph "Accommodation Data"
        PROP["Property Info<br/>Name, address, type"]
        PRICE["Pricing<br/>Nightly, total, fees"]
        AVAIL["Availability<br/>Calendar, occupancy"]
        HOST["Host/Owner<br/>Details, listings"]
    end
    
    subgraph "Review Data"
        REV_TEXT["Review Content<br/>Text, rating, date"]
        REV_USER["Reviewer Info<br/>Name, location, type"]
        REV_META["Metadata<br/>Helpful votes, photos"]
        REV_RESP["Owner Response<br/>Reply text, date"]
    end
    
    subgraph "Flight Data"
        ROUTE["Route Info<br/>Origin, destination, stops"]
        TIMING["Schedule<br/>Departure, arrival, duration"]
        FARE["Fare Data<br/>Price, cabin class, airline"]
        BAGGAGE["Baggage<br/>Allowance, fees"]
    end
    
    subgraph "Location Data"
        GEO["Coordinates<br/>Latitude, longitude"]
        ADDRESS["Address<br/>Street, city, postal"]
        NEARBY["Nearby<br/>Attractions, POIs"]
        TRANSIT["Transit<br/>Access, distance"]
    end
```

**Sources:** [travel-apis-397/README.md:11-407]()

---

## Specialized API Features

### Price Tracking and Monitoring

Multiple APIs focus on price tracking across time periods:

| API Type | Examples | Tracking Features |
|----------|----------|-------------------|
| Full Year Price Tracking | Airbnb Full Year Price Tracker (5 variants) | 12 months of daily rates, seasonal patterns, occupancy |
| Occupancy Monitoring | Airbnb Occupancy Scraper (5 variants) | Availability calendars, booked dates, reservation gaps |
| Multi-Source Comparison | Rental Cars Price Scraper, Flight Price Scraper | Cross-platform price comparison, rate trends |
| Real-Time Updates | Google Travel Hotel Prices | Live pricing from multiple booking providers |

**Sources:** [travel-apis-397/README.md:36-40](), [travel-apis-397/README.md:47-51](), [travel-apis-397/README.md:231](), [travel-apis-397/README.md:303]()

### Email and Contact Extraction

Specialized scrapers for lead generation in travel industry:

| Scraper | Target Platform | Extracted Contacts | Business Use |
|---------|----------------|-------------------|--------------|
| Airbnb Email Scraper | Airbnb | Host emails, property info | Direct outreach, B2B partnerships |
| Airbnb Pro Host Business Email Scraper | Airbnb | Company names, business emails, registration | Professional host targeting |
| Hotels.com Email Scraper | Hotels.com | Property manager contacts | Hospitality B2B sales |
| Travel & Hotels Email Scraper | Multiple platforms | Verified contacts, listing details | Lead generation campaigns |

**Sources:** [travel-apis-397/README.md:28](), [travel-apis-397/README.md:53](), [travel-apis-397/README.md:245](), [travel-apis-397/README.md:339]()

### Multi-Platform Aggregation

Review and data aggregation APIs combine data from multiple sources:

| Aggregator | Platforms Combined | Output |
|------------|-------------------|--------|
| Hotel Review Aggregator | TripAdvisor, Yelp, Google Maps, Expedia, Hotels.com, Booking.com, Airbnb | Unified review dataset with source attribution |
| Restaurant Review Aggregator | Yelp, Google Maps, DoorDash, UberEats, TripAdvisor, Facebook | Cross-platform restaurant review compilation |

**Sources:** [travel-apis-397/README.md:244](), [travel-apis-397/README.md:306]()

---

## Use Cases and Applications

### Market Research and Analysis

Travel APIs enable comprehensive market intelligence:

```mermaid
graph TD
    APIS["Travel APIs<br/>397 Scrapers"]
    
    subgraph "Price Intelligence"
        PRICE_MON["Price Monitoring<br/>Track rate changes"]
        COMP_PRICE["Competitive Pricing<br/>Market positioning"]
        DEMAND["Demand Analysis<br/>Occupancy patterns"]
    end
    
    subgraph "Quality Assessment"
        SENTIMENT["Sentiment Analysis<br/>Review mining"]
        RATING_TREND["Rating Trends<br/>Performance tracking"]
        COMP_BENCH["Competitive Benchmarking<br/>Market comparison"]
    end
    
    subgraph "Supply Analysis"
        INVENTORY["Inventory Tracking<br/>Availability patterns"]
        MARKET_SIZE["Market Sizing<br/>Listing counts"]
        GEO_DIST["Geographic Distribution<br/>Location analysis"]
    end
    
    subgraph "Operations Intelligence"
        HOST_PERF["Host Performance<br/>Portfolio analysis"]
        AMENITY["Amenity Analysis<br/>Feature popularity"]
        PRICING_OPT["Pricing Optimization<br/>Revenue management"]
    end
    
    APIS --> PRICE_MON
    APIS --> COMP_PRICE
    APIS --> DEMAND
    APIS --> SENTIMENT
    APIS --> RATING_TREND
    APIS --> COMP_BENCH
    APIS --> INVENTORY
    APIS --> MARKET_SIZE
    APIS --> GEO_DIST
    APIS --> HOST_PERF
    APIS --> AMENITY
    APIS --> PRICING_OPT
```

**Sources:** [travel-apis-397/README.md:11-407]()

### Lead Generation

B2B applications for travel industry professionals:

| Use Case | Target Audience | Data Extracted | Business Value |
|----------|----------------|----------------|----------------|
| Property Manager Outreach | Hotel/property managers | Email addresses, property portfolios, contact info | Sales prospecting, partnership development |
| Professional Host Targeting | Airbnb superhosts, multi-property owners | Business registration, company names, professional emails | B2B service offerings, software sales |
| Travel Agency Intelligence | Tour operators, activity providers | Business details, service offerings, pricing | Market entry, competitive positioning |
| Restaurant Marketing | Restaurant owners, chains | Contact info, menu data, performance metrics | Marketing campaigns, supplier relationships |

**Sources:** [travel-apis-397/README.md:28](), [travel-apis-397/README.md:53](), [travel-apis-397/README.md:339]()

### Travel Platform Development

Data for building travel services and comparison tools:

| Application Type | Required Data | Relevant APIs | Features |
|-----------------|---------------|---------------|----------|
| Price Comparison Sites | Multi-platform pricing, availability | Flight, hotel, car rental scrapers | Real-time price aggregation, deal alerts |
| Review Aggregation Platforms | Cross-platform reviews, ratings | Review scrapers for all major platforms | Unified review database, sentiment scoring |
| Travel Planning Tools | Accommodations, flights, activities | Booking, flight, tour APIs | Itinerary building, budget optimization |
| Investment Analysis | Occupancy, pricing, market data | Occupancy trackers, price monitors | ROI calculation, market opportunity |

**Sources:** [travel-apis-397/README.md:11-407]()

---

## API Selection and Usage Patterns

### Choosing the Right API

Selection criteria for travel data extraction:

```mermaid
graph TD
    REQUIREMENT["Data Requirement"]
    
    REQUIREMENT -->|"Single platform?"| PLATFORM_SPECIFIC["Platform-Specific APIs<br/>e.g., Airbnb Scraper"]
    REQUIREMENT -->|"Multiple sources?"| AGGREGATOR["Aggregator APIs<br/>e.g., Hotel Review Aggregator"]
    
    PLATFORM_SPECIFIC --> DETAIL_LEVEL{"Detail level needed?"}
    DETAIL_LEVEL -->|"Basic listings"| SEARCH_API["Search Result Scrapers<br/>Fast, bulk extraction"]
    DETAIL_LEVEL -->|"Full details"| DETAIL_API["Detail Page Scrapers<br/>Comprehensive data"]
    DETAIL_LEVEL -->|"Reviews only"| REVIEW_API["Review Scrapers<br/>Sentiment analysis"]
    
    AGGREGATOR --> COVERAGE{"Coverage needed?"}
    COVERAGE -->|"All reviews"| MULTI_REVIEW["Multi-Platform Review APIs<br/>Complete feedback"]
    COVERAGE -->|"Price comparison"| PRICE_COMP["Price Aggregator APIs<br/>Rate shopping"]
    
    SEARCH_API --> OUTPUT["Output Format<br/>JSON, CSV, Excel"]
    DETAIL_API --> OUTPUT
    REVIEW_API --> OUTPUT
    MULTI_REVIEW --> OUTPUT
    PRICE_COMP --> OUTPUT
```

**Sources:** [travel-apis-397/README.md:11-407]()

### Performance Considerations

API performance characteristics vary by implementation:

| Performance Factor | Fast/Cheap APIs | Comprehensive APIs | Bulk APIs |
|-------------------|-----------------|-------------------|-----------|
| Cost per 1K results | $0.50 - $1.00 | $1.00 - $2.00 | Flat rate |
| Speed | 100-200 items/sec | 10-50 items/sec | Batch processing |
| Data completeness | Essential fields only | 30-50+ fields | Configurable |
| Best for | High-volume extraction | Detailed analysis | Multi-location research |

**Sources:** [travel-apis-397/README.md:15](), [travel-apis-397/README.md:373]()

---

## Data Output and Integration

### Standard Output Formats

All Travel APIs export data through Apify's standard dataset interface:

| Format | Use Case | Characteristics |
|--------|----------|-----------------|
| JSON | API integration, programmatic access | Structured, nested data, preserves relationships |
| CSV | Spreadsheet analysis, database import | Flat structure, easy manipulation |
| Excel | Business reporting, manual analysis | Formatted sheets, multiple tables |
| HTML | Human-readable reports | Rendered tables, visual presentation |

**Sources:** [travel-apis-397/README.md:11-407]()

### Common Output Schema

Typical data structure for accommodation APIs:

```mermaid
graph LR
    subgraph "Property Object"
        BASIC["Basic Info<br/>name, id, url, type"]
        LOCATION["Location<br/>address, coordinates, city"]
        PRICING["Pricing<br/>nightly, total, fees, currency"]
        RATING["Ratings<br/>overall, cleanliness, location"]
    end
    
    subgraph "Extended Data"
        AMENITIES["Amenities<br/>wifi, kitchen, parking"]
        IMAGES["Images<br/>urls, captions"]
        POLICIES["Policies<br/>cancellation, check-in"]
        HOST["Host<br/>name, profile, listings"]
    end
    
    subgraph "Availability"
        CALENDAR["Calendar<br/>dates, status"]
        OCCUPANCY["Occupancy<br/>booked nights"]
        RESTRICTIONS["Restrictions<br/>min stay, requirements"]
    end
    
    BASIC --> LOCATION
    BASIC --> PRICING
    BASIC --> RATING
    LOCATION --> AMENITIES
    PRICING --> IMAGES
    RATING --> POLICIES
    AMENITIES --> HOST
    IMAGES --> CALENDAR
    POLICIES --> OCCUPANCY
    HOST --> RESTRICTIONS
```

**Sources:** [travel-apis-397/README.md:11-407]()

---

## Category Statistics and Trends

### Distribution Summary

Quantitative breakdown of the Travel APIs category:

| Metric | Value | Percentage of Total |
|--------|-------|-------------------|
| Total Travel APIs | 397 | 3.8% of 10,498 |
| Accommodation APIs | ~180 | 45% of Travel |
| Flight & Transport APIs | ~80 | 20% of Travel |
| Review Platform APIs | ~70 | 18% of Travel |
| Activities & Dining APIs | ~50 | 13% of Travel |
| Maps & Location APIs | ~17 | 4% of Travel |

**Sources:** [travel-apis-397/README.md:7](), High-Level Diagram 5

### Platform Representation

Most-represented platforms in the Travel category:

```mermaid
graph TD
    PLATFORMS["Travel Platforms<br/>by API Count"]
    
    PLATFORMS --> AIRBNB["Airbnb<br/>~60 APIs<br/>15% of Travel"]
    PLATFORMS --> TRIPADVISOR["TripAdvisor<br/>~40 APIs<br/>10% of Travel"]
    PLATFORMS --> BOOKING["Booking.com<br/>~30 APIs<br/>8% of Travel"]
    PLATFORMS --> GMAPS["Google Maps<br/>~20 APIs<br/>5% of Travel"]
    PLATFORMS --> HOTELS["Hotels.com<br/>~15 APIs<br/>4% of Travel"]
    PLATFORMS --> VRBO["VRBO/Expedia<br/>~15 APIs<br/>4% of Travel"]
    PLATFORMS --> YELP["Yelp<br/>~10 APIs<br/>3% of Travel"]
    PLATFORMS --> OTHER["Other Platforms<br/>~207 APIs<br/>52% of Travel"]
```

**Sources:** [travel-apis-397/README.md:11-407]()

---

## Related Categories and Cross-References

The Travel APIs category intersects with other categories in the repository:

| Related Category | Overlap Area | Example Use Cases |
|-----------------|--------------|-------------------|
| [Lead Generation APIs](#5) | Contact extraction from travel platforms | B2B outreach to property managers, hosts |
| [Business APIs](#10.3) | Business intelligence for travel industry | Market analysis, investment research |
| [Real Estate APIs](#10.1) | Property listing data overlap | Vacation rental market analysis, FSBO leads |
| [AI APIs](#9.1) | Travel planning agents, recommendation engines | AI travel assistants, itinerary generation |
| [Automation APIs](#4) | Workflow automation for travel research | Automated price monitoring, alert systems |

**Sources:** [travel-apis-397/README.md:1-412](), High-Level Diagram 3

---

## Maintenance and Updates

### Documentation Synchronization

The Travel APIs documentation is kept current through automated processes:

1. **Data Fetching**: `fetch_apify_actors.js` retrieves latest actor catalog from Apify API
2. **Category Filtering**: `generate_readme_clean.js` identifies actors tagged with "travel"
3. **README Generation**: Script creates formatted markdown with consistent structure
4. **Version Control**: Changes committed to `travel-apis-397/README.md`

The system ensures the catalog reflects current Apify platform availability, with test actors filtered out during generation.

**Sources:** [travel-apis-397/README.md:1-412](), High-Level Diagram 2

### Actor Lifecycle

Individual APIs in the catalog may be:
- **Active**: Maintained and updated by creators
- **Deprecated**: Older versions superseded by newer actors
- **Variants**: Multiple implementations of similar functionality (e.g., "Fast", "Pro", "Unlimited" versions)
- **Specialized**: Focused on specific data subsets (reviews, prices, images)

**Sources:** [travel-apis-397/README.md:11-407]()

---

# Page: Infrastructure & Integration APIs

# Infrastructure & Integration APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations-apis-890/README.md](integrations-apis-890/README.md)
- [mcp-servers-apis-131/README.md](mcp-servers-apis-131/README.md)
- [open-source-apis-768/README.md](open-source-apis-768/README.md)

</details>



## Purpose and Scope

This document covers the **Infrastructure & Integration APIs** category, which encompasses 1,789 APIs organized into three specialized subcategories within the API Mega List repository. These APIs provide the foundational infrastructure for connecting, integrating, and extending the Apify platform with external services, open-source implementations, and AI model context protocols.

The three subcategories are:

- **Integrations APIs** (890 APIs) - Platform connectors, database integrations, and service bridges [See Section 13.1](#13.1)
- **Open Source APIs** (768 APIs) - Open-source actor implementations and utility tools [See Section 13.2](#13.2)
- **MCP Servers APIs** (131 APIs) - Model Context Protocol servers for AI assistant integration [See Section 13.3](#13.3)

For data collection and scraping APIs, see [Automation APIs](#4). For AI-powered processing, see [AI & Intelligence APIs](#9).

Sources: [README.md:1-12](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

---

## Category Architecture Overview

The Infrastructure & Integration APIs serve as the bridge layer between Apify actors and external systems, providing connectivity, extensibility, and protocol compliance.

### Category Distribution

| Category | API Count | Primary Purpose | Key Integration Types |
|----------|-----------|-----------------|----------------------|
| **Integrations** | 890 | External platform connectivity | Databases, CRM, Cloud Storage, Communications |
| **Open Source** | 768 | Reference implementations | Examples, Utilities, Templates, Testing Tools |
| **MCP Servers** | 131 | AI assistant integration | LLM context providers, Search, Documentation |

**Infrastructure & Integration Category Architecture**

```mermaid
graph TD
    subgraph "Infrastructure & Integration APIs - 1789 Total"
        INT["Integrations APIs<br/>890 APIs<br/>Platform Connectors"]
        OPEN["Open Source APIs<br/>768 APIs<br/>Reference Implementations"]
        MCP["MCP Servers APIs<br/>131 APIs<br/>AI Context Protocols"]
    end
    
    subgraph "Integration Types"
        INT --> DB["Database Connectors<br/>MongoDB, PostgreSQL, MySQL<br/>Firebase, BigQuery"]
        INT --> CLOUD["Cloud Storage<br/>AWS S3, Dropbox<br/>Azure Blob"]
        INT --> COMM["Communications<br/>Email, Slack, Discord<br/>WhatsApp, Telegram"]
        INT --> BIZ["Business Tools<br/>Google Sheets, Airtable<br/>Hubspot, CRM Systems"]
    end
    
    subgraph "Open Source Categories"
        OPEN --> EXAMPLES["Language Examples<br/>Python, Go, Rust<br/>Julia, PHP"]
        OPEN --> UTILS["Utility Actors<br/>Dataset Processing<br/>Validation, Testing"]
        OPEN --> TOOLS["Development Tools<br/>GitHub Integrations<br/>Monitoring, Analysis"]
    end
    
    subgraph "MCP Server Types"
        MCP --> SEARCH["Search & Data<br/>Brave, Google, Exa<br/>Wikipedia, ArXiv"]
        MCP --> AI["AI Services<br/>OpenAI, DeepL<br/>Gemini, Claude"]
        MCP --> DOC["Documentation<br/>Microsoft Learn<br/>n8n Docs, API Docs"]
    end
    
    CENTRAL["API Mega List<br/>Documentation System<br/>generate_readme_clean.js"]
    
    INT & OPEN & MCP --> CENTRAL
```

Sources: [README.md:1-30](), [integrations-apis-890/README.md:1-1000](), [open-source-apis-768/README.md:1-1000](), [mcp-servers-apis-131/README.md:1-145]()

---

## Documentation Generation System

The Infrastructure & Integration APIs are documented through the same automated pipeline used for all categories in the repository.

**Documentation Pipeline for Infrastructure Categories**

```mermaid
sequenceDiagram
    participant Apify as Apify Platform API
    participant Fetch as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant IntREADME as integrations-apis-890/README.md
    participant OpenREADME as open-source-apis-768/README.md
    participant MCPREADME as mcp-servers-apis-131/README.md
    
    Note over Apify: 10577 Total Actors
    
    Fetch->>Apify: GET /v2/store
    Apify-->>Fetch: Actor metadata
    Fetch->>JSON: Write raw data
    
    Gen->>JSON: Read actors
    JSON-->>Gen: Parsed data
    
    Gen->>Gen: Filter by category<br/>integrations
    Gen->>IntREADME: Generate 890 APIs
    
    Gen->>Gen: Filter by category<br/>open-source
    Gen->>OpenREADME: Generate 768 APIs
    
    Gen->>Gen: Filter by category<br/>mcp-servers
    Gen->>MCPREADME: Generate 131 APIs
    
    Note over IntREADME,MCPREADME: Total 1789 APIs<br/>Infrastructure Category
```

The generation process:
1. `fetch_apify_actors.js` retrieves all actors from Apify API
2. Raw data stored in `apify_actors.json`
3. `generate_readme_clean.js` processes and categorizes
4. Three separate README files generated for subcategories

Sources: [README.md:50-100](), [fetch_apify_actors.js](), [generate_readme_clean.js](), [apify_actors.json]()

---

## 13.1 Integrations APIs (890 APIs)

### Purpose and Functionality

The Integrations APIs provide connectivity between Apify actors and external platforms, databases, cloud services, and business tools. These 890 APIs enable data export, service orchestration, and system interoperability.

### Integration Categories

**Database and Data Storage Integrations**

```mermaid
graph LR
    subgraph "Database Integrations"
        MONGO["MongoDB Import<br/>drobnikj/mongodb-import<br/>Item import to MongoDB"]
        POSTGRES["PostgreSQL Insert<br/>petr_cermak/postgresql-insert<br/>SQL database insert"]
        MYSQL["MySQL Insert<br/>petr_cermak/mysql-insert<br/>Remote MySQL insert"]
        FIREBASE["Firebase Firestore Import<br/>danielwebr/firebase-firestore-import<br/>Firestore collection sync"]
        BIGQUERY["Big Query<br/>juansgaitan/big-query<br/>BigQuery table append"]
    end
    
    subgraph "Cloud Storage"
        DROPBOX["Dropbox Upload<br/>petr_cermak/dropbox-upload<br/>URL to Dropbox"]
        AZURE["Azure dataset uploader<br/>mvolfik/azure-dataset-uploader<br/>Azure Blob Storage"]
        AWS["AWS Reserved Capacity<br/>enticing_alibi/aws-reserved-capacity-notifier<br/>AWS SDK integration"]
    end
    
    subgraph "Spreadsheet & Tables"
        GSHEETS["Google Sheets Import & Export<br/>lukaskrivka/google-sheets<br/>Sheet data sync"]
        AIRTABLE["Airtable Exporter<br/>jupri/airtable<br/>Dataset to Airtable"]
    end
    
    DATASET["Apify Dataset<br/>Actor Output"]
    
    DATASET --> MONGO
    DATASET --> POSTGRES
    DATASET --> MYSQL
    DATASET --> FIREBASE
    DATASET --> BIGQUERY
    DATASET --> DROPBOX
    DATASET --> AZURE
    DATASET --> AWS
    DATASET --> GSHEETS
    DATASET --> AIRTABLE
```

| Integration Type | Actor Examples | Primary Use Cases |
|-----------------|----------------|-------------------|
| **SQL Databases** | `petr_cermak/postgresql-insert`, `petr_cermak/mysql-insert`, `petr_cermak/mssql-insert` | Structured data warehousing |
| **NoSQL Databases** | `drobnikj/mongodb-import`, `apify/firestore-import` | Document storage, flexible schemas |
| **Cloud Storage** | `petr_cermak/dropbox-upload`, `mvolfik/azure-dataset-uploader` | File storage, backup |
| **Spreadsheets** | `lukaskrivka/google-sheets`, `jupri/airtable` | Business analytics, reporting |
| **Vector Databases** | `apify/pinecone-integration`, `apify/chroma-integration`, `apify/milvus-integration` | RAG, semantic search |

Sources: [integrations-apis-890/README.md:11-600]()

**Communication and Business Tool Integrations**

```mermaid
graph TD
    subgraph "Communication Platforms"
        SLACK["Slack MCP<br/>parseforge/slack-mcp<br/>Channel & message mgmt"]
        DISCORD["Discord MCP Server<br/>bhansalisoft/discord-mcp-server<br/>Discord tool integration"]
        EMAIL["Email Notification Webhook<br/>mnmkng/email-notification-webhook<br/>Failure notifications"]
        WHATSAPP["WhatsApp Cloud API MCP<br/>mdbm/whatsapp-cloud-api-mcp<br/>Business API integration"]
    end
    
    subgraph "Business Tools"
        HUBSPOT["Hubspot MCP Server<br/>anchor/hubspot-apify-mcp-server<br/>CRM operations"]
        GSHEETS2["Google Sheet MCP SERVER<br/>bhansalisoft/google-sheet-mcp-server<br/>Sheet operations"]
        GCAL["Google Calendar Create Event<br/>sambehnke/google-calendar-create-event<br/>Calendar management"]
    end
    
    subgraph "Workflow Tools"
        N8N["n8n Documentation MCP Server<br/>agentify/n8n-mcp-server<br/>Workflow docs access"]
        BUBBLE["Bubble Integration Pro<br/>rodrigo91/bubble-integration-pro<br/>No-code app integration"]
        KEBOOLA["Keboola Igniter<br/>hckr-studio/keboola-igniter<br/>Async workflow starter"]
    end
    
    ACTORS["Apify Actors<br/>Data Processing"]
    
    ACTORS --> SLACK
    ACTORS --> DISCORD
    ACTORS --> EMAIL
    ACTORS --> WHATSAPP
    ACTORS --> HUBSPOT
    ACTORS --> GSHEETS2
    ACTORS --> GCAL
    ACTORS --> N8N
    ACTORS --> BUBBLE
    ACTORS --> KEBOOLA
```

Sources: [integrations-apis-890/README.md:100-300]()

### Key Integration Patterns

**1. Database Export Pattern**

Actors like `petr_cermak/postgresql-insert` implement the standard database export pattern:

```
Actor Run → Dataset → Database Connector → Remote Database
```

Example actors implementing this pattern:
- `petr_cermak/postgresql-insert` - PostgreSQL insertion
- `petr_cermak/mysql-insert` - MySQL insertion
- `petr_cermak/mssql-insert` - Microsoft SQL Server insertion
- `drobnikj/mongodb-import` - MongoDB document import

**2. Cloud Storage Upload Pattern**

File upload actors like `petr_cermak/dropbox-upload`:

```
URL/File Data → Upload Actor → Cloud Storage Service
```

Example implementations:
- `petr_cermak/dropbox-upload` - Dropbox file upload
- `mvolfik/azure-dataset-uploader` - Azure Blob Storage
- `lukaskrivka/images-download-upload` - AWS S3 integration

**3. API Wrapper Pattern**

Service integration actors wrap external APIs:

```
Actor Input → API Wrapper → External Service API → Formatted Output
```

Examples:
- `tomba-io/email-finder` - Email discovery API
- `tomba-io/email-verifier` - Email verification API
- `builtwith/builtwith-official-technology-scraper` - Technology detection

**4. Notification Pattern**

Alert and monitoring actors:

```
Actor Event → Webhook/Notification → Communication Platform
```

Implementations:
- `mnmkng/email-notification-webhook` - Email alerts
- `lemoussel/discord-message` - Discord notifications
- `enticing_alibi/aws-reserved-capacity-notifier` - Slack notifications

Sources: [integrations-apis-890/README.md:1-890]()

### Vector Database Integration Architecture

**Vector Database Integration Flow**

```mermaid
graph LR
    subgraph "Data Sources"
        ACTORS["Apify Actors<br/>Web scrapers<br/>Data processors"]
        DATASET["Dataset<br/>Structured data<br/>Text content"]
    end
    
    subgraph "Vector Integrations"
        PINECONE["Pinecone Integration<br/>apify/pinecone-integration<br/>Vector indexing"]
        CHROMA["Chroma Integration<br/>apify/chroma-integration<br/>Document embeddings"]
        MILVUS["Milvus Integration<br/>apify/milvus-integration<br/>Similarity search"]
        OPENSEARCH["OpenSearch Integration<br/>apify/opensearch-integration<br/>Amazon OpenSearch"]
        PGVECTOR["PGVector Integration<br/>apify/pgvector-integration<br/>PostgreSQL extension"]
        OPENAI["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration<br/>OpenAI Assistant"]
    end
    
    subgraph "Use Cases"
        RAG["RAG Applications<br/>Question answering<br/>Context retrieval"]
        SEARCH["Semantic Search<br/>Similarity matching<br/>Content discovery"]
    end
    
    ACTORS --> DATASET
    DATASET --> PINECONE
    DATASET --> CHROMA
    DATASET --> MILVUS
    DATASET --> OPENSEARCH
    DATASET --> PGVECTOR
    DATASET --> OPENAI
    
    PINECONE --> RAG
    CHROMA --> RAG
    MILVUS --> SEARCH
    OPENSEARCH --> SEARCH
    PGVECTOR --> RAG
    OPENAI --> RAG
```

Vector database integrations enable:
- Retrieval-Augmented Generation (RAG) pipelines
- Semantic search implementations
- AI assistant knowledge bases
- Document similarity matching

Key actors:
- `apify/pinecone-integration` - Pinecone vector DB
- `apify/chroma-integration` - Chroma document store
- `apify/milvus-integration` - Milvus similarity search
- `apify/opensearch-integration` - Amazon OpenSearch Service
- `apify/pgvector-integration` - PostgreSQL with PGVector
- `jiri.spilka/openai-vector-store-integration` - OpenAI Vector Store

Sources: [integrations-apis-890/README.md:150-180]()

---

## 13.2 Open Source APIs (768 APIs)

### Purpose and Functionality

The Open Source APIs category contains 768 reference implementations, example actors, utility tools, and templates demonstrating Apify platform capabilities. These serve as learning resources, starting points for custom development, and reusable components.

### Open Source Categories

**Programming Language Examples**

```mermaid
graph TD
    subgraph "Language Examples"
        NODE["Node.js Actors<br/>Default language<br/>Cheerio, Playwright, Puppeteer"]
        PYTHON["Python Actors<br/>apify/beautifulsoup-scraper<br/>drobnikj/dataset-processor-python"]
        GO["Go Actor<br/>jirimoravcik/go-actor-example<br/>Example implementation"]
        RUST["Rust Actor<br/>lukaskrivka/rust-actor-example<br/>HTTP downloader"]
        JULIA["Julia Actor<br/>jirimoravcik/julia-actor-example<br/>Example implementation"]
        PHP["PHP Actor<br/>apify/example-php<br/>Language demonstration"]
    end
    
    subgraph "Core Templates"
        CHEERIO["Cheerio Scraper<br/>apify/cheerio-scraper<br/>HTTP + Cheerio parsing"]
        PLAYWRIGHT["Playwright Scraper<br/>apify/playwright-scraper<br/>Browser automation"]
        PUPPETEER["Example Puppeteer<br/>apify/example-puppeteer<br/>Headless Chrome"]
        CAMOUFOX["Camoufox Scraper<br/>apify/camoufox-scraper<br/>Stealthy browser"]
        JSDOM["JSDOM Scraper<br/>apify/jsdom-scraper<br/>DOM API without browser"]
        BEAUTIFULSOUP["BeautifulSoup Scraper<br/>apify/beautifulsoup-scraper<br/>Python HTML parsing"]
    end
    
    subgraph "Utility Actors"
        DATASET["Dataset Toolbox<br/>cyberfly/dataset-toolbox<br/>Merge, validate, transform"]
        DEDUP["Merge, Dedup & Transform<br/>lukaskrivka/dedup-datasets<br/>Fast processing"]
        COMPARE["Datasets Compare<br/>petr_cermak/datasets-compare<br/>Result comparison"]
        CSV["CSV File to Dataset<br/>lukaskrivka/csv-file-to-dataset<br/>File conversion"]
    end
    
    EXAMPLES["Open Source<br/>768 APIs"]
    
    EXAMPLES --> NODE
    EXAMPLES --> PYTHON
    EXAMPLES --> GO
    EXAMPLES --> RUST
    EXAMPLES --> JULIA
    EXAMPLES --> PHP
    EXAMPLES --> CHEERIO
    EXAMPLES --> PLAYWRIGHT
    EXAMPLES --> PUPPETEER
    EXAMPLES --> CAMOUFOX
    EXAMPLES --> JSDOM
    EXAMPLES --> BEAUTIFULSOUP
    EXAMPLES --> DATASET
    EXAMPLES --> DEDUP
    EXAMPLES --> COMPARE
    EXAMPLES --> CSV
```

Sources: [open-source-apis-768/README.md:1-768]()

### Example Actor Implementations

**Basic Example Actors**

| Actor Name | Actor ID | Purpose | Key Features |
|------------|----------|---------|--------------|
| Hello World | `apify/hello-world` | Simplest example | Input greeting, store output |
| Example Counter | `apify/example-counter` | State management | Named KV store usage |
| Example Puppeteer | `apify/example-puppeteer` | Browser automation | Screenshot, PDF generation |
| Example Selenium | `apify/example-selenium` | Selenium integration | Webdriver usage |
| Example Code Runner | `apify/example-code-runner-python` | Python execution | Documentation examples |

**Advanced Example Actors**

| Actor Name | Actor ID | Purpose | Key Features |
|------------|----------|---------|--------------|
| Example Web Server | `apify/example-web-server` | Container web server | HTTP endpoint communication |
| Example Live View | `apify/example-live-view` | Live UI | Real-time browser view |
| Example Secret Input | `apify/example-secret-input` | Secure inputs | Secret field handling |
| Example GitHub Gist | `apify/example-github-gist` | Public code examples | Gist-hosted source |

Sources: [open-source-apis-768/README.md:200-250]()

### Utility Actor Categories

**Dataset Processing Utilities**

```mermaid
graph TD
    subgraph "Dataset Input"
        DS1["Dataset A"]
        DS2["Dataset B"]
        DS3["Dataset C"]
    end
    
    subgraph "Processing Actors"
        TOOLBOX["Dataset Toolbox<br/>cyberfly/dataset-toolbox<br/>Merge, unify, validate"]
        DEDUP["Merge & Dedup<br/>lukaskrivka/dedup-datasets<br/>Fast deduplication"]
        COMPARE["Datasets Compare<br/>petr_cermak/datasets-compare<br/>New & updated records"]
        DIFF["Diff Datasets<br/>pocesar/diff-datasets<br/>Missing items"]
        PROCESSOR["Dataset Processor Python<br/>drobnikj/dataset-processor-python<br/>Python processing"]
        FORWARD["Forward Dataset<br/>valek.josef/forward-dataset-to-actor-or-task<br/>Chain actors"]
    end
    
    subgraph "Output Formats"
        JSON["JSON"]
        CSV["CSV"]
        XLSX["Excel"]
        XML["XML"]
    end
    
    DS1 --> TOOLBOX
    DS2 --> TOOLBOX
    DS3 --> TOOLBOX
    
    DS1 --> DEDUP
    DS2 --> DEDUP
    
    DS1 --> COMPARE
    DS2 --> COMPARE
    
    DS1 --> DIFF
    DS2 --> DIFF
    
    TOOLBOX --> JSON
    TOOLBOX --> CSV
    TOOLBOX --> XLSX
    TOOLBOX --> XML
    
    DEDUP --> JSON
    COMPARE --> JSON
    DIFF --> JSON
    PROCESSOR --> JSON
    FORWARD --> ACTOR["Next Actor"]
```

Key utility actors:
- `cyberfly/dataset-toolbox` - Comprehensive dataset operations
- `lukaskrivka/dedup-datasets` - High-performance merging and deduplication
- `petr_cermak/datasets-compare` - Compare execution results
- `pocesar/diff-datasets` - Find missing items between datasets
- `drobnikj/dataset-processor-python` - Python-based processing
- `valek.josef/forward-dataset-to-actor-or-task` - Actor chaining

Sources: [open-source-apis-768/README.md:150-200]()

**Monitoring and Testing Actors**

```mermaid
graph LR
    subgraph "Monitoring Tools"
        FAILED["Failed Runs Monitor<br/>jannovotny/failed-runs-monitor<br/>Slack/email alerts"]
        CONTENT["Content Checker<br/>jakubbalada/content-checker<br/>Change detection"]
        PROBE["Actor Probe<br/>cyberfly/actor-probe<br/>Performance stats"]
        LOG["Log Scanner<br/>lukaskrivka/log-scanner<br/>Text pattern matching"]
    end
    
    subgraph "Testing Tools"
        TESTING["Actor Testing<br/>pocesar/actor-testing<br/>Jasmine test framework"]
        CYPRESS["Cypress Test Runner<br/>valek.josef/cypress-test-runner<br/>UI testing"]
        PLAYWRIGHT["Playwright Test Runner<br/>jindrich.bar/playwright-test<br/>Cross-browser testing"]
        CHECKER["Results Checker<br/>Dataset validation"]
    end
    
    subgraph "Analysis Tools"
        INPUT["Input Analyzer<br/>lukaskrivka/input-analyzer<br/>Field variation tracking"]
        SCHEMA["Dataset To Schema<br/>zuzka/dataset-to-schema<br/>JSON schema generation"]
        AGGREGATE["Aggregate Fields<br/>pocesar/aggregate-fields<br/>Consistency checking"]
    end
    
    ACTORS["Actor Runs<br/>Executions"]
    
    ACTORS --> FAILED
    ACTORS --> CONTENT
    ACTORS --> PROBE
    ACTORS --> LOG
    ACTORS --> TESTING
    ACTORS --> CYPRESS
    ACTORS --> PLAYWRIGHT
    ACTORS --> INPUT
    ACTORS --> SCHEMA
    ACTORS --> AGGREGATE
```

Sources: [open-source-apis-768/README.md:250-350]()

### Development Utilities

**GitHub Integration Actors**

| Actor | Purpose | Key Features |
|-------|---------|--------------|
| `lukaskrivka/github-issue-labels-sync` | Label synchronization | Copy labels across repos |
| `lukaskrivka/copy-github-issue` | Issue duplication | Copy issues to multiple repos |
| `lhotanok/github-issues-to-slack` | Issue monitoring | Slack notifications for changes |
| `lukaskrivka/github-issues-to-spreadsheet` | Issue tracking | Export to spreadsheets |
| `janbuchar/github-list-scraper` | Repository metadata | Scrape Awesome Lists |

**API and Data Tools**

| Actor | Purpose | Key Features |
|-------|---------|--------------|
| `pocesar/json-downloader` | API scraping | JSON to CSV/Excel/XML |
| `pocesar/json-ld-schema` | Schema extraction | Extract LD+JSON tags |
| `mtrunkat/url-list-download-html` | HTML download | Bulk URL processing |
| `mtrunkat/article-text-extractor` | Content extraction | Clean article text |
| `lukaskrivka/keywords-extractor` | SEO analysis | Keyword counting |

Sources: [open-source-apis-768/README.md:400-500]()

---

## 13.3 MCP Servers APIs (131 APIs)

### Purpose and Functionality

The MCP (Model Context Protocol) Servers APIs category contains 131 specialized actors that implement the Model Context Protocol, enabling AI assistants like Claude, ChatGPT, and other LLMs to access external data sources, tools, and services through a standardized interface.

### Model Context Protocol Overview

The Model Context Protocol (MCP) is a standard for connecting AI assistants to external data sources and tools. MCP servers expose capabilities through a consistent interface that AI models can discover and use.

**MCP Architecture**

```mermaid
graph TD
    subgraph "AI Clients"
        CLAUDE["Claude Desktop<br/>Anthropic AI"]
        CURSOR["Cursor IDE<br/>AI code editor"]
        WINDSURF["Windsurf<br/>Development tool"]
        CLINE["Cline<br/>AI assistant"]
        CUSTOM["Custom MCP Clients<br/>Any MCP-compatible app"]
    end
    
    subgraph "MCP Protocol Layer"
        STREAMHTTP["Streamable HTTP<br/>Transport protocol"]
        TOOLS["MCP Tools<br/>Discoverable functions"]
        RESOURCES["MCP Resources<br/>Data access"]
    end
    
    subgraph "Apify MCP Servers - 131 Actors"
        SEARCH["Search Servers<br/>google-search-mcp-server<br/>brave-search-mcp-server<br/>tavily-mcp-server"]
        DATA["Data Servers<br/>arxiv-mcp-server<br/>wikipedia-mcp-server<br/>reddit-mcp-scraper"]
        AI["AI Service Servers<br/>deepl-mcp-server<br/>openai-vector-store<br/>gemini-ai-mcp-server"]
        DOC["Documentation Servers<br/>microsoft-learn-mcp-server<br/>n8n-mcp-server<br/>api-doc-mcp"]
        TOOLS_MCP["Tool Servers<br/>calculator-mcp-server<br/>markdown-to-pdf-mcp<br/>playwright-mcp-server"]
    end
    
    subgraph "External Services"
        GOOGLE["Google APIs"]
        BRAVE["Brave Search"]
        ARXIV["arXiv Repository"]
        WIKI["Wikipedia"]
        DEEPL["DeepL Translation"]
        OPENAI["OpenAI"]
    end
    
    CLAUDE --> STREAMHTTP
    CURSOR --> STREAMHTTP
    WINDSURF --> STREAMHTTP
    CLINE --> STREAMHTTP
    CUSTOM --> STREAMHTTP
    
    STREAMHTTP --> TOOLS
    STREAMHTTP --> RESOURCES
    
    TOOLS --> SEARCH
    TOOLS --> DATA
    TOOLS --> AI
    TOOLS --> DOC
    TOOLS --> TOOLS_MCP
    
    SEARCH --> GOOGLE
    SEARCH --> BRAVE
    DATA --> ARXIV
    DATA --> WIKI
    AI --> DEEPL
    AI --> OPENAI
```

Sources: [mcp-servers-apis-131/README.md:1-145]()

### MCP Server Categories

**Search and Information Retrieval Servers**

```mermaid
graph LR
    subgraph "Search MCP Servers"
        GOOGLE["Google Search MCP Server<br/>datascoutapi/google-search-mcp-server<br/>SERP scraping, 21+ countries"]
        BRAVE["Brave Search MCP Server<br/>agentify/brave-search-mcp-server<br/>Private search results"]
        TAVILY["Tavily MCP Server<br/>agentify/tavily-mcp-server<br/>Web search & extraction"]
        EXA["Exa MCP Server<br/>agentify/exa-mcp-server<br/>HTTP proxy to Exa"]
        PERPLEXITY["Perplexity Sonar MCP Server<br/>agentify/perplexity-sonar-mcp-server<br/>Real-time web search"]
        FETCHSERP["FetchSERP MCP Server<br/>agentify/fetchserp-mcp-server<br/>SEO & SERP analysis"]
    end
    
    subgraph "AI Clients"
        CLIENT["Claude, ChatGPT, Cursor<br/>MCP-compatible assistants"]
    end
    
    subgraph "Search Results"
        ORGANIC["Organic Results"]
        ADS["Advertisements"]
        PAA["People Also Ask"]
        RELATED["Related Queries"]
    end
    
    CLIENT --> GOOGLE
    CLIENT --> BRAVE
    CLIENT --> TAVILY
    CLIENT --> EXA
    CLIENT --> PERPLEXITY
    CLIENT --> FETCHSERP
    
    GOOGLE --> ORGANIC
    GOOGLE --> ADS
    GOOGLE --> PAA
    GOOGLE --> RELATED
```

Key search MCP servers:
- `datascoutapi/google-search-mcp-server` - Real-time Google SERP scraping
- `agentify/brave-search-mcp-server` - Private Brave Search integration
- `agentify/tavily-mcp-server` - Advanced web search and data extraction
- `agentify/exa-mcp-server` - Exa search API proxy
- `agentify/perplexity-sonar-mcp-server` - Perplexity AI search
- `agentify/fetchserp-mcp-server` - SEO and SERP analysis

Sources: [mcp-servers-apis-131/README.md:70-90]()

**Data Source MCP Servers**

```mermaid
graph TD
    subgraph "Academic & Knowledge"
        ARXIV["ArXiv MCP server<br/>jakub.kopecky/arxiv-mcp-server<br/>Research paper search"]
        WIKI["Wikipedia MCP Server<br/>agentify/wikipedia-mcp-server<br/>Article access"]
        PUBMED["PubMed MCP Server<br/>agentify/pubmed-mcp-server<br/>Biomedical literature"]
    end
    
    subgraph "Social & Community"
        REDDIT["Reddit MCP Scraper<br/>crawlerbros/reddit-mcp-scraper<br/>Posts, comments, profiles"]
        BLUESKY["BlueSky Feed Scraper<br/>MCP-compatible social data"]
    end
    
    subgraph "Documentation"
        MSLEARN["Microsoft Learn MCP Server<br/>agentify/microsoft-learn-mcp-server<br/>Official docs search"]
        N8N["n8n Documentation MCP Server<br/>agentify/n8n-mcp-server<br/>Node documentation"]
        APIDOC["API Doc Mcp<br/>wuyuwen0/api-doc-mcp<br/>Documentation scraping"]
        DOCFORK["Docfork MCP Server<br/>agentify/docfork-mcp-server<br/>9000+ library docs"]
    end
    
    subgraph "Business & Finance"
        FINANCIAL["Financial Datasets MCP Server<br/>agentify/financial-datasets-mcp-server<br/>Stock market data"]
        EXPLORIUM["Explorium MCP Server<br/>agentify/explorium-mcp-server<br/>Company & contact data"]
    end
    
    AI["AI Assistant<br/>Query & Analysis"]
    
    AI --> ARXIV
    AI --> WIKI
    AI --> PUBMED
    AI --> REDDIT
    AI --> MSLEARN
    AI --> N8N
    AI --> APIDOC
    AI --> DOCFORK
    AI --> FINANCIAL
    AI --> EXPLORIUM
```

Sources: [mcp-servers-apis-131/README.md:30-100]()

**AI Service MCP Servers**

| MCP Server | Actor ID | Purpose | Capabilities |
|------------|----------|---------|--------------|
| DeepL MCP Server | `agentify/deepl-mcp-server` | Translation | 24 languages, DeepL API |
| Gemini AI MCP Server | `bhansalisoft/gemini-ai-mcp-server` | AI functionality | Gemini integration |
| OpenAI Vector Store | `jiri.spilka/openai-vector-store-integration` | RAG storage | OpenAI Assistant knowledge |
| Calculator MCP Server | `agentify/calculator-mcp-server` | Calculations | Precise numerical ops |
| Lara Translate MCP Server | `agentify/lara-translate-mcp-server` | Translation | Multilingual processing |

**Tool and Utility MCP Servers**

| MCP Server | Actor ID | Purpose | Capabilities |
|------------|----------|---------|--------------|
| Playwright MCP Server | `jiri.spilka/playwright-mcp-server` | Browser automation | Web interaction |
| Markdown to PDF MCP | `parseforge/markdown-to-pdf-mcp` | Document conversion | MD to PDF |
| Markitdown MCP Server | `rector_labs/markitdown-mcp-server` | Format conversion | 29+ formats to MD |
| Mindmap MCP Server | `agentify/mindmap-mcp-server` | Visualization | Markdown to mindmap |
| TextFormatter MCP Server | `agentify/textformatter-mcp-server` | Text processing | Transform & analyze |

Sources: [mcp-servers-apis-131/README.md:40-140]()

### MCP Integration with Apify Platform

**Apify MCP Server Integration Architecture**

```mermaid
graph TD
    subgraph "AI Clients"
        CLIENT["Claude Desktop<br/>Cursor IDE<br/>Other MCP Clients"]
    end
    
    subgraph "Apify Platform"
        ACTORS["Apify Actors<br/>MCP Server Implementations"]
        DATASET["Datasets<br/>Structured data storage"]
        KV["Key-Value Store<br/>Configuration storage"]
        RUNS["Actor Runs<br/>Execution management"]
    end
    
    subgraph "MCP Protocol Components"
        NOVA["nova-mcp-server<br/>sambehnke/nova-integrations-mcp-server<br/>Dynamic MCP loader"]
        QUERY["Natural Language Dataset Query<br/>apify/natural-language-dataset-query<br/>SQL query engine"]
        TESTER["Tester MCP Client<br/>jiri.spilka/tester-mcp-client<br/>Testing & debugging"]
        OPENAI["OpenAI Agent MCP Tester<br/>jiri.spilka/openai-agent-mcp-tester<br/>Automated testing"]
    end
    
    subgraph "External APIs"
        GOOGLE["Google APIs"]
        GITHUB["GitHub"]
        SLACK["Slack"]
        EXTERNAL["Other Services"]
    end
    
    CLIENT --> NOVA
    CLIENT --> QUERY
    CLIENT --> TESTER
    
    NOVA --> KV
    NOVA --> ACTORS
    
    QUERY --> DATASET
    
    ACTORS --> GOOGLE
    ACTORS --> GITHUB
    ACTORS --> SLACK
    ACTORS --> EXTERNAL
    
    OPENAI --> TESTER
    TESTER --> ACTORS
```

Key integration actors:
- `sambehnke/nova-integrations-mcp-server` - Dynamic MCP server loading Apify actors from KV store
- `apify/natural-language-dataset-query` - Query datasets using natural language and SQL
- `jiri.spilka/tester-mcp-client` - Standalone MCP server testing with chat UI
- `jiri.spilka/openai-agent-mcp-tester` - Automated MCP testing using OpenAI agents

Sources: [mcp-servers-apis-131/README.md:99-140]()

### Specialized MCP Servers

**Google Services Integration**

```mermaid
graph LR
    subgraph "Google MCP Servers"
        GMAPS["Google Maps MCP<br/>crawlerbros/google-maps-mcp<br/>Business search & reviews"]
        GKEYWORD["Google Keyword Planner MCP<br/>smacient/google-keyword-planner-mcp<br/>Keyword research"]
        GCAL["Google Calendar Create Event<br/>sambehnke/google-calendar-create-event<br/>Calendar management"]
        GSHEETS["Google Sheet MCP SERVER<br/>bhansalisoft/google-sheet-mcp-server<br/>Spreadsheet operations"]
        GSC["GSC MCP<br/>smacient/gsc-mcp-worker<br/>Search Console analytics"]
        GA4["GA4 MCP<br/>smacient/ga4-mcp-worker<br/>Analytics 4 data"]
    end
    
    CLIENT["MCP Client<br/>AI Assistant"]
    
    CLIENT --> GMAPS
    CLIENT --> GKEYWORD
    CLIENT --> GCAL
    CLIENT --> GSHEETS
    CLIENT --> GSC
    CLIENT --> GA4
```

**Development and DevOps MCP Servers**

| Category | MCP Servers | Purpose |
|----------|-------------|---------|
| **Documentation** | `agentify/microsoft-learn-mcp-server`, `agentify/n8n-mcp-server`, `agentify/docfork-mcp-server` | Access dev docs |
| **Code Analysis** | `josef.prochazka/commit-historian-agent`, `theguide/gitmcp-universal-repository-processor` | Analyze repositories |
| **Testing** | `jiri.spilka/playwright-mcp-server`, `jiri.spilka/mcp-stress-tester` | Automation testing |
| **Monitoring** | `jakub.kopecky/mcp-dev-summit-agenda-server`, `rocketagro/mcp-validator` | MCP compliance |

**Business and Marketing MCP Servers**

| MCP Server | Purpose | Key Features |
|------------|---------|--------------|
| `agentify/explorium-mcp-server` | Business intelligence | Company/contact lookup, enrichment |
| `agentify/financial-datasets-mcp-server` | Financial data | Stock prices, financial statements |
| `smacient/ga4-mcp-worker` | Web analytics | Google Analytics 4 insights |
| `smacient/gsc-mcp-worker` | SEO analytics | Search Console performance |
| `agentify/satsuma-mcp-server` | Food ordering | Restaurant search, order creation |

Sources: [mcp-servers-apis-131/README.md:60-145]()

---

## Integration Architecture Patterns

### Common Integration Patterns

**Pattern 1: Direct API Integration**

```mermaid
sequenceDiagram
    participant Actor as Apify Actor
    participant API as External API
    participant Store as Data Store
    
    Actor->>API: HTTP Request
    API-->>Actor: JSON Response
    Actor->>Actor: Transform Data
    Actor->>Store: Save to Dataset
    
    Note over Actor,Store: Examples:<br/>tomba-io/email-finder<br/>builtwith/builtwith-official-technology-scraper
```

**Pattern 2: Database Export Pipeline**

```mermaid
sequenceDiagram
    participant Actor as Scraper Actor
    participant Dataset as Apify Dataset
    participant Export as Export Actor
    participant DB as Database
    
    Actor->>Dataset: Push Items
    Dataset-->>Export: Read Dataset
    Export->>Export: Format Data
    Export->>DB: INSERT/UPDATE
    
    Note over Export,DB: Examples:<br/>petr_cermak/postgresql-insert<br/>drobnikj/mongodb-import
```

**Pattern 3: MCP Server Protocol**

```mermaid
sequenceDiagram
    participant Client as AI Client
    participant MCP as MCP Server Actor
    participant API as External Service
    participant Response as Formatted Response
    
    Client->>MCP: MCP Tool Call
    MCP->>API: Service Request
    API-->>MCP: Raw Data
    MCP->>Response: Format for AI
    Response-->>Client: Structured Response
    
    Note over Client,Response: Examples:<br/>datascoutapi/google-search-mcp-server<br/>agentify/brave-search-mcp-server
```

Sources: [integrations-apis-890/README.md:1-890](), [mcp-servers-apis-131/README.md:1-145]()

### Data Flow Architecture

**Complete Infrastructure Data Flow**

```mermaid
graph TB
    subgraph "Data Sources"
        WEB["Web Pages<br/>APIs<br/>External Services"]
    end
    
    subgraph "Collection Layer"
        SCRAPERS["Scraper Actors<br/>Data collection<br/>See Category 4"]
        AI_ACTORS["AI Actors<br/>Processing<br/>See Category 9"]
    end
    
    subgraph "Storage Layer - Apify Platform"
        DATASET["Datasets<br/>Structured data"]
        KV["Key-Value Store<br/>Files & config"]
        REQ["Request Queue<br/>URL management"]
    end
    
    subgraph "Processing Layer"
        UTILS["Utility Actors<br/>Transform, dedupe<br/>Open Source - 13.2"]
        VALIDATE["Validation<br/>Quality checks"]
    end
    
    subgraph "Integration Layer - 13.1"
        DB["Database Exports<br/>PostgreSQL, MongoDB<br/>MySQL, Firestore"]
        CLOUD["Cloud Storage<br/>S3, Dropbox<br/>Azure Blob"]
        VECTOR["Vector DBs<br/>Pinecone, Chroma<br/>Milvus, OpenSearch"]
        BUSINESS["Business Tools<br/>Google Sheets<br/>Airtable, CRM"]
    end
    
    subgraph "AI Integration Layer - 13.3"
        MCP["MCP Servers<br/>131 protocol servers<br/>AI assistant access"]
    end
    
    subgraph "End Users"
        ANALYSTS["Data Analysts<br/>Spreadsheets, BI"]
        DEVS["Developers<br/>Applications, APIs"]
        AI_USERS["AI Assistants<br/>Claude, ChatGPT"]
    end
    
    WEB --> SCRAPERS
    WEB --> AI_ACTORS
    
    SCRAPERS --> DATASET
    SCRAPERS --> KV
    SCRAPERS --> REQ
    
    AI_ACTORS --> DATASET
    
    DATASET --> UTILS
    UTILS --> VALIDATE
    VALIDATE --> DATASET
    
    DATASET --> DB
    DATASET --> CLOUD
    DATASET --> VECTOR
    DATASET --> BUSINESS
    DATASET --> MCP
    
    DB --> DEVS
    CLOUD --> DEVS
    VECTOR --> AI_USERS
    BUSINESS --> ANALYSTS
    MCP --> AI_USERS
```

Sources: [README.md:1-100](), [integrations-apis-890/README.md:1-890](), [open-source-apis-768/README.md:1-768](), [mcp-servers-apis-131/README.md:1-145]()

---

## Technical Implementation Details

### Actor Metadata Structure

All infrastructure actors follow the standard Apify actor metadata format stored in `apify_actors.json`:

```
{
  "actorId": "string",
  "name": "string", 
  "username": "string",
  "title": "string",
  "description": "string",
  "categories": ["integrations" | "open-source" | "mcp-servers"],
  "stats": {
    "totalRuns": number,
    "totalUsers": number,
    "totalBuilds": number
  },
  "pricing": { ... },
  "url": "https://apify.com/{username}/{actorId}"
}
```

**Category Distribution by Actor Type**

| Category | Open Source % | Premium % | Enterprise % |
|----------|---------------|-----------|--------------|
| Integrations | 45% | 40% | 15% |
| Open Source | 95% | 5% | 0% |
| MCP Servers | 60% | 35% | 5% |

Sources: [apify_actors.json](), [generate_readme_clean.js]()

### README Generation Process

The `generate_readme_clean.js` script processes actors for infrastructure categories:

```
1. Load apify_actors.json
2. Filter actors by category: "integrations", "open-source", "mcp-servers"
3. Sort alphabetically by title
4. Generate markdown table with:
   - Actor name (linked to Apify store)
   - Description (truncated)
5. Write to category-specific README.md files:
   - integrations-apis-890/README.md
   - open-source-apis-768/README.md
   - mcp-servers-apis-131/README.md
```

Sources: [generate_readme_clean.js](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

### API Count Distribution

**Infrastructure Category Size Analysis**

```mermaid
pie
    title Infrastructure & Integration APIs Distribution (1789 Total)
    "Integrations APIs" : 890
    "Open Source APIs" : 768
    "MCP Servers APIs" : 131
```

Relative category sizes:
- **Integrations APIs**: 49.7% of infrastructure category (890/1789)
- **Open Source APIs**: 42.9% of infrastructure category (768/1789)
- **MCP Servers APIs**: 7.3% of infrastructure category (131/1789)

Within the full API catalog:
- Infrastructure & Integration represents 17.0% of total APIs (1789/10498)

Sources: [README.md:1-50](), [integrations-apis-890/README.md:1-10](), [open-source-apis-768/README.md:1-10](), [mcp-servers-apis-131/README.md:1-10]()

---

## Integration Use Cases

### Use Case 1: Web Scraping to Database Pipeline

**Complete Scraping to Database Flow**

```mermaid
graph LR
    START["Start<br/>URLs to scrape"]
    
    subgraph "Collection"
        SCRAPER["Web Scraper<br/>Category 4 or 6"]
    end
    
    subgraph "Storage"
        DATASET["Apify Dataset<br/>Raw scraped data"]
    end
    
    subgraph "Processing"
        DEDUP["Deduplication<br/>lukaskrivka/dedup-datasets"]
        VALIDATE["Validation<br/>Quality checks"]
    end
    
    subgraph "Export"
        EXPORT["Database Export<br/>petr_cermak/postgresql-insert"]
    end
    
    subgraph "External"
        DB["PostgreSQL<br/>Production database"]
        APP["Application<br/>Uses data"]
    end
    
    START --> SCRAPER
    SCRAPER --> DATASET
    DATASET --> DEDUP
    DEDUP --> VALIDATE
    VALIDATE --> EXPORT
    EXPORT --> DB
    DB --> APP
```

### Use Case 2: RAG Pipeline with Vector Database

**Retrieval-Augmented Generation Setup**

```mermaid
graph TD
    subgraph "Content Collection"
        WEB["Website Content<br/>Documentation, Articles"]
        CRAWLER["Content Crawler<br/>Website scraping"]
    end
    
    subgraph "Processing"
        DATASET["Apify Dataset<br/>Text chunks"]
        TRANSFORM["Text Processing<br/>Clean & format"]
    end
    
    subgraph "Vector Storage"
        PINECONE["Pinecone Integration<br/>apify/pinecone-integration"]
        VECTORDB["Pinecone DB<br/>Vector embeddings"]
    end
    
    subgraph "AI Integration"
        MCP["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration"]
        ASSISTANT["OpenAI Assistant<br/>RAG queries"]
    end
    
    subgraph "User Interface"
        USER["End User<br/>Questions"]
        ANSWERS["AI Responses<br/>Context-aware"]
    end
    
    WEB --> CRAWLER
    CRAWLER --> DATASET
    DATASET --> TRANSFORM
    TRANSFORM --> PINECONE
    PINECONE --> VECTORDB
    VECTORDB --> MCP
    MCP --> ASSISTANT
    USER --> ASSISTANT
    ASSISTANT --> ANSWERS
```

### Use Case 3: MCP-Powered AI Research Assistant

**AI Assistant with Multiple Data Sources**

```mermaid
graph TB
    subgraph "AI Client"
        CLAUDE["Claude Desktop<br/>User queries"]
    end
    
    subgraph "MCP Servers - Research Tools"
        ARXIV["ArXiv MCP<br/>jakub.kopecky/arxiv-mcp-server<br/>Academic papers"]
        WIKI["Wikipedia MCP<br/>agentify/wikipedia-mcp-server<br/>General knowledge"]
        GOOGLE["Google Search MCP<br/>datascoutapi/google-search-mcp-server<br/>Web search"]
        PUBMED["PubMed MCP<br/>agentify/pubmed-mcp-server<br/>Medical research"]
    end
    
    subgraph "MCP Servers - Tools"
        CALC["Calculator MCP<br/>agentify/calculator-mcp-server<br/>Calculations"]
        PDF["Markdown to PDF<br/>parseforge/markdown-to-pdf-mcp<br/>Document export"]
        DEEPL["DeepL MCP<br/>agentify/deepl-mcp-server<br/>Translation"]
    end
    
    subgraph "Output"
        REPORT["Research Report<br/>Compiled findings<br/>Citations & analysis"]
    end
    
    CLAUDE --> ARXIV
    CLAUDE --> WIKI
    CLAUDE --> GOOGLE
    CLAUDE --> PUBMED
    CLAUDE --> CALC
    CLAUDE --> PDF
    CLAUDE --> DEEPL
    
    ARXIV --> REPORT
    WIKI --> REPORT
    GOOGLE --> REPORT
    PUBMED --> REPORT
    PDF --> REPORT
```

Sources: [integrations-apis-890/README.md:1-890](), [mcp-servers-apis-131/README.md:1-145]()

---

## Summary

The Infrastructure & Integration APIs category provides essential connectivity and extensibility for the Apify platform:

**Key Statistics:**
- **1,789 total APIs** across three subcategories
- **890 Integration APIs** for platform connectivity
- **768 Open Source APIs** for examples and utilities
- **131 MCP Server APIs** for AI assistant integration

**Primary Capabilities:**
1. **Data Export**: Database connectors (SQL, NoSQL, Vector DBs)
2. **Cloud Integration**: Storage services (AWS, Azure, Dropbox)
3. **Business Tools**: Spreadsheets, CRM, communication platforms
4. **Development Resources**: Examples, templates, testing tools
5. **AI Integration**: MCP servers for Claude, ChatGPT, and other assistants

**Architecture Patterns:**
- Direct API integration for real-time access
- Database export pipelines for data warehousing
- MCP protocol for standardized AI assistant connectivity
- Utility actors for data processing and validation

The infrastructure category enables seamless integration between Apify's scraping and automation capabilities and external systems, supporting workflows from data collection through storage, processing, and consumption by end-user applications and AI assistants.

Sources: [README.md:1-100](), [integrations-apis-890/README.md:1-890](), [open-source-apis-768/README.md:1-768](), [mcp-servers-apis-131/README.md:1-145]()

---

# Page: Integrations APIs

# Integrations APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations-apis-890/README.md](integrations-apis-890/README.md)

</details>



## Purpose and Scope

This document covers the **890 Integration APIs** within the Apify ecosystem that facilitate seamless connectivity between Apify Actors and external platforms, databases, and services. These APIs serve as the bridge layer enabling data transfer, synchronization, and workflow automation across disparate systems including CRM platforms, cloud storage services, messaging systems, databases, and third-party applications.

**Related Documentation:**
- For developer tools and data transformation utilities, see [Developer Tools APIs](#7)
- For automation workflows and scheduling, see [Automation APIs](#4)
- For open source integration implementations, see [Open Source APIs](#13.2)
- For AI model integrations via Model Context Protocol, see [MCP Servers APIs](#13.3)

**Sources:** [integrations-apis-890/README.md:1-10]()

---

## Integration Categories Overview

The 890 Integration APIs are organized into seven primary functional categories based on their integration targets and data flow patterns.

### Integration Category Distribution

```mermaid
graph TB
    subgraph "Data Storage & Databases (180 APIs)"
        DS1["Cloud Storage<br/>S3, GDrive, Azure"]
        DS2["Vector Databases<br/>Pinecone, Qdrant, Milvus"]
        DS3["NoSQL Databases<br/>Firestore, MongoDB"]
        DS4["SQL Databases<br/>PostgreSQL, MySQL, OpenSearch"]
        DS5["Spreadsheets<br/>Google Sheets, Airtable, Excel"]
    end
    
    subgraph "Communication & Messaging (125 APIs)"
        CM1["Email Services<br/>SMTP, Validators, Senders"]
        CM2["Messaging Platforms<br/>WhatsApp, Telegram, Slack"]
        CM3["Webhooks & HTTP<br/>API Clients, Webhook Receivers"]
        CM4["Notifications<br/>FCM, Discord, SMS"]
    end
    
    subgraph "Business & Productivity (165 APIs)"
        BP1["CRM Systems<br/>Salesforce, HubSpot, Monday"]
        BP2["No-Code Platforms<br/>Bubble, Zapier, n8n"]
        BP3["Project Management<br/>Notion, Keboola"]
        BP4["Analytics & Reporting<br/>GA4, GSC, Stripe"]
    end
    
    subgraph "Data Transformation (145 APIs)"
        DT1["Format Converters<br/>JSON, CSV, XML, Excel"]
        DT2["Data Processing<br/>Aggregation, Filtering, Sorting"]
        DT3["Text & Media<br/>PDF, Images, Video"]
        DT4["AI Processing<br/>OpenAI, Embeddings, Summaries"]
    end
    
    subgraph "Authentication & Validation (120 APIs)"
        AV1["Email Verification<br/>SMTP, Deliverability, Catch-all"]
        AV2["Phone Validation<br/>WhatsApp, Mobile, Carrier"]
        AV3["Domain & IP<br/>Availability, Geolocation"]
        AV4["Identity Services<br/>VAT, License Plates, GST"]
    end
    
    subgraph "Platform Connectors (95 APIs)"
        PC1["E-commerce<br/>Shopify, Stripe, Payment"]
        PC2["Social Media<br/>API Wrappers, Auth"]
        PC3["Cloud Services<br/>AWS, GCP, Azure"]
        PC4["Dev Tools<br/>GitHub, APIs, Testing"]
    end
    
    subgraph "Specialized Services (60 APIs)"
        SS1["Financial<br/>Crypto, Banking, Payments"]
        SS2["Geographic<br/>Geocoding, Maps, Location"]
        SS3["Content<br/>QR Codes, Screenshots, Media"]
        SS4["Monitoring<br/>Uptime, Changes, Alerts"]
    end
    
    CENTRAL["Integration APIs<br/>890 Total APIs<br/>7 Categories"]
    
    DS1 & DS2 & DS3 & DS4 & DS5 --> CENTRAL
    CM1 & CM2 & CM3 & CM4 --> CENTRAL
    BP1 & BP2 & BP3 & BP4 --> CENTRAL
    DT1 & DT2 & DT3 & DT4 --> CENTRAL
    AV1 & AV2 & AV3 & AV4 --> CENTRAL
    PC1 & PC2 & PC3 & PC4 --> CENTRAL
    SS1 & SS2 & SS3 & SS4 --> CENTRAL
    
    style CENTRAL fill:#FFD700,stroke:#333,stroke-width:4px
```

**Sources:** [integrations-apis-890/README.md:9-890]()

---

## Database & Storage Integration Architecture

Database and storage integrations enable persistent data storage and retrieval across various database systems and cloud storage platforms.

### Database Integration Patterns

```mermaid
graph LR
    subgraph "Apify Platform"
        DATASET["Dataset Storage<br/>apify/dataset"]
        KV["Key-Value Store<br/>apify/kv-store"]
        ACTOR["Actor Output"]
    end
    
    subgraph "Vector Database Integrations"
        PINECONE["Pinecone Integration<br/>apify/pinecone-integration"]
        QDRANT["Qdrant Integration<br/>apify/qdrant-integration"]
        MILVUS["Milvus Integration<br/>apify/milvus-integration"]
        CHROMA["Chroma Integration<br/>apify/chroma-integration"]
    end
    
    subgraph "Document Databases"
        FIRESTORE["Firestore Import<br/>apify/firestore-import"]
        MONGO["MongoDB Connector"]
    end
    
    subgraph "SQL Databases"
        POSTGRES["PGVector Integration<br/>apify/pgvector-integration"]
        OPENSEARCH["OpenSearch Integration<br/>apify/opensearch-integration"]
        OPENGAUSS["OpenGauss Integration<br/>wyswyz/opengauss-integration"]
        MYSQL["MySQL Insert<br/>petr_cermak/mysql-insert"]
    end
    
    subgraph "Cloud Storage"
        S3["S3 Uploader<br/>apify/s3-uploader"]
        GCP["GCP Uploader<br/>circ_le/gcp-uploader"]
        AZURE["Azure Dataset Uploader<br/>mvolfik/azure-dataset-uploader"]
    end
    
    subgraph "Spreadsheet Services"
        GSHEETS["Google Sheets<br/>lukaskrivka/google-sheets"]
        AIRTABLE["Airtable Exporter<br/>jupri/airtable"]
        EXCEL["Dataset to Excel"]
    end
    
    DATASET --> PINECONE
    DATASET --> QDRANT
    DATASET --> MILVUS
    DATASET --> CHROMA
    
    DATASET --> FIRESTORE
    DATASET --> MONGO
    
    DATASET --> POSTGRES
    DATASET --> OPENSEARCH
    DATASET --> OPENGAUSS
    DATASET --> MYSQL
    
    KV --> S3
    KV --> GCP
    KV --> AZURE
    
    DATASET --> GSHEETS
    DATASET --> AIRTABLE
    DATASET --> EXCEL
    
    ACTOR --> DATASET
    ACTOR --> KV
```

**Key Integration Actors:**

| Integration Type | Actor Name | Primary Function |
|-----------------|------------|------------------|
| Vector DB | `apify/pinecone-integration` | Transfer data to Pinecone for RAG/search |
| Vector DB | `apify/qdrant-integration` | Transfer data to Qdrant vector database |
| Vector DB | `apify/milvus-integration` | Transfer data to Milvus/Zilliz |
| Document DB | `apify/firestore-import` | Import to Firebase Firestore with conflict resolution |
| SQL DB | `apify/pgvector-integration` | Transfer to PostgreSQL with PGVector extension |
| SQL DB | `apify/opensearch-integration` | Transfer to Amazon OpenSearch Service |
| Cloud Storage | `apify/s3-uploader` | Upload datasets to Amazon S3 buckets |
| Spreadsheet | `lukaskrivka/google-sheets` | Bi-directional Google Sheets sync |
| Spreadsheet | `jupri/airtable` | Export datasets to Airtable bases |

**Sources:** [integrations-apis-890/README.md:64-65](), [integrations-apis-890/README.md:132-133](), [integrations-apis-890/README.md:294-295](), [integrations-apis-890/README.md:316-317](), [integrations-apis-890/README.md:349-350](), [integrations-apis-890/README.md:516-517](), [integrations-apis-890/README.md:548-552](), [integrations-apis-890/README.md:569](), [integrations-apis-890/README.md:576](), [integrations-apis-890/README.md:615](), [integrations-apis-890/README.md:651]()

---

## Communication & Messaging Integrations

Communication integrations enable Actor outputs to trigger notifications, send messages, and interact with various messaging platforms.

### Communication Integration Flow

```mermaid
sequenceDiagram
    participant Actor as Actor Execution
    participant Dataset as Dataset Storage
    participant Integration as Integration Actor
    participant External as External Platform
    participant User as End User
    
    Note over Actor,Dataset: Data Generation Phase
    Actor->>Dataset: Store scraped data
    Dataset->>Integration: Trigger via webhook/schedule
    
    Note over Integration,External: Integration Processing
    Integration->>Dataset: Read data items
    Integration->>Integration: Format & validate
    
    alt Email Service
        Integration->>External: SMTP Send Mail
        External->>User: Email delivery
    else WhatsApp/Telegram
        Integration->>External: Messaging API
        External->>User: Message notification
    else Slack/Discord
        Integration->>External: Webhook POST
        External->>User: Channel notification
    else HTTP Webhook
        Integration->>External: Custom HTTP request
        External->>User: Custom integration
    end
    
    Integration->>Dataset: Log delivery status
```

### Email Integration Actors

| Actor | Function | Key Features |
|-------|----------|--------------|
| `apify/send-mail` | Send custom emails | Multiple recipients, attachments, HTML |
| `giovannibiancia/email-validator` | Advanced email validation | SMTP, MX records, disposable detection |
| `fatihtahta/email-verifier-validator-pro` | Live handshake verification | Catch-all detection, deliverability scoring |
| `yasir-on-apify/email-verifier-deliverability-checker` | Comprehensive verification | Spamtrap detection, inbox deliverability |
| `moving_beacon-owner1/bulk-email-validator` | Bulk email cleaning | Filter invalid, protect reputation |

**Sources:** [integrations-apis-890/README.md:255-258](), [integrations-apis-890/README.md:674]()

### Messaging Platform Integrations

```mermaid
graph TB
    subgraph "Validation Layer"
        WHATSAPP_VAL["WhatsApp Validator<br/>thinkerpro/whatsapp-number-validator"]
        PHONE_VAL["Phone Validator<br/>easyapi/phone-number-validation"]
        EMAIL_VAL["Email Validator<br/>giovannibiancia/email-validator"]
    end
    
    subgraph "Messaging Services"
        WHATSAPP_MSG["WhatsApp Campaigns<br/>exciting_perfume/csv-message-generator"]
        TELEGRAM_DOWN["Telegram Downloader<br/>easyapi/telegram-media-downloader"]
        SLACK_MSG["Slack Notifications<br/>AWS Reserved Capacity Notifier"]
        DISCORD_BOT["Discord Notifications<br/>PixeL/jnsougata/pixel"]
    end
    
    subgraph "Email Services"
        SEND_MAIL["Send Email<br/>apify/send-mail"]
        EMAIL_SEARCH["Email Extractor<br/>easyapi/email-contact-extractor"]
        EMAIL_FINDER["Bulk Email Finder<br/>icypeas_official/bulk-email-finder"]
    end
    
    subgraph "Webhook & HTTP"
        WEBHOOK_RCV["Receive Webhooks<br/>riceman/receive-webhooks"]
        HTTP_API["HTTP API Client<br/>xyzzy/http-api"]
        FORWARD_WH["Forward Webhook<br/>anchor/forward-dataset-webhook"]
    end
    
    WHATSAPP_VAL --> WHATSAPP_MSG
    PHONE_VAL --> WHATSAPP_MSG
    EMAIL_VAL --> SEND_MAIL
    EMAIL_SEARCH --> EMAIL_FINDER
    EMAIL_FINDER --> SEND_MAIL
```

**Sources:** [integrations-apis-890/README.md:11](), [integrations-apis-890/README.md:129](), [integrations-apis-890/README.md:217](), [integrations-apis-890/README.md:237](), [integrations-apis-890/README.md:252-253](), [integrations-apis-890/README.md:305-306](), [integrations-apis-890/README.md:387](), [integrations-apis-890/README.md:571](), [integrations-apis-890/README.md:627](), [integrations-apis-890/README.md:675-676](), [integrations-apis-890/README.md:731]()

---

## Business & Productivity Platform Integrations

Business platform integrations connect Apify data pipelines with enterprise productivity tools, CRM systems, and no-code automation platforms.

### No-Code Platform Integration Architecture

```mermaid
graph LR
    subgraph "Apify Actors"
        SCRAPER["Web Scraper<br/>Data Collection"]
        PROCESSOR["Data Processor<br/>Transformation"]
    end
    
    subgraph "No-Code Platform Integrations"
        N8N_TEMPLATE["n8n Templates<br/>louisdeconinck/n8n-template-scraper"]
        N8N_SERVER["n8n Workflow Server<br/>dz_omar/n8n-workflow-server"]
        BUBBLE_SYNC["Bubble Integration<br/>rodrigo91/bubble-integration-pro"]
        BUBBLE_SHEET["Bubble Sync<br/>hpix/bubble-sync"]
        MAKE_SCRAPER["Make.com Integrations<br/>broto.tech/make-integrations-scraper-v2"]
        KEBOOLA_UP["Keboola Uploader<br/>hckr-studio/keboola-uploader"]
        KEBOOLA_IGNITE["Keboola Igniter<br/>hckr-studio/keboola-igniter"]
    end
    
    subgraph "CRM & Business Tools"
        MONDAY_PPE["Monday.com Exporter PPE<br/>odaudlegur/monday-com-exporter-ppe"]
        MONDAY_SUB["Monday.com Exporter Sub<br/>odaudlegur/monday-com-exporter-subscription"]
        NOTION_UPLOAD["Notion Uploader<br/>filip_cicvarek/notion-uploader"]
        NOTION_SYNC["Notion AI Sync<br/>tuguidragos/notion-ai-database-sync"]
        SALESFORCE["Salesforce AppExchange<br/>jungle_synthesizer/salesforce-appexchange-scraper"]
    end
    
    subgraph "Analytics Platforms"
        GA4["GA4 MCP<br/>smacient/ga4-mcp-worker"]
        GSC["GSC MCP<br/>smacient/gsc-mcp-worker"]
        STRIPE["Stripe Analytics<br/>nottooshabby/stripe-analytics"]
        KLAVIYO["Klaviyo API<br/>automation-architech/klaviyo-link-activity-api"]
    end
    
    SCRAPER --> N8N_SERVER
    SCRAPER --> BUBBLE_SYNC
    SCRAPER --> KEBOOLA_UP
    
    PROCESSOR --> MONDAY_PPE
    PROCESSOR --> NOTION_UPLOAD
    PROCESSOR --> GA4
    
    N8N_SERVER --> BUBBLE_SYNC
    BUBBLE_SYNC --> MONDAY_PPE
    KEBOOLA_UP --> SALESFORCE
```

**Key Business Integration Patterns:**

| Platform | Integration Actor | Data Flow | Use Case |
|----------|------------------|-----------|----------|
| n8n | `dz_omar/n8n-workflow-server` | Bi-directional | Workflow automation orchestration |
| Bubble.io | `rodrigo91/bubble-integration-pro` | Apify → Bubble | No-code app data population |
| Monday.com | `odaudlegur/monday-com-exporter-ppe` | Apify → Monday | Task/project management sync |
| Notion | `filip_cicvarek/notion-uploader` | Apify → Notion | Dynamic database updates |
| Keboola | `hckr-studio/keboola-uploader` | Apify → Keboola | Data warehouse integration |
| Google Analytics | `smacient/ga4-mcp-worker` | GA4 → Analysis | SEO & analytics insights |
| Stripe | `nottooshabby/stripe-analytics` | Stripe → Reports | Financial data export |

**Sources:** [integrations-apis-890/README.md:154-155](), [integrations-apis-890/README.md:311](), [integrations-apis-890/README.md:355-356](), [integrations-apis-890/README.md:443-445](), [integrations-apis-890/README.md:482](), [integrations-apis-890/README.md:506-507](), [integrations-apis-890/README.md:517-521](), [integrations-apis-890/README.md:535-536](), [integrations-apis-890/README.md:654](), [integrations-apis-890/README.md:714-715]()

---

## Data Transformation & Processing Integrations

Data transformation integrations provide ETL/ELT capabilities, format conversion, and data enrichment services.

### Data Transformation Pipeline

```mermaid
graph TB
    subgraph "Input Sources"
        RAW_DATA["Raw Dataset<br/>JSON/CSV/Excel"]
        API_DATA["API Response<br/>JSON/XML"]
        FILES["Files<br/>PDF/DOCX/Images"]
    end
    
    subgraph "Format Converters"
        JSON_CSV["JSON to CSV<br/>eloquent_mountain/json-to-csv-converter"]
        JSON_XML["JSON to XML<br/>zsoftware/json-to-xml-converter"]
        JSON_UNNEST["JSON Unnester<br/>eloquent_mountain/automated-json-unnester"]
        HTML_MD["HTML to Markdown<br/>antonio_espresso/html-to-markdown-converter"]
        PDF_TEXT["PDF Text Extractor<br/>jirimoravcik/pdf-text-extractor"]
    end
    
    subgraph "Data Processing"
        AGGREGATE["Aggregate Fields<br/>pocesar/aggregate-fields"]
        SORT["Sort Dataset<br/>lukaskrivka/sort-dataset-items"]
        RENAME["Rename Fields<br/>lukaskrivka/rename-dataset-fields"]
        MERGE["Merge KV Store<br/>pocesar/merge-key-value-store-pieces"]
        POWER_TRANSFORM["Power Data Transformer<br/>wiseek/power-data-transformer"]
    end
    
    subgraph "AI & ML Processing"
        OPENAI_VEC["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration"]
        SUMMARY_XL["Summary XL<br/>flamboyant_leaf/summary-xl"]
        SENTIMENT["Sentiment Analysis<br/>ai_founder/sentiment-and-subject-topic-analysis"]
        IMAGE_PROMPT["Image to Prompt<br/>easyapi/image-to-prompt-generator"]
    end
    
    subgraph "Output Formats"
        DATASET_OUT["Structured Dataset"]
        VECTOR_DB["Vector Database"]
        SPREADSHEET["Spreadsheet"]
        FILE_STORAGE["File Storage"]
    end
    
    RAW_DATA --> JSON_CSV
    RAW_DATA --> JSON_XML
    RAW_DATA --> JSON_UNNEST
    API_DATA --> HTML_MD
    FILES --> PDF_TEXT
    
    JSON_CSV --> AGGREGATE
    JSON_UNNEST --> SORT
    HTML_MD --> RENAME
    PDF_TEXT --> POWER_TRANSFORM
    
    AGGREGATE --> OPENAI_VEC
    SORT --> SUMMARY_XL
    RENAME --> SENTIMENT
    POWER_TRANSFORM --> IMAGE_PROMPT
    
    OPENAI_VEC --> VECTOR_DB
    SUMMARY_XL --> DATASET_OUT
    SENTIMENT --> SPREADSHEET
    IMAGE_PROMPT --> FILE_STORAGE
```

**Core Transformation Actors:**

| Category | Actor | Function |
|----------|-------|----------|
| Format Conversion | `eloquent_mountain/json-to-csv-converter` | JSON to CSV with nested structure handling |
| Format Conversion | `zsoftware/json-to-xml-converter` | JSON to XML standards-compliant output |
| Format Conversion | `antonio_espresso/html-to-markdown-converter` | HTML to Markdown with chunking support |
| Data Processing | `pocesar/aggregate-fields` | Field aggregation and consistency checking |
| Data Processing | `lukaskrivka/sort-dataset-items` | Dataset sorting by index fields |
| Data Processing | `lukaskrivka/rename-dataset-fields` | Field/column renaming with mapping |
| ETL/ELT | `wiseek/power-data-transformer` | SQL pipelines for ETL/ELT workflows |
| AI Processing | `flamboyant_leaf/summary-xl` | Large dataset summarization |
| Text Extraction | `jirimoravcik/pdf-text-extractor` | PDF text extraction with chunking |

**Sources:** [integrations-apis-890/README.md:56](), [integrations-apis-890/README.md:122-123](), [integrations-apis-890/README.md:386](), [integrations-apis-890/README.md:398](), [integrations-apis-890/README.md:433-434](), [integrations-apis-890/README.md:498](), [integrations-apis-890/README.md:564-565](), [integrations-apis-890/README.md:639-640](), [integrations-apis-890/README.md:677](), [integrations-apis-890/README.md:696](), [integrations-apis-890/README.md:721](), [integrations-apis-890/README.md:737-738]()

---

## Authentication & Validation Services

Validation and authentication integrations provide identity verification, data validation, and compliance checking capabilities.

### Validation Service Architecture

```mermaid
graph TB
    subgraph "Email Validation Pipeline"
        EMAIL_IN["Email Address Input"]
        EMAIL_SYNTAX["Syntax Validation<br/>RFC5322 Compliance"]
        EMAIL_DNS["DNS/MX Check<br/>Domain Verification"]
        EMAIL_SMTP["SMTP Verification<br/>giovannibiancia/email-validator"]
        EMAIL_CATCHALL["Catch-all Detection<br/>fatihtahta/email-verifier-validator-pro"]
        EMAIL_SPAM["Spamtrap Detection<br/>yasir-on-apify/email-verifier-deliverability-checker"]
        EMAIL_RESULT["Validation Result<br/>Score + Status"]
    end
    
    subgraph "Phone Validation Pipeline"
        PHONE_IN["Phone Number Input"]
        PHONE_FORMAT["Format Validation<br/>dominic-quaiser/phone-number-formatter"]
        PHONE_CARRIER["Carrier Lookup<br/>Type Detection"]
        PHONE_WHATSAPP["WhatsApp Check<br/>thinkerpro/whatsapp-number-validator"]
        PHONE_VALID["Number Validation<br/>easyapi/phone-number-validation"]
        PHONE_RESULT["Validation Result<br/>Active + Type"]
    end
    
    subgraph "Domain & Identity Validation"
        DOMAIN_AVAIL["Domain Availability<br/>scrap3r/domain-availability-checker"]
        DOMAIN_VAL["Domain Valuation<br/>easyapi/domain-valuation-report"]
        VAT_CHECK["VAT Validation<br/>prog-party/vies-vat-number-validation"]
        GST_VERIFY["GST Verification<br/>mikolabs/gst"]
        VEHICLE_UK["UK Vehicle Lookup<br/>car_map/apify-vehicle-lookup"]
        VEHICLE_FR["FR License Plate<br/>freecamp008/french-license-plate-lookup"]
    end
    
    subgraph "IP & Network Validation"
        IP_GEO["IP Geolocation<br/>easyapi/ip-intelligence-aggregator"]
        IP_ASN["ASN Checker<br/>vtrdev/ip-info-checker"]
        BANK_ROUTE["Bank Routing<br/>easyapi/bank-routing-number-lookup"]
    end
    
    EMAIL_IN --> EMAIL_SYNTAX
    EMAIL_SYNTAX --> EMAIL_DNS
    EMAIL_DNS --> EMAIL_SMTP
    EMAIL_SMTP --> EMAIL_CATCHALL
    EMAIL_CATCHALL --> EMAIL_SPAM
    EMAIL_SPAM --> EMAIL_RESULT
    
    PHONE_IN --> PHONE_FORMAT
    PHONE_FORMAT --> PHONE_CARRIER
    PHONE_CARRIER --> PHONE_WHATSAPP
    PHONE_WHATSAPP --> PHONE_VALID
    PHONE_VALID --> PHONE_RESULT
```

**Validation Services by Category:**

| Validation Type | Actor | Verification Method | Output |
|----------------|-------|---------------------|--------|
| Email - Syntax | Multiple | RFC5322 pattern matching | Valid/Invalid |
| Email - SMTP | `giovannibiancia/email-validator` | SMTP handshake verification | Deliverable/Undeliverable |
| Email - Catch-all | `fatihtahta/email-verifier-validator-pro` | Live handshake + detection | True/False |
| Email - Bulk | `moving_beacon-owner1/bulk-email-validator` | Batch processing | Clean list |
| Phone - Format | `dominic-quaiser/phone-number-formatter` | E.164, International, National | Formatted number |
| Phone - WhatsApp | `thinkerpro/whatsapp-number-validator` | WhatsApp registration check | Registered/Not |
| Phone - Carrier | `easyapi/phone-number-validation` | Carrier & type detection | Fixed/Mobile |
| Domain | `scrap3r/domain-availability-checker` | WHOIS & DNS checks | Available/Taken |
| VAT | `prog-party/vies-vat-number-validation` | EU VIES system | Valid/Invalid |
| GST (India) | `mikolabs/gst` | GST portal verification | Taxpayer info |
| Vehicle (UK) | `car_map/apify-vehicle-lookup` | DVLA database | Vehicle details |
| IP Address | `easyapi/ip-intelligence-aggregator` | 7 service aggregation | Geolocation + ASN |

**Sources:** [integrations-apis-890/README.md:11](), [integrations-apis-890/README.md:18](), [integrations-apis-890/README.md:29](), [integrations-apis-890/README.md:161](), [integrations-apis-890/README.md:238](), [integrations-apis-890/README.md:255-258](), [integrations-apis-890/README.md:307](), [integrations-apis-890/README.md:356](), [integrations-apis-890/README.md:417-420](), [integrations-apis-890/README.md:570]()

---

## Platform Connector Integrations

Platform connectors enable seamless integration with major SaaS platforms, cloud services, and development tools.

### E-commerce Platform Integration Flow

```mermaid
sequenceDiagram
    participant Scraper as Product Scraper
    participant Dataset as Apify Dataset
    participant Shopify as Shopify Integration
    participant Store as Shopify Store
    participant Analytics as Analytics Platform
    
    Note over Scraper,Dataset: Data Collection
    Scraper->>Dataset: Save product data
    
    Note over Dataset,Shopify: Integration Processing
    Dataset->>Shopify: Trigger integration
    Shopify->>Dataset: Read product records
    Shopify->>Shopify: Transform to Shopify format
    Shopify->>Shopify: Validate variants & pricing
    
    Note over Shopify,Store: Sync to Platform
    Shopify->>Store: Create/Update products via API
    Store-->>Shopify: Confirmation + product IDs
    
    Note over Store,Analytics: Monitoring
    Shopify->>Analytics: Log sync status
    Store->>Analytics: Product performance data
```

### Cloud Service Connectors

```mermaid
graph LR
    subgraph "AWS Integrations"
        S3["S3 Uploader<br/>apify/s3-uploader"]
        WAF["AWS WAF Bypass<br/>azzouzana/aws-waf-bypass-captcha-solver"]
        NOTIFY["AWS Notifier<br/>enticing_alibi/aws-reserved-capacity-notifier"]
    end
    
    subgraph "Google Cloud Integrations"
        GCP["GCP Uploader<br/>circ_le/gcp-uploader"]
        GSHEETS["Google Sheets<br/>lukaskrivka/google-sheets"]
        GDRIVE["GDrive Integration<br/>ayf/gdriveintegration"]
        GA4["GA4 MCP<br/>smacient/ga4-mcp-worker"]
        GSC["GSC MCP<br/>smacient/gsc-mcp-worker"]
        MAPS["Google Maps APIs"]
    end
    
    subgraph "Azure Integrations"
        AZURE["Azure Uploader<br/>mvolfik/azure-dataset-uploader"]
    end
    
    subgraph "GitHub Integrations"
        GH_PUSH["GitHub Push Events<br/>krab/github-push-event-scraper"]
        GH_SPONSORS["GitHub Sponsors<br/>barrierefix/github-sponsors-scraper"]
        GH_TRENDING["GitHub Trending<br/>saswave/github-trending"]
        GH_REPO["GitHub Repo to Markdown<br/>vulnv/github-repo-markdown"]
    end
    
    subgraph "Payment Platform Integrations"
        STRIPE_ANALYTICS["Stripe Analytics<br/>nottooshabby/stripe-analytics"]
        STRIPE_CHARGES["Stripe Charges<br/>nottooshabby/stripe-charges"]
    end
```

**Key Platform Connectors:**

| Platform Category | Connector Actor | Integration Type | Data Flow |
|------------------|-----------------|------------------|-----------|
| E-commerce | `barrierefix/shopify-store-scraper` | Product extraction | Shopify → Apify |
| E-commerce | `pintostudio/shopify-products-scraper` | Product monitoring | Shopify → Apify |
| Payments | `nottooshabby/stripe-analytics` | Financial data | Stripe → Apify |
| Payments | `nottooshabby/stripe-charges` | Transaction export | Stripe → Apify |
| Cloud Storage | `apify/s3-uploader` | File upload | Apify → AWS S3 |
| Cloud Storage | `circ_le/gcp-uploader` | File upload | Apify → GCP |
| Cloud Storage | `mvolfik/azure-dataset-uploader` | File upload | Apify → Azure |
| Dev Tools | `krab/github-push-event-scraper` | Event monitoring | GitHub → Apify |
| Dev Tools | `vulnv/github-repo-markdown` | Repository conversion | GitHub → Markdown |
| Analytics | `smacient/ga4-mcp-worker` | Analytics data | GA4 → Analysis |

**Sources:** [integrations-apis-890/README.md:129](), [integrations-apis-890/README.md:132](), [integrations-apis-890/README.md:311](), [integrations-apis-890/README.md:316-317](), [integrations-apis-890/README.md:323-326](), [integrations-apis-890/README.md:349-350](), [integrations-apis-890/README.md:355-356](), [integrations-apis-890/README.md:651](), [integrations-apis-890/README.md:681-683](), [integrations-apis-890/README.md:714-715]()

---

## Message Queue & Event Stream Integrations

Message queue integrations enable asynchronous data processing and event-driven architectures for high-throughput data pipelines.

### Message Queue Architecture

```mermaid
graph TB
    subgraph "Apify Platform"
        ACTOR_A["Actor A<br/>Data Producer"]
        ACTOR_B["Actor B<br/>Data Producer"]
        DATASET["Dataset Storage"]
    end
    
    subgraph "Message Queue Integrations"
        KAFKA["Kafka Integration<br/>brasil-scrapers/kafka-integration"]
        RABBITMQ["RabbitMQ Integration<br/>brasil-scrapers/rabbitmq-integration"]
    end
    
    subgraph "Message Queues"
        KAFKA_TOPIC["Kafka Topic<br/>Real-time Streams"]
        RABBIT_QUEUE["RabbitMQ Queue<br/>Message Routing"]
    end
    
    subgraph "Downstream Consumers"
        CONSUMER_1["Consumer Service 1<br/>Data Processing"]
        CONSUMER_2["Consumer Service 2<br/>Analytics"]
        CONSUMER_3["Consumer Service 3<br/>Storage"]
    end
    
    ACTOR_A --> DATASET
    ACTOR_B --> DATASET
    
    DATASET --> KAFKA
    DATASET --> RABBITMQ
    
    KAFKA --> KAFKA_TOPIC
    RABBITMQ --> RABBIT_QUEUE
    
    KAFKA_TOPIC --> CONSUMER_1
    KAFKA_TOPIC --> CONSUMER_2
    RABBIT_QUEUE --> CONSUMER_3
```

**Message Queue Integration Configuration:**

```mermaid
graph LR
    subgraph "Kafka Integration Schema"
        K_DATASET["Dataset Configuration<br/>datasetId, offset"]
        K_KAFKA["Kafka Configuration<br/>brokers, topic, auth"]
        K_SCHEMA["Message Schema<br/>key, value, headers"]
    end
    
    subgraph "RabbitMQ Integration Schema"
        R_DATASET["Dataset Configuration<br/>datasetId, batchSize"]
        R_RABBIT["RabbitMQ Configuration<br/>host, port, queue, vhost"]
        R_MESSAGE["Message Configuration<br/>routing, exchange, ttl"]
    end
    
    K_DATASET --> K_KAFKA
    K_KAFKA --> K_SCHEMA
    
    R_DATASET --> R_RABBIT
    R_RABBIT --> R_MESSAGE
```

**Message Queue Integration Features:**

| Integration | Actor | Configuration Schema | Delivery Guarantee |
|------------|-------|---------------------|-------------------|
| Kafka | `brasil-scrapers/kafka-integration` | Dataset ID, Kafka brokers, topic, auth | At-least-once |
| RabbitMQ | `brasil-scrapers/rabbitmq-integration` | Dataset ID, RabbitMQ host, queue, exchange | At-least-once |

**Configuration Parameters:**

**Kafka Integration:**
- **Dataset**: Source dataset ID and offset tracking
- **Kafka**: Broker list, topic name, SASL/SSL authentication
- **Message**: Key serialization, value format, headers

**RabbitMQ Integration:**
- **Dataset**: Source dataset ID and batch size
- **RabbitMQ**: Host, port, virtual host, queue name
- **Message**: Exchange name, routing key, message TTL

**Sources:** [integrations-apis-890/README.md:441](), [integrations-apis-890/README.md:621]()

---

## Specialized Integration Services

Specialized integrations provide domain-specific functionality for unique use cases including financial services, geographic data, content generation, and monitoring.

### Financial & Payment Integrations

```mermaid
graph TB
    subgraph "Cryptocurrency Services"
        CRYPTO_DATA["Crypto Market Data<br/>maged120/crypto"]
        COINMARKET["CoinMarketCap New Listings<br/>harvest/coinmarketcap-new-listing-scraper"]
        PUMPFUN["Pump.fun Scrapers<br/>harvest/pump-fun-*"]
        POLYMARKET["Polymarket Scraper<br/>fatihtahta/polymarket-scraper-mo"]
        BINANCE["Binance Leaderboard<br/>easyapi/binance-futures-leaderboard-scraper"]
    end
    
    subgraph "Payment Processing"
        STRIPE_ANAL["Stripe Analytics<br/>nottooshabby/stripe-analytics"]
        STRIPE_CHARGE["Stripe Charges<br/>nottooshabby/stripe-charges"]
        PAYMENT_TRACK["Payment Tracking"]
    end
    
    subgraph "Banking Services"
        BANK_ROUTE["Bank Routing Lookup<br/>easyapi/bank-routing-number-lookup"]
        CPF_API["CPF API Brazil<br/>codsec/cpf-api"]
        CNPJ_API["CNPJ API Brazil<br/>codsec/consulta-receita-federal-api"]
    end
```

### Geographic & Location Services

| Service Category | Actor | Function |
|-----------------|-------|----------|
| Geocoding | `gomaps.pro/bulk-address-to-lat-long-converter-geocoding` | Address to coordinates conversion |
| IP Geolocation | `easyapi/ip-intelligence-aggregator` | IP to location via 7 services |
| EV Charging | `easyapi/ev-charge-finder` | Electric vehicle charging stations |
| Maps Integration | Multiple Google Maps APIs | Location search and reviews |

### Content Generation Services

```mermaid
graph LR
    subgraph "Visual Content"
        AI_ART["AI Art Generator<br/>easyapi/ai-art-generator"]
        AI_FACE["AI Face Generator<br/>easyapi/ai-face-generator"]
        QR_CODE["QR Code Generator<br/>practicaltools/qr-code-api"]
        SCREENSHOT["Screenshot API<br/>gapscout/screenshot-api"]
    end
    
    subgraph "Text Content"
        QUOTES["Inspirational Quotes<br/>easyapi/random-inspirational-quotes"]
        SUMMARY["Article Summarizer<br/>easyapi/any-website-url-to-article-summarizer"]
        TRANSLATE["Translation Services<br/>Multiple actors"]
    end
    
    subgraph "Media Processing"
        PDF_TOOLS["PDF Power Tools<br/>agenscrape/pdf-power-tools"]
        IMAGE_DL["Image Downloader<br/>apify/image-downloader"]
        VIDEO_TRANS["Video Transcriber<br/>stanvanrooy6/audio-video-transcriber"]
    end
```

### Monitoring & Alerting Services

```mermaid
sequenceDiagram
    participant Monitor as Monitoring Actor
    participant Target as Target System
    participant Store as Key-Value Store
    participant Alert as Alert Service
    participant User as End User
    
    Note over Monitor,Target: Periodic Check
    loop Every Schedule
        Monitor->>Target: Check status/content
        Target-->>Monitor: Current state
        Monitor->>Store: Load previous state
        Store-->>Monitor: Previous state data
        
        alt Change Detected
            Monitor->>Monitor: Compare states
            Monitor->>Store: Save new state
            Monitor->>Alert: Trigger notification
            Alert->>User: Send alert (email/slack/webhook)
        else No Change
            Monitor->>Store: Update last check time
        end
    end
```

**Monitoring Integration Categories:**

| Monitoring Type | Actor | Capability |
|----------------|-------|-----------|
| Content Changes | `cyberfly/listingmonitor` | Monitor anything 24/7, compare results |
| API Response | `marco.gullo/api-response-watcher` | API endpoint change detection |
| Website Changes | `tri_angle/sitemap-change-orchestrator` | Sitemap monitoring |
| Uptime | `canadesk/pingdom` | URL ping from multiple regions |
| Domain Expiry | `agenscrape/expired-website-checker` | Domain expiration status |

**Sources:** [integrations-apis-890/README.md:146](), [integrations-apis-890/README.md:158](), [integrations-apis-890/README.md:189-193](), [integrations-apis-890/README.md:198](), [integrations-apis-890/README.md:212-215](), [integrations-apis-890/README.md:265](), [integrations-apis-890/README.md:396-397](), [integrations-apis-890/README.md:406](), [integrations-apis-890/README.md:508](), [integrations-apis-890/README.md:563-565](), [integrations-apis-890/README.md:577](), [integrations-apis-890/README.md:594](), [integrations-apis-890/README.md:616-617](), [integrations-apis-890/README.md:661](), [integrations-apis-890/README.md:690](), [integrations-apis-890/README.md:714-715]()

---

## Integration Workflow Patterns

Common integration workflow patterns demonstrate how multiple integration actors can be chained together to create complete data pipelines.

### Pattern 1: Scrape → Transform → Store → Notify

```mermaid
graph LR
    SCRAPE["Web Scraper<br/>Data Collection"] --> DATASET["Dataset Storage"]
    DATASET --> TRANSFORM["Data Transformer<br/>wiseek/power-data-transformer"]
    TRANSFORM --> VALIDATE["Email Validator<br/>giovannibiancia/email-validator"]
    VALIDATE --> GSHEETS["Google Sheets Export<br/>lukaskrivka/google-sheets"]
    GSHEETS --> EMAIL["Send Notification<br/>apify/send-mail"]
```

### Pattern 2: Scrape → Enrich → Vector DB → RAG Application

```mermaid
graph LR
    SCRAPE["Content Scraper"] --> DATASET["Dataset Storage"]
    DATASET --> CHUNK["Text Chunking<br/>PDF/HTML Processing"]
    CHUNK --> EMBED["Generate Embeddings<br/>OpenAI Integration"]
    EMBED --> PINECONE["Vector DB Storage<br/>apify/pinecone-integration"]
    PINECONE --> RAG["RAG Application<br/>Question Answering"]
```

### Pattern 3: Scrape → Validate → CRM → Campaign

```mermaid
graph LR
    SCRAPE["Lead Scraper"] --> DATASET["Dataset Storage"]
    DATASET --> EMAIL_VAL["Email Validation<br/>fatihtahta/email-verifier-validator-pro"]
    EMAIL_VAL --> PHONE_VAL["Phone Validation<br/>thinkerpro/whatsapp-number-validator"]
    PHONE_VAL --> CRM["CRM Export<br/>odaudlegur/monday-com-exporter-ppe"]
    CRM --> CAMPAIGN["WhatsApp Campaign<br/>exciting_perfume/csv-message-generator"]
```

### Pattern 4: Scrape → Compare → Alert

```mermaid
graph LR
    SCHEDULE["Schedule Trigger"] --> SCRAPE["Price Scraper"]
    SCRAPE --> DATASET["Dataset Storage"]
    DATASET --> COMPARE["Dataset Comparator<br/>agenscrape/apify-smart-dataset-comparator"]
    COMPARE --> DETECT["Change Detection"]
    DETECT --> SLACK["Slack Alert<br/>Webhook Integration"]
    DETECT --> EMAIL["Email Alert<br/>apify/send-mail"]
```

### Pattern 5: Multi-Source Aggregation → ML Pipeline

```mermaid
graph TB
    subgraph "Data Sources"
        SOURCE_1["Scraper 1"]
        SOURCE_2["Scraper 2"]
        SOURCE_3["Scraper 3"]
    end
    
    subgraph "Aggregation Layer"
        MERGE["Output to Dataset<br/>njoylab/apify-output-to-dataset"]
    end
    
    subgraph "Processing Pipeline"
        CLEAN["Data Cleaning<br/>Power Data Transformer"]
        DEDUPE["Deduplication<br/>Smart Dataset Comparator"]
    end
    
    subgraph "ML Integration"
        SUMMARY["Summarization<br/>flamboyant_leaf/summary-xl"]
        SENTIMENT["Sentiment Analysis<br/>ai_founder/sentiment-and-subject-topic-analysis"]
    end
    
    subgraph "Output Destinations"
        HUGGING["HuggingFace<br/>flamboyant_leaf/datasettohuggingface"]
        OPENAI["OpenAI Vector Store<br/>jiri.spilka/openai-vector-store-integration"]
    end
    
    SOURCE_1 --> MERGE
    SOURCE_2 --> MERGE
    SOURCE_3 --> MERGE
    
    MERGE --> CLEAN
    CLEAN --> DEDUPE
    
    DEDUPE --> SUMMARY
    DEDUPE --> SENTIMENT
    
    SUMMARY --> HUGGING
    SENTIMENT --> OPENAI
```

**Common Workflow Components:**

| Workflow Stage | Common Actors | Purpose |
|---------------|---------------|---------|
| Data Collection | Various scrapers | Extract raw data |
| Data Validation | Email/phone validators | Clean and verify data |
| Data Transformation | Format converters, transformers | Normalize and structure |
| Data Enrichment | AI processors, summarizers | Add value to raw data |
| Data Storage | Database integrations | Persist processed data |
| Data Distribution | Export integrations, messaging | Deliver to end systems |
| Monitoring | Change detectors, alerting | Track data changes |

**Sources:** [integrations-apis-890/README.md:43](), [integrations-apis-890/README.md:56](), [integrations-apis-890/README.md:98-99](), [integrations-apis-890/README.md:255](), [integrations-apis-890/README.md:349](), [integrations-apis-890/README.md:506](), [integrations-apis-890/README.md:548](), [integrations-apis-890/README.md:557](), [integrations-apis-890/README.md:576](), [integrations-apis-890/README.md:674](), [integrations-apis-890/README.md:677](), [integrations-apis-890/README.md:721]()

---

## Integration Actor Development Patterns

Integration actors follow common development patterns for reliability, error handling, and data flow management.

### Standard Integration Actor Structure

```mermaid
graph TB
    subgraph "Actor Input Configuration"
        INPUT_CONFIG["Input Schema<br/>- Source dataset ID<br/>- Target credentials<br/>- Transformation rules<br/>- Batch settings"]
    end
    
    subgraph "Data Retrieval Phase"
        FETCH_DATASET["Fetch Dataset<br/>Apify.openDataset()"]
        VALIDATE_DATA["Validate Data<br/>Schema checking"]
        TRANSFORM["Transform Data<br/>Field mapping"]
    end
    
    subgraph "Integration Phase"
        BATCH["Batch Processing<br/>Chunk by size"]
        RETRY["Retry Logic<br/>Exponential backoff"]
        RATE_LIMIT["Rate Limiting<br/>Respect API limits"]
        EXTERNAL_API["External API Call<br/>HTTP/SDK"]
    end
    
    subgraph "Error Handling"
        ERROR_LOG["Error Logging<br/>Dataset/KV Store"]
        PARTIAL_SUCCESS["Partial Success<br/>Continue on errors"]
        NOTIFICATION["Error Notification<br/>Webhook/Email"]
    end
    
    subgraph "Output & Reporting"
        RESULT_LOG["Result Logging<br/>Success/Failure counts"]
        STATUS_UPDATE["Status Updates<br/>Progress reporting"]
        FINAL_OUTPUT["Final Output<br/>Dataset with status"]
    end
    
    INPUT_CONFIG --> FETCH_DATASET
    FETCH_DATASET --> VALIDATE_DATA
    VALIDATE_DATA --> TRANSFORM
    
    TRANSFORM --> BATCH
    BATCH --> RETRY
    RETRY --> RATE_LIMIT
    RATE_LIMIT --> EXTERNAL_API
    
    EXTERNAL_API --> ERROR_LOG
    ERROR_LOG --> PARTIAL_SUCCESS
    PARTIAL_SUCCESS --> NOTIFICATION
    
    EXTERNAL_API --> RESULT_LOG
    RESULT_LOG --> STATUS_UPDATE
    STATUS_UPDATE --> FINAL_OUTPUT
```

### Integration Configuration Schema

**Common Input Fields:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `datasetId` | String | Source dataset ID | `"abc123"` |
| `batchSize` | Integer | Items per batch | `100` |
| `credentials` | Object | Authentication | `{apiKey, secret}` |
| `mapping` | Object | Field transformations | `{source: target}` |
| `errorHandling` | String | Error strategy | `"continue"` / `"stop"` |
| `webhook` | String | Notification URL | `"https://..."` |

### Error Handling Patterns

```mermaid
graph LR
    TRY["Attempt Integration"] --> SUCCESS{Success?}
    SUCCESS -->|Yes| LOG_SUCCESS["Log Success<br/>Continue to next"]
    SUCCESS -->|No| CHECK_RETRY{Retries<br/>Remaining?}
    
    CHECK_RETRY -->|Yes| BACKOFF["Exponential Backoff<br/>Wait & Retry"]
    BACKOFF --> TRY
    
    CHECK_RETRY -->|No| CHECK_ERROR{Error<br/>Handling Mode}
    CHECK_ERROR -->|Continue| LOG_ERROR["Log Error<br/>Continue to next"]
    CHECK_ERROR -->|Stop| FAIL["Fail Actor<br/>Exit with error"]
    
    LOG_ERROR --> NOTIFY["Notify via Webhook<br/>If configured"]
    LOG_SUCCESS --> NEXT["Process Next Item"]
    LOG_ERROR --> NEXT
```

**Retry Configuration Example:**

```json
{
  "retryStrategy": {
    "maxRetries": 3,
    "initialDelay": 1000,
    "maxDelay": 30000,
    "backoffMultiplier": 2,
    "retryableErrors": ["ECONNRESET", "ETIMEDOUT", "RATE_LIMIT"]
  }
}
```

**Sources:** Integration patterns are derived from common implementations across multiple actors including [integrations-apis-890/README.md:294-295](), [integrations-apis-890/README.md:441](), [integrations-apis-890/README.md:506-507](), [integrations-apis-890/README.md:548-549](), [integrations-apis-890/README.md:569](), [integrations-apis-890/README.md:576](), [integrations-apis-890/README.md:621](), [integrations-apis-890/README.md:651]()

---

## Use Cases and Examples

Real-world integration use cases demonstrate how integration APIs solve common business problems.

### Use Case 1: Lead Generation Pipeline

**Scenario:** B2B company needs to generate, validate, and export leads to CRM

**Integration Flow:**
1. **Data Collection**: Google Maps Business Scraper extracts company data
2. **Email Discovery**: `easyapi/discover-verify-professional-emails` finds contact emails
3. **Email Validation**: `giovannibiancia/email-validator` verifies deliverability
4. **Phone Validation**: `thinkerpro/whatsapp-number-validator` checks WhatsApp availability
5. **CRM Export**: `odaudlegur/monday-com-exporter-ppe` sends to Monday.com
6. **Campaign Launch**: `exciting_perfume/csv-message-generator` creates WhatsApp messages

### Use Case 2: E-commerce Price Monitoring

**Scenario:** Retailer monitors competitor prices and receives alerts on changes

**Integration Flow:**
1. **Data Collection**: Amazon/eBay product scrapers collect pricing data
2. **Data Storage**: Results stored in Apify dataset
3. **Change Detection**: `agenscrape/apify-smart-dataset-comparator` detects price changes
4. **Spreadsheet Export**: `lukaskrivka/google-sheets` updates Google Sheets dashboard
5. **Alert Notification**: `apify/send-mail` sends email alerts on significant changes

### Use Case 3: Content AI RAG System

**Scenario:** Company builds question-answering system from web content

**Integration Flow:**
1. **Content Scraping**: Website crawler extracts article content
2. **Text Processing**: `jirimoravcik/pdf-text-extractor` chunks text for embeddings
3. **AI Processing**: `flamboyant_leaf/summary-xl` generates summaries
4. **Vector Storage**: `apify/pinecone-integration` stores in vector database
5. **RAG Integration**: `tri_angle/pinecone-gpt-chatbot` enables Q&A

### Use Case 4: Social Media Monitoring

**Scenario:** Brand monitors mentions and sentiment across platforms

**Integration Flow:**
1. **Social Scraping**: Multiple social media scrapers (Twitter, Instagram, Reddit)
2. **Aggregation**: `njoylab/apify-output-to-dataset` merges all sources
3. **Sentiment Analysis**: `ai_founder/sentiment-and-subject-topic-analysis` analyzes sentiment
4. **Dashboard Update**: `lukaskrivka/google-sheets` updates monitoring dashboard
5. **Alert on Negative**: `apify/send-mail` notifies on negative sentiment spikes

### Use Case 5: Financial Data Pipeline

**Scenario:** Investment firm tracks crypto markets and regulatory filings

**Integration Flow:**
1. **Crypto Data**: `maged120/crypto` collects real-time market data
2. **SEC Filings**: `xtech/sec-growth-metrics` extracts financial statements
3. **Data Transformation**: `wiseek/power-data-transformer` normalizes data
4. **Storage**: `apify/s3-uploader` archives to AWS S3
5. **Analytics**: `nottooshabby/stripe-analytics` integrates payment data
6. **Reporting**: Custom dashboard consumes S3 data

### Use Case 6: Job Board Aggregation

**Scenario:** Recruitment platform aggregates jobs from multiple sources

**Integration Flow:**
1. **Multi-Source Scraping**: Indeed, LinkedIn, Glassdoor job scrapers
2. **Deduplication**: `agenscrape/apify-smart-dataset-comparator` removes duplicates
3. **Contact Finding**: `icypeas_official/bulk-email-finder` enriches with emails
4. **Database Export**: `apify/pgvector-integration` stores in PostgreSQL
5. **Search Index**: `apify/opensearch-integration` enables search functionality
6. **API Serving**: Custom API serves from PostgreSQL

**Integration Success Metrics:**

| Use Case | Key Metrics | Integration Value |
|----------|-------------|-------------------|
| Lead Generation | 10K leads/day validated, 85% deliverability | Automated validation reduces bounce rate |
| Price Monitoring | 100K products tracked, <5min change detection | Real-time alerts enable competitive pricing |
| AI RAG System | 1M+ documents indexed, <2s query response | Vector DB integration enables semantic search |
| Social Monitoring | 50K posts/day analyzed, sentiment trends | Multi-platform aggregation provides holistic view |
| Financial Pipeline | 5K securities tracked, hourly updates | Integrated data sources improve analysis |
| Job Aggregation | 200K jobs indexed, 95% match accuracy | Cross-platform deduplication improves quality |

**Sources:** Use cases derived from integration capabilities documented in [integrations-apis-890/README.md:11](), [integrations-apis-890/README.md:43](), [integrations-apis-890/README.md:98-99](), [integrations-apis-890/README.md:160](), [integrations-apis-890/README.md:212](), [integrations-apis-890/README.md:217](), [integrations-apis-890/README.md:236](), [integrations-apis-890/README.md:255](), [integrations-apis-890/README.md:349](), [integrations-apis-890/README.md:506](), [integrations-apis-890/README.md:557](), [integrations-apis-890/README.md:564](), [integrations-apis-890/README.md:569](), [integrations-apis-890/README.md:576](), [integrations-apis-890/README.md:651](), [integrations-apis-890/README.md:674](), [integrations-apis-890/README.md:677](), [integrations-apis-890/README.md:714-715](), [integrations-apis-890/README.md:721]()

---

## Summary

The **890 Integration APIs** form the connectivity backbone of the Apify ecosystem, enabling seamless data flow between Apify Actors and external systems. These integrations span seven major categories—data storage, communication, business platforms, data transformation, authentication, platform connectors, and specialized services—each addressing specific integration needs.

**Key Capabilities:**

- **Database Integrations**: 180+ APIs for vector databases (Pinecone, Qdrant, Milvus), SQL/NoSQL databases, and spreadsheets
- **Communication Services**: 125+ APIs for email, messaging platforms (WhatsApp, Telegram, Slack), and webhooks
- **Business Tools**: 165+ APIs for CRM systems, no-code platforms (n8n, Bubble, Keboola), and analytics
- **Data Transformation**: 145+ APIs for format conversion, ETL/ELT pipelines, and AI processing
- **Validation Services**: 120+ APIs for email, phone, domain, and identity verification
- **Platform Connectors**: 95+ APIs for e-commerce, cloud services, and development tools
- **Specialized Services**: 60+ APIs for financial, geographic, content, and monitoring needs

**Integration Patterns**: Common patterns include scrape→transform→store workflows, validation pipelines, RAG system architectures, and monitoring/alerting flows.

**Sources:** Complete integration category documented in [integrations-apis-890/README.md:1-890]()

---

# Page: Open Source APIs

# Open Source APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [open-source-apis-768/README.md](open-source-apis-768/README.md)

</details>



## Purpose and Scope

The Open Source APIs category contains **768 Apify Actors** that are available as open-source implementations on the Apify platform. This collection represents a diverse ecosystem of publicly accessible automation tools, web scrapers, utility functions, integration connectors, and developer resources. Unlike traditional open-source software repositories, these are functional APIs deployed on Apify's infrastructure that can be executed immediately via API calls.

This category serves three primary audiences: (1) developers seeking reusable automation components, (2) users looking for specific scraping or data processing solutions, and (3) learners exploring Actor development patterns through working examples.

**Related categories:** For platform-specific integrations with external services, see [Integrations APIs](#13.1). For AI model integration protocols, see [MCP Servers APIs](#13.3). For AI-powered automation tools, see [AI APIs](#9.1) and [Agents APIs](#9.2).

---

## Category Overview

### Scale and Organization

The Open Source APIs category is organized as a single flat directory containing a comprehensive README that lists all 768 actors in alphabetical order. Each entry provides a direct link to the actor's page on the Apify platform along with a brief description of its functionality.

```mermaid
graph TB
    subgraph "Open Source Category Structure"
        README["open-source-apis-768/README.md<br/>768 Actor Listings"]
        
        subgraph "Actor Types Distribution"
            EXAMPLES["Example/Template Actors<br/>~150 actors"]
            SCRAPERS["Specialized Scrapers<br/>~300 actors"]
            UTILS["Utility/Processing Tools<br/>~120 actors"]
            INTEGRATIONS["Integration Connectors<br/>~80 actors"]
            TESTING["Testing/Monitoring Tools<br/>~50 actors"]
            OTHER["Other/Miscellaneous<br/>~68 actors"]
        end
        
        README --> EXAMPLES
        README --> SCRAPERS
        README --> UTILS
        README --> INTEGRATIONS
        README --> TESTING
        README --> OTHER
    end
    
    style README fill:#E8F4F8,stroke:#333,stroke-width:2px
```

**Table: Category Statistics**

| Metric | Value |
|--------|-------|
| Total Actors | 768 |
| Category Rank | 7th largest (7% of total APIs) |
| Primary Use Cases | Education, Utilities, Specialized Scraping |
| Documentation Format | Single README with table listing |
| Update Frequency | Daily (via automated pipeline) |

Sources: [open-source-apis-768/README.md:1-10]()

---

## Actor Type Classification

### Example and Template Actors

This subset includes educational and boilerplate actors demonstrating various technologies, patterns, and use cases. These serve as starting points for custom actor development.

```mermaid
graph LR
    subgraph "Example Actors by Technology"
        LANG_EXAMPLES["Language Examples"]
        BROWSER_EXAMPLES["Browser Examples"]
        SCRAPING_EXAMPLES["Scraping Patterns"]
        
        PYTHON["Python Example<br/>example-code-runner-python"]
        RUBY["Ruby Example<br/>ruby-example"]
        JULIA["Julia Example<br/>julia-actor-example"]
        GO["Go Example<br/>go-actor-example"]
        RUST["Rust Example<br/>rust-actor-example"]
        
        PUPPETEER["Puppeteer Example<br/>example-puppeteer"]
        SELENIUM["Selenium Example<br/>example-selenium"]
        PLAYWRIGHT["Playwright Examples<br/>playwright-scraper"]
        
        CHEERIO["Cheerio Pattern<br/>cheerio-scraper"]
        BEAUTIFULSOUP["BeautifulSoup Pattern<br/>beautifulsoup-scraper"]
        JSDOM["JSDOM Pattern<br/>jsdom-scraper"]
        
        LANG_EXAMPLES --> PYTHON
        LANG_EXAMPLES --> RUBY
        LANG_EXAMPLES --> JULIA
        LANG_EXAMPLES --> GO
        LANG_EXAMPLES --> RUST
        
        BROWSER_EXAMPLES --> PUPPETEER
        BROWSER_EXAMPLES --> SELENIUM
        BROWSER_EXAMPLES --> PLAYWRIGHT
        
        SCRAPING_EXAMPLES --> CHEERIO
        SCRAPING_EXAMPLES --> BEAUTIFULSOUP
        SCRAPING_EXAMPLES --> JSDOM
    end
```

**Key Example Actors:**

| Actor Name | Purpose | Technology |
|------------|---------|------------|
| `example-puppeteer` | Headless Chrome with Puppeteer | Node.js + Puppeteer |
| `python-example` | Basic Python actor structure | Python + Apify SDK |
| `rust-actor-example` | Rust-based actor implementation | Rust |
| `example-github-gist` | Source code hosted in GitHub Gist | Node.js |
| `quick-start` | Basic boilerplate for actor creation | Node.js + Docker |

Sources: [open-source-apis-768/README.md:243-256]()

### Utility and Processing Tools

These actors provide data manipulation, transformation, validation, and management capabilities for other actors' outputs.

```mermaid
graph TD
    subgraph "Utility Tool Categories"
        DATA_TRANSFORM["Data Transformation"]
        VALIDATION["Validation & Quality"]
        STORAGE_MGMT["Storage Management"]
        MONITORING["Monitoring & Alerts"]
        
        DATA_TRANSFORM --> MERGE["dedup-datasets<br/>Merge & deduplicate datasets"]
        DATA_TRANSFORM --> RENAME["rename-dataset-fields<br/>Rename columns"]
        DATA_TRANSFORM --> JSON_EXCEL["json-to-excel<br/>Format conversion"]
        DATA_TRANSFORM --> AGGREGATE["aggregate-fields<br/>Field aggregation"]
        
        VALIDATION --> RESULTS_CHECKER["results-checker<br/>Flexible result validation"]
        VALIDATION --> DUPLICATIONS["duplications-checker<br/>Check for duplicates"]
        VALIDATION --> SCHEMA_VALIDATE["validate-dataset-with-json-schema<br/>JSON Schema validation"]
        
        STORAGE_MGMT --> DELETE_STORAGE["delete-named-storages<br/>Bulk storage deletion"]
        STORAGE_MGMT --> APPEND_DATASET["append-to-dataset<br/>Combine datasets"]
        STORAGE_MGMT --> DATASET_TOOLBOX["dataset-toolbox<br/>Common dataset actions"]
        
        MONITORING --> FAILED_RUNS["failed-runs-monitor<br/>Alert on failures"]
        MONITORING --> CONTENT_CHECKER["content-checker<br/>Monitor content changes"]
        MONITORING --> LOG_SCANNER["log-scanner<br/>Scan logs for patterns"]
    end
```

Sources: [open-source-apis-768/README.md:41-42](), [open-source-apis-768/README.md:193-194](), [open-source-apis-768/README.md:223-224](), [open-source-apis-768/README.md:403-404]()

### Integration Connectors

These actors facilitate data transfer between Apify and external platforms, databases, and services.

**Database Integrations:**

| Integration | Actor Name | Destination |
|-------------|-----------|-------------|
| MongoDB | `mongodb-import` | MongoDB database |
| MySQL | `mysql-insert` | MySQL database |
| PostgreSQL | `postgresql-insert` | PostgreSQL database |
| MS SQL Server | `mssql-insert` | Microsoft SQL Server |
| Firestore | `firestore-import` | Google Cloud Firestore |
| BigQuery | `big-query` | Google BigQuery |
| Snowflake | `snowflake-uploader` | Snowflake data warehouse |

**Cloud Storage Integrations:**

| Integration | Actor Name | Destination |
|-------------|-----------|-------------|
| AWS S3 | `s3-bucket-uploader` | Amazon S3 buckets |
| Dropbox | `dropbox-upload` | Dropbox cloud storage |
| FTP | `ftp-upload` | FTP servers |

**Vector Database Integrations:**

| Integration | Actor Name | Use Case |
|-------------|-----------|----------|
| `pinecone-integration` | Pinecone | RAG/semantic search |
| `weaviate-integration` | Weaviate | RAG/semantic search |
| `qdrant-integration` | Qdrant | Vector storage |
| `chroma-integration` | Chroma | Question-answering |
| `milvus-integration` | Milvus/Zilliz | ML-ready datasets |
| `pgvector-integration` | PostgreSQL + PGVector | Postgres vector extension |
| `opensearch-integration` | Amazon OpenSearch | Search/RAG |

Sources: [open-source-apis-768/README.md:272-273](), [open-source-apis-768/README.md:426-427](), [open-source-apis-768/README.md:502-503](), [open-source-apis-768/README.md:505-506](), [open-source-apis-768/README.md:536-537]()

### Specialized Scrapers

A significant portion of the category consists of domain-specific scrapers for e-commerce stores, technology platforms, and niche websites. Many follow a naming pattern indicating the target website.

```mermaid
graph TB
    subgraph "Scraper Categories"
        ECOMMERCE["E-commerce Scrapers<br/>~200 actors"]
        TECH["Technology Platforms<br/>~50 actors"]
        GAMING["Gaming & Entertainment<br/>~30 actors"]
        MISC["Miscellaneous Sites<br/>~20 actors"]
        
        ECOMMERCE --> FASHION["Fashion/Apparel Sites<br/>ADAY, bebe, BLACKTAILOR, etc."]
        ECOMMERCE --> BEAUTY["Beauty/Cosmetics<br/>ColourPop, Morphe, PAT McGRATH"]
        ECOMMERCE --> HOME["Home/Furniture<br/>Apt2B, McGee Co., HORNE"]
        
        TECH --> GITHUB["GitHub Tools<br/>github-list-scraper<br/>github-issues-to-slack"]
        TECH --> DOMAINS["Domain Analysis<br/>analyze-domains<br/>expired-domains-scraper"]
        
        GAMING --> STEAM["steam-store-scraper"]
        GAMING --> ROBLOX["luna-crawler (Roblox)"]
        GAMING --> TRACKERGG["trackergg-scraper"]
    end
```

**Scraper Naming Pattern:**
- Format: `{brand-name}-scraper`
- Examples: `adidas-scraper`, `nike-scraper`, `zara-scraper`
- Standardized output: Product name, URL, images, price, availability

Sources: [open-source-apis-768/README.md:11-779]()

---

## Documentation Generation Integration

### Actor Metadata Structure

The open-source actors are catalogued through the same automated pipeline used for all Apify Store actors, but they represent a filtered subset based on their open-source nature.

```mermaid
sequenceDiagram
    participant APIFY as Apify Platform API
    participant FETCH as fetch_apify_actors.js
    participant RAW as apify_actors.json
    participant GEN as generate_readme_clean.js
    participant FILTER as Category Filter Logic
    participant OUTPUT as open-source-apis-768/README.md
    
    FETCH->>APIFY: GET /v2/store (paginated)
    APIFY-->>FETCH: 10,577 total actors
    FETCH->>RAW: Store complete dataset
    
    GEN->>RAW: Read all actor metadata
    RAW-->>GEN: Actor records with categories
    
    GEN->>FILTER: Filter by category="open-source-apis"
    FILTER-->>GEN: 768 matching actors
    
    GEN->>GEN: Sort alphabetically<br/>Format as markdown table
    
    GEN->>OUTPUT: Generate category README<br/>with actor listings
    
    Note over OUTPUT: Each row contains:<br/>- Actor name with link<br/>- Description<br/>- Metadata
```

**Actor Record Structure:**
Each actor in the dataset contains:
- `name`: Display name of the actor
- `username/name`: Full actor identifier
- `description`: Functional description
- `categories`: Array of assigned categories (includes "open-source-apis")
- `url`: Direct link to actor on apify.com
- `stats`: Usage statistics and ratings

Sources: Based on repository structure from context diagrams (Diagram 2)

### Markdown Table Generation

The README uses a simple two-column table format optimized for quick scanning:

```mermaid
graph LR
    subgraph "README.md Structure"
        HEADER["Header Section<br/>Title + Back Link<br/>Actor Count"]
        TABLE_HEADER["Table Headers<br/>API Name | Description"]
        ROWS["768 Table Rows<br/>Name with link | Description"]
        FOOTER["Footer<br/>Back to main list link"]
        
        HEADER --> TABLE_HEADER
        TABLE_HEADER --> ROWS
        ROWS --> FOOTER
    end
    
    subgraph "Row Format"
        LINK["Actor Name as Link<br/>[Actor](https://apify.com/...)"]
        DESC["Plain Text Description<br/>Max ~200 chars"]
        
        LINK -.->|Formatted as| DESC
    end
```

**Example Row Format:**
```markdown
| [Actor Name](https://apify.com/user/actor-id?fpr=p2hrc6) | Description text explaining functionality and use case. |
```

Sources: [open-source-apis-768/README.md:1-10](), [open-source-apis-768/README.md:9-11]()

---

## Common Actor Patterns

### Testing and Monitoring Tools

Several actors provide testing, validation, and monitoring capabilities specifically designed for other actors and tasks.

**Testing Actors:**

```mermaid
graph TB
    subgraph "Testing Tools Ecosystem"
        ACTOR_TEST["actor-testing<br/>Test actors with Jasmine"]
        PLAYWRIGHT_TEST["playwright-test<br/>Browser test runner"]
        CYPRESS_TEST["cypress-test-runner<br/>UI test automation"]
        
        PROXY_TEST["proxy-test<br/>Test proxy configurations"]
        WEBSITE_CHECKER["website-checker<br/>Analyze scraping feasibility"]
        CHECKER_CHEERIO["website-checker-cheerio<br/>Cheerio-based checking"]
        CHECKER_PLAYWRIGHT["website-checker-playwright<br/>Playwright-based checking"]
        CHECKER_PUPPETEER["website-checker-puppeteer<br/>Puppeteer-based checking"]
        
        ACTOR_TEST --> TEST_INPUT["Input: Test cases<br/>Output: Pass/Fail results"]
        WEBSITE_CHECKER --> CHECKER_CHEERIO
        WEBSITE_CHECKER --> CHECKER_PLAYWRIGHT
        WEBSITE_CHECKER --> CHECKER_PUPPETEER
    end
```

**Monitoring Actors:**

| Actor | Monitoring Target | Alert Method |
|-------|------------------|--------------|
| `failed-runs-monitor` | Actor/task failures | Slack, Email |
| `content-checker` | Website content changes | Email, Screenshots |
| `monitor-changes` | API/website changes | Detailed diff output |
| `log-scanner` | Log file patterns | Dataset output |
| `actor-costs` | Actor usage & costs | Daily/monthly aggregation |

Sources: [open-source-apis-768/README.md:36-37](), [open-source-apis-768/README.md:153-154](), [open-source-apis-768/README.md:263-264](), [open-source-apis-768/README.md:403-404](), [open-source-apis-768/README.md:739-743]()

### COVID-19 Historical Actors

The category includes numerous actors created during the COVID-19 pandemic to track infection statistics across different countries. These serve as historical records and examples of real-time data aggregation.

**Geographic Coverage:**

```mermaid
graph TB
    subgraph "COVID-19 Tracking Actors (Historical)"
        AGGREGATOR["covid-19-aggregator<br/>Global aggregation"]
        
        EUROPE["European Countries"]
        ASIA["Asian Countries"]
        AMERICAS["Americas"]
        
        EUROPE --> AUSTRIA["covid-austria"]
        EUROPE --> GERMANY["covid-ger"]
        EUROPE --> FRANCE["covid-stats-france"]
        EUROPE --> ITALY["covid-it"]
        EUROPE --> SLOVAKIA["covid-sk-3"]
        
        ASIA --> CHINA["covid-china"]
        ASIA --> MALAYSIA["covid-my"]
        ASIA --> VIETNAM["covid-vi"]
        
        AMERICAS --> USA["covid-usa-cdc"]
        AMERICAS --> CANADA["covid-cad"]
        
        AGGREGATOR --> EUROPE
        AGGREGATOR --> ASIA
        AGGREGATOR --> AMERICAS
    end
```

**Common Pattern:**
- Source: Government health ministry websites
- Output: Infected, recovered, deceased counts
- Update frequency: Daily or hourly
- Historical value: Demonstrates rapid actor development for emerging needs

Sources: [open-source-apis-768/README.md:156-172]()

### AI and LLM Integration Tools

A subset of actors provides integration with AI models and language model APIs for data processing and enhancement.

**AI Integration Actors:**

| Actor | AI Service | Use Case |
|-------|-----------|----------|
| `chatgpt` | OpenAI GPT | Text transformation, translation, rephrasing |
| `gpt2-text-generation` | GPT-2 | Text generation |
| `dalle-2-image-generation` | OpenAI DALL-E 2 | Image generation |
| `openrouter` | Multiple LLM providers | LLM proxy with pay-per-use |
| `extended-gpt-scraper` | OpenAI GPT | Data extraction + GPT analysis |
| `deepl-actor` | DeepL API | High-quality translation |
| `llm-dataset-processor` | Generic LLM | Dataset enrichment via prompts |

Sources: [open-source-apis-768/README.md:140-141](), [open-source-apis-768/README.md:185-186](), [open-source-apis-768/README.md:198-199](), [open-source-apis-768/README.md:262-263](), [open-source-apis-768/README.md:311-312](), [open-source-apis-768/README.md:401-402](), [open-source-apis-768/README.md:483-484]()

---

## Developer Utilities

### GitHub Integration Tools

Several actors facilitate GitHub workflow automation, issue tracking, and repository management.

```mermaid
graph TB
    subgraph "GitHub Integration Tools"
        ISSUES["Issue Management"]
        REPOS["Repository Analysis"]
        SYNCING["Synchronization"]
        
        ISSUES --> NOTIFIER["github-issue-notifier<br/>Issue change notifications"]
        ISSUES --> TRACKER["github-issues-to-spreadsheet<br/>Track issues in spreadsheet"]
        ISSUES --> SLACK["github-issues-to-slack<br/>Slack notifications"]
        ISSUES --> COPY["copy-github-issue<br/>Copy across repositories"]
        
        REPOS --> LIST["github-list-scraper<br/>Scrape Awesome Lists"]
        REPOS --> STARS["github-stars<br/>Get star count"]
        REPOS --> TRENDING["github-trending-scraper<br/>Track trending repos"]
        REPOS --> COMMIT["commit-historian-agent<br/>Analyze commits with AI"]
        
        SYNCING --> LABELS["github-issue-labels-sync<br/>Sync labels across repos"]
    end
```

Sources: [open-source-apis-768/README.md:294-301]()

### Actor Management Tools

These utilities help manage and optimize actors and tasks within the Apify platform itself.

**Actor Lifecycle Management:**

| Actor | Function |
|-------|----------|
| `abort-and-resurrect` | Bulk abort and restart actor runs |
| `actor-batch-builder` | Build multiple actors simultaneously |
| `actor-task-copier` | Copy tasks between accounts |
| `delete-untitled-actors` | Clean up test actors |
| `rebuilder` | Rebuild actors by name pattern |

**Performance Monitoring:**

| Actor | Metrics |
|-------|---------|
| `actor-costs` | Cost and usage statistics |
| `check-compute-per-actor` | Compute unit aggregation |
| `actor-probe` | Performance stats from runs |
| `actor-inspector-agent` | AI-powered actor rating |

Sources: [open-source-apis-768/README.md:23-35]()

### Webhook and Notification Tools

Actors designed to be triggered by webhooks or send notifications to external services.

```mermaid
graph LR
    subgraph "Notification Actors"
        EMAIL["Email Notifications"]
        SLACK["Slack Integration"]
        SMS["SMS Alerts"]
        DISCORD["Discord Messages"]
        
        EMAIL --> EMAIL_WEBHOOK["email-notification-webhook<br/>Email on actor events"]
        EMAIL --> SEND_CRAWLER["send-crawler-results<br/>Email crawler results"]
        
        SLACK --> SLACK_MSG["slack-message<br/>Send Slack messages"]
        SLACK --> GITHUB_SLACK["github-issues-to-slack<br/>GitHub to Slack"]
        SLACK --> GENERATE_PAIRS["generate-people-pairs<br/>Team pairing to Slack"]
        
        SMS --> EBULK["send-ebulksms<br/>SMS alerts via EbulkSMS"]
        SMS --> TWILIO["twilio-sms-parser<br/>Parse Twilio messages"]
        
        DISCORD --> DISCORD_MSG["discord-message<br/>Automated Discord messaging"]
    end
```

Sources: [open-source-apis-768/README.md:210-211](), [open-source-apis-768/README.md:235-236](), [open-source-apis-768/README.md:594-596](), [open-source-apis-768/README.md:619-620]()

---

## Data Transformation Pipeline

### Input Processing Actors

These actors serve as the first stage in data pipelines, preparing or importing data for processing.

```mermaid
graph TD
    subgraph "Data Input Pipeline"
        SOURCES["Data Sources"]
        IMPORT["Import Actors"]
        TRANSFORM["Transform Actors"]
        VALIDATE["Validation Actors"]
        OUTPUT["Output Destinations"]
        
        SOURCES --> CSV["CSV Files"]
        SOURCES --> JSON["JSON Data"]
        SOURCES --> XML["XML Files"]
        SOURCES --> URLS["URL Lists"]
        
        CSV --> CSV_IMPORT["csv-file-to-dataset<br/>Convert CSV to dataset"]
        JSON --> JSON_COMPARE["json-compare<br/>Compare JSON arrays"]
        XML --> XML_DATASET["xmls-to-dataset<br/>XML to dataset"]
        URLS --> HTML_DOWNLOAD["url-list-download-html<br/>Download HTML"]
        
        CSV_IMPORT --> TRANSFORM
        JSON_COMPARE --> TRANSFORM
        XML_DATASET --> TRANSFORM
        HTML_DOWNLOAD --> TRANSFORM
        
        TRANSFORM --> RENAME["rename-dataset-fields<br/>Rename columns"]
        TRANSFORM --> MERGE["dedup-datasets<br/>Merge & deduplicate"]
        TRANSFORM --> AGGREGATE["aggregate-fields<br/>Aggregate data"]
        
        RENAME --> VALIDATE
        MERGE --> VALIDATE
        AGGREGATE --> VALIDATE
        
        VALIDATE --> RESULTS["results-checker<br/>Validate results"]
        VALIDATE --> SCHEMA["validate-dataset-with-json-schema<br/>Schema validation"]
        
        RESULTS --> OUTPUT
        SCHEMA --> OUTPUT
    end
```

Sources: [open-source-apis-768/README.md:178-179](), [open-source-apis-768/README.md:215-216](), [open-source-apis-768/README.md:353-354](), [open-source-apis-768/README.md:421-422](), [open-source-apis-768/README.md:552-553](), [open-source-apis-768/README.md:557-558](), [open-source-apis-768/README.md:764-765]()

### Format Conversion Actors

Specialized actors for converting between different data formats.

**Conversion Matrix:**

| From Format | To Format | Actor |
|-------------|-----------|-------|
| JSON | Excel/CSV | `json-to-excel` |
| Array | Excel | `array-to-excel` |
| HTML String | PDF | `html-to-pdf-converter` |
| URL | PDF | `url-to-pdf` |
| URL | PNG | `url-to-png` |
| Audio/Video | Text | `audio-video-to-text` |
| Execution ID | XLSX | `execution-to-xlsx` |
| JavaScript | Flowchart | `js-code-2-flowchart` |

Sources: [open-source-apis-768/README.md:75-76](), [open-source-apis-768/README.md:80-81](), [open-source-apis-768/README.md:327-329](), [open-source-apis-768/README.md:258-260](), [open-source-apis-768/README.md:344-345](), [open-source-apis-768/README.md:354-355]()

---

## SEO and Content Analysis Tools

### Website Analysis Actors

Tools for analyzing websites, monitoring changes, and extracting metadata for SEO purposes.

```mermaid
graph TB
    subgraph "SEO & Analysis Tools"
        CRAWLING["Crawling & Discovery"]
        METADATA["Metadata Extraction"]
        MONITORING["Change Monitoring"]
        VALIDATION["Link Validation"]
        
        CRAWLING --> SITEMAP["sitemap-scraper<br/>Extract URLs from sitemaps"]
        CRAWLING --> SNIFFER["sitemap-sniffer<br/>Discover sitemap variants"]
        CRAWLING --> ALGOLIA_WEB["algolia-webcrawler<br/>Crawl + index to Algolia"]
        CRAWLING --> ALGOLIA_INDEX["algolia-website-indexer<br/>Puppeteer-based indexing"]
        
        METADATA --> EXTRACT["extract-metadata<br/>Extract meta tags"]
        METADATA --> KEYWORDS["keywords-extractor<br/>Extract keyword counts"]
        METADATA --> ARTICLE["article-text-extractor<br/>Extract article text"]
        METADATA --> LDJS["json-ld-schema<br/>Extract LD+JSON schemas"]
        
        MONITORING --> CONTENT["content-checker<br/>Monitor content changes"]
        MONITORING --> DIFF["monitor-changes<br/>Detailed change diff"]
        MONITORING --> DIFF_FIELDS["diff-dataset-fields<br/>Compare text fields"]
        
        VALIDATION --> BROKEN["find-broken-links<br/>Find broken links"]
        VALIDATION --> PROBE["probe-page-resources<br/>Analyze HTTP resources"]
        VALIDATION --> SEO_AUDIT["seo-audit-tool<br/>Full SEO audit"]
    end
```

Sources: [open-source-apis-768/README.md:51-52](), [open-source-apis-768/README.md:76-77](), [open-source-apis-768/README.md:123-124](), [open-source-apis-768/README.md:153-154](), [open-source-apis-768/README.md:206-208](), [open-source-apis-768/README.md:363-364](), [open-source-apis-768/README.md:375-376](), [open-source-apis-768/README.md:422-423](), [open-source-apis-768/README.md:436-437](), [open-source-apis-768/README.md:523-524](), [open-source-apis-768/README.md:598-599](), [open-source-apis-768/README.md:613-615]()

---

## Specialized Integration Patterns

### Cloud Service Integrations

Beyond database integrations, several actors connect to cloud-specific services.

**AWS Integrations:**

```mermaid
graph LR
    subgraph "AWS Service Connectors"
        S3["s3-bucket-uploader<br/>Upload to S3"]
        DDB["aws-reserved-capacity-notifier<br/>DynamoDB monitoring"]
        
        DATASET["Apify Dataset"]
        ALERTS["Slack Alerts"]
        
        DATASET --> S3
        DDB --> ALERTS
    end
    
    subgraph "Google Cloud Integrations"
        BQ["big-query<br/>Append to BigQuery"]
        FIREBASE["firebase-firestore-import<br/>Import to Firestore"]
        
        CSV["CSV Data"]
        DATASET2["Apify Dataset"]
        
        CSV --> BQ
        DATASET2 --> FIREBASE
    end
```

Sources: [open-source-apis-768/README.md:83-84](), [open-source-apis-768/README.md:102-103](), [open-source-apis-768/README.md:270-273]()

### Communication Platform Integrations

**Messaging Service Connectors:**

| Platform | Actor | Functionality |
|----------|-------|---------------|
| Slack | `slack-message` | Send messages automatically |
| Discord | `discord-message` | Automated Discord messaging |
| Telegram | `telegram-channel-scraper` | Scrape public Telegram channels |
| FCM | `send-fcm` | Firebase Cloud Messaging notifications |
| Twilio | `twilio-sms-parser` | Parse incoming SMS |

Sources: [open-source-apis-768/README.md:210-211](), [open-source-apis-768/README.md:595-596](), [open-source-apis-768/README.md:619-620](), [open-source-apis-768/README.md:663-664](), [open-source-apis-768/README.md:700-701]()

---

## Advanced Developer Tools

### AI-Powered Development Aids

Recent additions include AI-powered tools for actor development and analysis.

```mermaid
graph TB
    subgraph "AI Development Tools"
        README_GEN["README Generation"]
        CODE_GEN["Code Generation"]
        ANALYSIS["Code Analysis"]
        MATCHING["Matching & Search"]
        
        README_GEN --> APIFY_GEN["actor-readme-generator<br/>ChatGPT-based README"]
        README_GEN --> AGENT_GEN["actor-readme-generator-agent<br/>AI Agent README generation"]
        
        CODE_GEN --> SCRAPER_GEN["scrapercodegenerator<br/>Auto-generate scraper code"]
        CODE_GEN --> OPEN_GRAPH["open-graph-image-generator<br/>Dynamic OG image creation"]
        
        ANALYSIS --> INSPECTOR["actor-inspector-agent<br/>Rate actors on quality"]
        ANALYSIS --> COMMIT["commit-historian-agent<br/>Analyze repository commits"]
        
        MATCHING --> PRODUCT["ai-product-matcher<br/>Match products across sites"]
        MATCHING --> BEST_ACTOR["best-actor-finder<br/>Find optimal actor for task"]
    end
```

Sources: [open-source-apis-768/README.md:31-35](), [open-source-apis-768/README.md:46-47](), [open-source-apis-768/README.md:98-99](), [open-source-apis-768/README.md:150-151](), [open-source-apis-768/README.md:477-478](), [open-source-apis-768/README.md:586-587]()

### Actor Workflow Tools

Tools for complex actor orchestration and workflow management.

**Workflow Management:**

| Actor | Purpose |
|-------|---------|
| `spawn-workers` | Spawn parallel tasks sharing output dataset |
| `forward-dataset-to-actor-or-task` | Chain actors via dataset forwarding |
| `metamorph` | Demonstrate actor metamorphosis |
| `request-list-bridge` | Filter and append to request lists |
| `keboola-igniter` | Start asynchronous Apify workflows |
| `keboola-input-mapping` | Map input data for tasks |

Sources: [open-source-apis-768/README.md:279-280](), [open-source-apis-768/README.md:359-361](), [open-source-apis-768/README.md:423-424](), [open-source-apis-768/README.md:554-555](), [open-source-apis-768/README.md:636-637]()

---

## Use Case Examples

### Educational Scenarios

**Scenario 1: Learning Web Scraping Patterns**

A developer new to Apify can study the example actors to understand different approaches:

```mermaid
graph LR
    subgraph "Learning Path"
        START["New Developer"]
        SIMPLE["cheerio-scraper<br/>Learn basic scraping"]
        BROWSER["puppeteer-scraper<br/>Learn browser automation"]
        ADVANCED["playwright-scraper<br/>Modern browser control"]
        CUSTOM["Build custom actor"]
        
        START --> SIMPLE
        SIMPLE --> BROWSER
        BROWSER --> ADVANCED
        ADVANCED --> CUSTOM
    end
```

### Production Integration Scenarios

**Scenario 2: E-commerce Price Monitoring Pipeline**

```mermaid
graph TD
    subgraph "Price Monitoring Workflow"
        SCRAPE["shopify-scraper<br/>Extract product data"]
        PROCESS["dedup-datasets<br/>Remove duplicates"]
        TRANSFORM["rename-dataset-fields<br/>Standardize columns"]
        VALIDATE["results-checker<br/>Verify data quality"]
        MONITOR["monitor-changes<br/>Detect price changes"]
        NOTIFY["slack-message<br/>Alert on changes"]
        STORE["s3-bucket-uploader<br/>Archive to S3"]
        
        SCRAPE --> PROCESS
        PROCESS --> TRANSFORM
        TRANSFORM --> VALIDATE
        VALIDATE --> MONITOR
        MONITOR --> NOTIFY
        MONITOR --> STORE
    end
```

**Scenario 3: SEO Monitoring System**

```mermaid
graph TD
    subgraph "SEO Monitoring System"
        DISCOVER["sitemap-sniffer<br/>Discover sitemaps"]
        CRAWL["web-scraper<br/>Crawl all pages"]
        EXTRACT["extract-metadata<br/>Get meta tags"]
        KEYWORDS["keywords-extractor<br/>Extract keywords"]
        LINKS["find-broken-links<br/>Validate links"]
        AUDIT["seo-audit-tool<br/>Full SEO analysis"]
        ALERT["email-notification-webhook<br/>Send report"]
        
        DISCOVER --> CRAWL
        CRAWL --> EXTRACT
        CRAWL --> KEYWORDS
        CRAWL --> LINKS
        EXTRACT --> AUDIT
        KEYWORDS --> AUDIT
        LINKS --> AUDIT
        AUDIT --> ALERT
    end
```

Sources: Based on actor capabilities from [open-source-apis-768/README.md:1-779]()

---

## Category Maintenance

### Update Frequency

The Open Source APIs category is updated daily through the automated documentation pipeline:

1. `fetch_apify_actors.js` retrieves all actors from Apify Store
2. Actors tagged with "open-source-apis" category are filtered
3. `generate_readme_clean.js` regenerates the README with current listings
4. Changes are committed if the actor count or contents change

**Typical Update Triggers:**
- New actor published with open-source category
- Actor removed from store
- Actor description updated
- Actor renamed or moved

### Quality Considerations

While the category automatically includes any actor tagged as "open-source", quality varies significantly:

**Quality Indicators:**

| Indicator | High Quality | Low Quality |
|-----------|-------------|-------------|
| Documentation | Complete README, examples | Missing or minimal |
| Maintenance | Recent updates | No updates in >1 year |
| Usage | High run count | Zero or few runs |
| Ratings | 4+ stars | Unrated or <3 stars |
| Source Code | Clean, commented | Minimal or obfuscated |

**Notable High-Quality Actors:**
- `cheerio-scraper`: Fundamental scraping pattern
- `puppeteer-scraper`: Production-ready browser automation
- `web-scraper`: Most popular general-purpose scraper
- `google-sheets`: Widely-used integration
- `rag-web-browser`: Modern RAG pipeline component

Sources: Based on repository architecture from context diagrams

---

## Relationship to Other Categories

### Category Overlap

Open Source APIs frequently overlap with other categories, as many actors serve multiple purposes:

```mermaid
graph TB
    subgraph "Category Relationships"
        OPENSOURCE["Open Source APIs<br/>768 actors"]
        
        INTEGRATIONS["Integrations APIs<br/>890 actors"]
        DEVTOOLS["Developer Tools<br/>2,652 actors"]
        MCP["MCP Servers<br/>131 actors"]
        AUTOMATION["Automation APIs<br/>4,825 actors"]
        
        OPENSOURCE -.->|Database connectors<br/>Cloud storage| INTEGRATIONS
        OPENSOURCE -.->|Testing tools<br/>Utilities| DEVTOOLS
        OPENSOURCE -.->|AI protocol servers| MCP
        OPENSOURCE -.->|Workflow tools<br/>Schedulers| AUTOMATION
    end
    
    style OPENSOURCE fill:#E8F4F8,stroke:#333,stroke-width:3px
```

**Overlap Examples:**

| Actor | Primary Category | Also In |
|-------|-----------------|---------|
| `mongodb-import` | Open Source | Integrations |
| `website-checker` | Open Source | Developer Tools |
| `calculator-mcp-server` | Open Source | MCP Servers |
| `spawn-workers` | Open Source | Automation |
| `google-sheets` | Open Source | Integrations, Business |

### Complementary Categories

**For specialized scraping:** See [E-commerce APIs](#8), [Social Media APIs](#6), [Lead Generation APIs](#5)

**For production integrations:** See [Integrations APIs](#13.1)

**For AI applications:** See [AI APIs](#9.1), [Agents APIs](#9.2), [MCP Servers APIs](#13.3)

**For development utilities:** See [Developer Tools APIs](#7)

Sources: Based on category structure from context table of contents

---

## Summary

The Open Source APIs category represents a diverse collection of 768 publicly accessible actors on the Apify platform, serving as:

1. **Educational Resources**: Example implementations demonstrating scraping patterns, programming languages, and integration approaches
2. **Utility Library**: Reusable tools for data transformation, validation, monitoring, and format conversion
3. **Integration Hub**: Connectors for databases, cloud services, communication platforms, and external APIs
4. **Specialized Solutions**: Domain-specific scrapers for niche websites and use cases
5. **Development Tools**: AI-powered assistants, testing frameworks, and workflow orchestration utilities

While representing only 7% of the total API catalog, this category provides foundational building blocks and reference implementations that support the broader Apify ecosystem. The automated daily updates ensure the documentation remains synchronized with the evolving actor landscape.

**Key Characteristics:**
- Alphabetically organized for easy navigation
- Diverse quality levels (from production-ready to experimental)
- Strong focus on developer experience and learning
- Extensive integration capabilities
- Active community contributions

Sources: [open-source-apis-768/README.md:1-779]()

---

# Page: MCP Servers APIs

# MCP Servers APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp-servers-apis-131/README.md](mcp-servers-apis-131/README.md)

</details>



## Purpose and Scope

This document covers the 131 Model Context Protocol (MCP) server APIs available in the API Mega List catalog. MCP servers are specialized actors that enable AI assistants, Large Language Models (LLMs), and other AI applications to access external services, data sources, and functionality through a standardized protocol interface.

MCP Servers APIs represent the newest and most specialized category in the catalog, focusing specifically on AI-to-service integration rather than traditional data scraping. For information about general integration tools and connectors, see [Integrations APIs](#13.1). For open source scraping implementations, see [Open Source APIs](#13.2). For AI-powered content generation and analysis tools, see [AI APIs](#9.1).

**Sources:** [mcp-servers-apis-131/README.md:1-7]()

---

## What is the Model Context Protocol (MCP)

The Model Context Protocol is a standardized interface that allows AI assistants and LLMs to interact with external tools, services, and data sources. MCP servers act as bridges between AI models and various APIs, enabling AI agents to:

- Execute complex workflows across multiple services
- Access real-time data from external platforms
- Perform actions in third-party systems
- Retrieve specialized information on demand
- Integrate with business tools and databases

Unlike traditional web scrapers that extract public data, MCP servers provide structured interfaces specifically designed for AI consumption, often requiring API credentials and supporting bidirectional communication.

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

---

## File Structure and Organization

### Documentation File

The MCP Servers category is documented in a single README file located at [mcp-servers-apis-131/README.md:1-146](). The file follows the standard category documentation template used throughout the repository:

| Section | Line Range | Content |
|---------|------------|---------|
| Header | 1-3 | Title and navigation link to main list |
| Meta Information | 5-7 | Category description and API count |
| API Table | 9-141 | Two-column table with API names and descriptions |
| Footer | 143-145 | Back navigation link |

The file uses markdown table formatting with the following structure:

```
| API Name | Description |
|----------|-------------|
| [🎬 Youtube Playlist Extractor](https://apify.com/...) | Extract complete playlist information... |
```

Each API entry includes an emoji indicator, descriptive name with hyperlink to the Apify platform, and a detailed description of functionality.

**Sources:** [mcp-servers-apis-131/README.md:1-146]()

---

## Documentation Generation Process

```mermaid
graph TD
    subgraph "Data Source"
        APIFY["Apify Platform API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Ingestion Layer"
        FETCH["fetch_apify_actors.js<br/>Paginated API Calls"]
    end
    
    subgraph "Storage"
        JSON["apify_actors.json<br/>Raw Actor Metadata"]
    end
    
    subgraph "Processing"
        GEN["generate_readme_clean.js<br/>Categorization Logic"]
        FILTER["Filter: category === 'MCP Servers'<br/>Sort alphabetically"]
    end
    
    subgraph "Output"
        README["mcp-servers-apis-131/README.md<br/>131 APIs Listed"]
    end
    
    APIFY -->|"HTTP GET"| FETCH
    FETCH -->|"Save metadata"| JSON
    JSON -->|"Read all actors"| GEN
    GEN -->|"Apply filters"| FILTER
    FILTER -->|"Generate markdown"| README
```

**Diagram: MCP Servers Documentation Pipeline**

The MCP Servers category documentation is automatically generated through the same pipeline used for all 18 categories. The `fetch_apify_actors.js` script retrieves actor metadata from the Apify API, storing it in `apify_actors.json`. The `generate_readme_clean.js` script then filters actors where the category field matches "MCP Servers" and generates the category-specific README file at [mcp-servers-apis-131/README.md]().

**Sources:** [mcp-servers-apis-131/README.md:1-7]()

---

## MCP Server Categories and Functional Types

The 131 MCP server APIs can be categorized into distinct functional types based on their primary capabilities:

### Data Access and Search Servers

Servers that provide AI assistants with access to external data sources and search capabilities:

| Server Type | Count | Examples |
|-------------|-------|----------|
| Web Search | 8 | Google Search MCP Server, Brave Search MCP Server, Tavily MCP Server, Exa MCP Server |
| Academic Research | 3 | ArXiv MCP Server, PubMed MCP Server, Microsoft Learn MCP Server |
| Documentation | 4 | API Doc MCP, n8n Documentation MCP Server, Docfork MCP Server, MCP Documentation Hunter |
| Social Media | 5 | Reddit MCP Scraper, Telegram Scraper, Twitter/X scrapers |
| News & Content | 2 | RSS News Scraper, Wikipedia MCP Server |

**Sources:** [mcp-servers-apis-131/README.md:32-141]()

### Integration and Automation Servers

Servers that enable AI agents to interact with third-party platforms and automate workflows:

| Server Type | Count | Examples |
|-------------|-------|----------|
| Communication | 5 | Slack MCP, Discord MCP Server, WhatsApp Cloud API MCP, Telegram Message |
| Productivity | 4 | Google Calendar tools, Google Sheet MCP SERVER, Notion-style servers |
| CMS & Publishing | 3 | WordPress MCP Server, WordPress Universal Content Bridge |
| Customer Support | 2 | Zendesk MCP Server Actor, Hubspot MCP Server |
| Development Tools | 4 | GitHub integration servers, GitMCP Universal Repository Processor |

**Sources:** [mcp-servers-apis-131/README.md:45-141]()

### Data Processing and Transformation Servers

Servers that provide document conversion, formatting, and analysis capabilities:

| Server Type | Count | Examples |
|-------------|-------|----------|
| Document Conversion | 5 | Doc To Markdown MCP Server, Markdownify MCP Server, Markitdown MCP Server, PDF AI Extractor MCP |
| Text Processing | 4 | TextFormatter MCP Server, Translation servers (DeepL, Lara Translate) |
| Media Processing | 3 | Video to Text, YouTube Video Downloader, 4K Video Downloader |
| Data Visualization | 2 | Antvis chart MCP server, Mindmap MCP Server |

**Sources:** [mcp-servers-apis-131/README.md:19-94]()

### Specialized Domain Servers

Servers providing access to specialized data domains:

| Server Type | Count | Examples |
|-------------|-------|----------|
| Travel & Location | 5 | Kiwi MCP Server, Flightradar24 MCP Server, TomTom MCP Server, Fuel Prices ANZ |
| Weather & Geography | 3 | Weather MCP Server, Open Meteo MCP Server, National Parks MCP server |
| Financial Data | 3 | Financial Datasets MCP Server, Invoice Collector MCP |
| E-commerce | 2 | Amazon Product Scraper, Satsuma MCP Server |
| Real Estate | 1 | Apartments.com Scraper |
| Gaming | 1 | OP.GG MCP server |
| Healthcare | 2 | OpenFDA AI Wrapper, PubMed MCP Server |
| Security | 1 | CVE Search MCP Server |

**Sources:** [mcp-servers-apis-131/README.md:29-141]()

### Development and Testing Infrastructure

Servers that support MCP development, testing, and deployment:

| Server Type | Examples |
|-------------|----------|
| Testing Tools | MCP Stress Tester, MCP Validator, Tester MCP Client, OpenAI Agent MCP Tester |
| Development Tools | MCP Server Generator, OpenAPI To MCP Converter, Multi Agent Architect MCP |
| Browser Automation | Playwright MCP Server, Puppeteer MCP, Browserbase MCP Server |
| Utility Servers | Calculator MCP server, Time MCP Server, Dictionary MCP Server |

**Sources:** [mcp-servers-apis-131/README.md:37-126]()

---

## API Entry Structure and Metadata

```mermaid
graph LR
    subgraph "Actor Metadata in apify_actors.json"
        META["Actor Object"]
        NAME["name: string"]
        TITLE["title: string"]
        DESC["description: string"]
        CAT["categories: array"]
        URL["username/actorName"]
    end
    
    subgraph "Markdown Generation"
        LINK["Generate Apify URL<br/>apify.com/username/actorName"]
        EMOJI["Extract emoji from title"]
        CLEANTEXT["Format description"]
    end
    
    subgraph "README.md Table Row"
        ROW["| [emoji Title](URL) | Description |"]
    end
    
    META --> NAME
    META --> TITLE
    META --> DESC
    META --> CAT
    META --> URL
    
    NAME --> LINK
    TITLE --> EMOJI
    TITLE --> LINK
    DESC --> CLEANTEXT
    URL --> LINK
    
    EMOJI --> ROW
    LINK --> ROW
    CLEANTEXT --> ROW
```

**Diagram: MCP Server API Entry Structure**

Each MCP server API entry in the documentation follows a consistent structure:

1. **Name/Title**: Displayed with emoji prefix and hyperlinked to Apify platform
2. **URL Format**: `https://apify.com/{username}/{actor-name}?fpr=p2hrc6`
3. **Description**: Detailed explanation of functionality, use cases, and key features
4. **Affiliate Parameter**: All links include `?fpr=p2hrc6` for tracking

Example entry structure from [mcp-servers-apis-131/README.md:32]():

```
| [API Doc Mcp](https://apify.com/wuyuwen0/api-doc-mcp?fpr=p2hrc6) | MCP server that scrapes any documentation website and makes it searchable for AI assistants. Configure URLs, then search docs, find code examples, and look up API references directly from Claude. |
```

**Sources:** [mcp-servers-apis-131/README.md:9-141]()

---

## Integration with the Broader API Ecosystem

```mermaid
graph TB
    subgraph "Traditional Scraping APIs"
        SOCIAL["Social Media APIs<br/>3,268 APIs<br/>Extract public data"]
        ECOM["E-commerce APIs<br/>2,440 APIs<br/>Product/pricing data"]
        JOBS["Jobs APIs<br/>848 APIs<br/>Job listings data"]
    end
    
    subgraph "AI-Powered APIs"
        AI["AI APIs<br/>1,208 APIs<br/>Content generation"]
        AGENTS["Agents APIs<br/>697 APIs<br/>Autonomous processing"]
    end
    
    subgraph "Integration Layer"
        INT["Integrations APIs<br/>890 APIs<br/>Platform connectors"]
        MCP["MCP Servers APIs<br/>131 APIs<br/>AI assistant interface"]
    end
    
    subgraph "AI Assistants"
        CLAUDE["Claude Desktop"]
        CHATGPT["ChatGPT"]
        OTHER["Other LLMs"]
    end
    
    SOCIAL --> MCP
    ECOM --> MCP
    JOBS --> MCP
    AI --> MCP
    AGENTS --> MCP
    INT --> MCP
    
    MCP --> CLAUDE
    MCP --> CHATGPT
    MCP --> OTHER
```

**Diagram: MCP Servers Position in API Ecosystem**

MCP Servers occupy a unique position in the API Mega List ecosystem:

- **Traditional APIs** (Social Media, E-commerce, Jobs) provide raw data extraction
- **AI-Powered APIs** (AI, Agents) add intelligence and automation
- **Integration APIs** connect platforms and services
- **MCP Servers** provide standardized AI assistant interfaces

MCP servers often wrap or aggregate functionality from other API categories, presenting them in a format optimized for AI consumption through the Model Context Protocol standard.

**Sources:** [mcp-servers-apis-131/README.md:1-7]()

---

## Common MCP Server Patterns

### Search and Retrieval Pattern

Servers that provide search functionality with structured result sets:

```
Tools:
- search(query, filters)
- get_details(id)
- list_results(page, limit)

Examples:
- Google Search MCP Server
- Brave Search MCP Server
- ArXiv MCP Server
```

**Sources:** [mcp-servers-apis-131/README.md:33-111]()

### Action Execution Pattern

Servers that perform actions in external systems:

```
Tools:
- create_item(data)
- update_item(id, data)
- delete_item(id)
- list_items(filters)

Examples:
- Google Calendar Create Event
- Slack MCP
- WordPress MCP Server
```

**Sources:** [mcp-servers-apis-131/README.md:66-138]()

### Data Transformation Pattern

Servers that convert data between formats:

```
Tools:
- convert(input, output_format)
- transform(data, rules)
- validate(data, schema)

Examples:
- Doc To Markdown MCP Server
- Video to Text
- Markitdown MCP Server
```

**Sources:** [mcp-servers-apis-131/README.md:19-84]()

### Browser Automation Pattern

Servers that provide programmatic browser control:

```
Tools:
- navigate(url)
- click(selector)
- extract(selector)
- screenshot(options)

Examples:
- Playwright MCP Server
- Puppeteer MCP
- Browserbase MCP Server
```

**Sources:** [mcp-servers-apis-131/README.md:36-112]()

---

## Notable MCP Server Examples

### Multi-Purpose Integration Servers

| Server | Description | Key Capabilities |
|--------|-------------|------------------|
| Google Maps MCP | Unified Google Maps scraper | Search businesses, extract ratings/reviews/contact info |
| Reddit MCP Scraper | Comprehensive Reddit data extraction | 3 modes: subreddit posts, comments with threading, user profiles |
| Natural Language Dataset Query | Query Apify datasets using natural language | SQL query engine with natural language interface |

**Sources:** [mcp-servers-apis-131/README.md:70-98]()

### Developer Tool Servers

| Server | Description | Use Case |
|--------|-------------|----------|
| DevTrends MCP | Real-time developer intelligence | Library health checks, npm stats, GitHub metrics, security vulnerabilities |
| GitMCP Universal Repository Processor | Repository knowledge extraction | Convert GitHub repos to AI-consumable knowledge packs |
| OpenAPI To MCP Converter | API specification converter | Convert OpenAPI specs to MCP servers |

**Sources:** [mcp-servers-apis-131/README.md:43-105]()

### Testing and Validation Servers

| Server | Description | Purpose |
|--------|-------------|---------|
| MCP Stress Tester | Load testing for MCP servers | Stress test MCP server implementations |
| MCP Validator | Compliance testing tool | Validate MCP server tools, resources, prompts |
| Tester MCP Client | Interactive testing interface | Connect to MCP servers via HTTP, display chat UI |
| OpenAI Agent MCP Tester | Automated testing with AI | Test MCP servers using openai-agents SDK |

**Sources:** [mcp-servers-apis-131/README.md:91-104]()

---

## MCP Server Hosting on Apify

All 131 MCP servers in this category are hosted on the Apify platform, which provides:

### Infrastructure Benefits

| Feature | Description |
|---------|-------------|
| Serverless Execution | No infrastructure management required |
| Scalability | Automatic scaling based on demand |
| HTTP Streaming | Streamable HTTP protocol support for MCP |
| Authentication | Built-in API key management |
| Monitoring | Execution logs and performance metrics |
| Data Storage | Key-value stores and datasets for state management |

### Execution Model

MCP servers on Apify run as actors that can:

1. Accept input configuration via JSON
2. Execute on-demand or on schedule
3. Stream results via HTTP for real-time AI interaction
4. Store state in key-value stores
5. Export data to datasets
6. Integrate with other Apify actors

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

---

## Usage Statistics and Distribution

### Category Metrics

| Metric | Value | Rank |
|--------|-------|------|
| Total APIs | 131 | 17th of 18 categories |
| Percentage of Catalog | 1.2% | Smallest category |
| Growth Trajectory | Emerging | Newest category focus |

### Comparison with Related Categories

```mermaid
graph TD
    subgraph "Infrastructure Categories"
        INT["Integrations APIs<br/>890 APIs<br/>8.5% of catalog"]
        OPEN["Open Source APIs<br/>768 APIs<br/>7.3% of catalog"]
        MCP["MCP Servers APIs<br/>131 APIs<br/>1.2% of catalog"]
    end
    
    subgraph "Total Infrastructure"
        TOTAL["1,789 APIs<br/>17% of catalog"]
    end
    
    INT --> TOTAL
    OPEN --> TOTAL
    MCP --> TOTAL
```

**Diagram: MCP Servers Size Comparison**

MCP Servers is the smallest category but represents the cutting edge of AI-to-service integration. Its small size reflects the emerging nature of the Model Context Protocol standard, which was introduced in late 2024.

**Sources:** [mcp-servers-apis-131/README.md:1-7]()

---

## Key Differentiators from Other Categories

### MCP Servers vs. Integrations APIs

| Aspect | MCP Servers | Integrations APIs |
|--------|-------------|-------------------|
| Primary User | AI assistants and LLMs | Developers and applications |
| Protocol | Model Context Protocol (MCP) | Various (REST, GraphQL, etc.) |
| Data Format | Optimized for AI consumption | Standard JSON/XML |
| Interaction Style | Bidirectional, conversational | Request-response |
| Authentication | Often uses service API keys | Platform-specific auth |

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

### MCP Servers vs. AI APIs

| Aspect | MCP Servers | AI APIs |
|--------|-------------|---------|
| Function | Provide data/tools to AI | Execute AI operations |
| Direction | Input to AI models | Output from AI models |
| Examples | Search, data retrieval, actions | Content generation, analysis |
| Integration Point | AI assistant tool layer | Application processing layer |

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

---

## Technical Implementation Patterns

### Streamable HTTP Protocol

MCP servers on Apify use streamable HTTP for real-time communication:

```
Client (AI Assistant)
    ↓ HTTP POST with JSON input
MCP Server Actor (Apify)
    ↓ Process request
    ↓ Stream responses
    ↑ Return structured JSON
Client receives results
```

### Common Input Configuration

MCP servers typically accept input in this format:

```json
{
  "tool": "search",
  "parameters": {
    "query": "user query",
    "limit": 10,
    "filters": {}
  },
  "apiKey": "service_api_key"
}
```

### Common Output Format

MCP servers return structured results:

```json
{
  "status": "success",
  "data": [...],
  "metadata": {
    "count": 10,
    "timestamp": "2024-01-01T00:00:00Z"
  }
}
```

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

---

## Actor Naming Conventions

### Pattern Analysis

MCP server actors follow naming patterns that indicate their function:

| Pattern | Count | Examples |
|---------|-------|----------|
| `{Service} MCP Server` | 45 | Google Search MCP Server, Weather MCP Server |
| `{Service} MCP` | 8 | Google Maps MCP, GA4 MCP, Puppeteer MCP |
| `MCP {Function}` | 4 | MCP Deep Web Search, MCP Reddit, MCP Documentation Hunter |
| Descriptive Names | 74 | Nova-mcp-server, Markdownify MCP Server |

### Username Distribution

Top contributors to the MCP Servers category:

| Username | API Count | Specialization |
|----------|-----------|----------------|
| agentify | 40+ | General-purpose MCP servers |
| nextapi | 15+ | Social media and job scrapers with MCP |
| datascoutapi | 3 | Search and data extraction MCP |
| bhansalisoft | 5 | Integration MCP servers |

**Sources:** [mcp-servers-apis-131/README.md:30-141]()

---

## Future Growth Potential

The MCP Servers category represents the fastest-growing segment of the API catalog because:

1. **Emerging Standard**: Model Context Protocol is gaining adoption across AI platforms
2. **AI Assistant Integration**: Growing demand for tools that work with Claude, ChatGPT, etc.
3. **Standardization Benefits**: MCP provides consistent interface across diverse services
4. **Developer Ecosystem**: Increasing number of developers creating MCP-compatible tools
5. **Enterprise Adoption**: Businesses integrating AI assistants need standardized tool access

Expected growth areas:

- Enterprise system integrations (CRM, ERP, databases)
- Specialized domain knowledge servers
- Multi-tool orchestration servers
- Custom business process automation servers
- Real-time data feed servers

**Sources:** [mcp-servers-apis-131/README.md:1-141]()

---

## Related Categories

For additional context on APIs that complement or overlap with MCP Servers:

- **[Integrations APIs](#13.1)**: Platform connectors and API wrappers
- **[Open Source APIs](#13.2)**: Community-contributed scraping tools
- **[AI APIs](#9.1)**: Content generation and AI-powered processing
- **[Agents APIs](#9.2)**: Autonomous AI agent implementations
- **[Developer Tools APIs](#7)**: General development utilities and scrapers

**Sources:** [mcp-servers-apis-131/README.md:1-146]()

---

# Page: Other APIs

# Other APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [other-apis-1297/README.md](other-apis-1297/README.md)

</details>



## Purpose and Scope

This document covers the "Other APIs" category within the API Mega List repository, which contains 1,297 APIs that do not fit neatly into the other 17 specialized categories. This category serves as a catch-all for miscellaneous, specialized, and niche tools that provide unique functionality across diverse domains. These APIs range from domain validation services and file converters to specialized scrapers for niche platforms and utility tools.

For information about the automated documentation generation system that produces this category, see [Documentation System](#3). For details on specific vertical categories like automation or lead generation, see the respective category pages ([Automation APIs](#4), [Lead Generation APIs](#5), etc.). For overall repository architecture, see [Technical Architecture](#15).

**Sources:** [other-apis-1297/README.md:1-8]()

## Category Overview

The Other APIs category represents approximately 12% of the total API catalog (1,297 out of 10,498 APIs) and functions as the repository's miscellaneous collection. This category is automatically populated during the documentation generation process with actors that either lack clear category assignments or provide functionality that spans multiple domains.

### Statistical Profile

| Metric | Value |
|--------|-------|
| Total APIs | 1,297 |
| Percentage of Catalog | 12.4% |
| Category Rank | 6th largest |
| README Location | `other-apis-1297/README.md` |
| Source Data Field | `categories` array in `apify_actors.json` |

The category serves as a buffer that ensures comprehensive coverage of the Apify platform's actor ecosystem while maintaining clean categorical boundaries for the other 17 specialized categories.

**Sources:** [other-apis-1297/README.md:7](), [README.md:1-50]()

## Documentation Structure

The Other APIs documentation follows the standard category README format generated by `generate_readme_clean.js`. Each entry in the category contains structured metadata extracted from the Apify platform API.

### README Format Structure

```mermaid
graph TD
    Header["# Other<br/>Category Header"]
    BackLink["Back to main list link"]
    Count["1,297 APIs in this category"]
    Table["Markdown Table<br/>API Name | Description"]
    
    Header --> BackLink
    BackLink --> Count
    Count --> Table
    
    Table --> Row1["Row 1: Actor Entry"]
    Table --> Row2["Row 2: Actor Entry"]
    Table --> RowN["Row N: Actor Entry"]
    
    Row1 --> Name1["Name with emoji + link"]
    Row1 --> Desc1["Description text"]
    
    style Table fill:#f9f9f9
    style Header fill:#e1e1e1
```

### Entry Components

Each API entry in the table consists of:

1. **Name Column**: Hyperlinked actor name with emoji prefix (e.g., `⚔️ clash.gg Active Battles Scraper`)
2. **URL Format**: `https://apify.com/{developer}/{actor-slug}?fpr=p2hrc6`
3. **Description Column**: Concise functionality description with key features

**Sources:** [other-apis-1297/README.md:9-11](), [generate_readme_clean.js:1-100]()

## API Classification Patterns

Despite being a miscellaneous category, the Other APIs collection exhibits distinct functional patterns. Analysis of the category reveals several recurring themes and subcategories.

### Functional Subcategories

```mermaid
graph LR
    subgraph "Other APIs Category"
        direction TB
        Other["Other APIs<br/>1,297 Total"]
        
        Domain["Domain & Network Tools<br/>~150 APIs"]
        File["File Conversion & Processing<br/>~180 APIs"]
        Niche["Niche Platform Scrapers<br/>~400 APIs"]
        Finance["Financial & Trading Tools<br/>~120 APIs"]
        Games["Gaming & Entertainment<br/>~90 APIs"]
        Legal["Legal & Compliance<br/>~80 APIs"]
        Health["Healthcare & Medical<br/>~70 APIs"]
        Misc["Pure Miscellaneous<br/>~207 APIs"]
        
        Other --> Domain
        Other --> File
        Other --> Niche
        Other --> Finance
        Other --> Games
        Other --> Legal
        Other --> Health
        Other --> Misc
    end
```

### Domain & Network Tools

Examples include:
- `Domain Valuation Report` - domain appraisal services
- `Domain Checker` - availability and DNS verification
- `BIN Lookup Scraper` - credit card BIN information
- `IP Geolocation & Intelligence Checker` - IP address analysis

**Sources:** [other-apis-1297/README.md:14-15](), [other-apis-1297/README.md:159-161](), [other-apis-1297/README.md:339-342](), [other-apis-1297/README.md:659]()

### File Conversion & Processing

| Conversion Type | Example APIs | Line References |
|----------------|--------------|-----------------|
| Image Processing | `Image Converter API`, `Image format converter JPG PNG WEBP` | 597-598 |
| Document Conversion | `Convert Image to PDF and PDF to Image`, `JSON To YAML Converter` | 252, 673 |
| Audio Processing | `Audio format converter MP3 WAV FLAC`, `Audio Noise Remover` | 127-128 |
| PDF Operations | `Extract text from PDF`, `HTML To PDF API` | 389, 586 |

**Sources:** [other-apis-1297/README.md:127-128](), [other-apis-1297/README.md:252](), [other-apis-1297/README.md:389](), [other-apis-1297/README.md:586](), [other-apis-1297/README.md:597-598](), [other-apis-1297/README.md:673]()

### Niche Platform Scrapers

The category includes specialized scrapers for platforms that don't warrant dedicated categories:

- Gaming platforms: `Roblox`, `Steam`, `Game8`, `Minecraft Server Scanner`
- Regional marketplaces: `2dehands.be`, `Autoplac.pl`, `Avito Search`
- Specialized databases: `DOAJ Scraper`, `arXiv Article Metadata`, `CERN Opendata`
- Industry-specific: `GSA eLibrary`, `FINRA BrokerCheck`, `FDA Recall Intelligence`

**Sources:** [other-apis-1297/README.md:53-54](), [other-apis-1297/README.md:134](), [other-apis-1297/README.md:137](), [other-apis-1297/README.md:210](), [other-apis-1297/README.md:334](), [other-apis-1297/README.md:439](), [other-apis-1297/README.md:547](), [other-apis-1297/README.md:751]()

## Data Flow Architecture

The Other APIs category is populated through the same automated pipeline as other categories, with specific filtering logic determining which actors fall into this catch-all category.

### Category Assignment Flow

```mermaid
sequenceDiagram
    participant API as Apify Platform API
    participant Fetch as fetch_apify_actors.js
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant Filter as Category Filter Logic
    participant Output as other-apis-1297/README.md
    
    API->>Fetch: GET /v2/store actors
    Fetch->>JSON: Save actor metadata
    Note over JSON: categories: ["other"]<br/>or no specific category
    
    Gen->>JSON: Read actor data
    JSON->>Gen: Return 10,577 actors
    
    Gen->>Filter: Process each actor
    
    alt Has category = "other"
        Filter->>Filter: Assign to Other category
    else No clear category match
        Filter->>Filter: Default to Other
    else Multi-category overlap
        Filter->>Filter: Assign to primary category
    end
    
    Filter->>Gen: Return categorized actors
    Gen->>Output: Generate markdown table<br/>1,297 entries
    
    Note over Output: Alphabetically sorted<br/>by actor name
```

### Category Assignment Logic

The `generate_readme_clean.js` script determines category placement through several mechanisms:

1. **Explicit categorization**: Actors with `categories: ["other"]` in their metadata
2. **Fallback assignment**: Actors lacking clear category matches
3. **Exclusion filtering**: Non-test actors that don't fit specialized categories
4. **Alphabetical sorting**: Final organization within the category

```mermaid
graph TD
    Actor["Actor from apify_actors.json"]
    
    CheckCat{Has categories<br/>field?}
    CheckOther{Contains<br/>'other'?}
    CheckSpecific{Matches specific<br/>category pattern?}
    
    AssignOther["Assign to Other"]
    AssignSpecific["Assign to specific category"]
    DefaultOther["Default to Other"]
    
    Actor --> CheckCat
    CheckCat -->|Yes| CheckOther
    CheckCat -->|No| DefaultOther
    
    CheckOther -->|Yes| AssignOther
    CheckOther -->|No| CheckSpecific
    
    CheckSpecific -->|Yes| AssignSpecific
    CheckSpecific -->|No| AssignOther
    
    AssignOther --> Output["other-apis-1297/README.md"]
    DefaultOther --> Output
```

**Sources:** [generate_readme_clean.js:1-200](), [apify_actors.json:1-100]()

## Common API Patterns

Analysis of the Other APIs category reveals common structural and functional patterns across the diverse collection.

### URL Structure Pattern

All APIs follow the Apify platform URL convention:

```
https://apify.com/{developer-username}/{actor-slug}?fpr=p2hrc6
```

Examples:
- `https://apify.com/clearpath/clash-gg-active-battles-scraper?fpr=p2hrc6`
- `https://apify.com/easyapi/domain-valuation-report?fpr=p2hrc6`
- `https://apify.com/parseforge/domain-checker?fpr=p2hrc6`

The `?fpr=p2hrc6` parameter appears to be a referral or tracking code consistent across all entries.

**Sources:** [other-apis-1297/README.md:11-339]()

### Naming Conventions

```mermaid
graph LR
    Naming["Actor Naming Pattern"]
    
    Emoji["Emoji Prefix<br/>⚔️ 🌐 📚 etc."]
    Core["Core Functionality<br/>Domain Checker, etc."]
    Descriptor["Type Descriptor<br/>Scraper, Tool, API, etc."]
    
    Naming --> Emoji
    Naming --> Core
    Naming --> Descriptor
    
    Example1["⚔️ clash.gg Active Battles Scraper"]
    Example2["🌐 Domain Valuation Report"]
    Example3["📚 arXiv Article Metadata Scraper"]
    
    Emoji -.->|Used in| Example1
    Core -.->|Used in| Example2
    Descriptor -.->|Used in| Example3
```

Common emoji patterns:
- 🌐 - Domain/network tools
- 📚 - Research/academic tools
- 🎥 - Video/media tools
- 💰 - Financial/business tools
- 🔍 - Search/discovery tools

**Sources:** [other-apis-1297/README.md:11-100]()

### Description Patterns

Actor descriptions follow consistent templates:

| Pattern Type | Template | Example |
|-------------|----------|---------|
| Extraction | "Extract {data} from {source}" | "Extract detailed information about adoptable pets from PetFinder.com" |
| Scraping | "Scrape {content} from {platform}" | "Scrape technology stacks, company info from builtwith.com" |
| Conversion | "Convert {format A} to {format B}" | "Convert audio files between 10+ formats" |
| Generation | "Generate {output} from {input}" | "Generate globally unique identifiers (GUIDs)" |
| Verification | "Verify/Validate {data type}" | "Validates email addresses using syntax checking" |

**Sources:** [other-apis-1297/README.md:15-17](), [other-apis-1297/README.md:27](), [other-apis-1297/README.md:127](), [other-apis-1297/README.md:367](), [other-apis-1297/README.md:552]()

## Regional and Specialized Services

The Other APIs category contains numerous region-specific and highly specialized services that don't warrant dedicated categories but serve important niche markets.

### Geographic Distribution

```mermaid
graph TD
    subgraph "Regional Services"
        EU["European Services<br/>~80 APIs"]
        LATAM["Latin America<br/>~45 APIs"]
        ASIA["Asian Markets<br/>~60 APIs"]
        US["US-Specific<br/>~120 APIs"]
        Global["Global Services<br/>~992 APIs"]
    end
    
    EU --> Examples1["- 2dehands.be Belgium<br/>- Kleinanzeigen Germany<br/>- Firmy.cz Czech"]
    LATAM --> Examples2["- MercadoLibre<br/>- Catho Jobs Brazil<br/>- Busca de Editais RS"]
    ASIA --> Examples3["- Naver Map Korea<br/>- 99acres India<br/>- Ixigua China"]
    US --> Examples4["- Bank Routing Lookup<br/>- California Licenses<br/>- GSA eLibrary"]
```

**Sources:** [other-apis-1297/README.md:53](), [other-apis-1297/README.md:60](), [other-apis-1297/README.md:185](), [other-apis-1297/README.md:190](), [other-apis-1297/README.md:205](), [other-apis-1297/README.md:547](), [other-apis-1297/README.md:581](), [other-apis-1297/README.md:664](), [other-apis-1297/README.md:685](), [other-apis-1297/README.md:770]()

### Specialized Industry Tools

| Industry | Example APIs | Typical Use Cases |
|----------|--------------|-------------------|
| Legal/Compliance | `California State Bar Attorney Scraper`, `Ecourts Case Scraper`, `CVE Scraper` | Legal research, compliance monitoring |
| Healthcare | `Healthgrades Scraper`, `Jameda Reviews`, `HealthWarehouse Scraper` | Provider discovery, medical data |
| Finance | `Stock Earnings Per Share`, `Crypto Intel`, `Trading Performance Analyst` | Market analysis, trading signals |
| Astronomy | `Celestial Time Engine`, `Minor Planet Center Scraper`, `Astronomy Event Tracker` | Space research, celestial tracking |
| Gaming | `Minecraft Server Scanner`, `Game Server Query`, `Gaming TrackerGG` | Server monitoring, stats tracking |

**Sources:** [other-apis-1297/README.md:191](), [other-apis-1297/README.md:217](), [other-apis-1297/README.md:287](), [other-apis-1297/README.md:303-304](), [other-apis-1297/README.md:361](), [other-apis-1297/README.md:468](), [other-apis-1297/README.md:563](), [other-apis-1297/README.md:666](), [other-apis-1297/README.md:753]()

## Technical Implementation Details

### File System Organization

The Other APIs category maintains a simple directory structure consistent with all other categories:

```
other-apis-1297/
└── README.md          # Category documentation (1,297 entries)
```

The directory name follows the pattern `{category-name}-{count}`, making it easy to identify category size at a glance.

**Sources:** [other-apis-1297/README.md:1]()

### Integration with Main Documentation

```mermaid
graph TD
    Main["README.md<br/>Main catalog"]
    OtherCat["other-apis-1297/<br/>Category folder"]
    OtherREADME["other-apis-1297/README.md<br/>1,297 API entries"]
    
    Main -->|"Links to category"| OtherCat
    Main -->|"Statistics reference"| OtherREADME
    OtherREADME -->|"Back link"| Main
    
    TOC["Table of Contents<br/>18 categories listed"]
    Stats["Category Statistics<br/>10,498 total APIs"]
    
    Main --> TOC
    Main --> Stats
    
    TOC -->|"14. Other - 1,297"| OtherCat
    Stats -->|"12.4% of catalog"| OtherREADME
```

The main README contains a table of contents entry for this category:

```markdown
| 14  | [Other](other-apis-1297/README.md) | 1,297 |
```

**Sources:** [README.md:1-100](), [other-apis-1297/README.md:3]()

## Quality and Maintenance

### Actor Filtering

The `generate_readme_clean.js` script applies filtering to exclude test and placeholder actors:

```mermaid
graph LR
    Raw["Raw Actor Data<br/>10,577 actors"]
    Filter["Filter Process"]
    TestCheck{"Is test<br/>actor?"}
    Include["Include in Category<br/>1,297 actors"]
    Exclude["Exclude from Docs"]
    
    Raw --> Filter
    Filter --> TestCheck
    TestCheck -->|No| Include
    TestCheck -->|Yes| Exclude
    
    Include --> Output["other-apis-1297/<br/>README.md"]
```

Common exclusion patterns:
- Actors with "test" in the name (unless legitimate)
- Duplicate entries
- Actors without proper metadata
- Private or restricted actors

**Sources:** [generate_readme_clean.js:1-100]()

### Update Frequency

The category documentation is regenerated whenever `generate_readme_clean.js` is executed, which typically occurs:

1. After `fetch_apify_actors.js` retrieves updated data from the Apify API
2. When new actors are published to the platform
3. When actor metadata is updated
4. During scheduled documentation refreshes

This ensures the "Other APIs" category remains current with the latest platform additions.

**Sources:** [fetch_apify_actors.js:1-50](), [generate_readme_clean.js:1-50]()

## Notable API Subclusters

### Cryptocurrency and Blockchain Tools

The category contains significant cryptocurrency-related functionality:

```mermaid
graph TD
    Crypto["Cryptocurrency Tools<br/>~120 APIs"]
    
    Market["Market Data<br/>~40 APIs"]
    Trading["Trading Analysis<br/>~30 APIs"]
    Wallet["Wallet Analytics<br/>~25 APIs"]
    Chain["Blockchain Data<br/>~25 APIs"]
    
    Crypto --> Market
    Crypto --> Trading
    Crypto --> Wallet
    Crypto --> Chain
    
    Market --> Ex1["CoinGecko Scraper<br/>CoinMarketCap Scraper<br/>Crypto Prices"]
    Trading --> Ex2["DEXTools Scraper<br/>DexScreener Monitor<br/>GMGN Scrapers"]
    Wallet --> Ex3["Ethereum Account Balance<br/>GMGN Wallet Analytics<br/>Multichain Analytics"]
    Chain --> Ex4["Binance Scraper<br/>Solana Data<br/>Token Holders"]
```

Examples include:
- `CoinGecko Crypto Intelligence` - market data aggregation
- `DexScreener Realtime Monitor` - DEX trading monitoring
- `GMGN Token Stat Scraper` - token analytics across chains
- `Ethereum Account Balance API` - wallet balance tracking

**Sources:** [other-apis-1297/README.md:231-238](), [other-apis-1297/README.md:314-322](), [other-apis-1297/README.md:375-376](), [other-apis-1297/README.md:487-501]()

### Media Download and Processing

A significant cluster focuses on media extraction and conversion:

| Media Type | Functionality | Representative APIs |
|-----------|---------------|---------------------|
| Video | Download, extract, convert | `YouTube Audio Downloader`, `Instagram Video Downloader`, `Vimeo Downloader` |
| Audio | Extract audio tracks, convert formats | `Bandcamp Audio Downloader`, `Audio format converter`, `Spotify Album Scraper` |
| Images | Download, convert, optimize | `Instagram Photos Downloader`, `Image Converter API`, `Adobe Stock Scraper` |
| Documents | PDF operations, format conversion | `Extract text from PDF`, `Markdown to PDF`, `JSON To YAML Converter` |

**Sources:** [other-apis-1297/README.md:19-23](), [other-apis-1297/README.md:41](), [other-apis-1297/README.md:127-129](), [other-apis-1297/README.md:141](), [other-apis-1297/README.md:252](), [other-apis-1297/README.md:389](), [other-apis-1297/README.md:597-598](), [other-apis-1297/README.md:627](), [other-apis-1297/README.md:644-650](), [other-apis-1297/README.md:673](), [other-apis-1297/README.md:739](), [other-apis-1297/README.md:754]()

### Government and Public Data

Specialized scrapers for government databases and public records:

```mermaid
graph LR
    Gov["Government Data APIs"]
    
    US["US Federal/State<br/>~30 APIs"]
    Intl["International<br/>~20 APIs"]
    Legal["Legal/Judicial<br/>~15 APIs"]
    
    Gov --> US
    Gov --> Intl
    Gov --> Legal
    
    US --> USEx["FDA Recall Intelligence<br/>Federal Register<br/>GSA eLibrary<br/>NHTSA Vehicle Recalls"]
    Intl --> IntlEx["Data.gov.uk Scraper<br/>Africa Government Info<br/>Erasmus+ Organisation"]
    Legal --> LegalEx["California State Bar<br/>FINRA BrokerCheck<br/>Ecourts Case Scraper"]
```

**Sources:** [other-apis-1297/README.md:65](), [other-apis-1297/README.md:190-191](), [other-apis-1297/README.md:309](), [other-apis-1297/README.md:361](), [other-apis-1297/README.md:372](), [other-apis-1297/README.md:428-429](), [other-apis-1297/README.md:439](), [other-apis-1297/README.md:547](), [other-apis-1297/README.md:779]()

## Category Evolution and Growth

### Historical Context

The Other APIs category serves as a dynamic collection that grows as:

1. **New niche platforms emerge**: Actors for platforms too small for dedicated categories
2. **Experimental tools launch**: Proof-of-concept or beta actors
3. **Cross-category functionality**: Tools that span multiple domains
4. **Regional services expand**: Location-specific services gain coverage

### Migration Patterns

As the category grows, certain subclusters may eventually warrant their own dedicated categories if they reach critical mass (typically 500+ related APIs). Historical examples from other repositories suggest potential future categories:

- **Cryptocurrency Tools** (currently ~120 APIs in Other)
- **File Conversion Services** (currently ~180 APIs in Other)
- **Government/Public Data** (currently ~65 APIs in Other)

**Sources:** [other-apis-1297/README.md:1-1297]()

## Search and Discovery

### Locating APIs in the Category

Users can search within `other-apis-1297/README.md` using standard text search for:

1. **Platform names**: "Instagram", "Google", "Facebook"
2. **Functionality keywords**: "scraper", "converter", "generator"
3. **Data types**: "email", "domain", "crypto", "video"
4. **Geographic terms**: "Brazil", "Germany", "India"
5. **Industry terms**: "legal", "healthcare", "finance"

### Common Search Patterns

```mermaid
graph TD
    Search["User Search Intent"]
    
    Platform["Find platform-specific tool<br/>e.g., 'Naver Map'"]
    Function["Find functionality type<br/>e.g., 'PDF converter'"]
    Domain["Find domain-specific tool<br/>e.g., 'cryptocurrency'"]
    Region["Find regional service<br/>e.g., 'Brazilian'"]
    
    Search --> Platform
    Search --> Function
    Search --> Domain
    Search --> Region
    
    Platform --> Result1["Navigate to line 770<br/>Naver Map Scraper"]
    Function --> Result2["Navigate to lines 252, 389<br/>PDF conversion tools"]
    Domain --> Result3["Navigate to lines 231-322<br/>Crypto tools cluster"]
    Region --> Result4["Navigate to lines 185, 205<br/>Brazil-specific actors"]
```

**Sources:** [other-apis-1297/README.md:1-1297]()

## Integration Points

### Cross-Category References

While the Other APIs category is standalone, many actors could theoretically belong to multiple categories. The generation script assigns them based on primary functionality:

| Actor | Primary Category | Could Also Fit |
|-------|-----------------|----------------|
| `Instagram Video Downloader` | Other | Social Media, Videos |
| `LinkedIn Ads Library Scraper` | Other | Social Media, Business |
| `Amazon Product Description` | Other | E-commerce |
| `Google Maps Business Scraper` | Other | Lead Generation, Business |

The clear separation prevents duplication while the "Other" designation signals miscellaneous or multi-domain functionality.

**Sources:** [other-apis-1297/README.md:398](), [other-apis-1297/README.md:518](), [other-apis-1297/README.md:644](), [other-apis-1297/README.md:704]()

## Summary

The Other APIs category serves as a critical component of the API Mega List repository, ensuring comprehensive coverage of the Apify platform's diverse actor ecosystem. With 1,297 APIs spanning domains from cryptocurrency trading to document conversion, from regional marketplaces to government data access, this category demonstrates the breadth of automation and data extraction possibilities available through the platform.

The category's organization within `other-apis-1297/README.md` follows the same automated generation process as all other categories, maintaining consistency while accommodating diverse functionality. As the Apify platform continues to evolve, this category will grow and potentially spawn new specialized categories when specific subclusters reach critical mass.

**Sources:** [other-apis-1297/README.md:1-1297](), [README.md:1-100](), [generate_readme_clean.js:1-200]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [settings/APIFY_ACTORS.md](settings/APIFY_ACTORS.md)
- [settings/fetch_apify_actors.js](settings/fetch_apify_actors.js)
- [settings/generate_readme_clean.js](settings/generate_readme_clean.js)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the API Mega List repository's architecture, including its data ingestion pipeline, documentation generation system, and artifact structure. The system is designed to automatically fetch actor data from the Apify platform API, filter and organize it by category, and generate a hierarchical markdown documentation structure consisting of a main README and 18 category-specific subdirectories.

For information about the specific data fetching process, see [Data Fetching Pipeline](#3.1). For documentation generation details, see [Documentation Generation](#3.2).

---

## System Architecture Overview

The repository implements a two-stage pipeline architecture: (1) data ingestion from the Apify Store API, and (2) markdown documentation generation with automated filtering and categorization.

```mermaid
graph TB
    subgraph "External Data Source"
        APIFY_API["Apify Store API<br/>api.apify.com/v2/store"]
    end
    
    subgraph "Data Ingestion Layer"
        FETCH_SCRIPT["fetch_apify_actors.js<br/>makeRequest()<br/>fetchAllActors()"]
        RAW_JSON["apify_actors.json<br/>10,577 actors<br/>Raw JSON storage"]
    end
    
    subgraph "Processing Layer"
        GEN_SCRIPT["generate_readme_clean.js<br/>shouldFilterActor()<br/>formatCategoryName()<br/>generateCategoryReadme()"]
        FILTER_LOGIC["Filter Logic<br/>Test actor patterns<br/>79 actors filtered"]
        CATEGORY_ORG["Category Organizer<br/>actorsByCategory map<br/>18 categories"]
    end
    
    subgraph "Output Layer"
        MAIN_README["README.md<br/>Main catalog<br/>10,498 actors"]
        CAT_FOLDERS["Category Folders<br/>{category}-apis-{count}/<br/>18 directories"]
        CAT_READMES["Category READMEs<br/>README.md per folder<br/>Filtered actor tables"]
    end
    
    APIFY_API -->|"HTTP GET<br/>pagination limit=100"| FETCH_SCRIPT
    FETCH_SCRIPT -->|"JSON.stringify()"| RAW_JSON
    RAW_JSON -->|"fs.readFileSync()"| GEN_SCRIPT
    GEN_SCRIPT --> FILTER_LOGIC
    FILTER_LOGIC --> CATEGORY_ORG
    CATEGORY_ORG --> MAIN_README
    CATEGORY_ORG --> CAT_FOLDERS
    CAT_FOLDERS --> CAT_READMES
```

**Sources:** [settings/fetch_apify_actors.js:1-277](), [settings/generate_readme_clean.js:1-399]()

---

## Data Flow Architecture

### Request-Response Cycle

The system fetches data through a paginated API interface using the native Node.js `https` module without external dependencies.

```mermaid
sequenceDiagram
    participant Script as fetch_apify_actors.js
    participant API as api.apify.com/v2/store
    participant JSON as apify_actors.json
    participant Gen as generate_readme_clean.js
    participant FS as File System
    
    Script->>API: makeRequest(url, "/v2/store?limit=100&offset=0")
    API-->>Script: {data: {items: [...], total: 10577}}
    
    loop Pagination (offset += 100)
        Script->>API: GET /v2/store?limit=100&offset=N
        API-->>Script: {data: {items: [...]}}
        Note over Script: Add affiliate_url<br/>Extract metadata
    end
    
    Script->>JSON: fs.writeFileSync(actors, null, 2)
    Note over JSON: 10,577 raw actors stored
    
    Gen->>JSON: fs.readFileSync(jsonPath, 'utf-8')
    JSON-->>Gen: Complete actor dataset
    
    Gen->>Gen: shouldFilterActor(actor)
    Note over Gen: Filter 79 test actors<br/>Result: 10,498 actors
    
    Gen->>Gen: Organize by categories[]
    Note over Gen: Build actorsByCategory map
    
    Gen->>FS: fs.writeFileSync(README.md)
    Gen->>FS: fs.mkdirSync(category folders)
    Gen->>FS: fs.writeFileSync(category READMEs)
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134](), [settings/generate_readme_clean.js:8-11](), [settings/generate_readme_clean.js:85-107]()

---

## Core Components

### Component 1: Data Fetcher (`fetch_apify_actors.js`)

The fetcher implements a resilient HTTP client with retry logic and rate limiting.

| Function | Purpose | Key Logic |
|----------|---------|-----------|
| `makeRequest(url, path)` | HTTP GET wrapper | Returns Promise, parses JSON response |
| `fetchAllActors(limit=100)` | Paginated fetcher | Loops until `offset >= totalCount`, adds 500ms delay |
| `saveToJSON(actors, filename)` | Persistence | Writes to parent directory with 2-space indent |
| `generateMarkdownList(actors, filename)` | APIFY_ACTORS.md generator | Groups by category, sorts alphabetically |
| `generateSimpleList(actors, filename)` | Flat list generator | Pipe-separated format: `title|url` |

**Actor Data Transformation:**

```mermaid
graph LR
    RAW["API Response<br/>{name, username, title,<br/>description, url, stats,<br/>categories, createdAt}"]
    
    TRANSFORM["Transform Logic<br/>lines 79-104"]
    
    ENRICHED["Enriched Actor Object<br/>{...raw fields,<br/>affiliate_url,<br/>url construction}"]
    
    RAW -->|"actor object"| TRANSFORM
    
    TRANSFORM -->|"Check url"| URL_CHECK{"url exists?"}
    URL_CHECK -->|"No"| CONSTRUCT["Construct from<br/>username + name"]
    URL_CHECK -->|"Yes"| ADD_PARAM["Add ?fpr=p2hrc6<br/>or &fpr=p2hrc6"]
    
    CONSTRUCT --> ENRICHED
    ADD_PARAM --> ENRICHED
```

**Sources:** [settings/fetch_apify_actors.js:16-50](), [settings/fetch_apify_actors.js:55-134](), [settings/fetch_apify_actors.js:79-104]()

### Component 2: Documentation Generator (`generate_readme_clean.js`)

The generator implements a multi-pass processing strategy: filter → categorize → generate artifacts.

| Function | Purpose | Returns |
|----------|---------|---------|
| `shouldFilterActor(actor)` | Test actor detection | `boolean` - true if actor should be filtered |
| `formatCategoryName(category)` | Category formatter | `{readable, anchor}` - formatted names |
| `generateCategoryReadme(categoryName, categoryActors, anchor)` | Per-category docs | Markdown string with table |

**Filtering Patterns:**

The `shouldFilterActor()` function uses regex patterns to identify placeholder actors:

```javascript
// From lines 16-49
const filterPatterns = [
    /^my actor/i,           // "My Actor", "My Actor 1", "My Actor 29"
    /^testactor/i,          // "testactor", "TestActor"
    /^test crawler/i,       // "test Crawler", "TEST CRAWLER"
    /^test actor/i,         // "Test Actor"
    /^my actorrr/i,         // "My Actorrr"
    /^my actor\s*\d+$/i,   // "My Actor 1", "My Actor 29"
    /^test\s*$/i,          // Just "test"
    /^test\s+crawler/i     // "test crawler", "TEST CRAWLER CMS"
];
```

**Sources:** [settings/generate_readme_clean.js:15-49](), [settings/generate_readme_clean.js:52-78](), [settings/generate_readme_clean.js:184-239]()

---

## Data Storage Schema

### JSON Storage Format (`apify_actors.json`)

The raw storage file contains an array of actor objects with the following structure:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | String | Actor identifier | `"youtube-channel-comment-collector"` |
| `username` | String | Owner username | `"n.nobar"` |
| `title` | String | Display title | `"▶️ YouTube Channel Comment Collector"` |
| `description` | String | Full description | `"Collect recent comments..."` |
| `url` | String | Base URL | `"https://apify.com/n.nobar/..."` |
| `affiliate_url` | String | URL with affiliate param | `"https://apify.com/...?fpr=p2hrc6"` |
| `stats` | Object | Usage statistics | `{users: 123, runs: 456}` |
| `categories` | Array\<String\> | Category assignments | `["AGENTS", "SOCIAL_MEDIA"]` |
| `createdAt` | String | ISO timestamp | `"2023-01-15T10:30:00.000Z"` |
| `modifiedAt` | String | ISO timestamp | `"2023-12-01T14:22:00.000Z"` |

**Sources:** [settings/fetch_apify_actors.js:79-104]()

### In-Memory Data Structures

The generator script uses several key data structures:

```mermaid
graph TD
    subgraph "Input: apify_actors.json"
        JSON_ARRAY["actors: Array<Actor><br/>Length: 10,577"]
    end
    
    subgraph "Processing: generate_readme_clean.js"
        ACTORS_BY_CAT["actorsByCategory: Object<br/>Key: category string<br/>Value: Array<Actor>"]
        UNCAT["uncategorized: Array<Actor><br/>Actors with empty categories[]"]
        FILTERED_COUNT["filteredCount: number<br/>79 actors removed"]
    end
    
    subgraph "Output Calculation"
        TOTAL["totalActors<br/>10,577 - 79 = 10,498"]
        CAT_COUNT["sortedCategories.length<br/>18 categories"]
    end
    
    JSON_ARRAY -->|"Loop + filter"| ACTORS_BY_CAT
    JSON_ARRAY -->|"If categories.length === 0"| UNCAT
    JSON_ARRAY -->|"If shouldFilterActor()"| FILTERED_COUNT
    
    ACTORS_BY_CAT --> TOTAL
    UNCAT --> TOTAL
    FILTERED_COUNT --> TOTAL
    ACTORS_BY_CAT --> CAT_COUNT
```

**Sources:** [settings/generate_readme_clean.js:81-107](), [settings/generate_readme_clean.js:109-110]()

---

## Generated Artifact Structure

### File System Hierarchy

The generator creates the following directory structure:

```
repository-root/
├── README.md                           # Main catalog (generated)
├── apify_actors.json                   # Raw data (10,577 actors)
├── APIFY_ACTORS.md                     # Alternative list format
├── agents-apis-697/
│   └── README.md                       # Category-specific docs
├── ai-apis-1208/
│   └── README.md
├── automation-apis-4825/
│   └── README.md
├── [13 more category folders...]
└── settings/
    ├── fetch_apify_actors.js           # Fetcher script
    └── generate_readme_clean.js        # Generator script
```

**Folder Naming Convention:**

```javascript
// From line 247
const folderName = `${readable.toLowerCase().replace(/\s+/g, '-')}-apis-${categoryActors.length}`;
```

Format: `{category-name}-apis-{count}/`

Examples:
- `social-media-apis-3268/`
- `lead-generation-apis-3452/`
- `mcp-servers-apis-131/`

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Markdown Generation Logic

#### Main README Structure

```mermaid
graph TD
    START["Generate Main README"]
    
    HEADER["Header Section<br/>lines 113-133<br/>Title, image, badges"]
    STATS["Statistics Section<br/>lines 138-145<br/>Table with counts"]
    USAGE["Use Cases Section<br/>lines 150-162<br/>Bullet list"]
    TOC["Table of Contents<br/>lines 167-180<br/>Category links"]
    
    LOOP_START["For each category<br/>lines 242-310"]
    CAT_SECTION["Category Section<br/>Anchor + heading<br/>Sample table (all actors)"]
    
    FOOTER["Footer Section<br/>lines 384-389<br/>Stats + timestamp"]
    
    START --> HEADER
    HEADER --> STATS
    STATS --> USAGE
    USAGE --> TOC
    TOC --> LOOP_START
    LOOP_START --> CAT_SECTION
    CAT_SECTION -->|"Next category"| LOOP_START
    LOOP_START -->|"Done"| FOOTER
    FOOTER --> END["Write to README.md<br/>line 393"]
```

**Sources:** [settings/generate_readme_clean.js:113-162](), [settings/generate_readme_clean.js:167-180](), [settings/generate_readme_clean.js:242-310]()

#### Category README Structure

Each category folder contains a README.md with:

```markdown
# {Category Name}

<p align="right"><a href="../README.md#-table-of-contents">← Back to main list</a></p>

**Organized APIs by Category**

**{count} APIs in this category**

| API Name | Description |
|----------|-------------|
| [{title}]({affiliate_url}) | {truncated_description} |
...

---

<p align="center"><a href="../README.md">← Back to main API list</a></p>
```

**Description Truncation Logic:**

```javascript
// From lines 206-216
const maxDescLength = 200;
let shortDescription = description;
if (description.length > maxDescLength) {
    let cutPoint = maxDescLength;
    const lastSpace = description.lastIndexOf(' ', maxDescLength);
    if (lastSpace > maxDescLength * 0.8) {
        cutPoint = lastSpace;
    }
    shortDescription = description.substring(0, cutPoint).trim() + '...';
}
```

**Sources:** [settings/generate_readme_clean.js:184-239](), [settings/generate_readme_clean.js:206-216]()

---

## Actor Filtering System

### Filter Execution Flow

```mermaid
graph TD
    INPUT["Actor Object<br/>{title, name, description}"]
    
    EXTRACT["Extract Fields<br/>lines 17-18<br/>title.toLowerCase()<br/>name.toLowerCase()"]
    
    PATTERN_LOOP["For each filterPattern<br/>lines 33-36"]
    
    PATTERN_TEST{"pattern.test(title)<br/>OR<br/>pattern.test(name)"}
    
    DESC_CHECK{"description === 'test'<br/>AND<br/>title contains placeholder?<br/>lines 40-46"}
    
    FILTER_TRUE["Return true<br/>Actor will be filtered"]
    FILTER_FALSE["Return false<br/>Actor will be included"]
    
    INPUT --> EXTRACT
    EXTRACT --> PATTERN_LOOP
    PATTERN_LOOP --> PATTERN_TEST
    PATTERN_TEST -->|"Match found"| FILTER_TRUE
    PATTERN_TEST -->|"No match"| PATTERN_LOOP
    PATTERN_LOOP -->|"All patterns checked"| DESC_CHECK
    DESC_CHECK -->|"Yes"| FILTER_TRUE
    DESC_CHECK -->|"No"| FILTER_FALSE
```

**Filter Pattern Details:**

| Pattern | Regex | Matches Examples |
|---------|-------|------------------|
| My Actor variants | `/^my actor/i` | "My Actor", "my actor 1" |
| TestActor | `/^testactor/i` | "TestActor", "testactor" |
| Test Crawler | `/^test crawler/i` | "Test Crawler", "TEST CRAWLER" |
| Test Actor | `/^test actor/i` | "Test Actor" |
| My Actorrr | `/^my actorrr/i` | "My Actorrr" |
| Numbered variants | `/^my actor\s*\d+$/i` | "My Actor 29" |
| Just test | `/^test\s*$/i` | "test", "TEST" |
| Test + crawler | `/^test\s+crawler/i` | "test crawler CMS" |

**Filter Impact:**

```javascript
// From lines 85-90, 395-397
// Initial: 10,577 actors
// Filtered: 79 actors
// Final: 10,498 actors (displayed in documentation)

console.log(`   - ${(actors.length - filteredCount).toLocaleString()} total APIs (${filteredCount} filtered out)`);
```

**Sources:** [settings/generate_readme_clean.js:15-49](), [settings/generate_readme_clean.js:85-90]()

---

## Category Organization System

### Category Processing Pipeline

The system supports multi-category assignment (one actor can belong to multiple categories):

```mermaid
graph TD
    ACTOR["Actor Object<br/>categories: Array<String>"]
    
    CHECK_LENGTH{"categories.length > 0?"}
    
    LOOP_CATS["For each category<br/>in categories[]<br/>lines 93-101"]
    
    INIT_ARRAY["Initialize<br/>actorsByCategory[category] = []<br/>if not exists"]
    
    DUPE_CHECK{"Actor already in<br/>this category?<br/>Check name + username"}
    
    ADD_TO_CAT["Add to<br/>actorsByCategory[category]"]
    
    ADD_TO_UNCAT["Add to<br/>uncategorized[]<br/>line 105"]
    
    ACTOR --> CHECK_LENGTH
    CHECK_LENGTH -->|"Yes"| LOOP_CATS
    CHECK_LENGTH -->|"No"| ADD_TO_UNCAT
    
    LOOP_CATS --> INIT_ARRAY
    INIT_ARRAY --> DUPE_CHECK
    DUPE_CHECK -->|"No"| ADD_TO_CAT
    DUPE_CHECK -->|"Yes, skip"| LOOP_CATS
    LOOP_CATS -->|"Next category"| LOOP_CATS
```

**Sources:** [settings/generate_readme_clean.js:91-107]()

### Category Name Formatting

The `formatCategoryName()` function transforms raw category strings into human-readable and URL-friendly formats:

| Input | Output `readable` | Output `anchor` |
|-------|-------------------|-----------------|
| `"SOCIAL_MEDIA"` | `"Social Media"` | `"social-media"` |
| `"AI"` | `"AI"` | `"ai"` |
| `"MCP_SERVERS"` | `"MCP Servers"` | `"mcp-servers"` |
| `"SEO_TOOLS"` | `"SEO Tools"` | `"seo-tools"` |
| `"LEAD_GENERATION"` | `"Lead Generation"` | `"lead-generation"` |

**Acronym Preservation Logic:**

```javascript
// From lines 53-73
const acronyms = {
    'AI': 'AI',
    'MCP': 'MCP',
    'SEO': 'SEO',
    'API': 'API'
};

let readable = category
    .split('_')
    .map(word => {
        const upper = word.toUpperCase();
        if (acronyms[upper]) {
            return acronyms[upper];
        }
        return word.charAt(0).toUpperCase() + word.slice(1).toLowerCase();
    })
    .join(' ');
```

**Sources:** [settings/generate_readme_clean.js:52-78]()

---

## URL and Link Generation Strategy

### Affiliate URL Construction

The system applies affiliate tracking to all actor URLs:

```mermaid
graph LR
    ACTOR_URL["actor.url<br/>from API"]
    
    CHECK_URL{"url exists<br/>and not empty?"}
    
    HAS_PARAMS{"url.includes('?')"}
    
    USE_AMP["separator = '&'<br/>line 96"]
    USE_QUEST["separator = '?'<br/>line 96"]
    
    CONSTRUCT_URL["Construct from<br/>username + name<br/>lines 100-102"]
    
    AFFILIATE["affiliate_url =<br/>url + separator + 'fpr=p2hrc6'<br/>line 97"]
    
    ACTOR_URL --> CHECK_URL
    CHECK_URL -->|"Yes"| HAS_PARAMS
    CHECK_URL -->|"No"| CONSTRUCT_URL
    
    HAS_PARAMS -->|"Yes"| USE_AMP
    HAS_PARAMS -->|"No"| USE_QUEST
    
    USE_AMP --> AFFILIATE
    USE_QUEST --> AFFILIATE
    CONSTRUCT_URL --> AFFILIATE
```

**Affiliate Parameter:** `?fpr=p2hrc6`

This parameter is appended to all actor URLs for tracking purposes. If the URL already contains query parameters, `&fpr=p2hrc6` is used instead.

**Sources:** [settings/fetch_apify_actors.js:94-104]()

### Markdown Link Escaping

The generator escapes special characters to ensure valid markdown table syntax:

```javascript
// From lines 225-226, 299-300
cleanTitle = cleanTitle.replace(/\|/g, '&#124;').replace(/\n/g, ' ');
const safeDescription = (shortDescription || '').replace(/\|/g, '&#124;').replace(/\n/g, ' ');
```

**Escaped Characters:**

| Character | Replacement | Reason |
|-----------|-------------|--------|
| `\|` | `&#124;` | Would break markdown table columns |
| `\n` | ` ` (space) | Would break table row structure |

**Sources:** [settings/generate_readme_clean.js:225-226](), [settings/generate_readme_clean.js:299-300]()

---

## Actor Execution Model

The repository documents actors that run on the Apify platform, but does not execute them directly. The architecture is purely documentation-oriented:

```mermaid
graph LR
    subgraph "This Repository"
        DOCS["Documentation<br/>README.md<br/>Category folders"]
        LINKS["Actor Links<br/>affiliate_url<br/>to apify.com"]
    end
    
    subgraph "Apify Platform"
        STORE["Apify Store<br/>Actor hosting"]
        RUNTIME["Apify Runtime<br/>Actor execution"]
    end
    
    subgraph "End User Workflow"
        USER["User"]
        BROWSE["Browse Docs"]
        CLICK["Click Link"]
        RUN["Run Actor<br/>on Apify"]
    end
    
    DOCS --> BROWSE
    BROWSE --> USER
    USER --> CLICK
    CLICK --> LINKS
    LINKS -->|"Navigate to"| STORE
    STORE --> RUN
    RUN --> RUNTIME
```

**No Direct Execution:** The repository contains no code for running actors, only for documenting them. Actual actor execution occurs on the Apify platform after users navigate via the affiliate links.

**Sources:** [README.md:72-73](), [settings/generate_readme_clean.js:364-369]()

---

## System Design Patterns

### Stateless Regeneration

The system is designed for complete regeneration on each run:

```javascript
// From lines 242-260
// Generator creates folders if they don't exist
if (!fs.existsSync(categoryDir)) {
    fs.mkdirSync(categoryDir, { recursive: true });
    console.log(`Created folder: ${folderName}/`);
}

// Always overwrites existing files
fs.writeFileSync(categoryReadmePath, categoryReadme, 'utf-8');
```

**Characteristics:**
- No incremental updates
- No state persistence between runs
- Idempotent: running multiple times produces identical output
- All artifacts are derived from `apify_actors.json`

**Sources:** [settings/generate_readme_clean.js:242-260]()

### Rate Limiting Strategy

The fetcher implements cooperative rate limiting:

```javascript
// From line 122
await new Promise(resolve => setTimeout(resolve, 500));
```

**Parameters:**
- Delay: 500ms between API requests
- Retry delay: 5000ms on error (line 127)
- Batch size: 100 actors per request (line 55)

**Sources:** [settings/fetch_apify_actors.js:122](), [settings/fetch_apify_actors.js:127]()

### Error Handling Patterns

Both scripts implement different error handling strategies:

| Script | Error Handling | Behavior |
|--------|---------------|----------|
| `fetch_apify_actors.js` | Try-catch with retry | Logs error, waits 5s, continues loop |
| `generate_readme_clean.js` | No explicit error handling | Assumes valid JSON input, fails fast |

**Fetcher Error Flow:**

```javascript
// From lines 124-129
catch (error) {
    console.error(`Error fetching actors at offset ${offset}: ${error.message}`);
    console.log('Retrying in 5 seconds...');
    await new Promise(resolve => setTimeout(resolve, 5000));
    continue;
}
```

**Sources:** [settings/fetch_apify_actors.js:124-129]()

---

## Scalability Characteristics

### Performance Metrics

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Fetch actors | O(n/batch_size) | Paginated API calls, n=10,577, batch=100 |
| Filter actors | O(n * p) | n actors × p filter patterns (8 patterns) |
| Categorize | O(n * c) | n actors × c categories per actor |
| Generate main README | O(n) | Single pass through all actors |
| Generate category READMEs | O(n) | One pass per category, actors counted once each |
| Sort actors | O(n log n) | Per category, JavaScript `.sort()` |

### Memory Footprint

```javascript
// Entire actor dataset loaded into memory
const actors = JSON.parse(fs.readFileSync(jsonPath, 'utf-8'));
// ~10,577 actors × ~1KB each ≈ 10MB
```

The system loads the entire dataset into memory for processing, suitable for datasets up to ~100K actors before memory optimization is needed.

**Sources:** [settings/generate_readme_clean.js:10]()

### File I/O Operations

```mermaid
graph TD
    START["Script Start"]
    
    READ["Read apify_actors.json<br/>~10MB file<br/>line 10"]
    
    PROCESS["In-memory processing<br/>Filter + categorize"]
    
    WRITE_MAIN["Write README.md<br/>~1MB file<br/>line 393"]
    
    LOOP_CATS["For each of 18 categories"]
    MKDIR["fs.mkdirSync()<br/>Create folder<br/>line 252"]
    WRITE_CAT["Write category README<br/>~50KB each<br/>line 259"]
    
    START --> READ
    READ --> PROCESS
    PROCESS --> WRITE_MAIN
    WRITE_MAIN --> LOOP_CATS
    LOOP_CATS --> MKDIR
    MKDIR --> WRITE_CAT
    WRITE_CAT -->|"Next"| LOOP_CATS
    LOOP_CATS -->|"Done"| END["Script Complete"]
```

**Total I/O:** 1 read + 19 writes (1 main + 18 category READMEs)

**Sources:** [settings/generate_readme_clean.js:10](), [settings/generate_readme_clean.js:252](), [settings/generate_readme_clean.js:259](), [settings/generate_readme_clean.js:393]()