<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/pwnedOrNot · page 5 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



This document provides a technical overview of the internal code structure, design patterns, and implementation details of the pwnedOrNot tool. It is intended for developers who need to understand the codebase for maintenance, extension, or integration purposes.

## 1. Code Organization Overview

pwnedOrNot is primarily implemented in a single Python script that follows a functional programming style. The main file contains all core functionality without utilizing external modules beyond the standard Python library and a few dependencies for HTTP requests and HTML parsing.

```mermaid
graph TD
    A["Main Entry Point"]
    B["Argument Parser"]
    C["Configuration Manager"]
    D["Core Functions"]
    E["API Client"]
    F["Output Formatter"]
    
    A --> B
    A --> C
    A --> D
    D --> E
    D --> F
    
    subgraph "Core Functions"
        D1["check()"]
        D2["filtered_check()"]
        D3["dump()"]
        D4["breach_info()"]
        D5["domains_list()"]
        D6["domain_check()"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
```

**Title: High-level Component Architecture of pwnedOrNot**

Sources: [pwnedornot.py:411-416]()

## 2. Initialization and Configuration Flow

The application follows a specific initialization sequence to set up its environment and handle configuration.

```mermaid
sequenceDiagram
    participant User
    participant "main()" as main
    participant "banner()" as banner
    participant "read_config()" as config
    participant "ConfigFile" as file
    
    User->>main: Execute script
    main->>banner: Display banner
    banner->>main: Return
    main->>config: Read configuration
    config->>file: Open config.json
    alt Config exists with API key
        file->>config: Return API key
        config->>main: Set API key and user agent
    else Missing or empty API key
        file->>config: Return empty config
        config->>User: Prompt for API key
        User->>config: Provide API key
        config->>file: Save API key
        config->>main: Set API key and user agent
    end
    main->>main: Process command-line arguments
```

**Title: Initialization and Configuration Flow**

Sources: [pwnedornot.py:109-115](), [pwnedornot.py:88-107](), [pwnedornot.py:75-86]()

## 3. Command-Line Interface Structure

The application uses Python's `argparse` library to create a flexible command-line interface with various options for different usage scenarios.

```mermaid
classDiagram
    class ArgumentParser {
        add_argument()
        parse_args()
    }
    
    class Arguments {
        email: String
        file: String
        filepawned: String
        domain: String
        breach: String
        nodumps: Boolean
        list: Boolean
        check: String
    }
    
    ArgumentParser --> Arguments: creates
```

**Title: Command-Line Argument Structure**

Sources: [pwnedornot.py:3-30]()

The table below shows the available command-line arguments and their purpose:

| Argument | Flag | Description |
|----------|------|-------------|
| Email | `-e`, `--email` | Specify a single email address to check |
| File | `-f`, `--file` | Load multiple email addresses from a file |
| File Pawned | `-fp`, `--filepawned` | Output file for storing pwned email addresses |
| Domain | `-d`, `--domain` | Filter results by domain name |
| Breach | `-b`, `--breach` | Get information about a specific breach |
| No Dumps | `-n`, `--nodumps` | Skip password dump checks |
| List | `-l`, `--list` | Get a list of all pwned domains |
| Check | `-c`, `--check` | Check if a specific domain is pwned |

Sources: [pwnedornot.py:5-21]()

## 4. Control Flow Architecture

The `main()` function acts as a router that directs the program flow based on the command-line arguments provided by the user.

```mermaid
flowchart TD
    A["main()"]
    B{"list_domain?"}
    C{"check_domain?"}
    D{"breach_name?"}
    E{"addr + domain?"}
    F{"addr only?"}
    G{"file + domain?"}
    H{"file only?"}
    
    I["domains_list()"]
    J["domain_check()"]
    K["breach_info()"]
    L["filtered_check()"]
    M["check()"]
    N["Process file without domain filter"]
    O["Process file with domain filter"]
    P["Error: Invalid arguments"]
    
    A --> B
    B -->|Yes| I
    B -->|No| C
    C -->|Yes| J
    C -->|No| D
    D -->|Yes| K
    D -->|No| E
    E -->|Yes| L
    E -->|No| F
    F -->|Yes| M
    F -->|No| G
    G -->|Yes| O
    G -->|No| H
    H -->|Yes| N
    H -->|No| P
```

**Title: Main Function Control Flow**

Sources: [pwnedornot.py:109-150]()

## 5. Core Functions Implementation

The application is structured around six core functions that handle different aspects of the breach checking process.

### 5.1 Check Functions

Two main functions handle the process of checking if an email has been breached:

```mermaid
flowchart TD
    A["check()"]
    B["filtered_check()"]
    
    C["HTTP Request to HIBP API"]
    D{"Status Code?"}
    E["Process Breach Data"]
    F["Call dump() for Password Info"]
    G["Wait and Retry"]
    H["Handle Error"]
    
    A --> C
    B --> C
    C --> D
    D -->|200| E
    E --> F
    D -->|404| F
    D -->|429| G
    G --> C
    D -->|Other| H
```

**Title: Email Breach Check Functions Flow**

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:197-238]()

### 5.2 Password Dump Processing

The `dump()` function searches for leaked passwords associated with a breached email:

```mermaid
flowchart TD
    A["dump()"]
    B["Request to HIBP API /pasteaccount endpoint"]
    C{"Status Code?"}
    D["Extract dump URLs"]
    E{"Source Type?"}
    F["Process Pastebin URLs"]
    G["Process AdHocUrls"]
    H["Search for passwords in each dump"]
    I["Display found passwords"]
    J["Wait and Retry"]
    K["No dumps found"]
    
    A --> B
    B --> C
    C -->|200| D
    C -->|429| J
    C -->|Other| K
    J --> B
    D --> E
    E -->|Pastebin| F
    E -->|AdHocUrl| G
    F --> H
    G --> H
    H --> I
```

