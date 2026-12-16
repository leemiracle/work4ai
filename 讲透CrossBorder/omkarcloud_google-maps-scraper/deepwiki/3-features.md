<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 3 Features · fetched 2026-11-17 -->

# Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a comprehensive overview of the Google Maps Scraper's core features and capabilities. You'll learn about the different extraction methods, task management system, results handling, data export options, and additional capabilities offered by the tool. For information about the user interface, see [User Interface](#2).

## Core Extraction Features

The Google Maps Scraper offers multiple ways to extract business data from Google Maps, catering to different user needs.

### Search Query-Based Extraction

The most basic and common way to extract data is by entering search queries. Users can input multiple queries, and the system will process each one to extract business information.

```mermaid
flowchart TD
    subgraph "Query-Based Extraction Process"
        Query["User Search Query"] --> TaskCreation["Task Creation"]
        TaskCreation --> Scraping["Google Maps Scraping"]
        Scraping --> DataProcessing["Data Processing"]
        DataProcessing --> Results["Extraction Results"]
    end
    
    subgraph "Data Extracted Per Business"
        Results --> Name["Business Name"]
        Results --> Address["Full Address"]
        Results --> Phone["Phone Number"]
        Results --> Website["Website URL"]
        Results --> Rating["Rating"]
        Results --> Reviews["Reviews Count"]
        Results --> Categories["Categories"]
        Results --> OpenHours["Opening Hours"]
        Results --> AdditionalFields["30+ Additional Fields"]
    end
```

Sources: README.md:98-107, README.md:126-130

### Google Maps Links Extraction

Users can directly input Google Maps links to extract detailed information about specific businesses.

```mermaid
flowchart LR
    subgraph "Links-Based Extraction"
        Links["Google Maps Links"] --> Validation["Link Validation"]
        Validation --> DirectExtraction["Direct Business Data Extraction"]
        DirectExtraction --> Results["Business Details"]
    end
```

Sources: README.md:131-132

### Country-Level Scraping

A powerful feature that allows users to extract data for specific business types across an entire country by automatically generating queries for all cities in that country.

```mermaid
flowchart TD
    subgraph "Country-Level Scraping"
        Input["Business Type + Country"] --> CityGeneration["City List Generation"]
        CityGeneration --> QueryFormation["Query Formation for Each City"]
        QueryFormation --> ParallelExecution["Parallel Execution of Queries"]
        ParallelExecution --> Aggregation["Results Aggregation"]
    end
```

Sources: README.md:134-135

### Reviews Scraping

Extract customer reviews for specific businesses, providing valuable insights into customer sentiment and experience.

```mermaid
flowchart LR
    subgraph "Reviews Extraction Process"
        Business["Business Listing"] --> ReviewsExtraction["Reviews Extraction"]
        ReviewsExtraction --> ReviewsProcessing["Reviews Processing"]
        ReviewsProcessing --> ReviewsData["Reviews Data (Up to 240 per business)"]
    end
    
    subgraph "Reviews Data Points"
        ReviewsData --> ReviewText["Review Text"]
        ReviewsData --> ReviewRating["Rating"]
        ReviewsData --> ReviewerName["Reviewer Name"]
        ReviewsData --> ReviewDate["Review Date"]
    end
```

Sources: README.md:137-140

## Task Management System

The Google Maps Scraper includes a robust task management system that allows users to create, monitor, and control extraction tasks.

### Task Creation and Monitoring

When a user initiates an extraction, the system creates a task and displays its status in real-time. Tasks can be in one of three states: pending, in progress, or completed.

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> InProgress: Task starts
    InProgress --> Completed: Task finishes
    InProgress --> Aborted: User aborts
    Completed --> [*]
    Aborted --> [*]
```

Sources: README.md:142-149

### Task Controls

Users can abort running tasks or delete completed tasks, providing full control over the extraction process.

```mermaid
flowchart LR
    subgraph "Task Control Actions"
        Task["Extraction Task"] --> Abort["Abort Action"]
        Task --> Delete["Delete Action"]
        Abort --> AbortProcess["Stop Extraction Process"]
        Delete --> RemoveTask["Remove Task from List"]
    end
```

Sources: README.md:148-149

### Combined Results Task

The system automatically creates an "All Task" that combines results from multiple queries, providing a consolidated view of all extracted data.

```mermaid
flowchart TD
    subgraph "Combined Results Functionality"
        Task1["Task 1: Query A"] --> Results1["Results A"]
        Task2["Task 2: Query B"] --> Results2["Results B"]
        Results1 --> AllTask["All Task"]
        Results2 --> AllTask
        AllTask --> CombinedResults["Combined Results A+B"]
    end
```

Sources: README.md:151-155

## Results Management

The Google Maps Scraper provides comprehensive tools for managing and analyzing extraction results.

### Viewing and Organizing Results

Results can be viewed in a tabular format with various options for organization and analysis.

```mermaid
flowchart TD
    subgraph "Results Management Features"
        Results["Extraction Results"] --> View["Tabular View"]
        View --> Sort["Sorting Options"]
        View --> Filter["Filtering Capabilities"]
        View --> Export["Export Functions"]
    end
