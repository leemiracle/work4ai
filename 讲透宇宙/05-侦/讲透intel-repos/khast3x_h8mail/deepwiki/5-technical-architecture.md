<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 5 Technical Architecture · fetched 2026-11-19 -->

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/helpers.py](h8mail/utils/helpers.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



This document provides an in-depth explanation of h8mail's internal architecture and design. It covers the core components that make up the system, their interactions, and implementation details for developers and technical users.

For information about using h8mail, see the [Command Line Interface](#4) page. For details on specific data sources, see the [Data Sources](#3.2) page.

## System Overview

h8mail is an email OSINT (Open Source Intelligence) and breach hunting tool designed to discover compromised credentials by querying various data sources. The system follows a modular architecture with distinct components handling different aspects of the investigation process.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Processing"
        Runner["h8mail Runner"]
        TargetFactory["Target Factory"]
        Target["Target Class"]
    end
    
    subgraph "Search Systems"
        APISystem["API Integration System"]
        LocalSystem["Local Search System"]
        ChaseSystem["Chase System"]
    end
    
    subgraph "Output Systems"
        ResultsPrinter["Results Printer"]
        CSVExport["CSV Export"]
        JSONExport["JSON Export"]
    end
    
    CLI --> Runner
    Runner --> TargetFactory
    TargetFactory --> Target
    Target --> APISystem
    Runner --> LocalSystem
    Target --> ChaseSystem
    ChaseSystem --> TargetFactory
    Target --> ResultsPrinter
    ResultsPrinter --> CSVExport
    ResultsPrinter --> JSONExport
```

Sources: [h8mail/utils/run.py:30-131](), [h8mail/utils/classes.py:35-41]()

## Core Components

### Runner System

The Runner system orchestrates the overall process flow and serves as the central coordination point. It's primarily implemented in the `h8mail()` and `target_factory()` functions.

The `h8mail()` function:
- Processes command-line arguments
- Manages target extraction from various inputs (direct emails, files, URLs)
- Initiates the target factory process
- Handles local breach searches
- Coordinates the output of results

The `target_factory()` function:
- Creates target objects for each input
- Fetches API configuration
- Initiates API queries based on available keys
- Handles chase functionality (searching for related emails)

```mermaid
flowchart TD
    h8mail["h8mail() Function"] -->|"Process Arguments"| ParseTargets["Parse Targets"]
    ParseTargets -->|"Email List"| TargetFactory["target_factory() Function"]
    
    TargetFactory -->|"Get API Keys"| ConfigLoader["get_config_from_file()"]
    TargetFactory -->|"For Each Target"| CreateTarget["Create Target Object"]
    
    CreateTarget -->|"If API Keys Available"| QueryAPIs["Query Available APIs"]
    CreateTarget -->|"If scylla online"| QueryScylla["Query Scylla"]
    
    TargetFactory -->|"If Chase Enabled"| ChaseEmails["Chase Related Emails"]
    ChaseEmails -->|"New Targets"| TargetFactory
    
    h8mail -->|"If Local Sources"| LocalSearch["Local Breach Search"]
    h8mail -->|"If BC Path"| BreachComp["Breach Compilation Check"]
    
    QueryAPIs -->|"Results"| TargetResults["Target Results"]
    QueryScylla -->|"Results"| TargetResults
    LocalSearch -->|"Results"| LocalResults["Local Breach Results"]
    BreachComp -->|"Results"| BreachCompResults["Breach Comp Results"]
    
    LocalResults -->|"Convert"| TargetResults
    BreachCompResults -->|"Convert"| TargetResults
    
    TargetResults -->|"Print"| PrintResults["Print Results"]
    PrintResults -->|"If Output File"| CSVOutput["Save CSV"]
    PrintResults -->|"If JSON Output"| JSONOutput["Save JSON"]
```

Sources: [h8mail/utils/run.py:131-226](), [h8mail/utils/run.py:33-128]()

### Target Class

The `target` class is the core data structure in h8mail. It represents an entity being investigated (typically an email address) and stores all discovered data. The class is implemented with numerous methods to query different data sources.

Key attributes of the `target` class:
- `target`: The email or entity being investigated
- `pwned`: A counter tracking the number of breaches found
- `data`: A list storing all the found data pairs (source, information)
- `headers`: HTTP headers for API requests
- `debug`: Flag for enabling detailed debug output

```mermaid
classDiagram
    class target {
        +String target
        +Integer pwned
        +List~Tuple~ data
        +Dictionary headers
        +Boolean debug
        +make_request(url, method, params, etc)
        +not_exists(pattern)
        +get_hibp3(api_key)
        +get_emailrepio(api_key)
        +get_scylla(user_query)
        +get_hunterio_public()
        +get_hunterio_private(api_key)
        +get_snusbase(api_url, api_key, user_query)
        +get_leaklookup_pub(api_key)
        +get_leaklookup_priv(api_key, user_query)
        +get_dehashed(api_email, api_key, user_query)
        +get_breachdirectory(user, passw, user_query)
    }
    
    class local_breach_target {
        +String target
        +String filepath
        +Integer line
        +String content
        +dump()
    }
```

Sources: [h8mail/utils/classes.py:35-900](), [h8mail/utils/classes.py:13-32]()

## API Integration System

The API Integration System enables h8mail to query various external breach databases and OSINT services. Each API service has a dedicated method in the `target` class that handles authentication, request formation, response parsing, and data extraction.

### API Request Architecture

```mermaid
graph TD
    subgraph "Target Class"
        make_request["make_request() Method"]
        
        hibp["get_hibp3()"]
        emailrep["get_emailrepio()"]
        scylla["get_scylla()"]
        hunterio_pub["get_hunterio_public()"]
        hunterio_priv["get_hunterio_private()"]
        snusbase["get_snusbase()"]
        leaklookup_pub["get_leaklookup_pub()"]
        leaklookup_priv["get_leaklookup_priv()"]
        dehashed["get_dehashed()"]
        breachdirectory["get_breachdirectory()"]
        intelx["get_intelx()"]
    end
    
    hibp --> make_request
    emailrep --> make_request
    scylla --> make_request
    hunterio_pub --> make_request
    hunterio_priv --> make_request
    snusbase --> make_request
    leaklookup_pub --> make_request
    leaklookup_priv --> make_request
    dehashed --> make_request
    breachdirectory --> make_request
    
    make_request --> ExternalAPIs["External API Services"]
    
    subgraph "Configuration"
        ConfigFile["Configuration File"]
        CLIKeys["Command Line API Keys"]
    end
    
    ConfigFile --> APIKeys["API Keys"]
    CLIKeys --> APIKeys
    APIKeys --> hibp
    APIKeys --> emailrep
    APIKeys --> hunterio_priv
    APIKeys --> snusbase
    APIKeys --> leaklookup_pub
    APIKeys --> leaklookup_priv
    APIKeys --> dehashed
    APIKeys --> breachdirectory
    APIKeys --> intelx
```

The `make_request()` method provides a standardized interface for all API calls, handling common HTTP operations like:
- Setting appropriate headers
- Managing timeouts and redirects
- Error handling
- Debug output when enabled

All API methods follow a similar pattern:
1. Log the attempt to query the service
2. Construct the appropriate request URL and parameters
3. Make the API request via `make_request()`
4. Parse the response JSON
5. Extract relevant data and add it to the target's `data` list
6. Increment the `pwned` counter when breaches are found

Sources: [h8mail/utils/classes.py:67-111](), [h8mail/utils/classes.py:114-193](), [h8mail/utils/classes.py:279-358]()

### API Configuration

API keys are managed through a configuration system that supports:
1. Configuration files specified with `-c/--config`
2. Direct command-line API keys with `-k/--apikey`

The `get_config_from_file()` function in `helpers.py` reads these configurations and creates a dictionary of available API keys, which is then passed to the target factory.

Sources: [h8mail/utils/helpers.py:116-148](), [h8mail/utils/run.py:43-44]()

## Local Search System

The Local Search System allows h8mail to search through local breach files for target information. It supports multiple file formats and search modes:

1. Plain text files (`-lb/--local-breach`)
2. Gzip compressed files (`-gz/--gzip`)
3. Breach Compilation format (`-bc/--breachcomp`)

```mermaid
flowchart TD
    subgraph "Local Search Entry Points"
        local_search["local_search()"]
        local_gzip_search["local_gzip_search()"]
        breachcomp_check["breachcomp_check()"]
    end
    
    subgraph "File Operations"
        find_files["find_files()"]
        local_search_single["local_search_single()"]
        local_search_single_gzip["local_search_single_gzip()"]
    end
    
    subgraph "Processing Modes"
        single_file["Single File Mode"]
        multi_process["Multi-Process Mode"]
    end
    
    subgraph "Results Handling"
        local_breach_target["local_breach_target Objects"]
        local_to_targets["local_to_targets()"]
    end
    
    h8mail["h8mail() Function"] --> find_files
    find_files -->|"Text Files"| local_search
    find_files -->|"Gzip Files"| local_gzip_search
    h8mail -->|"BC Path"| breachcomp_check
    
    local_search -->|"If --single-file"| local_search_single
    local_search -->|"Otherwise"| multi_process
    
    local_gzip_search -->|"If --single-file"| local_search_single_gzip
    local_gzip_search -->|"Otherwise"| multi_process
    
    local_search_single --> local_breach_target
    multi_process --> local_breach_target
    local_search_single_gzip --> local_breach_target
    breachcomp_check -->|"Direct"| target_data["Target data"]
    
    local_breach_target --> local_to_targets
    local_to_targets --> target_data
```

The system supports both single-file mode (for better progress visibility) and multi-process mode (for performance) when searching through breach files.

Local search results are collected in `local_breach_target` objects which are later converted to format compatible with the main target objects using the `local_to_targets()` function.

Sources: [h8mail/utils/run.py:191-218](), [h8mail/utils/helpers.py:15-37](), [h8mail/utils/classes.py:13-32]()

## Chase System

The Chase System is an advanced feature that allows h8mail to discover related email addresses from initial targets. This creates a recursive search capability to uncover connected compromised accounts.

```mermaid
flowchart TD
    subgraph "Chase System"
        chase["chase() Function"]
        
        subgraph "Data Sources"
            hunter_related["Hunter.io Related Emails"]
            emailrep_related["EmailRep Related Profiles"]
            snusbase_related["Snusbase Related Emails"]
            leaklookup_related["Leak-Lookup Related Emails"]
        end
    end
    
    target_factory["target_factory() Function"] -->|"Process Target"| target["Target Object"]
    target -->|"If Chase Enabled"| chase
    
    chase --> hunter_related
    chase --> emailrep_related
    chase --> snusbase_related
    chase --> leaklookup_related
    
    hunter_related -->|"Collect"| related_emails["Related Emails List"]
    emailrep_related -->|"Collect"| related_emails
    snusbase_related -->|"Collect"| related_emails
    leaklookup_related -->|"Collect"| related_emails
    
    related_emails -->|"Recursive Call"| target_factory
```

Chase can operate in two modes:
1. Standard chase (`-ch/--chase`): Limited to Hunter.io related emails
2. Power chase (`--power-chase`): Searches for related emails across all API services

The chase depth is controlled by the chase limit parameter, which decrements with each recursive call to prevent endless searching.

Sources: [h8mail/utils/run.py:119-127](), [h8mail/utils/chase.py]()

## Data Flow Architecture

This diagram illustrates the complete flow of data through the h8mail system:

```mermaid
flowchart TD
    UserInput["User Input"] -->|"CLI Arguments"| ArgumentParser["Argument Parser"]
    ArgumentParser -->|"Parsed Args"| Runner["h8mail Runner"]
    
    Runner -->|"Extract"| InputTargets["Input Targets"]
    InputTargets -->|"Email List"| TargetFactory["Target Factory"]
    
    ConfigFiles["Config Files"] -->|"Load"| APIConfig["API Configuration"]
    CLIKeys["CLI API Keys"] -->|"Parse"| APIConfig
    APIConfig -->|"Pass to"| TargetFactory
    
    TargetFactory -->|"Create"| TargetObjects["Target Objects"]
    
    subgraph "API Processing"
        TargetObjects -->|"Query"| APIServices["External API Services"]
        APIServices -->|"Results"| TargetData["Target Data"]
    end
    
    subgraph "Local Processing"
        Runner -->|"Identify"| LocalFiles["Local Breach Files"]
        LocalFiles -->|"Search"| LocalSearch["Local Search System"]
        LocalSearch -->|"Results"| LocalFindings["Local Breach Findings"]
        LocalFindings -->|"Convert"| TargetData
    end
    
    subgraph "Chase Processing"
        TargetData -->|"Extract Related"| ChaseSystem["Chase System"]
        ChaseSystem -->|"New Targets"| TargetFactory
    end
    
    TargetData -->|"Format"| ResultsOutput["Results Output"]
    
    ResultsOutput -->|"Display"| ConsoleOutput["Console Output"]
    ResultsOutput -->|"Write"| CSVExport["CSV Export"]
    ResultsOutput -->|"Write"| JSONExport["JSON Export"]
```

Sources: [h8mail/utils/run.py:131-226](), [h8mail/utils/helpers.py:151-168](), [h8mail/utils/print_json.py]()

## Command Line Parser Architecture

The h8mail system uses argparse to process command-line arguments. The parser is configured with various argument groups that control different aspects of the system:

```mermaid
graph TD
    subgraph "Argument Parser"
        Parser["ArgumentParser"]
        
        subgraph "Target Options"
            Targets["-t/--targets"]
            URLs["-u/--url"]
            Query["-q/--custom-query"]
            Loose["--loose"]
        end
        
        subgraph "API Options"
            Config["-c/--config"]
            APIKey["-k/--apikey"]
            SkipDefaults["-sk/--skip-defaults"]
        end
        
        subgraph "Output Options"
            Output["-o/--output"]
            JSON["-j/--json"]
            Hide["--hide"]
        end
        
        subgraph "Search Options"
            BreachComp["-bc/--breachcomp"]
            LocalBreach["-lb/--local-breach"]
            Gzip["-gz/--gzip"]
            SingleFile["-sf/--single-file"]
        end
        
        subgraph "Misc Options"
            Chase["-ch/--chase"]
            PowerChase["--power-chase"]
            Debug["--debug"]
            GenConfig["-g/--gen-config"]
        end
    end
    
    Parser --> UserArgs["User Arguments"]
    UserArgs --> Runner["h8mail Runner"]
```

Sources: [h8mail/utils/run.py:228-358]()

## Component Interactions

The interactions between h8mail components follow a well-defined flow that makes the system modular and extensible:

1. The command-line interface parses user arguments to determine targets and search options
2. The h8mail runner coordinates the overall process
3. The target factory creates and processes target objects
4. Each target queries configured API services
5. Local search systems process breach files for matches
6. The chase system finds and adds related targets
7. Results are collected, formatted, and output

This modular design allows for easy extension with new data sources or output formats, as each component has a clear, focused responsibility.

## API Integration Table

The following table shows the mapping between API endpoints and the methods that handle them:

| API Service | Target Class Method | Configuration Key | Query Types |
|-------------|---------------------|------------------|-------------|
| HaveIBeenPwned v3 | `get_hibp3()` | `hibp` | email |
| EmailRep.io | `get_emailrepio()` | `emailrep` | email |
| Hunter.io (public) | `get_hunterio_public()` | - | email |
| Hunter.io (private) | `get_hunterio_private()` | `hunterio` | email |
| Snusbase | `get_snusbase()` | `snusbase_token`, `snusbase_url` | email, username, password, hash, ip, domain |
| Leak-Lookup (public) | `get_leaklookup_pub()` | `leak-lookup_pub` | email |
| Leak-Lookup (private) | `get_leaklookup_priv()` | `leak-lookup_priv` | email, username, password, ip, domain |
| WeLeakInfo (public) | `get_weleakinfo_pub()` | `weleakinfo_pub` | email |
| WeLeakInfo (private) | `get_weleakinfo_priv()` | `weleakinfo_priv` | email, username, password, hash, ip, domain |
| Dehashed | `get_dehashed()` | `dehashed_key`, `dehashed_email` | email, username, password, hash, ip, domain |
| BreachDirectory.org | `get_breachdirectory()` | `breachdirectory_user`, `breachdirectory_pass` | email, username, password, domain |
| Scylla.so | `get_scylla()` | - | email, username, password, hash, ip, domain |
| IntelX.io | `get_intelx()` | `intelx_key`, `intelx_maxfile` | email |

Sources: [h8mail/utils/classes.py:114-900](), [h8mail/utils/run.py:77-116]()

## Extensibility

h8mail's architecture is designed to be easily extensible:

1. **Adding a new API service**: Create a new method in the `target` class that follows the existing pattern, then add it to the `target_factory` function.

2. **Adding a new search type**: Implement a new search function, then add it to the h8mail function's processing logic.

3. **Adding a new output format**: Create a new formatting function and add it to the output handling section of the h8mail function.

This modular approach ensures that h8mail can be readily adapted to new data sources and requirements.

For more specific implementation details about individual components, see:
- [API Integration System](#5.1)
- [Local Search System](#5.2)
- [Chase System](#5.3)

---

