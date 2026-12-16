<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/pwnedOrNot · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

pwnedOrNot is an Open Source Intelligence (OSINT) tool designed to check if email addresses or domains have been compromised in data breaches. The tool operates in two phases:

1. It tests email addresses using the HaveIBeenPwned (HIBP) API v3 to determine if they have been involved in known data breaches
2. It searches for associated passwords in available public data dumps

This document provides an overview of the pwnedOrNot system architecture, its core components, and how they interact. For detailed installation instructions, see [Installation and Setup](#2), and for specific usage examples, see [Usage Examples](#4).

Sources: [README.md:3-3](), [README.md:20-25]()

## System Architecture

### High-Level Architecture

The pwnedOrNot tool architecture consists of several key components that work together to provide breach information and password recovery functionality.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["pwnedornot.py CLI"]
    end
    
    subgraph "Configuration"
        config["config.json"]
    end
    
    subgraph "External Services"
        HIBP["HaveIBeenPwned API v3"]
        Dumps["Public Password Dumps"]
    end
    
    CLI -->|"reads API key"| config
    CLI -->|"authenticates & queries"| HIBP
    CLI -->|"searches for passwords"| Dumps
    
    User -->|"provides input\n(email/domain)"| CLI
```

Sources: [pwnedornot.py:63-63](), [pwnedornot.py:91-94](), [pwnedornot.py:153-159](), [pwnedornot.py:242-247]()

### Core Components

pwnedOrNot consists of the following key components:

| Component | Description | File Reference |
|-----------|-------------|----------------|
| CLI Interface | Main script that processes user input and displays results | [pwnedornot.py]() |
| Configuration Storage | Manages API key and user settings | [config.json]() |
| HIBP API Integration | Communicates with HaveIBeenPwned API v3 | [pwnedornot.py:153-159](), [pwnedornot.py:242-247]() |
| Password Dump Processing | Searches for passwords in public dumps | [pwnedornot.py:240-306]() |
| Rate Limiting Handler | Manages API rate limits through retry mechanism | [pwnedornot.py:189-193](), [pwnedornot.py:250-254]() |

Sources: [pwnedornot.py:5-30](), [pwnedornot.py:88-108](), [pwnedornot.py:152-196](), [pwnedornot.py:240-306]()

## Functional Workflow

### User Input Processing

pwnedOrNot supports multiple types of input and search options through command-line arguments.

```mermaid
flowchart TD
    Start["main()"] --> Banner["banner()"]
    Banner --> ReadConfig["read_config()"]
    ReadConfig --> InputCheck{"Check input type"}
    
    InputCheck -->|"-l/--list"| DomainsList["domains_list()"]
    InputCheck -->|"-c/--check DOMAIN"| DomainCheck["domain_check()"]
    InputCheck -->|"-b/--breach NAME"| BreachInfo["breach_info()"]
    InputCheck -->|"-e/--email + -d/--domain"| FilteredCheck["filtered_check()"]
    InputCheck -->|"-e/--email only"| Check["check()"]
    InputCheck -->|"-f/--file only"| FileCheck["Process emails from file"]
    InputCheck -->|"-f/--file + -d/--domain"| FileWithDomain["Process emails with domain filter"]
    
    FileCheck -->|"For each email"| Check
    FileWithDomain -->|"For each email"| FilteredCheck
    
    DomainsList --> Quit["quit()"]
    DomainCheck --> Quit
    BreachInfo --> Quit
    FilteredCheck --> Dump["dump()"]
    Check --> Dump
    Dump --> Quit
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:5-30]()

### API Interaction Flow

The tool interacts with multiple HIBP API endpoints based on the user's query type.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pwnedornot.py"
    participant HIBP as "HaveIBeenPwned API v3"
    participant Dumps as "Public Dumps"
    
    User->>CLI: Provide command line args
    CLI->>CLI: Process arguments
    
    alt Single Email Check
        CLI->>HIBP: GET /api/v3/breachedaccount/{email}
        HIBP->>CLI: Return breach information
        
        alt If breach found and --nodumps not used
            CLI->>HIBP: GET /api/v3/pasteaccount/{email}
            HIBP->>CLI: Return paste information
            CLI->>Dumps: Search for passwords
            Dumps->>CLI: Return passwords if found
        end
    else Domain Check
        CLI->>HIBP: GET /api/v3/breaches?domain={domain}
        HIBP->>CLI: Return domain breach information
    else List All Domains
        CLI->>HIBP: GET /api/v3/breaches
        HIBP->>CLI: Return all breached domains
    else Specific Breach Info
        CLI->>HIBP: GET /api/v3/breach/{breach_name}
        HIBP->>CLI: Return specific breach details
    end
    
    CLI->>User: Display formatted results
