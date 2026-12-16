<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 3 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



## Purpose and Scope

This document describes the system architecture of email2phonenumber, an OSINT tool designed to discover a target's phone number using only their email address. The architecture explanation covers the tool's major components, data flow patterns, and interactions with external services. For specific usage instructions, see [Command-line Interface](#5) and for detailed explanations of individual functions, see [Core Functionality](#4).

## High-Level Architecture Overview

Email2phonenumber employs a modular architecture built around three primary functional components that can work independently or as part of a pipeline. The system is designed to progressively narrow down possible phone numbers associated with a target email address.

### Components Diagram

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["email2phonenumber.py"]
        CLI --> S["scrape command"]
        CLI --> G["generate command"]
        CLI --> B["bruteforce command"]
    end
    
    subgraph "Core Components"
        S --> SS["start_scrapping()"]
        G --> GG["get_possible_phone_numbers()"]
        B --> BB["start_brute_force()"]
        
        SS --> SL["scrape_last_pass()"]
        SS --> SE["scrape_ebay()"]
        SS --> SP["scrape_paypal()"]
        
        BB --> BA["get_masked_email_amazon()"]
        BB --> BT["get_masked_email_twitter()"]
    end
    
    subgraph "Utility Components"
        U1["set_proxy_list()"]
        U2["cache_valid_block_numbers()"]
        U3["random user agent selection"]
    end
    
    SS -.-> U1
    SS -.-> U3
    GG -.-> U2
    BB -.-> U1
    BB -.-> U3
```

Sources: [email2phonenumber.py:45-58](), [email2phonenumber.py:61-403](), [email2phonenumber.py:406-524](), [email2phonenumber.py:527-541](), [email2phonenumber.py:826-889]()

## Component Interactions and Data Flow

The tool uses a progressive discovery approach where each component can feed data to the next in sequence. Partial phone digits discovered via scraping can inform the generation of possible numbers, which can then be verified through bruteforcing.

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "User Input"
        A1["Email Address"]
        A2["Phone Mask"]
        A3["Proxy Configuration"]
    end
    
    subgraph "Scrape Component"
        S1["start_scrapping()"]
        S2["Website Scrapers"]
        S3["Partial Phone Digits"]
    end
    
    subgraph "Generate Component"
        G1["get_possible_phone_numbers()"]
        G2["NANPA Data Processing"]
        G3["Phone Number Dictionary"]
    end
    
    subgraph "Bruteforce Component"
        B1["start_brute_force()"]
        B2["Password Reset Tests"]
        B3["Masked Email Comparison"]
        B4["Matching Phone Number"]
    end
    
    A1 --> S1
    A3 --> S1
    S1 --> S2
    S2 --> S3
    
    S3 --> A2
    A2 --> G1
    G1 --> G2
    G2 --> G3
    
    G3 --> B1
    A1 --> B1
    A3 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
```

Sources: [email2phonenumber.py:45-58](), [email2phonenumber.py:527-541](), [email2phonenumber.py:826-889]()

## Command Line Parser Architecture

The tool implements a command-line interface using Python's `argparse` module with three subcommands corresponding to the main components. The parser design follows a consistent pattern for each subcommand with common parameters like proxy configuration.

### Command Line Parser Diagram

```mermaid
graph TD
    subgraph "ArgumentParser Structure"
        AP["Main Parser"]
        AP --> SP["Subparsers"]
        SP --> SC1["scrape"]
        SP --> SC2["generate"]
        SP --> SC3["bruteforce"]
        
        SC1 --> A1["email (-e)"]
        SC1 --> A2["proxies (-p)"]
        SC1 --> A3["quiet mode (-q)"]
        
        SC2 --> B1["mask (-m)"]
        SC2 --> B2["output file (-o)"]
        SC2 --> B3["proxies (-p)"]
        SC2 --> B4["quiet mode (-q)"]
        
        SC3 --> C1["email (-e)"]
        SC3 --> C2["mask (-m) or dictionary (-d)"]
        SC3 --> C3["proxies (-p)"]
        SC3 --> C4["quiet mode (-q)"]
        SC3 --> C5["verbose mode (-v)"]
    end
```

Sources: [email2phonenumber.py:969-1005]()

## Scrape Component Architecture

The Scrape component extracts partial phone number digits from various online services by exploiting information leakage in password reset flows.

### Scrape Component Workflow

```mermaid
graph TD
    subgraph "Scrape Module"
        SS["start_scrapping()"]
        SS --> SL["scrape_last_pass()"]
        SS --> SE["scrape_ebay()"]
        SS --> SP["scrape_paypal()"]
        
        SL --> L1["Init Session"]
        L1 --> L2["Get CSRF Token"]
        L2 --> L3["Submit Email"]
        L3 --> L4["Extract Phone Digits"]
        
        SE --> E1["Init Session"]
        E1 --> E2["Get Token"]
        E2 --> E3["Submit Email"]
        E3 --> E4["Extract Phone Digits"]
        
        SP --> P1["Init Session"]
        P1 --> P2["Get Tokens"]
        P2 --> P3["Submit Email"]
        P3 --> P4["Extract Phone Digits"]
    end
```

Sources: [email2phonenumber.py:527-541](), [email2phonenumber.py:543-610](), [email2phonenumber.py:613-691](), [email2phonenumber.py:694-822]()

### Service-Specific Implementations

Each scraped service has a dedicated function that follows a similar pattern:
1. Initialize a session with randomized user agent
2. Get required tokens/cookies from initial page
3. Submit email for password reset
4. Parse response to extract phone number digits

The implementation uses custom regular expressions to extract the partial phone digits from each service's response.

## Generate Component Architecture

The Generate component creates a list of valid phone numbers based on a masked input (e.g., "555XXX1234") by consulting the North American Numbering Plan Administration (NANPA) data.

### Generate Component Workflow

```mermaid
graph TD
    subgraph "Generate Module"
        G1["get_possible_phone_numbers()"]
        G1 --> G2["Download/Cache NANPA Data"]
        G2 --> G3["Parse Area Codes & Exchanges"]
        G3 --> G4["Query National Pooling"]
        G4 --> G5["cache_valid_block_numbers()"]
        G5 --> G6["Generate Number Combinations"]
        G6 --> G7["Return Valid Numbers"]
    end
```

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:891-949]()

