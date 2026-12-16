# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the high-level architecture and core components of the Google Maps Scraper. It explains how the system is structured, how different components interact, and how data flows through the system to extract business information from Google Maps. For information about specific features and usage, see [Overview](#1) and [Features](#3).

## 1. High-Level Architecture Overview

The Google Maps Scraper is designed as a desktop application built using a modular architecture. It provides an interface for extracting business data from Google Maps through different search methods and presenting the data in various formats.

```mermaid
graph TD
    User["User"] --> |"Interacts with"| Desktop["Desktop Application"]
    
    subgraph "Core Components"
        Desktop --> UI["User Interface Module"]
        Desktop --> TaskManager["Task Management System"]
        UI --> TaskManager
        TaskManager --> ScrapingEngine["Scraping Engine"]
        ScrapingEngine --> |"Extracts data from"| GoogleMaps["Google Maps"]
        ScrapingEngine --> |"Sends to"| DataProcessor["Data Processor"]
        DataProcessor --> |"Stores in"| DataStorage["Data Storage"]
    end
    
    subgraph "Integration Components"
        WebsiteExtractor["Website Contact Extractor"]
        WebsiteExtractor --> |"Uses"| RapidAPI["RapidAPI Service"]
        DataStorage --> |"Data enhancement"| WebsiteExtractor
    end
    
    subgraph "Output Systems"
        DataStorage --> ExportModule["Export Module"]
        ExportModule --> CSV["CSV Export"]
        ExportModule --> JSON["JSON Export"]
        ExportModule --> Excel["Excel Export"]
    end
```

Sources: README.md

## 2. Core Components

### 2.1 User Interface Module

The User Interface is implemented as a web-based dashboard with three main pages that handle different aspects of the application workflow:

```mermaid
graph TD
    subgraph "User Interface Pages"
        HomePage["Home Page (/)"] --> |"Creates"| Tasks["Scraping Tasks"]
        Tasks --> OutputPage["Output Page (/output)"]
        OutputPage --> |"Shows task details"| ResultsPage["Results Page (/output/{task_id})"]
    end
    
    subgraph "Home Page Components"
        HomePage --> QueryInput["Search Query Input"]
        HomePage --> LinksInput["Google Maps Links Input"]
        HomePage --> CountryConfig["Country-Level Configuration"]
        HomePage --> ReviewsConfig["Reviews Configuration"]
        HomePage --> ContactConfig["Email & Social Links Configuration"]
    end
    
    subgraph "Output Page Components"
        OutputPage --> TaskList["Task List"]
        TaskList --> TaskStatus["Task Status Indicators"]
        TaskList --> TaskControls["Task Control Buttons"]
        TaskList --> AllTaskView["Combined Results View"]
    end
    
    subgraph "Results Page Components"
        ResultsPage --> ResultsTable["Results Table"]
        ResultsTable --> SortingControls["Sorting Controls"]
        ResultsTable --> FilteringControls["Filtering Controls"]
        ResultsPage --> ExportControls["Export Controls"]
        ResultsPage --> ContactExtraction["Website Contact Extraction"]
    end
```

Sources: README.md

### 2.2 Task Management System

The Task Management System handles the creation, execution, monitoring, and control of scraping operations:

```mermaid
graph TD
    User["User"] --> |"Creates"| ScrapeTask["Scraping Task"]
    
    subgraph "Task Management System"
        ScrapeTask --> |"Status: Pending"| TaskQueue["Task Queue"]
        TaskQueue --> |"Status: In Progress"| Execution["Task Execution"]
        Execution --> |"Status: Completed"| CompletedTask["Completed Task"]
        Execution --> |"Status: Failed"| FailedTask["Failed Task"]
        
        User --> |"Can abort"| Execution
        User --> |"Can delete"| ScrapeTask
        
        CompletedTask --> |"Creates"| Results["Task Results"]
        Results --> DataStorage["Data Storage"]
    end
```

Sources: README.md

### 2.3 Scraping Engine

The Scraping Engine is responsible for the actual data extraction from Google Maps, handling different types of queries and extraction methods:

```mermaid
graph TD
    TaskManager["Task Management System"] --> |"Triggers"| ScrapingEngine["Scraping Engine"]
    
    subgraph "Scraping Engine Components"
        ScrapingEngine --> QueryProcessor["Query Processor"]
        QueryProcessor --> |"Processes"| DirectQueries["Direct Search Queries"]
        QueryProcessor --> |"Processes"| LinkQueries["Google Maps Links"]
        QueryProcessor --> |"Processes"| CountryQueries["Country-Level Queries"]
        
        ScrapingEngine --> DataExtractor["Data Extractor"]
        DataExtractor --> |"Extracts"| BasicData["Basic Business Data"]
        DataExtractor --> |"Extracts"| ReviewsData["Reviews Data"]
        
        ScrapingEngine --> CacheSystem["Cache System"]
    end
    
    ScrapingEngine --> |"Extracts from"| GoogleMaps["Google Maps"]
    ScrapingEngine --> |"Sends to"| DataProcessor["Data Processor"]
```

Sources: README.md

### 2.4 Data Processor and Storage

The Data Processor handles the transformation, organization, and storage of the extracted data:

```mermaid
graph TD
    ScrapingEngine["Scraping Engine"] --> |"Raw data"| DataProcessor["Data Processor"]
    
    subgraph "Data Processing Components"
        DataProcessor --> Cleaner["Data Cleaner"]
        Cleaner --> Formatter["Data Formatter"]
        Formatter --> Organizer["Data Organizer"]
        Organizer --> |"Stores in"| DataStorage["Data Storage"]
    end
    
    DataStorage --> |"Provides data for"| UI["User Interface"]
    DataStorage --> |"Provides data for"| ExportModule["Export Module"]
    ExportModule --> |"Exports as"| CSV["CSV"]
    ExportModule --> |"Exports as"| JSON["JSON"]
    ExportModule --> |"Exports as"| Excel["Excel"]
```

Sources: README.md

## 3. Data Extraction Process

The following diagram illustrates the complete data extraction process from user input to result delivery:

```mermaid
graph TD
    Start["User Input"] --> |"Creates"| Task["Scraping Task"]
    
    subgraph "Data Extraction Workflow"
        Task --> |"Status: Pending"| Queue["Task Queue"]
        Queue --> |"Status: In Progress"| Processing["Data Extraction Process"]
        Processing --> |"Interacts with"| GoogleMaps["Google Maps"]
        GoogleMaps --> |"Returns raw data"| Processing
        Processing --> |"Processes"| Cleaning["Data Cleaning"]
        Cleaning --> |"Formats"| Storing["Data Storage"]
        Storing --> |"Status: Completed"| Completion["Completed Task"]
    end
    
    Completion --> |"Access"| ResultsView["Results View"]
    ResultsView --> |"Options"| DataHandling["Data Handling"]
    
    subgraph "Data Handling Options"
        DataHandling --> Sorting["Sort by Criteria"]
        DataHandling --> Filtering["Apply Filters"]
        DataHandling --> Exporting["Export Data"]
        
        Exporting --> CSVExport["CSV Format"]
        Exporting --> JSONExport["JSON Format"] 
        Exporting --> ExcelExport["Excel Format"]
    end
    
    subgraph "Optional Enhancement"
        ResultsView --> |"If selected"| WebsiteExtractor["Website Contact Extractor"]
        WebsiteExtractor --> |"API Request"| RapidAPI["RapidAPI Service"]
        RapidAPI --> |"Returns contact data"| ContactData["Contact Information"]
        ContactData --> |"Enhances"| ResultsView
    end
```

Sources: README.md

## 4. Component Interactions

This sequence diagram shows how the various components interact during a typical scraping operation:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant TM as "Task Manager"
    participant SE as "Scraping Engine"
    participant GM as "Google Maps"
    participant DP as "Data Processor"
    participant DS as "Data Storage"
    participant EM as "Export Module"
    
    User->>UI: Input search query
    UI->>TM: Create scraping task
    TM->>SE: Execute scraping task
    SE->>GM: Extract business data
    GM->>SE: Return raw data
    SE->>DP: Process raw data
    DP->>DS: Store processed data
    TM->>UI: Update task status to completed
    UI->>User: Display completion notification
    User->>UI: View results
    UI->>DS: Request task results
    DS->>UI: Return results data
    UI->>User: Display results table
    User->>UI: Request data export
    UI->>EM: Initialize export operation
    EM->>DS: Request results data
    DS->>EM: Provide results data
    EM->>User: Download exported file
```

Sources: README.md

## 5. Free vs Pro Version Architecture Differences

The Google Maps Scraper has two versions: Free and Pro. The following diagram illustrates the architectural differences between them:

```mermaid
graph LR
    subgraph "Core Architecture"
        UI["User Interface"]
        TM["Task Management"]
        SE["Scraping Engine"]
        DP["Data Processing"]
        EM["Export Module"]
    end
    
    subgraph "Free Version"
        FreeLimit["Search Limit: 20/month"]
        FreeBasic["Basic Features"]
        
        FreeLimit --- UI
        FreeBasic --- SE
    end
    
    subgraph "Pro Version"
        ProUnlimited["Unlimited Searches"]
        ProCountry["Country-Level Scraping"]
        ProReviews["Reviews Scraping"]
        
        ProUnlimited --- UI
        ProCountry --- SE
        ProReviews --- SE
    end
```

Sources: README.md

## 6. Website Contact Extractor Integration

The Website Contact Extractor is an optional addon that enhances the extracted data with contact information:

```mermaid
graph TD
    subgraph "Main System"
        DataStorage["Data Storage"] --> |"Business data with URLs"| WebsiteExtractor
    end
    
    subgraph "Website Contact Extractor"
        WebsiteExtractor["Website Contact Extractor"]
        WebsiteExtractor --> |"Option 1"| AllWebsites["Extract for All Places"]
        WebsiteExtractor --> |"Option 2"| SelectedWebsites["Extract for Selected Websites"]
        
        AllWebsites --> |"Requires"| APIKey1["RapidAPI Key"]
        SelectedWebsites --> |"Requires"| APIKey2["RapidAPI Key"]
        
        APIKey1 --> RapidAPI["RapidAPI Service"]
        APIKey2 --> RapidAPI
        
        RapidAPI --> |"Returns"| ContactData["Contact Information"]
        ContactData --> |"Enhances"| DataStorage
    end
    
    subgraph "RapidAPI Plans"
        FreePlan["Free: 200 places/month"]
        BasicPlan["Basic: $6/1000 contacts"]
        PremiumPlan["Premium: $33/10000 contacts"]
        
        RapidAPI --- FreePlan
        RapidAPI --- BasicPlan
        RapidAPI --- PremiumPlan
    end
```

Sources: README.md

## 7. Technology Stack

The Google Maps Scraper is built using the Botasaurus web scraping framework, which provides capabilities for:

- Desktop application development for multiple platforms (Windows, Mac, Linux)
- UI dashboard with task management
- Data handling (sorting, filtering, exporting)
- Caching, parallel, and asynchronous scraping

The desktop application is available for:
- Windows (.exe)
- Mac (.dmg)
- Ubuntu/Debian (.deb)
- Fedora/CentOS/Red Hat (.rpm)

Sources: README.md

## 8. Summary

The Google Maps Scraper architecture is designed to provide an efficient and user-friendly way to extract business data from Google Maps. Its modular architecture separates concerns between the user interface, task management, data extraction, processing, storage, and export capabilities. 

The system allows for extensibility through the Website Contact Extractor addon and offers different levels of functionality through the Free and Pro versions. Built on the Botasaurus framework, it leverages advanced scraping techniques to deliver accurate results while maintaining a simple user experience.

Sources: README.md

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/demo.gif](screenshots/demo.gif)
- [screenshots/instructions.png](screenshots/instructions.png)
- [screenshots/purchase-success.png](screenshots/purchase-success.png)

</details>



This document provides a technical overview of the Google Maps Scraper's user interface components, structure, and interactions. The Google Maps Scraper features a desktop application with a web-based interface that allows users to extract business information from Google Maps through an intuitive workflow.

For information about specific features like Search Queries or Country-Level Scraping, see [Features](#3). For details about the Pro version's capabilities, see [Pro Version](#4).

## Interface Architecture

The Google Maps Scraper utilizes a page-based navigation system with three primary interface screens. Each page serves a distinct purpose in the data extraction workflow.

```mermaid
graph LR
    subgraph "User Interface Structure"
        HomePage["Home Page ('/')"] --> |"Click Run"| OutputPage["Output Page ('/output')"]
        OutputPage --> |"Select Task"| ResultsPage["Results Page ('/output/1')"]
        ResultsPage --> |"Start New Search"| HomePage
    end

    subgraph "Home Page Functions"
        HomePage --> InputQueries["Search Queries Input"]
        HomePage --> InputLinks["Google Maps Links Input"]
        HomePage --> CountryOptions["Country-Level Options"]
        HomePage --> ReviewOptions["Reviews Scraping Options"]
        HomePage --> EmailOptions["Email Extraction Options"]
    end

    subgraph "Output Page Functions"
        OutputPage --> TaskStatus["Task Status Monitoring"]
        OutputPage --> TaskManagement["Task Management Controls"]
        OutputPage --> AllTaskView["Combined Results View"]
    end

    subgraph "Results Page Functions"
        ResultsPage --> DataDisplay["Results Table Display"]
        ResultsPage --> SortingTools["Sorting Capabilities"]
        ResultsPage --> FilteringTools["Filtering Options"]
        ResultsPage --> ExportOptions["Data Export"]
        ResultsPage --> ContactExtractor["Website Contact Extractor"]
    end
```

Sources: README.md:115-122, README.md:124-156, README.md:157-187

## Page Structure and Navigation

The application uses a URL-based navigation structure with three main pages that guide the user through the data extraction process.

| Page | URL | Primary Purpose | Key Components |
|------|-----|-----------------|----------------|
| Home Page | / | Configure and start searches | Query inputs, configuration options, Run button |
| Output Page | /output | Task management | Task list, status indicators, task controls |
| Results Page | /output/1 | View and manage results | Results table, sort/filter tools, export options |

### Navigation Flow

```mermaid
sequenceDiagram
    participant User
    participant Home as "Home Page ('/')"
    participant Output as "Output Page ('/output')"
    participant Results as "Results Page ('/output/1')"
    
    User->>Home: Opens application
    User->>Home: Enters search queries
    User->>Home: Configures options
    User->>Home: Clicks "Run" button
    Home->>Output: Redirects after task creation
    
    User->>Output: Views task status
    User->>Output: Selects specific task
    Output->>Results: Redirects to selected task results
    
    User->>Results: Views data
    User->>Results: Sorts/filters data
    User->>Results: Exports data
    
    User->>Results: Clicks to extract website contacts
    Results->>Results: Shows contact extraction interface
    
    User->>Home: Navigates back for new search
```

Sources: README.md:115-122, README.md:124-156, README.md:157-187

## Home Page

The Home Page serves as the starting point for all scraping operations. Users input their search parameters and configure extraction options before initiating the scraping process.

### Interface Components

```mermaid
graph TD
    subgraph "Home Page ('/')"
        QueriesSection["Queries Input Section"] --> |"Enter multiple<br>queries"| QueryList["Queries List"]
        LinksSection["Links Input Section"] --> |"Enter multiple<br>Google Maps links"| LinksList["Links List"]
        
        CountrySection["Country-Level Scraping Section"] --> CountryOptions["Country Selection Options"]
        
        ReviewsSection["Reviews Scraping Section"] --> ReviewOptions["Reviews Configuration"]
        
        EmailSection["Email and Social Links Section"] --> APIKeyInput["RapidAPI Key Input"]
        
        RunButton["Run Button"] --> |"Creates<br>task"| TaskCreation["Task Creation"]
    end
    
    TaskCreation --> Redirect["Redirect to Output Page"]
```

Sources: README.md:124-139, README.md:300-333

### Input Methods

The Home Page offers multiple ways to identify targets for data extraction:

1. **Search Queries Input**:
   - Text area for entering multiple search terms
   - Each query on a separate line
   - Example: "Web Developers in Bangalore", "Web Developers in Mumbai"

2. **Google Maps Links Input**:
   - Text area for entering Google Maps URLs
   - Direct links to business listings

3. **Country-Level Scraping**:
   - Options to scrape across an entire country
   - Targets all cities in a selected country for comprehensive data collection

4. **Reviews Scraping**:
   - Configuration for extracting business reviews
   - Guaranteed to extract at least 240 reviews per place (when available)

5. **Email and Social Links Extraction**:
   - Optional integration with Website Contact Extractor
   - Requires RapidAPI key input

Sources: README.md:100-113, README.md:130-139, README.md:300-321

## Output Page

The Output Page serves as task management central, allowing users to monitor and control multiple scraping operations.

### Interface Components

```mermaid
graph TD
    subgraph "Output Page ('/output')"
        TaskList["Task List"] --> |"Displays"| Tasks["Multiple Tasks"]
        
        Tasks --> Status{{"Task Status Indicator"}}
        Status --> Pending["Pending"]
        Status --> InProgress["In Progress"]
        Status --> Completed["Completed"]
        
        Tasks --> Controls["Task Controls"]
        Controls --> AbortButton["Abort Task Button"]
        Controls --> DeleteButton["Delete Task Button"]
        
        AllTask["All Task Entry"] --> |"Combines<br>results from<br>multiple queries"| CombinedResults["Combined Results"]
    end
    
    Tasks --> |"Click on<br>task"| TaskRedirect["Redirect to Results Page"]
```

Sources: README.md:142-156

### Task Management

The Output Page provides comprehensive task management capabilities:

1. **Task Status Monitoring**:
   - Visual indicators for task progress (pending, in progress, completed)
   - Real-time updates as tasks advance through stages

2. **Task Control Actions**:
   - Abort Button: Stops a running task
   - Delete Button: Removes a task and its data

3. **Combined Results View**:
   - "All Task" entry automatically created for multiple queries
   - Aggregates results from all related searches for comprehensive analysis

Sources: README.md:145-155

## Results Page

The Results Page displays the extracted data and provides tools for organizing, analyzing, and exporting information.

### Interface Components

```mermaid
graph TD
    subgraph "Results Page ('/output/1')"
        ResultsTable["Results Table"] --> |"Displays"| BusinessData["Business Data"]
        
        SortingSection["Sorting Section"] --> SortOptions["Sort Options"]
        SortOptions --> SortByReviews["Sort by Reviews"]
        SortOptions --> SortByName["Sort by Name"]
        SortOptions --> SortByBestCustomers["Sort by Best Potential Customers"]
        
        FilterSection["Filter Section"] --> FilterOptions["Filter Options"]
        
        ExportSection["Export Section"] --> ExportButtons["Export Buttons"]
        ExportButtons --> CSVExport["CSV Export"]
        ExportButtons --> JSONExport["JSON Export"]
        ExportButtons --> ExcelExport["Excel Export"]
        
        ContactsSection["Website Contact Extractor"] --> |"Extract email<br>and social links"| ContactOptions["Contact Extraction Options"]
        ContactOptions --> AllWebsites["Extract for All Places"]
        ContactOptions --> SelectedWebsites["Extract for Selected Websites"]
    end
