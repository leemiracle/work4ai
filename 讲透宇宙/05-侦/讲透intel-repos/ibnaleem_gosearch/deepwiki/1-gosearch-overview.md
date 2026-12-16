<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 1 GoSearch Overview · fetched 2026-11-19 -->

# GoSearch Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



GoSearch is an Open Source Intelligence (OSINT) command-line tool designed to search for usernames across multiple websites and online services. It enables security researchers, investigators, and privacy-conscious individuals to quickly determine where a specific username has registered profiles online.

This document provides a high-level overview of the GoSearch system, explaining its core functionality and architecture. For installation and usage instructions, see [Installation and Usage](#1.1), and for detailed explanations of specific features, see [Key Features](#1.2).

## Purpose and Scope

GoSearch's primary purpose is to:

1. Search for a username across 200+ websites to identify existing profiles
2. Check credential breach databases through multiple security APIs
3. Verify if domains containing the username exist
4. Output results to both console and a text file

The tool is designed to be fast, accurate, and extensible, with configuration-driven detection strategies that eliminate the need for code changes when adding new websites to scan.

Sources: [gosearch.go:1-10](), [gosearch.go:810-867]()

## System Architecture

GoSearch employs a concurrent processing model to efficiently search across numerous websites simultaneously. The system is organized around several key components:

```mermaid
flowchart TD
    subgraph "Core Components"
        Main["main() function"]
        Search["Search() function"]
        HudsonRock["HudsonRock() function"]
        BreachDirectory["SearchBreachDirectory() function"]
        ProxyNova["SearchProxyNova() function"]
        Domains["SearchDomains() function"]
    end

    subgraph "Detection Strategies"
        RequestErrorCode["MakeRequestWithErrorCode()"]
        RequestErrorMsg["MakeRequestWithErrorMsg()"]
        RequestProfilePresence["MakeRequestWithProfilePresence()"]
        RequestResponseURL["MakeRequestWithResponseURL()"]
    end

    subgraph "Supporting Components"
        Config["Website Configurations\n(data.json)"]
        Helper["Helper Functions\n(BuildURL, WriteToFile, etc.)"]
    end

    Main --> |"Spawns concurrent processes"| Search
    Main --> |"Spawns concurrent processes"| HudsonRock
    Main --> |"Spawns concurrent processes"| BreachDirectory
    Main --> |"Spawns concurrent processes"| ProxyNova
    Main --> |"Spawns concurrent processes"| Domains
    
    Search --> |"Uses detection strategy"| RequestErrorCode
    Search --> |"Uses detection strategy"| RequestErrorMsg
    Search --> |"Uses detection strategy"| RequestProfilePresence
    Search --> |"Uses detection strategy"| RequestResponseURL
    
    Config --> |"Provides website data"| Search
    Helper --> RequestErrorCode
    Helper --> RequestErrorMsg
    Helper --> RequestProfilePresence
    Helper --> RequestResponseURL
```

Sources: [gosearch.go:770-802](), [gosearch.go:810-909]()

### Concurrency Model

GoSearch leverages Go's concurrency primitives to perform parallel requests, significantly improving performance when searching across many websites:

```mermaid
sequenceDiagram
    participant User
    participant main as "main() function"
    participant wg as "sync.WaitGroup"
    participant search as "Search() function"
    participant hr as "HudsonRock() function"
    participant bd as "SearchBreachDirectory() function"
    participant pn as "SearchProxyNova() function"
    participant ds as "SearchDomains() function"
    
    User->>main: Execute with username
    main->>main: Parse command-line flags
    main->>main: Initialize WaitGroup
    
    par Concurrent Operations
        main->>search: Go Search(wg)
        main->>hr: Go HudsonRock(wg)
        main->>bd: Go SearchBreachDirectory(wg)
        main->>pn: Go SearchProxyNova(wg)
        main->>ds: Go SearchDomains(wg)
    end
    
    search->>search: Process websites from data.json
    
    search-->>wg: Done
    hr-->>wg: Done
    bd-->>wg: Done
    pn-->>wg: Done
    ds-->>wg: Done
    
    main->>wg: Wait
    main->>User: Display results
```

Each major search function operates as a separate goroutine, allowing GoSearch to perform different types of searches simultaneously.

Sources: [gosearch.go:810-909](), [gosearch.go:10-11]()

## Data Structure

The core data configuration of GoSearch is stored in a `data.json` file containing details about the websites to search. Here's the structure of the website configurations:

```mermaid
classDiagram
    class Website {
        name: string
        base_url: string
        url_probe: string
        follow_redirects: bool
        errorType: string
        errorMsg: string
        errorCode: int
        response_url: string
        cookies: Cookie[]
    }
    
    class Cookie {
        name: string
        value: string
    }
    
    class Data {
        websites: Website[]
    }
    
    Data "1" -- "*" Website : contains
    Website "1" -- "*" Cookie : may have
```

The data.json file contains over 200 website configurations, each specifying how to detect if a username exists on that platform.

Sources: [gosearch.go:65-85](), [data.json:1-1924]()

## Detection Strategies

GoSearch employs several detection strategies to accurately determine if a username exists on a website:

| Strategy | Function | Description |
|----------|----------|-------------|
| Status Code | `MakeRequestWithErrorCode()` | Checks if HTTP status code differs from the expected error code |
| Error Message | `MakeRequestWithErrorMsg()` | Checks if an error message is present in the response body |
| Profile Presence | `MakeRequestWithProfilePresence()` | Checks if a specific profile indicator exists in the response |
| Response URL | `MakeRequestWithResponseURL()` | Checks if the final URL after redirects matches an expected pattern |

Each website in the `data.json` file specifies which detection strategy to use, allowing for flexibility in how profiles are detected across different platforms.

```mermaid
flowchart TD
    Start["Receive Username"]
    --> LoadConfig["Load Website Configurations"]
    --> Parallel["Start Parallel Searches"]
    
    Parallel --> WebCheck["Website Profile Checks"]
    Parallel --> HudsonRock["HudsonRock API Check"]
    Parallel --> BreachDir["BreachDirectory API Check"]
    Parallel --> ProxyNova["ProxyNova API Check"]
    Parallel --> Domains["Domain Name Checks"]
    
    WebCheck --> |"For each website"| SelectStrategy["Select Detection Strategy"]
    
    SelectStrategy --> |"errorMsg"| ErrorMsg["Check for Error Message"]
    SelectStrategy --> |"status_code"| StatusCode["Check HTTP Status Code"]
    SelectStrategy --> |"profilePresence"| ProfilePresence["Check for Profile Indicator"]
    SelectStrategy --> |"response_url"| ResponseURL["Check Final URL"]
    
    ErrorMsg --> Results["Collect Results"]
    StatusCode --> Results
    ProfilePresence --> Results
    ResponseURL --> Results
    
    HudsonRock --> Results
    BreachDir --> Results
    ProxyNova --> Results
    Domains --> Results
    
    Results --> Output["Output to Console and File"]
```

Sources: [gosearch.go:504-768](), [gosearch.go:770-802]()

## External API Integrations

GoSearch integrates with several external security services to provide comprehensive information about a username:

### HudsonRock Integration

Queries the HudsonRock API to check if the username is associated with a computer infected by info-stealer malware, providing details about compromised credentials.

Sources: [gosearch.go:173-279]()

### BreachDirectory Integration

Utilizes the BreachDirectory API to check if the username appears in known data breaches, providing information about compromised passwords.

Sources: [gosearch.go:425-463](), [gosearch.go:465-502]()

### ProxyNova Integration

Searches the ProxyNova API for any compromised passwords associated with the username.

Sources: [gosearch.go:371-423]()

## Domain Name Searching

GoSearch checks for domain names based on the username across multiple TLDs:

```mermaid
flowchart LR
    Username["Username Input"] --> BuildDomains["BuildDomains() Function"]
    BuildDomains --> |"Combines with TLDs"| DomainsList["Generated Domains List"]
    DomainsList --> SearchDomains["SearchDomains() Function"]
    SearchDomains --> |"HTTP Requests"| Results["Domain Availability Results"]
```

The system checks 27 different TLDs including `.com`, `.org`, `.net`, `.io`, etc., to determine if domains containing the username exist.

Sources: [gosearch.go:282-369]()

## Data Flow

The following diagram illustrates the overall data flow through the GoSearch system:

```mermaid
flowchart TD
    User["User Input (Username)"] --> CLI["Command Line Interface"]
    CLI --> Core["GoSearch Core Engine"]
    
    Core --> |"Fetch Configuration"| DataJSON["Remote data.json"]
    DataJSON --> |"Return Website Configs"| Core
    
    Core --> |"Spawn Goroutines"| WebsiteSearch["Website Profile Search"]
    Core --> |"Spawn Goroutines"| SecurityAPIs["Security API Checks"]
    Core --> |"Spawn Goroutines"| DomainSearch["Domain Name Search"]
    
    WebsiteSearch --> |"HTTP Requests"| Websites["200+ Websites"]
    SecurityAPIs --> |"API Requests"| ExternalAPIs["HudsonRock, BreachDirectory, ProxyNova"]
    DomainSearch --> |"DNS/HTTP Checks"| Domains["Domain Names with Username"]
    
    Websites --> |"Responses"| Results["Results Processing"]
    ExternalAPIs --> |"Responses"| Results
    Domains --> |"Responses"| Results
    
    Results --> ConsoleOutput["Console Output"]
    Results --> FileOutput["Text File Output (username.txt)"]
```

Sources: [gosearch.go:810-909](), [gosearch.go:155-167]()

## Command Line Interface

GoSearch provides a command-line interface with several options:

| Flag | Long Flag | Description |
|------|-----------|-------------|
| `-u` | `--username` | Specify the username to search |
| `-b` | `--breach-directory` | Provide an API key for BreachDirectory integration |
| | `--no-false-positives` | Skip showing results that couldn't be verified |

The tool provides colorized output in the terminal and creates a text file with the same results named after the username.

Sources: [gosearch.go:810-834](), [gosearch.go:851-861]()

## Summary

GoSearch is a powerful OSINT tool for username reconnaissance across the web. Its key strengths include:

1. **Extensible Configuration**: The configuration-driven approach allows for easy addition of new websites without code changes
2. **Multiple Detection Strategies**: Different detection methods ensure accurate results across various website behaviors
3. **Concurrent Processing**: Go's goroutines provide excellent performance for parallel searches
4. **Comprehensive Coverage**: Integration with security APIs and domain checking provides a complete picture of a username's online presence

For detailed information about using GoSearch, see [Installation and Usage](#1.1).

Sources: [gosearch.go:1-909](), [data.json:1-1924]()

---

