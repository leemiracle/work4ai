<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/pwnedOrNot · page 3 Core Functionality · fetched 2026-11-19 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



This document provides a technical overview of the core components and architecture that power the pwnedOrNot tool. It focuses on the main script's structure, execution flow, and key functions that enable the retrieval and processing of breach information from the Have I Been Pwned (HIBP) API. For information about the command-line interface specifically, see [Command Line Interface](#3.1). For details on API integration, see [HIBP API Integration](#3.2).

## Main Script Architecture

The pwnedOrNot tool is primarily implemented in a single Python script (`pwnedornot.py`) that serves as both the entry point and the core implementation. The script follows a procedural programming paradigm with distinct functions handling specific responsibilities.

### Component Overview

```mermaid
graph TD
    subgraph "Command Line Processing"
        CLI["ArgumentParser"]
        Options["CLI Options"]
        CLI --> Options
    end

    subgraph "Core Components"
        Main["main()"]
        Config["read_config()"]
        Banner["banner()"]
        Router["Route Selection"]
    end

    subgraph "Request Handlers"
        Check["check()"]
        FilteredCheck["filtered_check()"]
        DomainCheck["domain_check()"]
        DomainsList["domains_list()"]
        BreachInfo["breach_info()"]
    end

    subgraph "Data Processing"
        Dump["dump()"]
        OutputFile["File Output"]
    end

    Options --> Main
    Main --> Banner
    Main --> Config
    Main --> Router
    Router -->|"email"| Check
    Router -->|"email+domain"| FilteredCheck
    Router -->|"domain check"| DomainCheck
    Router -->|"list domains"| DomainsList
    Router -->|"breach info"| BreachInfo
    Check --> Dump
    FilteredCheck --> Dump
    Dump --> OutputFile

    style Main fill:#fff,stroke:#000,stroke-width:2px
    style Check fill:#fff,stroke:#000,stroke-width:2px
    style Dump fill:#fff,stroke:#000,stroke-width:2px
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:3-31]()

## Execution Flow

The script follows a straightforward execution flow starting from argument parsing to specific action execution.

```mermaid
flowchart TD
    Start["Script Start"] --> Banner["Display Banner"]
    Banner --> ReadConfig["Read API Key Configuration"]
    ReadConfig --> CheckFilePawned["Check if Output File Exists"]
    CheckFilePawned --> RouteSelection{"Command Selection"}
    
    RouteSelection -->|"--list"| DomainsList["List All Pwned Domains"]
    RouteSelection -->|"--check"| DomainCheck["Check Domain"]
    RouteSelection -->|"--breach"| BreachInfo["Get Breach Information"]
    RouteSelection -->|"--email & --domain"| FilteredCheck["Check Email with Domain Filter"]
    RouteSelection -->|"--email only"| Check["Check Single Email"]
    RouteSelection -->|"--file only"| FileProcess["Process Email File"]
    RouteSelection -->|"--file & --domain"| FilteredFileProcess["Process File with Domain Filter"]
    RouteSelection -->|"No Args"| Error["Show Error Message"]
    
    FileProcess --> FileLoop["For Each Email in File"]
    FilteredFileProcess --> FilteredFileLoop["For Each Email in File"]
    
    FileLoop --> Check
    FilteredFileLoop --> FilteredCheck
    
    DomainsList --> End["End Execution"]
    DomainCheck --> End
    BreachInfo --> End
    Check --> PWNStatus{"Is Pwned?"}
    FilteredCheck --> PWNStatus
    
    PWNStatus -->|"Yes"| ShowBreaches["Display Breach Information"]
    PWNStatus -->|"No"| SkipDumps{"Skip Dumps?"}
    
    ShowBreaches --> SkipDumps
    
    SkipDumps -->|"No"| FindDumps["Search Password Dumps"]
    SkipDumps -->|"Yes"| End
    
    FindDumps --> End
    Error --> End
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-405]()

## Core Functions

The script is composed of several key functions, each responsible for specific operations within the application workflow.

### Initialization and Configuration

Two functions handle the initialization process:

1. **banner()**: Displays the tool's ASCII art banner and version information
2. **read_config()**: Reads the API key from the configuration file and prompts for one if missing

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Banner as "banner()"
    participant Config as "read_config()"
    participant ConfigFile as "~/.config/pwnedornot/config.json"
    
    Main->>Banner: Call to display banner
    Banner->>Main: Return after displaying banner
    
    Main->>Config: Call to read configuration
    Config->>ConfigFile: Read API key
    
    alt API Key exists
        ConfigFile->>Config: Return API key
        Config->>Main: Set global API key and user agent
    else API Key missing
        Config->>User: Prompt for API key
        User->>Config: Provide API key
        Config->>ConfigFile: Write new API key
        Config->>Main: Set global API key and user agent
    end
