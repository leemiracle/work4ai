<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 3 Core Concepts · fetched 2026-11-19 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



This page explains the fundamental concepts and components of h8mail, providing a technical overview of how the system works. It covers the core architecture, data flow, and key classes that power h8mail's email breach hunting capabilities. For specific installation instructions, see [Installation](#2), and for detailed command line usage, see [Command Line Interface](#4).

## System Overview

h8mail is an email OSINT and breach hunting tool that searches for compromised credentials across multiple data sources. The system consists of several key components that work together to provide comprehensive breach information for target emails or other identifiers.

```mermaid
graph TD
    Input["User Input"] -->|"targets, URLs, files"| Parser["Argument Parser"]
    Parser --> Runner["h8mail Runner"]
    Runner --> TargetFactory["Target Factory"]
    TargetFactory -->|"creates"| Target["Target Objects"]
    
    Target -->|"query"| ExternalAPIs["External API Services"]
    Target -->|"query"| LocalSearch["Local Search"]
    
    ExternalAPIs -->|"results"| Target
    LocalSearch -->|"results"| Target
    
    Target -->|"aggregated data"| Results["Results"]
    Results --> OutputFormats["Output Formats"]
    
    subgraph "Data Sources"
        ExternalAPIs
        LocalFiles["Local Breach Files"]
        BreachComp["Breach Compilation"]
    end
    
    subgraph "Output Formats"
        Console["Console Output"]
        CSV["CSV Export"]
        JSON["JSON Export"]
    end
    
    LocalSearch --> LocalFiles
    LocalSearch --> BreachComp
    
    OutputFormats --> Console
    OutputFormats --> CSV
    OutputFormats --> JSON
    
    Target -->|"related emails"| Chase["Chase System"]
    Chase -->|"new targets"| TargetFactory
```

Sources: [h8mail/utils/run.py:131-227](), [h8mail/utils/classes.py:35-103]()

## Target System

The Target System is the core of h8mail, responsible for processing individual email addresses or other identifiers and querying various data sources for breach information.

### Target Class

The `target` class is the main class used to create and follow breach data for each input target. It manages API requests, stores found data, and keeps track of compromised credential counts.

```mermaid
classDiagram
    class target {
        +String target_data
        +Int pwned
        +List data
        +Dict headers
        +Boolean debug
        +make_request()
        +get_hibp3()
        +get_scylla()
        +get_hunterio_public()
        +get_hunterio_private()
        +get_intelx()
        +get_emailrepio()
        +get_snusbase()
        +get_leaklookup_pub()
        +get_leaklookup_priv()
        +get_dehashed()
        +get_breachdirectory()
        +not_exists()
    }
```

Sources: [h8mail/utils/classes.py:35-103](), [h8mail/utils/classes.py:113-900]()

### Target Factory

The Target Factory creates `target` objects for each user input and initiates the appropriate API requests based on user configuration. This function:

1. Receives a list of email targets and user arguments
2. Fetches API keys from config files or command line
3. Creates a `target` object for each target
4. Executes appropriate methods on each target based on available API keys
5. Handles chasing logic for discovering related emails

```mermaid
flowchart TD
    Init["Initialize Targets"] -->|"remove duplicates"| GetConfig["Get API Keys"]
    GetConfig --> TargetLoop["Process Each Target"]
    
    subgraph "Target Processing"
        TargetLoop --> CreateTarget["Create target Object"]
        CreateTarget --> DefaultChecks["Perform Default Checks"]
        DefaultChecks --> APIChecks["Perform API-Key Specific Checks"]
        APIChecks --> ChaseCheck["Chase Related Emails?"]
        ChaseCheck -->|"Yes"| ChaseEmails["Find & Process Related Emails"]
        ChaseCheck -->|"No"| FinishTarget["Add to Finished Targets"]
        ChaseEmails --> FinishTarget
    end
    
    TargetLoop -->|"all targets processed"| ReturnTargets["Return Processed Targets"]
```

Sources: [h8mail/utils/run.py:33-128]()

## Data Sources

h8mail queries multiple data sources to find breach information for targets. These sources can be categorized into external APIs and local breach data.

### External API Services

h8mail supports various external API services that provide breach information:

