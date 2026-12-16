<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 2 Getting Started · fetched 2026-11-17 -->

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

