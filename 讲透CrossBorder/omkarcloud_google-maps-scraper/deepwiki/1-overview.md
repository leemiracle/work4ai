<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a technical overview of the Google Maps Scraper, a desktop application designed for extracting business information from Google Maps. It covers the system architecture, core components, data flow, and key functionality.

## Purpose and Scope

The Google Maps Scraper extracts business data from Google Maps through a user-friendly desktop interface. It allows users to:

- Extract business information using search queries or direct Google Maps links
- Perform country-level scraping for comprehensive data collection
- Collect review data from specific businesses
- Export data in multiple formats (CSV, JSON, Excel)

For detailed information on specific features, refer to:
- [Search Queries](#3.1)
- [Country-Level Scraping](#3.2)
- [Reviews Scraping](#3.3)
- [Task Management](#3.4)
- [Data Export Options](#3.5)
- [Pro Version](#4)
- [Website Contact Extractor Addon](#5)

## System Architecture

The Google Maps Scraper follows a modular architecture designed for efficient data extraction and processing.

### High-Level Architecture

```mermaid
graph TD
    User[("User")] --> |"Interacts with"| Desktop["GoogleMapsExtractor"]
    
    subgraph "Core Components"
        Desktop --> UI["UserInterface"]
        Desktop --> ScrapingEngine["ScrapingEngine"]
        Desktop --> DataProcessor["DataProcessor"]
        Desktop --> TaskManager["TaskManager"]
    end
    
    ScrapingEngine --> |"Extracts data from"| GoogleMaps["GoogleMapsAPI"]
    ScrapingEngine --> |"Sends raw data to"| DataProcessor
    DataProcessor --> |"Stores processed data"| DataStorage["DataStorage"]
    
    subgraph "Integration"
        Desktop --> |"Optional"| WebsiteExtractor["WebsiteContactExtractor"]
        WebsiteExtractor --> |"Uses"| RapidAPI["RapidAPIService"]
    end
    
    subgraph "Output Formats"
        DataStorage --> CSV["CSVExport"]
        DataStorage --> JSON["JSONExport"]
        DataStorage --> Excel["ExcelExport"]
    end
    
    TaskManager --> |"Manages"| ScrapingTasks["ScrapingTasks"]
```

Sources: README.md:49-56

## User Interface Flow

The application consists of three main UI routes that guide users through the data extraction process.

```mermaid
graph TD
    Start[("User")] --> HomePage["HomePageRoute (/)"]
    
    subgraph "User Interface Flow"
        HomePage --> |"Input search criteria"| SearchInput["SearchInputComponent"]
        HomePage --> |"Click Run"| TaskCreation["TaskCreationHandler"]
        
        TaskCreation --> OutputPage["OutputPageRoute (/output)"]
        OutputPage --> |"Displays"| TaskList["TaskListComponent"]
        
        OutputPage --> |"Select task"| ResultsPage["ResultsPageRoute (/output/1)"]
        ResultsPage --> |"Displays"| ResultsTable["ResultsTableComponent"]
        ResultsPage --> |"Export"| ExportOptions["ExportOptionsComponent"]
    end
    
    SearchInput --> |"Contains"| SearchQueries["SearchQueriesInput"]
    SearchInput --> |"Contains"| LinksInput["LinksInput"]
    SearchInput --> |"Contains"| CountryLevel["CountryLevelConfig"]
    SearchInput --> |"Contains"| ReviewsScraping["ReviewsConfig"]
    SearchInput --> |"Contains"| EmailExtraction["SocialLinksConfig"]
    
    TaskList --> |"Provides"| TaskControls["TaskControlsComponent"]
    ResultsTable --> |"Includes"| SortFilter["SortFilterComponent"]
```

Sources: README.md:117-160

### Key UI Components

| Page | Route | Purpose |
|------|-------|---------|
| Home Page | / | Input search criteria and configuration options |
| Output Page | /output | Task management and status monitoring |
| Results Page | /output/1 | View, sort, filter, and export extracted data |

Sources: README.md:123-127

## Data Processing Flow

The following diagram illustrates how data flows through the system, from input to output:

```mermaid
graph TD
    Start["InputQuery"] --> TaskCreation["TaskCreationProcess"]
    
    subgraph "Data Extraction Workflow"
        TaskCreation --> |"Creates"| ScrapeTask["ScrapeTask"]
        ScrapeTask --> |"Status: Pending"| TaskQueue["TaskQueue"]
        TaskQueue --> |"Status: In Progress"| Extraction["DataExtractor"]
        Extraction --> |"Scrapes"| GoogleMaps["GoogleMapsAPI"]
        GoogleMaps --> |"Returns raw data"| Extraction
        Extraction --> |"Processes"| DataProcessing["DataProcessor"]
        DataProcessing --> |"Stores"| DataStorage["DataStore"]
        DataStorage --> |"Status: Completed"| CompletedTask["CompletedTask"]
    end
    
    CompletedTask --> |"View"| Results["ResultsViewer"]
    
    Results --> |"Default Sort"| BestSort["BestPotentialCustomersSort"]
    Results --> |"Filter"| FilterOptions["FilterHandler"]
    Results --> |"Export"| ExportOptions["ExportHandler"]
    
    ExportOptions --> CSV["CSVExporter"]
    ExportOptions --> JSON["JSONExporter"] 
    ExportOptions --> Excel["ExcelExporter"]
    
    subgraph "Optional Contact Extraction"
        Results --> |"If configured"| WebsiteExtractor["WebsiteContactExtractor"]
        WebsiteExtractor --> |"API Request"| RapidAPI["RapidAPIClient"]
        RapidAPI --> |"Returns contact data"| ContactData["ContactData"]
        ContactData --> |"Enhances"| Results
    end
```

Sources: README.md:166-176, README.md:296-333

## Feature Overview

### Search Methods

The system provides multiple ways to identify businesses for data extraction:

1. **Query-based Search**: Users can input search terms like "Web Developers in Bangalore"
2. **Direct Links**: Users can provide Google Maps links directly
3. **Country-level Scraping**: Extract data for a specific business type across all cities in a country

Sources: README.md:100-138

### Data Collection

The extractor collects over 40 data points for each business, including:

- Basic information (name, address, phone)
- Business attributes (category, rating, review count)
- Contact details (website, email)
- Geographic data (latitude, longitude)
- Additional metadata (price level, open hours)

For reviews scraping, the system extracts up to 240 reviews per place.

Sources: README.md:53-55, README.md:138-140

### Data Management

The system includes comprehensive data management capabilities:

1. **Task Management**: Create, monitor, abort, and delete scraping tasks
2. **Results Sorting**: Default sort by "Best Potential Customers" criteria (Reviews, Website presence, Ad spending)
3. **Filtering**: Apply filters to narrow down results
4. **Data Export**: Export in CSV, JSON, or Excel formats

Sources: README.md:143-187

## Version Comparison

The system comes in two versions with different capabilities:

```mermaid
graph LR
    subgraph "Free Version"
        FreeFeatures["Features"]
        FreeFeatures --> FreeSearch["Limited Search Queries (20/month)"]
        FreeFeatures --> FreeResults["Core Results"]
        FreeFeatures --> FreeExport["Data Export"]
    end
    
    subgraph "Pro Version"
        ProFeatures["Features"]
        ProFeatures --> ProSearch["Unlimited Search Queries"]
        ProFeatures --> ProResults["Enhanced Results"]
        ProFeatures --> ProExport["Data Export"]
        ProFeatures --> ProCountry["Country-Level Scraping"]
        ProFeatures --> ProReviews["Reviews Scraping"]
    end
```

Sources: README.md:196-203

## Website Contact Extractor Addon

The system offers an optional addon for extracting additional contact information:

```mermaid
graph TD
    Start["WebsiteContactExtractor"] --> |"Configuration"| Options["ExtractionOptions"]
    
    Options --> |"Option 1"| AllWebsites["ExtractForAllPlaces"]
    Options --> |"Option 2"| SelectedWebsites["ExtractForSelectedWebsites"]
    
    AllWebsites --> |"Requires"| APIKey1["RapidAPIKey"]
    SelectedWebsites --> |"Requires"| APIKey2["RapidAPIKey"]
    
    APIKey1 --> |"Connects to"| RapidAPI["RapidAPIService"]
    APIKey2 --> |"Connects to"| RapidAPI
    
    RapidAPI --> |"Returns"| ContactData["ContactInformation"]
    ContactData --> |"Enhances"| Results["ScrapedResults"]
```

Sources: README.md:296-333

## Technical Foundation

The Google Maps Scraper is built using Botasaurus, a web scraping framework that provides:

- Cross-platform desktop application capabilities
- UI dashboard with task management
- Data manipulation and export features
- Caching, parallel, and asynchronous scraping functionality

Sources: README.md:376-397

## System Requirements and Considerations

For optimal operation, the system requires:

- Google Chrome browser installed
- Auto sleep mode disabled on the device
- Stable internet connection during scraping operations

Sources: README.md:62-65, README.md:351-365

---

