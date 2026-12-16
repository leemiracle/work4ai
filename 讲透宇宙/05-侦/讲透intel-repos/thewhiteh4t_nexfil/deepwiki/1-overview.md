<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [src/nexfil/metadata.json](src/nexfil/metadata.json)

</details>



## Purpose and Scope

Nexfil is an OSINT (Open Source Intelligence) tool designed to find social media profiles and online presence for a given username across multiple platforms. It enables investigators, security researchers, and other professionals to quickly discover where a specific username exists online. Nexfil is built to be fast and efficient, searching across more than 300 websites while minimizing false positives.

For detailed installation instructions, see [Installation and Setup](#2). For command-line usage and examples, see [Command Line Interface](#3).

## Key Features and Capabilities

Nexfil offers several important capabilities that make it a powerful username lookup tool:

| Feature | Description |
|---------|-------------|
| Speed | Completes lookups in under 20 seconds |
| Coverage | Searches across 300+ platforms and websites |
| Batch Processing | Process multiple usernames via command-line or file input |
| Automatic Saving | Results are automatically saved to text files |
| Proxy Support | Supports configurable proxy connections |
| Multiple Testing Methods | Uses various techniques to validate username existence |

Sources: [README.md:18-47](), [pyproject.toml:7-10]()

## System Overview

At its core, Nexfil operates by taking a username input, generating URLs for hundreds of popular websites and services, and then testing each one to determine if the username exists on that platform. The tool employs various testing methods to minimize false positives and accurately identify legitimate accounts.

```mermaid
graph TD
    User(["User"]) --> |"provides username(s)"| CLI["cli.py main()"]
    CLI --> |"loads"| URLStore["url_store.json"]
    CLI --> |"processes"| Username["Username"]
    
    subgraph "Testing Methods"
        Username --> Method["method.py: HTTP Status Checks"]
        Username --> String["string_case.py: Content Matching"]
        Username --> Redirect["redirect.py: Redirect Analysis"]
        Username --> API["api.py: API Testing"]
        Username --> Alt["alt.py: Alt URL Testing"]
        Username --> Headless["headless.py: Browser Automation"]
        Username --> URL["url.py: URL Validation"]
        Username --> Sub["sub.py: Subdomain Testing"]
    end
    
    Method & String & Redirect & API & Alt & Headless & URL & Sub --> |"results"| Printer["printer.py: Output Handling"]
    Method & String & Redirect & API & Alt & Headless & URL & Sub --> |"errors"| Logger["write_log.py: Error Logging"]
    
    Printer --> |"updates"| Share["share.py: Shared State"]
    Printer --> |"displays to"| Console["Console Output"]
    Printer --> |"writes to"| Files["Results Files"]
```

Sources: [pyproject.toml:22-28](), [README.md:38-47]()

## Data Flow Architecture

The following diagram illustrates how data flows through the Nexfil system, from user input to results output:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli.py (main entry point)"
    participant URLStore as "url_store.json"
    participant TestMethods as "Testing Methods"
    participant Internet as "Internet Services"
    participant Share as "share.py (State)"
    participant Printer as "printer.py"
    
    User->>CLI: Run with username parameter
    CLI->>CLI: Parse arguments using argparse
    CLI->>URLStore: Load URL templates
    
    loop For each website in URLStore
        CLI->>TestMethods: Dispatch to appropriate test method
        TestMethods->>Internet: Send request with username
        Internet-->>TestMethods: Return response
        TestMethods->>Share: Update found/not found lists
        TestMethods->>Printer: Process and display result
    end
    
    Printer->>User: Display colored output in console
    Printer->>User: Save results to file
```

Sources: [README.md:38-47](), [pyproject.toml:35-36]()

## Technical Components

Nexfil is organized into several core components, each with specific responsibilities:

### 1. Command Line Interface

The CLI module (`cli.py`) serves as the main entry point for Nexfil. It parses command-line arguments, handles user input processing, and coordinates the overall execution flow of the tool.

### 2. URL Store

The URL store (`url_store.json`) contains template URLs for hundreds of websites along with metadata about which testing method to use. This structured data allows Nexfil to know how to check for user existence across different platforms.

### 3. Testing Methodology

Nexfil employs multiple testing strategies to verify username existence:

```mermaid
graph TD
    subgraph "Testing Methodology"
        Method["method.py: HTTP Status Code"] --> |"200 = Found"| Results
        String["string_case.py"] --> |"String Presence/Absence"| Results
        Redirect["redirect.py"] --> |"Redirect Patterns"| Results
        API["api.py"] --> |"API Response Analysis"| Results
        Alt["alt.py"] --> |"Alternative URL Tests"| Results
        Headless["headless.py"] --> |"DOM Elements Check"| Results
        URL["url.py"] --> |"URL Structure Validation"| Results
        Sub["sub.py"] --> |"Subdomain Existence"| Results
        
        Results["Result Determination"]
    end
```

Sources: [pyproject.toml:22-28]()

### 4. Output Handling

The printer module (`printer.py`) manages console output with colored formatting and writes results to file storage. It works alongside the shared state module (`share.py`) which maintains lists of found profiles, errors, and timeouts.

## Dependencies

Nexfil relies on several key Python libraries to function:

- `aiohttp`: For asynchronous HTTP requests
- `tldextract`: For URL and domain parsing
- `requests`: For standard HTTP requests
- `packaging`: For version management
- `undetected_chromedriver`: For browser automation in headless testing

Sources: [pyproject.toml:22-28]()

## Technical Requirements

Nexfil is built with Python and requires:

- Python 3.10 or higher
- Internet connectivity to test websites
- Appropriate permissions for file operations
- Chrome browser installed (for headless browser testing)

Sources: [pyproject.toml:14-21]()

## Usage Context

Nexfil is designed primarily for:
- OSINT investigations
- Security research
- Account discovery
- Digital footprint mapping
- Identity verification

The tool has been featured in security publications like Hakin9 Magazine and The Privacy, Security, and OSINT Show, highlighting its effectiveness and utility in the security community.

Sources: [README.md:29-35]()

---

