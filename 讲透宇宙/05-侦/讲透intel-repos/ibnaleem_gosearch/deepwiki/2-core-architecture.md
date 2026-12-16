<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 2 Core Architecture · fetched 2026-11-19 -->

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

