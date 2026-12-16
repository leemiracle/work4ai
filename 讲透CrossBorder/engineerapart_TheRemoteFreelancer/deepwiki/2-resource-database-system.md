<!-- source: DeepWiki mcp.deepwiki.com · repo engineerapart/TheRemoteFreelancer · page 2 Resource Database System · fetched 2026-11-17 -->

# Resource Database System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/sites.csv](docs/_data/sites.csv)
- [docs/_posts/2017-09-05-why-people-hate-upwork.md](docs/_posts/2017-09-05-why-people-hate-upwork.md)
- [docs/icons/99designs.com.ico](docs/icons/99designs.com.ico)

</details>



## Purpose and Scope

This document describes the data storage, structure, and display mechanisms used to maintain and present the freelance platform listings in TheRemoteFreelancer. The Resource Database System serves as the backbone for storing and organizing information about various remote work platforms, enabling users to browse, compare, and discover appropriate resources based on their needs.

For information about how this data is updated over time, see [Data Update Mechanism](#2.1). For details on how the data is presented in the website, see [Content Display System](#3.2).

## Database Structure

The primary data storage for platform listings is a CSV file that contains detailed information about each freelancing platform. This structured format allows for easy maintenance, programmatic access, and automated processing.

```mermaid
erDiagram
    PLATFORM {
        string netloc "Domain name"
        string name "Display name"
        string url "Full URL"
        integer rank "Popularity ranking"
        string section "Primary category"
        string type "Platform type"
        string opinions "Link to opinion articles"
        string affiliate_link "Affiliate URL"
        string screening "Open/Screening"
        string sdescription "Short description"
        integer support "Support quality rating"
        integer jobterm "Job term length rating"
    }

    PLATFORM ||--o{ CATEGORY : "belongs_to"
    PLATFORM ||--o{ ICON : "has"

    CATEGORY {
        string name "Category name"
        string description "Category description"
    }

    ICON {
        string filename "Icon filename"
        binary data "Icon image data"
    }
```

*Database Schema: Platform Data Structure*

Sources: [docs/_data/sites.csv:1-51]()

The core data file contains multiple fields that describe each platform comprehensively:

| Field | Description | Example |
|-------|-------------|---------|
| netloc | Domain name used as a unique identifier | upwork.com |
| name | Display name of the platform | Upwork |
| url | Full URL to the platform | https://upwork.com |
| rank | Numerical popularity ranking | 200 |
| section | Primary category | Clients |
| type | Specific platform type | Clients |
| opinions | Links to opinion articles | [Why people hate Upwork](/2017/09/04/why-people-hate-upwork.html) |
| affiliate_link | Affiliate URL if available | https://www.freelancer.com/affiliates/andychase |
| screening | Whether platform screens freelancers | Open/Screening |
| sdescription | Short description of platform | Fixed or hourly projects. Largest client listing... |
| support | Support quality rating (1-5) | 4 |
| jobterm | Job term length rating (1-5) | 4 |

Sources: [docs/_data/sites.csv:1-2]()

## Platform Categorization System

Platforms are organized into five main categories, each representing a different type of remote work opportunity. This categorization helps users quickly find the type of platform that matches their freelancing preferences.

```mermaid
graph TD
    subgraph "Platform_Categories"
        A["Platform Database"] --> B["Clients"]
        A --> C["Jobs"]
        A --> D["Agency"]
        A --> E["Tutoring"]
        A --> F["Other"]
    end

    subgraph "Category_Characteristics"
        B --> B1["Direct client interaction"]
        B --> B2["Platform fee model"]
        B --> B3["Client-driven selection"]

        C --> C1["Employer relationship"]
        C --> C2["Salary-based payment"]
        C --> C3["Traditional hiring process"]

        D --> D1["Agency intermediary"]
        D --> D2["Agency-assigned projects"]
        D --> D3["Professional representation"]

        E --> E1["Knowledge sharing"]
        E --> E2["Short-term engagements"]
        E --> E3["Skill-based matching"]

        F --> F1["Gig economy platforms"]
        F --> F2["Community resources"]
        F --> F3["Freelancer tools"]
    end

    A -.-> G["Ranking System"]
    G --> G1["Ranking < 1,000: Top tier"]
    G --> G2["Ranking 1,000-10,000: Popular"]
    G --> G3["Ranking 10,000-100,000: Established"]
    G --> G4["Ranking > 100,000: Niche"]
```

*Platform Categorization and Ranking System*

Sources: [docs/_data/sites.csv:2-51]()

### Category Definitions

1. **Clients** - Platforms where freelancers directly interact with clients, choose projects, and negotiate terms (e.g., Upwork, Freelancer)
2. **Jobs** - Job boards and career sites focused on remote work opportunities (e.g., Stack Overflow Careers, We Work Remotely)
3. **Agency** - Intermediary services that represent freelancers and handle client relationships (e.g., Toptal, X-Team)
4. **Tutoring** - Platforms specifically for teaching, mentoring, and knowledge sharing (e.g., CodeMentor)
5. **Other** - Includes gig platforms, community resources, and tools for freelancers (e.g., Fiverr, Bonsai)

Sources: [docs/_data/sites.csv:2-24]()

## Ranking System

Each platform is assigned a numerical rank that represents its relative popularity and traffic. Lower numbers indicate higher popularity. This ranking system helps users identify mainstream platforms versus niche options.

```mermaid
flowchart LR
    A["Ranking Data"] --> B{"Ranking Tiers"}
    B --> C["Top Tier (<1,000)"]
    C --> C1["upwork.com (200)"]
    C --> C2["freelancer.com (700)"]

    B --> D["Popular (1,000-10,000)"]
    D --> D1["peopleperhour.com (2,000)"]
    D --> D2["guru.com (5,000)"]
    D --> D3["toptal.com (6,000)"]

    B --> E["Established (10,000-100,000)"]
    E --> E1["remoteok.io (80,000)"]
    E --> E2["gun.io (100,000)"]

    B --> F["Niche (>100,000)"]
    F --> F1["moonlightwork.com (1,000,000)"]
    F --> F2["teamextension.io (8,000,000)"]
```

*Platform Ranking Distribution*

Sources: [docs/_data/sites.csv:2-51]()

The ranking values appear to be derived from external traffic data sources such as Alexa or Similarweb, which estimate site popularity based on global traffic metrics. These rankings are used to sort platforms within each category, helping users discover the most widely-used options first.

## Asset Management

The system maintains icons for each platform to enhance visual recognition. These icons are stored as `.ico` files in the icons directory and are referenced by the platform's domain name.

```mermaid
graph LR
    A["sites.csv"] --> B["Platform Entry"]
    B --> C["netloc (e.g., 99designs.com)"]
    C --> D["Icon Reference"]
    D --> E["docs/icons/99designs.com.ico"]
```

*Icon Reference System*

Sources: [docs/_data/sites.csv:1](), [docs/icons/99designs.com.ico]()

## Data Flow and Integration

The following diagram illustrates how the Resource Database System integrates with other components of TheRemoteFreelancer project:

```mermaid
graph TD
    A["sites.csv"] --> B["Data Source"]
    B --> C["Jekyll Site Generator"]
    
    C --> D["Website Pages"]
    C --> E["Resource Listings"]
    
    A --> F["Platform Metadata"]
    F --> G["Categorization"]
    F --> H["Ranking"]
    F --> I["Description"]
    
    J["Reference Content"] --> K["Opinion Articles"]
    K --> L["Platform-specific Posts"]
    L --> M["e.g., Why People Hate Upwork"]
    
    A -.-> L
```

*Resource Database Integration Flow*

Sources: [docs/_data/sites.csv:1-51](), [docs/_posts/2017-09-05-why-people-hate-upwork.md:1-62]()

## Supplementary Content

The database system is augmented with supplementary content like opinion articles that provide deeper insights into specific platforms. These articles are cross-referenced in the platform entries and offer subjective perspectives to complement the factual platform data.

For example, the Upwork platform entry contains a reference to an opinion article "Why people hate Upwork" that provides a critical analysis of the platform's advantages and disadvantages.

Sources: [docs/_data/sites.csv:2](), [docs/_posts/2017-09-05-why-people-hate-upwork.md:1-62]()

## Platform Entry Attributes

Each platform entry in the database contains several important attributes that help users evaluate its suitability for their needs:

1. **Support Rating** - A numerical value (1-5) indicating the quality of platform support
2. **Job Term Rating** - A numerical value (1-5) representing typical engagement length
3. **Screening Process** - Whether the platform is "Open" or has a "Screening" process for freelancers
4. **Short Description** - A concise explanation of the platform's key features and considerations

These attributes enable users to quickly compare platforms and identify those that best match their preferences for support quality, job duration, entry barriers, and other factors.

Sources: [docs/_data/sites.csv:2-51]()

## Conclusion

The Resource Database System forms the foundation of TheRemoteFreelancer project, providing structured, comprehensive data about remote work platforms. Through careful categorization, ranking, and detailed platform attributes, the system enables users to efficiently discover and evaluate freelancing opportunities across various platform types.

---

