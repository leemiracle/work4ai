<!-- source: DeepWiki mcp.deepwiki.com · repo ibnaleem/gosearch · page 4 External Service Integrations · fetched 2026-11-19 -->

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