**Title: Password Dump Processing Flow**

Sources: [pwnedornot.py:240-306]()

### 5.3 Breach and Domain Functions

Three additional functions handle breach-specific and domain-specific information:

```mermaid
flowchart TD
    A["breach_info()"]
    B["domains_list()"]
    C["domain_check()"]
    
    D["Request to specific HIBP API endpoint"]
    E{"Status Code?"}
    F["Process and display data"]
    G["Wait and Retry"]
    H["Handle Error/Not Found"]
    
    A --> D
    B --> D
    C --> D
    D --> E
    E -->|200| F
    E -->|429| G
    G --> D
    E -->|404| H
    E -->|Other| H
```

**Title: Breach and Domain Information Functions**

Sources: [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## 6. API Integration Architecture

The tool integrates with the Have I Been Pwned API v3 through a series of HTTP requests to different endpoints. 

```mermaid
classDiagram
    class HIBP_API {
        breachedaccount/{email}
        breachedaccount/{email}?domain={domain}
        pasteaccount/{email}
        breach/{breach_name}
        breaches
        breaches?domain={domain}
    }
    
    class APIClient {
        useragent: Dictionary
        response_codes: Dictionary
        check()
        filtered_check()
        dump()
        breach_info()
        domains_list()
        domain_check()
    }
    
    APIClient --> HIBP_API: requests
```

**Title: HIBP API Integration Architecture**

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:153-159](), [pwnedornot.py:198-205](), [pwnedornot.py:243-247](), [pwnedornot.py:308-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

The table below shows the API endpoints used and their purpose:

| Function | Endpoint | Purpose |
|----------|----------|---------|
| `check()` | `GET /api/v3/breachedaccount/{email}` | Retrieve breach information for a specific email |
| `filtered_check()` | `GET /api/v3/breachedaccount/{email}?domain={domain}` | Retrieve domain-filtered breach information |
| `dump()` | `GET /api/v3/pasteaccount/{email}` | Retrieve password dumps for an email |
| `breach_info()` | `GET /api/v3/breach/{breach_name}` | Get details about a specific breach |
| `domains_list()` | `GET /api/v3/breaches` | List all breached domains |
| `domain_check()` | `GET /api/v3/breaches?domain={domain}` | Check if a domain has been breached |

Sources: [pwnedornot.py:153-159](), [pwnedornot.py:198-205](), [pwnedornot.py:243-247](), [pwnedornot.py:308-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

## 7. Error Handling and Rate Limiting

The application implements sophisticated error handling, particularly for API rate limiting, which is a common limitation when working with the HIBP API.

```mermaid
sequenceDiagram
    participant Script
    participant HIBP as "HIBP API"
    
    Script->>HIBP: Send API request
    
    alt Status 200 (Success)
        HIBP->>Script: Return data
        Script->>Script: Process and display data
    else Status 404 (Not Found)
        HIBP->>Script: Return 404
        Script->>Script: Display "not pwned" message
    else Status 429 (Rate Limited)
        HIBP->>Script: Return 429 with Retry-After header
        Script->>Script: Extract retry time from header
        Script->>Script: Sleep for retry duration
        Script->>HIBP: Retry request after waiting
    else Other status codes
        HIBP->>Script: Return error code
        Script->>Script: Display error message
    end
```

**Title: Error Handling and Rate Limiting Sequence**

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:160-195](), [pwnedornot.py:207-238](), [pwnedornot.py:248-257]()

## 8. Data Processing Architecture

The tool follows a consistent pattern for processing the JSON data returned by the API:

```mermaid
flowchart TD
    A["API Response"]
    B["Decode JSON"]
    C["Parse into Python Objects"]
    D["Extract Relevant Information"]
    E["Format for Display"]
    F["Optional: Save to File"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Title: Data Processing Pipeline**

Sources: [pwnedornot.py:164-177](), [pwnedornot.py:212-225](), [pwnedornot.py:258-267](), [pwnedornot.py:319-333](), [pwnedornot.py:359-366](), [pwnedornot.py:382-398]()

## 9. Configuration Management

The tool uses a JSON-based configuration file to store the API key needed for HIBP API authentication:

```mermaid
flowchart TD
    A["read_config()"]
    B{"Config file exists?"}
    C["Load existing config"]
    D{"API key present?"}
    E["Prompt user for API key"]
    F["Save new API key"]
    G["Set useragent headers with key"]
    
    A --> B
    B -->|Yes| C
    B -->|No| E
    C --> D
    D -->|Yes| G
    D -->|No| E
    E --> F
    F --> G
```

**Title: Configuration Management Flow**

Sources: [pwnedornot.py:88-107](), [pwnedornot.py:63]()

## 10. Password Searching Methodology

The tool employs regular expressions to search for patterns that might indicate passwords in data dumps:

```mermaid
flowchart TD
    A["dump() function"]
    B["Fetch dump URLs"]
    C["Process each dump URL"]
    D["Request dump content"]
    E["Regex search for passwords"]
    F{"Pattern: email:password?"}
    G{"Pattern: *email*?"}
    H["Display found passwords"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|Match found| H
    F -->|No match| G
    G -->|Match found| H
    G -->|No match| C
```

**Title: Password Search Algorithm**

Sources: [pwnedornot.py:290-303]()

## Conclusion

pwnedOrNot features a straightforward, functional architecture that efficiently interacts with the HIBP API. The single-file design simplifies maintenance while still providing comprehensive error handling, especially for API rate limiting. The modular function structure allows for clear separation of concerns between the different types of checks and operations the tool can perform.