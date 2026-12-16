<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 4 Core Functionality · fetched 2026-11-19 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



This document provides a technical overview of the core functionality of the email2phonenumber OSINT tool. The tool leverages three primary capabilities—scraping, generating, and bruteforcing—to correlate email addresses with phone numbers. For information about installation and system requirements, see [Installation and Requirements](#2), and for details about the command-line interface, see [Command-line Interface](#5).

## Overview of Core Functions

The email2phonenumber tool is built around three main functions that can be used independently or as part of a pipeline:

1. **Scrape** - Extracts partial phone number digits from websites using password reset functionality
2. **Generate** - Creates a dictionary of valid phone numbers based on NANPA data and partial information
3. **Bruteforce** - Tests possible phone numbers against services that return masked emails for verification

### Function Pipeline Diagram

```mermaid
flowchart TB
    subgraph "Data Collection"
        A["Scrape Function"]
        B["Partial Phone Digits"]
    end
    
    subgraph "Number Generation"
        C["Generate Function"]
        D["Complete Phone Number Dictionary"]
    end
    
    subgraph "Verification"
        E["Bruteforce Function"]
        F["Confirmed Phone Number"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [email2phonenumber.py:527-540](), [email2phonenumber.py:826-888](), [email2phonenumber.py:45-58]()

## Scrape Function

The scrape function extracts partial phone number information by initiating password reset processes on websites that expose digits of the phone number during verification.

### Supported Services

The tool currently implements scrapers for the following services:

| Service  | Information Extracted           | Implementation             |
|----------|--------------------------------|----------------------------|
| LastPass | Last 2 digits, number length   | `scrape_last_pass()`       |
| eBay     | First digit, last 2 digits     | `scrape_ebay()`            |
| PayPal   | First digit, last digits, length | `scrape_paypal()`        |

### Scraping Implementation

```mermaid
flowchart LR
    A["start_scrapping()"] --> B{"quiet_mode?"}
    B -->|"Yes (silent)"| C["scrape_paypal()"]
    B -->|"No"| D["scrape_ebay()"]
    D --> E["scrape_last_pass()"]
    E --> C
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The scraping process:

1. Simulates a password reset request using the target's email
2. Extracts phone number digits from the response (using regex)
3. Reports discovered information to the user

Each service scraper follows a similar pattern:
- Establish a session with the website
- Submit the target email for password reset
- Parse the response to extract any exposed phone digits

Sources: [email2phonenumber.py:527-540](), [email2phonenumber.py:543-611](), [email2phonenumber.py:613-691](), [email2phonenumber.py:694-822]()

## Generate Function

The generate function creates a list of valid phone numbers based on NANPA (North American Numbering Plan Administration) data and partial information obtained from the scrape function.

### Number Generation Process

```mermaid
flowchart TD
    A["get_possible_phone_numbers()"] --> B["Download/Update NANPA Data"]
    B --> C["Parse Masked Phone Pattern"]
    C --> D["Find Valid Area Codes & Exchanges"]
    D --> E["cache_valid_block_numbers()"]
    E --> F["Query National Pooling"]
    F --> G["Determine Valid Block Numbers"]
    G --> H["Generate All Possible Subscriber Numbers"]
    H --> I["Return Complete Phone Number List"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The generation process:

1. Downloads and processes NANPA data containing valid area codes and exchanges
2. Uses the masked phone pattern (e.g., `555XXX1234`) to constrain the search
3. Validates numbers against the National Pooling database
4. Generates all possible combinations for the unknown digits

The function efficiently handles the complex North American telephone numbering rules to ensure that only valid numbers are generated.

Sources: [email2phonenumber.py:826-888](), [email2phonenumber.py:891-949]()

### NANPA Data Processing

The tool uses the following data sources:
- NANPA's list of allocated area codes and exchanges
- National Pooling Administration data for block number validation

Numbers are generated according to this format:
- NPA (Area Code): First 3 digits
- NXX (Exchange): Next 3 digits
- Block Number: 7th digit
- Subscriber Number: Last 4 digits

Only combinations that follow the North American numbering plan rules are included in the output.

Sources: [email2phonenumber.py:835-845]()

## Bruteforce Function

The bruteforce function tests possible phone numbers against password reset services to identify which one corresponds to the target email address.

### Bruteforce Process

```mermaid
flowchart TD
    A["start_brute_force()"] --> B{"quiet_mode?"}
    B -->|"Yes (silent)"| C["get_masked_email_twitter()"]
    B -->|"No"| D["get_masked_email_amazon()"]
    D --> C
    
    subgraph "Amazon Method"
        D --> E["Initiate Password Reset"]
        E --> F["Extract Masked Email"]
        F --> G["Compare with Target Email"]
    end
    
    subgraph "Twitter Method"
        C --> H["Initiate Password Reset"]
        H --> I["Extract Masked Email"]
        I --> J["Compare with Target Email"]
    end
    
    G --> K["Report Matching Number"]
    J --> K
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

The bruteforce function:

1. Takes a list of possible phone numbers (from the generate function or a file)
2. For each number, initiates a password reset on supported services
3. Extracts the masked email address returned by the service
4. Compares the masked email pattern with the target email
5. Reports a match when found

### Service Implementation Details

Each implemented service works differently:

**Amazon Implementation:**
- Simulates a password reset using a phone number
- Parses the response for a masked email (e.g., "j***e@example.com")
- Compares length, first character, and domain with the target email

**Twitter Implementation:**
- Similar approach but uses Twitter's password reset page
- Checks masked email patterns for matching characteristics

The matching algorithm looks for specific patterns:
- Same length as the target email
- Matching first character
- Matching domain portion

Sources: [email2phonenumber.py:45-58](), [email2phonenumber.py:61-403](), [email2phonenumber.py:406-524]()

## Code Integration and Data Flow

The following diagram shows how the three main functions integrate with shared components and how data flows through the system:

```mermaid
flowchart TD
    A["Command-Line Interface"] --> B["Action Selection"]
    
    B -->|"scrape"| C["start_scrapping()"]
    B -->|"generate"| D["get_possible_phone_numbers()"]
    B -->|"bruteforce"| E["start_brute_force()"]
    
    C -->|"Partial Digits"| F["User/Output"]
    D -->|"Phone Dictionary"| G["File Output/User"]
    G --> E
    E -->|"Matched Number"| H["User/Output"]
    
    subgraph "Shared Components"
        I["set_proxy_list()"]
        J["random_user_agent"]
        K["poolingCache"]
    end
    
    C -.-> I
    C -.-> J
    D -.-> I
    D -.-> K
    E -.-> I
    E -.-> J
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [email2phonenumber.py:969-1075](), [email2phonenumber.py:952-966](), [email2phonenumber.py:27-37](), [email2phonenumber.py:42]()

## Function Call Flow

The following diagram illustrates the typical call flow for the three main functions:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant SF as "Scrape Functions"
    participant GF as "Generate Functions"
    participant BF as "Bruteforce Functions"
    participant ES as "External Services"
    
    User->>CLI: "scrape -e target@email.com"
    CLI->>SF: start_scrapping(email, quiet_mode)
    SF->>ES: HTTP Requests to Services
    ES->>SF: Responses with Partial Digits
    SF->>User: Display Results
    
    User->>CLI: "generate -m 555XXX1234"
    CLI->>GF: get_possible_phone_numbers(mask)
    GF->>ES: Download NANPA Data
    GF->>ES: Query National Pooling
    GF->>User: Output Number Dictionary
    
    User->>CLI: "bruteforce -e email -m mask"
    CLI->>GF: get_possible_phone_numbers(mask)
    GF->>BF: start_brute_force(numbers, email)
    BF->>ES: Reset Password Requests
    ES->>BF: Masked Email Responses
    BF->>User: Report Matching Number
    
    Note over User,ES: Complete Pipeline Example
    User->>SF: Scrape for Partial Digits
    SF->>GF: Generate with Discovered Pattern
    GF->>BF: Bruteforce with Generated Numbers
    BF->>User: Final Phone Number
```

Sources: [email2phonenumber.py:1016-1075]()

## Limitations and Considerations

- Many website services have implemented protections against this technique
- The tool requires proxies to avoid IP-based rate limiting and CAPTCHAs
- The generate function can produce large dictionaries depending on how many digits are masked
- The bruteforce process can be time-consuming and may trigger account protections

For detailed information about limitations and mitigations, see [Limitations and Mitigations](#8).

Sources: [README.md:8-11]()

---