```

Sources: [pwnedornot.py:75-87](), [pwnedornot.py:88-107]()

### Email Breach Checking Functions

Two primary functions handle the checking of email addresses against the HIBP API:

1. **check()**: Checks if a single email has been breached
2. **filtered_check()**: Checks if an email has been breached with a domain filter

#### check() Function Flow

```mermaid
flowchart TD
    Start["check() Call"] --> ShowMessage["Display checking message"]
    ShowMessage --> APIRequest["Request HIBP API"]
    APIRequest --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"200 (Found)"| ShowPwned["Display 'pwned' message"]
    StatusCheck -->|"404 (Not Found)"| ShowNotPwned["Display 'not pwned' message"]
    StatusCheck -->|"429 (Rate Limit)"| HandleRateLimit["Get retry time from header"]
    StatusCheck -->|"Other Error"| ShowError["Display error message"]
    
    ShowPwned --> ParseResponse["Parse JSON response"]
    ParseResponse --> DisplayBreaches["Display breach details"]
    DisplayBreaches --> CheckNoDumps{"--nodumps flag?"}
    
    ShowNotPwned --> CheckNoDumps
    
    CheckNoDumps -->|"No"| CallDump["Call dump() function"]
    CheckNoDumps -->|"Yes"| End["End Function"]
    
    HandleRateLimit --> Sleep["Sleep for retry time"]
    Sleep --> RecursiveCall["Call check() again"]
    
    CallDump --> End
    ShowError --> End
```

Sources: [pwnedornot.py:152-196]()

#### dump() Function Flow

The `dump()` function searches for password dumps associated with a breached email:

```mermaid
flowchart TD
    Start["dump() Call"] --> Message["Display looking for dumps message"]
    Message --> APIRequest["Request pastes from HIBP API"]
    APIRequest --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"429 (Rate Limit)"| HandleRateLimit["Get retry time from header"]
    StatusCheck -->|"Not 200"| NoDumps["Display 'No Dumps Found'"]
    StatusCheck -->|"200 (Found)"| ProcessDumps["Process dump data"]
    
    HandleRateLimit --> Sleep["Sleep for retry time"]
    Sleep --> RecursiveCall["Call dump() again"]
    
    ProcessDumps --> InitList["Initialize dumps list"]
    InitList --> LoopItems["Loop through paste items"]
    
    LoopItems --> CheckSource{"Source Type?"}
    
    CheckSource -->|"Pastebin"| FormatURL["Format Pastebin URL"]
    CheckSource -->|"AdHocUrl"| UseURL["Use direct URL"]
    
    FormatURL --> TryAccess["Try to access paste"]
    UseURL --> TryAccess
    
    TryAccess --> CheckAccess{"Accessible?"}
    CheckAccess -->|"Yes"| AddToDumps["Add to dumps list"]
    CheckAccess -->|"No"| ContinueLoop["Continue to next item"]
    
    AddToDumps --> UpdateCount["Update dumps count"]
    UpdateCount --> ContinueLoop
    
    ContinueLoop --> LoopComplete{"Loop Complete?"}
    LoopComplete -->|"No"| LoopItems
    LoopComplete -->|"Yes"| CheckDumpsFound{"Dumps Found?"}
    
    CheckDumpsFound -->|"Yes"| DisplayPasswords["Display passwords section"]
    CheckDumpsFound -->|"No"| End["End Function"]
    
    DisplayPasswords --> ProcessDumpsList["Process each dump URL"]
    ProcessDumpsList --> SearchPattern["Search for email pattern"]
    SearchPattern --> DisplayMatches["Display matching passwords"]
    DisplayMatches --> End
```

Sources: [pwnedornot.py:240-306]()

### Domain-Related Functions

Three functions handle domain-related operations:

1. **domain_check()**: Checks if a specific domain has been breached
2. **domains_list()**: Lists all known breached domains
3. **breach_info()**: Gets detailed information about a specific breach

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant DomainCheck as "domain_check()"
    participant DomainsList as "domains_list()"
    participant BreachInfo as "breach_info()"
    participant HIBPAPI as "HIBP API"
    
    alt domain_check
        Main->>DomainCheck: Call with domain name
        DomainCheck->>HIBPAPI: Request domain breaches
        HIBPAPI->>DomainCheck: Return breach data
        DomainCheck->>Main: Display formatted results
    else domains_list
        Main->>DomainsList: Call for all domains
        DomainsList->>HIBPAPI: Request all breaches
        HIBPAPI->>DomainsList: Return all breach data
        DomainsList->>Main: Extract and display domains
    else breach_info
        Main->>BreachInfo: Call with breach name
        BreachInfo->>HIBPAPI: Request specific breach
        HIBPAPI->>BreachInfo: Return breach details
        BreachInfo->>Main: Display formatted info
    end
```