```

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:240-306](), [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## Key Functions and Data Processing

### Main Function Architecture

The architecture of pwnedOrNot is organized around several key functions that handle different aspects of the tool's operation.

```mermaid
classDiagram
    class main {
        +Process arguments
        +Call appropriate functions
    }
    
    class check {
        +Check breach status for email
        +Display breach information
        +Call dump() if needed
    }
    
    class filtered_check {
        +Check breach status with domain filter
        +Display filtered breach information
        +Call dump() if needed
    }
    
    class dump {
        +Search for passwords in public dumps
        +Display found passwords
    }
    
    class breach_info {
        +Get information about specific breach
        +Display breach details
    }
    
    class domains_list {
        +Get list of all breached domains
        +Display domain names
    }
    
    class domain_check {
        +Check if domain is breached
        +Display domain breach information
    }
    
    main --> check
    main --> filtered_check
    main --> breach_info
    main --> domains_list
    main --> domain_check
    check --> dump
    filtered_check --> dump
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239](), [pwnedornot.py:240-306](), [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

### Data Processing Flow

This diagram illustrates how data flows through the system and gets processed.

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["User Input"]
        Args["ArgumentParser"]
        Input --> Args
        Args --> InputType{"Input Type"}
    end
    
    subgraph "API Interaction"
        SingleEmail["check()"]
        DomainFiltered["filtered_check()"]
        BreachInfo["breach_info()"]
        DomainsList["domains_list()"]
        DomainCheck["domain_check()"]
        
        InputType -->|"Email"| SingleEmail
        InputType -->|"Email + Domain"| DomainFiltered
        InputType -->|"Breach Name"| BreachInfo
        InputType -->|"List Domains"| DomainsList
        InputType -->|"Check Domain"| DomainCheck
    end
    
    subgraph "Response Processing"
        ProcessResponse["Process API Response"]
        RetryHandler["Handle Rate Limiting"]
        PasswordSearch["dump()"]
        
        SingleEmail --> ProcessResponse
        DomainFiltered --> ProcessResponse
        BreachInfo --> ProcessResponse
        DomainsList --> ProcessResponse
        DomainCheck --> ProcessResponse
        
        ProcessResponse -->|"Status 429"| RetryHandler
        RetryHandler --> SingleEmail
        
        ProcessResponse -->|"Status 200 & !nodumps"| PasswordSearch
    end
    
    subgraph "Output"
        DisplayResults["Display Formatted Results"]
        WriteToFile["Write Results to File"]
        
        ProcessResponse --> DisplayResults
        PasswordSearch --> DisplayResults
        ProcessResponse -->|"--filepawned option"| WriteToFile
    end
```

Sources: [pwnedornot.py:5-30](), [pwnedornot.py:109-150](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239](), [pwnedornot.py:240-306]()

## Key Features

pwnedOrNot provides several key features for checking breach information:

1. **Email breach checking**: Check if individual email addresses have been compromised
2. **Batch processing**: Process multiple email addresses from a file
3. **Domain filtering**: Filter breach results by domain name
4. **Domain breach checking**: Check if entire domains have been compromised
5. **Password recovery**: Search for compromised passwords in public dumps
6. **API rate limit handling**: Automatically handle HIBP API rate limiting with retries
7. **Breach details**: Display comprehensive information about breaches

Sources: [README.md:42-63](), [pwnedornot.py:5-30]()

## API Integration

pwnedOrNot integrates with the HaveIBeenPwned API v3, which requires authentication with an API key. The tool interacts with the following endpoints:

| Endpoint | Function | Purpose |
|----------|----------|---------|
| `/api/v3/breachedaccount/{email}` | `check()` | Get breach information for an email |
| `/api/v3/breachedaccount/{email}?domain={domain}` | `filtered_check()` | Get domain-filtered breach information |
| `/api/v3/pasteaccount/{email}` | `dump()` | Get paste information for email |
| `/api/v3/breach/{breach_name}` | `breach_info()` | Get information about specific breach |
| `/api/v3/breaches` | `domains_list()` | Get list of all breached domains |
| `/api/v3/breaches?domain={domain}` | `domain_check()` | Check if domain is breached |

The tool handles various API response codes as defined in the `response_codes` dictionary:

| Code | Description | Handling |
|------|-------------|----------|
| 200 | OK | Process and display breach information |
| 404 | Not Pwned | Display "not pwned" message |
| 429 | Too many requests | Wait for rate limit and retry |
| Others | Various errors | Display error message |

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:153-159](), [pwnedornot.py:242-247](), [pwnedornot.py:309-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

## Deployment Options

pwnedOrNot can be deployed in multiple ways:

1. **Native Installation**: Using the `install.sh` script on Linux systems (including Kali, Ubuntu, BlackArch, Nethunter, and Termux)
2. **Package Manager**: Installation via package manager on BlackArch Linux (`pacman -S pwnedornot`)
3. **Docker Deployment**: Containerized deployment using the provided Dockerfile

Native and Docker installations both set up the required configuration directory structure and install necessary dependencies.

Sources: [README.md:72-94]()

---

