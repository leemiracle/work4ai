<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 5 Domain Search Functionality · fetched 2026-11-19 -->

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