```

Sources: README.md:157-162

### Intelligent Sorting

The system offers multiple sorting options, with the default being "Best Potential Customers" based on a combination of factors.

| Sorting Option | Description | Priority |
|----------------|-------------|----------|
| Best Potential Customers (Default) | Combines reviews count, website presence, and ad spending | 1 |
| Reviews Count | Businesses with more reviews first | 2 |
| Website Presence | Businesses with websites first | 3 |
| Ad Spending | Businesses spending on ads first | 4 |
| Name | Alphabetical order | 5 |

Sources: README.md:163-174

### Advanced Filtering

Users can apply various filters to narrow down results based on specific criteria such as rating, review count, presence of website, etc.

```mermaid
flowchart LR
    subgraph "Filtering System"
        Results["Raw Results"] --> FilterPanel["Filter Panel"]
        FilterPanel --> RatingFilter["Rating Filter"]
        FilterPanel --> ReviewsFilter["Reviews Count Filter"]
        FilterPanel --> WebsiteFilter["Website Presence Filter"]
        FilterPanel --> CategoryFilter["Category Filter"]
        RatingFilter & ReviewsFilter & WebsiteFilter & CategoryFilter --> FilteredResults["Filtered Results"]
    end
```

Sources: README.md:176-180

## Data Export Options

Extracted data can be exported in multiple formats to facilitate further analysis and integration with other systems.

### Export Formats

```mermaid
flowchart LR
    subgraph "Export System"
        Results["Extraction Results"] --> ExportButton["Export Button"]
        ExportButton --> CSV["CSV Format"]
        ExportButton --> JSON["JSON Format"]
        ExportButton --> Excel["Excel Format"]
        CSV & JSON & Excel --> LocalStorage["Local Storage"]
    end
```

Sources: README.md:182-186

### Character Encoding Options

The system offers options for handling non-English characters during export.

```mermaid
flowchart TD
    subgraph "Character Encoding Options"
        ExportProcess["Export Process"] --> EnglishConversion["English Conversion Option"]
        EnglishConversion -->|Checked| ConvertedText["Convert Non-English to English (e.g., 'しんちゃん' to 'Shinchan')"]
        EnglishConversion -->|Unchecked| OriginalText["Preserve Original Characters"]
    end
```

Sources: README.md:411-423

## Version Features Comparison

The Google Maps Scraper offers both free and pro versions with different feature sets.

| Feature | Free Version | Pro Version |
|---------|--------------|-------------|
| Search Limit | 20 searches/month | Unlimited searches (lifetime) |
| Country-Level Scraping | ❌ | ✅ |
| Reviews Scraping | ❌ | ✅ |
| Data Export | ✅ | ✅ |
| Core Business Details | ✅ | ✅ |
| Updates | Limited | Lifetime |
| Support | Limited | Premium WhatsApp Support |

Sources: README.md:194-201

## Website Contact Extractor Addon

An optional addon that extracts additional contact information from business websites.

```mermaid
flowchart TD
    subgraph "Website Contact Extractor Workflow"
        ScrapeResults["Google Maps Extraction Results"] --> ContactExtractor["Website Contact Extractor"]
        ContactExtractor --> RapidAPI["RapidAPI Service"]
        RapidAPI --> FullContact["Extended Contact Information"]
        
        FullContact --> Email["Email Addresses"]
        FullContact --> LinkedIn["LinkedIn Profiles"]
        FullContact --> Facebook["Facebook Pages"]
        FullContact --> Twitter["Twitter Accounts"]
        FullContact --> OtherSocial["Other Social Platforms"]
    end
```

### Addon Usage Options

The addon offers two primary ways to extract contact information:

```mermaid
flowchart LR
    subgraph "Contact Extraction Options"
        Option1["Option 1: All Places"] -->|"Uses more API credits"| AllExtraction["Extract for All Results"]
        Option2["Option 2: Selected Websites"] -->|"Saves API credits"| SelectiveExtraction["Extract for Chosen Websites"]
        
        AllExtraction & SelectiveExtraction --> APIKey["RapidAPI Key Required"]
        APIKey --> Results["Contact Information Results"]
    end
```

Sources: README.md:295-333

### Addon Pricing Plans

| Plan | Capacity | Cost |
|------|----------|------|
| Free | 200 places/month | $0 |
| Basic | 1,000 places | $6 |
| Premium | 10,000 places | $33 ($3.33/1,000) |

Sources: README.md:335-347

## Feature Limitations and Considerations

Understanding the limitations of the Google Maps Scraper helps users make the most of the tool.

### Google Maps Limitations

Google Maps itself imposes certain limitations that affect the scraper's operation:

- Maximum of 120 results per search query
- Possible incomplete review sets due to technical limitations
- Character encoding issues with non-English text in some export formats

### System Requirements and Considerations

To ensure optimal performance:

- Auto sleep mode must be disabled on the user's device
- A stable internet connection is required
- Chrome browser must be installed

Sources: README.md:189-191, README.md:350-365

## Technical Implementation Details

The Google Maps Scraper is built using the Botasaurus Desktop framework, which provides the foundation for:

```mermaid
flowchart TD
    subgraph "Technical Architecture"
        BotasaurusDesktop["Botasaurus Desktop Framework"] --> DesktopApp["Cross-Platform Desktop Application"]
        BotasaurusDesktop --> UIDashboard["UI Dashboard"]
        BotasaurusDesktop --> TaskManagement["Task Management System"]
        BotasaurusDesktop --> DataProcessing["Data Processing Capabilities"]
        BotasaurusDesktop --> ExportFeatures["Export Functionality"]
        
        DesktopApp --> Windows["Windows Support"]
        DesktopApp --> Mac["Mac Support"]
        DesktopApp --> Linux["Linux Support"]
    end
```

Sources: README.md:377-392

---