```

Sources: README.md:157-187, README.md:295-333

### Data Management

The Results Page offers powerful data management capabilities:

1. **Results Display**:
   - Tabular presentation of extracted business data
   - 40+ data points per business listing

2. **Sorting Options**:
   - Default "Best Potential Customers" sort uses multiple criteria:
     - Reviews (higher count first)
     - Website presence (businesses with websites first)
     - Ad spending (businesses investing in ads first)
   - Additional sorting options by name, reviews, and other attributes

3. **Filtering**:
   - Toggle filters via "Show Filters" button
   - Multiple filter criteria available to narrow results

4. **Data Export**:
   - Export in CSV, JSON, or Excel formats
   - Option to convert non-English characters to English for better compatibility

5. **Website Contact Extraction**:
   - Integration with RapidAPI service
   - Extract email addresses and social media links
   - Options to extract for all businesses or only selected websites

Sources: README.md:157-187, README.md:302-333, README.md:412-424

## English Character Conversion

The Results Page includes a special feature for handling non-English characters in exported data.

```mermaid
graph TD
    ExportSection["Export Section"] --> CharacterOption["English Character Conversion Option"]
    CharacterOption --> |"Checked (default)"| ConvertToEnglish["Convert to English Characters<br>Example: しんちゃん → Shinchan"]
    CharacterOption --> |"Unchecked"| PreserveOriginal["Preserve Original Characters"]
    
    PreserveOriginal --> ExcelIssue["Potential Excel Display Issues"]
    ExcelIssue --> GoogleSheetsWorkaround["Google Sheets Workaround"]
```

Sources: README.md:411-424

## Integration with Website Contact Extractor

The user interface provides integration points with the optional Website Contact Extractor add-on for enhanced data collection.

### Integration Options

```mermaid
graph TD
    subgraph "Contact Extraction Integration"
        HomePage["Home Page"] --> |"Option 1: Configure<br>during search"| HomePageIntegration["Email and Social Links<br>Extraction Section"]
        HomePageIntegration --> |"Enter"| APIKey1["RapidAPI Key"]
        
        ResultsPage["Results Page"] --> |"Option 2: Extract after<br>results available"| ResultsPageIntegration["Website Contact<br>Extractor Button"]
        ResultsPageIntegration --> |"Click"| ExtractorInterface["Extractor Interface"]
        ExtractorInterface --> |"Enter"| APIKey2["RapidAPI Key"]
        ExtractorInterface --> |"Choose"| WebsiteSelection["Website Selection Options"]
        WebsiteSelection --> AllSites["All Sites"]
        WebsiteSelection --> SelectedSites["Selected Sites"]
    end
    
    APIKey1 --> |"Uses"| APIService["RapidAPI Service"]
    APIKey2 --> |"Uses"| APIService
    
    APIService --> |"Returns"| EnhancedData["Enhanced Business Data<br>with Contact Information"]
```

Sources: README.md:295-333

## Version Differences in UI

The user interface has certain limitations in the free version compared to the Pro version.

| UI Feature | Free Version | Pro Version |
|------------|-------------|-------------|
| Search Queries | Limited to 20 searches per month | Unlimited searches |
| Country-Level Scraping | Not available | Available |
| Reviews Scraping | Not available | Available |
| Core Interface | Full access | Full access |
| Task Management | Full access | Full access |
| Export Capabilities | Full access | Full access |
| Website Contact Extractor | Available (separate subscription) | Available (separate subscription) |

Sources: README.md:194-205, README.md:246-262

The user interface provides a complete workflow from configuring searches to managing and analyzing results, with additional options for enhanced data extraction and management based on the user's subscription level.

---

# Page: Home Page

# Home Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/demo.gif](screenshots/demo.gif)
- [screenshots/instructions.png](screenshots/instructions.png)
- [screenshots/purchase-success.png](screenshots/purchase-success.png)

</details>



## Purpose and Scope

The Home Page serves as the primary user interface for initiating and configuring Google Maps extraction tasks. This page enables users to specify search criteria and configure scraping options before starting the data extraction process. From this interface, users can:

1. Input search queries or Google Maps links to extract business information
2. Configure country-level scraping for comprehensive data collection
3. Enable reviews scraping for customer sentiment analysis
4. Set up email and social media extraction for contact acquisition
5. Start the scraping process with a single click

For information about managing tasks after they've been created, see the [Output Page](#2.2) and for viewing and exporting results, see the [Results Page](#2.3).

## Interface Overview

### Component Structure

```mermaid
graph TD
    HomePage["Home Page (/)"] --> InputSection["Input Section"]
    HomePage --> ConfigSection["Configuration Section"]
    HomePage --> RunSection["Run Section"]
    
    InputSection --> SearchQueries["Search Queries Input"]
    InputSection --> LinksInput["Google Maps Links Input"]
    
    ConfigSection --> CountryLevel["Country-Level Scraping"]
    ConfigSection --> ReviewsConfig["Reviews Scraping"]
    ConfigSection --> EmailConfig["Email & Social Links Extraction"]
    
    RunSection --> RunButton["Run Button"]
    RunButton --> TaskCreation["Task Creation"]
    TaskCreation --> OutputPage["Output Page (/output)"]
```

The Home Page interface is divided into three main sections:
1. **Input Section**: Where users specify what data to extract
2. **Configuration Section**: Where users configure advanced scraping options
3. **Run Section**: Where users initiate the scraping process

Sources: [README.md:124-139]()

## Input Methods

The Home Page offers two primary methods for specifying what data to extract from Google Maps:

### Search Queries Input

Users can enter multiple search queries to extract business information from Google Maps. Each query is processed as a separate task, with results automatically combined into an "All Task" for convenience.

```mermaid
graph LR
    SearchQueries["Search Queries Input"] --> Query1["Query: Web Developers in Bangalore"]
    SearchQueries --> Query2["Query: Web Developers in Mumbai"]
    Query1 --> ScrapeTask1["ScrapeTask 1"]
    Query2 --> ScrapeTask2["ScrapeTask 2"]
    ScrapeTask1 --> AllTask["All Task (Combined Results)"]
    ScrapeTask2 --> AllTask
    ScrapeTask1 --> ScrapingEngine["Scraping Engine"]
    ScrapeTask2 --> ScrapingEngine
    ScrapingEngine --> DataStorage["Data Storage"]
```

**Example search queries:**
- "Restaurants in New York"
- "Web Developers in Bangalore"
- "Coffee shops in London"

**Note**: Each query can return up to 120 search results due to Google Maps limitations.

Sources: [README.md:102-104](), [README.md:147-155](), [README.md:189-192]()

### Google Maps Links Input

As an alternative to search queries, users can directly input Google Maps links. This is useful when you already have specific search results or map views that you want to extract data from.

```mermaid
graph LR
    LinksInput["Google Maps Links Input"] --> Link1["maps.google.com/search URL"]
    LinksInput --> Link2["maps.google.com/place URL"]
    Link1 --> LinkTask1["ScrapeTask 1"]
    Link2 --> LinkTask2["ScrapeTask 2"]
    LinkTask1 --> AllLinkTask["All Task (Combined Results)"]
    LinkTask2 --> AllLinkTask
    LinkTask1 --> ScrapingEngine["Scraping Engine"]
    LinkTask2 --> ScrapingEngine
    ScrapingEngine --> DataStorage["Data Storage"]
```

**Example links:**
- `https://www.google.com/maps/search/restaurants+near+me`
- `https://www.google.com/maps/place/[specific place]`

Sources: [README.md:131-132]()

## Configuration Options

The Home Page provides several advanced configuration options that enhance the scraping capabilities:

### Country-Level Scraping (Pro Feature)

This feature allows users to scrape data for a specific type of business across all cities in a country, enabling comprehensive data collection at a national level.

```mermaid
graph TD
    CountryLevel["Country-Level Scraping"] --> BusinessType["Business Type Input"]
    CountryLevel --> CountrySelect["Country Selection"]
    BusinessType --> ExampleBusiness["Example: Restaurants"]
    CountrySelect --> ExampleCountry["Example: USA"]
    ExampleBusiness --> CityTaskGenerator["City Task Generator"]
    ExampleCountry --> CityTaskGenerator
    CityTaskGenerator --> MultipleTasks["Multiple ScrapeTask Objects"]
    MultipleTasks --> ScrapingEngine["Scraping Engine"]
    ScrapingEngine --> DataProcessing["Data Processing"]
    DataProcessing --> DataStorage["Data Storage"]
```

This feature is particularly useful for:
- Market research across an entire country
- Competitive analysis in multiple cities
- Finding regional patterns in business distribution

Sources: [README.md:134-135]()

### Reviews Scraping (Pro Feature)

This option allows users to extract customer reviews for the places found in their search queries, providing valuable insights into customer opinions and satisfaction levels.

```mermaid
graph TD
    ReviewsConfig["Reviews Scraping"] --> EnableOption["Enable Reviews Extraction"]
    EnableOption --> ReviewsTaskCreation["Reviews Task Creation"]
    ReviewsTaskCreation --> ScrapingEngine["Scraping Engine"]
    ScrapingEngine --> ReviewsExtraction["Reviews Extraction Process"]
    ReviewsExtraction --> ReviewsData["Reviews Data Objects"]
    ReviewsData --> DataProcessing["Data Processing"]
    DataProcessing --> DataStorage["Data Storage"]
```

**Note**: You are guaranteed to receive at least 240 reviews per place. In some cases, due to technical limitations, the complete set of reviews may not be available.

Sources: [README.md:137-140]()

### Email and Social Links Extraction (Addon)

This optional addon allows users to extract contact information, including email addresses and social media links, from the websites of businesses found in search results.

```mermaid
graph TD
    EmailConfig["Email & Social Links Extraction"] --> APIKeyInput["RapidAPI Key Input"]
    EmailConfig --> ExtractionOptions["Extraction Option Selection"]
    ExtractionOptions --> AllPlacesOption["Extract for All Places"]
    ExtractionOptions --> SelectedPlacesOption["Extract for Selected Places"]
    APIKeyInput --> RapidAPIService["Website Contact Extractor API"]
    AllPlacesOption --> RapidAPIService
    SelectedPlacesOption --> RapidAPIService
    RapidAPIService --> ContactData["Contact Data Objects"]
    ContactData --> DataMerging["Data Merging Process"]
    DataMerging --> EnhancedResults["Enhanced Results Dataset"]
```

**RapidAPI Plans:**

| Plan | Capacity | Price |
|------|----------|-------|
| Free | 200 places/month | $0 |
| Basic | 1,000 contacts | $6 |
| Premium | 10,000 contacts | $33 |

**Setup Process:**
1. Sign up on RapidAPI
2. Subscribe to the Website Contact Extractor API
3. Copy your API key
4. Enter the key in the Email and Social Links Extraction section

Sources: [README.md:295-320](), [README.md:334-348]()

## Running a Task

Once all search queries and configuration options are set, users can click the "Run" button to initiate the scraping process.

```mermaid
graph TD
    RunButton["Run Button"] --> TaskCreation["Task Creation Process"]
    TaskCreation --> ScrapeTaskObjects["ScrapeTask Objects"]
    ScrapeTaskObjects --> TaskQueue["Task Queue"]
    TaskQueue --> TaskInProgress["Task Status: In Progress"]
    TaskInProgress --> ScrapingEngine["Scraping Engine"]
    ScrapingEngine --> DataExtraction["Google Maps Data Extraction"]
    DataExtraction --> DataProcessing["Data Processing Module"]
    DataProcessing --> DataStorage["Data Storage System"]
    DataStorage --> TaskCompleted["Task Status: Completed"]
    TaskCompleted --> OutputRedirect["Output Page Redirect (/output)"]
    OutputRedirect --> ResultsView["Results Page View (/output/id)"]
    ResultsView --> DataViewing["Data Viewing Interface"]
    ResultsView --> DataExport["Data Export Options (CSV, JSON, Excel)"]
```

**Process Flow:**
1. The system creates scraping tasks based on user inputs
2. Tasks are added to a queue and processed by the scraping engine
3. Users are redirected to the Output Page where they can monitor task progress
4. When tasks complete, users can view and export the extracted data

The extracted data includes over 40 data points for each business, such as name, address, phone number, website, rating, reviews count, and more.

Sources: [README.md:106-108](), [README.md:143-144](), [README.md:163-186]()

---

# Page: Output Page

# Output Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/instructions.png](screenshots/instructions.png)

</details>



The Output Page is the task management interface of the Google Maps Scraper system, located at the '/output' route. This page allows users to monitor and manage their scraping tasks, view task statuses, and perform operations like aborting or deleting tasks. For information about viewing the actual extracted data, see [Results Page](#2.3).

## Purpose and Functionality

The Output Page serves as a central dashboard for monitoring all scraping tasks initiated from the Home Page. It provides real-time status updates for each task and offers controls to manage tasks throughout their lifecycle.

```mermaid
flowchart TD
    subgraph "Output Page Components"
        TaskList["TaskList"] --> TaskItem["TaskItem"]
        TaskItem --> TaskStatus["Status Indicator"]
        TaskItem --> TaskControls["Task Controls"]
        TaskList --> AllTask["All Task (Combined Results)"]
        
        TaskStatus -->|"Displays"| StatusPending["Pending"]
        TaskStatus -->|"Displays"| StatusInProgress["In Progress"]
        TaskStatus -->|"Displays"| StatusCompleted["Completed"]
        
        TaskControls -->|"Actions"| AbortButton["Abort Task"]
        TaskControls -->|"Actions"| DeleteButton["Delete Task"]
        TaskControls -->|"Actions"| ViewResults["View Results"]
    end
```

Sources: [README.md:142-156]()

## Task Management Flow

The Output Page plays a crucial role in the overall task management flow of the Google Maps Scraper. Tasks are created on the Home Page, managed on the Output Page, and their results are viewed on the Results Page.

```mermaid
flowchart LR
    subgraph "User Flow"
        HomePage["/"]
        OutputPage["/output"]
        ResultsPage["/output/:taskId"]
        
        HomePage -->|"Task Creation"| OutputPage
        OutputPage -->|"Task Selection"| ResultsPage
        ResultsPage -->|"Return to tasks"| OutputPage
    end
    
    subgraph "Task States"
        CreateTask["CreateTask()"]
        PendingState["Pending"]
        InProgressState["In Progress"]
        CompletedState["Completed"]
        AbortedState["Aborted"]
        
        CreateTask --> PendingState
        PendingState --> InProgressState
        InProgressState --> CompletedState
        InProgressState -->|"User aborts"| AbortedState
    end
    
    HomePage --> CreateTask
    OutputPage -->|"Shows"| PendingState
    OutputPage -->|"Shows"| InProgressState
    OutputPage -->|"Shows"| CompletedState
    OutputPage -->|"Shows"| AbortedState
    OutputPage -->|"Abort action"| AbortedState
    CompletedState -->|"View results"| ResultsPage
```

Sources: [README.md:117-156]()

## Task List Interface

The task list is the main component of the Output Page, displaying all tasks and their current status. Each task is represented as a row in the list with associated controls.

| Element | Description | Possible Actions |
|---------|-------------|------------------|
| Task Name | Displays the query or source of the task | Click to view results |
| Status Indicator | Shows current state: Pending, In Progress, Completed | None |
| Task Controls | Buttons for task management | Abort, Delete |
| All Task | Special task combining results from multiple queries | Click to view combined results |

Sources: [README.md:147-156]()

## Task Statuses

Tasks in the Output Page can have different statuses reflecting their current state in the execution lifecycle:

```mermaid
stateDiagram-v2
    [*] --> "Pending"
    "Pending" --> "In Progress": Task starts
    "In Progress" --> "Completed": Extraction finished
    "In Progress" --> "Aborted": User aborts
    "Completed" --> [*]
    "Aborted" --> [*]
    "Completed" --> "Deleted": User deletes
    "Aborted" --> "Deleted": User deletes
    "Pending" --> "Deleted": User deletes
    "Deleted" --> [*]
```

| Status | Description |
|--------|-------------|
| Pending | Task has been created but extraction has not yet started |
| In Progress | Google Maps data extraction is currently running |
| Completed | Extraction has finished successfully, results are available |
| Aborted | Task was manually stopped by the user before completion |
| Deleted | Task and its results have been removed from the system |

Sources: [README.md:147-149]()

## Task Controls

The Output Page provides interactive controls for managing tasks:

1. **Abort Task**: Stops a running task before it completes
2. **Delete Task**: Removes a task and its associated data from the system
3. **View Results**: Navigates to the Results Page for a selected task

```mermaid
flowchart TD
    subgraph "Task Controls Interface"
        TaskItem["TaskItem"] --> AbortButton["Abort Button"]
        TaskItem --> DeleteButton["Delete Button"]
        TaskItem --> ViewButton["View Results"]
        
        AbortButton -->|"onClick"| AbortTaskHandler["AbortTaskHandler()"]
        DeleteButton -->|"onClick"| DeleteTaskHandler["DeleteTaskHandler()"]
        ViewButton -->|"onClick"| NavigateToResults["Navigate to /output/:taskId"]
        
        AbortTaskHandler -->|"Updates"| TaskStatus["Task Status"]
        DeleteTaskHandler -->|"Removes"| TaskItem
        NavigateToResults -->|"Opens"| ResultsPage["Results Page"]
    end
```

Sources: [README.md:149-150]()

## "All Task" Feature

The Output Page introduces a special task named "All Task" that aggregates results from multiple related queries:

```mermaid
flowchart LR
    subgraph "All Task Mechanism"
        Query1["Query 1: Web Developers in Bangalore"]
        Query2["Query 2: Web Developers in Mumbai"]
        AllTask["All Task"]
        
        Query1 -->|"Results merged into"| AllTask
        Query2 -->|"Results merged into"| AllTask
        
        AllTask -->|"Combined View"| ResultsPage["Results Page"]
    end
```

This feature allows users to see a comprehensive view of results across multiple search queries, facilitating easier analysis and comparison.

Sources: [README.md:152-156]()

## Integration with Data Processing Flow

The Output Page interfaces with the underlying data processing system to display task status and manage task execution:

```mermaid
flowchart TD
    subgraph "UI Layer"
        OutputPage["/output Page"]
        TaskListComponent["TaskList Component"]
        TaskItemComponent["TaskItem Component"]
        
        OutputPage --> TaskListComponent
        TaskListComponent --> TaskItemComponent
    end
    
    subgraph "Task Management Layer"
        TaskManager["TaskManager"]
        TaskQueue["TaskQueue"]
        TaskProcessor["TaskProcessor"]
        
        TaskManager -->|"Manages"| TaskQueue
        TaskQueue -->|"Tasks processed by"| TaskProcessor
    end
    
    subgraph "Data Layer"
        DataStorage["DataStorage"]
        TaskStatus["TaskStatus"]
        TaskResults["TaskResults"]
        
        TaskStatus -->|"Stored in"| DataStorage
        TaskResults -->|"Stored in"| DataStorage
    end
    
    TaskItemComponent -->|"Display status"| TaskStatus
    TaskItemComponent -->|"Control actions"| TaskManager
    TaskProcessor -->|"Updates"| TaskStatus
    TaskProcessor -->|"Produces"| TaskResults
```

Sources: [README.md:142-156]()

## Usage Examples

### Managing Running Tasks

When multiple scraping tasks are running simultaneously, the Output Page provides a central interface to monitor their progress. Users can identify which tasks are taking longer to complete and make decisions about whether to abort them to free up system resources.

### Reviewing Completed Tasks

After tasks complete, users can review the list of finished tasks and navigate to their respective Results Pages to view and analyze the extracted data. The completion status helps users quickly identify which tasks have finished successfully.

### Using the All Task Feature

When conducting market research across multiple cities (e.g., "Web Developers in Bangalore" and "Web Developers in Mumbai"), the All Task feature combines these results into a single comprehensive dataset that can be viewed, sorted, and filtered as a unified collection.

Sources: [README.md:152-156]()

## Summary

The Output Page serves as the task management control center for the Google Maps Scraper, offering a clear visual representation of task status and providing controls for task management. It bridges the gap between the initial task creation on the Home Page and the data exploration on the Results Page, ensuring users have full visibility and control over the scraping process.

---

# Page: Results Page

# Results Page

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/instructions.png](screenshots/instructions.png)