| Service | API Method | Purpose | Key Required |
|---------|------------|---------|--------------|
| HaveIBeenPwned (v3) | `get_hibp3()` | Email breach data | Yes |
| Hunter.io | `get_hunterio_public()` / `get_hunterio_private()` | Related emails | Public: No, Private: Yes |
| Emailrep.io | `get_emailrepio()` | Email reputation | Optional |
| Snusbase | `get_snusbase()` | Cleartext passwords, hashes | Yes |
| Leak-Lookup | `get_leaklookup_pub()` / `get_leaklookup_priv()` | Breach data | Yes |
| Scylla.so | `get_scylla()` | Breach data | No |
| Dehashed | `get_dehashed()` | Comprehensive breach data | Yes |
| IntelX.io | `get_intelx()` | Comprehensive breach data | Yes |
| BreachDirectory.org | `get_breachdirectory()` | Breach data | Yes |

Sources: [h8mail/utils/classes.py:113-900](), [h8mail/utils/run.py:76-116]()

### Local Breach Data

h8mail can search through local breach files for target information:

```mermaid
graph LR
    BreachInput["Breach Input"]
    
    BreachInput --> TextFiles["Plain Text Files"]
    BreachInput --> GZipFiles["GZip Compressed Files"]
    BreachInput --> BreachComp["Breach Compilation"]
    
    TextFiles -->|"local_search()"| Targets["Target Objects"]
    GZipFiles -->|"local_gzip_search()"| Targets
    BreachComp -->|"breachcomp_check()"| Targets
    
    subgraph "Local Breach Target"
        LBT["local_breach_target Class"]
        LBT --> |"target"| TargetData["Target Data"]
        LBT --> |"filepath"| FilePath["File Path"]
        LBT --> |"line"| Line["Line Number"]
        LBT --> |"content"| Content["Breach Content"]
    end
    
    TextFiles --> LBT
    GZipFiles --> LBT
```

Sources: [h8mail/utils/classes.py:13-32](), [h8mail/utils/run.py:194-218]()

### Local Breach Target

The `local_breach_target` class is used when performing local file searches. This class stores found data to be later appended to the existing target objects.

```mermaid
classDiagram
    class local_breach_target {
        +String target
        +String filepath
        +Int line
        +String content
        +dump()
    }
```

Sources: [h8mail/utils/classes.py:13-32]()

## Request System

The request system in h8mail is responsible for making HTTP requests to the various API endpoints and handling the responses. It's implemented in the `make_request` method of the `target` class.

```mermaid
flowchart TD
    MakeRequest["make_request()"] -->|"Prepare request"| SendRequest["Send HTTP Request"]
    SendRequest --> HandleResponse["Handle Response"]
    HandleResponse -->|"Success"| ProcessData["Process Data"]
    HandleResponse -->|"Error"| LogError["Log Error"]
    
    subgraph "Request Parameters"
        URL["URL"]
        Method["Method (GET/POST)"]
        Headers["Headers (User-Agent)"]
        Timeout["Timeout"]
        Data["Request Data"]
        Auth["Authentication"]
    end
    
    URL --> MakeRequest
    Method --> MakeRequest
    Headers --> MakeRequest
    Timeout --> MakeRequest
    Data --> MakeRequest
    Auth --> MakeRequest
    
    ProcessData --> TargetData["Update Target Data"]
```

Sources: [h8mail/utils/classes.py:67-111]()

## Chase System

The Chase System is a feature that allows h8mail to discover and follow related email addresses found during the search process. This creates a feedback loop that can uncover additional breached accounts.

```mermaid
flowchart TD
    Target["Target Email"] --> Process["Process Target"]
    Process -->|"Find related emails"| RelatedEmails["Related Emails"]
    RelatedEmails -->|"Chase limit > 0"| NewTargets["Add as New Targets"]
    NewTargets --> TargetFactory["Target Factory"]
    TargetFactory --> Process
    
    subgraph "Chase Sources"
        Hunter["Hunter.io API"]
        Emailrep["Emailrep.io"]
        Snusbase["Snusbase"]
        LeakLookup["Leak-Lookup"]
    end
    
    Hunter --> RelatedEmails
    Emailrep --> RelatedEmails
    Snusbase --> RelatedEmails
    LeakLookup --> RelatedEmails
    
    Process -->|"Chase limit = 0"| FinishTarget["Finish Target Processing"]
```

Sources: [h8mail/utils/run.py:119-126]()

## Output System

The Output System in h8mail is responsible for presenting the results of the breach search to the user. Results can be displayed in the console and optionally exported to CSV or JSON formats.