### Number Generation Logic

The generation process consists of these key steps:
1. Parse the masked phone number to identify which digits are known/unknown
2. Download and parse NANPA data to identify valid area code + exchange combinations
3. Query the National Pooling database to find valid block numbers
4. Generate all possible combinations for the remaining masked digits
5. Return a filtered list of potentially valid phone numbers

The implementation leverages caching of NANPA data and pooling information to improve performance for repeated queries.

## Bruteforce Component Architecture

The Bruteforce component tests a list of potential phone numbers against online services, looking for a match with the target email.

### Bruteforce Component Workflow

```mermaid
graph TD
    subgraph "Bruteforce Module"
        B1["start_brute_force()"]
        B1 -->|"quiet mode"| B2["get_masked_email_twitter()"]
        B1 -->|"standard mode"| B3["Both Services"]
        B3 --> B2
        B3 --> B4["get_masked_email_amazon()"]
        
        B2 --> T1["Process Each Number"]
        T1 --> T2["Request Password Reset"]
        T2 --> T3["Get Masked Email"]
        T3 --> T4["Compare with Target"]
        
        B4 --> A1["Process Each Number"]
        A1 --> A2["Request Password Reset"]
        A2 --> A3["Get Masked Email"]
        A3 --> A4["Compare with Target"]
    end
```

Sources: [email2phonenumber.py:45-58](), [email2phonenumber.py:61-403](), [email2phonenumber.py:406-524]()

### Verification Technique

The bruteforce process works by:
1. Taking a list of potential phone numbers (from generation or a dictionary)
2. For each number, initiating a password reset flow on services like Amazon or Twitter
3. Extracting the masked email address from the response (e.g., "j***e@example.com")
4. Comparing the masked email pattern with the target email
5. Reporting matches as potential discovered phone numbers

The implementation handles various responses including errors, captchas, and rate limits using proxies and user agent rotation.

## Utility Components

The system includes several utility components that support the main functional modules:

### Proxy and User Agent Management

