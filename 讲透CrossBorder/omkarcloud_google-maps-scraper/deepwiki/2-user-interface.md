<!-- source: DeepWiki mcp.deepwiki.com · repo omkarcloud/google-maps-scraper · page 2 User Interface · fetched 2026-11-17 -->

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