```mermaid
flowchart TD
    BreachedTargets["Breached Targets"] --> PrintResults["print_results()"]
    PrintResults --> Console["Console Output"]
    
    BreachedTargets --> OutputCheck["Check Output Options"]
    OutputCheck -->|"CSV requested"| SaveCSV["save_results_csv()"]
    OutputCheck -->|"JSON requested"| SaveJSON["save_results_json()"]
    
    SaveCSV --> CSVFile["CSV File"]
    SaveJSON --> JSONFile["JSON File"]
    
    BreachedTargets --> PrintSummary["print_summary()"]
    PrintSummary --> SummaryOutput["Summary Statistics"]
```

Target data structure in the output:

| Field | Description |
|-------|-------------|
| `target` | The email or identifier being searched |
| `pwned` | Count of breach occurrences found |
| `data` | List of tuples containing (source, data) |

Sources: [h8mail/utils/run.py:220-226]()

## Data Flow

This diagram illustrates the complete data flow through the h8mail system, from user input to output presentation:

```mermaid
flowchart TD
    UserInput["User Input"] -->|"parse_args()"| ParsedArgs["Parsed Arguments"]
    ParsedArgs --> ProcessTargets["Process Targets"]
    
    subgraph "Target Processing"
        ProcessTargets --> ExtractEmails["Extract Emails"]
        ExtractEmails --> DeduplicateTargets["Deduplicate Targets"]
        DeduplicateTargets --> TargetFactory["target_factory()"]
        TargetFactory --> BreachedTargets["Breached Targets"]
    end
    
    BreachedTargets --> LocalBreachCheck["Check Local Breaches"]
    
    subgraph "Local Breach Processing"
        LocalBreachCheck -->|"--bc-path"| BreachComp["breachcomp_check()"]
        LocalBreachCheck -->|"--local-breach"| LocalSearch["local_search()"]
        LocalBreachCheck -->|"--gzip"| GzipSearch["local_gzip_search()"]
    end
    
    LocalBreachCheck --> FinalizeResults["Finalize Results"]
    FinalizeResults --> OutputResults["Output Results"]
    
    subgraph "Output Processing"
        OutputResults --> PrintConsole["Print to Console"]
        OutputResults -->|"--output"| SaveCSV["Save to CSV"]
        OutputResults -->|"--json"| SaveJSON["Save to JSON"]
    end
```

Sources: [h8mail/utils/run.py:131-227]()

## Key Configuration Concepts

h8mail's behavior can be customized through various configuration options:

1. **API Keys**: Required for most external services, can be provided via config file or command line
2. **Query Types**: Supports different types of queries (email, username, password, ip, hash, domain)
3. **Output Control**: Options for formatting output and hiding sensitive data
4. **Search Options**: Controls for local breach searches and processing methods
5. **Chase Settings**: Configuration for following related emails

```mermaid
graph TD
    Config["Configuration Options"]
    
    Config --> APIConfig["API Configuration"]
    Config --> QueryConfig["Query Configuration"]
    Config --> OutputConfig["Output Configuration"]
    Config --> SearchConfig["Search Configuration"]
    Config --> ChaseConfig["Chase Configuration"]
    
    APIConfig --> ConfigFile["Configuration File"]
    APIConfig --> CLIKeys["Command Line Keys"]
    
    QueryConfig --> EmailQuery["Email Query"]
    QueryConfig --> CustomQuery["Custom Query"]
    QueryConfig --> LooseSearch["Loose Search"]
    
    OutputConfig --> ConsoleOutput["Console Output"]
    OutputConfig --> CSVOutput["CSV Output"]
    OutputConfig --> JSONOutput["JSON Output"]
    OutputConfig --> HidePasswords["Hide Passwords"]
    
    SearchConfig --> LocalBreaches["Local Breaches"]
    SearchConfig --> GzipBreaches["Gzip Breaches"]
    SearchConfig --> BreachComp["Breach Compilation"]
    SearchConfig --> SingleFile["Single File Mode"]
    
    ChaseConfig --> ChaseLimit["Chase Limit"]
    ChaseConfig --> PowerChase["Power Chase"]
```

Sources: [h8mail/utils/run.py:228-356]()

## Summary

h8mail's architecture is built around several core concepts:

1. **The Target System**: Processes individual targets (emails, usernames, etc.) through the `target` class
2. **Data Sources**: Queries both external APIs and local breach files for information
3. **Request System**: Handles HTTP requests to various services through `make_request()`
4. **Chase System**: Discovers and follows related email addresses
5. **Output System**: Presents results in console, CSV, or JSON formats

These components work together to provide a comprehensive breach hunting tool that can search multiple sources and present useful results to security researchers.

Sources: [h8mail/utils/run.py:131-227](), [h8mail/utils/classes.py:35-103]()

---

