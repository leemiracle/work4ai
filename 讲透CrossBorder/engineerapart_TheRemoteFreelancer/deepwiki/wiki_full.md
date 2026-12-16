# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_data/sites.csv](docs/_data/sites.csv)
- [docs/icons/99designs.com.ico](docs/icons/99designs.com.ico)
- [docs/index.md](docs/index.md)

</details>



This document provides an introduction to TheRemoteFreelancer repository, its purpose, and how it serves as a comprehensive resource for freelancers seeking remote work opportunities. For detailed information about specific components, please refer to the related wiki pages listed in the table of contents.

## Purpose and Scope

TheRemoteFreelancer is a community-curated repository that maintains a categorized list of platforms, job boards, and other resources for remote freelancers. The project was inspired by a Hacker News thread about freelancers' experiences with Upwork, with the goal of providing alternative options for finding remote work. This repository serves as both a reference document (via the README) and a structured database of freelancing platforms with popularity rankings.

For specifics about how platforms are categorized, see [Resource Categories](#1.1). For details on the ranking system, see [Platform Rankings and Classification](#1.2).

Sources: [README.md:1-4](), [README.md:103-106]()

## System Architecture

TheRemoteFreelancer consists of several core components that work together to maintain and present the curated resource list.

### System Components Diagram

```mermaid
graph TD
    README["README.md"] --> ResourceList["Resource List"]
    SitesCSV["docs/_data/sites.csv"] --> ResourceList
    
    ResourceList --> ClientsPlatforms["Clients Platforms"]
    ResourceList --> JobsBoards["Jobs Boards"]
    ResourceList --> AgencyPlatforms["Agency Platforms"]
    ResourceList --> TutoringPlatforms["Tutoring Platforms"]
    ResourceList --> OtherResources["Other Resources"]
    
    SitesCSV --> JekyllSite["Jekyll Site (docs/index.md)"]
    Icons["docs/icons/*.ico"] --> JekyllSite
    
    SitesCSV --> CSVFields["CSV Fields: netloc,name,url,rank,section,type"]
```

Sources: [README.md:1-161](), [docs/_data/sites.csv:1-52](), [docs/index.md:1-3]()

### Core Components

1. **README.md**: The primary content source containing the categorized list of platforms, their rankings, and descriptions.
2. **sites.csv**: A structured data file that stores detailed information about each platform, including domain name, display name, URL, rank, category, and other metadata.
3. **Jekyll Website**: A documentation site that presents the information in a user-friendly format, using the data from sites.csv.
4. **Icons**: Favicon files for each platform to enhance visual recognition on the website.

## Platform Categories and Classification

TheRemoteFreelancer organizes freelancing platforms into five primary categories based on how freelancers interact with clients, get paid, and the level of control they have over their work.

### Platform Categorization Diagram

```mermaid
graph TD
    Categories["Platform Categories"] --> Clients["Clients"]
    Categories --> Jobs["Jobs"]
    Categories --> Agency["Agency"]
    Categories --> Tutoring["Tutoring"]
    Categories --> Other["Other"]
    
    Clients --> DirectInteraction["Direct client interaction"]
    Clients --> ControlEnvironment["Control work environment"]
    Clients --> PlatformCut["Platform takes cut"]
    
    Jobs --> EmployerInteraction["Employer interaction"]
    Jobs --> EmployerControl["Employer controls environment"]
    Jobs --> SalaryPayment["Salary payment"]
    
    Agency --> MinimalInteraction["Minimal client interaction"]
    Agency --> AgencyPayment["Agency pays freelancer"]
    Agency --> LimitedChoice["Limited project choice"]
    
    RankingSystem["Popularity Ranking"] --> RankVeryPopular["Rank < 1,000: Very Popular"]
    RankingSystem --> RankPopular["Rank 1,000-10,000: Popular"]
    RankingSystem --> RankModerate["Rank 10,000-100,000: Moderate"]
    RankingSystem --> RankNiche["Rank > 100,000: Niche"]
```

Sources: [README.md:111-119](), [README.md:4]()

### Category Descriptions

The repository differentiates between platform types based on several key characteristics:

| Category | Client Interaction | Working Environment | Payment | Project/Client Choice | Vetting Process |
|----------|-------------------|---------------------|---------|---------------------|----------------|
| **Clients** | Direct interaction | Freelancer controls | Platform takes cut | Complete control | Client vets freelancer |
| **Jobs** | Employer interaction | Employer controls | Salary payment | Complete job selection | Company vets freelancer |
| **Agency** | Minimal interaction | Flexible execution | Agency pays freelancer | Limited choice | Agency vets freelancer |
| **Tutoring** | Specialized for teaching and mentoring | Varies | Usually hourly | Varies | Varies |
| **Other** | Varies (includes tools, communities, gigs) | Varies | Varies | Varies | Varies |

Sources: [README.md:111-119]()

### Platform Examples by Category

1. **Clients Platforms**: Upwork, Freelancer, PeoplePerHour, Toptal
2. **Jobs Boards**: Dribbble Jobs, Angel List Jobs, FlexJobs, We Work Remotely
3. **Agency Platforms**: Codeable, Superside, X-Team, Gun.io
4. **Tutoring Platforms**: CodeMentor
5. **Other Resources**: Fiverr, Bonsai, #frontenddevelopers.org

Sources: [README.md:6-66]()

## Ranking System

Each platform is assigned a numerical rank that indicates its popularity, with lower numbers representing higher popularity.

### Data Flow for Rankings

```mermaid
graph LR
    RankingData["SimilarWeb Rankings"] --> SitesCSV["docs/_data/sites.csv"]
    SitesCSV --> README["README.md"]
    SitesCSV --> CSVFields["CSV Fields"]
    CSVFields --> Netloc["netloc"]
    CSVFields --> Name["name"]
    CSVFields --> URL["url"]
    CSVFields --> Rank["rank (popularity metric)"]
    CSVFields --> Section["section"]
    CSVFields --> Type["type"]
```

Sources: [README.md:4](), [docs/_data/sites.csv:1-52]()

### Ranking Tiers

The ranking system uses data from Similar Web (previously Alexa) to estimate website popularity. The ranks correspond to the following popularity tiers:

| Rank Range | Popularity Level | Examples |
|------------|-----------------|----------|
| < 1,000 | Very Popular | Upwork (200), Freelancer (700) |
| 1,000 - 10,000 | Popular | PeoplePerHour (2,000), We Work Remotely (10,000) |
| 10,000 - 100,000 | Moderate | RemoteOK (80,000), Gun.io (100,000) |
| > 100,000 | Niche | Moonlight (1,000,000), Dreamlance (10,000,000) |

Sources: [README.md:4](), [README.md:6-66]()

## Additional Resource Categories

Besides the main platform categories, TheRemoteFreelancer also includes:

1. **Regional/Language-Specific Resources**: Platforms serving specific regions or languages, such as:
   - UK: Gigged AI
   - Germany: germantechjobs
   - Latin America: Workana
   - France: Codeur, Malt
   - And many others

2. **Aggregators**: Sites that compile listings from multiple sources (e.g., findwork.dev, jobscribe.com)

3. **Bounty-based and Open Source**: Platforms for bounty-based work (e.g., gitcoin.co, bountysource.com)

4. **Remote Job Resources**: Additional curated lists and resources for finding remote jobs

5. **Job Tracking Tools**: Tools to help track job opportunities across platforms

Sources: [README.md:67-154]()

## Conclusion

TheRemoteFreelancer serves as a central hub for freelancers seeking remote work opportunities across multiple platforms. By categorizing these platforms and providing popularity rankings, the repository helps freelancers find the most appropriate platforms for their skills and preferences.

For more detailed information about specific aspects of the system, please refer to the related wiki pages.

Sources: [README.md:1-161](), [docs/_data/sites.csv:1-52](), [docs/index.md:1-3]()

---

# Page: Resource Categories

# Resource Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_posts/2017-09-04-difference-between-types.markdown](docs/_posts/2017-09-04-difference-between-types.markdown)
- [docs/favicon.ico](docs/favicon.ico)
- [docs/index.md](docs/index.md)
- [docs/posts.html](docs/posts.html)

</details>



This document explains the classification system used in TheRemoteFreelancer to categorize remote work platforms. Understanding these categories is essential for navigating the resource lists and identifying the most suitable platforms for your freelancing needs. For information about how platforms are ranked and classified, see [Platform Rankings and Classification](#1.2).

## Category Overview

TheRemoteFreelancer organizes freelance platforms into five main categories, each reflecting different working relationships, payment structures, and levels of autonomy. These categories help freelancers quickly identify platforms that match their preferred working style.

```mermaid
graph TD
    A["TheRemoteFreelancer Resources"] --> B["Clients Platforms"]
    A --> C["Jobs Boards"]
    A --> D["Agency Platforms"]
    A --> E["Tutoring Platforms"]
    A --> F["Other Resources"]
    A --> G["Regional/Language Resources"]
```

Sources: [README.md:6-65](), [README.md:67-101]()

## Primary Categories Explained

### Clients Platforms
Platforms where freelancers interact directly with clients and generally maintain control over their working environment. Examples include Upwork, Freelancer, and Toptal. These platforms typically handle the payment processing while taking a percentage fee.

### Jobs Boards
Sites that list employment opportunities where the employer generally has more control over the working environment. Examples include Dribbble Jobs, Angel List Jobs, and FlexJobs. These often function more like traditional job boards but focus on remote positions.

### Agency Platforms
Services that act as intermediaries, handling client relationships and assigning work to freelancers. Examples include Codeable, X-Team, and Gigster. The agency manages client relationships, so freelancers have minimal direct client interaction.

### Tutoring Platforms
Specialized platforms focused on educational services and mentoring. An example is CodeMentor.io, which connects developers with those seeking coding assistance and education.

### Other Resources
Tools, gig marketplaces, and communities that don't fit neatly into the above categories. Examples include Fiverr, Bonsai, and community sites like #frontenddevelopers.org.

### Regional/Language-Specific Resources
Platforms serving specific geographical regions or language markets, such as Workana (Latin America), Malt (France), and Projects.co.id (Indonesia).

Sources: [README.md:6-65](), [README.md:67-101]()

## Category Characteristics

The following table details the key differences between the three main platform types: Clients, Jobs, and Agency.

| Characteristic | Clients Platforms | Jobs Boards | Agency Platforms |
|----------------|-------------------|------------|------------------|
| Interaction with Clients | Direct interaction; platform facilitates but doesn't interfere | Direct interaction with employers | Organization handles clients; freelancers have minimal client contact |
| Control over Working Environment | High autonomy; can use own tools, set own hours | Employer typically controls environment, tools, hours | Moderate autonomy; agency assigns tasks but execution is flexible |
| Payment Structure | Client pays through platform, which takes a cut | Employer pays salary with tax withholding | Agency pays freelancer after receiving client payment |
| Project/Client Selection | Complete control over which clients/projects to accept | Complete control over which jobs to apply for | Limited or no choice of projects/clients |
| Vetting Process | Clients vet freelancers directly | Companies vet applicants | Agency vets freelancers; clients don't individually vet |

Sources: [README.md:111-120](), [docs/_posts/2017-09-04-difference-between-types.markdown:8-45]()

## Category Relationship to Platform Ranking

Within each category, platforms are organized by popularity ranking. This hierarchy helps users identify well-established platforms versus niche options.

```mermaid
graph TD
    subgraph "Platform Categorization System"
        A["Resource Categories"] --> B["Clients Platforms"]
        A --> C["Jobs Boards"]
        A --> D["Agency Platforms"]
        A --> E["Tutoring Platforms"]
        A --> F["Other Resources"]
        
        subgraph "Ranking Tiers"
            G["Platform Ranking"]
            G --> H1["Very Popular (<1,000)"]
            G --> H2["Popular (1,000-10,000)"]
            G --> H3["Moderate (10,000-100,000)"]
            G --> H4["Niche (>100,000)"]
        end
        
        B -.-> G
        C -.-> G
        D -.-> G
        E -.-> G
        F -.-> G
    end
```

Sources: [README.md:4](), [README.md:6-65]()

## Category Implementation

The resource categories are implemented in the README.md file as separate tables (for Clients, Jobs, Agency, Tutoring, and Other) and lists (for Regional/Language-Specific resources). Each table includes the following information:

- Platform name (with link)
- Popularity rank
- Special features (when applicable)
- Types of freelancers hired

```mermaid
graph TD
    subgraph "Resource Data Organization"
        A["README.md"] --> B["Resource Tables"]
        B --> C1["Clients Table\n(Lines 6-24)"]
        B --> C2["Tutoring Table\n(Lines 25-27)"]
        B --> C3["Other Table\n(Lines 28-34)"]
        B --> C4["Jobs Table\n(Lines 35-49)"]
        B --> C5["Agency Table\n(Lines 50-65)"]
        
        A --> D["Regional Lists\n(Lines 67-101)"]
        
        E["sites.csv"] -.-> B
    end
```

The category system is supported by a data file (`sites.csv`) that contains structured information about each platform, including its URL, rank, and category.

Sources: [README.md:6-65](), [README.md:67-101]()

## Category Selection Guide

When deciding which category of platforms to use for your freelancing work, consider the following factors:

1. **Autonomy Preference**: If you prefer complete control over your work environment and client selection, focus on Clients Platforms.

2. **Stability Needs**: If you seek more stable, predictable employment, Jobs Boards may be more suitable.

3. **Client Interaction**: If you prefer minimal client management, Agency Platforms handle this aspect for you.

4. **Specialization**: For teaching or mentoring work, consider Tutoring Platforms.

5. **Regional Focus**: If you want to work with clients in specific regions or language markets, explore the Regional/Language-Specific resources.

Sources: [README.md:111-120]()

## Related Features

The category system works in conjunction with the platform ranking system, which uses Alexa/SimilarWeb rankings to indicate platform popularity. Additionally, the project provides various aggregators and job tracking tools to help freelancers monitor opportunities across multiple categories.

Sources: [README.md:122-154]()

---

# Page: Platform Rankings and Classification

# Platform Rankings and Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/_data/sites.csv](docs/_data/sites.csv)
- [docs/_posts/2017-09-05-why-people-hate-upwork.md](docs/_posts/2017-09-05-why-people-hate-upwork.md)
- [docs/icons/99designs.com.ico](docs/icons/99designs.com.ico)
- [docs/index.md](docs/index.md)

</details>



## Purpose and Scope

This document explains how platforms are ranked and classified within TheRemoteFreelancer repository. It details the ranking system used to indicate popularity, the methodology behind these rankings, and the classification taxonomy that organizes platforms into different categories. For information about the specific categories of resources, see [Resource Categories](#1.1).

Sources: [README.md:3-4]()

## Platform Ranking System

### Ranking Methodology

TheRemoteFreelancer uses a popularity ranking system to indicate how widely used each platform is. The ranking number represents the site's position in terms of internet traffic:

- Lower numbers indicate higher popularity (e.g., rank 200 means it's the 200th most visited site)
- Rank #1 would represent the most viewed site on the internet in the US

Originally, the repository used Alexa rankings for this purpose, but after 2022, the system transitioned to Similar Web for ratings. The repository maintains a [visualization of ranking changes over time](https://public.tableau.com/profile/andrew.chase#!/vizhome/theremotefreelancer/AlexaRankOverTime?publish=yes) to track the evolution of platform popularity.

Sources: [README.md:4]()

### Ranking Tiers

Platforms are categorized into tiers based on their popularity rankings:

```mermaid
flowchart TD
    R["SitesRankingSystem"] --> R1["Very Popular (Rank < 1,000)"]
    R --> R2["Popular (Rank 1,000-10,000)"]
    R --> R3["Moderate (Rank 10,000-100,000)"]
    R --> R4["Niche (Rank > 100,000)"]
    
    R1 --> E1["Examples: Upwork (200), Fiverr (100), Freelancer (700)"]
    R2 --> E2["Examples: PeoplePerHour (2,000), Toptal (3,000)"]
    R3 --> E3["Examples: Soshace (100,000), Gun.io (100,000)"]
    R4 --> E4["Examples: Worksome (2,000,000), Clarrow (2,000,000)"]
```

Sources: [README.md:6-63](), [docs/_data/sites.csv:1-52]()

### Data Storage and Maintenance

Platform ranking data is stored and maintained in the structured `sites.csv` file. Each entry contains the domain name, full URL, display name, and its current rank, along with categorization information.

```mermaid
flowchart TD
    subgraph "PlatformDataStructure"
        sites["sites.csv"] --> netloc["netloc (domain name)"]
        sites --> name["name (display name)"]
        sites --> url["url (full URL)"]
        sites --> rank["rank (popularity number)"]
        sites --> section["section (main category)"]
        sites --> type["type (refined category)"]
        sites --> opinions["opinions (links to blog posts)"]
    end
    
    subgraph "DisplaySystem"
        readme["README.md Tables"] --> clients["Clients Table"]
        readme --> jobs["Jobs Table"]
        readme --> agency["Agency Table"]
        readme --> tutoring["Tutoring Table"]
        readme --> other["Other Table"]
    end
    
    sites --->|"Populates"| readme
```

Sources: [docs/_data/sites.csv:1-52](), [README.md:6-63]()

## Platform Classification System

### Primary Classification

TheRemoteFreelancer classifies platforms into five primary categories:

1. **Clients** - Direct client interaction platforms
2. **Jobs** - Employment opportunity platforms
3. **Agency** - Intermediary-managed platforms
4. **Tutoring** - Educational platforms
5. **Other** - Including tools, communities, and gig platforms

These categories are stored in the `section` field in `sites.csv` and used to organize the platform listings in the README and on the website.

Sources: [README.md:6-63](), [docs/_data/sites.csv:1-52]()

### Classification Taxonomy

The following diagram illustrates the hierarchical structure of platform classifications and their defining characteristics:

```mermaid
flowchart TD
    P["PlatformTaxonomy"] --> C["Client Platforms"]
    P --> J["Job Boards"]
    P --> A["Agency Platforms"]
    P --> T["Tutoring Platforms"]
    P --> O["Other Resources"]
    
    C --> C1["Direct client interaction"]
    C --> C2["Control over work environment"]
    C --> C3["Platform takes cut of payment"]
    C --> C4["Complete control of client/project"]
    C --> C5["Client vets freelancer"]
    
    J --> J1["Employer interaction"]
    J --> J2["Employer controls environment"]
    J --> J3["Salary payment model"]
    J --> J4["Complete control of job selection"]
    J --> J5["Company vets freelancer"]
    
    A --> A1["Minimal client interaction"]
    A --> A2["Flexible execution"]
    A --> A3["Agency pays freelancer"]
    A --> A4["Limited project choice"]
    A --> A5["Agency vets freelancer"]
    
    T --> T1["Knowledge sharing focus"]
    T --> T2["Short-term engagements"]
    
    O --> O1["Gigs (e.g., Fiverr)"]
    O --> O2["Tools (e.g., Bonsai)"]
    O --> O3["Communities (e.g., #frontenddevelopers.org)"]
```

Sources: [README.md:111-120](), [docs/_data/sites.csv:1-52]()

## Platform Type Comparison

The following table details the key differences between the three main platform types (Clients, Jobs, Agency):

| Platform Type | Client Interaction | Work Environment | Payment | Project Choice | Vetting Process |
|---------------|-------------------|------------------|---------|----------------|-----------------|
| Clients | Direct interaction with clients | Control your own work environment | Client pays through platform (which takes a cut) | Complete control of client/project | Clients vet you |
| Jobs | Direct interaction with employers | Employer controls environment | Employer pays salary (withholding taxes) | Complete control of job selection | Companies vet you |
| Agency | Little/no client interaction | Flexible execution | Agency pays you | Limited choice of project or client | Agency vets you, client doesn't vet you individually |

Sources: [README.md:111-120]()

## Regional and Language-Specific Classifications

In addition to the primary classification system, TheRemoteFreelancer also categorizes platforms by region or language specificity. These include:

- UK-specific platforms (e.g., Gigged AI)
- German platforms (e.g., germantechjobs)
- Latin American platforms (e.g., Workana)
- French platforms (e.g., Codeur, Malt)
- Danish platforms (e.g., Worksome)
- Dutch platforms (e.g., Freelance.nl)
- Spanish platforms (e.g., Freelancer MX)
- Persian platforms (e.g., Ponisha)
- Brazilian platforms (e.g., 99 Freelas)
- Russian platforms (e.g., Freelansim)
- Indonesian platforms (e.g., Projects.co.id)

These regional platforms are presented in a separate section of the README but follow the same ranking methodology as global platforms.

Sources: [README.md:67-101]()

## Implementation Details

The platform ranking and classification system is implemented through:

1. **Data Storage**: The `sites.csv` file in the `docs/_data` directory stores structured information about each platform, including its rank and classification
2. **Display System**: The README.md file organizes and displays platforms according to their classification and ranking
3. **Website Integration**: The Jekyll-based website uses this data to create a more interactive and searchable platform listing

The system allows users to quickly identify platforms by popularity tier and category, helping freelancers find the most appropriate resources for their specific needs.

Sources: [docs/_data/sites.csv:1-52](), [README.md:6-63](), [docs/index.md:1-3]()

---

# Page: Resource Database System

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

# Page: Data Update Mechanism

# Data Update Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_data/sites.csv](docs/_data/sites.csv)
- [docs/icons/99designs.com.ico](docs/icons/99designs.com.ico)
- [docs/scripts/alexa.py](docs/scripts/alexa.py)
- [docs/scripts/download_favicons.py](docs/scripts/download_favicons.py)
- [docs/scripts/update.py](docs/scripts/update.py)

</details>



This document describes the automated system that maintains up-to-date information in TheRemoteFreelancer platform database. Specifically, it covers two critical data maintenance processes: (1) updating website popularity rankings and (2) downloading website favicons. For information about how this data is displayed on the website, see [Content Display System](#3.2).

## Overview

The Data Update Mechanism consists of a set of Python scripts that perform automated maintenance tasks on the sites database. This system ensures that freelance platforms are ranked accurately according to their current popularity and that visual assets (favicons) are available for all listed sites.

```mermaid
flowchart TD
    subgraph "Data Update System"
        A["update.py"] -->|"Main coordination script"| B["Update Process"]
        B -->|"Step 1"| C["update_alexa()"]
        B -->|"Step 2"| D["sort()"]
        B -->|"Step 3"| E["download_favicons()"]
        
        C -->|"Calls"| F["alexa.py"]
        F -->|"Makes API request"| G["AWS AWIS API"]
        E -->|"Makes API request"| H["RealFaviconGenerator API"]
        
        B <-->|"Reads/Writes"| I[("sites.csv\nDatabase")]
    end
```

Sources: [docs/scripts/update.py](), [docs/scripts/alexa.py](), [docs/scripts/download_favicons.py]()

## Update Process Flow

The update process is orchestrated by the `update.py` script, which executes a sequence of operations to maintain the sites database:

1. Read the current database from `sites.csv`
2. Update Alexa rankings for all sites (or only blank ones if specified)
3. Sort the sites by section and rank
4. Download missing favicons
5. Write the updated data back to `sites.csv`

```mermaid
sequenceDiagram
    participant UP as "update.py"
    participant AP as "alexa.py"
    participant DF as "download_favicons.py"
    participant CSV as "sites.csv"
    participant AWS as "AWS AWIS API"
    participant RFG as "RealFaviconGenerator API"
    
    UP->>CSV: Read site data
    
    loop For each site
        UP->>AP: Get rank for site
        AP->>AWS: Request rank data
        AWS-->>AP: Return XML with rank
        AP-->>UP: Return processed rank
    end
    
    UP->>UP: Sort sites by section and rank
    
    loop For each site
        UP->>DF: Download favicon if missing
        DF->>RFG: Request favicon
        RFG-->>DF: Return favicon icon
        DF->>DF: Save to icons directory
    end
    
    UP->>CSV: Write updated data
```

Sources: [docs/scripts/update.py:70-86]()

## Alexa Ranking Update

The ranking update subsystem fetches current popularity data from Amazon's Alexa Web Information Service (AWIS). This data is used to sort platforms within each category, helping users discover the most popular platforms first.

### Ranking Update Flow

1. The `update_alexa()` function in `update.py` processes each site in the database
2. For each site, it calls `alexa.get_rank()` from `alexa.py`
3. The Alexa module makes an authenticated API request to AWS AWIS
4. The XML response is parsed to extract the numerical rank
5. Ranks are formatted with commas for readability (e.g., "1,000")
6. If no rank is found, a default value of 10,000,000 is assigned

```mermaid
flowchart TD
    A["update_alexa()"] -->|"For each site"| B["alexa.get_rank()"]
    B -->|"Removes 'www.' if present"| C{"Try both versions?"}
    C -->|"Yes"| D["Compare ranks for domain\nwith and without 'www.'"]
    C -->|"No"| E["download_aws_rank()"]
    D -->|"Return lower rank"| F["Return final rank"]
    E -->|"Process response"| F
    
    E -->|"Make API request"| G["get_awi_url_info()"]
    G -->|"Create authenticated request"| H["AWS AWIS API"]
    H -->|"Return XML"| I["Parse XML for rank tag"]
    I -->|"Extract numeric value\nor default to 10M"| E
```

Sources: [docs/scripts/update.py:38-49](), [docs/scripts/alexa.py:17-52]()

### Rank Processing

The ranking system includes several utilities to format and process rank values:

- `add_commas_to_rank()`: Formats numbers with commas (e.g., 1000 → "1,000")
- `round_rank()`: Rounds ranks to meaningful significant figures
- `remove_commas()`: Converts string ranks back to integers for sorting

The environment variable `update_blank_only` can be set to "true" to update only sites that don't have a rank yet, speeding up the update process during development.

Sources: [docs/scripts/update.py:23-36]()

## Data Sorting Mechanism

After rankings are updated, the system sorts the sites data in two dimensions:

1. **Primary sort**: By section/category (Clients, Tutoring, Other, Agency, Jobs)
2. **Secondary sort**: By rank within each section (lowest/most popular rank first)

This sorting ensures that when the data is displayed, users see the most relevant and popular platforms first within each category.

```mermaid
flowchart TD
    A["sort()"] -->|"Call"| B["get_groups_in_order()"]
    B -->|"Call"| C["get_groups()"]
    
    C -->|"Step 1"| D["Sort by section"]
    D -->|"Step 2"| E["Group by section"]
    E -->|"Step 3"| F["Sort each group by rank"]
    
    B -->|"Maintain specific\norder of sections"| G["Return sorted list\nClients, Tutoring, Other,\nAgency, Jobs"]
```

Sources: [docs/scripts/update.py:52-67]()

## Favicon Download System

The favicon download system ensures that each site in the database has a corresponding favicon icon, which enhances visual recognition when displayed on the website.

### Favicon Download Process

1. The `download_favicons()` function processes each site
2. Constructs the path where the favicon should be saved (`icons/{domain}.ico`)
3. Checks if the favicon already exists at that path
4. If not, makes an API request to RealFaviconGenerator via RapidAPI
5. Saves the response content as an icon file

```mermaid
flowchart TD
    A["download_favicons()"] -->|"For each site"| B{"Favicon exists?"}
    B -->|"No"| C["Construct API request URL"]
    B -->|"Yes"| G["Skip to next site"]
    
    C -->|"Add API key"| D["RealFaviconGenerator API"]
    D -->|"Return icon binary"| E{"Valid response?"}
    E -->|"Yes"| F["Save to icons/{domain}.ico"]
    E -->|"No"| G
```

Sources: [docs/scripts/download_favicons.py:15-34]()

### API Integration

The favicon download system uses the RealFaviconGenerator API through RapidAPI. Authentication is handled via an API key stored in the `mashape_key` environment variable.

## Data Storage

The sites database is stored in a CSV file (`sites.csv`) with multiple columns containing information about each freelance platform:

| Column Name | Description |
|-------------|-------------|
| netloc | Domain name (e.g., "upwork.com") |
| name | Display name (e.g., "Upwork") |
| url | Full URL to the site |
| rank | Alexa ranking with commas (e.g., "1,000") |
| section | Category (Clients, Jobs, Agency, Tutoring, Other) |
| type | More specific type information |
| opinions | Links to opinion articles about the platform |
| affiliate_link | Optional affiliate link |
| screening | Whether the platform has a screening process |
| sdescription | Short description of the platform |
| support | Support quality rating (1-5) |
| jobterm | Job term rating (1-5) |

```mermaid
erDiagram
    SITE {
        string netloc "Domain name"
        string name "Display name"
        string url "Full URL"
        string rank "Alexa ranking"
        string section "Category"
        string type "Specific type"
        string opinions "Links to opinions"
        string affiliate_link "Optional affiliate link"
        string screening "Screening process info"
        string sdescription "Short description"
        int support "Support quality (1-5)"
        int jobterm "Job term rating (1-5)"
    }
    
    FAVICON {
        string filename "Domain + .ico"
        binary content "Icon image data"
    }
    
    SITE ||--o| FAVICON : "has"
```

Sources: [docs/_data/sites.csv:1-52]()

## Environment Variables

The Data Update Mechanism uses several environment variables for configuration:

| Variable | Purpose | Default |
|----------|---------|---------|
| `update_blank_only` | If "true", only update sites without ranks | "false" |
| `AWS_ACCESS_KEY_ID` | AWS authentication for AWIS API | None (Required) |
| `AWS_SECRET_ACCESS_KEY` | AWS authentication for AWIS API | None (Required) |
| `mashape_key` | RapidAPI key for RealFaviconGenerator | None (Required) |

Sources: [docs/scripts/update.py:20](), [docs/scripts/alexa.py:18-19](), [docs/scripts/download_favicons.py:26]()

## Running the Update Process

To run the complete update process, execute:

```bash
python3 update.py
```

To update only sites without ranks (faster):

```bash
update_blank_only=true python3 update.py
```

Required environment variables must be set before running the script.

Sources: [docs/scripts/update.py:83-86]()

---

# Page: Website Architecture

# Website Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Gemfile](docs/Gemfile)
- [docs/Gemfile.lock](docs/Gemfile.lock)
- [docs/_config.yml](docs/_config.yml)
- [docs/build.sh](docs/build.sh)

</details>



This document provides a comprehensive overview of TheRemoteFreelancer website's architecture, describing how it is structured, built, and deployed. The website serves as the user-facing interface for accessing the curated resources list maintained in the repository. For details about specific components like templates and layouts, see [Templates and Layouts](#3.1). For information about how resources are displayed, see [Content Display System](#3.2).

## Overview

TheRemoteFreelancer website is built using Jekyll, a popular static site generator, and is hosted on GitHub Pages. The site transforms markdown content and templates into a fully functional static website, displaying the curated freelance resources in an organized manner.

```mermaid
flowchart TD
    subgraph "Website Architecture"
        A["Jekyll Static Site Generator"] --> B["Generated Static Site"]
        C["Markdown Content"] --> A
        D["Templates/Layouts"] --> A
        E["CSS/Styling"] --> A
        F["Configuration"] --> A
        B --> G["GitHub Pages Hosting"]
    end
```

Sources: [docs/_config.yml:1-53](), [docs/Gemfile:1-4](), [docs/build.sh:1-5]()

## Jekyll Configuration

The site configuration is defined in `_config.yml`, which specifies metadata, build settings, and plugin requirements. This configuration file is the central control point for Jekyll's behavior when generating the static site.

Key configuration elements include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| title | The Remote Freelancer | Site title appearing in browser tabs and SEO |
| author | Andy Chase | Site attribution |
| description | List of community-curated resources... | SEO description and metadata |
| url | https://theremotefreelancer.com | Production domain |
| markdown | kramdown | Markdown processor |
| plugins | jekyll-sitemap, jekyll-seo-tag, jekyll-postcss | Site functionality extensions |

Sources: [docs/_config.yml:11-33]()

## Build Process

TheRemoteFreelancer website uses a two-step build process defined in `build.sh`:

1. CSS processing: PostCSS transforms source CSS files into production-ready assets
2. Jekyll build: Converts markdown, templates, and other assets into static HTML

```mermaid
flowchart LR
    subgraph "Build Process"
        A["app.source.css"] --> B["PostCSS Processor"] 
        B --> C["app.css"]
        D["Markdown Files"] --> E["Jekyll Build"]
        F["Templates/Layouts"] --> E
        G["_config.yml"] --> E
        C --> E
        E --> H["_site Directory"]
    end
    
    classDef fileNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,C,D,F,G,H fileNode
```

Sources: [docs/build.sh:1-5]()

## Website Technology Stack

The website is built on a carefully selected technology stack that enables efficient content delivery while maintaining simplicity.

```mermaid
flowchart TD
    subgraph "Technology Stack"
        A["GitHub Pages"] --> B["Jekyll 3.9.0"]
        B --> C["kramdown Markdown Parser"]
        B --> D["Liquid Template Engine"]
        B --> E["PostCSS"]
        E --> F["CSS Processing"]
    end
    
    subgraph "Plugins"
        G["jekyll-sitemap"] -.-> B
        H["jekyll-seo-tag"] -.-> B
        I["jekyll-postcss"] -.-> B
    end
```

Sources: [docs/Gemfile:1-4](), [docs/Gemfile.lock:55-99](), [docs/_config.yml:27-33]()

## Directory Structure

The Jekyll site follows a conventional directory structure which organizes content, templates, and assets.

```mermaid
flowchart TD
    subgraph "Website Directory Structure"
        A["docs/"] --> B["_layouts/"]
        A --> C["_includes/"]
        A --> D["assets/"]
        A --> E["_posts/"]
        A --> F["_site/"]
        A --> G["_config.yml"]
        A --> H["index.md"]
        
        B --> B1["default.html"]
        B --> B2["post.html"]
        B --> B3["home.html"]
        
        C --> C1["board_listing.html"]
        C --> C2["head.html"]
        C --> C3["header.html"]
        
        D --> D1["app.source.css"]
        D --> D2["app.css"]
        D --> D3["favicons/"]
    end
```

Sources: [docs/_config.yml:44-53](), [docs/build.sh:3-4]()

## Dependency Management

The website relies on several key dependencies managed through Ruby's Bundler system for Jekyll and through npm for frontend assets.

### Ruby Dependencies

Ruby dependencies are specified in the Gemfile and locked in Gemfile.lock, with the primary dependency being `github-pages` which includes Jekyll and all compatible plugins for GitHub Pages.

```mermaid
flowchart TD
    subgraph "Ruby Dependency Structure"
        A["github-pages"] --> B["jekyll 3.9.0"]
        B --> C["jekyll-sass-converter"]
        B --> D["jekyll-watch"]
        B --> E["liquid 4.0.3"]
        B --> F["kramdown 2.3.1"]
        A --> G["jekyll-sitemap"]
        A --> H["jekyll-seo-tag"]
        A --> I["Other GitHub Pages Plugins"]
    end
```

Sources: [docs/Gemfile:1-4](), [docs/Gemfile.lock:55-99]()

## Build and Deployment Flow

The website follows an automated build and deployment flow, where content changes trigger the build process which then deploys to GitHub Pages.

```mermaid
flowchart LR
    subgraph "Build and Deployment Flow"
        A["Content Changes"] --> B["GitHub Repository"]
        B --> C["GitHub Actions"]
        C --> D["Execute build.sh"]
        D --> E["Generate _site/"]
        E --> F["Deploy to GitHub Pages"]
        F --> G["Live at theremotefreelancer.com"]
    end
```

Sources: [docs/build.sh:1-5](), [docs/_config.yml:21-22]()

## Jekyll Plugin Integration

The website uses several Jekyll plugins to enhance functionality without requiring custom code:

| Plugin | Purpose |
|--------|---------|
| jekyll-sitemap | Automatically generates a sitemap.xml for search engines |
| jekyll-seo-tag | Adds metadata tags for search engine optimization |
| jekyll-postcss | Integrates PostCSS processing into the Jekyll build process |

Sources: [docs/_config.yml:28-32]()

## Summary

TheRemoteFreelancer website architecture uses Jekyll to deliver a static site hosted on GitHub Pages. The architecture prioritizes simplicity, maintainability, and integration with the GitHub ecosystem. The build process incorporates modern frontend tooling like PostCSS while maintaining compatibility with GitHub Pages' deployment system.

The website takes advantage of Jekyll's templating system to render the resource listings in a structured format, with additional functionality provided by carefully selected plugins. This architecture ensures that the site is fast, secure, and easy to maintain.

---

# Page: Templates and Layouts

# Templates and Layouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_includes/head.html](docs/_includes/head.html)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/_layouts/home.html](docs/_layouts/home.html)
- [docs/_layouts/post.html](docs/_layouts/post.html)
- [docs/_layouts/posts.html](docs/_layouts/posts.html)

</details>



## Purpose

This document describes the Jekyll templates and layouts that structure TheRemoteFreelancer website. It explains how different layouts work together, their responsibilities, and how they incorporate reusable components. The document focuses solely on the templating architecture, not the content being displayed. For information about the content display system, see [Content Display System](#3.2).

## Overview of Jekyll Templates in TheRemoteFreelancer

TheRemoteFreelancer uses Jekyll's templating system to render its pages. The repository contains several layout files that define the structure of different page types and include files that provide reusable components.

```mermaid
graph TD
    subgraph "Layouts"
        A["_layouts/default.html"] -->|"base layout"| B["_layouts/home.html"]
        C["_layouts/posts.html"] -->|"standalone layout"|
        D["_layouts/post.html"] -->|"standalone layout"|
    end
    
    subgraph "Includes"
        E["_includes/head.html"]
        F["_includes/logo.html"]
        G["_includes/board_listing.html"]
        H["_includes/footer.html"]
    end
```

Sources: [docs/_layouts/default.html](), [docs/_layouts/home.html](), [docs/_layouts/posts.html](), [docs/_layouts/post.html]()

## Layout Hierarchy

The website uses four main layout files with the following hierarchy:

```mermaid
flowchart TD
    A["Content File (index.md)"] -->|"layout: home"| B["_layouts/home.html"]
    B -->|"layout: default"| C["_layouts/default.html"]
    
    D["Posts Index"] -->|"layout: posts"| E["_layouts/posts.html"]
    
    F["Individual Post"] -->|"layout: post"| G["_layouts/post.html"]
```

Sources: [docs/_layouts/home.html:1-3](), [docs/_layouts/default.html](), [docs/_layouts/posts.html](), [docs/_layouts/post.html]()

## Layout Files

### default.html

The base layout (`default.html`) provides the fundamental HTML structure used by other layouts. It:

1. Declares the DOCTYPE and HTML structure
2. Includes head elements via `head.html`
3. Sets the document title
4. Defines custom styles for detail/summary elements
5. Contains a `{{ content }}` placeholder where content from extending layouts is inserted

```mermaid
flowchart TD
    A["_layouts/default.html"] -->|"includes"| B["_includes/head.html"]
    A -->|"contains"| C["{{ content }} placeholder"]
    C -->|"receives"| D["Content from layouts that extend default.html"]
```

Sources: [docs/_layouts/default.html:1-40]()

### home.html

The home page layout extends `default.html` and creates a responsive design with:

1. A left column containing:
   - Background image
   - Logo (via `logo.html` include)
   - Site description
   - Recent articles section
   - Contact information
2. A right column with resource listings (via `board_listing.html` include)
3. Mobile-specific adaptations including a footer (via `footer.html` include)

Sources: [docs/_layouts/home.html:1-101]()

### posts.html and post.html

Unlike the home layout, these are standalone layouts that don't extend `default.html`. They include their own complete HTML structure:

1. DOCTYPE and HTML structure
2. Head elements (via `head.html` include)
3. Header with navigation and logo (via `logo.html` include)
4. Content area for displaying posts or individual post content
5. Footer (via `footer.html` include)

Sources: [docs/_layouts/posts.html:1-39](), [docs/_layouts/post.html:1-39]()

## Component Inclusion Pattern

The following diagram shows how include components are used within layouts:

```mermaid
flowchart TD
    A["_includes/head.html"] -->|"included in"| B["_layouts/default.html"]
    A -->|"included in"| C["_layouts/posts.html"]
    A -->|"included in"| D["_layouts/post.html"]
    
    E["_includes/logo.html"] -->|"included in"| F["_layouts/home.html"]
    E -->|"included in"| C
    E -->|"included in"| D
    
    G["_includes/board_listing.html"] -->|"included in"| F
    
    H["_includes/footer.html"] -->|"included in mobile view"| F
    H -->|"included in"| C
    H -->|"included in"| D
```

Sources: [docs/_layouts/default.html:4](), [docs/_layouts/home.html:16,78,99](), [docs/_layouts/posts.html:4,15,36](), [docs/_layouts/post.html:4,15,36]()

## Include Components

### head.html

Contains common head elements used across multiple layouts:
- Meta tags for character set, compatibility, and viewport
- SEO tags (via Jekyll SEO plugin)
- Stylesheet link to `/assets/app.css`
- Font preconnect and font stylesheet links for Montserrat font
- Conditional Google Analytics inclusion

Sources: [docs/_includes/head.html:1-14]()

### Other Include Components

The layouts also reference these components:
- `logo.html` - Included in home, posts, and post layouts
- `board_listing.html` - Included in the home layout to display resource listings
- `footer.html` - Included in home (mobile view only), posts, and post layouts

## Responsive Design Implementation

The templates implement responsive design using utility classes (likely from Tailwind CSS based on class naming conventions):

1. **Viewport-based breakpoints**: 
   - Classes like `lg:flex`, `lg:w-1/3`, `xl:w-2/5`, `2xl:w-1/2` adjust layout at different screen sizes

2. **Conditional display**:
   - `block lg:hidden` shows elements only on mobile
   - `hidden lg:inline-block` shows elements only on desktop

3. **Responsive text styling**:
   - Classes like `text-3xl 2xl:text-5xl` adjust font sizes at different breakpoints

Sources: [docs/_layouts/home.html:5,6,15,30,74,80]()

## Content Flow Through Templates

```mermaid
flowchart TD
    A["Markdown Content File"] -->|"front matter specifies layout"| B["Jekyll Processing"]
    B -->|"applies appropriate layout"| C["Specified Layout Template"]
    C -->|"includes reusable components"| D["Includes (_includes/*.html)"]
    C -->|"may extend parent layout"| E["Parent Layout Template"]
    E -->|"inserts child content via"| F["{{ content }} placeholder"]
    B -->|"outputs"| G["Final HTML Page"]
```

This flow illustrates how content moves through Jekyll's templating system to produce the final HTML pages that make up TheRemoteFreelancer website.

---

# Page: Content Display System

# Content Display System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_includes/board_listing.html](docs/_includes/board_listing.html)
- [docs/_layouts/home.html](docs/_layouts/home.html)

</details>



## Purpose and Scope

This document details the Content Display System responsible for presenting platform resources categorized by type (Clients, Jobs, Agency, Other) in TheRemoteFreelancer project. The system handles responsive layouts for both desktop and mobile views, tab-based navigation, and resource listing display patterns.

For information about the overall website architecture, see [Website Architecture](#3), and for styling and assets used by this system, see [Styling and Assets](#3.3).

## Component Architecture

The Content Display System is constructed as a modular component that integrates into the main layout. It provides a tabbed interface that allows users to navigate between different resource categories while maintaining a consistent layout structure.

```mermaid
graph TD
    subgraph "Content Display System"
        BL["board_listing.html"] --> |"includes"| BLI["board_listing_item.html"]
        BL --> |"includes for mobile"| BLIM["board_listing_item_mobile.html"]
        BL --> |"handles tab switching"| JS["Tab Switching JavaScript"]
        
        subgraph "Tab Structure"
            TB["Tab Bar"] --> C["Clients Tab"]
            TB --> J["Jobs Tab"]
            TB --> O["Other Tab"]
            TB --> A["Agency Tab"]
        end
        
        subgraph "Content Areas"
            CA["Tab Content Areas"] --> CD["Clients Display"]
            CA --> JD["Jobs Display"]
            CA --> OD["Other Display"]
            CA --> AD["Agency Display"]
        end
        
        TB --> |"controls visibility of"| CA
        JS --> |"manages"| TB
        JS --> |"toggles"| CA
    end
    
    HL["home.html Layout"] --> |"includes"| BL
```

Sources: [docs/_includes/board_listing.html:1-121](), [docs/_layouts/home.html:78]()

## Tab Navigation System

The tab navigation system provides the primary method for users to switch between different resource categories. Each tab corresponds to a specific resource type and controls the visibility of its associated content area.

### Tab Structure

```mermaid
graph LR
    subgraph "Tab Navigation Component"
        direction TB
        TAB["Tab Container"] --> C["Clients Tab"]
        TAB --> J["Jobs Tab"] 
        TAB --> O["Other Tab"]
        TAB --> A["Agency Tab"]
        
        C --> |"data-tab=clients"| CC["Clients Content"]
        J --> |"data-tab=jobs"| JC["Jobs Content"]
        O --> |"data-tab=other"| OC["Other Content"]
        A --> |"data-tab=agency"| AC["Agency Content"]
    end
    
    subgraph "Active State Management"
        direction TB
        ES["Event System"] --> |"click"| ST["Style Toggle"]
        ST --> |"adds border-brand class"| AT["Active Tab"]
        ST --> |"removes border from"| IT["Inactive Tabs"]
        
        ES --> |"click"| CT["Content Toggle"]
        CT --> |"shows"| AC["Active Content"]
        CT --> |"hides"| IC["Inactive Content"]
    end
```

Sources: [docs/_includes/board_listing.html:3-24](), [docs/_includes/board_listing.html:78-121]()

The tab system consists of:

1. **Tab Container** - Houses all tab navigation elements in the header
2. **Individual Tab Links** - Each with a `data-tab` attribute that corresponds to a content section
3. **Active State Styling** - Border highlight for the active tab
4. **JavaScript Event System** - Handles user clicks and tab switching

## Content Rendering Architecture

The Content Display System employs a responsive design approach, with separate rendering templates for desktop and mobile views.

```mermaid
flowchart TD
    subgraph "Content Rendering System"
        direction TB
        BC["Board Content Container"] --> |"contains"| CT["Category Tabs"]
        BC --> |"contains"| CA["Content Areas"]
        
        CA --> |"for desktop screens"| DV["Desktop View Container"]
        CA --> |"for mobile screens"| MV["Mobile View Container"]
        
        DV --> |"includes"| BLI["board_listing_item.html"]
        MV --> |"includes"| BLIM["board_listing_item_mobile.html"]
        
        BLI --> |"renders"| RLI["Resource List Items"]
        BLIM --> |"renders"| RLIM["Mobile Resource List Items"]
    end
```

Sources: [docs/_includes/board_listing.html:41-76]()

### Responsive Design Implementation

The system uses media queries and CSS classes to implement a responsive design:

| Screen Type | Visibility Classes | Template Used |
|-------------|-------------------|---------------|
| Desktop     | `hidden lg:block` | board_listing_item.html |
| Mobile      | `block lg:hidden` | board_listing_item_mobile.html |

For each category tab (Clients, Jobs, Other, Agency), the system determines which template to use based on the viewport size:

```
<div class="hidden lg:block space-y-5">
  {% include board_listing_item.html section='Clients' %}
</div>
<div class="block lg:hidden space-y-5">
  {% include board_listing_item_mobile.html section='Clients' %}
</div>
```

Sources: [docs/_includes/board_listing.html:42-74]()

## JavaScript Tab Switching Mechanism

The tab switching functionality is handled by a JavaScript module embedded in the `board_listing.html` file. This script performs several key functions:

1. **Sibling Element Management** - The `getSiblings` function identifies all sibling elements of a given DOM node
2. **Event Listener Attachment** - Attaches click handlers to all tab links
3. **Active Tab Styling** - Updates CSS classes for the active and inactive tabs
4. **Content Visibility Toggle** - Shows the selected content area while hiding others

```mermaid
sequenceDiagram
    participant User
    participant TabLink as "Tab Link"
    participant EventSystem as "Event Handler"
    participant Styling as "Style Manager"
    participant Content as "Content Manager"
    
    User->>TabLink: Clicks tab
    TabLink->>EventSystem: Triggers click event
    EventSystem->>Styling: Update active tab style
    Styling->>TabLink: Add border-brand class
    EventSystem->>Styling: Update inactive tab style
    Styling->>TabLink: Remove border from siblings
    EventSystem->>Content: Show selected content
    Content->>Content: Show target div by ID
    EventSystem->>Content: Hide other content
    Content->>Content: Add 'hidden' class to siblings
```

Sources: [docs/_includes/board_listing.html:78-121]()

The JavaScript uses a query selector to identify the content area corresponding to the clicked tab:

```javascript
let tab = document.querySelector(".tabs div#" + this.dataset["tab"]);
```

This selects the DIV whose ID matches the `data-tab` attribute of the clicked tab link.

Sources: [docs/_includes/board_listing.html:113]()

## Integration with Layout System

The Content Display System integrates into the site's overall layout through the `home.html` template, which defines a two-column structure:

```mermaid
graph TD
    subgraph "home.html Layout Structure"
        direction TB
        HL["home.html"] --> |"extends"| DL["default.html Layout"]
        HL --> |"defines"| TS["Two-Column Structure"]
        
        TS --> LC["Left Column"]
        TS --> RC["Right Column"]
        
        LC --> |"contains"| HI["Hero Image"]
        LC --> |"contains"| SD["Site Description"]
        LC --> |"contains"| RA["Recent Articles"]
        LC --> |"contains"| FT["Footer"]
        
        RC --> |"contains"| BL["board_listing.html"]
    end
```

Sources: [docs/_layouts/home.html:5-101]()

The Content Display System (board_listing.html) occupies the right column of the layout on desktop screens. On mobile devices, the layout changes to a single column with the board listing appearing above the articles and footer.

## Technical Implementation Details

### HTML Structure

The board_listing component has three main structural divisions:

1. **Header with Tabs** - Lines 2-39, contains the tab navigation and social links
2. **Content Container** - Lines 41-74, houses the tabbed content areas
3. **Tab Switching Script** - Lines 78-121, contains the JavaScript for interactivity

Sources: [docs/_includes/board_listing.html:1-121]()

### CSS Classes

The component leverages Tailwind CSS for styling:

| Element | Key CSS Classes | Purpose |
|---------|----------------|---------|
| Container | `flex flex-col w-full bg-brand-gray-2 lg:w-2/3 xl:w-3/5 2xl:w-1/2 lg:h-screen` | Responsive sizing and background |
| Active Tab | `text-brand-gray-9 border-b-2 border-brand` | Highlighting active tab |
| Inactive Tab | `text-brand-gray-3` | Normal tab appearance |
| Content Area | `flex-1 px-6 py-10 mt-2 lg:overflow-scroll` | Scrollable content container |

Sources: [docs/_includes/board_listing.html:1-2](), [docs/_includes/board_listing.html:6-7](), [docs/_includes/board_listing.html:11-12](), [docs/_includes/board_listing.html:41]()

### Tab Content Management

Each tab's content area follows the same pattern:

```
<div id="[tab-name]" class="[visibility-class]">
  <div class="hidden lg:block space-y-5">
    {% include board_listing_item.html section='[Category]' %}
  </div>
  <div class="block lg:hidden space-y-5">
    {% include board_listing_item_mobile.html section='[Category]' %}
  </div>
</div>
```

This structure enables:
1. Content identification via the ID matching the tab's `data-tab` attribute
2. Responsive rendering using different templates for desktop and mobile
3. Passing the correct section name to the item templates

Sources: [docs/_includes/board_listing.html:42-73]()

The system's modular design separates concerns between navigation, content rendering, and responsive layout management, making it maintainable and extensible for future enhancements.

---

# Page: Styling and Assets

# Styling and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_includes/board_listing.html](docs/_includes/board_listing.html)
- [docs/assets/app.css](docs/assets/app.css)
- [docs/icons/hire.codementor.io.ico](docs/icons/hire.codementor.io.ico)
- [docs/icons/thumbtack.com.ico](docs/icons/thumbtack.com.ico)

</details>



## Purpose and Scope

This document details the styling system and asset management in TheRemoteFreelancer project. It covers the CSS framework (Tailwind CSS), component styling patterns, responsive design implementation, and asset management for icons and visual elements.

For information about the overall website architecture, see [Website Architecture](#3), and for details about templates and layouts, see [Templates and Layouts](#3.1).

## CSS Framework: Tailwind CSS

TheRemoteFreelancer uses Tailwind CSS version 2.2.19, a utility-first CSS framework that eliminates the need for custom CSS files by providing atomic utility classes that are applied directly to HTML elements.

```mermaid
graph TD
    subgraph "Styling_Architecture"
        A["Tailwind CSS"] -->|"Compiled To"| B["app.css"]
        B -->|"Applied In"| C["Jekyll Templates"]
        
        subgraph "Utility_Classes"
            D["Layout Classes"] -->|"Examples"| D1["flex flex-col w-full"]
            E["Spacing Classes"] -->|"Examples"| E1["px-6 py-10 mt-2"]
            F["Typography Classes"] -->|"Examples"| F1["text-base font-medium"]
            G["Color Classes"] -->|"Examples"| G1["bg-white text-brand-gray-9"]
            H["Responsive Classes"] -->|"Examples"| H1["hidden lg:block"]
        end
        
        C -->|"Composed With"| D
        C -->|"Composed With"| E
        C -->|"Composed With"| F
        C -->|"Composed With"| G
        C -->|"Composed With"| H
    end
```

Sources: [docs/assets/app.css:1-558]()

### Custom Design System

The project implements a custom design system through Tailwind utility classes:

1. **Brand Colors**: 
   - Primary brand color: `.bg-brand` / `.text-brand` (#F2B632)
   - Secondary brand colors: `.brand-light`, `.brand-green` 
   - Grayscale palette: `.brand-gray-1` through `.brand-gray-10`

2. **Typography**: 
   - Primary font family: Montserrat with system fallbacks
   - Text sizes: `.text-xs` through `.text-3xl`
   - Font weights: `.font-extralight`, `.font-light`, `.font-medium`, `.font-semibold`

3. **Prose Styling**:
   - Rich text content styling via `.prose` utility classes
   - Predefined styles for headings, lists, code blocks, and tables

Sources: [docs/assets/app.css:593-946](), [docs/assets/app.css:1428-1537]()

## Component Styling Patterns

UI components are structured with Tailwind utility classes to create a consistent visual design across the application.

### Board Listing Component

The main UI component is the board listing, which displays platform categories in a tabbed interface:

```mermaid
graph TD
    subgraph "board_listing_component"
        A["Tab Navigation"] -->|"Contains"| B["Clients/Jobs/Other/Agency Tabs"]
        C["Tab Content"] -->|"Contains"| D["Category Content Containers"]
        E["JavaScript"] -->|"Controls"| F["Tab Switching Logic"]
        
        B -->|"Styling"| G["Active Tab: border-b-2 border-brand text-brand-gray-9"]
        B -->|"Styling"| G2["Inactive Tab: text-brand-gray-3"]
        
        D -->|"Responsive"| H["Desktop Version: hidden lg:block"]
        D -->|"Responsive"| H2["Mobile Version: block lg:hidden"]
        
        D -->|"Includes"| I["board_listing_item templates"]
    end
```

Sources: [docs/_includes/board_listing.html:1-121]()

### Key Styling Patterns

1. **Containers and Layout**:
   - Main containers use fixed-percentage widths with responsive modifiers:
     ```html
     <div class="flex flex-col w-full bg-brand-gray-2 lg:w-2/3 xl:w-3/5 2xl:w-1/2 lg:h-screen">
     ```

2. **Interactive Elements**:
   - Tab styling with active/inactive states:
     ```html
     <a data-tab="clients" class="inline-block py-3 text-base md:text-lg font-medium border-b-2 cursor-pointer text-brand-gray-9 lg:py-1 border-brand">Clients</a>
     ```

3. **Spacing and Alignment**:
   - Consistent spacing with utility classes:
     ```html
     <div class="flex items-center justify-between px-6 bg-white shadow lg:p-6 2xl:p-10">
     ```

Sources: [docs/_includes/board_listing.html:1-39]()

## Responsive Design Implementation

The site implements a mobile-first approach with responsive utilities for larger screens.

### Responsive Breakpoint System

```mermaid
graph LR
    A["Mobile First"] -->|"Default"| B["Base Styles (All Devices)"]
    
    B -->|"min-width: 640px"| C["sm: Classes"]
    C -->|"min-width: 768px"| D["md: Classes"]
    D -->|"min-width: 1024px"| E["lg: Classes"]
    E -->|"min-width: 1280px"| F["xl: Classes"]
    F -->|"min-width: 1536px"| G["2xl: Classes"]
    
    subgraph "Example_Implementation"
        H["Tab Links"] -->|"text-base md:text-lg"| I["Text Size Increases on Medium Screens"]
        J["Container Width"] -->|"w-full lg:w-2/3 xl:w-3/5 2xl:w-1/2"| K["Width Decreases as Screen Size Increases"]
    end
```

Sources: [docs/assets/app.css:563-591](), [docs/assets/app.css:1584-1764]()

### Responsive Display Patterns

The project uses two primary methods for responsive design:

1. **Conditional Display**:
   - Different components for mobile and desktop versions:
     ```html
     <div class="hidden lg:block space-y-5">
       {% include board_listing_item.html section='Clients' %}
     </div>
     <div class="block lg:hidden space-y-5">
       {% include board_listing_item_mobile.html section='Clients' %}
     </div>
     ```

2. **Adaptive Sizing**:
   - Elements resize based on viewport width:
     ```html
     <a class="text-base md:text-lg font-medium cursor-pointer">
     ```

Sources: [docs/_includes/board_listing.html:42-73](), [docs/_includes/board_listing.html:4-17]()

## Asset Management

### Icon and Favicon System

```mermaid
graph TD
    subgraph "Asset_Management"
        A["Assets"] -->|"Types"| B["Platform Favicons"]
        A -->|"Types"| C["Social Media Icons"]
        
        B -->|"Storage"| D["docs/icons/ Directory"]
        B -->|"Naming Convention"| E["domain.com.ico"]
        B -->|"Examples"| F["hire.codementor.io.ico, thumbtack.com.ico"]
        
        C -->|"Implementation"| G["Inline SVG in HTML"]
        C -->|"Styling"| H["w-5 h-5 text-brand-gray-4"]
        C -->|"Examples"| I["GitHub Icon, Twitter Icon"]
    end
```

Sources: [docs/icons/hire.codementor.io.ico](), [docs/icons/thumbtack.com.ico](), [docs/_includes/board_listing.html:26-37]()

### Platform Favicons

Platform favicons are stored as `.ico` files in the `docs/icons/` directory. The naming convention follows the domain name pattern, for example:
- `hire.codementor.io.ico`
- `thumbtack.com.ico`

These favicons are displayed next to each platform listing in the UI.

### Social Media Icons

Social media icons are implemented as inline SVG elements directly in the HTML templates:

```html
<a href="https://github.com/engineerapart/TheRemoteFreelancer" target="_blank">
  <svg class="w-5 h-5 text-brand-gray-4" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 496 512">
    <!-- SVG path data -->
  </svg>
</a>
```

The icons are styled with Tailwind utility classes to maintain consistent sizing and coloring.

Sources: [docs/_includes/board_listing.html:26-37]()

## Styling Best Practices

The project adheres to several styling best practices:

1. **Utility-First Approach**
   - Compose designs directly in HTML with utility classes
   - Minimal custom CSS
   - Consistent design system through utility class reuse

2. **Responsive Design Strategy**
   - Mobile-first development
   - Component swapping for different screen sizes
   - Percentage-based widths for fluid layouts

3. **Asset Management**
   - Consistent naming conventions for favicons
   - SVG icons for scalable, resolution-independent graphics
   - Consistent styling of icons with utility classes

Sources: [docs/assets/app.css:1-1764](), [docs/_includes/board_listing.html:1-121]()

## CSS Organization

The compiled `app.css` file contains:

1. **CSS Reset/Normalize**: Base styling to ensure consistent rendering across browsers
2. **Utility Classes**: Full set of Tailwind utility classes (layout, spacing, typography, colors)
3. **Responsive Utilities**: Media query-based classes for different screen sizes
4. **Custom Components**: Pre-styled components like `.prose` for rich text content

The CSS is intentionally not split into separate files, as Tailwind's approach is to deliver a single, optimized CSS file with all necessary utilities.

Sources: [docs/assets/app.css:1-558](), [docs/assets/app.css:593-946](), [docs/assets/app.css:1584-1764]()

## Summary

TheRemoteFreelancer uses a modern, utility-first styling approach with Tailwind CSS. This system provides a consistent design language across the site while enabling responsive layouts and easy component styling. Assets are managed through a combination of favicon files and inline SVG elements, with a focus on maintaining visual consistency across the interface.

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/yarn.lock](docs/yarn.lock)

</details>



This document describes the technical setup required to develop and contribute to TheRemoteFreelancer project. It covers the tools, dependencies, and configuration needed to work with both the content and the Jekyll-based documentation website. For information on how to add new resources or make content contributions, see [Contributing Guide](#4.1).

## Overview of Development Stack

TheRemoteFreelancer uses a modern web development stack for its documentation site, with Jekyll as the static site generator and various Node.js-based tools for CSS processing and optimization.

### Development Stack Architecture

```mermaid
graph TD
    subgraph "Core Technologies"
        Jekyll["Jekyll (Static Site Generator)"]
        Node["Node.js (Development Environment)"]
        TailwindCSS["Tailwind CSS (Utility Framework)"]
        PostCSS["PostCSS (CSS Processing)"]
    end
    
    subgraph "Build Pipeline"
        SourceFiles["Source Files (MD, HTML, CSS)"]
        Jekyll --> StaticHTML["Static HTML (_site/)"]
        TailwindCSS --> ProcessedCSS["Processed CSS"]
        PostCSS --> OptimizedCSS["Optimized CSS"]
        
        SourceFiles --> Jekyll
        SourceFiles --> TailwindCSS
        ProcessedCSS --> PostCSS
        OptimizedCSS --> StaticHTML
    end
    
    Node --> TailwindCSS
    Node --> PostCSS
```

Sources: 
- docs/package.json
- docs/package-lock.json
- .gitignore

## Prerequisites

To work on TheRemoteFreelancer, you need the following installed on your system:

- Git (for version control)
- Ruby and Bundler (for Jekyll)
- Node.js (for CSS processing tools)
- Yarn or npm (package managers)

## Setup Process

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/engineerapart/TheRemoteFreelancer.git
   cd TheRemoteFreelancer
   ```

2. Install Node.js dependencies:
   ```bash
   cd docs
   yarn install
   # or: npm install
   ```

3. Install Jekyll and Ruby dependencies (if not already set up)
4. Start the development server:
   ```bash
   bundle exec jekyll serve
   ```

5. Access the site at `http://localhost:4000`

### Development Workflow

```mermaid
flowchart LR
    EditContent["Edit Content"] --> JekyllServe["Jekyll Server"]
    JekyllServe --> Preview["Preview (localhost:4000)"]
    Preview --> MakeChanges["Make Changes"]
    MakeChanges --> JekyllServe
    Preview --> Commit["Git Commit"]
    Commit --> Push["Git Push"]
    Push --> GHPages["GitHub Pages Deployment"]
    
    subgraph "Content Sources"
        README["README.md"] --> EditContent
        CSV["sites.csv"] --> EditContent
        Templates["_layouts/*.html"] --> EditContent
        CSS["CSS files"] --> EditContent
    end
```

Sources:
- .gitignore
- System Architecture Overview diagram

## Node.js Dependencies

TheRemoteFreelancer uses several Node.js packages for CSS processing and site optimization:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tailwindcss | ^2.0.3 | Utility-first CSS framework |
| postcss | ^8.2.10 | CSS transformation tool |
| autoprefixer | ^10.2.5 | Add vendor prefixes to CSS |
| cssnano | ^4.1.10 | CSS minification |
| postcss-cli | ^8.3.1 | Command-line interface for PostCSS |
| postcss-import | ^14.0.0 | Handle CSS imports |
| @tailwindcss/typography | ^0.4.0 | Typography plugin for Tailwind |
| @tailwindcss/line-clamp | ^0.2.0 | Text truncation utilities |
| @fullhuman/postcss-purgecss | ^4.0.2 | Remove unused CSS |

Sources:
- [docs/package.json:4-14]()

## CSS Processing Pipeline

The project employs a sophisticated CSS processing pipeline to optimize the styling of the documentation website:

```mermaid
flowchart TD
    SourceCSS["Source CSS Files"] --> Import["postcss-import"]
    Import --> Tailwind["Tailwind CSS Processing"]
    Tailwind --> Autoprefixer["Autoprefixer"]
    Autoprefixer --> PurgeCSS["PurgeCSS (Production)"]
    PurgeCSS --> Minify["cssnano (Minification)"]
    Minify --> Final["Final CSS Output"]
```

Sources:
- [docs/package.json:4-14]()
- [docs/package-lock.json:10-23]()

## Project Structure

The key directories and files for development are:

```
TheRemoteFreelancer/
├── README.md              # Main content source
├── sites.csv              # Structured data for resources
├── docs/                  # Jekyll website
│   ├── _config.yml        # Jekyll configuration
│   ├── _layouts/          # Layout templates
│   ├── _includes/         # Reusable components
│   ├── assets/            # Static assets
│   ├── package.json       # Node.js dependencies
│   └── node_modules/      # Installed dependencies (gitignored)
└── .gitignore             # Git ignore rules
```

Sources:
- .gitignore
- System Architecture Overview

## Building for Production

To create a production build of the site:

```bash
cd docs
JEKYLL_ENV=production bundle exec jekyll build
```

The production build process includes:
1. Jekyll site generation
2. CSS optimization with PostCSS
3. Unused CSS removal with PurgeCSS
4. CSS minification with cssnano
5. Vendor prefix addition with Autoprefixer

The output will be in the `_site` directory, which contains the complete static site ready for deployment.

## Troubleshooting Common Issues

### Jekyll Cache Issues

If you encounter problems with stale content:

```bash
bundle exec jekyll clean
bundle exec jekyll serve
```

### Node.js Dependency Issues

If you have issues with Node.js dependencies:

```bash
# Update dependencies
yarn upgrade
# or
npm update

# Reinstall dependencies
rm -rf node_modules
yarn install
# or
npm ci
```

### Git Ignored Files

These files and directories are ignored by Git and won't be tracked:

- `_site/` (Jekyll output)
- `.sass-cache/`
- `.jekyll-metadata`
- `.jekyll-cache/`
- `node_modules/`
- `.DS_Store`

Sources:
- [.gitignore:1-12]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/build.sh](docs/build.sh)
- [docs/index.md](docs/index.md)

</details>



This guide explains how to contribute to TheRemoteFreelancer repository by adding new resources, making corrections, or improving the existing content. It covers the contribution process, formatting guidelines, and best practices for submitting changes. For information about the overall project structure, see [Overview](#1) or for details about the website architecture, see [Website Architecture](#3).

## 1. Contribution Types

TheRemoteFreelancer welcomes several types of contributions:

| Contribution Type | Description | Examples |
|-------------------|-------------|----------|
| New Resources | Adding new freelance platforms or job boards | Adding a new client platform with its ranking |
| Corrections | Fixing errors in existing listings | Updating incorrect website rankings |
| Improvements | Enhancing the structure or organization | Adding new categories, improving descriptions |
| Regional Resources | Adding region or language-specific platforms | Adding platforms for specific countries/languages |

Sources: [README.md:106-107]()

## 2. Contribution Workflow

### Contribution Process Diagram

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push Changes"]
    G --> H["Create Pull Request"]
    H --> I["Review Process"]
    I --> J["Merge to Main"]
```

The standard Git workflow applies to contributions to TheRemoteFreelancer:

1. **Fork the Repository**: Create your own copy of the repository
2. **Clone**: Download your fork to your local machine
3. **Create Branch**: Create a new branch for your changes
4. **Make Changes**: Add or modify content following the guidelines
5. **Test**: Preview your changes locally if applicable
6. **Commit & Push**: Save your changes and push to your fork
7. **Pull Request**: Submit your changes for review

Sources: [README.md:106-107]()

## 3. Resource Entry Format

When adding a new resource to TheRemoteFreelancer, you need to follow the established format in the README.md file.

### Resource Structure Diagram

```mermaid
graph TD
    A["Resource Entry"] --> B["Platform Name with URL"]
    A --> C["Rank Value"]
    A --> D["Resource Type"]
    A --> E["Hires These Types"]
    
    subgraph "Format"
        F["| [Name](url) | Rank | Type | Hires These Types |"]
    end
```

### Example Resource Entry

For the `Clients` section, each entry follows this format:

```
| [Platform Name](https://platform-url.com) | Rank | Optional Type | Types of Freelancers Hired |
```

Real example from the README:

```
| [Upwork](https://upwork.com) | 200 | | Designers, Developers, & Others |
```

Sources: [README.md:6-19]()

## 4. Resource Categories

When adding a new resource, you need to place it in the appropriate category based on the platform type. The main categories are:

### Category Structure Diagram

```mermaid
graph TD
    A["TheRemoteFreelancer Resources"] --> B["Clients Platforms"]
    A --> C["Jobs Boards"]
    A --> D["Agency Platforms"]
    A --> E["Tutoring Platforms"]
    A --> F["Other Resources"]
    A --> G["Regional/Language Resources"]
    
    B --> B1["Direct client interaction"]
    B --> B2["Platform takes cut"]
    
    C --> C1["Employer interaction"]
    C --> C2["Salary payment"]
    
    D --> D1["Minimal client interaction"]
    D --> D2["Agency pays freelancer"]
```

Use the table in the README to determine the appropriate category for a new resource:

| Category | Client Interaction | Work Environment | Payment | Project Choice | Vetting |
|----------|-------------------|-----------------|---------|---------------|---------|
| Clients | Direct with clients | Your control | Through platform | Complete control | Client vets you |
| Jobs | Direct with employers | Employer control | Salary | Complete job selection | Companies vet you |
| Agency | Little/no interaction | Flexible execution | Agency pays you | Limited choice | Agency vets you |

Sources: [README.md:111-119]()

## 5. Platform Ranking

When adding a new resource, you should include its popularity ranking. The ranking is based on SimilarWeb (previously Alexa) and indicates how popular the site is.

| Rank Range | Popularity Category |
|------------|---------------------|
| < 1,000 | Very Popular |
| 1,000 - 10,000 | Popular |
| 10,000 - 100,000 | Moderate |
| > 100,000 | Niche |

To find a site's ranking, you can use SimilarWeb or other web analytics services.

Sources: [README.md:4]()

## 6. Regional Resources Format

For region or language-specific resources, use the following format:

```
* [Region/Language]
  * [Platform Name](URL) - Brief description
```

Example from the README:

```
* UK
  * [Gigged AI](https://gigged.ai) - Newcomer in the space with Clients ready but little Talent.
```

Sources: [README.md:67-101]()

## 7. Testing Changes Locally

Before submitting your contribution, you can test your changes locally to ensure everything looks correct.

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Make Changes"]
    C --> D["Build Website Locally"]
    D --> E["Preview Changes"]
    
    subgraph "Local Testing Process"
        B --> B1["Bundle Install"]
        B --> B2["Node Modules Install"]
        D --> D1["Run build.sh"]
    end
```

1. Install Ruby dependencies: `bundle install`
2. Install Node.js dependencies: `npm install`
3. Build the site locally: `./docs/build.sh`
4. Preview the site by opening the generated files in your browser or using Jekyll's serve command

Sources: [docs/build.sh:1-5](), [.gitignore:1-12]()

## 8. Submission Guidelines

When submitting your pull request, follow these guidelines for a smooth review process:

1. **Descriptive Title**: Use a clear title that describes your changes
2. **Detailed Description**: Explain what you're adding or changing and why
3. **One Change Per PR**: Keep pull requests focused on one type of change
4. **Follow Existing Format**: Maintain consistency with the existing content
5. **Verify URLs**: Ensure all links work correctly
6. **Include Rankings**: Add the popularity ranking for new platforms

Sources: [README.md:106-107]()

## 9. Code of Conduct

While contributing to TheRemoteFreelancer, please:

1. Be respectful and inclusive in your language
2. Focus on factual information about platforms
3. Avoid promotional or biased content
4. Respond constructively to feedback on your contributions

## 10. Licensing

As stated in the README, TheRemoteFreelancer uses "The Unlicense," which means you can copy, modify, and distribute the content without restrictions.

Sources: [README.md:160-161]()