Sources: [pwnedornot.py:307-405]()

## API Response Handling

pwnedOrNot uses a structured approach to handle different API response status codes:

| Status Code | Description | Tool Behavior |
|-------------|-------------|--------------|
| 200 | OK | Processes result data for display |
| 400 | Bad request | Shows error message |
| 401 | Unauthorized | Shows API key error |
| 403 | Forbidden | Shows user agent error |
| 404 | Not pwned | Shows "not pwned" message |
| 429 | Rate limit | Waits and retries based on header |
| 503 | Service unavailable | Shows error message |

```mermaid
flowchart TD
    Start["API Response"] --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"200"| Success["Process success response"]
    StatusCheck -->|"404"| NotFound["Process 'not pwned' response"]
    StatusCheck -->|"429"| RateLimit["Handle rate limiting"]
    StatusCheck -->|"Other"| Error["Display error message"]
    
    RateLimit --> ExtractHeader["Extract 'Retry-After' header"]
    ExtractHeader --> Sleep["Sleep for specified duration"]
    Sleep --> RetryRequest["Retry the request"]
    
    Success --> End["Continue execution"]
    NotFound --> End
    Error --> End
    RetryRequest --> Start
```

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239]()

## Configuration Management

The tool manages its configuration through a JSON file stored in the user's home directory.

```mermaid
flowchart LR
    subgraph "Configuration System"
        ConfigFile["~/.config/pwnedornot/config.json"]
        ReadConfig["read_config()"]
        UserInput["User Input"]
        GlobalVars["Global Variables:
        - key
        - useragent"]
    end
    
    ConfigFile -->|"Read"| ReadConfig
    ReadConfig -->|"Missing Key"| UserInput
    UserInput -->|"New Key"| ConfigFile
    ReadConfig -->|"Set"| GlobalVars
    GlobalVars -->|"Used by"| APIRequests["All API Request Functions"]
```

Sources: [pwnedornot.py:88-107](), [pwnedornot.py:38-63]()

## Error Handling and Rate Limiting

The script incorporates robust error handling, particularly for API rate limiting:

```mermaid
flowchart TD
    Request["API Request"] --> Response{"Response Type"}
    
    Response -->|"Rate Limit (429)"| ExtractRetry["Extract 'Retry-After' value"]
    Response -->|"Other Error"| HandleError["Display appropriate error"]
    Response -->|"Success"| ProcessResponse["Process response data"]
    
    ExtractRetry --> Sleep["Sleep for specified duration"]
    Sleep --> RetryRequest["Retry original request"]
    
    HandleError --> End["End or continue based on context"]
    ProcessResponse --> End
    RetryRequest --> Request
```

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:240-306]()

## Integration Points

The core script integrates with several external systems and components:

1. **HaveIBeenPwned API**: Primary data source for breach information
2. **Pastebin**: Source for potential password dumps
3. **AdHocURLs**: Additional sources for password dumps
4. **Configuration System**: For storing and retrieving the API key
5. **File System**: For input and output file handling

```mermaid
graph TD
    subgraph "pwnedOrNot Core"
        Main["main()"]
        Check["check()"]
        FilteredCheck["filtered_check()"]
        Dump["dump()"]
        DomainCheck["domain_check()"]
        DomainsList["domains_list()"]
        BreachInfo["breach_info()"]
    end
    
    subgraph "External Services"
        HIBPAPI["HaveIBeenPwned API"]
        Pastebin["Pastebin.com"]
        AdHocURLs["AdHoc URLs"]
    end
    
    subgraph "Local System"
        Config["Configuration File"]
        InputFile["Input File"]
        OutputFile["Output File"]
    end
    
    Main --> Check
    Main --> FilteredCheck
    Main --> DomainCheck
    Main --> DomainsList
    Main --> BreachInfo
    
    Check --> HIBPAPI
    FilteredCheck --> HIBPAPI
    DomainCheck --> HIBPAPI
    DomainsList --> HIBPAPI
    BreachInfo --> HIBPAPI
    
    Check --> Dump
    FilteredCheck --> Dump
    
    Dump --> Pastebin
    Dump --> AdHocURLs
    
    Main --> Config
    Main --> InputFile
    Main --> OutputFile
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-306]()

## Summary

The core functionality of pwnedOrNot centers around its ability to query the HaveIBeenPwned API and process the responses to provide users with comprehensive information about data breaches affecting their email addresses or domains. The script employs a modular design with dedicated functions for different operations, robust error handling, and configurable options to customize the search process.

Sources: [pwnedornot.py]()

---

