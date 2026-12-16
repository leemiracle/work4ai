<!-- source: DeepWiki mcp.deepwiki.com · repo engineerapart/TheRemoteFreelancer · page 1 Overview · fetched 2026-11-17 -->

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