```mermaid
graph TD
    subgraph "Utility Components"
        U1["set_proxy_list()"]
        U2["userAgents list"]
        U3["cache_valid_block_numbers()"]
        U4["poolingCache dictionary"]
        
        U1 --> P1["Parse Proxy File"]
        P1 --> P2["Format Proxy Dictionary"]
        
        U2 --> A1["Random Selection"]
        A1 --> A2["Rotation Across Requests"]
        
        U3 --> C1["Request Block Data"]
        C1 --> C2["Parse Response"]
        C2 --> C3["Update poolingCache"]
        
        U4 --> D1["Area Code Index"]
        D1 --> D2["Exchange Index"]
        D2 --> D3["Block Numbers List"]
    end
```

Sources: [email2phonenumber.py:27-37](), [email2phonenumber.py:891-949](), [email2phonenumber.py:952-966]()

### Key Utility Functions:

1. **Proxy Management**:
   - `set_proxy_list()`: Parses a file containing proxy servers and configures their use
   - Global `proxyList` variable: Stores formatted proxy configurations

2. **User Agent Rotation**:
   - Global `userAgents` list: Contains various browser user agent strings
   - Random selection for each request to avoid detection

3. **Number Validation Caching**:
   - `cache_valid_block_numbers()`: Queries the National Pooling database and caches results
   - Global `poolingCache` dictionary: Stores valid block numbers by area code and exchange

## External Dependencies and Services

The system interacts with several external services and relies on specific dependencies for operation.

### Dependencies Table

| Type | Name | Purpose |
|------|------|---------|
| **Python Libraries** | requests | HTTP request handling |
| | beautifulsoup4 | HTML parsing for responses |
| | argparse | Command-line interface |
| | re | Regular expression pattern matching |
| | zipfile | NANPA data processing |
| | itertools | Number combination generation |
| **External Data** | NANPA database | Valid area code/exchange combinations |
| | National Pooling | Valid block numbers for carriers |
| **Web Services** | LastPass | Scraping partial phone digits |
| | eBay | Scraping partial phone digits |
| | PayPal | Scraping partial phone digits |
| | Amazon | Bruteforce verification |
| | Twitter | Bruteforce verification |

Sources: [email2phonenumber.py:1-13](), [README.md:14-18]()

## Request Flow Architecture

The system implements a consistent pattern for interacting with external services while managing sessions, tokens, and error handling.

### Typical Request Flow

```mermaid
flowchart TD
    I["Initialize Session"] --> R1["Initial Request"]
    R1 --> T["Extract Tokens/Cookies"]
    T --> R2["Form Submission with Email/Phone"]
    R2 --> P["Process Response"]
    P --> E{"Response Type"}
    E -->|"Success"| M["Extract Masked Information"]
    E -->|"Error/Captcha"| H["Handle Error"]
    E -->|"Rate Limit"| L["Log Warning"]
    M --> C["Compare with Target"]
    C --> F["Report Findings"]
```

Sources: [email2phonenumber.py:61-403](), [email2phonenumber.py:406-524](), [email2phonenumber.py:543-610](), [email2phonenumber.py:613-691](), [email2phonenumber.py:694-822]()

## Error Handling Architecture

The system includes structured error handling for various failure scenarios encountered during service interactions:

1. **Connection Errors**: Handled via proxy rotation and session management
2. **Service Rate Limits**: Logged as warnings with an option to try different proxies
3. **CAPTCHA Detection**: Identified and logged with verbose output options
4. **Invalid Data**: Validation checks before processing user inputs
5. **Service-Specific Errors**: Custom handling for each service's unique responses

Most error cases are handled at the service function level, with appropriate logging to indicate the issue to the user.

Sources: [email2phonenumber.py:317-400](), [email2phonenumber.py:472-520]()

## Conclusion

Email2phonenumber employs a modular architecture with three main components that can be used independently or sequentially. The system is designed to progressively narrow down potential phone numbers associated with an email address by leveraging information leakage in password reset flows across multiple online services. The command-line interface provides flexible access to the tool's functionality, while utility components ensure efficient operation across various scenarios.

The effectiveness of the tool largely depends on external services continuing to expose partial information during password reset processes, with many originally supported services having implemented protections against this type of information leakage over time.

---

