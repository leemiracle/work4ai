# Page: GoSearch Overview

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

# Page: Installation and Usage

# Installation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [gosearch.go](gosearch.go)

</details>



This page provides detailed instructions for installing GoSearch and using its command-line interface. GoSearch is an Open Source Intelligence (OSINT) command-line tool that searches for usernames across multiple websites and online services to gather intelligence about potential online presence and security breaches.

For information about the general capabilities of GoSearch, see [GoSearch Overview](#1) and [Key Features](#1.2).

## Installation

GoSearch is written in Go and requires Go 1.24.1 or later to install and run.

### Prerequisites

- Go 1.24.1 or later
- Git (for cloning the repository)

### Installation Methods

There are two main methods to install GoSearch:

#### Method 1: Clone and Build from Source

```bash
# Clone the repository
git clone https://github.com/ibnaleem/gosearch.git

# Navigate to the repository directory
cd gosearch

# Build the executable
go build
```

#### Method 2: Using `go install`

```bash
go install github.com/ibnaleem/gosearch@latest
```

### Installation Workflow

```mermaid
flowchart TD
    A["Check Prerequisites"] --> B{"Go ≥ 1.24.1 installed?"}
    B -->|Yes| C["Choose Installation Method"]
    B -->|No| D["Install Go from golang.org"]
    D --> C
    C --> E["Method 1: Clone & Build"]
    C --> F["Method 2: go install"]
    E --> G["git clone repository"]
    G --> H["cd gosearch"]
    H --> I["go build"]
    F --> J["go install github.com/ibnaleem/gosearch@latest"]
    I --> K["./gosearch executable created"]
    J --> L["gosearch added to PATH"]
    K --> M["Ready to use"]
    L --> M
```

Sources: [go.mod:1-21](), [gosearch.go:1-49]()

## Usage

GoSearch requires a username to search for and offers several optional parameters to customize the search.

### Basic Command Syntax

```bash
gosearch -u <username>
```

### Command-Line Options

| Option | Long Form | Description | Required | Example |
|--------|-----------|-------------|----------|---------|
| `-u` | `--username` | Username to search | Yes | `-u johndoe` |
| N/A | `--no-false-positives` | Do not show potential false positives | No | `--no-false-positives` |
| `-b` | `--breach-directory` | Search BreachDirectory with API key | No | `-b your_api_key` |

Sources: [gosearch.go:810-833]()

### Usage Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "gosearch CLI"
    participant Core as "Search Functions"
    participant Output as "Results Output"
    
    User->>CLI: Run gosearch with username
    CLI->>CLI: Parse command-line flags
    CLI->>CLI: Validate username
    CLI->>Core: Initialize search with parameters
    
    par Concurrent Searches
        Core->>Core: Website Profile Search
        Core->>Core: HudsonRock Search
        Core->>Core: ProxyNova Search
        Core->>Core: Domain Search
        Note over Core: Breach Directory search if API key provided
    end
    
    Core->>Output: Collect and format results
    Output->>User: Display results in terminal
    Output->>User: Write results to username.txt
```

Sources: [gosearch.go:810-909]()

## Input and Output

### Input Requirements

GoSearch requires a username input which is used to search across various platforms. The tool does not require authentication except for the BreachDirectory API, which requires an API key for access.

### Output Format

GoSearch provides output in two formats:

1. **Terminal Output**: Results are displayed in real-time in the terminal with color-coding:
   - Green: Confirmed profile found
   - Yellow: Uncertain results (potential false positives)
   - Red: Negative results or security concerns found

2. **Text File Output**: Results are also saved to a text file named after the searched username (e.g., `johndoe.txt`).

```mermaid
graph LR
    A["gosearch Command"] --> B["GoSearch Core Processing"]
    B --> C["Results Generation"]
    C --> D["Terminal Output"]
    C --> E["File Output (username.txt)"]
    
    subgraph "Input"
        A
    end
    
    subgraph "Processing"
        B
    end
    
    subgraph "Output"
        C
        D
        E
    end
```

Sources: [gosearch.go:155-167](), [gosearch.go:902-908]()

## Detailed Command-Line Options

### Username Parameter (Required)

The username parameter specifies the account name to search for across various platforms. This is the primary input for GoSearch.

```bash
gosearch -u johndoe
# OR
gosearch --username johndoe
# OR (legacy position-based parameter)
gosearch johndoe
```

Sources: [gosearch.go:814-833]()

### No False Positives Option

GoSearch can sometimes return uncertain results that may be false positives. Use this flag to hide these results:

```bash
gosearch -u johndoe --no-false-positives
```

When enabled, GoSearch will only display results that it has high confidence in, filtering out potential false positives that are marked with yellow "[?]" indicators.

Sources: [gosearch.go:816](), [gosearch.go:851-861]()

### Breach Directory API Key

To enable searching through the BreachDirectory database for compromised credentials, provide an API key:

```bash
gosearch -u johndoe -b your_api_key
# OR
gosearch -u johndoe --breach-directory your_api_key
```

This integration allows GoSearch to check if the username has been found in known data breaches. You can obtain an API key (10 free lookups) from [RapidAPI](https://rapidapi.com/rohan-patra/api/breachdirectory).

Sources: [gosearch.go:817-818](), [gosearch.go:876-887]()

## Features and Components Accessed through CLI

The following diagram shows the major components and features that are accessed through the GoSearch command-line interface:

```mermaid
graph TD
    A["gosearch CLI Interface"] --> B["Main Search Functions"]
    A --> C["External API Integrations"]
    A --> D["Domain Search"]
    A --> E["Command Configuration"]
    
    B --> B1["Website Profile Search"]
    B --> B2["Detection Strategy Selection"]
    
    C --> C1["HudsonRock API"]
    C --> C2["BreachDirectory API"]
    C --> C3["ProxyNova API"]
    C --> C4["Weakpass Hash Cracker"]
    
    D --> D1["Domain TLD Combinations"]
    D --> D2["Domain Availability Check"]
    
    E --> E1["False Positive Filtering"]
    E --> E2["Output Formatting"]
```

Sources: [gosearch.go:770-801](), [gosearch.go:173-279](), [gosearch.go:371-423](), [gosearch.go:425-463](), [gosearch.go:321-369]()

## Usage Examples

### Basic Search

Search for a username across all supported platforms:

```bash
gosearch -u johndoe
```

This will:
1. Search for the username "johndoe" across 200+ websites
2. Check for domains with this username
3. Search HudsonRock for stealer malware information
4. Search ProxyNova for compromised passwords
5. Output results to the terminal and save to `johndoe.txt`

### Search with Breach Directory

Search for a username with BreachDirectory API integration:

```bash
gosearch -u johndoe -b your_api_key
```

This performs all standard searches plus checks the BreachDirectory database for leaked credentials associated with the username.

### Search Without False Positives

If you want more accurate results with fewer potential false positives:

```bash
gosearch -u johndoe --no-false-positives
```

This filters out results that GoSearch is uncertain about, showing only high-confidence matches.

Sources: [gosearch.go:810-909]()

## API Integration Code Flow

The following diagram illustrates how GoSearch interfaces with external APIs when utilizing the command-line interface:

```mermaid
flowchart TD
    A["gosearch CLI"] --> B["Search Core"]
    A --> C["HudsonRock Function"]
    A --> D["BreachDirectory Function"]
    A --> E["ProxyNova Function"]
    
    B --> F["MakeRequestWithErrorCode"]
    B --> G["MakeRequestWithErrorMsg"]
    B --> H["MakeRequestWithProfilePresence"]
    B --> I["MakeRequestWithResponseURL"]
    
    C --> J["HudsonRock API Request"]
    J --> K["Process Stealer Information"]
    
    D --> L["BreachDirectory API Request"]
    L --> M["CrackHash Function"]
    M --> N["Weakpass API Request"]
    
    E --> O["ProxyNova API Request"]
    O --> P["Process Compromised Passwords"]
```

Sources: [gosearch.go:173-279](), [gosearch.go:425-502](), [gosearch.go:371-423]()

## Troubleshooting

### Common Issues

- **Missing Username**: Ensure you provide a username with the `-u` or `--username` flag
- **API Key Issues**: If using BreachDirectory, verify your API key is correct
- **Rate Limiting**: External services may have rate limits that affect results
- **False Positives**: Use the `--no-false-positives` flag to reduce uncertain results

### Exit Codes

| Exit Code | Meaning |
|-----------|---------|
| 1 | Missing required username parameter |
| 1 | Error unmarshalling data.json |

Sources: [gosearch.go:830-832](), [gosearch.go:839-842]()

## Summary

GoSearch is a powerful OSINT tool for searching username presence across multiple platforms. This document has covered installation procedures, command-line options, and usage examples. For more information on specific components and functionality, refer to other sections of this documentation.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



This page documents the core capabilities and key features of GoSearch, an Open Source Intelligence (OSINT) command-line tool designed to search for usernames across multiple websites and online platforms. For installation instructions, see [Installation and Usage](#1.1).

## Core Functionality Overview

GoSearch provides comprehensive username reconnaissance across hundreds of platforms and extends beyond basic platform checking to include breach data analysis, domain availability, and malware exposure detection.

```mermaid
flowchart TD
    subgraph "GoSearch Feature Map"
        direction TB
        
        Search["Social Media Search"] --> Detection["Detection Strategies"]
        Search --> Results["Profile Results"]
        
        Breaches["Data Breach Detection"] --> HudsonAPI["HudsonRock Integration"]
        Breaches --> BreachAPI["BreachDirectory Integration"]
        Breaches --> ProxyAPI["ProxyNova Integration"]
        
        Domains["Domain Search"] --> DomainCheck["TLD Availability Check"]
        
        Detection --> StatusCode["Status Code Detection"]
        Detection --> ErrorMsg["Error Message Detection"]
        Detection --> ProfilePresence["Profile Presence Detection"]
        Detection --> ResponseURL["Response URL Detection"]
        
        Results --> Console["Console Output"]
        Results --> FileOutput["Username.txt File"]
    end
```

Sources: [gosearch.go:1-909]()

## Social Media Username Search

GoSearch's primary feature is searching for usernames across 200+ websites and platforms. The tool loads website configurations from a remote `data.json` file that defines detection strategies for each platform.

### Website Profile Detection

GoSearch implements four distinct strategies to accurately determine if a username exists on a given platform:

```mermaid
flowchart LR
    subgraph "Website Profile Detection Strategies"
        Username["Username Input"] --> RequestProcessing["Request Processing"]
        
        RequestProcessing --> StatusCode["Status Code\nMakeRequestWithErrorCode()"]
        RequestProcessing --> ErrorMsg["Error Message\nMakeRequestWithErrorMsg()"]
        RequestProcessing --> ProfilePresence["Profile Indicator\nMakeRequestWithProfilePresence()"]
        RequestProcessing --> ResponseURL["Response URL\nMakeRequestWithResponseURL()"]
        
        StatusCode --> Result["Profile Results"]
        ErrorMsg --> Result
        ProfilePresence --> Result
        ResponseURL --> Result
    end
```

Sources: [gosearch.go:504-768](), [gosearch.go:770-802]()

### Detection Strategy Details

1. **Status Code Detection**: Identifies profile existence based on HTTP status codes returned
2. **Error Message Detection**: Searches response body for specific error messages that indicate profile absence
3. **Profile Presence Detection**: Checks for specific indicators in the response that confirm a profile exists
4. **Response URL Detection**: Examines final URL after redirects to determine profile existence

The strategy for each website is defined in the `data.json` configuration file, which contains over 200 website profiles.

Sources: [gosearch.go:576-633](), [gosearch.go:635-699](), [gosearch.go:701-768](), [gosearch.go:504-573]()

## Data Breach Detection

GoSearch integrates with multiple security APIs to check if a username has been exposed in data breaches:

| API | Function | Breach Information |
|-----|----------|-------------------|
| HudsonRock | `HudsonRock()` | Checks if username is associated with info-stealer malware infections |
| BreachDirectory | `SearchBreachDirectory()` | Searches for compromised credentials |
| ProxyNova | `SearchProxyNova()` | Checks for leaked passwords |

### HudsonRock Intelligence

The HudsonRock integration queries the Cavalier API to determine if a username is linked to a device infected with info-stealing malware. When a match is found, it provides detailed information:

- Stealer family (malware type)
- Date compromised
- Computer name
- Operating system
- Malware path
- IP address
- Compromised passwords
- Compromised logins

Sources: [gosearch.go:173-279]()

### BreachDirectory and Password Cracking

The BreachDirectory integration checks if a username appears in known data breaches. For any found hashed passwords, GoSearch attempts to recover the plaintext using the Weakpass Hash Cracker API.

```mermaid
sequenceDiagram
    participant User
    participant GoSearch
    participant BreachDirectory as "BreachDirectory API"
    participant Weakpass as "Weakpass Hash Cracker"
    
    User->>GoSearch: Search username
    GoSearch->>BreachDirectory: Request breach data
    BreachDirectory-->>GoSearch: Return breaches with hashes
    
    loop For each hash
        GoSearch->>Weakpass: Attempt to crack hash
        Weakpass-->>GoSearch: Return cracked password or empty
    end
    
    GoSearch-->>User: Display breach results
```

Sources: [gosearch.go:425-463](), [gosearch.go:465-502]()

### ProxyNova Integration

GoSearch queries the ProxyNova API to discover username and password combinations that have been exposed in data breaches or leaks.

Sources: [gosearch.go:371-423]()

## Domain Name Search

GoSearch checks for the availability of domain names based on the username with 27 different TLDs (.com, .net, .org, etc.), helping to identify potential personal websites or branded domains.

```mermaid
flowchart TD
    Username["Username Input"] --> BuildDomains["BuildDomains()"]
    BuildDomains --> TLDs["27 Different TLDs"]
    TLDs --> SearchDomains["SearchDomains()"]
    SearchDomains --> HTTPGet["HTTP GET Requests"]
    HTTPGet --> Available["Available Domains"]
    HTTPGet --> Unavailable["Unavailable Domains"]
```

Sources: [gosearch.go:282-319](), [gosearch.go:321-369]()

## Concurrent Processing

GoSearch leverages Go's goroutines and waitgroups to perform concurrent operations, significantly improving search performance.

```mermaid
flowchart TD
    Main["main()"] --> WaitGroup["Create WaitGroup"]
    
    WaitGroup --> WebSearches["Website Searches\n(Concurrent)"]
    WaitGroup --> HudsonRock["HudsonRock Search\n(Concurrent)"]
    WaitGroup --> BreachDirectory["BreachDirectory Search\n(Concurrent)"]
    WaitGroup --> ProxyNova["ProxyNova Search\n(Concurrent)"]
    WaitGroup --> DomainSearch["Domain Search\n(Concurrent)"]
    
    WebSearches --> Results["Collect Results"]
    HudsonRock --> Results
    BreachDirectory --> Results
    ProxyNova --> Results
    DomainSearch --> Results
```

Each website search is executed in its own goroutine, with a waitgroup used to track completion of all requests. This allows GoSearch to search hundreds of websites in parallel.

Sources: [gosearch.go:809-869](), [gosearch.go:770-802]()

## Configuration-Driven Design

GoSearch uses a configuration-driven approach through the `data.json` file, which contains definitions for all supported websites and their detection strategies. This makes adding new websites straightforward without code modifications.

### Website Configuration Structure

```
Website Object {
  "name": "Platform Name",
  "base_url": "https://platform.com/{}",  // {} is replaced with username
  "url_probe": "https://api.platform.com/{}", // Optional API endpoint
  "follow_redirects": true/false,
  "errorType": "status_code|errorMsg|profilePresence|response_url",
  "errorMsg": "Error message pattern",  // For errorMsg type
  "errorCode": 404,  // For status_code type
  "response_url": "https://platform.com/{}", // For response_url type
  "cookies": [{"name": "cookie_name", "value": "cookie_value"}] // Optional
}
```

Sources: [data.json:1-1925](), [gosearch.go:65-85]()

## Output Features

### Console Output

GoSearch provides real-time, color-coded console output:
- Green: Successfully found profiles
- Red: Error messages, security alerts
- Yellow: Informational messages, potential false positives

### File Output

All results are saved to a text file named after the searched username (e.g., `username.txt`), providing a persistent record of findings.

Sources: [gosearch.go:155-167](), [gosearch.go:24-29]()

## Command-Line Interface Features

GoSearch supports various command-line flags:

| Flag | Long Flag | Description |
|------|-----------|-------------|
| `-u` | `--username` | Username to search |
| N/A | `--no-false-positives` | Hide potential false positives |
| `-b` | `--breach-directory` | API key for BreachDirectory integration |

Sources: [gosearch.go:811-865]()

## Performance Optimization

GoSearch implements several performance optimizations:

1. **TLS Configuration**: Custom TLS settings for secure, optimized HTTP requests
2. **Concurrent Processing**: Parallel execution of HTTP requests
3. **Remote Configuration**: Fetches latest website data from repository
4. **Zero Dependencies**: Minimal external dependencies for core functionality

Sources: [gosearch.go:50-61](), [gosearch.go:770-802]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



This document explains the high-level architecture of GoSearch, focusing on the structural design, component interaction patterns, and execution flow. For installation and usage instructions, see [GoSearch Overview](#1) and [Installation and Usage](#1.1).

GoSearch is an OSINT command-line tool built in Go that searches for usernames across 200+ websites concurrently, checks for data breaches, and performs domain name availability searches. The architecture leverages Go's concurrency model to achieve high performance through parallel processing.

## System Overview

GoSearch employs a modular, configuration-driven architecture that separates the core search engine from the website profile data. The system uses multiple detection strategies and integrates with external services to provide comprehensive information about a username.

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        main["main()"]
    end

    subgraph "Configuration Management"
        dataJSON["data.json"]
        unmarshalJSON["UnmarshalJSON()"]
    end

    subgraph "Core Search Engine"
        search["Search()"]
        makeRequestWithErrorCode["MakeRequestWithErrorCode()"]
        makeRequestWithErrorMsg["MakeRequestWithErrorMsg()"]
        makeRequestWithProfilePresence["MakeRequestWithProfilePresence()"]
        makeRequestWithResponseURL["MakeRequestWithResponseURL()"]
    end

    subgraph "External Services"
        hudsonRock["HudsonRock()"]
        searchBreachDirectory["SearchBreachDirectory()"]
        searchProxyNova["SearchProxyNova()"]
        crackHash["CrackHash()"]
    end

    subgraph "Domain Search"
        searchDomains["SearchDomains()"]
        buildDomains["BuildDomains()"]
    end

    subgraph "Output Management"
        writeToFile["WriteToFile()"]
    end

    main --> unmarshalJSON
    unmarshalJSON --> dataJSON
    main --> search
    main --> hudsonRock
    main --> searchBreachDirectory
    main --> searchProxyNova
    main --> searchDomains
    
    search --> makeRequestWithErrorCode
    search --> makeRequestWithErrorMsg
    search --> makeRequestWithProfilePresence
    search --> makeRequestWithResponseURL
    
    searchBreachDirectory --> crackHash
    
    buildDomains --> searchDomains
    
    search --> writeToFile
    hudsonRock --> writeToFile
    searchBreachDirectory --> writeToFile
    searchProxyNova --> writeToFile
    searchDomains --> writeToFile
```

Sources: [gosearch.go:809-909](), [gosearch.go:770-802](), [gosearch.go:117-153]()

## Core Data Structures

The architecture relies on several key data structures that define how the system processes website profiles and search results.

### Website Configuration Structure

The `Website` struct represents the configuration for each website GoSearch checks. It includes parameters for detection strategy, URL patterns, and error conditions.

```
Website {
    Name            string   - The website name
    BaseURL         string   - The main URL with placeholder for username
    URLProbe        string   - Optional alternative URL for verification
    FollowRedirects bool     - Whether to follow HTTP redirects
    UserAgent       string   - Optional custom user agent
    ErrorType       string   - Detection strategy (status_code, errorMsg, etc.)
    ErrorMsg        string   - Error message to check for
    ErrorCode       int      - Status code to check for
    ResponseURL     string   - URL pattern to check in response
    Cookies         []Cookie - Optional cookies for requests
}
```

Sources: [gosearch.go:65-76]()

### Other Key Structures

```
Data {
    Websites []Website - List of website configurations
}

Cookie {
    Name  string - Cookie name
    Value string - Cookie value
}
```

Sources: [gosearch.go:78-80](), [gosearch.go:82-85]()

## Configuration-Driven Architecture

GoSearch uses a configuration-driven approach where website profiles are defined in an external `data.json` file rather than hardcoded in the application. The system dynamically loads this configuration at runtime.

```mermaid
sequenceDiagram
    participant "main()" as Main
    participant "UnmarshalJSON()" as Unmarshal
    participant "GitHub" as GitHub
    participant "Search()" as Search

    Main->>Unmarshal: Call to load website definitions
    Unmarshal->>Unmarshal: Remove any local data.json file
    Unmarshal->>GitHub: Fetch latest data.json
    GitHub-->>Unmarshal: Return JSON data
    Unmarshal->>Unmarshal: Parse JSON with sonic.Unmarshal
    Unmarshal-->>Main: Return Data structure
    Main->>Search: Pass Data to Search function
```

Benefits of this approach:
1. New websites can be added without code changes
2. Detection strategies can be updated without recompiling
3. Community maintenance of website profiles is simplified

Sources: [gosearch.go:117-153](), [data.json:1-1924]()

## Detection Strategies

GoSearch employs multiple strategies to determine if a username exists on a website:

| Strategy | Function | Description | File Reference |
|----------|----------|-------------|----------------|
| `status_code` | `MakeRequestWithErrorCode()` | Checks if HTTP status code matches expected error code | [gosearch.go:576-633]() |
| `errorMsg` | `MakeRequestWithErrorMsg()` | Searches response body for specific error text | [gosearch.go:635-699]() |
| `profilePresence` | `MakeRequestWithProfilePresence()` | Checks for presence of specific text indicating a profile exists | [gosearch.go:701-768]() |
| `response_url` | `MakeRequestWithResponseURL()` | Examines final URL after redirects | [gosearch.go:504-573]() |

This multiple-strategy approach allows GoSearch to handle the various ways websites implement profile pages and error conditions.

```mermaid
flowchart TD
    strategy{"ErrorType"}
    strategy -->|"status_code"| statusCode["MakeRequestWithErrorCode()"]
    strategy -->|"errorMsg"| errorMsg["MakeRequestWithErrorMsg()"]
    strategy -->|"profilePresence"| profilePresence["MakeRequestWithProfilePresence()"]
    strategy -->|"response_url"| responseURL["MakeRequestWithResponseURL()"]
    strategy -->|"unknown"| unknown["Display as potential match"]
    
    statusCode --> check1{"res.StatusCode != website.ErrorCode?"}
    check1 -->|"Yes"| exists1["Profile Exists"]
    check1 -->|"No"| notExists1["Profile Doesn't Exist"]
    
    errorMsg --> check2{"!strings.Contains(bodyStr, website.ErrorMsg)?"}
    check2 -->|"Yes"| exists2["Profile Exists"]
    check2 -->|"No"| notExists2["Profile Doesn't Exist"]
    
    profilePresence --> check3{"strings.Contains(bodyStr, website.ErrorMsg)?"}
    check3 -->|"Yes"| exists3["Profile Exists"]
    check3 -->|"No"| notExists3["Profile Doesn't Exist"]
    
    responseURL --> check4{"res.Request.URL == formattedResponseURL?"}
    check4 -->|"No"| exists4["Profile Exists"]
    check4 -->|"Yes"| notExists4["Profile Doesn't Exist"]
```

Sources: [gosearch.go:770-802](), [gosearch.go:783-798]()

## Concurrency Model

GoSearch leverages Go's concurrency primitives to achieve high performance by executing multiple website checks in parallel.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant WG as "sync.WaitGroup"
    participant Search as "Search()"
    participant Website as "Website Checks"
    participant External as "External Services"
    participant Domain as "Domain Search"

    Main->>Main: Parse CLI flags
    Main->>Main: Create WaitGroup
    Main->>Main: Call UnmarshalJSON()
    
    Main->>WG: Add(len(websites))
    Main->>Search: Go Search(data, username, &wg)
    
    loop For each website
        Search->>Website: Spawn goroutine for website check
        Website->>Website: Execute appropriate detection strategy
        Website->>WG: Done()
    end
    
    Main->>WG: Add(1)
    Main->>External: Go HudsonRock(username, &wg)
    External->>WG: Done()
    
    opt If API key provided
        Main->>WG: Add(1)
        Main->>External: Go SearchBreachDirectory(username, apikey, &wg)
        External->>WG: Done()
    end
    
    Main->>WG: Add(1)
    Main->>External: Go SearchProxyNova(username, &wg)
    External->>WG: Done()
    
    Main->>Domain: BuildDomains(username)
    Main->>WG: Add(1)
    Main->>Domain: Go SearchDomains(username, domains, &wg)
    Domain->>WG: Done()
    
    Main->>WG: Wait()
    Main->>Main: Display results
```

Key concurrency components:
1. `sync.WaitGroup` coordinates between multiple goroutines
2. Website checks run as separate goroutines
3. External API integrations run as separate goroutines
4. `atomic.Uint32` counter tracks found profiles safely across goroutines

Sources: [gosearch.go:809-909](), [gosearch.go:770-802](), [gosearch.go:63]()

## HTTP Client Configuration

GoSearch configures its HTTP clients with security and performance in mind:

```mermaid
flowchart TD
    client["HTTP Client"] --> transport["Transport Layer"]
    transport --> tlsConfig["TLS Configuration"]
    client --> timeout["Timeout: 120 seconds"]
    client --> redirect["Redirect Policy"]
    
    tlsConfig --> minVersion["Min Version: TLS 1.2"]
    tlsConfig --> cipherSuites["Secure Cipher Suites"]
    tlsConfig --> curves["Curve Preferences"]
    
    redirect --> followRedirectsCheck{"website.FollowRedirects?"}
    followRedirectsCheck -->|"Yes"| followRedirects["Follow Redirects"]
    followRedirectsCheck -->|"No"| dontFollow["Return ErrUseLastResponse"]
```

A custom TLS configuration ensures secure connections with modern cipher suites. Each HTTP request function configures clients based on the website configuration, particularly regarding redirect behavior which is critical for accurate profile detection.

Sources: [gosearch.go:50-61](), [gosearch.go:516-528](), [gosearch.go:581-590](), [gosearch.go:636-648](), [gosearch.go:707-717]()

## External Service Integrations

GoSearch integrates with several external services to enrich the information it gathers:

| Service | Function | Purpose | File Reference |
|---------|----------|---------|----------------|
| HudsonRock | `HudsonRock()` | Checks if username appears in stealer malware databases | [gosearch.go:173-280]() |
| BreachDirectory | `SearchBreachDirectory()` | Checks for compromised credentials | [gosearch.go:425-463]() |
| ProxyNova | `SearchProxyNova()` | Searches for leaked passwords | [gosearch.go:371-423]() |
| Weakpass | `CrackHash()` | Attempts to crack password hashes | [gosearch.go:465-502]() |

These integrations provide additional context about potential security risks associated with the username being searched.

Sources: [gosearch.go:173-280](), [gosearch.go:425-463](), [gosearch.go:371-423](), [gosearch.go:465-502]()

## Domain Name Search

Beyond website profiles, GoSearch checks for domain name availability based on the username:

```mermaid
flowchart LR
    main["main()"] --> buildDomains["BuildDomains()"]
    buildDomains --> domains["domains[]"]
    domains --> searchDomains["SearchDomains()"]
    
    searchDomains --> client["HTTP Client"]
    client --> request["HTTP Request"]
    request --> response["HTTP Response"]
    
    response --> statusCheck{"Status == 200?"}
    statusCheck -->|"Yes"| found["Domain Exists"]
    statusCheck -->|"No"| notFound["Domain Unavailable"]
```

The system generates domain combinations using common TLDs (like .com, .net, .org) and the provided username, then checks if these domains resolve to a website.

Sources: [gosearch.go:282-319](), [gosearch.go:321-369]()

## Output Management

GoSearch provides dual output channels:

1. **Console Output**: Real-time, color-coded results displayed to the user
2. **File Output**: Persistent record of all findings saved to a text file

```mermaid
flowchart TD
    results["Search Results"] --> console["Console Output"]
    results --> file["File Output"]
    
    console --> colorCoding["Color Coding:
    - Green: Found
    - Red: Not Found
    - Yellow: Uncertain"]
    
    file --> writeToFile["WriteToFile()"]
    writeToFile --> textFile["Username.txt"]
```

The `WriteToFile()` function provides a centralized way for all components to write their findings to a single output file.

Sources: [gosearch.go:155-167](), [gosearch.go:24-29]()

## Error Handling and Timeouts

GoSearch implements robust error handling throughout its architecture:

1. **HTTP Request Failures**: Logged but don't crash the application
2. **Timeouts**: 120-second timeout on all HTTP requests
3. **TLS Configuration**: Fallback to secure ciphers if preferred ones unavailable
4. **Atomic Counter**: Thread-safe counting of found profiles

This ensures the application remains responsive even when individual website checks fail.

Sources: [gosearch.go:516-522](), [gosearch.go:554-562](), [gosearch.go:615-624](), [gosearch.go:674-689](), [gosearch.go:745-759]()

## Component Dependencies

The following diagram illustrates the relationships and dependencies between key components:

```mermaid
graph TD
    subgraph "External Dependencies"
        sonic["github.com/bytedance/sonic - JSON Parser"]
        gobreach["github.com/ibnaleem/gobreach - BreachDirectory Client"]
        screen["github.com/inancgumus/screen - Terminal Utilities"]
    end
    
    subgraph "Core Components"
        main["main()"]
        search["Search()"]
        unmarshalJSON["UnmarshalJSON()"]
        buildURL["BuildURL()"]
        requestFunctions["Request Functions"]
        externalAPIs["External API Functions"]
    end
    
    subgraph "Data Structures"
        website["Website Struct"]
        data["Data Struct"]
        cookie["Cookie Struct"]
        responses["API Response Structs"]
    end
    
    main --> search
    main --> unmarshalJSON
    main --> externalAPIs
    search --> buildURL
    search --> requestFunctions
    unmarshalJSON --> sonic
    
    externalAPIs --> gobreach
    main --> screen
    
    requestFunctions --> website
    search --> data
    requestFunctions --> cookie
    externalAPIs --> responses
```

Sources: [gosearch.go:3-21](), [gosearch.go:65-114](), [gosearch.go:770-802](), [gosearch.go:809-909]()

## Key Architectural Strengths

1. **Scalability**: Adding new websites only requires updating the `data.json` file
2. **Performance**: Concurrent execution significantly reduces total search time
3. **Flexibility**: Multiple detection strategies handle various website behaviors
4. **Maintainability**: Clear separation between configuration and logic
5. **Extensibility**: New external services can be added as needed

For more details on the website detection strategies, see [Website Detection](#3). For information about the external service integrations, see [External Service Integrations](#4).

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document provides a detailed overview of the primary components that make up the GoSearch OSINT tool and explains how they interact with each other. For information about the overall architecture design principles, see [Core Architecture](#2), and for details about the concurrency implementation, see [Concurrency Model](#2.2).

## Overview

GoSearch is structured as a modular command-line application that performs parallel searches across multiple information sources. The system consists of several interconnected components that work together to provide comprehensive username search functionality.

```mermaid
flowchart TB
    subgraph "GoSearch System Components"
        Main["Main Orchestrator"]
        Config["Configuration Manager"]
        WSDetect["Website Detection Engine"]
        ExtAPIs["External API Interface"]
        DomainS["Domain Search"]
        Output["Output Manager"]
    end
    
    Main --> Config
    Main --> WSDetect
    Main --> ExtAPIs
    Main --> DomainS
    Main --> Output
    
    Config --> |"Loads website profiles"| WSDetect
    WSDetect --> |"Results"| Output
    ExtAPIs --> |"Results"| Output
    DomainS --> |"Results"| Output
```

Sources: [gosearch.go:809-909]()

## Core Components

### Main Orchestrator

The Main Orchestrator serves as the entry point and controller for GoSearch. It initializes the system, processes command-line arguments, coordinates all searches, and manages the final output.

Key responsibilities:
- Parsing command-line flags
- Creating and managing goroutines for concurrent operations
- Coordinating the various search components
- Collecting and displaying results

```mermaid
flowchart LR
    subgraph "Main Orchestrator"
        direction TB
        CLI["Command Line Parser"]
        WG["WaitGroup Manager"]
        Coordinator["Search Coordinator"]
        Stats["Statistics Collector"]
    end
    
    CLI --> |"Username"| Coordinator
    CLI --> |"API Keys"| Coordinator
    CLI --> |"Options"| Coordinator
    Coordinator --> |"Add/Wait"| WG
    Coordinator --> |"Track Results"| Stats
```

Sources: [gosearch.go:809-909](), [gosearch.go:10-11](), [gosearch.go:814-819]()

### Configuration Manager

The Configuration Manager handles loading and parsing website profiles from the remote `data.json` file, which contains the configuration for over 200 websites.

```mermaid
flowchart TB
    subgraph "Configuration Manager"
        UnmarshalJSON["UnmarshalJSON()"]
        RemoteData["Remote data.json"]
        WebsiteStruct["Website Struct"]
        DataStruct["Data Struct"]
    end
    
    UnmarshalJSON --> |"HTTP GET"| RemoteData
    RemoteData --> |"JSON Data"| UnmarshalJSON
    UnmarshalJSON --> |"Populates"| DataStruct
    DataStruct --> |"Contains"| WebsiteStruct
```

Sources: [gosearch.go:117-153](), [gosearch.go:65-85]()

The Website struct defines how each website's detection method is configured:

| Field | Type | Description |
|-------|------|-------------|
| Name | string | The name of the website |
| BaseURL | string | The URL template with `{}` placeholder for username |
| URLProbe | string | Optional URL for initial probing |
| FollowRedirects | bool | Whether to follow HTTP redirects |
| UserAgent | string | Custom User-Agent header (optional) |
| ErrorType | string | Detection strategy to use |
| ErrorMsg | string | Error message to check for (depends on ErrorType) |
| ErrorCode | int | HTTP status code to check (depends on ErrorType) |
| ResponseURL | string | Expected response URL (depends on ErrorType) |
| Cookies | []Cookie | Optional cookies to send with request |

Sources: [gosearch.go:65-76]()

### Website Detection Engine

The Website Detection Engine implements four different strategies to determine if a username exists on a website:

1. **Status Code Detection**: Compares HTTP status codes
2. **Error Message Detection**: Checks for the presence/absence of error messages
3. **Profile Presence Detection**: Looks for indicators of an existing profile
4. **Response URL Detection**: Examines the final URL after redirects

```mermaid
flowchart TB
    subgraph "Website Detection Engine"
        Search["Search()"]
        MWEC["MakeRequestWithErrorCode()"]
        MWEM["MakeRequestWithErrorMsg()"]
        MWPP["MakeRequestWithProfilePresence()"]
        MWRU["MakeRequestWithResponseURL()"]
        BuildURL["BuildURL()"]
    end
    
    Search --> |"ErrorType: status_code"| MWEC
    Search --> |"ErrorType: errorMsg"| MWEM
    Search --> |"ErrorType: profilePresence"| MWPP
    Search --> |"ErrorType: response_url"| MWRU
    
    MWEC --> BuildURL
    MWEM --> BuildURL
    MWPP --> BuildURL
    MWRU --> BuildURL
```

Sources: [gosearch.go:770-802](), [gosearch.go:504-768](), [gosearch.go:169-171]()

Each detection method follows a similar pattern:
1. Create an HTTP client with appropriate configuration
2. Make a request to the target URL
3. Apply the specific detection logic
4. Report positive results to the output manager

### External API Interface

The External API Interface integrates with third-party services to gather additional information about the username.

```mermaid
flowchart TB
    subgraph "External API Interface"
        HR["HudsonRock()"]
        SBD["SearchBreachDirectory()"]
        SPN["SearchProxyNova()"]
        CH["CrackHash()"]
    end
    
    HR --> |"Stealer malware info"| HRApi["HudsonRock API"]
    SBD --> |"Breach data"| BDApi["BreachDirectory API"]
    SBD --> CH
    CH --> |"Hash cracking"| WPApi["Weakpass API"]
    SPN --> |"Password leaks"| PNApi["ProxyNova API"]
```

Sources: [gosearch.go:173-279](), [gosearch.go:425-463](), [gosearch.go:371-423](), [gosearch.go:465-502]()

#### HudsonRock Integration

Searches the HudsonRock Cybercrime Intelligence Database for information about stealer malware associated with the username.

Key data retrieved:
- Stealer malware family
- Date compromised
- Computer information
- Top passwords and logins

Sources: [gosearch.go:173-279](), [gosearch.go:87-104]()

#### BreachDirectory Integration

Checks for compromised credentials using the BreachDirectory API and attempts to crack password hashes.

Sources: [gosearch.go:425-463](), [gosearch.go:465-502]()

#### ProxyNova Integration

Searches for compromised passwords using the ProxyNova API.

Sources: [gosearch.go:371-423](), [gosearch.go:112-115]()

### Domain Search Component

The Domain Search Component checks if domain names based on the username exist.

```mermaid
flowchart TB
    subgraph "Domain Search Component"
        BD["BuildDomains()"]
        SD["SearchDomains()"]
        TLDs["Domain TLDs"]
    end
    
    BD --> |"Uses"| TLDs
    BD --> |"Domain list"| SD
    SD --> |"HTTP requests"| DomainCheck["Domain Check"]
```

Sources: [gosearch.go:282-369]()

This component:
1. Generates domain names by combining the username with common TLDs
2. Makes HTTP requests to check if the domains exist
3. Reports existing domains to the output manager

### Output Manager

The Output Manager handles both console output and file persistence.

```mermaid
flowchart TB
    subgraph "Output Manager"
        WTF["WriteToFile()"]
        CO["Console Output"]
        FileOut["File Output"]
        Counter["Atomic Counter"]
    end
    
    CO --> |"Formatted Output"| Terminal["Terminal"]
    WTF --> |"Persist Results"| FileOut
    Counter --> |"Track Count"| CO
```

Sources: [gosearch.go:155-167](), [gosearch.go:63]()

The Output Manager:
- Formats and colorizes console output
- Writes results to a username-based text file
- Maintains an atomic counter for tracking the number of profiles found

## Component Interactions

The following diagram illustrates how these components interact in a complete search operation:

```mermaid
sequenceDiagram
    participant User
    participant Main as "Main Orchestrator"
    participant Config as "Configuration Manager"
    participant WDE as "Website Detection Engine"
    participant EAI as "External API Interface"
    participant DSC as "Domain Search Component"
    participant Out as "Output Manager"
    
    User->>Main: Execute with username
    Main->>Config: Load website profiles
    Config-->>Main: Return Data struct
    
    par Website Search
        Main->>WDE: Search(data, username)
        WDE->>WDE: For each website
        WDE->>Out: Report found profiles
    and External API Search
        Main->>EAI: HudsonRock(username)
        EAI->>Out: Report stealer info
        Main->>EAI: SearchBreachDirectory(username)
        EAI->>Out: Report breach data
        Main->>EAI: SearchProxyNova(username)
        EAI->>Out: Report password leaks
    and Domain Search
        Main->>DSC: BuildDomains(username)
        DSC-->>Main: Return domain list
        Main->>DSC: SearchDomains(username, domains)
        DSC->>Out: Report existing domains
    end
    
    Main->>Out: Compile final statistics
    Out-->>User: Display results
```

Sources: [gosearch.go:809-909]()

## Data Structures

The core data structures that enable communication between components:

### Website Definition

```mermaid
classDiagram
    class Website {
        +string Name
        +string BaseURL
        +string URLProbe
        +bool FollowRedirects
        +string UserAgent
        +string ErrorType
        +string ErrorMsg
        +int ErrorCode
        +string ResponseURL
        +Cookie[] Cookies
    }
    
    class Cookie {
        +string Name
        +string Value
    }
    
    Website --> Cookie: has
```

Sources: [gosearch.go:65-85]()

### External API Data Models

```mermaid
classDiagram
    class HudsonRockResponse {
        +string Message
        +Stealer[] Stealers
    }
    
    class Stealer {
        +int TotalCorporateServices
        +int TotalUserServices
        +string DateCompromised
        +string StealerFamily
        +string ComputerName
        +string OperatingSystem
        +string MalwarePath
        +interface{} Antiviruses
        +string IP
        +string[] TopPasswords
        +string[] TopLogins
    }
    
    class WeakpassResponse {
        +string Type
        +string Hash
        +string Pass
    }
    
    class ProxyNova {
        +int Count
        +string[] Lines
    }
    
    HudsonRockResponse --> Stealer: contains
```

Sources: [gosearch.go:87-115]()

## Error Handling

GoSearch implements a pragmatic approach to error handling:

1. **Critical Errors**: Log fatal errors that prevent the application from continuing
2. **Non-Critical Errors**: Log and continue with other searches when a single search fails
3. **Informational Messages**: Display yellow and red colored messages to indicate warnings and errors

Sources: [gosearch.go:28-29](), [gosearch.go:616-620](), [gosearch.go:675-679]()

## System Dependencies

GoSearch relies on several external libraries:

| Package | Purpose |
|---------|---------|
| github.com/bytedance/sonic | High-performance JSON parsing |
| github.com/ibnaleem/gobreach | BreachDirectory API client |
| github.com/inancgumus/screen | Terminal screen manipulation |

Sources: [gosearch.go:18-21]()

The system is designed to be entirely self-contained with minimal dependencies, making it easy to deploy and run in various environments.

---

# Page: Concurrency Model

# Concurrency Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document explains how GoSearch leverages Go's native concurrency primitives to efficiently perform parallel searches across websites and online services. GoSearch uses goroutines and WaitGroups to execute multiple operations simultaneously, significantly reducing the total search time.

For information on the specific components that make up the GoSearch architecture, see [System Components](#2.1).

## 1. Concurrency Overview

GoSearch implements a two-level concurrency model:

1. **Primary Level**: Sequential execution of different search categories (websites, external APIs, domains)
2. **Secondary Level**: Parallel execution of operations within each search category

This approach allows GoSearch to perform hundreds of individual website checks efficiently while maintaining a clear separation between different types of searches.

```mermaid
flowchart TB
    subgraph "Primary Concurrency Level"
        direction TB
        Main["main()"] --> |"1. Execute"|WebsiteSearches["Website Searches"]
        Main --> |"2. Execute"|HudsonRock["HudsonRock Search"]
        Main --> |"3. Execute"|BreachDir["BreachDirectory Search (if API key provided)"]
        Main --> |"4. Execute"|ProxyNova["ProxyNova Search"]
        Main --> |"5. Execute"|DomainSearch["Domain Searches"]
    end

    subgraph "Secondary Concurrency Level (Website Searches)"
        direction LR
        WebsiteSearches --> |"Concurrent"|Website1["Website 1"]
        WebsiteSearches --> |"Concurrent"|Website2["Website 2"]
        WebsiteSearches --> |"Concurrent"|Website3["Website 3"]
        WebsiteSearches --> |"Concurrent"|WebsiteN["Website N (200+)"]
    end
```

Sources: [gosearch.go:863-900]()

## 2. Core Concurrency Implementation

GoSearch uses Go's native concurrency primitives:

1. **Goroutines**: Lightweight threads that run concurrently
2. **WaitGroups**: Synchronization mechanism to wait for goroutines to complete

### 2.1 WaitGroup Coordination

The main function creates a WaitGroup to coordinate the completion of all concurrent operations. Each search category follows this pattern:

1. Add to the WaitGroup counter (`wg.Add()`)
2. Launch search function as a goroutine
3. Wait for completion (`wg.Wait()`)

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant WG as "WaitGroup"
    participant Search as "Search()"
    participant Website as "Website Goroutines"

    Main->>WG: Add(len(data.Websites))
    Main->>+Search: go Search(data, username, noFalsePositives, &wg)
    Search->>+Website: Launch website goroutine for each website
    Website-->>-Search: wg.Done() for each website
    Search-->>-WG: All website goroutines complete
    Main->>WG: Wait()
    WG-->>Main: All website searches complete
```

Sources: [gosearch.go:836-867]()

### 2.2 Search Function Concurrency

The `Search()` function launches a separate goroutine for each website in the data set:

```mermaid
flowchart LR
    Search["Search()"] --> |"go func()"|W1["Website 1 Check"]
    Search --> |"go func()"|W2["Website 2 Check"]
    Search --> |"go func()"|W3["Website 3 Check"]
    Search --> |"..."|WN["..."]
    Search --> |"go func()"|W200["Website 200+ Check"]
    
    W1 --> |"wg.Done()"|WG["WaitGroup"]
    W2 --> |"wg.Done()"|WG
    W3 --> |"wg.Done()"|WG
    WN --> |"wg.Done()"|WG
    W200 --> |"wg.Done()"|WG
```

Sources: [gosearch.go:770-802]()

## 3. Concurrency Pattern by Search Type

GoSearch uses different concurrency patterns for different types of searches:

| Search Type | Concurrency Pattern | Implementation |
|-------------|---------------------|----------------|
| Website Profiles | Massively parallel | Each website check runs in its own goroutine |
| HudsonRock | Single goroutine | One API request in its own goroutine |
| BreachDirectory | Single goroutine | One API request in its own goroutine |
| ProxyNova | Single goroutine | One API request in its own goroutine |
| Domain Names | Single goroutine | All domain checks in one goroutine |

Sources: [gosearch.go:866-900]()

## 4. Website Search Concurrency

The website search process is the most concurrent part of GoSearch:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Search as "Search()"
    participant WG as "WaitGroup"
    participant W1 as "Website1 Goroutine"
    participant W2 as "Website2 Goroutine"
    participant WN as "WebsiteN Goroutine"
    
    Main->>+Search: go Search(data, username, noFalsePositives, &wg)
    Search->>+W1: go func(website)
    Search->>+W2: go func(website)
    Search->>+WN: go func(website)
    Note over W1,WN: All website checks execute in parallel
    
    W1->>W1: Determine check type (errorMsg, status_code, etc.)
    W2->>W2: Determine check type (errorMsg, status_code, etc.)
    WN->>WN: Determine check type (errorMsg, status_code, etc.)
    
    W1->>W1: Make HTTP request
    W2->>W2: Make HTTP request
    WN->>WN: Make HTTP request
    
    W1->>W1: Process result
    W2->>W2: Process result
    WN->>WN: Process result
    
    W1-->>-WG: wg.Done()
    W2-->>-WG: wg.Done()
    WN-->>-WG: wg.Done()
    
    Main->>WG: wg.Wait()
    WG-->>Main: All completed
```

Sources: [gosearch.go:770-802](), [gosearch.go:783-799]()

## 5. Synchronization and Atomic Operations

GoSearch uses an atomic counter to track the number of profiles found across all concurrent operations, ensuring thread safety when incrementing the counter from multiple goroutines:

```mermaid
flowchart LR
    subgraph "Concurrent Operations"
        G1["Goroutine 1"] --> |"count.Add(1)"|Counter["atomic.Uint32"]
        G2["Goroutine 2"] --> |"count.Add(1)"|Counter
        G3["Goroutine 3"] --> |"count.Add(1)"|Counter
        GN["Goroutine N"] --> |"count.Add(1)"|Counter
    end
    
    Counter --> |"count.Load()"|Results["Final Count"]
```

Sources: [gosearch.go:63](), [gosearch.go:571](), [gosearch.go:631](), [gosearch.go:697](), [gosearch.go:766](), [gosearch.go:797](), [gosearch.go:905]()

## 6. Sequential Search Stages

While website searches are highly parallel, GoSearch executes different search categories sequentially. This design decision provides several benefits:

1. Clearer output organization (results grouped by search type)
2. Better error isolation (failure in one search type doesn't affect others)
3. Controlled resource usage (prevents overwhelming network resources)

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant WebSearch as "Website Searches"
    participant HR as "HudsonRock"
    participant BD as "BreachDirectory"
    participant PN as "ProxyNova"
    participant DS as "Domain Search"
    
    User->>Main: Execute with username
    Main->>+WebSearch: Execute (massively parallel)
    WebSearch-->>-Main: Complete
    Main->>+HR: Execute (single goroutine)
    HR-->>-Main: Complete
    
    alt API Key Provided
        Main->>+BD: Execute (single goroutine)
        BD-->>-Main: Complete
    end
    
    Main->>+PN: Execute (single goroutine)
    PN-->>-Main: Complete
    Main->>+DS: Execute (single goroutine)
    DS-->>-Main: Complete
    Main->>User: Display results
```

Sources: [gosearch.go:863-900]()

## 7. Concurrency Design Benefits

GoSearch's concurrency model provides several key benefits:

1. **Performance**: Dramatically reduces overall search time by parallelizing HTTP requests
2. **Scalability**: Can easily handle hundreds of websites without code changes
3. **Separation of Concerns**: Different search types have isolated execution flows
4. **Resource Efficiency**: Utilizes system resources effectively by running concurrent operations

## 8. Technical Implementation Details

### 8.1 WaitGroup Usage

The WaitGroup is initialized in the main function and passed by reference to the search functions:

```go
var wg sync.WaitGroup
wg.Add(len(data.Websites))
go Search(data, username, *noFalsePositivesFlag, &wg)
wg.Wait()
```

Sources: [gosearch.go:836-867]()

### 8.2 Goroutine Launch Pattern

Within the Search function, each website check is launched as a separate goroutine:

```go
for _, website := range data.Websites {
    go func(website Website) {
        defer wg.Done()
        // Website check implementation
    }(website)
}
```

Sources: [gosearch.go:771-801]()

### 8.3 Result Aggregation

All goroutines write results to two places:
1. Standard output (console) with color formatting
2. A text file named after the username

This is done in a thread-safe manner since file operations have their own synchronization.

Sources: [gosearch.go:155-167](), [gosearch.go:569-572](), [gosearch.go:629-632](), [gosearch.go:694-698](), [gosearch.go:764-767]()

## 9. Performance Considerations

GoSearch's concurrent design significantly improves performance, but several factors can affect execution time:

| Factor | Impact |
|--------|--------|
| Network latency | Affects all HTTP requests |
| Website response time | Varies by website |
| Number of websites | More websites = more parallel operations |
| System resources | CPU and memory limit the number of effective goroutines |
| Rate limiting | Some websites may block multiple requests |

Sources: [gosearch.go:520-522](), [gosearch.go:616-621]()

## Summary

GoSearch's concurrency model efficiently leverages Go's goroutines and WaitGroups to perform parallel searches across multiple websites and online services. The two-level concurrency approach allows for both massively parallel website checks and sequential organization of different search categories, providing an effective balance between performance, resource utilization, and code clarity.

---

# Page: Website Detection

# Website Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



## Purpose and Scope

The Website Detection system is a core component of GoSearch that identifies user profiles across various online platforms using a username. This system implements multiple detection strategies to determine whether a username exists on a specific website, handling the diverse ways that different platforms indicate a user's presence or absence.

This page documents how GoSearch detects user profiles across 200+ websites. For information about external service integrations like breach detection, see [External Service Integrations](#4).

Sources: [gosearch.go:65-76](), [gosearch.go:769-802]()

## Overview

GoSearch's website detection system uses a configuration-driven approach, where each website's detection method is defined in a standardized format. The system loads these configurations, performs HTTP requests in parallel, and applies different detection strategies based on the website's characteristics.

```mermaid
flowchart TD
    subgraph "Detection Process"
        username["Username Input"] --> dataLoad["Load Website Configurations"]
        dataLoad --> parallel["Parallel Processing"]
        parallel --> requests["Make HTTP Requests"]
        requests --> analysis["Response Analysis"]
        analysis --> results["Results Collection"]
    end

    subgraph "Detection Strategies"
        strategies["Detection Strategies"] --> errorCode["Status Code Check"]
        strategies --> errorMsg["Error Message Check"]
        strategies --> profilePresence["Profile Presence Check"]
        strategies --> responseURL["Response URL Check"]
    end

    analysis --> strategies
```

Sources: [gosearch.go:769-802](), [gosearch.go:117-153]()

## Website Configuration Structure

Website detection relies on a configuration-driven architecture defined in `data.json`. Each website entry specifies how to detect user profiles through several key properties.

### Website Structure

```mermaid
classDiagram
    class Website {
        name: string
        base_url: string
        url_probe: string (optional)
        follow_redirects: boolean
        errorType: string
        errorMsg: string (optional)
        errorCode: int (optional)
        response_url: string (optional)
        cookies: Cookie[] (optional)
    }
    
    class Cookie {
        name: string
        value: string
    }
    
    Website "1" --> "*" Cookie : contains
```

Sources: [gosearch.go:65-76](), [gosearch.go:82-85]()

### Configuration Example

Below is an example of a website configuration from `data.json`:

```
{
  "name": "Instagram",
  "base_url": "https://instagram.com/{}",
  "url_probe": "https://imginn.com/{}",
  "follow_redirects": true,
  "errorType": "errorMsg",
  "errorMsg": "<title>Page Not Found - imginn.com</title>"
}
```

Key configuration elements:

| Property | Description |
|----------|-------------|
| `name` | Human-readable website name |
| `base_url` | URL template with `{}` placeholder for username |
| `url_probe` | Alternative URL to check (optional) |
| `follow_redirects` | Whether to follow HTTP redirects |
| `errorType` | Detection strategy to use |
| `errorMsg` | Error message pattern for non-existent profiles |
| `errorCode` | Status code indicating non-existent profiles |
| `response_url` | Expected URL format for response validation |
| `cookies` | Cookies required for requests |

Sources: [data.json:1-25](), [gosearch.go:65-76]()

## Detection Strategies

GoSearch implements four distinct strategies to detect user profiles on websites, accommodating the diverse ways websites handle user profile verification.

```mermaid
flowchart TD
    input["Username Input"] --> search["Search Function"]
    search --> strategy["Detection Strategy Selection"]
    
    strategy --> EC["Error Code Strategy"]
    strategy --> EM["Error Message Strategy"]
    strategy --> PP["Profile Presence Strategy"]
    strategy --> RU["Response URL Strategy"]
    
    EC --> makeEC["MakeRequestWithErrorCode()"]
    EM --> makeEM["MakeRequestWithErrorMsg()"]
    PP --> makePP["MakeRequestWithProfilePresence()"]
    RU --> makeRU["MakeRequestWithResponseURL()"]
    
    makeEC --> result["Profile Existence Determination"]
    makeEM --> result
    makePP --> result
    makeRU --> result
```

Sources: [gosearch.go:769-802](), [gosearch.go:504-768]()

### Status Code Detection

This strategy checks if the HTTP status code of the response differs from an expected error code. It's used for websites that return specific status codes for non-existent profiles.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (status code)
    Note over C: Compare response code with expected error code
    alt Code does not match error code
        Note over C: Profile exists
    else Code matches error code
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:576-633]()

### Error Message Detection

For websites that return a successful status code but include an error message in the body for non-existent profiles, this strategy checks the response content for specific error strings.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (body content)
    Note over C: Search body for error message
    alt Error message not found
        Note over C: Profile exists
    else Error message found
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:635-699]()

### Profile Presence Detection

Some websites indicate a profile exists through the presence of specific content. This strategy looks for such indicators in the response body.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (body content)
    Note over C: Search body for profile indicator
    alt Indicator found
        Note over C: Profile exists
    else Indicator not found
        Note over C: Profile does not exist
    end
```

Sources: [gosearch.go:701-768]()

### Response URL Detection

Some websites always return a successful status code but redirect to different URLs for existing vs. non-existing profiles. This strategy checks the final response URL.

```mermaid
sequenceDiagram
    participant C as "GoSearch Client"
    participant W as "Website"
    
    C->>W: HTTP Request (username URL)
    W->>C: HTTP Response (with final URL)
    Note over C: Compare final URL with expected format
    alt URL matches expected format
        Note over C: Profile does not exist
    else URL does not match expected format
        Note over C: Profile exists
    end
```

Sources: [gosearch.go:504-573]()

## HTTP Request Handling

The website detection system makes HTTP requests with customizable settings based on each website's requirements.

### Request Configuration

```mermaid
flowchart LR
    req["HTTP Request"] --> ua["User Agent"]
    req --> redir["Redirect Handling"]
    req --> cook["Cookies"]
    req --> tls["TLS Config"]
    
    ua --> def["Default: Mozilla/5.0..."]
    ua --> cust["Custom (if specified)"]
    
    redir --> foll["Follow Redirects"]
    redir --> nofoll["Don't Follow Redirects"]
    
    cook --> none["No Cookies"]
    cook --> some["Website-specific Cookies"]
```

Sources: [gosearch.go:45-61](), [gosearch.go:504-768]()

### Common Request Components

Each detection strategy function implements similar HTTP request handling with these components:

1. **TLS Configuration**: Secure HTTPS connections with modern cipher suites
2. **Custom User-Agent**: Either default or website-specific
3. **Redirect Policy**: Based on website configuration
4. **Timeout Handling**: 120-second timeout for all requests
5. **Cookie Management**: Support for website-specific cookies
6. **Error Handling**: Comprehensive error handling for network issues

Sources: [gosearch.go:515-523](), [gosearch.go:577-585](), [gosearch.go:636-644](), [gosearch.go:706-714]()

## Parallel Processing

GoSearch processes websites concurrently using Go's goroutines to maximize efficiency when checking hundreds of websites.

```mermaid
sequenceDiagram
    participant M as "Main Function"
    participant S as "Search Function"
    participant WG as "WaitGroup"
    participant W1 as "Website 1 Worker"
    participant W2 as "Website 2 Worker"
    participant WN as "Website N Worker"
    
    M->>WG: Create WaitGroup
    M->>S: Call Search(data, username, waitgroup)
    S->>WG: Add(len(websites))
    
    par Concurrent Website Processing
        S->>W1: Launch goroutine for website 1
        S->>W2: Launch goroutine for website 2
        S->>WN: Launch goroutine for website N
    end
    
    W1->>WG: Done()
    W2->>WG: Done()
    WN->>WG: Done()
    
    M->>WG: Wait()
    Note over M: Process complete
```

Sources: [gosearch.go:769-802](), [gosearch.go:865-868]()

## Results Processing

When a profile is found, the results are:

1. Displayed in the console with color-coded output
2. Written to a text file named after the username
3. Counted in a thread-safe atomic counter

```mermaid
flowchart TD
    detection["Profile Detection"] -->|Profile Found| output["Output Processing"]
    
    output --> console["Console Output\n(Green Colored Text)"]
    output --> file["File Output\n(Username.txt)"]
    output --> counter["Atomic Counter\nIncrement"]
    
    detection -->|Profile Not Found| skip["Skip Output"]
```

Sources: [gosearch.go:569-572](), [gosearch.go:627-632](), [gosearch.go:693-698](), [gosearch.go:764-767](), [gosearch.go:155-167]()

## Integration with Main Workflow

The website detection system is integrated into GoSearch's main workflow, where it's launched as one of several parallel operations alongside other intelligence gathering functions.

```mermaid
flowchart TD
    main["main()"] --> args["Parse Arguments"]
    args --> data["Load Website Data"]
    data --> wg["Create WaitGroup"]
    
    wg --> par["Parallel Operations"]
    
    par --> wd["Website Detection\nSearch()"]
    par --> hr["HudsonRock Search"]
    par --> bd["BreachDirectory Search"]
    par --> pn["ProxyNova Search"]
    par --> ds["Domain Search"]
    
    wd --> wait["Wait for All Operations"]
    hr --> wait
    bd --> wait
    pn --> wait
    ds --> wait
    
    wait --> results["Display Final Results"]
```

Sources: [gosearch.go:809-909](), [gosearch.go:865-868]()

## Handling False Positives

The system includes an option to filter out potential false positives from websites with unknown or unreliable detection methods:

1. The `-no-false-positives` flag controls this behavior
2. Websites with `errorType: "unknown"` are treated as potential false positives
3. These are only displayed when false positive filtering is disabled

Sources: [gosearch.go:793-799](), [gosearch.go:814-817](), [gosearch.go:852-861]()

## Performance Considerations

The website detection system employs several techniques to optimize performance:

1. **Parallel Processing**: Goroutines for concurrent website checking
2. **Efficient JSON Parsing**: Using the high-performance `bytedance/sonic` JSON library
3. **Connection Reuse**: HTTP transport configured for connection pooling
4. **Timeout Handling**: Preventing hung requests with 120-second timeouts
5. **Memory Efficiency**: Reading response bodies only when needed for content analysis

Sources: [gosearch.go:18-20](), [gosearch.go:515-523](), [gosearch.go:865-868]()

---

# Page: Website Profile Configuration

# Website Profile Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



This document explains the structure and purpose of the `data.json` file in the GoSearch system, which serves as the configuration database for all websites that GoSearch can search across. It details how website profiles are defined, the detection strategies they employ, and how the system processes these configurations to detect user profiles.

For information about the different detection strategies used to determine if a username exists on a website, see [Detection Strategies](#3.2).

## Overview

The Website Profile Configuration is a core component of GoSearch that defines how the system interacts with different websites when searching for usernames. Rather than hardcoding website detection logic, GoSearch uses a data-driven approach where website behavior and detection methods are defined in a JSON configuration file.

```mermaid
flowchart TD
    subgraph "Website Profile Configuration System"
        J["data.json File"] --> |"Fetched at runtime"| U["UnmarshalJSON()"]
        U --> |"Parses into"| D["Data Struct"]
        D --> |"Contains array of"| W["Website Structs"]
        W --> |"Used by"| S["Search Function"]
        S --> |"Calls appropriate"| DM["Detection Methods"]
    end
    
    DM --> SC["MakeRequestWithErrorCode()"]
    DM --> EM["MakeRequestWithErrorMsg()"]
    DM --> PP["MakeRequestWithProfilePresence()"]
    DM --> RU["MakeRequestWithResponseURL()"]
```

Sources: [gosearch.go:117-153](), [gosearch.go:65-85](), [gosearch.go:770-802]()

## Configuration Structure

The website profiles are defined in the `data.json` file, which is structured as an array of website objects under the `websites` key. Each website object contains properties that determine how GoSearch interacts with the website and detects user profiles.

### Website Object Properties

```mermaid
classDiagram
    class "Website Structure" {
        String name
        String base_url
        String url_probe?
        Boolean follow_redirects
        String user_agent?
        String errorType
        String errorMsg?
        Integer errorCode?
        String response_url?
        Array<Cookie> cookies?
    }
    
    class "Cookie Structure" {
        String name
        String value
    }
    
    "Website Structure" --> "Cookie Structure" : contains 0..*
```

Sources: [gosearch.go:65-76](), [gosearch.go:82-85]()

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | String | Yes | The human-readable name of the website |
| `base_url` | String | Yes | The URL template for the user profile, with `{}` as a placeholder for the username |
| `url_probe` | String | No | An alternative URL to check for the existence of a profile |
| `follow_redirects` | Boolean | Yes | Whether to follow HTTP redirects when making requests |
| `user_agent` | String | No | A custom User-Agent header to use for requests (defaults to a Firefox User-Agent) |
| `errorType` | String | Yes | The strategy to use to determine if a profile exists |
| `errorMsg` | String | No | The error message to look for in the response body |
| `errorCode` | Integer | No | The HTTP status code that indicates a profile does not exist |
| `response_url` | String | No | The expected response URL pattern for redirection checks |
| `cookies` | Array | No | A list of cookies to include in the request |

Sources: [gosearch.go:65-76](), [data.json:3-1923]()

## Detection Strategies

GoSearch supports multiple detection strategies, determined by the `errorType` property in each website profile:

```mermaid
flowchart TD
    S["Search() Function"] --> |"For each website"| E["Error Type?"]
    
    E --> |"status_code"| SC["MakeRequestWithErrorCode()"]
    E --> |"errorMsg"| EM["MakeRequestWithErrorMsg()"]
    E --> |"profilePresence"| PP["MakeRequestWithProfilePresence()"]
    E --> |"response_url"| RU["MakeRequestWithResponseURL()"]
    E --> |"unknown"| UK["Handle as potential false positive"]
    
    SC --> |"Compare status code"| R["Determine if profile exists"]
    EM --> |"Search for error text"| R
    PP --> |"Check for profile indicator"| R
    RU --> |"Verify response URL"| R
    UK --> |"Always report"| R
```

Sources: [gosearch.go:770-802](), [gosearch.go:504-768]()

### Status Code Detection

Uses HTTP status codes to determine if a profile exists. If the response status code is not equal to the specified `errorCode`, the profile is considered to exist.

Example from `data.json`:
```json
{
  "name": "GitHub",
  "base_url": "https://github.com/{}",
  "follow_redirects": true,
  "errorType": "status_code"
}
```

Sources: [gosearch.go:576-633](), [data.json:17-22]()

### Error Message Detection

Looks for a specific error message in the response body. If the error message is not found, the profile is considered to exist.

Example from `data.json`:
```json
{
  "name": "Instagram",
  "base_url": "https://instagram.com/{}",
  "url_probe": "https://imginn.com/{}",
  "follow_redirects": true,
  "errorType": "errorMsg",
  "errorMsg":"<title>Page Not Found - imginn.com</title>"
}
```

Sources: [gosearch.go:635-699](), [data.json:3-10]()

### Profile Presence Detection

Checks for the presence of a specific indicator in the response body. If the indicator is found, the profile is considered to exist.

Example from `data.json`:
```json
{
  "name": "Daily.dev",
  "base_url": "https://app.daily.dev/{}",
  "follow_redirects": true,
  "errorType": "profilePresence",
  "errorMsg": "{\"props\":{\"pageProps\":{\"user\":{\"id\":"
}
```

Sources: [gosearch.go:701-768](), [data.json:412-417]()

### Response URL Detection

Examines the final URL after any redirects. If the response URL matches a specific pattern, the profile is considered to exist.

Example from `data.json`:
```json
{
  "name": "Packagist",
  "base_url": "https://packagist.org/packages/{}/",
  "follow_redirects": true,
  "errorType": "response_url",
  "response_url": "https://packagist.org/search/?q={}&reason=vendor_not_found"
}
```

Sources: [gosearch.go:504-573](), [data.json:1597-1603]()

## Runtime Configuration Loading

At runtime, GoSearch fetches the latest `data.json` from the GitHub repository. This design ensures that users always have access to the most up-to-date website configurations without needing to manually update their installation.

```mermaid
sequenceDiagram
    participant "GoSearch" as G
    participant "GitHub" as GH
    participant "Websites" as W
    
    G->>+G: "main() starts"
    G->>+G: "UnmarshalJSON() called"
    G->>G: "Remove local data.json if exists"
    G->>+GH: "GET data.json from repository"
    GH-->>-G: "Return data.json content"
    G->>G: "Parse JSON into Data struct"
    G->>G: "Return Data struct"
    G->>G: "Search() function processes websites"
    loop For each website
        G->>+W: "Make HTTP request with appropriate strategy"
        W-->>-G: "Return HTTP response"
        G->>G: "Determine if profile exists"
    end
```

Sources: [gosearch.go:117-153](), [gosearch.go:838-842](), [gosearch.go:865-867]()

## Adding New Website Profiles

To add support for a new website, a new website profile must be added to the `data.json` file. The process involves:

1. Determining the URL structure for the website
2. Testing to identify the appropriate detection strategy
3. Adding the new profile to the `data.json` file with correct parameters

### Example: Adding a New Website

To add a new website called "ExampleSite" with status code detection:

```json
{
  "name": "ExampleSite",
  "base_url": "https://example.com/user/{}",
  "follow_redirects": true,
  "errorType": "status_code"
}
```

## Profile Configuration Examples

GoSearch contains over 200 website profiles in its configuration. Here are some representative examples showcasing different detection strategies:

### Social Media Platforms

```mermaid
flowchart LR
    subgraph "Social Media Profiles"
        I["Instagram"] --> |"errorMsg Strategy"| IP["<title>Page Not Found - imginn.com</title>"]
        T["Twitter/X"] --> |"unknown Strategy"| TP["Always reported (potential false positive)"]
        TK["TikTok"] --> |"profilePresence Strategy"| TKP["shareMeta"]
        R["Reddit"] --> |"errorMsg Strategy"| RP["<title>Reddit - Dive into anything</title>"]
    end
```

Sources: [data.json:3-49]()

### Development Platforms

```mermaid
flowchart LR
    subgraph "Developer Platforms"
        G["GitHub"] --> |"status_code Strategy"| GP["Non-error status code indicates profile exists"]
        GL["GitLab"] --> |"status_code Strategy"| GLP["Non-error status code indicates profile exists"]
        DC["Dev Community"] --> |"status_code Strategy"| DCP["Non-error status code indicates profile exists"]
        CF["CodeForces"] --> |"status_code Strategy"| CFP["API call to verify profile"]
    end
```

Sources: [data.json:17-22](), [data.json:522-527](), [data.json:406-410](), [data.json:844-849]()

### Websites with Custom Cookies

Some websites require specific cookies to be sent with the request:

```json
{
  "name": "Yandex Dzen",
  "base_url": "https://dzen.ru/{}",
  "follow_redirects": true,
  "errorType": "status_code",
  "cookies": [
    {
      "name": "zen_sso_checked",
      "value": "1"
    }
  ]
}
```

Sources: [data.json:199-210]()

## Special Cases and Considerations

### URL Probes

Some websites use an alternative URL for checking profile existence:

```mermaid
flowchart TD
    S["Search() Function"] --> |"For each website"| P{"Has url_probe?"}
    P -->|"Yes"| UP["Use URLProbe for request"]
    P -->|"No"| BU["Use BaseURL for request"]
    UP --> D["Detect with appropriate strategy"]
    BU --> D
```

Sources: [gosearch.go:770-802]()

### Following Redirects

The `follow_redirects` property determines whether HTTP redirects should be followed. This is important for websites where redirects indicate whether a profile exists or not:

```json
{
  "name": "Ko-fi",
  "base_url": "https://ko-fi.com/{}",
  "follow_redirects": false,
  "errorType": "status_code",
  "errorCode": 302
}
```

Sources: [gosearch.go:524-528](), [gosearch.go:586-590](), [gosearch.go:645-649](), [gosearch.go:715-719](), [data.json:260-266]()

## Conclusion

The Website Profile Configuration system is a data-driven approach that allows GoSearch to maintain a large database of websites without requiring code changes. This design makes it easy to add support for new websites and update detection strategies for existing ones.

The configuration's flexibility enables GoSearch to handle the diverse ways websites indicate whether a user profile exists, from status codes and error messages to specific content indicators and URL patterns.

---

# Page: Detection Strategies

# Detection Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.json](data.json)
- [gosearch.go](gosearch.go)

</details>



This page documents the different methods GoSearch uses to determine if a username exists on a website. GoSearch employs multiple detection strategies to accurately identify user profiles across various platforms, as different websites implement different mechanisms to indicate whether a profile exists or not.

For information about the overall website profile configuration structure, see [Website Profile Configuration](#3.1).

## Overview of Detection Strategies

GoSearch implements four primary detection strategies, each designed to handle different types of website behaviors when checking for user profiles:

1. **Status Code Detection** - Determines existence by examining HTTP status codes
2. **Error Message Detection** - Looks for specific error text in the response body
3. **Profile Presence Detection** - Searches for indicators that confirm a profile exists
4. **Response URL Detection** - Analyzes the final URL after redirects

These strategies are selected based on how each website's user profile system works, ensuring the most accurate detection method is used.

```mermaid
flowchart TD
    User[/"Username Input"/] --> BuildURL["Build URL with Username"]
    BuildURL --> Strategy["Select Detection Strategy"]
    
    Strategy -->|"errorType = status_code"| StatusCode["Status Code Detection"]
    Strategy -->|"errorType = errorMsg"| ErrorMsg["Error Message Detection"]
    Strategy -->|"errorType = profilePresence"| ProfilePresence["Profile Presence Detection"]
    Strategy -->|"errorType = response_url"| ResponseURL["Response URL Detection"]
    
    StatusCode --> Result["Determine Profile Existence"]
    ErrorMsg --> Result
    ProfilePresence --> Result
    ResponseURL --> Result
    
    Result -->|"Profile Exists"| Output[/"Display & Save Profile URL"/]
    Result -->|"Profile Not Found"| Skip["Skip (No Output)"]
```

Sources: [gosearch.go:770-802](), [gosearch.go:65-76]()

## Detection Strategy Types

### Status Code Detection

This strategy checks if the HTTP status code of the response matches an expected error code. If the status code differs from the expected error code, GoSearch determines the profile exists.

```mermaid
sequenceDiagram
    participant GoSearch
    participant Website
    
    GoSearch->>Website: Request profile URL
    Website->>GoSearch: Return HTTP response
    Note over GoSearch: Check status code
    
    alt Status code != website.ErrorCode
        GoSearch->>GoSearch: Profile exists
    else Status code == website.ErrorCode
        GoSearch->>GoSearch: Profile doesn't exist
    end
```

**Implementation Details:**
- Function: `MakeRequestWithErrorCode`
- Used when `errorType` is set to `status_code` in website configuration
- Considers status codes >= 400 as failures (separate from the strategy logic)

Sources: [gosearch.go:576-633]()

### Error Message Detection

This strategy searches for specific error text in the response body. If the error message is absent, GoSearch determines the profile exists.

```mermaid
sequenceDiagram
    participant GoSearch
    participant Website
    
    GoSearch->>Website: Request profile URL
    Website->>GoSearch: Return HTTP response with body
    Note over GoSearch: Examine response body
    
    alt Error message NOT found in body
        GoSearch->>GoSearch: Profile exists
    else Error message found in body
        GoSearch->>GoSearch: Profile doesn't exist
    end
```

**Implementation Details:**
- Function: `MakeRequestWithErrorMsg`
- Used when `errorType` is set to `errorMsg` in website configuration
- The specific error message to search for is defined in the `errorMsg` field
- Common examples include "User not found", "Page not found", or profile-specific error messages

Sources: [gosearch.go:635-699]()

### Profile Presence Detection

This strategy is the reverse of Error Message Detection. It searches for indicators that confirm a profile exists. If the indicator is found, GoSearch determines the profile exists.

```mermaid
sequenceDiagram
    participant GoSearch
    participant Website
    
    GoSearch->>Website: Request profile URL
    Website->>GoSearch: Return HTTP response with body
    Note over GoSearch: Examine response body
    
    alt Profile indicator found in body
        GoSearch->>GoSearch: Profile exists
    else Profile indicator not found in body
        GoSearch->>GoSearch: Profile doesn't exist
    end
```

**Implementation Details:**
- Function: `MakeRequestWithProfilePresence`
- Used when `errorType` is set to `profilePresence` in website configuration
- The profile indicator to search for is defined in the `errorMsg` field (despite the name)
- Useful for sites that have consistent elements on profile pages but not on error pages

Sources: [gosearch.go:701-768]()

### Response URL Detection

This strategy examines the final URL after any redirections. If the final URL doesn't match an expected pattern, GoSearch determines the profile exists.

```mermaid
sequenceDiagram
    participant GoSearch
    participant Website
    
    GoSearch->>Website: Request profile URL
    Website->>GoSearch: Return HTTP response (possibly after redirects)
    Note over GoSearch: Check final response URL
    
    alt Response URL != expected URL
        GoSearch->>GoSearch: Profile exists
    else Response URL == expected URL
        GoSearch->>GoSearch: Profile doesn't exist
    end
```

**Implementation Details:**
- Function: `MakeRequestWithResponseURL`
- Used when `errorType` is set to `response_url` in website configuration
- The expected URL pattern is defined in the `response_URL` field
- Especially useful for websites that always return 200 status codes but redirect to different URLs

Sources: [gosearch.go:504-573]()

## Strategy Configuration in data.json

Each website in the `data.json` file specifies which detection strategy to use through the `errorType` field. The additional fields required depend on the strategy:

| Strategy | Required Field(s) | Example Configuration |
|----------|------------------|------------------------|
| Status Code | `errorCode` | `"errorType": "status_code", "errorCode": 302` |
| Error Message | `errorMsg` | `"errorType": "errorMsg", "errorMsg": "No such user."` |
| Profile Presence | `errorMsg` (contains the indicator) | `"errorType": "profilePresence", "errorMsg": "shareMeta"` |
| Response URL | `response_url` | `"errorType": "response_url", "response_url": "search/?q={}"` |

Additionally, websites can specify:
- `follow_redirects` - Whether to follow HTTP redirects
- `user_agent` - Custom User-Agent header
- `cookies` - Custom cookies to send with the request
- `url_probe` - Alternative URL to check (different from the profile URL)

```mermaid
flowchart LR
    subgraph "Website Configuration"
        config[("data.json\nWebsite Entries")]
    end
    
    subgraph "Detection Strategy System"
        Search["Search Function"]
        StatusCode["MakeRequestWithErrorCode"]
        ErrorMsg["MakeRequestWithErrorMsg"]
        ProfilePresence["MakeRequestWithProfilePresence"]
        ResponseURL["MakeRequestWithResponseURL"]
    end
    
    config -->|"errorType = status_code"| StatusCode
    config -->|"errorType = errorMsg"| ErrorMsg
    config -->|"errorType = profilePresence"| ProfilePresence
    config -->|"errorType = response_url"| ResponseURL
    
    Search --> StatusCode
    Search --> ErrorMsg
    Search --> ProfilePresence
    Search --> ResponseURL
```

Sources: [gosearch.go:770-802](), [data.json:1-1925]()

## Examples of Strategy Selection

Different websites require different detection strategies based on how they handle non-existent profiles:

1. **GitHub** uses status code detection because it returns a 404 for non-existent profiles
2. **Reddit** uses error message detection because it returns a generic page with a specific title
3. **TikTok** uses profile presence detection looking for the "shareMeta" string that only appears on valid profiles
4. **Packagist** uses response URL detection because it redirects to a search page for non-existent profiles

Here's a comparison of some popular websites and their detection strategies:

| Website | Strategy | Detection Indicator | Notes |
|---------|----------|---------------------|-------|
| GitHub | Status Code | HTTP status | Returns 404 for non-existent profiles |
| Instagram | Error Message | Page title text | Uses "<title>Page Not Found - imginn.com</title>" |
| Reddit | Error Message | Page title | Checks for "<title>Reddit - Dive into anything</title>" |
| TikTok | Profile Presence | "shareMeta" text | Looks for text only present in valid profiles |
| Ko-fi | Status Code | Status 302 | Non-existent profiles return 302 redirect |

Sources: [data.json:4-21](), [data.json:24-29](), [data.json:43-49](), [data.json:261-266]()

## Handling False Positives

Some websites don't provide reliable indicators for profile existence. GoSearch handles these cases with the `unknown` error type:

```go
default:
    // if false positives are disabled, then we can print false positives
    if !noFalsePositives {
        fmt.Println(Yellow+"[?]", website.Name+":", url+Reset)
        WriteToFile(username, "[?] "+url+"\n")
        count.Add(1)
    }
```

When the `errorType` is set to `unknown` or is invalid, GoSearch can either:
1. Show the result marked with a yellow "?" if `--no-false-positives` is not enabled
2. Skip showing the result entirely if `--no-false-positives` is enabled

This allows users to control whether they want to see potentially unreliable results.

Sources: [gosearch.go:793-798](), [gosearch.go:851-861]()

## Detection Process Flow

The complete detection process involves several steps:

```mermaid
stateDiagram-v2
    [*] --> ParseWebsiteConfig: Load website from data.json
    ParseWebsiteConfig --> BuildURL: Create profile URL with username
    BuildURL --> SelectStrategy: Check errorType
    
    SelectStrategy --> StatusCodeCheck: errorType=status_code
    SelectStrategy --> ErrorMsgCheck: errorType=errorMsg
    SelectStrategy --> ProfilePresenceCheck: errorType=profilePresence
    SelectStrategy --> ResponseURLCheck: errorType=response_url
    SelectStrategy --> UnknownStrategy: errorType=unknown
    
    StatusCodeCheck --> MakeHTTPRequest
    ErrorMsgCheck --> MakeHTTPRequest
    ProfilePresenceCheck --> MakeHTTPRequest
    ResponseURLCheck --> MakeHTTPRequest
    
    MakeHTTPRequest --> CheckFailureStatus: Check if status >= 400
    CheckFailureStatus --> [*]: Status indicates failure
    CheckFailureStatus --> EvaluateStrategy: Status indicates success
    
    EvaluateStrategy --> ProfileExists: Strategy indicates profile exists
    EvaluateStrategy --> ProfileNotExists: Strategy indicates profile doesn't exist
    
    ProfileExists --> OutputResults: Print and save result
    ProfileNotExists --> [*]: Skip output
    UnknownStrategy --> FalsePositiveCheck: Check --no-false-positives flag
    
    FalsePositiveCheck --> OutputAsUncertain: Flag not set
    FalsePositiveCheck --> [*]: Flag set
    
    OutputAsUncertain --> OutputResults
    OutputResults --> [*]
```

Sources: [gosearch.go:770-802](), [gosearch.go:576-633](), [gosearch.go:635-699](), [gosearch.go:701-768](), [gosearch.go:504-573]()

## Request Handling Details

All detection strategies share common request handling code:

1. Configure a transport with TLS settings
2. Create an HTTP client with timeout
3. Set up redirect handling based on the `follow_redirects` field
4. Use custom or default User-Agent
5. Add any required cookies
6. Make the HTTP request
7. Check for errors and status code >= 400
8. Apply the specific detection strategy logic

This consistent handling ensures all requests are made in a standard way, with strategy-specific logic applied only to the response evaluation.

Sources: [gosearch.go:517-523](), [gosearch.go:530-550](), [gosearch.go:578-616](), [gosearch.go:702-746]()

## Conclusion

GoSearch's detection strategies provide a flexible system for determining profile existence across a wide variety of websites. By selecting the appropriate strategy for each website, GoSearch can accurately identify user profiles while minimizing false positives.

The system is designed to be extensible through the `data.json` configuration file, allowing new websites to be added without code changes by simply specifying the appropriate detection strategy and parameters.

---

# Page: HTTP Request Handling

# HTTP Request Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document details how GoSearch manages HTTP requests and responses when searching for usernames across various websites and external services. The page focuses on the HTTP client configuration, detection strategies, request flows, and specialized request handling used throughout the application.

For information about the website profile configuration that determines which URLs to check, see [Website Profile Configuration](#3.1). For details on the different detection strategies, see [Detection Strategies](#3.2).

## HTTP Client Configuration

GoSearch implements a standardized approach to HTTP requests with carefully configured HTTP clients tailored for security and reliability. All HTTP request handling functions use similar client configurations with the following common characteristics:

```mermaid
flowchart TD
    subgraph "HTTP Client Configuration"
        tlsConfig["TLS Configuration"]
        transport["HTTP Transport"]
        client["HTTP Client"]
        redirectPolicy["Redirect Policy"]
        userAgent["User-Agent Headers"]
        cookies["Cookie Handling"]
        
        tlsConfig --> transport
        transport --> client
        redirectPolicy --> client
        userAgent --> client
        cookies --> client
    end
    
    tlsConfig --> |"MinVersion: TLS 1.2\nModern Cipher Suites\nPreferred Curves"| transport
    transport --> |"Custom Transport with TLS Settings"| client
    redirectPolicy --> |"follow_redirects Setting"| client
    userAgent --> |"Default or Custom"| client
    cookies --> |"Custom Site Cookies"| client
```

### TLS Configuration

GoSearch uses a secure TLS configuration to ensure all HTTPS connections meet modern security standards:

```go
var tlsConfig = &tls.Config{
    MinVersion: tls.VersionTLS12,
    CipherSuites: []uint16{
        tls.TLS_ECDHE_ECDSA_WITH_AES_128_GCM_SHA256,
        tls.TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256,
        tls.TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384,
        tls.TLS_ECDHE_RSA_WITH_AES_256_GCM_SHA384,
        tls.TLS_ECDHE_ECDSA_WITH_CHACHA20_POLY1305_SHA256,
        tls.TLS_ECDHE_RSA_WITH_CHACHA20_POLY1305_SHA256,
    },
    CurvePreferences: []tls.CurveID{tls.X25519, tls.CurveP256, tls.CurveP384},
}
```

This configuration is used consistently across all HTTP request functions to create secure transports.

Sources: [gosearch.go:50-61]()

### HTTP Client Timeouts and Transports

Each HTTP client is configured with:

- 120-second timeout to handle slow-responding websites
- Custom transport with TLS configuration
- Configurable redirect handling based on website settings

```go
transport := &http.Transport{
    TLSClientConfig: tlsConfig,
}

client := &http.Client{
    Timeout:   120 * time.Second,
    Transport: transport,
}
```

Sources: [gosearch.go:515-522](), [gosearch.go:577-584](), [gosearch.go:636-643](), [gosearch.go:706-713]()

## Request Types and Detection Strategies

GoSearch implements four primary request handling functions, each using a different detection strategy to determine if a username exists on a website.

```mermaid
flowchart TD
    subgraph "Detection Strategy Handlers"
        direction LR
        Search["Search Function"]
        MRWEC["MakeRequestWithErrorCode"]
        MRWEM["MakeRequestWithErrorMsg"]
        MRWPP["MakeRequestWithProfilePresence"]
        MRWRU["MakeRequestWithResponseURL"]
        
        Search --> |"status_code"| MRWEC
        Search --> |"errorMsg"| MRWEM
        Search --> |"profilePresence"| MRWPP
        Search --> |"response_url"| MRWRU
    end
    
    MRWEC --> |"Makes Request\nChecks Status Code"| Website1["Target Website"]
    MRWEM --> |"Makes Request\nChecks Error Messages"| Website2["Target Website"]
    MRWPP --> |"Makes Request\nChecks Profile Indicators"| Website3["Target Website"]
    MRWRU --> |"Makes Request\nChecks Response URL"| Website4["Target Website"]
```

Each strategy inspects different aspects of the HTTP response:

1. **Error Code Detection** - Compares the response status code against an expected error code
2. **Error Message Detection** - Searches for specific error messages in the response body
3. **Profile Presence Detection** - Looks for profile indicators in the response body
4. **Response URL Detection** - Examines the final URL after redirects

Sources: [gosearch.go:504-573](), [gosearch.go:576-633](), [gosearch.go:635-699](), [gosearch.go:701-768]()

### Request Flow

The typical flow for an HTTP request in GoSearch follows this sequence:

```mermaid
sequenceDiagram
    participant S as Search Function
    participant C as HTTP Client
    participant W as Website
    participant R as Results Processor
    
    S->>S: Build URL with username
    S->>S: Determine detection strategy
    S->>C: Create configured client
    S->>C: Set headers/cookies
    C->>W: Send HTTP request
    W->>C: Return response
    C->>S: Process response
    
    alt Error Code Strategy
        S->>S: Check status code
    else Error Message Strategy
        S->>S: Search response body for error message
    else Profile Presence Strategy
        S->>S: Search response body for profile indicators
    else Response URL Strategy
        S->>S: Check final response URL
    end
    
    S->>R: Report profile existence
    R->>R: Display and log results
```

Sources: [gosearch.go:770-802]()

## Custom Headers and Cookie Handling

GoSearch supports custom headers and cookies for websites that require specific configurations to properly detect profiles:

### User-Agent Handling

GoSearch uses a default User-Agent string that mimics a modern Firefox browser but allows individual website configurations to override this with custom User-Agent values:

```go
userAgent := DefaultUserAgent
if website.UserAgent != "" {
    userAgent = website.UserAgent
}
req.Header.Set("User-Agent", userAgent)
```

Sources: [gosearch.go:530-533](), [gosearch.go:592-595](), [gosearch.go:650-653](), [gosearch.go:720-723]()

### Cookie Management

For websites that require specific cookies to be set:

```go
if website.Cookies != nil {
    for _, cookie := range website.Cookies {
        cookieObj := &http.Cookie{
            Name:  cookie.Name,
            Value: cookie.Value,
        }
        req.AddCookie(cookieObj)
    }
}
```

Sources: [gosearch.go:543-551](), [gosearch.go:605-613](), [gosearch.go:664-672](), [gosearch.go:734-742]()

## Redirect Handling

GoSearch's HTTP clients can be configured to either follow or not follow redirects based on the website's requirements:

```go
if !website.FollowRedirects {
    client.CheckRedirect = func(req *http.Request, via []*http.Request) error {
        return http.ErrUseLastResponse
    }
}
```

This is critical for certain detection strategies where the redirect behavior itself is used to determine if a profile exists.

Sources: [gosearch.go:524-528](), [gosearch.go:586-590](), [gosearch.go:645-649](), [gosearch.go:715-719]()

## Error Handling and Recovery

Each request function includes error handling at multiple points:

1. **Request Creation Errors**
   ```go
   req, err := http.NewRequest(http.MethodGet, url, nil)
   if err != nil {
       fmt.Printf("Error creating request: %v\n", err)
       return
   }
   ```

2. **Request Execution Errors**
   ```go
   res, err := client.Do(req)
   if err != nil {
       fmt.Printf("Error making GET request to %s: %v\n", url, err)
       return
   }
   ```

3. **Response Body Reading Errors**
   ```go
   body, err := io.ReadAll(res.Body)
   if err != nil {
       fmt.Printf("Error reading response body: %v\n", err)
       return
   }
   ```

Sources: [gosearch.go:535-537](), [gosearch.go:554-557](), [gosearch.go:597-600](), [gosearch.go:616-619](), [gosearch.go:656-659](), [gosearch.go:675-678](), [gosearch.go:726-729](), [gosearch.go:745-748]()

## Concurrency Model for HTTP Requests

GoSearch uses goroutines to make concurrent HTTP requests, which significantly improves performance when checking hundreds of websites:

```mermaid
flowchart TD
    Start["main()"] --> Data["UnmarshalJSON()"]
    Data --> Search["Search()"]
    
    Search --> |"Spawn Goroutines"| Goroutines
    
    subgraph "Goroutines"
        G1["Website 1 Request"]
        G2["Website 2 Request"]
        G3["Website 3 Request"]
        GN["Website N Request..."]
    end
    
    Goroutines --> |"Wait for completion"| WaitGroup["WaitGroup"]
    WaitGroup --> Results["Aggregated Results"]
```

Each website check is executed in its own goroutine, with a WaitGroup ensuring all requests complete before proceeding:

```go
wg.Add(len(data.Websites))
go Search(data, username, *noFalsePositivesFlag, &wg)
wg.Wait()
```

Sources: [gosearch.go:770-802](), [gosearch.go:865-867]()

## Specialized HTTP Request Functions

### External API Requests

Besides the generic website checking functions, GoSearch includes specialized functions for interacting with external APIs:

1. **HudsonRock** - Checks if a username is associated with stealer malware
2. **SearchBreachDirectory** - Queries for leaked credentials
3. **SearchProxyNova** - Searches for compromised passwords
4. **CrackHash** - Uses Weakpass API to crack password hashes

Each of these functions follows the same HTTP client configuration principles but has custom response parsing for the specific API.

```mermaid
flowchart LR
    subgraph "External API Requests"
        HR["HudsonRock Function"]
        BD["BreachDirectory Function"]
        PN["SearchProxyNova Function"]
        CH["CrackHash Function"]
    end
    
    HR --> |"Fetch Stealer Info"| HRA["HudsonRock API"]
    BD --> |"Fetch Breach Data"| BDA["BreachDirectory API"]
    PN --> |"Fetch Password Leaks"| PNA["ProxyNova API"]
    BD --> CH
    CH --> |"Crack Password Hash"| WP["Weakpass API"]
```

Sources: [gosearch.go:173-279](), [gosearch.go:371-423](), [gosearch.go:425-463](), [gosearch.go:465-502]()

### Domain Checking

The `SearchDomains` function makes HTTP requests to check if domains based on the username exist:

```go
for _, domain := range domains {
    url := "http://" + domain
    req, err := http.NewRequest(http.MethodGet, url, nil)
    // ... make request and check response
}
```

This function handles network errors differently, specifically looking for "no such host" errors that indicate the domain doesn't exist.

Sources: [gosearch.go:321-369]()

## Performance Optimizations

GoSearch implements several optimizations for HTTP request handling:

1. **Concurrent requests** through goroutines
2. **Timeouts** to prevent hanging on slow services
3. **Early termination** by checking status codes before reading response bodies
4. **Controlled redirects** to avoid unnecessary requests
5. **Error recovery** to continue processing other sites when one fails

These optimizations allow GoSearch to efficiently check hundreds of websites in a minimal amount of time.

Sources: [gosearch.go:770-802]()

## Summary

GoSearch's HTTP request handling is built around four core request functions that implement different detection strategies. The system uses a secure, configurable HTTP client with modern TLS settings, custom headers, and cookie management. Concurrency through goroutines allows parallel processing of requests, significantly improving performance when checking multiple sites.

---

# Page: External Service Integrations

# External Service Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document details the external service integrations in GoSearch, explaining how the tool connects to third-party APIs to gather additional information about usernames beyond standard website profile checks. These integrations significantly enhance GoSearch's OSINT capabilities by providing data about breached credentials, exposure in stealer malware logs, and compromised passwords.

For information about the core website profile detection functionality, see [Website Detection](#3).

## Table of Contents
1. [Integration Overview](#integration-overview)
2. [HudsonRock Integration](#hudsonrock-integration)
3. [BreachDirectory Integration](#breachdirectory-integration)
4. [ProxyNova Integration](#proxynova-integration)
5. [Weakpass Integration](#weakpass-integration)

## Integration Overview

GoSearch uses four primary external service integrations to enhance its username search capabilities:

### External Services Integration Architecture

```mermaid
flowchart TD
    User([User]) -->|"Provides username"| Main["main()"]
    Main -->|"Username"| ServiceIntegrations["External Service Integrations"]
    
    subgraph "ServiceIntegrations"
        HR["HudsonRock()"] 
        BD["SearchBreachDirectory()"]
        PN["SearchProxyNova()"]
        WP["CrackHash()"]
    end
    
    HR -->|"Queries"| HRApi["HudsonRock API\ncavalier.hudsonrock.com"]
    BD -->|"Queries"| BDApi["BreachDirectory API\nvia gobreach library"]
    BD -->|"For password hashes"| WP
    PN -->|"Queries"| PNApi["ProxyNova API\napi.proxynova.com/comb"]
    WP -->|"Queries"| WPApi["Weakpass API\nweakpass.com"]
    
    HRApi -->|"Stealer malware data"| Results["Results Processing"]
    BDApi -->|"Breach data"| Results
    PNApi -->|"Compromised passwords"| Results
    WPApi -->|"Cracked hashes"| Results
    
    Results -->|"Formatted output"| Console["Console Output"]
    Results -->|"Saved results"| File["File Output"]
```

Sources: [gosearch.go:173-280](), [gosearch.go:371-423](), [gosearch.go:425-463](), [gosearch.go:465-502]()

### Integration Data Flow

```mermaid
sequenceDiagram
    participant Main as main()
    participant WG as WaitGroup
    participant HR as HudsonRock()
    participant BD as SearchBreachDirectory()
    participant PN as SearchProxyNova()
    participant WP as CrackHash()
    participant APIs as External APIs
    
    Main->>Main: Parse flags and username
    Main->>Main: Create WaitGroup
    
    Main->>+HR: Go HudsonRock(username, wg)
    HR->>+APIs: Query HudsonRock API
    APIs-->>-HR: Return stealer data
    HR-->>-Main: Process and display results
    
    Main->>+BD: Go SearchBreachDirectory(username, apikey, wg)
    BD->>+APIs: Query BreachDirectory API
    APIs-->>-BD: Return breach data
    BD->>+WP: CrackHash(hash)
    WP->>+APIs: Query Weakpass API
    APIs-->>-WP: Return cracked password
    WP-->>-BD: Return plaintext password
    BD-->>-Main: Process and display results
    
    Main->>+PN: Go SearchProxyNova(username, wg)
    PN->>+APIs: Query ProxyNova API
    APIs-->>-PN: Return compromised passwords
    PN-->>-Main: Process and display results
```

Sources: [gosearch.go:809-909]()

## HudsonRock Integration

The HudsonRock integration queries HudsonRock's Cybercrime Intelligence Database to check if a username is associated with any computers infected by info-stealer malware.

### HudsonRock Data Structure

```mermaid
classDiagram
    class HudsonRockResponse {
        +string message
        +[]Stealer stealers
    }
    
    class Stealer {
        +int totalCorporateServices
        +int totalUserServices
        +string dateCompromised
        +string stealerFamily
        +string computerName
        +string operatingSystem
        +string malwarePath
        +interface{} antiviruses
        +string ip
        +[]string topPasswords
        +[]string topLogins
    }
    
    HudsonRockResponse "1" --> "*" Stealer : contains
```

Sources: [gosearch.go:87-104]()

### Implementation Details

The `HudsonRock` function performs the following operations:

1. Makes an HTTP GET request to the HudsonRock API endpoint
2. Unmarshals the JSON response into a `HudsonRockResponse` struct
3. Processes the response to extract stealer malware information
4. Displays and writes the results to a file

```
Endpoint: https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-username?username={username}
```

| Response Field | Description |
|----------------|-------------|
| stealerFamily | Name of the malware family that infected the device |
| dateCompromised | Date when the device was compromised |
| computerName | Name of the infected computer |
| operatingSystem | OS of the infected device |
| malwarePath | File path where the malware was installed |
| antiviruses | List of antiviruses installed on the system |
| topPasswords | List of most common passwords found on the device |
| topLogins | List of most common login credentials found |

Sources: [gosearch.go:173-280]()

## BreachDirectory Integration

The BreachDirectory integration checks for compromised credentials via the BreachDirectory API, retrieving information about breached accounts and their associated password hashes.

### Implementation Details

GoSearch uses the `github.com/ibnaleem/gobreach` library to access the BreachDirectory API. The `SearchBreachDirectory` function:

1. Creates a new BreachDirectory client using the provided API key
2. Searches for the username in the breach database
3. Attempts to crack any password hashes using the Weakpass API
4. Displays and saves the results

```
API Client: gobreach.NewBreachDirectoryClient(apikey)
Method: client.Search(username)
```

The BreachDirectory API requires an API key, which can be obtained at RapidAPI (10 lookups for free). The key is provided via the `-b` or `--breach-directory` command-line flag.

Sources: [gosearch.go:425-463]()

## ProxyNova Integration

The ProxyNova integration searches for compromised passwords associated with a username using the ProxyNova API.

### ProxyNova Data Structure

```mermaid
classDiagram
    class ProxyNova {
        +int count
        +[]string lines
    }
```

Sources: [gosearch.go:112-115]()

### Implementation Details

The `SearchProxyNova` function:

1. Makes an HTTP GET request to the ProxyNova API endpoint
2. Unmarshals the JSON response into a `ProxyNova` struct
3. Processes the response to extract compromised email:password pairs
4. Displays and writes the results to a file

```
Endpoint: https://api.proxynova.com/comb?query={username}
```

The response contains email:password pairs related to the username, which are parsed and displayed to the user.

Sources: [gosearch.go:371-423]()

## Weakpass Integration

The Weakpass integration is used in conjunction with the BreachDirectory integration to crack password hashes obtained from breach data.

### Weakpass Data Structure

```mermaid
classDiagram
    class WeakpassResponse {
        +string type
        +string hash
        +string pass
    }
```

Sources: [gosearch.go:106-110]()

### Implementation Details

The `CrackHash` function:

1. Takes a hash obtained from BreachDirectory
2. Makes an HTTP GET request to the Weakpass API endpoint
3. Unmarshals the JSON response into a `WeakpassResponse` struct
4. Returns the cracked password or an empty string if cracking failed

```
Endpoint: https://weakpass.com/api/v1/search/{hash}.json
```

Sources: [gosearch.go:465-502]()

## Integration Flow in Main Execution

In the main execution flow, these service integrations are called concurrently using goroutines and synchronized with a WaitGroup:

```mermaid
flowchart TD
    Start([Start]) --> ParseArgs["Parse command-line arguments"]
    ParseArgs --> WG["Create WaitGroup"]
    WG --> WebsiteSearch["Execute website search"]
    WebsiteSearch --> HR["Execute HudsonRock search\nwg.Add(1)\ngo HudsonRock(username, &wg)"]
    HR --> CheckBD{"BreachDirectory\nAPI key provided?"}
    CheckBD -->|"Yes"| BD["Execute BreachDirectory search\nwg.Add(1)\ngo SearchBreachDirectory(username, apikey, &wg)"]
    CheckBD -->|"No"| PN["Execute ProxyNova search\nwg.Add(1)\ngo SearchProxyNova(username, &wg)"]
    BD --> PN
    PN --> DS["Execute Domain search\nwg.Add(1)\ngo SearchDomains(username, domains, &wg)"]
    DS --> WG2["wg.Wait()"]
    WG2 --> Results["Display results summary"]
    Results --> End([End])
```

Sources: [gosearch.go:809-909]()

In this execution flow:

1. Each external service function is executed in a separate goroutine
2. The WaitGroup ensures all service calls complete before the program terminates
3. Results are printed to the console in real-time and saved to a file named after the username

This concurrent approach allows GoSearch to query multiple external services simultaneously, significantly improving performance when searching for username information.

---

# Page: HudsonRock Integration

# HudsonRock Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document details the integration between GoSearch and HudsonRock's Cybercrime Intelligence Database. The HudsonRock integration allows GoSearch to determine if a username has been associated with computers infected by information-stealing malware ("stealers").

## Overview

The HudsonRock integration queries the HudsonRock API to retrieve detailed information about potential malware infections associated with a searched username. This information includes stealer families, dates of compromise, affected computer details, and stolen credentials.

Sources: [gosearch.go:173-280](), [gosearch.go:872-874]()

## Integration Architecture

The following diagram illustrates how the HudsonRock integration fits into GoSearch's architecture:

```mermaid
flowchart TD
    subgraph "GoSearch Main Flow"
        main["main()"]
        wg["WaitGroup"]
    end
    
    subgraph "HudsonRock Integration"
        hudsonrock["HudsonRock() Function"]
        api["HudsonRock API"]
        response["Response Processing"]
        output["Results Output"]
    end
    
    main -->|"Creates"| wg
    main -->|"Starts goroutine\nwg.Add(1)"| hudsonrock
    hudsonrock -->|"HTTP GET Request"| api
    api -->|"JSON Response"| response
    response -->|"Parse Stealer Data"| output
    output -->|"Console Output\n(color-coded)"| console["Console"]
    output -->|"Persistent Storage"| file["{username}.txt"]
    hudsonrock -->|"wg.Done()"| wg
    main -->|"wg.Wait()"| results["Display Results"]
```

Sources: [gosearch.go:173-280](), [gosearch.go:872-874]()

## Data Structures

The HudsonRock integration uses two key data structures to handle API responses:

```mermaid
classDiagram
    class HudsonRockResponse {
        String message
        Stealer[] stealers
    }
    
    class Stealer {
        int total_corporate_services
        int total_user_services
        String date_compromised
        String stealer_family
        String computer_name
        String operating_system
        String malware_path
        interface{} antiviruses
        String ip
        String[] top_passwords
        String[] top_logins
    }
    
    HudsonRockResponse "1" --> "*" Stealer : contains
```

Sources: [gosearch.go:87-104]()

## API Integration Details

The HudsonRock function performs a direct query to the HudsonRock API endpoint with the username parameter.

| Component | Value |
|-----------|-------|
| API Endpoint | `https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-username` |
| HTTP Method | GET |
| Query Parameter | `username={username}` |
| Response Format | JSON |

Sources: [gosearch.go:176]()

## Response Processing

The function processes the API response based on whether the username is associated with infected computers:

### Negative Result Processing

When a username is not found in the stealer database, the function:
1. Displays a green-colored message to the console
2. Writes the result to the output file
3. Returns early from the function

Example message:
```
:: This username is not associated with a computer infected by an info-stealer.
```

Sources: [gosearch.go:199-202]()

### Positive Result Processing

When a username is found in the stealer database, the function:
1. Displays a detailed red-colored warning message to the console
2. For each stealer entry, outputs detailed information about:
   - Stealer malware family
   - Date of compromise
   - Computer name
   - Operating system
   - Malware path
   - Antivirus software present
   - IP address
   - Top passwords found
   - Top logins found
3. Writes all information to the output file

Sources: [gosearch.go:205-279]()

## Special Handling for Antiviruses Field

The `antiviruses` field in the stealer data can be returned in different formats from the API. The code has special handling for this field:

```mermaid
flowchart TD
    antiviruses["antiviruses field"]
    typecheck{"Type Check"}
    string["Handle as String"]
    array["Handle as Array"]
    join["Join Array Values"]
    output["Write to Output"]
    
    antiviruses --> typecheck
    typecheck -->|"is String"| string
    typecheck -->|"is []interface{}"| array
    array --> join
    string --> output
    join --> output
```

Sources: [gosearch.go:215-227](), [gosearch.go:254-266]()

## Separation of Console Output and File Output

The HudsonRock function uses two separate loops for processing stealer data:
1. First loop (lines 207-240): Formats and displays output to the console
2. Second loop (lines 246-279): Writes the same information to the output file

This separation improves performance by not interleaving console output and file I/O operations.

Sources: [gosearch.go:207-240](), [gosearch.go:246-279]()

## Integration with Main Execution Flow

The HudsonRock integration is executed concurrently in the main function:

```mermaid
sequenceDiagram
    participant main as Main Function
    participant wg as WaitGroup
    participant hr as HudsonRock Function
    participant api as HudsonRock API
    
    main->>main: Parse command-line flags
    main->>main: Set up environment
    main->>main: Create WaitGroup
    main->>main: Run website searches
    
    main->>wg: Add(1)
    main->>+hr: Start goroutine
    
    hr->>+api: HTTP GET request
    api-->>-hr: JSON response
    
    alt Username not associated with stealer
        hr->>hr: Display negative result
    else Username associated with stealer
        hr->>hr: Process stealer data
        hr->>hr: Display detailed information
        hr->>hr: Write to file
    end
    
    hr->>-wg: Done()
    main->>wg: Wait()
    main->>main: Continue with other operations
```

Sources: [gosearch.go:872-874](), [gosearch.go:173-280]()

## Output Example

When stealer information is found, the output includes comprehensive details about the infection:

| Field | Description |
|-------|-------------|
| Stealer Family | Type of malware (e.g., Redline, Raccoon, AZORult) |
| Date Compromised | When the infection occurred |
| Computer Name | Name of the infected computer |
| Operating System | OS of the infected computer |
| Malware Path | Location of the malware on the system |
| Antiviruses | Security software present on the system |
| IP | IP address of the infected computer |
| Top Passwords | Most common passwords found by the stealer |
| Top Logins | Most common login credentials found by the stealer |

Sources: [gosearch.go:207-240]()

## Error Handling

The HudsonRock function includes error handling for various failure points:
- Network request failures
- Response reading errors
- JSON parsing errors

Each error is reported with specific messaging that identifies where in the process the failure occurred.

Sources: [gosearch.go:179-196]()

## Integration Invocation

In the main function, the HudsonRock integration is invoked after the primary website searches and before other integrations like BreachDirectory or ProxyNova:

```
main() → Website searches → HudsonRock → BreachDirectory → ProxyNova → Domain searches
```

Sources: [gosearch.go:872-874]()

---

# Page: BreachDirectory Integration

# BreachDirectory Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document details the BreachDirectory integration in GoSearch, explaining how the tool leverages the BreachDirectory API to search for compromised credentials associated with a username. For information about other external service integrations, see [External Service Integrations](#4) and [HudsonRock Integration](#4.1).

## Overview

The BreachDirectory integration allows GoSearch to check if a username has appeared in known data breaches. When enabled with a valid API key, GoSearch will query the BreachDirectory service and attempt to recover plaintext passwords from leaked credential hashes using the Weakpass hash cracker service.

Sources: [gosearch.go:425-463]()

## Architecture

The diagram below illustrates how the BreachDirectory integration fits into the overall GoSearch architecture:

```mermaid
flowchart TD
    User(["User"])-->|"Provides username\nand API key"| CLI["Command Line Interface"]
    CLI-->|"Passes parameters"| MainFunction["main() function"]
    
    subgraph "BreachDirectory Integration"
        MainFunction-->|"Calls if API key\nis provided"| SearchBreachDirectory["SearchBreachDirectory()"]
        SearchBreachDirectory-->|"Creates client"| BreachClient["gobreach.NewBreachDirectoryClient()"]
        SearchBreachDirectory-->|"Searches for username"| BreachAPI["BreachDirectory API"]
        BreachAPI-->|"Returns breach data"| SearchBreachDirectory
        SearchBreachDirectory-->|"For password hashes"| CrackHash["CrackHash()"]
        CrackHash-->|"Attempts to crack"| WeakpassAPI["Weakpass API"]
        WeakpassAPI-->|"Returns plaintext\nif successful"| CrackHash
    end
    
    SearchBreachDirectory-->|"Displays results"| Console["Console Output"]
    SearchBreachDirectory-->|"Saves results"| File["Username.txt File"]
```

Sources: [gosearch.go:425-463](), [gosearch.go:465-502](), [gosearch.go:876-887]()

## Components

### 1. BreachDirectory Client

GoSearch uses the `gobreach` package to interface with the BreachDirectory API. This client handles API authentication and request formatting.

```mermaid
classDiagram
    class BreachDirectoryClient {
        NewBreachDirectoryClient(apiKey string) 
        Search(query string)
    }
    
    class SearchBreachDirectory {
        SearchBreachDirectory(username string, apikey string, wg *sync.WaitGroup)
    }
    
    SearchBreachDirectory --> BreachDirectoryClient: uses
```

Sources: [gosearch.go:425-432]()

### 2. Search Function

The `SearchBreachDirectory` function is the main entry point for the BreachDirectory integration:

| Component | Description |
|-----------|-------------|
| Function | `SearchBreachDirectory(username string, apikey string, wg *sync.WaitGroup)` |
| Purpose | Searches for compromised credentials associated with a username |
| Parameters | `username`: The username to search for<br>`apikey`: BreachDirectory API key<br>`wg`: WaitGroup for concurrency handling |
| Process | 1. Creates a BreachDirectory client with the provided API key<br>2. Searches for the username<br>3. For each result, attempts to crack any password hashes<br>4. Displays and logs the findings |

Sources: [gosearch.go:425-463]()

### 3. Hash Cracking

The `CrackHash` function attempts to recover plaintext passwords from hashes:

| Component | Description |
|-----------|-------------|
| Function | `CrackHash(hash string) string` |
| Purpose | Attempts to crack password hashes using the Weakpass service |
| Parameters | `hash`: The hash to crack |
| Returns | The plaintext password if successfully cracked, empty string otherwise |
| Process | 1. Sends the hash to the Weakpass API<br>2. Parses the JSON response<br>3. Returns the plaintext password if available |

Sources: [gosearch.go:465-502]()

## Data Flow

The diagram below illustrates the data flow during a BreachDirectory search operation:

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant BDSearch as SearchBreachDirectory()
    participant BDClient as gobreach.Client
    participant BDApi as BreachDirectory API
    participant Crack as CrackHash()
    participant WPApi as Weakpass API
    
    User->>Main: Provide username and API key
    Main->>BDSearch: Call with parameters
    
    BDSearch->>BDClient: Create client with API key
    BDSearch->>BDApi: Search for username
    BDApi-->>BDSearch: Return breach results
    
    loop For each breach result
        BDSearch->>Crack: Attempt to crack hash
        Crack->>WPApi: Query with hash
        WPApi-->>Crack: Return plaintext (if found)
        Crack-->>BDSearch: Return result
        BDSearch->>BDSearch: Display and log findings
    end
    
    BDSearch-->>Main: Return control
```

Sources: [gosearch.go:425-463](), [gosearch.go:465-502](), [gosearch.go:876-887]()

## Usage

### Command Line Parameters

The BreachDirectory integration is activated by providing an API key via command-line parameters:

| Flag | Long Flag | Description |
|------|-----------|-------------|
| `-b` | `--breach-directory` | API key for BreachDirectory service |

Examples:
```
gosearch -u username -b YOUR_API_KEY
gosearch --username username --breach-directory YOUR_API_KEY
```

Sources: [gosearch.go:817-818](), [gosearch.go:876-887]()

### API Key Acquisition

Users need to obtain a BreachDirectory API key from RapidAPI:
- Free tier: 10 lookups
- API endpoint: https://rapidapi.com/rohan-patra/api/breachdirectory

Source: [gosearch.go:428]()

## Results Handling

### Console Output

Results are displayed in the console with color-coded formatting:
- Green: Successful breach findings, with password and source details
- Red: No breaches found for the username

### File Output

All results are also written to a text file named after the searched username (e.g., `username.txt`).

Sources: [gosearch.go:442-462]()

## Integration with Overall Workflow

The BreachDirectory integration is executed as part of the main GoSearch workflow:

```mermaid
flowchart LR
    Main["main()"]-->Website["Search() Website Profiles"]
    Main-->Hudson["HudsonRock() Intelligence"]
    Main-->|"If API key\nprovided"| Breach["SearchBreachDirectory()"]
    Main-->ProxyNova["SearchProxyNova() Password Leaks"]
    Main-->Domain["SearchDomains() Domain Names"]
    
    Breach-->|"For password\nhashes"| HashCrack["CrackHash()"]
```

Sources: [gosearch.go:809-909]()

## Error Handling

The BreachDirectory integration includes error handling for:
- API client creation failures
- Search request failures
- Hash cracking failures
- JSON parsing errors

When errors occur during API client creation or search operations, the function will log the error and terminate using `log.Fatal()`. For hash cracking operations, errors are logged but execution continues.

Sources: [gosearch.go:430-432](), [gosearch.go:437-439](), [gosearch.go:483-484](), [gosearch.go:497-499]()

## Dependencies

The BreachDirectory integration relies on the following external packages:

| Package | Purpose |
|---------|---------|
| `github.com/ibnaleem/gobreach` | Client library for the BreachDirectory API |
| `github.com/bytedance/sonic` | Fast JSON parser for processing API responses |

Sources: [gosearch.go:18-20]()

---

# Page: ProxyNova Integration

# ProxyNova Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



This document details the ProxyNova integration in GoSearch, which is used to search for compromised passwords associated with a username. The ProxyNova API provides access to a database of leaked credentials, offering an additional source of intelligence beyond website profile searches and other breach detection methods.

For information about other external service integrations, see [External Service Integrations](#4) and its related pages on [HudsonRock Integration](#4.1) and [BreachDirectory Integration](#4.2).

## Overview

The ProxyNova integration allows GoSearch to query a database of leaked credentials to determine if a username has had any associated passwords exposed in data breaches. This is accomplished by making an API request to ProxyNova's service and processing the returned data.

Sources: [gosearch.go:371-423]()

## Integration Architecture

### ProxyNova Integration Flow

```mermaid
flowchart TD
    subgraph "GoSearch Main Process"
        Main["main()"]
        WG["WaitGroup"]
    end

    subgraph "ProxyNova Integration"
        SearchProxyNova["SearchProxyNova()"]
        APIRequest["API Request"]
        ResponseProcessing["Response Processing"]
        ResultsOutput["Results Output"]
    end

    Main -->|"Creates & passes"| WG
    WG -->|"Added to"| SearchProxyNova
    Main -->|"Calls as goroutine"| SearchProxyNova
    SearchProxyNova -->|"Makes"| APIRequest
    APIRequest -->|"Returns data"| ResponseProcessing
    ResponseProcessing -->|"Formats"| ResultsOutput
    ResultsOutput -->|"Writes to console"| Console["Console Output"]
    ResultsOutput -->|"Writes to file"| File["File Output"]
    SearchProxyNova -->|"Done()"| WG
```

Sources: [gosearch.go:371-423](), [gosearch.go:889-893]()

## Data Structures

The ProxyNova integration uses a dedicated struct to unmarshal the API response:

```mermaid
classDiagram
    class ProxyNova {
        Count int
        Lines []string
    }
```

The `ProxyNova` struct has two fields:
- `Count`: The number of compromised passwords found
- `Lines`: An array of strings, each containing credential information in the format "email:password"

Sources: [gosearch.go:112-115]()

## Implementation Details

### API Endpoint

The integration makes requests to the ProxyNova API endpoint:

```
https://api.proxynova.com/comb?query={username}
```

Where `{username}` is replaced with the username being searched.

Sources: [gosearch.go:379]()

### Request Flow

```mermaid
sequenceDiagram
    participant main as Main Function
    participant wg as WaitGroup
    participant spn as SearchProxyNova
    participant api as ProxyNova API
    participant file as Output File

    main->>wg: Add(1)
    main->>spn: Call as goroutine(username, wg)
    spn->>+api: GET /comb?query={username}
    api-->>-spn: Return JSON response
    
    alt successful response with count > 0
        spn->>spn: Parse credentials
        spn->>console: Print found credentials
        spn->>file: Write found credentials
    else no results
        spn->>console: Print no compromised passwords found
    end
    
    spn->>wg: Done()
```

Sources: [gosearch.go:371-423](), [gosearch.go:889-893]()

### Function Implementation

The `SearchProxyNova` function:

1. Notifies the user that a search is being performed
2. Creates an HTTP client and request to the ProxyNova API
3. Sends the request and processes the response
4. If compromised passwords are found:
   - Parses each line to extract email and password
   - Displays the information in the console
   - Writes the information to the output file
5. If no compromised passwords are found, notifies the user

Sources: [gosearch.go:371-423]()

### Response Processing

When credentials are found, the function parses each entry in the `Lines` array:

1. Splits each line using ":" as a delimiter
2. Extracts the email (first part) and password (second part)
3. Displays these values to the user with appropriate formatting
4. Writes the information to the output file

Sources: [gosearch.go:407-419]()

## Integration with GoSearch Workflow

The ProxyNova integration is executed concurrently with other components in GoSearch:

```mermaid
flowchart LR
    subgraph "Core Process"
        Main["main()"]
    end

    subgraph "Concurrent Operations"
        Search["Website Search"]
        HudsonRock["HudsonRock Search"]
        BreachDirectory["BreachDirectory Search"]
        ProxyNova["ProxyNova Search"]
        DomainSearch["Domain Search"]
    end

    Main -->|"goroutine"| Search
    Main -->|"goroutine"| HudsonRock
    Main -->|"goroutine"| BreachDirectory
    Main -->|"goroutine"| ProxyNova
    Main -->|"goroutine"| DomainSearch
    
    Search --> Results["Results Collection"]
    HudsonRock --> Results
    BreachDirectory --> Results
    ProxyNova --> Results
    DomainSearch --> Results
    
    Results --> Output["User Output"]
```

Sources: [gosearch.go:889-893](), [gosearch.go:864-900]()

## Error Handling

The ProxyNova integration includes error handling for:

1. Request creation errors
2. HTTP request errors
3. Response body reading errors
4. JSON unmarshalling errors

In each case, the function logs the error and returns early if an error occurs, ensuring graceful degradation of functionality.

Sources: [gosearch.go:380-403]()

## Output Format

When compromised passwords are found, the output follows this format:

```
[+] Found {count} compromised passwords for {username}:
::    Email: {email}
::    Password: {password}

```

If no compromised passwords are found, the output is:

```
[-] No compromised passwords found for {username}.
```

Sources: [gosearch.go:405-422]()

## Usage in Main Workflow

The ProxyNova integration is called from the main function after other searches are completed:

```mermaid
sequenceDiagram
    participant User
    participant main as Main Function
    participant wg as WaitGroup
    participant search as Website Search
    participant hr as HudsonRock
    participant pn as ProxyNova
    participant ds as Domain Search
    
    User->>main: Execute with username
    main->>search: Start website search
    note over main,search: Wait for search to complete
    
    main->>hr: Start HudsonRock search
    note over main,hr: Wait for search to complete
    
    main->>pn: Start ProxyNova search
    pn->>pn: Query ProxyNova API
    pn->>pn: Process results
    pn->>main: Return results
    
    main->>ds: Start domain search
    note over main,ds: Wait for search to complete
    
    main->>User: Display complete results
```

Sources: [gosearch.go:889-893](), [gosearch.go:864-900]()

## Limitations and Considerations

- The ProxyNova integration depends on the availability of the ProxyNova API
- The quality of results depends on the data available in ProxyNova's database
- No authentication is required for the API, suggesting it may have usage limitations
- The integration does not handle pagination, suggesting it may only return a limited number of results

Sources: [gosearch.go:371-423]()

---

# Page: Domain Search Functionality

# Domain Search Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gosearch.go](gosearch.go)

</details>



## Overview

The Domain Search Functionality is a core feature of GoSearch that identifies registered domain names associated with a given username. Unlike the website profile search which checks for user accounts on various platforms, this component specifically searches for domains where the username is part of the domain name itself (e.g., `username.com`). This feature helps security researchers, investigators, and individuals identify domains that may be associated with a specific entity.

Sources: [gosearch.go:282-369]()

## Domain Name Construction

GoSearch builds a list of potential domain names by combining the username with common Top-Level Domains (TLDs). The system supports 27 different TLDs covering various categories:

| TLD Category | Examples |
|--------------|----------|
| Common | .com, .net, .org |
| Business | .biz, .info, .pro |
| Technology | .tech, .dev, .app |
| Personal | .me, .name, .blog |
| Regional | .co, .cat |
| Specialty | .store, .shop, .portfolio |
| Novelty | .xyz, .lol, .fun, .social |

The `BuildDomains` function creates this list of domains by appending each TLD to the username:

```
username.com
username.net
username.org
...and so on
```

Sources: [gosearch.go:282-319]()

## Domain Search Workflow

### Title: Domain Search Workflow in GoSearch

```mermaid
flowchart TD
    A["Input: Username"] --> B["BuildDomains()"]
    B --> C["Array of potential domains"]
    C --> D["SearchDomains()"]
    D --> E["HTTP Client"]
    E -->|"For each domain"| F["HTTP GET Request"]
    F -->|"Response"| G{"Status Code == 200?"}
    G -->|"Yes"| H["Domain exists"]
    G -->|"No"| I["Domain doesn't exist"]
    H --> J["Report found domain"]
    I --> K["Continue to next domain"]
    J --> L["Count domains found"]
    K --> F
    L --> M["Final Report"]
```

Sources: [gosearch.go:321-369](), [gosearch.go:895-900]()

## How Domain Checking Works

The domain search functionality uses HTTP requests to determine if a domain exists. When a username is provided:

1. The `BuildDomains` function generates a list of potential domain names by appending 27 different TLDs to the username
2. The `SearchDomains` function creates an HTTP client to check each domain
3. For each domain, it sends a GET request to `http://{domain}`
4. Domain existence is determined by the HTTP response:
   - A 200 OK status code indicates the domain exists
   - Network errors, timeouts, or "no such host" errors indicate the domain doesn't exist
5. All found domains are displayed to the user and written to a file named after the username

The system handles various network errors that might occur during these checks, specifically distinguishing between errors that indicate a domain doesn't exist versus connection issues.

Sources: [gosearch.go:321-369]()

## Network Error Handling

The domain search functionality specifically looks for two types of errors that indicate a domain doesn't exist:

1. "No such host" errors - Indicating the DNS couldn't resolve the domain
2. Network timeout errors - Often occurring when the domain doesn't exist

Other errors are reported to the user but don't prevent the search from continuing with other domains.

Sources: [gosearch.go:340-352]()

## Integration with GoSearch System

### Title: Domain Search Component in GoSearch Architecture

```mermaid
flowchart TB
    subgraph "GoSearch Main Process"
        main["main()"] -->|"Initializes"| wg["WaitGroup"]
        main -->|"Calls"| BuildDomains["BuildDomains()"]
        BuildDomains -->|"Returns"| domains["domain list"]
        main -->|"Spawns goroutine"| SearchDomains["SearchDomains()"]
    end
    
    subgraph "Concurrent Processing"
        SearchDomains -->|"Processes"| domains
        SearchDomains -->|"Reports"| results["Search Results"]
    end
    
    subgraph "Domain Search Workflow"
        domains -->|"HTTP Request"| http["HTTP Client"]
        http -->|"Response"| validation["Status Code Check"]
        validation -->|"If 200 OK"| found["Domain Found"]
        validation -->|"If error"| notFound["Domain Not Found"]
        found -->|"Increment"| counter["Domain Counter"]
    end
    
    subgraph "Output"
        counter -->|"Updates"| terminal["Terminal Output"]
        found -->|"Writes to"| file["Username.txt File"]
    end
    
    wg -->|"Coordinates"| SearchDomains
    SearchDomains -->|"Signals completion"| wg
```

Sources: [gosearch.go:895-900](), [gosearch.go:321-369]()

The domain search functionality is one of several concurrent operations in the GoSearch system:

1. It operates alongside website profile search, HudsonRock search, BreachDirectory search, and ProxyNova search
2. It's launched as a goroutine, allowing it to run concurrently with other operations
3. Coordination happens through a WaitGroup, ensuring all operations complete before the program terminates
4. Results are displayed in real-time as domains are found
5. A summary of found domains is presented at the end of the search

Sources: [gosearch.go:895-900](), [gosearch.go:865-909]()

## Code Execution Flow

### Title: Domain Search Execution Flow

```mermaid
sequenceDiagram
    participant main as "main()"
    participant build as "BuildDomains(username)"
    participant search as "SearchDomains(username, domains, wg)"
    participant client as "HTTP Client"
    participant domains as "Remote Domains"
    
    main->>build: Call with username
    build->>main: Return list of domains
    main->>search: Launch as goroutine
    
    loop For each domain
        search->>client: Create HTTP request
        client->>domains: Send GET request
        alt Domain exists
            domains->>client: Return 200 OK
            client->>search: Domain found
            search->>search: Increment counter
            search->>search: Display & write result
        else Domain doesn't exist
            domains->>client: Return error
            client->>search: Error response
            search->>search: Continue to next domain
        end
    end
    
    search->>main: Signal completion through WaitGroup
    search->>search: Display summary
```

Sources: [gosearch.go:895-900](), [gosearch.go:321-369]()

## Performance Considerations

The domain search functionality is designed for efficient execution:

1. **Concurrency**: It runs as a goroutine, allowing other searches to happen simultaneously
2. **Efficient Error Handling**: It distinguishes between errors that indicate a domain doesn't exist versus other issues
3. **Timeout Management**: The HTTP client uses the default timeout settings to prevent hanging on unresponsive domains

Sources: [gosearch.go:321-369]()

## Example Usage and Output

When executing a domain search for a username "example":

```
[*] Searching 27 domains with the username example ...
[+] 200 OK: example.com
[+] 200 OK: example.org
[+] 200 OK: example.net
[+] Found 3 domains with the username example
```

This output would be displayed in the terminal and also written to a file named `example.txt`.

Sources: [gosearch.go:325-368]()

## Limitations

The domain search functionality has a few limitations to be aware of:

1. It only checks for exact matches (username + TLD)
2. It doesn't check for subdomains or variations
3. It relies on HTTP responses, which may not always indicate domain ownership accurately
4. Some domains might return 200 OK status codes even if they're parked or not actively used

Sources: [gosearch.go:321-369]()

## Relationship to Other Components

### Title: Domain Search in GoSearch Component Architecture

```mermaid
graph TB
    subgraph "GoSearch Core Components"
        main["main()"]
        websites["Website Profile Search"]
        external["External Service Integration"]
        domains["Domain Search"]
    end
    
    subgraph "Domain Search Components"
        BuildDomains["BuildDomains()"]
        SearchDomains["SearchDomains()"]
    end
    
    subgraph "Supporting Functions"
        WriteToFile["WriteToFile()"]
    end
    
    main -->|"Initiates"| websites
    main -->|"Initiates"| external
    main -->|"Initiates"| domains
    
    domains -->|"Uses"| BuildDomains
    domains -->|"Uses"| SearchDomains
    
    SearchDomains -->|"Records results"| WriteToFile
    
    BuildDomains -->|"Provides domains to"| SearchDomains
```

Sources: [gosearch.go:282-369](), [gosearch.go:895-900]()

The Domain Search functionality complements the other search features in GoSearch:

1. **Website Profile Search**: Checks if a username exists on various websites
2. **HudsonRock Integration**: Searches for stealer malware information associated with the username
3. **BreachDirectory Integration**: Checks for compromised credentials linked to the username
4. **ProxyNova Integration**: Searches for compromised passwords using the username
5. **Domain Search**: Checks if domains containing the username exist

Together, these components provide a comprehensive OSINT profile of the username.

Sources: [gosearch.go:865-909]()

---

# Page: Testing GoSearch

# Testing GoSearch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/go.mod](tests/go.mod)
- [tests/test.go](tests/test.go)

</details>



This document provides a comprehensive overview of testing approaches and utilities available for GoSearch. It covers the test binary utility, various testing modes, and recommended workflows for validating website detection strategies. For information about development and contributing, see [Development and Contributing](#7).

## 1. Test Binary Overview

GoSearch includes a dedicated testing binary to help validate and develop website profile detection mechanisms. The test binary allows users to examine how different websites respond to profile requests, helping to determine the most effective detection strategy for each website.

```mermaid
flowchart TD
    subgraph "Testing Environment"
        TestBinary["Test Binary\n(tests/test.go)"]
    end

    subgraph "Website Response Analysis"
        TestBinary --> Mode0["Mode 0\nStatus Code"]
        TestBinary --> Mode1["Mode 1\nResponse Body"]
        TestBinary --> Mode2["Mode 2\nStatus Code\n(No Redirects)"]
        TestBinary --> Mode3["Mode 3\nResponse Body\n(No Redirects)"]
        TestBinary --> Mode4["Mode 4\nError Message\nDetection"]
    end

    subgraph "Output Types"
        Mode0 --> StatusOutput["Status Code Analysis"]
        Mode1 --> BodyOutput["Response Body Analysis\n(saved to response.txt)"]
        Mode2 --> NoRedirectStatusOutput["No-Redirect Status Analysis"]
        Mode3 --> NoRedirectBodyOutput["No-Redirect Body Analysis\n(saved to response.txt)"]
        Mode4 --> ErrorMsgOutput["Error Message Presence"]
    end

    TestBinary --> Count["Count\nWebsite Profile Count"]
```

Sources: [tests/test.go:289-354]()

## 2. Installation and Usage

### 2.1 Building the Test Binary

The test binary is located in the `tests` directory and can be built using standard Go build tools:

```bash
cd tests
go build -o test
```

Source: [tests/go.mod:1-14]()

### 2.2 Basic Usage

The test binary provides a command-line interface with multiple modes:

```bash
# Check number of supported websites
./test count

# Test a specific URL with a specific mode
./test https://example.com/username 0
```

If run without arguments, the binary will display usage information:

```mermaid
sequenceDiagram
    participant User
    participant TestBinary as "Test Binary"
    participant Website as "Target Website"
    
    User->>TestBinary: Run without arguments
    TestBinary->>User: Display help information
    
    User->>TestBinary: ./test count
    TestBinary->>User: Display number of supported websites
    
    User->>TestBinary: ./test URL MODE
    TestBinary->>Website: Make HTTP request
    Website->>TestBinary: Return response
    TestBinary->>User: Display formatted results
```

Sources: [tests/test.go:289-302](), [tests/test.go:303-316]()

## 3. Testing Modes

The test binary offers five testing modes, each designed to examine different aspects of website response behavior.

### 3.1 Mode 0: Status Code Testing

Tests how a website responds with HTTP status codes when a profile exists or doesn't exist. This mode follows all redirects.

```bash
./test https://example.com/username 0
```

This mode outputs:
- The HTTP status code
- The final URL after following any redirects

Sources: [tests/test.go:89-120]()

### 3.2 Mode 1: Response Body Testing

Examines the full response body from a website. This is useful for identifying error messages or profile indicators.

```bash
./test https://example.com/username 1
```

The response body is saved to `response.txt` for examination.

Sources: [tests/test.go:122-160]()

### 3.3 Mode 2: Status Code Testing (No Redirects)

Similar to Mode 0, but doesn't follow HTTP redirects. This is useful for websites that use redirects to indicate profile existence.

```bash
./test https://example.com/username 2
```

Sources: [tests/test.go:162-197]()

### 3.4 Mode 3: Response Body Testing (No Redirects)

Similar to Mode 1, but doesn't follow HTTP redirects. Saves the initial response body to `response.txt`.

```bash
./test https://example.com/username 3
```

Sources: [tests/test.go:199-241]()

### 3.5 Mode 4: Error Message Detection

Tests for the presence of specific error messages in the response body. This mode prompts for an error message to search for.

```bash
./test https://example.com/username 4
# Prompts for error message to check
```

This mode provides active feedback on whether the specified error message was found, which helps determine if a particular detection strategy would work.

Sources: [tests/test.go:243-287](), [tests/test.go:334-348]()

## 4. Relationship to Detection Strategies

GoSearch uses several detection strategies for determining profile existence. The test binary helps identify which strategy works best for each website.

```mermaid
flowchart TD
    TestBinary["Test Binary"] --> FindStrategy["Determine Effective\nDetection Strategy"]
    
    subgraph "Detection Strategies"
        StatusCode["Status Code\n(Mode 0/2)"]
        ErrorMsg["Error Message\n(Mode 1/3/4)"]
        ResponseURL["Response URL\n(All Modes)"]
        ProfileIndicator["Profile Presence\n(Mode 1/3)"]
    end
    
    FindStrategy --> StatusCode
    FindStrategy --> ErrorMsg
    FindStrategy --> ResponseURL
    FindStrategy --> ProfileIndicator
    
    subgraph "Website Configuration"
        StatusCode --> ConfigStatusCode["errorCode in data.json"]
        ErrorMsg --> ConfigErrorMsg["errorMsg in data.json"]
        ResponseURL --> ConfigResponseURL["response_url in data.json"]
        ProfileIndicator --> ConfigProfileIndicator["Profile indicators in response"]
    end
```

Sources: [tests/test.go:29-39]()

## 5. Testing Workflow

The recommended workflow for testing and validating website configurations is:

1. **Identify a target website** to test (e.g., https://example.com/username)
2. **Test with Mode 0/2** to check status code behavior
3. **Test with Mode 1/3** to examine response body content
4. **Use Mode 4** to validate specific error messages
5. **Update website configuration** in `data.json` based on findings

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Test as "Test Binary"
    participant Website as "Target Website"
    participant Config as "data.json Configuration"
    
    Dev->>Test: Run with Mode 0 (Status Code)
    Test->>Website: Request profile page
    Website->>Test: Return status code
    Test->>Dev: Display results
    
    Dev->>Test: Run with Mode 1 (Response Body)
    Test->>Website: Request profile page
    Website->>Test: Return response body
    Test->>Dev: Save to response.txt
    
    Dev->>Dev: Analyze response.txt for error patterns
    
    Dev->>Test: Run with Mode 4 (Error Message Detection)
    Test->>Dev: Prompt for error message
    Dev->>Test: Provide potential error message
    Test->>Website: Request profile page
    Website->>Test: Return response
    Test->>Dev: Confirm if error message is present
    
    Dev->>Config: Update website profile configuration
```

Sources: [tests/test.go:289-354]()

## 6. Website Count Utility

The test binary can also report the total number of websites supported by GoSearch using the `count` option:

```bash
./test count
```

This utility accesses the most recent version of `data.json` from the GitHub repository to ensure accurate information.

Sources: [tests/test.go:51-87](), [tests/test.go:303-316]()

## 7. Technical Implementation

The test binary makes HTTP requests using Go's `net/http` package with customized clients for different testing scenarios. All modes use a consistent User-Agent header to simulate browser requests.

### 7.1 HTTP Client Configuration

The test binary configures HTTP clients with:
- 85-second timeout
- TLS 1.2 minimum version
- Custom redirect handling based on testing mode
- Consistent User-Agent header

HTTP responses are processed differently depending on the selected mode.

| Mode | Follows Redirects | Examines Body | Saves Response | Checks for Errors |
|------|-------------------|---------------|----------------|-------------------|
| 0    | Yes               | No            | No             | No                |
| 1    | Yes               | Yes           | Yes            | No                |
| 2    | No                | No            | No             | No                |
| 3    | No                | Yes           | Yes            | No                |
| 4    | Yes               | Yes           | No             | Yes               |

Sources: [tests/test.go:93-118](), [tests/test.go:126-157](), [tests/test.go:166-196](), [tests/test.go:203-239](), [tests/test.go:248-285]()

### 7.2 Website Structure

The test binary uses a `Website` struct that mirrors the structure in the main GoSearch application:

```go
type Website struct {
    Name            string   `json:"name"`
    BaseURL         string   `json:"base_url"`
    URLProbe        string   `json:"url_probe,omitempty"`
    FollowRedirects bool     `json:"follow_redirects,omitempty"`
    UserAgent       string   `json:"user_agent,omitempty"`
    ErrorType       string   `json:"errorType"`
    ErrorMsg        string   `json:"errorMsg,omitempty"`
    ErrorCode       int      `json:"errorCode,omitempty"`
    ResponseURL     string   `json:"response_url,omitempty"`
    Cookies         []Cookie `json:"cookies,omitempty"`
}
```

This structure defines how website profile detection operates in GoSearch and can be tested using the test binary.

Sources: [tests/test.go:29-40]()

## Summary

The test binary provides a comprehensive toolkit for validating and developing website profile detection strategies for GoSearch. By using the different testing modes, developers can determine the most effective detection mechanism for each website and update the configuration accordingly. This approach ensures that GoSearch remains accurate and effective across its supported websites.

---

# Page: Test Binary Usage

# Test Binary Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test.go](tests/test.go)

</details>



This document explains how to use the test binary included with GoSearch to validate and test the behavior of website detection strategies. The test binary allows developers and users to manually verify how GoSearch detects user profiles across different websites by testing specific URLs with various detection methods.

## Purpose and Scope

The test binary is a diagnostic tool that helps:
- Verify how GoSearch detects user profiles on specific websites
- Test different detection strategies for a given website URL
- Determine if a specific error message appears in website responses
- Count the number of supported websites in the current configuration

For information about general GoSearch usage, see [Installation and Usage](#1.1).

## Overview of the Test Binary

The test binary provides a simplified interface for testing individual aspects of the GoSearch detection system without running a full search across all websites.

```mermaid
flowchart TB
    A["Test Binary"] --> B{"Command Usage"}
    B -->|"./test"| C["Display Help Menu"]
    B -->|"./test count"| D["Count Searchable Websites"]
    B -->|"./test [URL] [MODE]"| E["Test Website Detection"]
    
    E --> F{"Mode Selection"}
    F -->|"Mode 0"| G["Status Code Check"]
    F -->|"Mode 1"| H["Response Body Check"]
    F -->|"Mode 2"| I["Status Code (No Redirects)"]
    F -->|"Mode 3"| J["Response Body (No Redirects)"]
    F -->|"Mode 4"| K["Error Message Detection"]
```

Sources: [tests/test.go:289-354]()

## Installation and Setup

The test binary is located in the `tests` directory of the GoSearch repository. You can build it using the Go compiler:

```
cd tests
go build -o test
```

Alternatively, you can run it directly with:

```
go run tests/test.go [arguments]
```

## Command-Line Interface

The test binary accepts different command-line arguments based on what you want to test:

```mermaid
classDiagram
    class "TestBinary" {
        No Arguments: Display help
        count: Count websites
        URL + Mode 0: Status Code Test
        URL + Mode 1: Response Body Test
        URL + Mode 2: Status Code (No Redirects)
        URL + Mode 3: Response Body (No Redirects)
        URL + Mode 4: Error Message Test
    }
```

Sources: [tests/test.go:289-316]()

### Basic Usage

Running the binary without arguments displays the help menu:

```
./test
```

This shows all available modes and their descriptions.

Sources: [tests/test.go:291-302]()

### Counting Websites

To see how many websites GoSearch can currently search:

```
./test count
```

This fetches the latest website configurations from the repository and displays the total count.

Sources: [tests/test.go:303-316]()

## Testing Modes

### Mode 0: Status Code Test

Tests if a website returns specific status codes for user profiles:

```
./test https://example.com/username 0
```

This mode makes an HTTP request to the specified URL and displays the status code and final URL after following any redirects.

Sources: [tests/test.go:89-120](), [tests/test.go:325-326]()

### Mode 1: Response Body Test

Tests a website and saves the complete response body for inspection:

```
./test https://example.com/username 1
```

This mode saves the response body to `response.txt` in the current directory, allowing you to manually inspect it for error messages or other indicators.

Sources: [tests/test.go:122-160](), [tests/test.go:327-328]()

### Mode 2: Status Code Test (Without Redirects)

Similar to Mode 0, but doesn't follow HTTP redirects:

```
./test https://example.com/username 2
```

This is useful for websites that use redirects to indicate whether a profile exists.

Sources: [tests/test.go:162-197](), [tests/test.go:329-330]()

### Mode 3: Response Body Test (Without Redirects)

Similar to Mode 1, but doesn't follow HTTP redirects:

```
./test https://example.com/username 3
```

This mode is useful when the initial response (before any redirects) contains useful information.

Sources: [tests/test.go:199-241](), [tests/test.go:331-332]()

### Mode 4: Error Message Detection

Tests if a specific error message appears in the response:

```
./test https://example.com/username 4
```

After running this command, you'll be prompted to enter an error message to search for in the response body. The binary will then report whether that message was found.

Sources: [tests/test.go:243-287](), [tests/test.go:333-348]()

## Relationship to GoSearch Detection Strategies

The test binary maps directly to the detection strategies used by the main GoSearch application:

```mermaid
flowchart LR
    subgraph "Test Binary Modes"
        Mode0["Mode 0 (Status Code)"]
        Mode1["Mode 1 (Response Body)"]
        Mode2["Mode 2 (Status Code No Redirects)"]
        Mode3["Mode 3 (Response Body No Redirects)"]
        Mode4["Mode 4 (Error Message)"]
    end

    subgraph "GoSearch Detection Strategies"
        Status["status_code Strategy"]
        ErrorMsg["errorMsg Strategy"]
        ProfilePresence["profilePresence Strategy"]
        ResponseURL["response_url Strategy"]
    end
    
    Mode0 --> Status
    Mode2 --> Status
    Mode1 --> ProfilePresence
    Mode3 --> ProfilePresence
    Mode4 --> ErrorMsg
    Mode2 --> ResponseURL
    Mode3 --> ResponseURL
```

Sources: [tests/test.go:89-287]()

## Common Testing Patterns

### Testing for Username Availability

A common usage pattern is to test both an existing username and a non-existent username on the same website to observe the differences in responses:

1. Test a known existing profile:
```
./test https://twitter.com/elonmusk 1
```

2. Test a likely non-existent profile:
```
./test https://twitter.com/thisisnotarealuser12345 1
```

3. Compare the responses to identify patterns that indicate profile existence/non-existence.

### Finding Error Messages

To determine if a website has specific error messages for non-existent profiles:

1. Visit the website in a browser with a non-existent username
2. Inspect the page source to find error messages
3. Test that error message using Mode 4:
```
./test https://example.com/nonexistentuser 4
```
4. When prompted, enter the error message you found

## Technical Details

### HTTP Client Configuration

The test binary's HTTP client is configured with:
- 85-second timeout
- TLS 1.2 minimum version
- Custom User-Agent string

Sources: [tests/test.go:27](), [tests/test.go:93-102]()

### Data Fetching

For the "count" mode, the binary fetches the latest `data.json` file from the GoSearch repository to ensure it's testing against the most current website configurations.

Sources: [tests/test.go:51-87]()

## Practical Examples

### Example 1: Testing Instagram Profile Detection

```
./test https://instagram.com/zuck 0
```
Output:
```
[*] Testing URL: https://instagram.com/zuck
[*] Mode: 0 (Status Code)
[+] Response: 200 OK
[+] Response URL: https://www.instagram.com/zuck/
```

### Example 2: Finding Error Messages on GitHub

```
./test https://github.com/thisuserdoesnotexist12345 1
```
Examine response.txt for error messages, then test with Mode 4:
```
./test https://github.com/thisuserdoesnotexist12345 4
```
When prompted, enter: "Not Found"

## Conclusion

The test binary is a valuable tool for understanding how GoSearch detects user profiles across different websites. By testing individual URLs with different detection strategies, you can verify GoSearch's behavior and potentially contribute new website configurations to the project.

For information about contributing to GoSearch, see [Development and Contributing](#7).

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This document provides essential information for developers who want to contribute to the GoSearch project. It covers the development environment setup, codebase structure, dependencies, and guidelines for contributing to the project. For information about using GoSearch as an end-user, see [GoSearch Overview](#1) and [Installation and Usage](#1.1).

## Development Environment Setup

To contribute to GoSearch, you'll need to set up a proper development environment:

1. Install Go version 1.24.1 or later
2. Clone the repository: `git clone https://github.com/ibnaleem/gosearch`
3. Install the required dependencies using `go get`

### Recommended Tools

The following tools are recommended for GoSearch development:

| Tool | Purpose |
|------|---------|
| Visual Studio Code or GoLand | Code editing with Go support |
| Go linter (e.g., golangci-lint) | Code quality checking |
| Git | Version control |

Sources: [go.mod:1-20]()

## Project Structure and Architecture

GoSearch follows a modular architecture where different functionalities are separated into distinct components. The following diagram illustrates the key code components and their relationships:

```mermaid
graph TD
    subgraph "GoSearch Code Structure"
        main["main.go (Entry Point)"]
        websiteSearch["Search Function"]
        apiIntegrations["External API Integrations"]
        domainSearch["Domain Search"]
        utils["Utility Functions"]
    end

    main --> websiteSearch
    main --> apiIntegrations
    main --> domainSearch
    
    websiteSearch --> utils
    apiIntegrations --> utils
    domainSearch --> utils

    subgraph "API Integration Components"
        hudsonrock["HudsonRock Function"]
        breachdir["BreachDirectory Function"]
        proxynova["ProxyNova Function"]
    end

    apiIntegrations --> hudsonrock
    apiIntegrations --> breachdir
    apiIntegrations --> proxynova

    subgraph "Website Search Components"
        reqErrorCode["MakeRequestWithErrorCode"]
        reqErrorMsg["MakeRequestWithErrorMsg"]
        reqProfilePresence["MakeRequestWithProfilePresence"]
        reqResponseURL["MakeRequestWithResponseURL"]
    end

    websiteSearch --> reqErrorCode
    websiteSearch --> reqErrorMsg
    websiteSearch --> reqProfilePresence
    websiteSearch --> reqResponseURL
```

The core functionality is divided into three main areas:
1. Website profile searching
2. External API integrations
3. Domain name checking

Each component is designed to operate concurrently using goroutines, which allows for efficient processing of multiple requests simultaneously.

Sources: [go.mod:1-20]()

## Development Workflow

The following diagram illustrates the recommended development workflow for contributing to GoSearch:

```mermaid
flowchart LR
    subgraph "Development Workflow"
        fork["Fork Repository"]
        clone["Clone Locally"]
        branch["Create Feature Branch"]
        develop["Implement Changes"]
        test["Run Tests"]
        commit["Commit Changes"]
        push["Push to Fork"]
        pr["Create Pull Request"]
    end

    fork --> clone
    clone --> branch
    branch --> develop
    develop --> test
    test -- "Tests Pass" --> commit
    test -- "Tests Fail" --> develop
    commit --> push
    push --> pr
```

When working on new features or bug fixes:

1. Always create a feature branch from the main branch
2. Write tests for your changes
3. Ensure all tests pass before submitting a pull request
4. Follow the Go coding standards and project conventions

Sources: [.gitignore:1-30]()

## Dependencies

GoSearch relies on several external libraries to provide its functionality. The following table lists the main dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| github.com/bytedance/sonic | v1.13.2 | High-performance JSON library |
| github.com/ibnaleem/gobreach | v0.0.0-20250116204935-7ddbbc80aa72 | BreachDirectory API client |
| github.com/inancgumus/screen | v0.0.0-20190314163918-06e984b86ed3 | Terminal screen manipulation |

The project also has several indirect dependencies listed in the `go.mod` file.

Sources: [go.mod:1-20](), [go.sum:1-45]()

## Contributing Guidelines

### Code Style and Standards

GoSearch follows standard Go coding conventions:

1. Use `gofmt` to format your code
2. Follow idiomatic Go practices
3. Write meaningful comments and documentation
4. Include tests for new functionality

### Pull Request Process

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Fork as "Personal Fork"
    participant CI as "CI/CD Pipeline"
    participant Main as "Main Repository"

    Dev->>Fork: Create feature branch
    Dev->>Fork: Implement changes
    Dev->>Fork: Commit and push
    Fork->>Main: Submit pull request
    Main->>CI: Trigger tests
    CI-->>Main: Return test results
    alt Tests Pass
        Main->>Main: Review process
        alt Approved
            Main->>Main: Merge PR
        else Needs Changes
            Main->>Dev: Request changes
            Dev->>Fork: Make changes
            Fork->>Main: Update PR
        end
    else Tests Fail
        Main->>Dev: Notify of failures
        Dev->>Fork: Fix issues
        Fork->>Main: Update PR
    end
```

1. Create a descriptive pull request explaining your changes
2. Ensure all tests pass
3. Request a code review from maintainers
4. Address any feedback before the PR is merged

### Issue Tracking

When contributing to GoSearch:

1. Check existing issues before creating a new one
2. Use issue templates if available
3. Link issues to pull requests when resolving them
4. Be descriptive when reporting bugs (environment, steps to reproduce, etc.)

Sources: [LICENSE:1-675]()

## License Information

GoSearch is licensed under the GNU General Public License v3.0 (GPLv3). This has important implications for contributors:

1. Your contributions will be subject to the same license
2. Derivative works must also be licensed under GPLv3
3. You must maintain copyright notices and license information in your contributions

For the full license terms, see the LICENSE file in the repository.

Sources: [LICENSE:1-675]()

## Testing

Testing is an essential part of the development process for GoSearch. The project uses Go's built-in testing framework.

### Running Tests

To run the tests:

```
go test ./...
```

For more information on testing GoSearch functionality, see [Testing GoSearch](#6).

Sources: [.gitignore:12-14]()

## Troubleshooting Common Development Issues

| Issue | Solution |
|-------|----------|
| API rate limiting | Use mock responses during development |
| Concurrent test failures | Ensure proper synchronization in test code |
| Dependency conflicts | Update to the latest versions in go.mod |
| Long-running tests | Use build tags to separate integration tests |

## Code Organization and Module Interaction

The following diagram shows how different code modules interact during execution:

```mermaid
graph TD
    subgraph "Code Entity Organization"
        main["main.go (Main Function)"]
        wg["waitgroup (Concurrency Control)"]
        data["data.json (Website Configs)"]
        
        subgraph "Request Functions"
            reqErr["MakeRequestWithErrorMsg"]
            reqStatus["MakeRequestWithErrorCode"]
            reqProfile["MakeRequestWithProfilePresence"]
            reqURL["MakeRequestWithResponseURL"]
        end
        
        subgraph "External Services"
            hudson["HudsonRock()"]
            breach["SearchBreachDirectory()"]
            proxy["SearchProxyNova()"]
        end
        
        subgraph "Domain Functions"
            domain["SearchDomains()"]
        end
        
        subgraph "Utilities"
            output["WriteToFile()"]
            unmarshal["UnmarshalJSON()"]
            build["BuildURL()"]
        end
    end
    
    main --> unmarshal
    unmarshal --> data
    
    main --> wg
    wg --> hudson
    wg --> breach
    wg --> proxy
    wg --> domain
    
    hudson --> output
    breach --> output
    proxy --> output
    domain --> output
    
    reqErr --> build
    reqStatus --> build
    reqProfile --> build
    reqURL --> build
```

This diagram maps directly to the code entities in the GoSearch repository, showing the relationships between different functions and modules.

Sources: [go.mod:1-20]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page documents the external libraries and packages that GoSearch relies on. Understanding these dependencies is crucial for developers who want to contribute to the project, modify its functionality, or diagnose potential issues. For information about contributing to the project, see [License and Contributing Guidelines](#7.2).

## Overview of Dependencies

GoSearch follows a minimalist approach to external dependencies, using only what's necessary to achieve its core functionality while maintaining performance and reliability.

```mermaid
flowchart LR
    subgraph "GoSearch Dependencies"
        direction TB
        Sonic["bytedance/sonic
        Fast JSON library"]
        Gobreach["ibnaleem/gobreach
        Breach detection library"]
        Screen["inancgumus/screen
        Terminal manipulation"]
    end
    
    subgraph "GoSearch Core"
        WebsiteSearch["Website Profile Search"]
        APIIntegration["External API Integration"]
        OutputHandling["Output Management"]
    end
    
    Sonic --> WebsiteSearch
    Gobreach --> APIIntegration
    Screen --> OutputHandling
```

Sources: [go.mod:5-9]()

## Primary Dependencies

GoSearch has three primary direct dependencies, each serving a specific purpose in the application:

| Dependency | Version | Purpose |
|------------|---------|---------|
| github.com/bytedance/sonic | v1.13.2 | High-performance JSON handling for website configurations |
| github.com/ibnaleem/gobreach | v0.0.0-20250116204935-7ddbbc80aa72 | Integration with breach detection services |
| github.com/inancgumus/screen | v0.0.0-20190314163918-06e984b86ed3 | Terminal screen manipulation and clearing |

Sources: [go.mod:5-9]()

### bytedance/sonic

Sonic is a high-performance JSON library developed by ByteDance. GoSearch uses this library primarily for:

1. Parsing the `data.json` configuration file that contains website profile information
2. Processing JSON responses from external APIs 
3. Encoding results for output when needed

Sonic was chosen for its performance advantages over the standard library's encoding/json package, providing faster parsing and serialization of JSON data, which is critical when processing results from hundreds of websites.

Sources: [go.mod:6]()

### ibnaleem/gobreach

Gobreach is a custom library for interacting with breach detection services. This dependency enables GoSearch to:

1. Check if a username has appeared in known data breaches
2. Query the BreachDirectory API for compromised credentials
3. Process and format breach data results

This library abstracts the complexity of interfacing with breach detection services, making the core codebase more maintainable.

Sources: [go.mod:7]()

### inancgumus/screen

The screen package provides utilities for terminal manipulation. GoSearch uses this library to:

1. Clear the terminal screen between operations
2. Format and present user-friendly output
3. Control cursor position for dynamic progress updates

This dependency helps create a better user experience when running GoSearch as a command-line tool.

Sources: [go.mod:8]()

## Dependency Integration

The following diagram illustrates how these dependencies integrate with the different components of GoSearch:

```mermaid
graph TD
    User([User]) -->|"username input"| GoSearch["GoSearch Main"]
    
    subgraph "Data Processing"
        GoSearch --> ConfigLoader["Configuration Loader"]
        ConfigLoader -->|"uses"| Sonic["bytedance/sonic"]
        Sonic -->|"parses"| DataJSON["data.json"]
    end
    
    subgraph "Core Search Operations"
        GoSearch --> WebsiteSearch["Website Profile Search"]
        GoSearch --> BreachDetection["Breach Detection"]
        BreachDetection -->|"uses"| Gobreach["ibnaleem/gobreach"]
        GoSearch --> DomainSearch["Domain Name Search"]
    end
    
    subgraph "User Interface"
        GoSearch --> OutputManager["Output Manager"]
        OutputManager -->|"uses"| Screen["inancgumus/screen"]
        OutputManager --> ConsoleOutput["Console Output"]
        OutputManager --> FileOutput["File Output"]
    end
```

Sources: [go.mod:5-9]()

## Indirect Dependencies

GoSearch also relies on several indirect dependencies, which are required by the primary dependencies:

| Indirect Dependency | Purpose |
|---------------------|---------|
| github.com/bytedance/sonic/loader | Component of Sonic for dynamic loading |
| github.com/cloudwego/base64x | Base64 encoding/decoding utility |
| github.com/klauspost/cpuid/v2 | CPU feature detection |
| github.com/twitchyliquid64/golang-asm | Go assembly utilities |
| golang.org/x/arch | Architecture-specific optimizations |
| golang.org/x/crypto | Cryptographic functionality |
| golang.org/x/sys | System-level operations |
| golang.org/x/term | Terminal handling capabilities |

These indirect dependencies are automatically managed by Go's module system and don't require direct interaction from developers.

Sources: [go.mod:11-19]()

## Dependency Relationships

The following diagram shows the relationship between the direct dependencies and their indirect dependencies:

```mermaid
graph TD
    GoSearch["GoSearch"] --> Sonic["bytedance/sonic"]
    GoSearch --> Gobreach["ibnaleem/gobreach"] 
    GoSearch --> Screen["inancgumus/screen"]
    
    Sonic --> SonicLoader["bytedance/sonic/loader"]
    Sonic --> Base64x["cloudwego/base64x"]
    Sonic --> CPUID["klauspost/cpuid/v2"]
    Sonic --> GolangAsm["twitchyliquid64/golang-asm"]
    Sonic --> Arch["golang.org/x/arch"]
    
    Screen --> Sys["golang.org/x/sys"]
    Screen --> Term["golang.org/x/term"]
    
    Gobreach --> Crypto["golang.org/x/crypto"]
```

Sources: [go.mod:11-19](), [go.sum:1-44]()

## Dependency Usage Patterns

### JSON Processing with Sonic

GoSearch uses the Sonic library primarily for processing the website configurations stored in `data.json`. This allows the application to:

1. Load website detection configurations at runtime
2. Parse JSON responses from external APIs
3. Process complex nested JSON structures efficiently

The sonic library's performance benefits become particularly important when GoSearch is handling responses from hundreds of websites concurrently.

### Breach Detection with Gobreach

The gobreach library is used in the API integration components of GoSearch, specifically for:

1. Querying the BreachDirectory API for leaked credentials
2. Processing breach data responses
3. Formatting breach information for user output

This abstraction simplifies the main codebase by encapsulating the breach detection logic.

### Terminal Management with Screen

The screen package is utilized for providing a clean user interface experience:

1. Clearing the terminal between operations
2. Formatting output for better readability
3. Managing cursor position for dynamic updates

## Versioning and Updates

GoSearch's dependencies are managed through Go modules, with specific versions pinned in the `go.mod` file. The project uses semantic versioning to maintain compatibility:

- bytedance/sonic: v1.13.2
- ibnaleem/gobreach: v0.0.0-20250116204935-7ddbbc80aa72 (development version)
- inancgumus/screen: v0.0.0-20190314163918-06e984b86ed3 (development version)

When contributing to GoSearch, developers should be cautious about updating dependencies, as version changes could introduce incompatibilities or behavioral changes.

Sources: [go.mod:5-9]()

## Adding New Dependencies

When contributing to GoSearch, consider the following guidelines before adding new dependencies:

1. Evaluate if the functionality can be achieved with the standard library
2. Check if existing dependencies can provide the needed functionality
3. Prefer well-maintained, widely-used libraries with good documentation
4. Consider performance implications, especially for operations executed hundreds of times

New dependencies should be added to the `go.mod` file using the `go get` command to ensure proper versioning.

---

# Page: License and Contributing Guidelines

# License and Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)

</details>



This document outlines the licensing terms for the GoSearch project and provides guidelines for those wishing to contribute to its development. For information about dependencies used in the project, see [Dependencies](#7.1).

## License Information

GoSearch is licensed under the GNU General Public License version 3 (GPL-3.0), a strong copyleft license that ensures the software remains free and open source.

### License Summary

The GPL-3.0 license provides the following freedoms and requirements:

| Permissions | Limitations | Conditions |
|-------------|-------------|------------|
| ✓ Commercial use | ✗ Liability | ⓘ License and copyright notice |
| ✓ Distribution | ✗ Warranty | ⓘ State changes |
| ✓ Modification |  | ⓘ Disclose source |
| ✓ Patent use |  | ⓘ Same license |
| ✓ Private use |  |  |

### Key License Implications

1. **Source Code Availability**: Anyone who receives the compiled program must also have access to the complete source code or be offered it.

2. **Derivative Works**: Any modified versions or works based on GoSearch must also be distributed under the GPL-3.0.

3. **No Additional Restrictions**: You cannot impose any further restrictions on the exercise of the rights granted by the license.

4. **Distribution**: You may distribute copies of the program, modified or unmodified, but must include appropriate copyright notices and the complete license text.

Sources: [LICENSE:1-675]()

## Contributing to GoSearch

GoSearch welcomes contributions from the community. Below are guidelines to help you contribute effectively to the project.

### Contribution Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Set Up Environment"]
    B --> C["Create New Branch"]
    C --> D["Make Changes"]
    D --> E["Write/Update Tests"]
    E --> F["Run Tests"]
    F --> G{Tests Pass?}
    G -->|No| D
    G -->|Yes| H["Commit Changes"]
    H --> I["Push to Fork"]
    I --> J["Create Pull Request"]
    J --> K["Code Review"]
    K --> L{Approved?}
    L -->|No| M["Address Feedback"]
    M --> K
    L -->|Yes| N["Merge to Main"]
```

Sources: [.gitignore:1-30]()

### Development Environment Setup

1. **Fork and Clone**:
   - Fork the repository at https://github.com/ibnaleem/gosearch
   - Clone your fork to your local machine

2. **Environment Configuration**:
   - Ensure Go is installed (version 1.16 or higher recommended)
   - Set up your Go workspace according to standard practices

### Code Contribution Guidelines

#### Code Style and Conventions

GoSearch follows standard Go coding conventions:

1. Use `gofmt` to format code
2. Follow the [Go Code Review Comments](https://github.com/golang/go/wiki/CodeReviewComments) for style guidance
3. Write meaningful commit messages following the conventional commits format
4. Include comments for public functions and complex logic

#### Testing

```mermaid
flowchart LR
    A["Write Code"] --> B["Write Tests"]
    B --> C["Run Tests Locally"]
    C --> D{Tests Pass?}
    D -->|No| A
    D -->|Yes| E["Submit PR"]
    
    subgraph "Testing Environment"
        F["Unit Tests"]
        G["Integration Tests"]
        H["Test Binary"]
    end
    
    C -.-> F
    C -.-> G
    C -.-> H
```

Sources: [.gitignore:11-14]()

#### Pull Request Process

1. **Before Submitting**:
   - Ensure your code follows project conventions
   - Add or update tests as necessary
   - Update documentation if you're changing functionality
   - Run tests to confirm everything works

2. **Pull Request Format**:
   - Provide a clear title and description
   - Reference any related issues
   - Explain your changes and the rationale behind them

3. **Code Review Process**:
   - Maintainers will review your code
   - Address any feedback or requested changes
   - Once approved, your changes will be merged

### Issue Reporting

When reporting issues:

1. Use the GitHub issue tracker
2. Provide a clear, concise description of the problem
3. Include steps to reproduce the issue
4. Add information about your environment (OS, Go version, etc.)
5. If possible, suggest a solution or workaround

## License Compliance in GoSearch Components

This diagram illustrates how the GPL-3.0 license applies to different components of the GoSearch system:

```mermaid
graph TD
    subgraph "GoSearch Project"
        A["Main Application"]
        B["Website Profile Search"]
        C["External API Integration"]
        D["Domain Search"]
        E["Output Management"]
    end
    
    F["GPL-3.0 License"] --> A
    F --> B
    F --> C
    F --> D
    F --> E
    
    A --> G["Derivative Works"]
    B --> G
    C --> G
    D --> G
    E --> G
    
    G --> H["Must also use GPL-3.0"]
    
    I["External Dependencies"] --> J["Must be GPL-compatible"]
```

Sources: [LICENSE:1-675]()

## Contribution Areas

The following diagram outlines different areas where contributions to GoSearch are welcome:

```mermaid
graph TD
    A["Contribution Areas"] --> B["Code Improvements"]
    A --> C["Documentation"]
    A --> D["Bug Fixes"]
    A --> E["Feature Additions"]
    A --> F["Performance Optimization"]
    
    subgraph "Code Components"
        G["Search Functions"]
        H["API Integrations"]
        I["Website Detection Strategies"]
        J["Domain Search Functionality"]
        K["Output Formatting"]
    end
    
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    
    C --> L["Wiki Pages"]
    C --> M["Inline Code Documentation"]
    C --> N["Usage Examples"]
    
    E --> O["New Website Profiles"]
    E --> P["New Detection Methods"]
    E --> Q["New API Integrations"]
```

Sources: [LICENSE:1-675](), [.gitignore:1-30]()

## Copyright and Authorship

When contributing to GoSearch, you retain the copyright to your contribution, but you grant the project the right to use your contribution under the terms of the GPL-3.0 license. This ensures that all contributions remain free and open source.

All contributors should add appropriate copyright notices to new files they create, following the format specified in the GPL-3.0 license.

Sources: [LICENSE:624-649]()