</details>



## Purpose and Scope

The Results Page is the primary interface for viewing, analyzing, and exporting data extracted from Google Maps. It provides comprehensive tools for managing scraped business information, including sorting, filtering, and exporting capabilities. The page is designed to help users effectively process and utilize the data collected through scraping tasks.

For information about overall task management, see [Output Page](#2.2).

## Page Structure and Navigation

The Results Page is accessible from the Output Page by selecting a specific task. It is located at the route `/output/{task_id}` where `task_id` is the identifier of the selected scraping task.

**Results Page Layout Diagram**

```mermaid
graph TB
    subgraph "ResultsPage"
        Header["Header Section"]
        ResultsTable["Results Table"]
        FilterSection["Filter Section"]
        ExportSection["Export Section"]
        AddonSection["Website Contact Extractor Section"]
    end

    Header --> |"Contains"| TaskInfo["Task Information"]
    Header --> |"Contains"| ActionButtons["Action Buttons"]
    
    ResultsTable --> |"Displays"| BusinessData["Business Data"]
    ResultsTable --> |"Contains"| SortControls["Sorting Controls"]
    ResultsTable --> |"Contains"| Pagination["Pagination Controls"]
    
    FilterSection --> |"Contains"| FilterOptions["Filter Options"]
    FilterSection --> |"Contains"| ShowHideButton["Show/Hide Filters Button"]
    
    ExportSection --> |"Contains"| ExportFormats["Export Format Options"]
    ExportSection --> |"Contains"| ConversionOptions["Character Conversion Options"]
    
    AddonSection --> |"Contains"| ExtractorButton["Website Contact Extractor Button"]
    AddonSection --> |"Contains"| APIKeyInput["RapidAPI Key Input"]
```

Sources: [README.md:157-159]()

## Data Display

The Results Page displays extracted business data in a comprehensive table format. Each row represents a business listing from Google Maps, with columns displaying various data points.

### Data Fields

The Results Page displays over 40 data points for each business, including:

| Category | Fields |
|----------|--------|
| Basic Information | Name, Address, Category, Phone, Website |
| Location Data | Latitude, Longitude, City, Postal Code, State |
| Business Metrics | Rating, Reviews Count, Price Level |
| Contact Information | Email, Social Media Links (when using Website Contact Extractor) |
| Operational Data | Hours, Popular Times, Plus Code |
| Marketing Indicators | Is Spending on Ads, CID (Customer ID) |

Sources: [README.md:158-160](), [README.md:198]()

## Sorting Functionality

The Results Page provides powerful sorting capabilities to organize data according to user needs.

### Default Sorting: "Best Potential Customers"

By default, the Results Page sorts business listings using a proprietary algorithm called "Best Potential Customers", which prioritizes:

1. Reviews Count (higher count first) - Indicates business popularity and activity
2. Website Presence (businesses with websites first) - Indicates technological adoption
3. Ad Spending (businesses spending on ads first) - Indicates marketing budget availability

**Sorting Logic Diagram**

```mermaid
flowchart TD
    Start["Begin Sorting"] --> DefaultSort{"Using Default Sort?"}
    
    DefaultSort -->|"Yes"| BestCustomers["Apply 'Best Potential Customers' Algorithm"]
    DefaultSort -->|"No"| CustomSort["Apply Selected Sort Criteria"]
    
    BestCustomers --> ReviewSort["1. Sort by Reviews Count (Descending)"]
    ReviewSort --> WebsiteSort["2. Sort by Website Presence"]
    WebsiteSort --> AdSort["3. Sort by Ad Spending Status"]
    
    CustomSort --> ApplySingle["Apply Single Column Sort"]
    
    AdSort --> Results["Display Sorted Results"]
    ApplySingle --> Results
```

### Custom Sorting Options

Users can sort by individual columns by clicking the column headers in the results table. Available sort fields include:

- Name (alphabetical)
- Category
- Reviews Count
- Rating
- City/Location
- Address
- And other data fields

Sources: [README.md:162-175]()

## Filtering System

The Results Page provides a robust filtering system to narrow down results based on specific criteria. Filters help users focus on businesses that meet particular requirements.

### Filter Controls

Filters are accessible via the "Show Filters" button, which expands the filter section. Users can apply multiple filters simultaneously to refine their search results.

**Filter UI Interaction Diagram**

```mermaid
sequenceDiagram
    participant User
    participant FilterButton as "Show Filters Button"
    participant FilterPanel as "Filter Panel"
    participant ResultsTable as "Results Table"
    
    User->>FilterButton: Clicks "Show Filters"
    FilterButton->>FilterPanel: Expands filter panel
    User->>FilterPanel: Sets filter criteria
    User->>FilterPanel: Applies filters
    FilterPanel->>ResultsTable: Updates with filtered results
    User->>FilterButton: Clicks "Hide Filters"
    FilterButton->>FilterPanel: Collapses filter panel
```

### Common Filter Categories

- Business Attributes (category, rating range, price level)
- Location Data (city, state, postal code)
- Operational Characteristics (open now, hours of operation)
- Marketing Indicators (has website, is spending on ads)
- Data Quality Filters (has phone number, has address)

Sources: [README.md:176-180]()

## Export Functionality

The Results Page provides comprehensive export options to download the scraped data in various formats for further analysis or integration with other systems.

### Export Process Flow

**Export Process Diagram**

```mermaid
flowchart TD
    Start["User Initiates Export"] --> SelectFormat["Select Export Format"]
    SelectFormat --> ConfigureOptions["Configure Export Options"]
    ConfigureOptions --> LanguageOption{"Convert Non-English Characters?"}
    
    LanguageOption -->|"Yes"| ConvertChars["Convert to English"]
    LanguageOption -->|"No"| PreserveChars["Preserve Original Characters"]
    
    ConvertChars --> GenerateFile["Generate Export File"]
    PreserveChars --> GenerateFile
    
    GenerateFile --> FileType{"Selected Format"}
    FileType -->|"CSV"| CSV["Generate CSV File"]
    FileType -->|"JSON"| JSON["Generate JSON File"]
    FileType -->|"Excel"| Excel["Generate Excel File"]
    
    CSV --> Download["Download File"]
    JSON --> Download
    Excel --> Download
```

### Export Formats

The Results Page supports the following export formats:

| Format | Description | Use Case |
|--------|-------------|----------|
| CSV | Comma-separated values | Compatible with spreadsheet applications and data analysis tools |
| JSON | JavaScript Object Notation | Ideal for programming and web applications |
| Excel | Microsoft Excel format | Business analysis and reporting |

### Character Conversion Options

For international data, the Results Page offers character conversion options:

- Convert to English (default): Transliterates non-English characters to their English equivalents (e.g., "しんちゃん" → "Shinchan")
- Preserve Original Characters: Maintains original character sets for authentic representation

Sources: [README.md:181-185](), [README.md:411-423]()

## Website Contact Extractor Integration

The Results Page integrates with the Website Contact Extractor addon, allowing users to enhance their scraped data with additional contact information.

### Contact Extraction Workflow

**Contact Extraction Diagram**

```mermaid
flowchart TD
    Start["Initiate Contact Extraction"] --> Method{"Extraction Method"}
    
    Method -->|"Option 1: All Websites"| AllSites["Extract for All Places"]
    Method -->|"Option 2: Selected Websites"| SelectedSites["Extract for Specific Websites"]
    
    AllSites --> RequireKey1["Require RapidAPI Key"]
    SelectedSites --> RequireKey2["Require RapidAPI Key"]
    
    RequireKey1 --> ProcessAll["Process All Websites"]
    RequireKey2 --> SelectWebsites["Select Specific Websites"]
    SelectWebsites --> ProcessSelected["Process Selected Websites"]
    
    ProcessAll --> API1["Call Website Contact Extractor API"]
    ProcessSelected --> API2["Call Website Contact Extractor API"]
    
    API1 --> Enhance1["Enhance Results with Contact Data"]
    API2 --> Enhance2["Enhance Results with Contact Data"]
    
    Enhance1 --> Display1["Display Enhanced Results"]
    Enhance2 --> Display2["Display Enhanced Results"]
```

### Extracted Contact Data

The Website Contact Extractor addon enriches business data with:

- Email addresses
- LinkedIn profiles
- Facebook pages
- Twitter accounts
- Instagram profiles
- Other social media links
- Additional contact information

Sources: [README.md:295-342]()

## Technical Implementation

The Results Page is built on a client-server architecture that manages data retrieval, processing, and presentation.

### Component Architecture

**Component Architecture Diagram**

```mermaid
graph TB
    subgraph "Client-Side Components"
        ResultsPageUI["Results Page UI"]
        SortingEngine["Sorting Engine"]
        FilterEngine["Filter Engine"]
        ExportEngine["Export Engine"]
        DataTable["Data Table Component"]
        APIClient["API Client"]
    end
    
    subgraph "Server-Side Components"
        APIController["API Controller"]
        DataProcessor["Data Processor"]
        StorageAdapter["Storage Adapter"]
        TaskManager["Task Manager"]
        ExportFormatters["Export Formatters"]
    end
    
    ResultsPageUI --> DataTable
    ResultsPageUI --> SortingEngine
    ResultsPageUI --> FilterEngine
    ResultsPageUI --> ExportEngine
    
    SortingEngine --> APIClient
    FilterEngine --> APIClient
    ExportEngine --> APIClient
    
    APIClient --> APIController
    
    APIController --> DataProcessor
    APIController --> TaskManager
    APIController --> ExportFormatters
    
    DataProcessor --> StorageAdapter
    ExportFormatters --> StorageAdapter
```

### Data Flow

1. When a user navigates to the Results Page, the application loads task data from storage
2. The UI renders the data in the results table with default sorting applied
3. User interactions (sorting, filtering, exporting) trigger API calls to the server
4. The server processes these requests and returns the appropriate data
5. The UI updates to reflect the changes

### Key Technical Considerations

- **Performance Optimization**: The Results Page implements lazy loading and pagination to handle large datasets efficiently
- **State Management**: User preferences for sorting and filtering are maintained in the application state
- **Export Processing**: Data conversion and formatting for exports are handled server-side to reduce client-side processing
- **Responsive Design**: The interface adapts to different screen sizes for optimal viewing experience

Sources: [README.md:157-185]()

## User Interaction Flows

The Results Page supports several key user interaction flows:

### Data Analysis Flow

**Data Analysis Diagram**

```mermaid
sequenceDiagram
    participant User
    participant ResultsPage
    participant DataTable
    participant FilterPanel
    participant SortControls
    
    User->>ResultsPage: Navigate to Results Page
    ResultsPage->>DataTable: Display data with default sorting
    User->>SortControls: Change sorting criteria
    SortControls->>DataTable: Re-sort data
    User->>FilterPanel: Apply filters
    FilterPanel->>DataTable: Filter data
    User->>DataTable: Review filtered and sorted data
```

### Data Export Flow

**Data Export Diagram**

```mermaid
sequenceDiagram
    participant User
    participant ResultsPage
    participant ExportPanel
    participant Server
    
    User->>ResultsPage: Navigate to Results Page
    User->>ExportPanel: Click Export button
    User->>ExportPanel: Select export format
    User->>ExportPanel: Configure character conversion
    User->>ExportPanel: Confirm export
    ExportPanel->>Server: Request data export
    Server->>ExportPanel: Return formatted file
    ExportPanel->>User: Download file to local system
```

### Contact Extraction Flow

**Contact Extraction Diagram**

```mermaid
sequenceDiagram
    participant User
    participant ResultsPage
    participant ContactExtractor
    participant RapidAPI
    
    User->>ResultsPage: Navigate to Results Page
    User->>ContactExtractor: Click Website Contact Extractor
    User->>ContactExtractor: Enter RapidAPI key
    User->>ContactExtractor: Select extraction method
    ContactExtractor->>RapidAPI: Send extraction request
    RapidAPI->>ContactExtractor: Return contact data
    ContactExtractor->>ResultsPage: Update results with contact data
    ResultsPage->>User: Display enhanced data
```

Sources: [README.md:295-342](), [README.md:157-185]()

## Summary

The Results Page serves as the central hub for data analysis in the Google Maps Scraper application. It provides a comprehensive set of tools for viewing, sorting, filtering, and exporting extracted business data. Key features include:

1. Detailed data display with over 40 business attributes
2. Intelligent default sorting to identify "Best Potential Customers"
3. Flexible filtering system to focus on specific business criteria
4. Multiple export formats with character conversion options
5. Integration with the Website Contact Extractor for enhanced data collection

Through these capabilities, the Results Page enables users to effectively manage and utilize the business data collected through Google Maps scraping operations.

Sources: [README.md:157-185](), [README.md:295-342]()

---

# Page: Features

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

# Page: Search Queries

# Search Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)

</details>



This document explains how to effectively use search queries within the Google Maps Scraper to extract business information. Search queries are the primary method for specifying what business data you want to collect from Google Maps. For information about directly using Google Maps links instead of search queries, see the Home Page section [Home Page](#2.1).

## 1. Introduction to Search Queries

Search queries in the Google Maps Scraper allow you to specify what businesses or places you want to extract data from. The system processes these queries by searching Google Maps and retrieving up to 120 results per query.

```mermaid
graph TD
    subgraph "Search Query Input Methods"
        A["User Input"] --> B["Basic Search Queries"]
        A --> C["Google Maps Links"]
        A --> D["Country-Level Queries"]
    end
    
    subgraph "Query Processing"
        B --> E["Query Parser"]
        C --> E
        D --> E
        E --> F["Task Creation"]
        F --> G["Google Maps Scraping"]
        G --> H["Results Storage"]
    end
    
    subgraph "Results"
        H --> I["Up to 120 results per query"]
        I --> J["Data with 40+ fields per place"]
    end
```

Sources: [README.md:99-107]()

## 2. Types of Search Queries

The Google Maps Scraper supports several types of search queries to accommodate different extraction needs:

### 2.1 Basic Search Queries

Basic search queries are simple text queries that you would typically enter into Google Maps search box, such as "Web Developers in Bangalore" or "Italian Restaurants in New York".

### 2.2 Multiple Search Queries

You can enter multiple queries separated by new lines to create batch extraction tasks. Each query will generate its own set of results, and they will also be combined into an "All Task" result.

```mermaid
graph TD
    subgraph "Multiple Search Queries Input"
        A["Query 1: Web Developers in Bangalore"] 
        B["Query 2: Web Developers in Mumbai"]
        C["Query 3: Web Developers in Delhi"]
    end
    
    subgraph "Task Creation"
        A --> D["Task 1"]
        B --> E["Task 2"]
        C --> F["Task 3"]
        A & B & C --> G["All Task (Combined Results)"]
    end
    
    subgraph "Results"
        D --> H["Up to 120 results"]
        E --> I["Up to 120 results"]
        F --> J["Up to 120 results"]
        G --> K["Combined results from all queries"]
    end
```

Sources: [README.md:128-132](), [README.md:145-155]()

### 2.3 Google Maps Links

Instead of text queries, you can directly use Google Maps links to extract data from specific searches or pages.

### 2.4 Country-Level Queries

For comprehensive data collection, you can configure the tool to search for a specific type of business across all cities in a selected country.

Sources: [README.md:132-135]()

## 3. Using Search Queries in the Application

### 3.1 Inputting Search Queries

Search queries are entered on the Home Page ('/') of the application in the designated query input area:

1. Navigate to the Home Page
2. Enter your search query or queries in the search queries text area
3. Each query should be on a separate line for multiple queries
4. Click the "Run" button to start the extraction process

Sources: [README.md:101-108]()

### 3.2 Examples of Effective Search Queries

For optimal results, format your queries to be specific and targeted:

| Query Type | Example | Description |
|------------|---------|-------------|
| Business + Location | "Web Developers in Bangalore" | Searches for web development businesses in Bangalore |
| Service + Location | "Yoga Classes in New York" | Searches for yoga studios in New York |
| Product + Location | "Italian Restaurants in Chicago" | Searches for Italian restaurants in Chicago |
| Business Category | "Libraries in San Francisco" | Searches for libraries in San Francisco |

Sources: [README.md:228-240]()

## 4. Search Query Processing Flow

When you submit search queries, the system processes them through a defined workflow:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Home Page" as HP
    participant "Task Manager" as TM
    participant "Scraping Engine" as SE
    participant "Google Maps" as GM
    participant "Data Storage" as DS
    participant "Output Page" as OP
    
    U->>HP: Enter search queries
    U->>HP: Click "Run" button
    HP->>TM: Create scraping tasks
    
    loop For each query
        TM->>SE: Initiate scraping task
        SE->>GM: Search query on Google Maps
        GM->>SE: Return raw data (up to 120 results)
        SE->>DS: Process and store data
    end
    
    TM->>OP: Update task status
    OP->>U: Display task completion status
    U->>OP: View results
```

Sources: [README.md:142-156]()

## 5. Limitations and Best Practices

### 5.1 Result Limitations

Google Maps provides a maximum of 120 results per search query. If you need more data, you should:

- Use multiple search queries with different parameters
- Utilize country-level scraping for comprehensive data collection
- Break down broad queries into more specific ones

### 5.2 Version Limitations

The free version of the Google Maps Scraper allows only 20 searches per month, while the Pro version provides unlimited searches.

Sources: [README.md:189-203]()

### 5.3 Best Practices for Search Queries

To optimize your search queries:

1. Be specific with location information
2. Include relevant business types or categories
3. Use geographic qualifiers for better targeting
4. For businesses with physical locations, include city or neighborhood names
5. For multiple related searches, use consistent formatting to facilitate data analysis

## 6. Viewing and Managing Search Query Results

After running your search queries, you can view and manage the results through the application:

1. Navigate to the Output Page ('/output') to see all tasks
2. Click on a specific task to view its detailed results
3. Use sorting and filtering options to organize the data
4. Export the results in CSV, JSON, or Excel format

Sources: [README.md:157-187]()

## 7. Advanced Search Query Use Cases

The Google Maps Scraper's search queries can be leveraged for various purposes:

1. **Finding Potential Customers**: Search for businesses in your target market
2. **Recruitment Research**: Search for training centers to find qualified candidates
3. **Service Provider Discovery**: Find top-rated service providers in specific areas
4. **Market Research**: Identify competitors or potential partners in specific regions

Sources: [README.md:224-241]()

By effectively using search queries, you can extract valuable business data that would otherwise be time-consuming to collect manually. The Google Maps Scraper's search functionality simplifies this process, providing structured data that can be easily analyzed and utilized for various business purposes.

---

# Page: Country-Level Scraping

# Country-Level Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



Country-Level Scraping is a Pro feature of the Google Maps Extractor that allows you to comprehensively collect business data across all major cities within a specific country. Rather than manually entering search queries for individual cities, this feature automatically generates optimized queries for cities throughout the selected country, significantly enhancing your data collection capabilities.

For information about scraping specific search queries or Google Maps links, see [Search Queries](#3.1). For extracting reviews from specific businesses, see [Reviews Scraping](#3.3).

## 1. Overview and Purpose

Country-Level Scraping enables you to:

- Extract business data across an entire country in a single operation
- Automatically target all major cities within the selected country
- Collect comprehensive datasets for market research, lead generation, and competitor analysis
- Save time by eliminating the need to manually create queries for each city

This feature is particularly valuable for businesses expanding into new geographic markets, researchers analyzing industry trends across regions, and sales teams building comprehensive prospect databases.

Sources: [README.md:134-136]()

## 2. How Country-Level Scraping Works

Country-Level Scraping functions by combining your business type query with a database of major cities in the selected country, then executing these combined queries sequentially.

```mermaid
flowchart TD
    subgraph "Country-Level Scraping Process"
        A["User Input"] --> B["Business Type\n(e.g., 'Web Developers')"]
        A --> C["Country Selection\n(e.g., 'India')"]
        
        B --> D["Query Generation"]
        C --> D
        
        D --> |"Generates City-Specific Queries"| E["Combined Queries\n(e.g., 'Web Developers in Mumbai',\n'Web Developers in Delhi', etc.)"]
        
        E --> F["Execution Engine"]
        F --> G["Sequential Scraping"]
        
        G --> H["Results Aggregation"]
        
        H --> I["Combined Dataset"]
    end

    subgraph "Pro Feature"
        J["Available only in\nPro Version"]
        J --> A
    end
```

When you initiate Country-Level Scraping, the system:

1. Takes your business type query (e.g., "Web Developers")
2. Combines it with each major city in the selected country (e.g., "Web Developers in Mumbai", "Web Developers in Delhi", etc.)
3. Executes these queries sequentially
4. Aggregates the results into a comprehensive dataset

The system intelligently handles rate limiting and search optimizations to ensure maximum data collection while maintaining stability.

Sources: [README.md:134-136](), [README.md:196-202]()

## 3. Setting Up Country-Level Scraping

Country-Level Scraping is available exclusively in the Pro version of the Google Maps Extractor. To use this feature:

1. Ensure you have the Pro version activated
2. Navigate to the Home Page ('/')
3. Locate the "Country-Level Scraping" section

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Home Page" as HP
    participant "Country Selection" as CS
    participant "Task Creation" as TC
    participant "Scraping Engine" as SE
    participant "Output Page" as OP

    U->>HP: Navigate to Home Page
    U->>HP: Locate Country-Level Scraping section
    U->>CS: Select target country
    U->>CS: Enter business type query
    U->>TC: Click "Run" button
    TC->>SE: Generate city-specific queries
    SE->>SE: Execute queries sequentially
    SE->>OP: Display task status and progress
    OP->>U: Show aggregated results
```

### 3.1. Configuration Options

In the Country-Level Scraping section, you'll need to configure:

1. **Business Type**: Enter the type of business you want to search for (e.g., "Web Developers", "Yoga Studios", "Coffee Shops")
2. **Country**: Select the target country from the dropdown menu
3. **Additional Options**: Configure any additional scraping parameters as needed

### 3.2. Example Setup

| Field | Example Value | Description |
|-------|---------------|-------------|
| Business Type | "Web Developers" | The type of business you're searching for |
| Country | "India" | The country where you want to search |

Sources: [README.md:134-136]()

## 4. Managing Country-Level Scraping Tasks

Country-Level Scraping tasks can be more resource-intensive and time-consuming than standard search queries due to the larger volume of data being collected.

### 4.1. Task Monitoring

After initiating a Country-Level Scraping task:

1. Navigate to the Output Page ('/output')
2. Monitor the task's status (pending, in progress, or completed)
3. View the progress as the system processes each city-specific query

### 4.2. Task Management

For long-running Country-Level Scraping tasks:

- **Aborting**: If needed, you can abort a task using the "Abort" button on the Output Page
- **Deleting**: Completed tasks can be deleted to manage your task list
- **All Task View**: Use the "All Task" view to see combined results from multiple queries

### 4.3. Results Management

When a Country-Level Scraping task completes:

1. Navigate to the Results Page ('/output/[task_id]')
2. View, sort, and filter the comprehensive dataset
3. Export the data in your preferred format (CSV, JSON, Excel)

Sources: [README.md:142-156](), [README.md:157-186]()

## 5. Best Practices and Recommendations

To optimize your Country-Level Scraping experience:

### 5.1. System Requirements

- Ensure your computer doesn't go into sleep mode during scraping
- Maintain a stable internet connection throughout the process
- Have sufficient disk space for potentially large datasets

### 5.2. Query Optimization

- Use specific business types rather than broad categories
- Consider breaking large countries into smaller regional searches if needed
- For specialized industries, include industry-specific keywords

### 5.3. Data Management

- Export results regularly to prevent data loss
- Use filters to narrow down results after scraping
- Sort by "Best Potential Customers" to prioritize high-value leads

Sources: [README.md:351-365](), [README.md:157-186]()

## 6. Limitations and Considerations

When using Country-Level Scraping, be aware of these limitations:

- **Time Requirements**: Country-Level Scraping may take longer than standard queries due to the volume of data
- **Result Consistency**: Google Maps may provide varying numbers of results for different cities
- **Pro Version Requirement**: This feature is only available in the Pro version

### 6.1. Pro Version Activation

Country-Level Scraping requires the Pro version, which can be obtained through a one-time payment of $28. The Pro version provides:

- Unlimited searches for a lifetime
- Access to all advanced features like Country-Level Scraping and Reviews Scraping
- 40+ data points for each business listing

Sources: [README.md:196-202](), [README.md:246-252]()

## 7. Technical Implementation

The Country-Level Scraping feature integrates with the core Scraping Engine to manage the generation and execution of city-specific queries.

```mermaid
graph TD
    subgraph "Country-Level Scraping Technical Flow"
        A["User Interface"] -->|"Inputs"| B["Query Generator"]
        B -->|"City-Business Combinations"| C["Task Queue"]
        C -->|"Sequential Tasks"| D["Scraping Engine"]
        D -->|"Raw Data"| E["Data Processor"]
        E -->|"Structured Data"| F["Results Storage"]
        F -->|"Display"| G["Results Interface"]
    end

    subgraph "Integration Points"
        H["Home Page Component"]-->A
        D-->|"Uses"| I["Core Scraping Capabilities"]
        F-->|"Uses"| J["Common Data Storage"]
        G-->|"Uses"| K["Results Page Component"]
    end
```

The Country-Level Scraping feature leverages the same core components as the standard search functionality but adds an additional layer for query generation and result aggregation specific to country-wide searches.

Sources: [README.md:134-136](), [README.md:196-202]()

---

# Page: Reviews Scraping

# Reviews Scraping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Reviews Scraping feature allows users to extract customer reviews for specific businesses from Google Maps. This document explains how to use the reviews scraping functionality, the data it collects, and its limitations. For information about general scraping of business listings, see [Search Queries](#3.1).

## Purpose and Scope

Reviews are a critical part of business intelligence, providing insights into customer experiences, satisfaction levels, and areas for improvement. The Reviews Scraping feature enables you to extract reviews from Google Maps place listings to:

- Analyze sentiment and identify patterns in customer feedback
- Research competitors' strengths and weaknesses
- Identify potential issues or opportunities in your market
- Gather social proof for marketing materials

This feature is available exclusively in the Pro Version of the Google Maps Extractor.

Sources: [README.md:137-140]()

## How to Use Reviews Scraping

The Reviews Scraping feature is accessed through the Home Page of the application.

```mermaid
graph TD
    A["Home Page '/'"] --> B["Reviews Scraping Section"]
    B --> C["Enter Google Maps Place Links"]
    C --> D["Click Run Button"]
    D --> E["Output Page '/output'"]
    E --> F["Results Page '/output/task_id'"]
    F --> G["View/Export Review Data"]
```

### Step-by-Step Instructions

1. On the Home Page, locate the "Reviews Scraping" section
2. Enter the Google Maps place links for the businesses whose reviews you want to extract
3. Click the "Run" button to start the scraping task
4. Navigate to the Output Page to monitor the task status
5. Once completed, view the results on the Results Page
6. Export the review data in your preferred format (CSV, JSON, or Excel)

Sources: [README.md:137-140]()

## Data Collection and Limitations

```mermaid
graph TD
    A["Google Maps Place Link"] --> B["Reviews Scraping Task"]
    B --> C["Browser Automation"]
    C --> D["Access Google Maps"]
    D --> E["Navigate to Place Page"]
    E --> F["Access Reviews Section"]
    F --> G["Extract Review Data"]
    G --> H["Process & Store Reviews"]
    H --> I["Present in UI"]
    
    subgraph "Technical Limitations"
        L1["Google Maps API Restrictions"]
        L2["Dynamic Content Loading"]
        L3["Rate Limiting"]
    end
    
    F --> L2
    G --> L1
    G --> L3
```

### Data Collected

When scraping reviews, the system extracts the following information:

- Reviewer name and profile information
- Rating value (typically 1-5 stars)
- Review text content
- Review date/timestamp
- Any images attached to the review
- Owner replies (if available)

### Guaranteed Results and Limitations

The Google Maps Extractor guarantees at least **240 reviews per place**. However, due to technical limitations, the complete set of reviews may not always be available. These limitations include:

- Google Maps' dynamic content loading
- Anti-scraping measures implemented by Google
- Potential rate limiting on excessive requests
- UI changes on Google Maps that may affect extraction

Sources: [README.md:1-1](), [README.md:140-140]()

## Integration with Other Features

The Reviews Scraping functionality integrates with other features of the Google Maps Extractor to provide a comprehensive business intelligence solution.

```mermaid
graph TD
    A["Google Maps Extractor"] --> B["Place Data Scraping"]
    A --> C["Reviews Scraping"]
    A --> D["Country-Level Scraping"]
    A --> E["Website Contact Extraction"]
    
    B --> F["Business Information"]
    C --> G["Customer Feedback"]
    D --> H["Market Coverage"]
    E --> I["Contact Details"]
    
    F --> J["Combined Business Intelligence"]
    G --> J
    H --> J
    I --> J
```

### Task Management

Like other scraping tasks in the system, Reviews Scraping tasks can be:

- Monitored on the Output Page
- Aborted if necessary
- Deleted when no longer needed
- Combined with other tasks for comprehensive analysis

### Data Export

Review data can be exported in multiple formats:

- CSV: For spreadsheet analysis
- JSON: For programmatic processing
- Excel: For advanced filtering and analysis

Sources: [README.md:159-186]()

## Pro Version Requirement

The Reviews Scraping feature is exclusively available in the Pro Version of the Google Maps Extractor. Upgrading to Pro provides unlimited access to this functionality along with other enhanced features.

Sources: [README.md:195-204]()

## Troubleshooting

If you encounter issues with the Reviews Scraping functionality:

1. Ensure you have a stable internet connection
2. Disable auto sleep mode on your computer
3. Verify you're using the latest version of the application
4. Check that you've entered valid Google Maps place links

For persistent issues, contact support via WhatsApp or email as specified in the application.

Sources: [README.md:1-1](), [README.md:350-364]()

---

# Page: Task Management

# Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the task management system in the Google Maps Scraper, explaining how scraping tasks are created, monitored, and controlled through the application interface. Task management is a critical component that allows users to run multiple scraping operations, track their progress, and manage their results efficiently. For information about exporting task results, see [Data Export Options](#3.5).

## 1. Task Management Overview

The task management system handles the lifecycle of scraping operations from creation to completion. Each search query or set of queries becomes a task that runs independently, allowing users to monitor progress and manage resources effectively.

```mermaid
graph TD
    A["User Input"]
    B["Task Creation"]
    C["Task Queue"]
    D["Task Execution"]
    E["Task Results"]
    F["Task Management"]

    A -->|"Submits queries"| B
    B -->|"Creates task"| C
    C -->|"Schedules"| D
    D -->|"Generates"| E
    F -->|"Controls"| C
    F -->|"Controls"| D
    F -->|"Views"| E

    classDef default stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F default;
```

Sources: README.md:142-155

## 2. Task Lifecycle

Tasks in the Google Maps Scraper follow a defined lifecycle from creation to completion or termination. Understanding this lifecycle helps users better manage their scraping operations.

```mermaid
stateDiagram-v2
    [*] --> Pending: Task Creation
    Pending --> InProgress: Task Scheduler
    InProgress --> Completed: Successful Execution
    InProgress --> Failed: Error Encountered
    InProgress --> Aborted: User Aborts
    Completed --> [*]
    Failed --> [*]
    Aborted --> [*]

    note right of Pending: Task is queued and waiting to be processed
    note right of InProgress: Task is actively scraping data
    note right of Completed: Task finished successfully with results
    note right of Failed: Task encountered an error during execution
    note right of Aborted: Task was manually stopped by user
```

Sources: README.md:147-148

## 3. Task Management Interface

The primary interface for task management is the Output Page ('/output'). This page displays all tasks with their current status and allows users to perform various operations on them.

```mermaid
graph TD
    A["Output Page<br>('/output')"]
    B["Task List"]
    C["Task Status Indicators"]
    D["Task Operations"]
    E["All Task View"]
    
    A -->|"Contains"| B
    B -->|"Shows"| C
    B -->|"Provides"| D
    A -->|"Includes"| E
    
    subgraph "Task Statuses"
        C1["Pending"]
        C2["In Progress"]
        C3["Completed"]
    end
    
    C --> C1
    C --> C2
    C --> C3
    
    subgraph "Operation Types"
        D1["Abort Task"]
        D2["Delete Task"]
        D3["View Results"]
    end
    
    D --> D1
    D --> D2
    D --> D3

    classDef default stroke:#333,stroke-width:1px;
    class A,B,C,D,E,C1,C2,C3,D1,D2,D3 default;
```

Sources: README.md:143-148

## 4. Task Types

The Google Maps Scraper creates different types of tasks based on the input provided by the user.

### 4.1 Individual Query Tasks

Each search query (e.g., "Web Developers in Bangalore") creates a separate task that focuses on extracting data specific to that query.

### 4.2 "All Task" Aggregation

When multiple queries are run together, an "All Task" is automatically created to combine results from all related queries.

```mermaid
graph TD
    A["Search Queries Input"]
    B["Query 1<br>Web Developers in Bangalore"]
    C["Query 2<br>Web Developers in Mumbai"]
    D["Task 1<br>Bangalore Results"]
    E["Task 2<br>Mumbai Results"]
    F["All Task<br>Combined Results"]
    
    A -->|"Contains"| B
    A -->|"Contains"| C
    B -->|"Creates"| D
    C -->|"Creates"| E
    D -->|"Contributes to"| F
    E -->|"Contributes to"| F

    classDef default stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F default;
```

Sources: README.md:150-155

### 4.3 Specialized Task Types

The system supports several specialized task types based on different input methods:

| Task Type | Input Source | Description |
|-----------|--------------|-------------|
| Query-based | Text search queries | Tasks created from standard text search queries |
| Link-based | Google Maps links | Tasks created from direct Google Maps links |
| Country-level | Country + business type | Tasks that scrape across multiple cities in a country |
| Reviews | Place links | Tasks specifically for extracting reviews from places |

Sources: README.md:126-140

## 5. Task Operations

Users can perform several operations on tasks from the Output Page interface:

### 5.1 Viewing Task Status

Tasks display their current status (pending, in progress, or completed) to help users track progress.

### 5.2 Aborting Tasks

Active tasks can be aborted to stop the scraping process immediately. This is useful when a task is taking too long or is no longer needed.

### 5.3 Deleting Tasks

Completed or aborted tasks can be deleted to clean up the task list. This removes the task and its associated data from the system.

```mermaid
sequenceDiagram
    actor User
    participant OutputPage as "Output Page"
    participant TaskManager as "Task Manager"
    participant ScrapingEngine as "Scraping Engine"
    participant DataStorage as "Data Storage"
    
    User->>OutputPage: View task list
    OutputPage->>TaskManager: Request task status
    TaskManager->>OutputPage: Return task status
    
    alt Abort Task
        User->>OutputPage: Click "Abort" on task
        OutputPage->>TaskManager: Send abort request
        TaskManager->>ScrapingEngine: Stop scraping operation
        ScrapingEngine->>TaskManager: Confirm operation stopped
        TaskManager->>OutputPage: Update task status to "Aborted"
    else Delete Task
        User->>OutputPage: Click "Delete" on task
        OutputPage->>TaskManager: Send delete request
        TaskManager->>DataStorage: Remove task data
        DataStorage->>TaskManager: Confirm data removed
        TaskManager->>OutputPage: Remove task from list
    else View Results
        User->>OutputPage: Click on task
        OutputPage->>DataStorage: Request task results
        DataStorage->>OutputPage: Return results data
        OutputPage->>User: Display Results Page
    end
```

Sources: README.md:147-149

## 6. Viewing Task Results

Clicking on a task in the Output Page navigates to the Results Page ('/output/{task_id}'), where users can view, sort, filter, and export the data collected by the task.

### 6.1 Results Page Features

The Results Page provides several features for working with task data:

| Feature | Description |
|---------|-------------|
| Data Table | Displays the scraped data in a tabular format |
| Sorting | Sort data by various criteria, including reviews, website, and ad spending |
| Filtering | Filter results to find specific businesses matching certain criteria |
| Exporting | Export data in various formats (CSV, JSON, Excel) |

Sources: README.md:157-186

## 7. Technical Implementation

The task management system is implemented through several interconnected components that handle different aspects of the task lifecycle.

```mermaid
graph TD
    A["User Interface<br>Frontend Components"]
    B["Task Manager<br>Backend Service"]
    C["Scraping Engine"]
    D["Data Storage"]
    
    A -->|"Task creation requests"| B
    A -->|"Task control commands"| B
    B -->|"Task scheduling"| C
    B -->|"Task status updates"| A
    C -->|"Scraping results"| D
    D -->|"Stored data"| A
    B -->|"Task metadata"| D

    classDef default stroke:#333,stroke-width:1px;
    class A,B,C,D default;
```

Sources: README.md:142-155

### 7.1 Task Queue Management

The system maintains a task queue to manage multiple scraping operations efficiently, prioritizing tasks and ensuring system resources are used effectively.

### 7.2 Task Status Tracking

Task statuses are continuously monitored and updated throughout the lifecycle to provide users with real-time feedback on their scraping operations.

### 7.3 All Task Aggregation

The "All Task" feature aggregates results from multiple related tasks, providing a unified view of data collected across different search queries. This allows users to see combined results without manually merging data from individual tasks.

## 8. Best Practices for Task Management

To maximize the effectiveness of the Google Maps Scraper, consider these best practices for task management:

1. **Monitor active tasks** to ensure they're progressing as expected
2. **Abort unnecessary tasks** to free up system resources
3. **Delete completed tasks** that are no longer needed to keep the interface clean
4. **Use the "All Task" view** for comprehensive analysis of multiple queries
5. **Disable auto sleep mode** on your computer to prevent tasks from failing during long-running operations
6. **Maintain a stable internet connection** as connection changes can cause tasks to fail

Sources: README.md:349-365

## 9. Limitations and Considerations

When working with tasks in the Google Maps Scraper, be aware of these limitations:

1. The free version is limited to 20 searches per month
2. Each search query can return a maximum of 120 results
3. Tasks may fail if the computer goes to sleep or the internet connection is disrupted
4. For reviews scraping, you are guaranteed at least 240 reviews per place, but technical limitations may prevent retrieval of all reviews

Sources: README.md:1, README.md:189-192, README.md:350-365

---

# Page: Data Export Options

# Data Export Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the data export capabilities of the Google Maps Scraper, enabling users to download and use extracted data in various formats. For information about viewing and filtering data before export, see [Results Page](#2.3).

## Overview of Export Functionality

The Google Maps Scraper provides flexible options for exporting scraped data from Google Maps. After completing a scraping task, users can export the results in multiple formats to facilitate downstream analysis, integration with other systems, or direct use in business processes.

```mermaid
flowchart TD
    subgraph "Data Export Process"
        ScrapedData["Scraped Google Maps Data"] --> |"User selects export"| ExportButton["Export Button"]
        ExportButton --> FormatSelection["Format Selection"]
        FormatSelection --> |"User configures"| ExportConfig["Export Configuration"]
        ExportConfig --> GenerateFile["Generate File"]
        GenerateFile --> Download["Download to User's Device"]
    end
    
    subgraph "Export Configuration Options"
        ExportConfig --> CharacterOption["Character Handling Option"]
        CharacterOption --> |"Checked"| EnglishConversion["Convert to English"]
        CharacterOption --> |"Unchecked"| PreserveOriginal["Preserve Original Characters"]
    end
```

Sources: README.md:183-186, README.md:414-424

## Supported Export Formats

The Google Maps Scraper supports three standard export formats, each serving different use cases:

| Format | File Extension | Best For | Notes |
|--------|---------------|----------|-------|
| CSV | .csv | Data analysis, spreadsheet applications | Most compatible format, easily imported into most tools |
| JSON | .json | Developers, data integration, API feeds | Preserves data structure, ideal for programmatic processing |
| Excel | .xlsx | Business users, detailed analysis | Direct use in Microsoft Excel without conversion |

```mermaid
flowchart LR
    subgraph "Export Format Selection"
        Results["Scraping Results"] --> ExportOptions["Export Button"]
        ExportOptions --> CSV["CSV Format"]
        ExportOptions --> JSON["JSON Format"]
        ExportOptions --> Excel["Excel Format"]
    end
    
    subgraph "Format Use Cases"
        CSV --> |"Used for"| CSVUse["Spreadsheet Analysis\nData Science Tools"]
        JSON --> |"Used for"| JSONUse["API Integration\nProgrammatic Processing"]
        Excel --> |"Used for"| ExcelUse["Business Analysis\nReporting"]
    end
```

Sources: README.md:183-186

## How to Export Data

### Using the Export Button

After completing a scraping task and viewing the results on the Results Page, follow these steps to export your data:

1. Locate the Export button in the Results Page interface
2. Click the Export button to open the export options dropdown
3. Select your desired export format (CSV, JSON, or Excel)
4. Configure any export options if presented
5. Wait for the file to be generated
6. The file will download automatically to your device's default download location

The export functionality is accessible from the Results Page (`/output/1`) interface, where you can view, sort, and filter your scraped data before exporting.

Sources: README.md:158-160, README.md:183-186

## Export Configuration Options

### Character Handling

When working with international data, the Google Maps Scraper provides options for handling non-English characters during export:

| Option | Description | Example | Best For |
|--------|-------------|---------|----------|
| Convert to English (checked) | Converts non-English characters to English equivalents | "しんちゃん" → "Shinchan" | Excel compatibility |
| Preserve Original (unchecked) | Keeps original characters without conversion | "しんちゃん" → "しんちゃん" | Maintaining original data |

This option is particularly important when scraping data from non-English speaking regions to ensure proper data representation and analysis.

```mermaid
flowchart TD
    subgraph "Character Handling Process"
        Export["Export Process"] --> CharacterOption["Character Handling Checkbox"]
        CharacterOption --> |"Checked (default)"| Convert["Convert to English"]
        CharacterOption --> |"Unchecked"| Preserve["Preserve Original Characters"]
        
        Convert --> ExcelCompatible["Excel-Compatible Output"]
        Preserve --> OriginalData["Original Character Data"]
        
        OriginalData --> |"If Excel rendering issues"| Alternative["Alternative: Use Google Sheets"]
    end
```

Sources: README.md:414-424

### Viewing Non-English Characters

If you choose to preserve original non-English characters and experience rendering issues in Excel:

1. Upload the exported file to Google Sheets
2. Google Sheets typically renders non-English characters correctly without additional configuration

This approach provides a workaround for Excel's limitations with certain character sets while still maintaining the original data integrity.

Sources: README.md:421-424

## Export Data Structure

When exporting data from the Google Maps Scraper, the exported files contain comprehensive business information with 40+ data points for each location. Each export format (CSV, JSON, Excel) maintains the same data fields but in different structural formats appropriate to the file type.

```mermaid
flowchart TD
    subgraph "Exported Data Fields Structure"
        Root["Google Maps Place Data"]
        Root --> BasicInfo["Basic Information"]
        Root --> ContactInfo["Contact Information"]
        Root --> LocationInfo["Location Information"]
        Root --> EngagementInfo["Engagement Metrics"]
        Root --> AdditionalInfo["Additional Information"]
        
        BasicInfo --> Name["Name"]
        BasicInfo --> Category["Category/Categories"]
        BasicInfo --> Description["Description"]
        
        ContactInfo --> Website["Website"]
        ContactInfo --> Phone["Phone Number"]
        
        LocationInfo --> Address["Address"]
        LocationInfo --> City["City"]
        LocationInfo --> State["State/Region"]
        LocationInfo --> Country["Country"]
        LocationInfo --> Latitude["Latitude"]
        LocationInfo --> Longitude["Longitude"]
        
        EngagementInfo --> Rating["Rating"]
        EngagementInfo --> Reviews["Review Count"]
        EngagementInfo --> Photos["Photo Count"]
        
        AdditionalInfo --> Hours["Operating Hours"]
        AdditionalInfo --> PriceLevel["Price Level"]
        AdditionalInfo --> IsSpendingOnAds["Is Spending on Ads"]
    end
```

Sources: README.md:198

## Integration with Task Management

The export functionality is integrated with the Task Management system, allowing you to export results from:

1. Individual tasks (like "Web Developers in Bangalore")
2. Combined tasks (the "All Task" view that aggregates results from multiple queries)

This integration enables flexible data organization and export strategies based on your specific needs.

```mermaid
flowchart LR
    subgraph "Task-Based Export"
        Tasks["Scraping Tasks"] --> SingleTask["Individual Task\n(e.g., 'Web Developers in Bangalore')"]
        Tasks --> AllTask["All Task\n(Combined Results)"]
        
        SingleTask --> SingleExport["Export Single Task Data"]
        AllTask --> CombinedExport["Export Combined Data"]
        
        SingleExport --> FormatSelection1["Select Format\n(CSV/JSON/Excel)"]
        CombinedExport --> FormatSelection2["Select Format\n(CSV/JSON/Excel)"]
    end
```

Sources: README.md:144-155

## Best Practices for Using Exported Data

To maximize the value of your exported data:

1. **Pre-Export Organization**: 
   - Sort data using the default "Best Potential Customers" option or other sorting criteria before exporting to maintain the same order in your exported file
   - Apply relevant filters to focus on the most valuable data subsets

2. **Format Selection**:
   - Use CSV for general-purpose data analysis and compatibility
   - Choose JSON when integrating with custom applications or developer workflows
   - Select Excel for direct business use and reporting

3. **Character Handling**:
   - Leave the English conversion checked if working primarily with Excel
   - Uncheck the conversion if original character preservation is important
   - Use Google Sheets for better handling of non-English characters

4. **Post-Export Enhancement**:
   - Consider using the Website Contact Extractor addon to enrich exported data with additional contact information
   - Combine data from multiple exports to create comprehensive datasets

Sources: README.md:162-176, README.md:414-424

## Export Feature Limitations

- The export functionality includes all data fields available in the currently displayed results
- Export files reflect the currently applied sorts and filters at the time of export
- Character conversion may affect the searchability of the exported data using original language terms
- Very large datasets may take longer to export, particularly in Excel format

Sources: README.md:414-424

---

# Page: Pro Version

# Pro Version

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed information about the Pro Version of the Google Maps Scraper, including its features, activation process, and technical implementation. For information about basic functionality available in all versions, see [Overview](#1).

## Purpose and Scope

The Pro Version extends the capabilities of the free version, offering unlimited searches, country-level scraping, and reviews extraction. This page documents how the Pro Version differs from the free version, the activation process, and the technical details of the Pro-specific features.

Sources: [README.md:196-203]()

## Pro Version vs Free Version Comparison

### Feature Comparison

The following table highlights the key differences between the Free and Pro versions:

| Feature | Free Version | Pro Version |
|---------|-------------|-------------|
| Search Limit | 20 searches per month | Unlimited (lifetime) |
| Country-Level Scraping | ❌ | ✅ |
| Reviews Scraping | ❌ | ✅ |
| Data Points | Basic | 40+ comprehensive data points |
| Updates | Limited | Lifetime updates |
| Support | Basic | Priority WhatsApp support |

### Architecture Differences

The diagram below illustrates the architectural differences between the Free and Pro versions:

```mermaid
graph TD
    subgraph "User Interface Components"
        HomePage["Home Page ('/')"]
        OutputPage["Output Page ('/output')"]
        ResultsPage["Results Page ('/output/:id')"]
    end
    
    HomePage --> |"Creates Tasks"| TaskManager["Task Manager"]
    
    subgraph "Task Management System"
        TaskManager --> |"Limited in Free"| FreeTaskHandler["Free Task Handler (20/month)"]
        TaskManager --> |"Unlimited in Pro"| ProTaskHandler["Pro Task Handler (Unlimited)"]
        
        FreeTaskHandler --> |"Creates"| FreeTask["Basic Task"]
        ProTaskHandler --> |"Creates"| ProTask["Enhanced Task"]
        
        ProTask --> |"Enables"| CountryScraping["Country-Level Scraping"]
        ProTask --> |"Enables"| ReviewsScraping["Reviews Scraping"]
    end
    
    subgraph "Data Processing"
        FreeTask --> |"Processes"| BasicData["Basic Data Fields"]
        ProTask --> |"Processes"| EnhancedData["40+ Data Fields"]
        
        BasicData --> ResultsDisplay["Results Display"]
        EnhancedData --> ResultsDisplay
    end
    
    ResultsDisplay --> ResultsPage
```

Sources: [README.md:116-122](), [README.md:134-140](), [README.md:196-201]()

## Pro Features

### Unlimited Searches

The Pro Version removes the 20 searches per month restriction of the free version, allowing users to perform unlimited searches for a lifetime. This is particularly valuable for businesses that need to collect large amounts of data or conduct regular market research.

Sources: [README.md:196-197]()

### Country-Level Scraping

One of the key Pro features is the ability to perform country-level scraping, which allows extracting business data for specific business types across all cities in a country.

```mermaid
graph TD
    HomePage["Home Page ('/')"] --> |"Enables"| CountrySection["Country-Level Scraping Section"]
    CountrySection --> |"Input"| BusinessType["Business Type"]
    CountrySection --> |"Select"| Country["Target Country"]
    CountrySection --> |"Creates"| CountryTask["Country-Level Task"]
    
    CountryTask --> |"Generates"| CityQueries["City-Specific Queries"]
    CityQueries --> |"Processes"| ScrapeEngine["Scraping Engine"]
    ScrapeEngine --> |"Extracts"| BusinessData["Business Data"]
    BusinessData --> |"Stores in"| Results["Results Database"]
    
    Results --> |"Displays in"| ResultsPage["Results Page ('/output/:id')"]
```

To access country-level scraping:
1. Navigate to the Home Page
2. Locate the "Scrape data across all cities in a country" section 
3. Enter the business type
4. Select the target country
5. Click the Run button

Sources: [README.md:134-136]()

### Reviews Scraping

The Pro Version enables the extraction of customer reviews from Google Maps listings. This feature is crucial for sentiment analysis and understanding customer experiences.

```mermaid
graph TD
    HomePage["Home Page ('/')"] --> |"Enables"| ReviewsSection["Reviews Scraping Section"]
    ReviewsSection --> |"Creates"| ReviewsTask["Reviews Extraction Task"]
    
    ReviewsTask --> |"For each business"| ReviewsExtractor["Reviews Extractor"]
    ReviewsExtractor --> |"Navigates to"| BusinessPage["Business Page"]
    BusinessPage --> |"Extracts"| ReviewsData["Reviews Data (min. 240 per place)"]
    
    ReviewsData --> |"Processes"| DataProcessor["Reviews Data Processor"]
    DataProcessor --> |"Stores in"| Results["Results Database"]
    
    Results --> |"Displays in"| ResultsPage["Results Page ('/output/:id')"]
```

To access reviews scraping:
1. Navigate to the Home Page
2. Locate the "Scrape Reviews" section
3. Configure the reviews extraction parameters
4. Click the Run button

Users are guaranteed to receive at least 240 reviews per place, although in some cases, due to technical limitations, the complete set of reviews may not be available.

Sources: [README.md:137-140]()

### Enhanced Data Fields

The Pro Version extracts 40+ data points for each business listing, providing comprehensive information for better decision-making and analysis. For a complete list of available fields, refer to the [fields.md](https://github.com/omkarcloud/google-maps-scraper/blob/master/fields.md) file mentioned in the README.

Sources: [README.md:198]()

## Activation Process

Upgrading to the Pro Version requires a one-time payment of $28. The following diagram illustrates the activation process:

```mermaid
sequenceDiagram
    participant User
    participant GitHub as "GitHub Sponsorship"
    participant Activation as "Activation Handler"
    participant License as "License Manager"
    
    User->>GitHub: Visit GitHub Sponsorship Page
    User->>GitHub: Select Google Maps Extractor Pro ($28)
    User->>GitHub: Complete one-time payment
    GitHub->>User: Provide activation link
    User->>Activation: Visit activation link
    Activation->>License: Verify payment and register license
    License->>User: Activate Pro features
    License->>User: Confirmation of activation
```

### Step-by-Step Upgrade Process

1. Visit the GitHub Sponsorship Page at https://github.com/sponsors/omkarcloud?frequency=one-time
2. Select the Google Maps Extractor Pro option ($28)
3. Complete the one-time payment
4. After payment, you'll see an activation link
5. Click the link to activate the Pro Version for lifetime use
6. The system will verify your payment and enable all Pro features automatically

Sources: [README.md:244-253]()

## Technical Implementation

The Pro Version functionality is implemented through a license verification system that unlocks additional features in the application:

```mermaid
graph TD
    User["User"] -->|"Purchases"| License["Pro License"]
    License -->|"Activates"| FeatureFlags["Feature Flags"]
    
    FeatureFlags -->|"Enables"| UnlimitedSearches["Unlimited Searches"]
    FeatureFlags -->|"Enables"| CountryLevel["Country-Level Scraping"]
    FeatureFlags -->|"Enables"| ReviewsScraping["Reviews Scraping"]
    
    subgraph "Application Code"
        TaskManager["Task Manager"] -->|"Checks"| LicenseVerifier["License Verifier"]
        LicenseVerifier -->|"If Pro"| ProTaskHandler["Pro Task Handler"]
        LicenseVerifier -->|"If Free"| FreeTaskHandler["Free Task Handler (Limited)"]
        
        HomePage["Home Page"] -->|"Renders based on"| FeatureFlags
        HomePage -->|"Shows/Hides"| ProFeatures["Pro Feature UI Components"]
    end
```

When a user activates the Pro Version, the system:
1. Updates their license status in the database
2. Enables access to Pro-only features through feature flags
3. Removes usage restrictions in the task handlers
4. Renders additional UI components for Pro features

Sources: [README.md:196-203](), [README.md:244-253]()

## Refund Policy

The Pro Version comes with a risk-free 90-day, no-questions-asked refund guarantee:

```mermaid
graph TD
    Purchase["Purchase Pro Version ($28)"]
    Evaluate["Evaluate for up to 90 days"]
    Decision{"Satisfied?"}
    Keep["Keep Pro Version (lifetime access)"]
    Refund["Request refund"]
    Complete["Full refund processed (within 24 hours)"]
    
    Purchase --> Evaluate
    Evaluate --> Decision
    Decision -->|"Yes"| Keep
    Decision -->|"No"| Refund
    Refund --> Complete
```

### Refund Process

If you need to request a refund:

1. Ensure you have a PayPal account
2. Send an email to `happy.to.help@omkar.cloud` with:
   ```
   Subject: Request Refund
   Content: Please send a refund to my PayPal email: your-paypal-email@example.com
   ```
3. Comment on the refund discussion thread (https://github.com/omkarcloud/google-maps-scraper/discussions/44) stating:
   ```
   I have sent a refund request from my email: your-email@example.com.
   ```
4. Your refund will be processed within 24 hours

Sources: [README.md:266-294]()

## Use Cases for Pro Version

The Pro Version is particularly valuable for:

1. **Business Development & Sales**
   - Find and target potential customers across multiple locations
   - Build comprehensive lead databases with detailed business information

2. **Market Research**
   - Analyze competitors across regions or nationwide
   - Identify market trends by collecting data from multiple cities

3. **Recruitment**
   - Find specialized businesses for talent sourcing
   - Build a database of potential partners for hiring needs

4. **Service Provider Research**
   - Locate top-rated service providers across multiple areas
   - Compare businesses based on reviews and other metrics

Sources: [README.md:223-241]()

## Frequently Asked Questions

**Q: Is this a subscription or a one-time payment?**  
A: The Pro Version is a one-time payment of $28 for lifetime access. There are no recurring charges.

**Q: How many searches can I perform with the Pro Version?**  
A: Unlimited. Unlike the free version's 20 searches per month, the Pro Version allows unlimited searches for a lifetime.

**Q: Do I need to pay again for updates?**  
A: No. The Pro Version includes lifetime updates to the software.

**Q: What happens if I'm not satisfied with the Pro Version?**  
A: You can request a full refund within 90 days of purchase, no questions asked.

**Q: Can I use the Pro Version on multiple computers?**  
A: Yes, you can use it on any computer. The Pro Version is linked to your account, not a specific device.

**Q: Does the Pro Version include Website Contact Extractor?**  
A: No, the Website Contact Extractor is a separate addon that requires a RapidAPI key. However, it works seamlessly with both Free and Pro versions. For more information, see [Website Contact Extractor Addon](#5).

Sources: [README.md:196-203](), [README.md:244-253](), [README.md:264-294](), [README.md:296-348]()

---

# Page: Pro Features

# Pro Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the enhanced capabilities available in the Pro version of the Google Maps Extractor. It details the specific features that distinguish the Pro version from the free version, explaining the additional data collection capabilities, search limits, and specialized scraping options. For information about the activation process after purchase, see [Activation Process](#4.2).

## Free vs Pro Version Comparison

The Google Maps Extractor is available in two versions: Free and Pro. The following table highlights the key differences between these versions:

| Feature | Free Version | Pro Version |
|---------|-------------|-------------|
| Search Queries | Limited to 20 searches per month | Unlimited searches for lifetime |
| Country-Level Scraping | Not available | Available |
| Reviews Scraping | Not available | Available (guaranteed 240+ reviews per place) |
| Core Data Points | Basic data points | 40+ data points extracted in real-time |
| Data Export Options | Available (CSV, JSON, Excel) | Available (CSV, JSON, Excel) |
| Updates | Limited | Lifetime updates included |
| Technical Support | Limited | WhatsApp support included |
| Cost | Free | One-time payment of $28 |

Sources: README.md:196-222

## Pro Features Overview

```mermaid
graph TD
    subgraph "Pro Version Features"
        A["Pro Version"] --> B["Unlimited Searches"]
        A --> C["Country-Level Scraping"]
        A --> D["Reviews Scraping"]
        A --> E["40+ Data Points"]
        A --> F["Lifetime Updates"]
        A --> G["WhatsApp Support"]
    end

    subgraph "Extraction Capabilities"
        B --> B1["No Monthly Limits"]
        B --> B2["Multiple Queries at Once"]
        
        C --> C1["Scrape Data Across All Cities in a Country"]
        C --> C2["Comprehensive Geographic Coverage"]
        
        D --> D1["Minimum 240 Reviews Per Place"]
        D --> D2["Customer Sentiment Analysis"]
        
        E --> E1["Business Contact Details"]
        E --> E2["Operating Hours"]
        E --> E3["Rating and Reviews"]
        E --> E4["Location Data"]
        E --> E5["And 35+ More Data Points"]
    end
```

Sources: README.md:196-201, README.md:134-140

## Feature Details

### 1. Unlimited Searches

In the free version, users are limited to 20 searches per month. The Pro version removes this restriction, allowing unlimited searches for the lifetime of the product with a one-time payment.

This feature is particularly valuable for:
- Business owners needing to perform extensive market research
- Marketing agencies working with multiple clients
- Researchers collecting large datasets
- Sales teams building comprehensive prospect lists

Sources: README.md:196-198

### 2. Country-Level Scraping

The Pro version enables users to scrape data for specific business types across all cities in an entire country. This feature dramatically expands the scope of data collection capabilities.

```mermaid
graph LR
    subgraph "Country-Level Scraping Flow"
        A["User Input"] --> B["Business Type"]
        A --> C["Country Selection"]
        
        B --> D["Scraping Engine"]
        C --> D
        
        D --> E["City Detection"]
        E --> F["Automatic Queries"]
        F --> G["Data Collection"]
        G --> H["Consolidated Results"]
    end
```

To use country-level scraping:
1. Navigate to the Home Page
2. Scroll to the Country-Level Scraping section
3. Enter the business type to search for
4. Select the target country
5. Execute the scraping task

Sources: README.md:134-135

### 3. Reviews Scraping

The Pro version includes the ability to extract customer reviews from Google Maps listings. This feature guarantees at least 240 reviews per place (subject to technical limitations).

Review data provides valuable insights into:
- Customer satisfaction levels
- Common complaints or praise points
- Service quality perception
- Product feedback
- Competitive advantages/disadvantages

```mermaid
graph TD
    subgraph "Reviews Scraping Process"
        A["Place Selection"] --> B["Reviews Extraction"]
        B --> C["Data Processing"]
        C --> D["Results Storage"]
        
        D --> E["Review Text"]
        D --> F["Rating Value"]
        D --> G["Review Date"]
        D --> H["Reviewer Name"]
    end
```

To enable reviews scraping:
1. Navigate to the Home Page
2. Scroll to the Reviews Scraping section
3. Enable the toggle
4. Specify any filtering criteria if needed
5. Execute the scraping task

Sources: README.md:137-140

### 4. Comprehensive Data Points

The Pro version extracts over 40 data points for each business listing, providing a rich dataset for analysis and outreach.

Key data points include:
- Business name and category
- Complete address with coordinates
- Phone number and website
- Operating hours
- Rating and review count
- Price level indicator
- Attributes (e.g., "Dine-in", "Takeout")
- Images and description
- Social media profiles (when available)
- Popular times data
- And many more

For a complete list of available fields, refer to the fields documentation in the repository.

Sources: README.md:198

## Technical Implementation

The Pro features are implemented through a feature-gating system that unlocks additional capabilities after activation. The following diagram illustrates how the Pro features are integrated into the system architecture:

```mermaid
graph TD
    subgraph "System Architecture with Pro Features"
        User["User Interface"] --> FeatureGate["Feature Gateway"]
        
        FeatureGate -- "If Pro Activated" --> ProFeatures["Pro Features Module"]
        FeatureGate -- "If Free Version" --> BasicFeatures["Basic Features Module"]
        
        ProFeatures --> UnlimitedSearch["Unlimited Search Handler"]
        ProFeatures --> CountryLevel["Country-Level Scraper"]
        ProFeatures --> ReviewsScraper["Reviews Scraper"]
        
        BasicFeatures --> LimitedSearch["Limited Search Handler"]
        
        UnlimitedSearch --> TaskManager["Task Manager"]
        CountryLevel --> TaskManager
        ReviewsScraper --> TaskManager
        LimitedSearch --> TaskManager
        
        TaskManager --> ScrapingEngine["Scraping Engine"]
        ScrapingEngine --> DataStorage["Data Storage"]
        DataStorage --> ExportModule["Export Module"]
    end
```

Sources: README.md:196-201

## Pro Version Activation Process

After purchasing the Pro version, users need to activate it to unlock the enhanced features. The activation process is straightforward:

```mermaid
sequenceDiagram
    participant User
    participant GitHub as "GitHub Sponsorship"
    participant App as "Google Maps Extractor"
    
    User->>GitHub: Select "Google Maps Extractor Pro" option
    User->>GitHub: Make one-time $28 payment
    GitHub->>User: Display activation link
    User->>App: Visit activation link
    App->>App: Verify purchase
    App->>App: Unlock Pro features
    App->>User: Display success message
```

Sources: README.md:244-252

## Business Value of Pro Features

The Google Maps Extractor Pro version provides significant business value through its enhanced capabilities:

```mermaid
graph LR
    subgraph "Business Applications"
        ProFeatures["Pro Features"]
        
        ProFeatures --> MarketResearch["Market Research"]
        ProFeatures --> LeadGeneration["Lead Generation"]
        ProFeatures --> Recruitment["Talent Recruitment"]
        ProFeatures --> Competition["Competitor Analysis"]
        
        MarketResearch --> BizDecisions["Informed Business Decisions"]
        LeadGeneration --> Sales["Increased Sales"]
        Recruitment --> Quality["Higher Quality Candidates"]
        Competition --> Strategy["Strategic Advantage"]
    end
```

Sources: README.md:206-222, README.md:225-241

## Value Proposition

The Pro version offers several key advantages over comparable web-based scrapers:

1. **Cost-Effectiveness**: One-time payment of $28 vs. subscription models that can cost $28 or more for just 20 searches
2. **Ownership**: Users own the software with no recurring costs
3. **Performance**: Desktop application provides faster performance than web-based alternatives
4. **User-Friendly**: Simple interface requiring minimal technical knowledge
5. **Long-Term Value**: Lifetime updates and support included

Sources: README.md:206-222

## Satisfaction Guarantee

The Pro version comes with a 90-day, no-questions-asked refund guarantee, providing users with a risk-free opportunity to evaluate the enhanced features.

Sources: README.md:200, README.md:254-294

## Related Pages

- For information on how to purchase and activate the Pro version, see [Activation Process](#4.2)
- For details on using the Website Contact Extractor addon, see [Website Contact Extractor Addon](#5)
- For troubleshooting Pro features, see [Troubleshooting](#6)

---

# Page: Activation Process

# Activation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive guide on the activation process for the Google Maps Scraper Pro version. It covers how to purchase the Pro version, activate it, and verify successful activation. For information about the specific features included in the Pro version, see [Pro Features](#4.1).

## 1. Activation Process Overview

The activation process involves purchasing the Pro version through GitHub Sponsorship and then using the activation link to unlock Pro features in the application.

```mermaid
flowchart TD
    A["User"] --> B["Visit GitHub Sponsorship Page"]
    B --> C["Make One-time Payment ($28)"]
    C --> D["Receive Activation Link"]
    D --> E["Open Activation Link"]
    E --> F["Pro Version Activated"]
    style A stroke-width:2px
    style F stroke-width:2px
```

**Diagram: User Flow for Pro Version Activation**

Sources: [README.md:246-253]()

## 2. Purchasing the Pro Version

The Pro version of the Google Maps Scraper is available through GitHub Sponsorship for a one-time payment of $28.

### 2.1 Purchase Steps

1. Visit the GitHub Sponsorship page at: https://github.com/sponsors/omkarcloud?frequency=one-time
2. Select the "Google Maps Extractor Pro" option ($28)
3. Complete the payment process using GitHub's payment system
4. After successful payment, you will be presented with an activation link

```mermaid
sequenceDiagram
    participant "User" as U
    participant "GitHub Sponsorship" as GH
    participant "Payment System" as PS
    participant "Activation System" as AS
    
    U->>GH: Visit sponsorship page
    U->>GH: Select "Google Maps Extractor Pro"
    GH->>PS: Process $28 payment
    PS-->>U: Payment confirmation
    PS->>AS: Trigger activation link generation
    AS-->>U: Present activation link
```

**Diagram: Pro Version Purchase Sequence**

Sources: [README.md:246-250]()

## 3. Activating the Pro Version

After purchasing, you need to activate the Pro version using the provided link.

### 3.1 Activation Steps

1. Click on the activation link presented after payment
2. The link will automatically activate the Pro version in your Google Maps Extractor application
3. You should see a confirmation message indicating successful activation

| Activation Status | Indicator |
|-------------------|-----------|
| Successful        | Pro version badge appears in the application |
| Failed            | Error message is displayed |

```mermaid
flowchart LR
    A["Activation Link"] --> B["Application"]
    B --> C{"Validation Process"}
    C -->|"Success"| D["Pro Features Unlocked"]
    C -->|"Failed"| E["Error Message"]
    
    subgraph "Application Components"
        B
        C
        D
        E
    end
```

**Diagram: Activation Technical Process**

Sources: [README.md:251-253]()

## 4. Verification of Pro Status

After activation, you can verify that the Pro version is active by checking for Pro-only features.

### 4.1 Pro Features Verification

Check for the following indicators that confirm successful Pro activation:

1. Unlimited search queries available (not limited to 20 searches)
2. Access to country-level scraping features
3. Access to reviews scraping features

Sources: [README.md:196-200]()

## 5. Upgrading from Python-NodeJS Version

If you previously purchased the Python-NodeJS version of the Google Maps Scraper, you can upgrade to the desktop application.

### 5.1 Upgrade Process

1. Download the desktop app from the link provided at the top of the README
2. Visit the same activation link that was sent to you in the email after your original Pro version purchase
3. The Pro version will be automatically activated for the desktop application

```mermaid
flowchart TD
    A["Previous Python-NodeJS Pro User"] --> B["Download Desktop App"]
    B --> C["Visit Original Activation Link"]
    C --> D["Pro Features Activated in Desktop App"]
```

**Diagram: Upgrade Process Flow**

Sources: [README.md:399-407]()

## 6. Troubleshooting Activation Issues

If you encounter problems during the activation process, try these troubleshooting steps:

### 6.1 Common Activation Issues

| Issue | Possible Solution |
|-------|-------------------|
| Activation link not received | Check the GitHub payment confirmation page or email |
| Activation link not working | Try reopening the application and clicking the link again |
| Pro features not appearing after activation | Restart the application |

### 6.2 Getting Help

If you continue to experience issues with activation, you can contact support through:

1. WhatsApp: Send a message to the support team
2. Email: Send an email to happy.to.help@omkar.cloud

Include details about your purchase (date, email used) and the specific issue you're experiencing.

Sources: [README.md:426-437]()

## 7. Refund Policy

The Google Maps Scraper offers a 90-day, no-questions-asked refund guarantee if you're not satisfied with the Pro version.

### 7.1 Refund Process

To request a refund:

1. Ensure you have a PayPal account
2. Send an email to happy.to.help@omkar.cloud with subject "Request Refund" and include your PayPal email
3. Comment on the GitHub discussion page to notify the team of your refund request
4. Refunds are typically processed within 24 hours

Sources: [README.md:254-294]()

---

# Page: Website Contact Extractor Addon

# Website Contact Extractor Addon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/contacts-websites.png](screenshots/contacts-websites.png)
- [screenshots/interested-websites.png](screenshots/interested-websites.png)
- [screenshots/website-contacts-scraper-button.png](screenshots/website-contacts-scraper-button.png)

</details>



The Website Contact Extractor Addon is an optional component of the Google Maps Scraper that enhances scraped business data by extracting email addresses and social media links from business websites. This feature helps users reach out to potential customers more effectively by providing additional contact channels beyond what is available in Google Maps data.

This document covers the purpose, configuration, and usage of the Website Contact Extractor Addon. For information about the main Google Maps Scraper functionality, see [Overview](#1) or [Features](#3).

```mermaid
graph TD
    subgraph "Website Contact Extractor System"
        WCEA["Website Contact Extractor Addon"]
        APIKey["RapidAPI Key"]
        ScrapeOptions["Extraction Options"]
        RapidAPIService["Website Social Scraper API"]
        ContactData["Contact Information"]
    end

    ScrapeOptions --> |"Option 1"| AllWebsites["Extract for All Places"]
    ScrapeOptions --> |"Option 2"| SelectedWebsites["Extract for Selected Websites"]
    
    AllWebsites --> |"Requires"| APIKey
    SelectedWebsites --> |"Requires"| APIKey
    
    APIKey --> |"Authenticates with"| RapidAPIService
    RapidAPIService --> |"Returns"| ContactData
    
    ContactData --> |"Enhances"| ScrapedResults["Scraped Google Maps Results"]
    
    subgraph "RapidAPI Plans"
        FreePlan["Free: 200 places/month"]
        BasicPlan["Basic: $6/1000 contacts"]
        PremiumPlan["Premium: $33/10000 contacts"]
    end
```

Sources: README.md:295-344

## Integration with Google Maps Scraper

The Website Contact Extractor Addon seamlessly integrates with the Google Maps Scraper to provide additional contact information that isn't directly available from Google Maps. This integration occurs at two possible points in the workflow:

1. **During initial search** - When configuring a search on the Home Page
2. **After results are obtained** - When viewing results on the Results Page

```mermaid
graph LR
    subgraph "Google Maps Scraper"
        HomePage["Home Page"]
        ResultsPage["Results Page"]
        ScrapedData["Google Maps Data"]
    end

    subgraph "Website Contact Extractor"
        ContactExtractor["Website Contact Extractor"]
        RapidAPI["RapidAPI Service"]
        ContactInfo["Contact Information"]
    end

    HomePage --> |"Configure with 'Email and Social Links Extraction'"| ContactExtractor
    ResultsPage --> |"Select 'Website Contact Extractor'"| ContactExtractor
    
    ContactExtractor --> |"API Request"| RapidAPI
    RapidAPI --> |"API Response"| ContactInfo
    
    ScrapedData --> |"Enhance with"| ContactInfo
    ContactInfo --> |"Added to"| EnhancedData["Enhanced Business Data"]
```

Sources: README.md:295-344

## Setup and Configuration

Before using the Website Contact Extractor Addon, users need to set up a RapidAPI account and obtain an API key for the Website Social Scraper API. This is a third-party service that powers the contact extraction functionality.

### RapidAPI Setup

1. Sign up for a RapidAPI account by visiting the RapidAPI website
2. Subscribe to the Website Social Scraper API (free plan available)
3. Copy the provided API key

The API key will be required when configuring the addon in the Google Maps Scraper interface.

```mermaid
flowchart TD
    A["1. Sign up on RapidAPI"] --> B["2. Subscribe to Website Social Scraper API"]
    B --> C["3. Copy the API key"]
    C --> D["4. Use API key in Google Maps Scraper"]
    
    subgraph "RapidAPI Authentication"
        E["API Key"] --> F["Authentication"]
        F --> G["API Access"]
    end
```

Sources: README.md:301-312

## Usage Options

The Website Contact Extractor Addon offers two distinct usage options, each suited for different extraction needs.

### Option 1: Extract for All Places

This option allows you to extract contact information for all places in a search query simultaneously. This is convenient for bulk extraction but may consume more API credits.

To use this option:
1. Enter your RapidAPI key in the "Email and Social Links Extraction" section on the Home Page
2. Run your search query with this option enabled

![Email and Social Links Extraction section](https://raw.githubusercontent.com/omkarcloud/google-maps-scraper/master/screenshots/social-section.png)

### Option 2: Extract for Selected Websites

This option allows you to selectively extract contact information only for specific websites that you're interested in. This approach is more cost-effective as it only uses API credits for websites you specifically want to target.

To use this option:
1. After obtaining search results, click the "Website Contact Extractor" button on the Results Page
2. Enter the specific websites you're interested in
3. Enter your RapidAPI key
4. Run the extraction

![Website Contact Extractor interface](https://raw.githubusercontent.com/omkarcloud/google-maps-scraper/master/screenshots/website-contacts-scraper.png)

Sources: README.md:314-333, README.md:324-332

## Extracted Data

The Website Contact Extractor Addon extracts the following information from business websites:

| Data Type | Description |
|-----------|-------------|
| Email Addresses | Business contact email addresses |
| LinkedIn | LinkedIn profile links |
| Facebook | Facebook page links |
| Twitter | Twitter/X profile links |
| Other Social Media | Additional social media platform links |

This information is then integrated with the existing Google Maps data to provide a more comprehensive business profile.

Sources: README.md:295-300

## Technical Integration

The Website Contact Extractor Addon works by:

1. Taking website URLs from Google Maps data
2. Sending these URLs to the RapidAPI Website Social Scraper service
3. Receiving contact information and social media links
4. Integrating this data with the original Google Maps data

From the technical perspective, this addon serves as a bridge between the Google Maps Scraper's internal data structure and the external RapidAPI service.

```mermaid
sequenceDiagram
    participant User
    participant GMScraper as "Google Maps Scraper"
    participant WCE as "Website Contact Extractor"
    participant RapidAPI as "RapidAPI Service"
    
    User->>GMScraper: Search for businesses
    GMScraper->>User: Return business data
    User->>WCE: Request contact extraction
    WCE->>User: Request API key
    User->>WCE: Provide API key
    WCE->>RapidAPI: Send website URLs
    RapidAPI->>WCE: Return contact data
    WCE->>GMScraper: Integrate contact data
    GMScraper->>User: Present enhanced data
```

Sources: README.md:314-332

## Pricing and Plans

The Website Contact Extractor Addon uses the Website Social Scraper API, which offers multiple pricing tiers:

| Plan | Price | Capacity | Cost per 1000 |
|------|-------|----------|---------------|
| Free | $0 | 200 places/month | $0 |
| Basic | $6 | 1,000 places | $6.00 |
| Premium | $33 | 10,000 places | $3.30 |

For most users, the Free Plan is sufficient, especially when using Option 2 (extracting contacts only for selected websites). This selective approach makes the most efficient use of the limited monthly quota.

Sources: README.md:334-348

## Best Practices

To make the most effective use of the Website Contact Extractor Addon:

1. **Be selective**: Not all websites will have easily extractable contact information. Prioritize websites that look well-maintained.

2. **Conserve API credits**: Use Option 2 (selective extraction) whenever possible to conserve your API credits.

3. **Verify information**: While the extraction process is automated, it's always good practice to verify critical contact information before using it for outreach.

4. **Respect privacy**: Ensure that your outreach activities comply with relevant data protection regulations.

Sources: README.md:334-348

## Limitations

- The Website Contact Extractor can only extract information that is publicly available on the website.
- Some websites may have contact information in formats that are difficult to automatically extract (e.g., contact information embedded in images).
- The extraction success rate varies depending on how websites structure their contact information.

Sources: README.md:295-348

---

# Page: Setup and Configuration

# Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/contacts-websites.png](screenshots/contacts-websites.png)
- [screenshots/interested-websites.png](screenshots/interested-websites.png)
- [screenshots/website-contacts-scraper-button.png](screenshots/website-contacts-scraper-button.png)

</details>



This page documents how to set up and configure the Website Contact Extractor addon for the Google Maps Scraper. This addon allows you to extract email addresses and social media links from websites of places scraped using the Google Maps Extractor. For information about how to use the addon after setup and its pricing structure, see [Usage and Pricing](#5.2).

## Prerequisites

Before setting up the Website Contact Extractor addon, you need:

1. Google Maps Extractor installed and running
2. A RapidAPI account
3. Access to the internet

Sources: README.md:299-305

## Setup Process

The setup of the Website Contact Extractor addon follows this process:

```mermaid
flowchart TD
    A["Sign Up on RapidAPI"] --> B["Subscribe to Website Contact Extractor Plan"]
    B --> C["Copy API Key"]
    C --> D["Configure API Key in Google Maps Extractor"]
    D --> E["Ready to Extract Contact Information"]
```

### 1. Sign Up on RapidAPI

First, you need to create an account on RapidAPI:

1. Visit the RapidAPI signup page
2. Complete the registration process
3. Verify your email address

Sources: README.md:301-305

### 2. Subscribe to the Website Contact Extractor API

After signing up:

1. Visit the Website Social Scraper API pricing page
2. Select a plan (Free, Basic, or Premium)
3. Complete the subscription process

The free plan allows you to extract contacts for up to 200 places per month, which is sufficient for most users.

Sources: README.md:307-309

### 3. Copy Your API Key

Once subscribed:

1. Navigate to your RapidAPI dashboard
2. Find the Website Social Scraper API
3. Copy your unique API key

This key authenticates your requests to the API service.

Sources: README.md:311-313

## Configuration Options

The Website Contact Extractor addon can be configured in two different ways:

```mermaid
flowchart TD
    A["Configuration Options"] --> B["Option 1: All Places"]
    A --> C["Option 2: Selected Websites"]
    
    B --> D["Enter API Key in 'Email and Social Links Extraction' Section"]
    C --> E["Click 'Website Contact Extractor' Button"]
    E --> F["Enter API Key and Select Specific Websites"]
```

### Option 1: Configure for All Places

This option automatically extracts contact information for all places in your search results:

1. In the Google Maps Extractor home page, locate the "Email and Social Links Extraction" section
2. Paste your API key into the designated field
3. When you run a search, the addon will extract contact information for all places in the results

Sources: README.md:316-320

### Option 2: Configure for Selected Websites

This option allows you to selectively extract contact information only for specific websites:

1. After running a search and viewing the results, click the "Website Contact Extractor" button
2. In the dialog that appears, enter the specific websites you're interested in
3. Paste your API key in the designated field
4. Click the run button to extract contacts only for your selected websites

This option is more economical as it uses fewer API credits by processing only the websites you choose.

Sources: README.md:322-328

## Integration Architecture

The Website Contact Extractor addon integrates with the main Google Maps Scraper system as shown:

```mermaid
flowchart TD
    A["Google Maps Extractor"] --> |"Provides websites"| B["Website Contact Extractor Addon"]
    B --> |"API Request"| C["RapidAPI Service"]
    C --> |"Returns Contact Data"| B
    B --> |"Enhances Results"| A
    
    subgraph "Configuration"
        D["API Key"] --> B
        E["Website Selection"] --> B
    end
```

The addon acts as a bridge between the Google Maps Extractor and the RapidAPI service, enhancing your scraped data with additional contact information.

Sources: README.md:299-332

## Data Flow

The data flow when using the Website Contact Extractor follows this pattern:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Google Maps Extractor" as GME
    participant "Website Contact Extractor" as WCE
    participant "RapidAPI" as API
    
    U->>GME: "Run Search Query"
    GME->>GME: "Scrape Google Maps Data"
    
    alt Option 1: All Websites
        U->>GME: "Configure API Key in Email Extraction Section"
        GME->>WCE: "Pass All Website URLs"
    else Option 2: Selected Websites
        U->>GME: "View Results"
        GME->>U: "Display Results Table"
        U->>WCE: "Click Website Contact Extractor"
        U->>WCE: "Enter Selected Websites & API Key"
    end
    
    WCE->>API: "Send Request with Websites & API Key"
    API->>WCE: "Return Email & Social Links"
    WCE->>GME: "Enhance Results with Contact Data"
    GME->>U: "Display Enhanced Results"
```

This diagram illustrates how data moves between different components when using either configuration option of the Website Contact Extractor.

Sources: README.md:316-332

## Available Plans

The Website Contact Extractor can be used with three different RapidAPI plans:

| Plan | Capacity | Cost | Best For |
|------|----------|------|----------|
| Free | 200 places/month | Free | Individual users, small businesses |
| Basic | 1,000 contacts | $6 | Medium-sized extraction needs |
| Premium | 10,000 contacts | $33 ($3.33/1000) | Bulk extraction, larger businesses |

For most users, the Free Plan is sufficient, especially when using Option 2 (Selected Websites) to optimize API usage.

Sources: README.md:336-347

## Verification

After configuring the Website Contact Extractor, you can verify it's working correctly by:

1. Running a test search
2. Selecting the Website Contact Extractor option
3. Checking if contact information appears in the results

Successful contact extraction will add email addresses and social media links to your scraped data.

Sources: README.md:329-332

## Troubleshooting

If you encounter issues with the Website Contact Extractor:

1. Verify your API key is correct and properly entered
2. Ensure you have not exceeded your monthly API usage limit
3. Check that the websites have publicly accessible contact information
4. Ensure your internet connection is stable

For additional troubleshooting information, refer to the [Troubleshooting](#6) section of this wiki.

Sources: README.md:305-313, README.md:333-347

---

# Page: Usage and Pricing

# Usage and Pricing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/contacts-websites.png](screenshots/contacts-websites.png)
- [screenshots/interested-websites.png](screenshots/interested-websites.png)
- [screenshots/website-contacts-scraper-button.png](screenshots/website-contacts-scraper-button.png)

</details>



This page provides detailed information about using the Website Contact Extractor addon and its associated pricing plans. The addon enhances the Google Maps Scraper by extracting email addresses, social media links, and other contact information from business websites. For setup and configuration information, see [Setup and Configuration](#5.1).

## Overview

The Website Contact Extractor addon integrates with the Google Maps Scraper to enhance the extracted data with additional contact information from business websites. This information includes:

- Email addresses
- LinkedIn profiles
- Facebook pages
- Twitter/X accounts
- Other social media links

The addon leverages RapidAPI's Website Social Scraper API to extract this valuable information, which is particularly useful for lead generation and outreach campaigns.

Sources: [README.md:295-333]()

## Usage Options

The Website Contact Extractor addon offers two main usage options:

```mermaid
flowchart TD
    Start["Website Contact Extraction"] --> |"User Choice"| Options[/"Select Extraction Method"\]
    Options --> |"Option 1"| AllWebsites["Extract for All Places"]
    Options --> |"Option 2"| SelectedWebsites["Extract for Selected Websites"]
    
    AllWebsites --> APIKey1["Enter RapidAPI Key"]
    SelectedWebsites --> APIKey2["Enter RapidAPI Key"]
    
    APIKey1 --> Extract1["Extract Contact Information"]
    APIKey2 --> Filter["Select Specific Websites"]
    Filter --> Extract2["Extract Contact Information"]
    
    Extract1 --> Results1["Enhanced Results"]
    Extract2 --> Results2["Enhanced Results"]
```

Sources: [README.md:300-333]()

### Option 1: Extract for All Places

This option extracts contact information for all places in your search results. Here's how to use it:

1. Navigate to the Home Page of the Google Maps Extractor
2. Enter your search queries as normal
3. In the "Email and Social Links Extraction" section, enter your RapidAPI key
4. Click the Run button to start the extraction

This approach will enhance your search results with contact information for all places that have websites listed.

Sources: [README.md:316-320]()

### Option 2: Extract for Selected Websites

This option allows you to selectively extract contact information for specific websites, which helps optimize your API usage and costs:

1. Navigate to the Results Page with your search results
2. Click the "Website Contact Extractor" button
3. Enter your RapidAPI key
4. Select or enter the specific websites you're interested in
5. Run the extraction

This targeted approach is more economical as it only uses API calls for websites you're specifically interested in.

Sources: [README.md:322-332]()

## User Interface Integration

The Website Contact Extractor is integrated into the main Google Maps Scraper interface:

```mermaid
flowchart TD
    HomePage["Home Page '/'"] --> |"Configure"| EmailExtraction["Email & Social Links Extraction"]
    EmailExtraction --> |"Enter"| APIKey1["RapidAPI Key"]
    EmailExtraction --> Run["Run Extraction"]
    
    ResultsPage["Results Page '/output/1'"] --> |"Click"| WebsiteButton["Website Contact Extractor Button"]
    WebsiteButton --> |"Open"| ExtractorInterface["Extractor Interface"]
    ExtractorInterface --> |"Enter"| APIKey2["RapidAPI Key"]
    ExtractorInterface --> |"Enter"| Websites["Website Selection"]
    ExtractorInterface --> RunSelected["Run Selected Extraction"]
    
    Run --> EnhancedResults1["Enhanced Results with Contact Data"]
    RunSelected --> EnhancedResults2["Enhanced Results with Contact Data"]
```

Sources: [README.md:315-332]()

## Pricing Plans

The Website Contact Extractor addon uses RapidAPI's pricing model. There are three available plans:

| Plan | Price | Volume | Cost per 1000 Contacts |
|------|-------|--------|------------------------|
| Free | $0 | 200 places/month | $0 |
| Basic | $6 | 1000 contacts | $6.00 |
| Premium | $33 | 10000 contacts | $3.33 |

For most users, the Free Plan is sufficient, especially when using the selective extraction option. This provides 200 free extractions each month, which is adequate for small to medium-sized campaigns.

The paid plans are suitable for larger volume needs, with the Premium plan offering the best value for high-volume users at $3.33 per 1000 contacts.

```mermaid
flowchart LR
    subgraph "RapidAPI Plans"
        Free["Free Plan
        200 places/month
        $0"]
        Basic["Basic Plan
        1000 contacts
        $6"]
        Premium["Premium Plan
        10000 contacts
        $33"]
    end
    
    User["User"] --> |"Small volume needs"| Free
    User --> |"Medium volume needs"| Basic
    User --> |"Large volume needs"| Premium
```

Sources: [README.md:334-347]()

## Subscription Process

To subscribe to a RapidAPI plan for the Website Contact Extractor:

1. Sign up on RapidAPI by visiting their website
2. Search for "Website Social Scraper API" 
3. Subscribe to your chosen plan
4. Copy the API key provided
5. Use this API key in the Google Maps Extractor as described in the usage options above

Once subscribed, your API key can be used across multiple extractions until you reach your plan's limit.

Sources: [README.md:300-313]()

## Data Quality and Return on Investment

The Website Contact Extractor addon provides high-quality contact data that significantly enhances the value of the extracted Google Maps data. This additional contact information makes outreach efforts more effective and personalized.

When considering ROI:
- The cost per contact is minimal (free for the first 200 contacts per month)
- Landing just one customer from 1000 contacts can easily cover the investment
- Time saved from manual contact information gathering provides additional value

For businesses conducting outreach or lead generation campaigns, the addon's value comes from:
- More direct contact channels (email and social media)
- Enhanced lead quality
- Improved conversion rates through personalized outreach
- Time efficiency compared to manual data collection

Sources: [README.md:334-347]()

## Best Practices

To maximize the value of the Website Contact Extractor addon:

1. **Start with the Free Plan**: Test with the 200 free monthly extractions to evaluate the data quality
2. **Use Selective Extraction**: Target only the most promising leads to optimize API usage
3. **Batch Your Requests**: Process extractions in batches to better manage your monthly quota
4. **Upgrade Strategically**: Move to paid plans only when your campaign volume requires it
5. **Export and Backup Data**: Always export extracted contact data to avoid redundant API calls

For larger projects, the Premium plan offers the best value with a significant volume discount.

Sources: [README.md:334-347]()

## Technical Integration

The Website Contact Extractor addon is seamlessly integrated with the Google Maps Scraper through the following flow:

```mermaid
flowchart TD
    GMapResults["Google Maps Scraper Results"] --> |"Contains website URLs"| WebsiteURLs["Website URLs"]
    WebsiteURLs --> |"Send to"| RapidAPI["RapidAPI
    Website Social Scraper API"]
    RapidAPI --> |"Return"| ContactData["Contact Information"]
    ContactData --> |"Merge with"| EnhancedResults["Enhanced Google Maps Results"]
    
    subgraph "Contact Data Types"
        Emails["Email Addresses"]
        LinkedIn["LinkedIn Profiles"]
        Facebook["Facebook Pages"]
        Twitter["Twitter/X Accounts"]
        OtherSocial["Other Social Links"]
    end
    
    ContactData --> Emails
    ContactData --> LinkedIn
    ContactData --> Facebook
    ContactData --> Twitter
    ContactData --> OtherSocial
```

The addon extracts contact information from business websites by:
1. Parsing the business website URL from Google Maps data
2. Sending the URL to the RapidAPI service
3. Processing the returned contact data
4. Integrating the contact information with the Google Maps data
5. Presenting the enhanced results in the user interface

Sources: [README.md:295-333]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [screenshots/character-fix.gif](screenshots/character-fix.gif)
- [screenshots/mac-sleep.png](screenshots/mac-sleep.png)
- [screenshots/uncheck-english.png](screenshots/uncheck-english.png)
- [screenshots/windows-sleep.png](screenshots/windows-sleep.png)

</details>



This document provides solutions to common issues that users may encounter while using the Google Maps Scraper. It addresses installation problems, task execution failures, data extraction challenges, export issues, and other common errors to help you quickly resolve problems and continue using the tool effectively.

For information about features and general usage, please refer to [Features](#3) and [User Interface](#2) pages.

## Common System Issues Diagram

```mermaid
flowchart TD
    Start["Issue Detected"] --> Categorize["Categorize the Problem"]
    
    Categorize --> Installation["Installation Issues"]
    Categorize --> TaskExec["Task Execution Problems"]
    Categorize --> DataExtract["Data Extraction Issues"]
    Categorize --> DataExport["Data Export Issues"]
    Categorize --> ContactExtractor["Website Contact Extractor Issues"]
    Categorize --> ProVersion["Pro Version Issues"]
    
    Installation --> Win["Windows Issues:<br/>- Defender Blocking<br/>- Firewall Restrictions"]
    Installation --> Mac["Mac Issues:<br/>- App Verification<br/>- Permission Problems"]
    Installation --> Linux["Linux Issues:<br/>- Package Installation<br/>- Dependency Problems"]
    
    TaskExec --> TaskFail["Tasks Failing to Start:<br/>- Browser Issues<br/>- Internet Connection<br/>- Input Validation"]
    TaskExec --> TaskAbort["Tasks Aborting:<br/>- Sleep Mode<br/>- Connection Changes<br/>- Resource Limitations"]
    
    DataExtract --> QueryIssues["Search Query Problems:<br/>- Invalid Queries<br/>- Rate Limiting"]
    DataExtract --> ReviewIssues["Review Extraction:<br/>- Limited Reviews<br/>- Extraction Failures"]
    
    DataExport --> CharacterEncoding["Character Encoding:<br/>- Non-English Characters<br/>- Export Format Issues"]
    DataExport --> MissingData["Missing Data:<br/>- Incomplete Extraction<br/>- Filter Problems"]
    
    ContactExtractor --> APIKey["API Key Issues:<br/>- Invalid Key<br/>- Subscription Problems"]
    ContactExtractor --> ExtractionFail["Extraction Failures:<br/>- Website Limitations<br/>- Rate Limits"]
    
    ProVersion --> Activation["Activation Issues:<br/>- Link Problems<br/>- Version Mismatches"]
    
    Win --> Solutions["Solution Lookup"]
    Mac --> Solutions
    Linux --> Solutions
    TaskFail --> Solutions
    TaskAbort --> Solutions
    QueryIssues --> Solutions
    ReviewIssues --> Solutions
    CharacterEncoding --> Solutions
    MissingData --> Solutions
    APIKey --> Solutions
    ExtractionFail --> Solutions
    Activation --> Solutions
    
    Solutions --> Resolution["Issue Resolved"]
    Solutions --> Support["Contact Support:<br/>- Email<br/>- WhatsApp"]
```

Sources: README.md

## 1. Installation Issues

### 1.1 Windows Installation Issues

| Issue | Solution |
|-------|----------|
| Windows Defender blocking installation | Click "More info" and then "Run anyway" to proceed with installation |
| Windows Firewall blocking features | Click "Allow Access" when prompted by the firewall |
| Application fails to start | Try running as administrator |

### 1.2 Mac Installation Issues

| Issue | Solution |
|-------|----------|
| "App cannot be opened because the developer cannot be verified" | Go to System Preferences > Security & Privacy > General, and click "Open Anyway" |
| Permission issues | Ensure you have administrator rights on your Mac |

### 1.3 Linux Installation Issues

| Issue | Solution |
|-------|----------|
| Permission denied when installing .deb or .rpm packages | Use `sudo` when installing packages: `sudo dpkg -i Google\ Maps\ Extractor-amd64.deb` or `sudo rpm -i Google\ Maps\ Extractor-x86_64.rpm` |
| Missing dependencies | Install required dependencies using your distribution's package manager |

Sources: README.md:70-85

## 2. Task Execution Problems

### Application Components and Failure Points

```mermaid
flowchart TD
    User[User] --> UI[User Interface]
    
    subgraph "Task Execution Flow"
        UI --> HomePage[Home Page]
        HomePage --> TaskCreation[Task Creation]
        TaskCreation --> TaskQueue[Task Queue]
        TaskQueue --> ScrapingEngine[Scraping Engine]
        ScrapingEngine --> DataProcessing[Data Processing]
        DataProcessing --> DataStorage[Data Storage]
        DataStorage --> OutputPage[Output Page]
        OutputPage --> ResultsPage[Results Page]
    end
    
    subgraph "Potential Failure Points"
        F1["F1: Input Validation<br/>(Invalid queries/links)"] -.-> HomePage
        F2["F2: Chrome Browser<br/>(Missing or crashes)"] -.-> ScrapingEngine
        F3["F3: Internet Connection<br/>(Unstable or changes)"] -.-> ScrapingEngine
        F4["F4: System Sleep<br/>(Auto sleep mode)"] -.-> ScrapingEngine
        F5["F5: Google Rate Limiting<br/>(Too many requests)"] -.-> ScrapingEngine
        F6["F6: Processing Errors<br/>(Data parsing issues)"] -.-> DataProcessing
        F7["F7: Storage Issues<br/>(Disk space/permissions)"] -.-> DataStorage
    end
```

Sources: README.md:116-155

### 2.1 Tasks Failing to Start

| Issue | Solution |
|-------|----------|
| No tasks are created when clicking Run | 1. Verify you've entered search queries, links, or selected a country<br>2. Ensure Google Chrome is installed<br>3. Check your internet connection |
| "No Chrome installation found" error | Install Google Chrome from the official website |
| Input validation errors | Ensure your search queries are valid and not too complex |

### 2.2 Tasks Aborting Unexpectedly

The most common causes for tasks aborting include:

1. **Computer Sleep Mode**: When your computer goes to sleep, tasks will be interrupted.
   - **Solution**: Disable auto sleep mode:
     - **Windows**: Go to Settings > System > Power & battery > Screen & Sleep and set all options to "Never"
     - **Mac**: Go to Settings > Lock Screen and set display sleep to "Never"
     - **Linux**: Adjust power settings according to your distribution

2. **Internet Connection Changes**: Switching networks causes task failure.
   - **Solution**: Maintain a stable internet connection during scraping.

3. **Resource Limitations**: Running too many tasks simultaneously can cause failures.
   - **Solution**: Limit the number of concurrent tasks and close other resource-intensive applications.

Sources: README.md:350-365

## 3. Data Extraction Issues

### 3.1 Search Query Problems

| Issue | Solution |
|-------|----------|
| No results for queries | 1. Check if the query is too specific<br>2. Try a more general search term<br>3. Verify the business type exists in the specified location |
| Fewer results than expected | Google Maps gives at most 120 results per search query. For more data, use country-level scraping to search multiple cities. |
| "Cannot access Google Maps" error | 1. Check your internet connection<br>2. Verify Google Maps is accessible in your browser<br>3. If using a VPN, try disabling it as Google might block access |

### 3.2 Review Extraction Issues

| Issue | Solution |
|-------|----------|
| Cannot extract all reviews | You are guaranteed to receive at least 240 reviews per place. In some cases, due to technical limitations, Google may not make all reviews available. |
| Review extraction fails | 1. Ensure stable internet connection<br>2. Try extracting reviews for the place again<br>3. If the place has a very high number of reviews, expect partial extraction |
| Review scraping too slow | Reviews take longer to extract than basic business information. For large numbers of reviews, expect longer processing times. |

Sources: README.md:1, README.md:138-140

## 4. Data Export Issues

### 4.1 Character Encoding Problems

When exporting data, non-English characters are converted to English by default (e.g., "しんちゃん" becomes "Shinchan") because Excel often has trouble rendering non-English characters properly.

**Solution**: 
1. Uncheck the English conversion checkbox when exporting:

   ![Uncheck English option](screenshots/uncheck-english.png)

2. If you still cannot view non-English characters properly in Excel, upload the file to Google Sheets, which renders these characters correctly:

   ![Character fix process](screenshots/character-fix.gif)

### 4.2 Missing or Incorrect Data in Exports

| Issue | Solution |
|-------|----------|
| Some fields missing in exports | 1. Check if you're filtering the data before export<br>2. Ensure the task completed successfully<br>3. Try a different export format (CSV, JSON, or Excel) |
| Data appears truncated | 1. For large datasets, check if the export format has row limitations<br>2. Try exporting in JSON format which handles large datasets better |
| Formatting issues in Excel | For complex data like arrays or nested objects, JSON format preserves structure better than CSV or Excel |

Sources: README.md:411-424

## 5. Website Contact Extractor Addon Issues

### Contact Extractor Integration Flow

```mermaid
flowchart TD
    Start["Start Website Contact Extraction"] --> Options["Choose Extraction Option"]
    
    Options --> AllWebsites["Extract for All Places"]
    Options --> SelectedWebsites["Extract for Selected Websites"]
    
    AllWebsites --> APIKeyCheck["Verify RapidAPI Key"]
    SelectedWebsites --> APIKeyCheck
    
    APIKeyCheck --> Valid{Is Key Valid?}
    Valid -- Yes --> ExtractContacts["Extract Contacts"]
    Valid -- No --> KeyIssue["API Key Issue:<br/>- Invalid Key<br/>- Subscription Problem<br/>- Usage Limit Reached"]
    
    KeyIssue --> GetNewKey["Get/Fix RapidAPI Key:<br/>1. Sign up on RapidAPI<br/>2. Subscribe to Website Social Scraper API<br/>3. Copy API key"]
    GetNewKey --> APIKeyCheck
    
    ExtractContacts --> Success{Extraction<br/>Successful?}
    Success -- Yes --> EnhanceResults["Enhance Results with Contacts"]
    Success -- No --> ExtractionIssue["Extraction Issue:<br/>- Website Blocking Scrapers<br/>- No Contact Info Available<br/>- Rate Limiting"]
    
    ExtractionIssue --> TroubleshootExtraction["Troubleshooting Steps:<br/>1. Try individual websites<br/>2. Check website accessibility<br/>3. Verify usage limits"]
    TroubleshootExtraction --> ExtractContacts
```

Sources: README.md:295-347

### 5.1 API Key Issues

| Issue | Solution |
|-------|----------|
| "Invalid API Key" error | 1. Verify your RapidAPI key is entered correctly<br>2. Ensure you have subscribed to the Website Social Scraper API<br>3. Sign up for RapidAPI if you haven't already |
| Usage limit reached | 1. Check your current plan (Free: 200 places/month)<br>2. Consider upgrading to a paid plan if needed ($6/1000 contacts or $33/10000 contacts)<br>3. Use selective extraction for important websites to save credits |

### 5.2 Extraction Failures

| Issue | Solution |
|-------|----------|
| No contact information found | 1. Verify the websites have publicly available contact information<br>2. Some websites use techniques to prevent scraping<br>3. Try accessing the website manually to confirm contact info exists |
| Extraction too slow | 1. Extract contacts for selected websites instead of all websites<br>2. Break large batches into smaller ones<br>3. Extraction speed depends on website complexity and server response times |

Sources: README.md:301-347

## 6. Pro Version Activation Issues

| Issue | Solution |
|-------|----------|
| Pro version not activating after purchase | 1. Ensure you've clicked on the activation link provided after purchase<br>2. If you've lost the link, contact support at happy.to.help@omkar.cloud with your payment details |
| Previous Python-NodeJS version users | Visit the same activation link that was sent in your email after purchase |
| "Free version limit reached" message still appears | 1. Try restarting the application<br>2. Ensure you completed the activation process<br>3. Contact support if the issue persists |

Sources: README.md:196-203, README.md:246-251, README.md:399-408

## 7. Performance Optimization

### 7.1 Slow Scraping

| Issue | Solution |
|-------|----------|
| Scraping taking too long | 1. Break down large queries into smaller ones<br>2. Close other resource-intensive applications<br>3. Ensure stable, high-speed internet connection<br>4. Disable unnecessary browser extensions |
| High CPU/memory usage | 1. Avoid running multiple large scraping tasks simultaneously<br>2. Delete completed tasks you no longer need<br>3. Restart the application periodically during extended usage |

### 7.2 System Requirements and Optimization

For optimal performance, ensure your system meets these requirements:

- **Operating System**: Windows, Mac, or Linux (updated to latest version)
- **Browser**: Google Chrome (latest version)
- **Internet**: Stable broadband connection
- **Memory**: Minimum 4GB RAM (8GB+ recommended for large scraping tasks)
- **Disk Space**: At least 1GB free space for application and data storage

## 8. Getting Additional Help

If you're facing issues not covered in this guide, you can reach out for support through:

- **WhatsApp**: Send a message to +918178804274
- **Email**: Send your query to happy.to.help@omkar.cloud

When seeking help, please include:
- The specific task you were trying to perform
- Any error messages you received
- Screenshots of the issue (if applicable)
- Your operating system and version

The support team typically responds within 1 working day.

Sources: README.md:426-438

---

# Page: Security and Licensing

# Security and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



This document outlines the security considerations, licensing terms, and compliance guidelines for the Google Maps Scraper project. It provides essential information for users regarding their legal responsibilities when using the tool and details about how the project is licensed.

## 1. Security Policy Overview

The Google Maps Scraper project prioritizes security and responsible usage. This section details the security model, reporting procedures, and user responsibilities.

### 1.1 Security Boundaries and Responsibilities

```mermaid
graph TD
    subgraph "User Responsibility Zone"
        User["User"]
        ComplianceA["Legal Compliance"]
        RespUse["Responsible Usage"]
        User --> ComplianceA
        User --> RespUse
    end
    
    subgraph "Application Boundary"
        ScrapingEngine["ScrapingEngine"]
        DataStorage["DataStorage"]
        TaskManager["TaskManager"]
    end
    
    subgraph "External Services"
        GoogleMaps["Google Maps"]
        RapidAPI["RapidAPI Service"]
    end
    
    User --> |"Uses"| ScrapingEngine
    ScrapingEngine --> |"Extracts from"| GoogleMaps
    ScrapingEngine --> |"Stores in"| DataStorage
    User --> |"Optional use"| RapidAPI
    
    subgraph "Security Considerations"
        DataPrivacy["Data Privacy"]
        APILimits["API Limitations"]
        TOS["Terms of Service\nCompliance"]
    end
    
    ScrapingEngine -.-> DataPrivacy
    GoogleMaps -.-> APILimits
    GoogleMaps -.-> TOS
    RapidAPI -.-> TOS
```

The diagram illustrates the security model of the Google Maps Scraper, highlighting the boundaries of responsibility between users and the application. Users are responsible for ensuring legal compliance and using the tool responsibly.

Sources: [SECURITY.md:10-12]()

### 1.2 Vulnerability Reporting Process

If you discover a security vulnerability in the Google Maps Scraper, please follow this process:

1. Send a detailed report to Chetan Jain at `chetan@omkar.cloud`
2. Include steps to reproduce the vulnerability
3. Wait for acknowledgment and further instructions
4. Do not disclose the vulnerability publicly until it has been addressed

The project maintainers are committed to addressing security concerns promptly.

Sources: [SECURITY.md:3-7]()

### 1.3 User Security Responsibilities

```mermaid
flowchart LR
    User["User"] --> UseCase["Usage Scenarios"]
    
    UseCase --> Acceptable["Acceptable Use"]
    UseCase --> Unacceptable["Unacceptable Use"]
    
    Acceptable --> Educational["Educational\nPurposes"]
    Acceptable --> Research["Research\nPurposes"]
    Acceptable --> LegalBusiness["Legal Business\nIntelligence"]
    
    Unacceptable --> Unauthorized["Unauthorized\nAccess"]
    Unacceptable --> IllegalData["Illegal Data\nCollection"]
    Unacceptable --> TOSViolation["Terms of Service\nViolation"]
    
    User --> Responsibility["User Responsibilities"]
    Responsibility --> LegalComp["Legal Compliance"]
    Responsibility --> DataPrivacy["Data Privacy\nConsiderations"]
    Responsibility --> RespUsage["Responsible\nUsage"]
```

Users of the Google Maps Scraper are required to:

- Use the tool for legal purposes only
- Comply with all relevant local and international laws
- Respect data privacy regulations
- Acknowledge and accept usage at their own risk
- Not hold authors liable for misuse or damages

Sources: [SECURITY.md:9-12](), [SECURITY.md:20-23]()

## 2. Licensing Information

The Google Maps Scraper is released under the MIT License, granting users significant freedoms while limiting liability for the creators.

### 2.1 MIT License Coverage

```mermaid
graph TD
    subgraph "MIT License Coverage"
        CoreCode["Core Codebase"]
        Documentation["Documentation"]
        Assets["Assets and Resources"]
    end
    
    License["MIT License"] --> |"Covers"| CoreCode
    License --> |"Covers"| Documentation
    License --> |"Covers"| Assets
    
    subgraph "License Grants"
        Use["Use"]
        Copy["Copy"]
        Modify["Modify"]
        Publish["Publish"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Sell["Sell"]
    end
    
    License --> Use
    License --> Copy
    License --> Modify
    License --> Publish
    License --> Distribute
    License --> Sublicense
    License --> Sell
    
    subgraph "License Conditions"
        IncludeLicense["Include License\nand Copyright Notice"]
    end
    
    License --> |"Requires"| IncludeLicense
    
    subgraph "License Limitations"
        NoWarranty["No Warranty"]
        NoLiability["No Liability"]
    end
    
    License --> |"Specifies"| NoWarranty
    License --> |"Specifies"| NoLiability
```

The diagram illustrates the MIT License coverage for the Google Maps Scraper project, showing what components are covered and what rights are granted to users.

Sources: [LICENSE:1-21]()

### 2.2 License Terms

| Aspect | Description |
|--------|-------------|
| Copyright | © 2023-2024 Chetan Jain |
| Permissions | Use, copy, modify, publish, distribute, sublicense, sell |
| Conditions | Include the copyright notice and permission notice in all copies |
| Limitations | No warranty, no liability for authors |
| License Type | Permissive open-source |

The MIT License is one of the most permissive open-source licenses, allowing virtually unrestricted use of the software with minimal requirements.

Sources: [LICENSE:1-21]()

### 2.3 Copyright Information

The Google Maps Scraper is copyrighted by Chetan Jain (2023-2024). All rights not explicitly granted in the MIT License are reserved.

When using, modifying, or distributing the Google Maps Scraper, you must include the original copyright notice and permission notice in all copies or substantial portions of the software.

Sources: [LICENSE:3](), [LICENSE:12-13]()

## 3. Compliance Guidelines

To ensure proper compliance with both security considerations and licensing terms, users should follow these guidelines.

### 3.1 Acceptable Use Policy

The Google Maps Scraper is intended for:

- Educational purposes
- Research activities
- Legal business intelligence

It is not intended for:

- Unauthorized data collection
- Violation of Google's Terms of Service
- Any illegal activities

Sources: [SECURITY.md:10-12](), [SECURITY.md:20-23]()

### 3.2 Legal Considerations

```mermaid
flowchart TD
    User["User"] --> LegalConsiderations["Legal Considerations"]
    
    LegalConsiderations --> WebsiteTerms["Website Terms\nof Service"]
    LegalConsiderations --> DataPrivacyLaws["Data Privacy\nLaws"]
    LegalConsiderations --> ScrapeEthics["Ethical Scraping\nPractices"]
    
    WebsiteTerms --> GoogleTOS["Google Maps\nTerms of Service"]
    WebsiteTerms --> TargetSiteTOS["Target Websites\nTerms of Service"]
    
    DataPrivacyLaws --> GDPR["GDPR"]
    DataPrivacyLaws --> CCPA["CCPA"]
    DataPrivacyLaws --> LocalLaws["Local Privacy\nRegulations"]
    
    ScrapeEthics --> RateLimit["Respect Rate\nLimitations"]
    ScrapeEthics --> PublicData["Focus on Public\nData Only"]
    ScrapeEthics --> MinimizeImpact["Minimize Server\nImpact"]
```

When using the Google Maps Scraper, users must be aware of and comply with:

1. Google Maps Terms of Service
2. Relevant data privacy laws (GDPR, CCPA, etc.)
3. Ethical scraping practices
4. Local and international laws regarding data collection

The tool provides the technical capability to extract data, but the legal right to do so depends on many factors that users must evaluate independently.

Sources: [SECURITY.md:10-12](), [SECURITY.md:20-23]()

### 3.3 Disclaimer of Liability

The Google Maps Scraper is provided "as is" without warranty of any kind. The authors and contributors:

- Assume no responsibility for misuse
- Make no guarantees about the software's performance
- Are not liable for any damages resulting from use of the software
- Do not provide legal advice regarding the use of the tool

By using the Google Maps Scraper, users acknowledge that they do so at their own risk and accept full responsibility for their actions.

Sources: [SECURITY.md:16-17](), [SECURITY.md:20-23](), [LICENSE:15-21]()

## 4. Responsible Data Handling

When extracting data using the Google Maps Scraper, users should implement responsible data handling practices:

1. Store extracted data securely
2. Process personal information in compliance with applicable laws
3. Respect the privacy of individuals whose data may be collected
4. Implement appropriate data retention policies
5. Only collect data necessary for legitimate purposes

These practices help ensure that the use of the Google Maps Scraper remains ethical and compliant with legal requirements.

Sources: [SECURITY.md:20-23]()

## 5. Contact Information

For questions regarding security policy or licensing issues, contact:

- Chetan Jain
- Email: chetan@omkar.cloud

Please direct all security-related concerns and vulnerability reports to this contact.

Sources: [SECURITY.md:13-15]()

---

The information in this document is provided "as is," without warranty of any kind. Users are encouraged to seek legal advice if they have specific questions about the legality of their intended use of the Google Maps Scraper.