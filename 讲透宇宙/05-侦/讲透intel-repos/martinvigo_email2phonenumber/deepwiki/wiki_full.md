# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



email2phonenumber is an Open Source Intelligence (OSINT) tool designed to discover phone numbers associated with email addresses. It leverages vulnerabilities in password reset mechanisms of various online services to correlate emails with phone numbers without alerting the target.

For installation instructions, see [Installation and Requirements](#2). For detailed usage examples, see [Usage Examples](#7).

## Purpose and Core Functionality

This tool enables security researchers to demonstrate how public services can leak sensitive information. It has three main functions:

```mermaid
flowchart LR
    A["email2phonenumber.py"]
    A --> B["scrape()"]
    A --> C["generate()"]
    A --> D["bruteforce()"]
    
    B --> B1["Extract partial phone digits from\npassword reset forms"]
    C --> C1["Generate possible phone numbers\nbased on NANPA data"]
    D --> D1["Test numbers against services\nto find matching phone"]
```

Sources: [email2phonenumber.py:526-540](), [email2phonenumber.py:826-889](), [email2phonenumber.py:45-59](), [README.md:13-18]()

| Function | Purpose | Key Features |
|----------|---------|--------------|
| scrape | Extracts partial phone number digits | Queries password reset forms on services like eBay, PayPal, LastPass |
| generate | Creates list of valid phone numbers | Uses NANPA (North American Numbering Plan Administration) data |
| bruteforce | Verifies which number matches the email | Tests password resets without notifying the target |

## System Architecture

The tool is built around a modular architecture with specialized components for each main function:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["argparse Parser"]
        S["scrape Subcommand"]
        G["generate Subcommand"]
        B["bruteforce Subcommand"]
        CLI --> S
        CLI --> G
        CLI --> B
    end
    
    subgraph "Core Functions"
        SF["start_scrapping()"]
        GF["get_possible_phone_numbers()"]
        BF["start_brute_force()"]
        
        S --> SF
        G --> GF
        B --> BF
    end
    
    subgraph "Service Modules"
        SSL["scrape_last_pass()"]
        SSE["scrape_ebay()"]
        SSP["scrape_paypal()"]
        
        GNP["NANPA Data Processing"]
        CNB["cache_valid_block_numbers()"]
        
        BFA["get_masked_email_amazon()"]
        BFT["get_masked_email_twitter()"]
        
        SF --> SSL
        SF --> SSE
        SF --> SSP
        
        GF --> GNP
        GNP --> CNB
        
        BF --> BFA
        BF --> BFT
    end
    
    subgraph "Utilities"
        PL["set_proxy_list()"]
        UA["userAgents Array"]
        PC["poolingCache Dictionary"]
        
        SSL --> PL
        SSL --> UA
        CNB --> PC
        BFA --> PL
        BFA --> UA
    end
```

Sources: [email2phonenumber.py:968-1005](), [email2phonenumber.py:526-540](), [email2phonenumber.py:826-889](), [email2phonenumber.py:45-59]()

## Data Flow

The following diagram illustrates how data flows through the system:

```mermaid
flowchart TD
    E["User Email"] --> Scrape["Scrape Module"]
    Scrape --> PartialDigits["Partial Phone Digits"]
    PartialDigits --> Mask["Phone Number Mask (e.g., 555XXX1234)"]
    Mask --> Generate["Generate Module"]
    
    N["NANPA Database"]-.->Generate
    P["National Pooling Database"]-.->Generate
    Generate --> PhoneList["Phone Number List"]
    
    PhoneList --> Bruteforce["Bruteforce Module"]
    E --> Bruteforce
    
    Bruteforce --> Services["Password Reset Services"]
    Services --> MaskedEmails["Masked Email Responses"]
    MaskedEmails --> Compare["Compare with Target Email"]
    Compare --> MatchedNumber["Matched Phone Number"]
```

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:890-949](), [email2phonenumber.py:45-59]()

## Key Components

### Scrape Module

The scrape module extracts partial phone digits from password reset forms on various websites:

- **LastPass**: Extracts last 2 digits and country code information
- **eBay**: Can extract first digit and last 2 digits
- **PayPal**: Extracts multiple digits, depending on response

Sources: [email2phonenumber.py:543-598](), [email2phonenumber.py:613-691](), [email2phonenumber.py:694-822]()

### Generate Module

This module creates valid phone numbers based on the North American Numbering Plan (NANPA):

1. Downloads and processes NANPA data from nationalnanpa.com
2. Uses National Pooling database to determine valid number blocks
3. Generates all possible combinations based on known digits and numbering rules
4. Produces a dictionary file of valid phone numbers to test

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:890-949]()

### Bruteforce Module

The bruteforce module verifies which phone number matches the target email:

- Uses Amazon and Twitter password reset functionality
- Does not trigger notifications to the target
- Compares masked email responses against the known target email
- Uses proxy rotation to avoid IP-based restrictions
- Implements user agent rotation to avoid detection

Sources: [email2phonenumber.py:45-59](), [email2phonenumber.py:61-404](), [email2phonenumber.py:406-524]()

## Command-Line Interface

The tool uses a subcommand-based command-line interface:

```mermaid
graph TD
    subgraph "email2phonenumber.py"
        main["Main Parser"]
        scrape["scrape"]
        generate["generate"]
        bruteforce["bruteforce"]
        
        main --> scrape
        main --> generate
        main --> bruteforce
        
        subgraph "scrape options"
            s1["-e (email)"]
            s2["-p (proxy list)"]
            s3["-q (quiet mode)"]
            scrape --> s1
            scrape --> s2
            scrape --> s3
        end
        
        subgraph "generate options"
            g1["-m (mask)"]
            g2["-o (output file)"]
            g3["-p (proxy list)"]
            g4["-q (quiet mode)"]
            generate --> g1
            generate --> g2
            generate --> g3
            generate --> g4
        end
        
        subgraph "bruteforce options"
            b1["-e (email)"]
            b2["-m (mask)"]
            b3["-d (dictionary file)"]
            b4["-p (proxy list)"]
            b5["-q (quiet mode)"]
            b6["-v (verbose mode)"]
            bruteforce --> b1
            bruteforce --> b2
            bruteforce --> b3
            bruteforce --> b4
            bruteforce --> b5
            bruteforce --> b6
        end
    end
```

Sources: [email2phonenumber.py:968-1005](), [README.md:29-42]()

## Typical Workflow

A typical usage workflow involves all three modules in sequence:

1. **Scrape Phase**: Extract partial phone number information
   ```
   python3 email2phonenumber.py scrape -e target@email.com
   ```

2. **Generate Phase**: Create a dictionary of possible numbers using discovered digits
   ```
   python3 email2phonenumber.py generate -m 555XXX1234 -o /tmp/dic.txt
   ```

3. **Bruteforce Phase**: Test generated numbers to find the matching one
   ```
   python3 email2phonenumber.py bruteforce -e target@email.com -d /tmp/dic.txt -p /tmp/proxies.txt
   ```

Sources: [README.md:30-42](), [email2phonenumber.py:1016-1075]()

## Implementation Details

### Proxy and User Agent Handling

To avoid detection and IP-based restrictions, the tool implements:

- User agent rotation from a predefined list of browser agents
- Optional proxy support for all HTTP requests
- Session management to maintain cookies during the process

Sources: [email2phonenumber.py:27-37](), [email2phonenumber.py:952-966]()

### NANPA Data Processing

Phone number generation leverages public telecommunications data:

1. Downloads ZIP file from nationalnanpa.com
2. Parses area codes and exchanges
3. Queries National Pooling database for valid block numbers
4. Caches results to improve performance on subsequent runs

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:890-949]()

## Current Status

As noted in the README, this tool was developed as a proof-of-concept for OSINT research. Many of the originally supported services have since implemented protections against these techniques:

- Captchas on password reset forms
- Email verification before showing phone information
- Reduced information disclosure in masked data

The repository author recommends checking his newer tool "Phonerator" for maintained phone number generation capabilities.

For more information about limitations and mitigations, see [Limitations and Mitigations](#8).

Sources: [README.md:8-11]()

---

# Page: Installation and Requirements

# Installation and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document outlines the installation process, system requirements, and dependencies needed to set up the email2phonenumber OSINT tool. It focuses specifically on preparing your environment to run the tool. For information about using the tool after installation, see [Core Functionality](#4) and [Command-line Interface](#5).

## System Requirements

email2phonenumber is designed to be lightweight and has minimal system requirements:

- Python 3.x
- Internet connection (for both installation and operation)
- Sufficient disk space for NANPA data when using the generate function
- No special hardware requirements

```mermaid
graph TD
    A["System Requirements"]
    A --> B["Python 3.x"]
    A --> C["Internet Connection"]
    A --> D["Disk Space for NANPA Data"]
    
    B --> E["Used for all script operations"]
    C --> F["Required for package installation<br/>and API calls to services"]
    D --> G["Only needed when using<br/>the generate function"]
```

Sources: [README.md:21-27]()

## Dependencies

email2phonenumber relies on several Python libraries to function properly. These dependencies handle HTTP requests, HTML parsing, and other utilities required by the tool.

### Core Dependencies

| Dependency | Purpose |
|------------|---------|
| beautifulsoup4 | HTML parsing and data extraction from websites |
| requests | Making HTTP requests to target services |
| urllib3 | HTTP client used by requests library |
| bs4 | Beautiful Soup package that contains parsers |
| certifi | Provides Mozilla's CA Bundle for SSL certificate validation |
| chardet | Character encoding detection |
| idna | International Domain Name handling |
| soupsieve | CSS selector engine for beautifulsoup4 |

```mermaid
graph TD
    A["email2phonenumber.py"] --> B["Primary Dependencies"]
    B --> C["requests"]
    B --> D["beautifulsoup4"]
    
    C --> E["Secondary Dependencies"]
    E --> F["urllib3"]
    E --> G["certifi"]
    E --> H["chardet"]
    E --> I["idna"]
    
    D --> J["Secondary Dependencies"]
    J --> K["bs4"]
    J --> L["soupsieve"]
    
    C -.-> M["Used for making HTTP requests<br/>to services like eBay, LastPass, etc."]
    D -.-> N["Used for parsing HTML responses<br/>and extracting phone number data"]
```

Sources: [requirements.txt:1-8]()

## Installation Process

Installing email2phonenumber involves cloning the repository and installing its dependencies. The process is straightforward and requires minimal configuration.

### Step 1: Clone the Repository

First, clone the GitHub repository to your local machine:

```bash
git clone https://github.com/martinvigo/email2phonenumber.git
cd email2phonenumber
```

### Step 2: Install Dependencies

The dependencies can be installed using pip, Python's package manager:

```bash
pip3 install -r requirements.txt
```

Alternatively, you can install just the primary dependencies directly:

```bash
pip3 install beautifulsoup4 requests
```

```mermaid
flowchart TD
    A["Start Installation"] --> B["Clone Repository<br/>git clone https://github.com/martinvigo/email2phonenumber.git"]
    B --> C["Navigate to Directory<br/>cd email2phonenumber"]
    C --> D["Install Dependencies<br/>pip3 install -r requirements.txt"]
    D --> E["Verify Installation<br/>python3 email2phonenumber.py -h"]
    E --> F["Installation Complete"]
    
    G["Common Issues"] -.-> H["Missing Python 3.x"]
    G -.-> I["Network connectivity problems"]
    G -.-> J["Permission issues with pip"]
    
    H -.-> K["Install Python 3.x from python.org"]
    I -.-> L["Check internet connection"]
    J -.-> M["Use sudo or virtual environment"]
```

Sources: [README.md:20-27]()

## Environment Setup for Specific Features

Depending on which features of email2phonenumber you plan to use, you may need additional setup:

### Proxy Setup for Bruteforce Mode

When using the bruteforce function, a list of proxies is highly recommended to avoid rate limiting and IP blocks from target services. Create a text file with one proxy per line in the format:

```
http://proxy_ip:port
http://username:password@proxy_ip:port
```

This file path is then provided to the tool using the `-p` option.

### Output Directory for Generate Mode

When using the generate function to create a dictionary of possible phone numbers, ensure you have write permissions to the directory specified with the `-o` option.

```mermaid
graph TD
    subgraph "Module-Specific Requirements"
        A["Scrape Function"] --> D["Basic installation<br/>is sufficient"]
        
        B["Generate Function"] --> E["Requires write access<br/>to output directory"]
        E --> F["Used with -o parameter"]
        
        C["Bruteforce Function"] --> G["Benefits from proxy list"]
        G --> H["Text file with proxies<br/>Used with -p parameter"]
    end
```

Sources: [README.md:35-42]()

## Installation Verification

After installation, you can verify that the tool is properly installed by displaying the help message:

```bash
python3 email2phonenumber.py -h
```

This should display the available commands and options. If you see this output, your installation is successful.

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| ModuleNotFoundError | Run `pip3 install -r requirements.txt` again or install the missing module manually |
| Permission denied when installing packages | Use `sudo pip3 install` or set up a virtual environment |
| SSL Certificate errors | Update your certifi package with `pip3 install --upgrade certifi` |
| Proxy connection errors | Verify your proxy list format and connectivity to the proxies |

### Installing in a Virtual Environment

For isolated installation, you can use a Python virtual environment:

```bash
python3 -m venv email2phone_env
source email2phone_env/bin/activate  # On Windows: email2phone_env\Scripts\activate
pip install -r requirements.txt
```

This creates a self-contained environment that won't affect your system-wide Python installation.

Sources: [README.md:20-42](), [requirements.txt:1-8]()

---

# Page: System Architecture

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

# Page: Core Functionality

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

# Page: Scrape Function

# Scrape Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



## Purpose and Overview

The Scrape Function is one of the three core components of the email2phonenumber OSINT tool. Its purpose is to extract partial phone number digits from online services by initiating password reset processes using a target's email address. This function leverages the tendency of some websites to reveal masked portions of a user's registered phone number during account recovery flows.

For information about generating possible phone numbers based on partial information, see [Generate Function](#4.2). For information about validating potential phone numbers, see [Bruteforce Function](#4.3).

## Scrape Function Architecture

The Scrape Function is implemented through a main controller function that delegates to service-specific scraper modules. Each scraper is designed to interact with a particular website's password reset flow and extract any phone number digits revealed in the response.

### Flow Diagram

```mermaid
flowchart TD
    A["start_scrapping()"] --> B{"quiet_mode?"}
    B -->|Yes| C1["scrape_paypal()"]
    B -->|No| D["Full Scrape"]
    D --> D1["scrape_ebay()"]
    D --> D2["scrape_last_pass()"]
    D --> D3["scrape_paypal()"]
    
    C1 --> E["Extract Digits"]
    D1 --> E
    D2 --> E
    D3 --> E
    
    E --> F["Log Results"]
    
    subgraph "Extraction Process"
        G1["Initialize Session"] --> G2["Send Password Reset Request"]
        G2 --> G3["Parse Response"]
        G3 --> G4["Extract Phone Digits"]
    end
```

Sources: [email2phonenumber.py:527-540]()

## Supported Services

The Scrape Function currently supports the following online services:

| Service  | Extraction Capability | Information Revealed |
|----------|----------------------|---------------------|
| LastPass | Partial | Last 2 digits, Phone length, Country |
| eBay     | Partial | First digit, Last 2 digits |
| PayPal   | Partial | First digit, Last digits, Phone length |

Sources: [email2phonenumber.py:543-822](), [README.md:8-10]()

### Service Interaction Diagram

```mermaid
sequenceDiagram
    participant User
    participant Tool as "email2phonenumber"
    participant Proxy as "Proxy Handler"
    participant LastPass
    participant eBay
    participant PayPal
    
    User->>Tool: "Provide Email Address"
    
    alt Full Scrape Mode
        Tool->>Proxy: "Set Random User Agent & Proxy"
        Proxy->>eBay: "Submit Password Reset Request"
        eBay-->>Tool: "Return Response (may include phone digits)"
        Tool->>Tool: "Extract First & Last Digits"
        
        Tool->>Proxy: "Set Random User Agent & Proxy"
        Proxy->>LastPass: "Submit Password Reset Request"
        LastPass-->>Tool: "Return Response (may include phone digits)"
        Tool->>Tool: "Extract Last 2 Digits & Length"
        
        Tool->>Proxy: "Set Random User Agent & Proxy"
        Proxy->>PayPal: "Submit Password Reset Request"
        PayPal-->>Tool: "Return Response (may include phone digits)"
        Tool->>Tool: "Extract First & Last Digits"
    else Quiet Mode
        Tool->>Proxy: "Set Random User Agent & Proxy"
        Proxy->>PayPal: "Submit Password Reset Request"
        PayPal-->>Tool: "Return Response (may include phone digits)"
        Tool->>Tool: "Extract First & Last Digits"
    end
    
    Tool-->>User: "Display Extracted Phone Digits"
```

Sources: [email2phonenumber.py:527-540]()

## Implementation Details

### Main Scraping Controller

The primary entry point for the Scrape Function is the `start_scrapping()` function. This controller determines which service-specific scrapers to execute based on the quiet mode setting:

- In quiet mode, only services that don't alert the target are used (currently only PayPal)
- In normal mode, all available scrapers are executed

Sources: [email2phonenumber.py:527-540]()

### Service-Specific Scrapers

#### eBay Scraper

The eBay scraper (`scrape_ebay()`) leverages eBay's password reset flow to extract:
- First digit of the phone number
- Last 2 digits of the phone number

The scraper simulates the password reset request process:
1. Fetches the password reset page to obtain necessary tokens
2. Submits the target email to initiate password recovery
3. Parses the response for the masked phone number pattern

Sources: [email2phonenumber.py:613-691]()

#### LastPass Scraper

The LastPass scraper (`scrape_last_pass()`) extracts:
- Last 2 digits of the phone number
- Total length of the phone number
- Whether the number is a US number or international

The scraper follows these steps:
1. Fetches the recovery page to obtain CSRF token
2. Submits the target email for password recovery
3. Parses the response for masked phone information

Sources: [email2phonenumber.py:543-610]()

#### PayPal Scraper

The PayPal scraper (`scrape_paypal()`) is the most complex and can extract:
- First digit of the phone number
- Last digits of the phone number
- Total length of the phone number

The scraper performs a multi-step interaction:
1. Fetches the password recovery page to obtain CSRF token
2. Submits the target email
3. Handles CAPTCHA validation (bypassing)
4. Follows redirects to obtain the client instance ID
5. Parses the final response for phone number information

Sources: [email2phonenumber.py:694-822]()

## Anti-Detection Mechanisms

The Scrape Function implements several techniques to avoid detection and blocking:

```mermaid
flowchart LR
    A["Scrape Request"] --> B["Anti-Detection Mechanisms"]
    
    B --> C["User Agent Rotation"]
    B --> D["Proxy Support"]
    B --> E["Session Management"]
    
    C --> F["Random Selection from Agent Pool"]
    D --> G["Random Proxy Selection"]
    E --> H["Cookie Handling"]
    
    F --> I["HTTP Request"]
    G --> I
    H --> I
    
    I --> J["Service Response"]
```

### User Agent Rotation

The tool randomly selects from a pool of common user agents for each request to appear as different browsers and prevent pattern detection.

Sources: [email2phonenumber.py:27-37](), [email2phonenumber.py:422-423](), [email2phonenumber.py:552-553](), [email2phonenumber.py:622-623](), [email2phonenumber.py:703-704]()

### Proxy Support

The tool supports using a list of HTTP proxies to distribute requests across different IP addresses, helping to avoid rate limiting and IP-based blocking.

Sources: [email2phonenumber.py:39-40](), [email2phonenumber.py:952-966]()

### Session Management

Each service interaction maintains its own session to properly handle cookies and state, which is necessary for multi-step processes like password recovery.

Sources: [email2phonenumber.py:425](), [email2phonenumber.py:554](), [email2phonenumber.py:623](), [email2phonenumber.py:705]()

## Usage Example

The Scrape Function is invoked via the command-line interface:

```
python3 email2phonenumber.py scrape -e target@email.com
```

Optional parameters:
- `-p PROXYLIST`: Path to a file containing a list of HTTPS proxies
- `-q`: Quiet mode (only uses services that don't alert the target)

Source: [README.md:30-33]()

## Output Format

The Scrape Function outputs discovered phone number information to the console using colored text (when supported):

- Green: Successfully extracted information
- Yellow: Warnings or information about services that didn't return useful data
- Red: Errors

Example output includes:
- First digit discoveries: "Ebay reports that the first digit is: 5"
- Last digit discoveries: "Lastpass reports that the last 2 digits are: 42"
- Phone length information: "Paypal reports that the length of the phone number is 10 digits"

## Limitations

### Service Protections

Many originally supported services have implemented protections against this type of information leakage:
- CAPTCHA systems
- Email verification requirements before displaying recovery options
- Reduced information disclosure in recovery flows

Source: [README.md:8-10]()

### Detection Countermeasures

Despite anti-detection mechanisms, aggressive scraping may trigger:
- Rate limiting
- CAPTCHA challenges
- Temporary IP blocks

## Integration with Other Components

The Scrape Function is designed to work as the first step in the email2phonenumber workflow:

```mermaid
flowchart TD
    A["User Input: Email Address"] --> B["Scrape Function"]
    B --> C["Partial Phone Number Information"]
    C --> D["Generate Function"]
    D --> E["Dictionary of Possible Complete Numbers"]
    E --> F["Bruteforce Function"]
    F --> G["Verified Phone Number"]
```

The partial phone number information discovered by the Scrape Function can be used to create a more targeted mask for the Generate Function, significantly reducing the search space for the Bruteforce Function.

Sources: [README.md:14-18]()

## Conclusion

The Scrape Function provides the initial reconnaissance capability of the email2phonenumber tool. By leveraging password reset functionality on various websites, it can extract partial phone number information associated with an email address. This information serves as the foundation for the subsequent Generate and Bruteforce functions, enabling a complete OSINT workflow for phone number discovery.

---

# Page: Generate Function

# Generate Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



The Generate Function is a core component of the email2phonenumber OSINT tool responsible for creating valid phone number dictionaries based on a provided mask. This function leverages the North American Numbering Plan Administration (NANPA) database to ensure only valid phone numbers are generated, significantly reducing the search space when combined with the Bruteforce function. For information about extracting partial phone numbers from online services, see [Scrape Function](#4.1).

## Purpose

This function solves a key problem in phone number discovery: given partial information about a phone number (such as a few known digits), it generates all possible valid phone numbers matching that pattern. Rather than brute-forcing all possible digit combinations, it uses telecommunications regulatory data to only generate phone numbers that are actually allocated and in use.

## Command Line Usage

The Generate function is invoked via the command line with the following syntax:

```
python3 email2phonenumber.py generate -m MASK [-o FILE] [-q] [-p PROXYLIST]
```

| Parameter | Description | Required | Example |
|-----------|-------------|----------|---------|
| `-m MASK` | A masked 10-digit US phone number with 'X' for unknown digits | Yes | `555XXX1234` |
| `-o FILE` | Output file path for the generated phone numbers | No | `/tmp/dict.txt` |
| `-q` | Use services that don't alert the target | No | - |
| `-p PROXYLIST` | File containing HTTPS proxies | No | `/tmp/proxies.txt` |

Sources: [email2phonenumber.py:981-990]()

## Phone Number Structure

To understand how the Generate function works, it's important to know the structure of North American phone numbers:

```mermaid
graph LR
    A["10-digit Phone Number"] --> B["Area Code (3 digits)"]
    A --> C["Exchange (3 digits)"]
    A --> D["Block Number (1 digit)"]
    A --> E["Subscriber Number (3 digits)"]
```

Example: In the number `555-123-4567`:
- `555` is the area code
- `123` is the exchange
- `4` is the block number
- `567` is the subscriber number

Sources: [email2phonenumber.py:826-889]()

## Generation Workflow

The Generate function follows this workflow to create a dictionary of valid phone numbers:

```mermaid
flowchart TD
    A["Input: Phone Number Mask (e.g., 555XXX1234)"] --> B["Download/Update NANPA Data"]
    B --> C["Parse NANPA Data for Valid Area Code-Exchange Combinations"]
    C --> D["Query National Pooling Database for Valid Block Numbers"]
    D --> E["Generate All Valid Combinations for Unknown Digits"]
    E --> F{Output Selection}
    F -->|Console Output| G["Display Generated Numbers"]
    F -->|File Output| H["Write Numbers to Dictionary File"]
```

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:1022-1038]()

## Implementation Details

### NANPA Data Processing

The function handles NANPA data in these steps:

1. Checks if NANPA data file exists locally and is recent (within 24 hours)
2. Downloads and extracts the data if needed from nationalnanpa.com
3. Parses the data to find entries matching the provided mask's area code and exchange
4. Uses regular expressions to extract only assigned (active) number blocks

```mermaid
flowchart TD
    A["get_possible_phone_numbers()"] --> B["Check Local NANPA Data"]
    B -->|Missing or Outdated| C["Download from nationalnanpa.com"]
    B -->|Available and Recent| D["Use Local Data"]
    C --> E["Extract with zipfile"]
    D --> E
    E --> F["Parse with Regular Expressions"]
    F --> G["Filter for Assigned Area Codes and Exchanges"]
```

Sources: [email2phonenumber.py:834-849](), [email2phonenumber.py:850-857]()

### National Pooling Integration

To further validate generated numbers, the function interacts with the National Pooling database:

1. For each area code-exchange combination, it queries the National Pooling database
2. It caches valid block numbers to avoid repeated queries
3. It uses this data to only generate numbers with valid block digits

```mermaid
flowchart TD
    A["cache_valid_block_numbers()"] --> B["Query National Pooling Database"]
    B --> C["Parse Response with BeautifulSoup"]
    C --> D["Extract Valid Block Numbers"]
    D --> E["Store in poolingCache Dictionary"]
    E --> F["Use in Number Generation"]
```

Sources: [email2phonenumber.py:891-949]()

### Code Structure

The Generate function primarily relies on two key methods:

| Method | Purpose | Location |
|--------|---------|----------|
| `get_possible_phone_numbers()` | Main function that accepts a masked phone number and returns all possible valid numbers | [email2phonenumber.py:826-889]() |
| `cache_valid_block_numbers()` | Helper function that queries the National Pooling database and caches results | [email2phonenumber.py:891-949]() |

## Data Structures

### Masked Phone Number Format

The mask format is a 10-digit string where known digits are represented by their actual values and unknown digits are represented by 'X':

Example: `555XXX1234` indicates:
- Area code is `555`
- Exchange has unknown digits (`XXX`)
- Subscriber number is `1234`

### poolingCache Dictionary

The function maintains a nested dictionary structure to cache valid block numbers:

```
{
  "areaCode1": {
    "exchange1": {
      "blockNumbers": ["0", "1", "3", "9"]
    },
    "exchange2": {
      "blockNumbers": ["2", "4", "5", "8"]
    }
  },
  "areaCode2": {
    ...
  }
}
```

This cache significantly improves performance when generating large numbers of combinations.

Sources: [email2phonenumber.py:42](), [email2phonenumber.py:891-949]()

## Example Usage

Generating phone numbers with the area code 555, last four digits 1234, and unknown exchange digits:

```
python3 email2phonenumber.py generate -m 555XXX1234 -o /tmp/dic.txt
```

This command creates a dictionary file containing all valid phone numbers matching the pattern, which can then be used with the Bruteforce function to find the actual phone number associated with a target email.

## Integration with Other Components

The Generate function serves as a bridge between the Scrape and Bruteforce functions in the overall workflow:

```mermaid
flowchart LR
    A["Scrape Function"] -->|"Extracts Partial Phone Digits"| B["Generate Function"]
    B -->|"Creates Dictionary of Valid Numbers"| C["Bruteforce Function"]
    C -->|"Correlates Numbers with Target Email"| D["Discovered Phone Number"]
```

Data typically flows from Scrape to Generate to Bruteforce, though each function can also be used independently.

Sources: [README.md:13-18](), [email2phonenumber.py:1019-1075]()

## Performance Considerations

The number of possible combinations grows exponentially with each unknown digit:
- 1 unknown digit: up to 10 combinations
- 2 unknown digits: up to 100 combinations
- 3 unknown digits: up to 1,000 combinations
- 6 unknown digits: up to 1,000,000 combinations

The NANPA and National Pooling database queries significantly reduce these numbers by filtering out invalid combinations, but extremely broad masks can still generate large dictionaries.

Sources: [email2phonenumber.py:885-887]()

## Limitations

- Currently only supports US phone numbers following the North American Numbering Plan
- Requires internet access to download NANPA data and query the National Pooling database
- Performance degrades with large numbers of unknown digits
- Not all valid number blocks in the NANPA database may be in service

For handling non-US phone numbers or other advanced use cases, custom modifications to the code would be necessary.

---

# Page: Bruteforce Function

# Bruteforce Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



## Purpose and Overview

The Bruteforce function is the third core component of the email2phonenumber OSINT tool. Its primary purpose is to verify which phone number from a list of candidates is associated with a target email address. It achieves this by attempting password resets on various online services and analyzing the masked email addresses returned in the responses. This function is typically used after the [Scrape Function](#4.1) and [Generate Function](#4.2) have been employed to obtain potential phone numbers.

The Bruteforce function implements an automated technique that exploits how password reset mechanisms on websites reveal masked email addresses when a valid phone number is entered. By comparing these masked emails against the target email, the tool can determine which phone number is associated with the target account.

Sources: [email2phonenumber.py:45-58](), [README.md:18]()

## How the Bruteforce Function Works

### High-Level Process

```mermaid
flowchart TD
    A["start_brute_force()"] --> B{"quiet_mode?"}
    B -->|Yes| C["get_masked_email_twitter()"]
    B -->|No| D["get_masked_email_amazon()"]
    D --> C
    C --> E["Report Matches"]
    
    F["Input: Phone Numbers List"] --> A
    G["Input: Target Email"] --> A
    H["Input: Proxy List (Optional)"] --> A
```

Sources: [email2phonenumber.py:45-58]()

The bruteforce operation follows these steps:

1. **Input Collection**: The function takes a list of potential phone numbers (either from a mask pattern or dictionary file), the target email address, and optional proxy settings.

2. **Service Selection**: Based on the quiet mode parameter, it decides which online services to target:
   - In quiet mode, only Twitter is used (less likely to alert the target)
   - In normal mode, both Amazon and Twitter are used

3. **Password Reset Attempts**: For each phone number in the list, the function:
   - Initiates a password reset request on the target service
   - Retrieves the masked email shown in the response
   - Compares the masked email with the target email

4. **Match Reporting**: When the masked email matches the target email pattern, the corresponding phone number is reported as a potential match.

Sources: [email2phonenumber.py:45-58](), [email2phonenumber.py:1040-1072]()

### Service-Specific Implementation

#### Amazon Password Reset Process

```mermaid
flowchart TD
    A["start_brute_force()"] --> B["get_masked_email_amazon()"]
    B --> C["Initialize Session"]
    C --> D["Get CSRF Token"]
    D --> E["Submit Phone Number"]
    E --> F["Handle Response"]
    
    F --> G{"Response Type?"}
    G -->|"Captcha"| H["Skip Number"]
    G -->|"Not Registered"| I["Skip Number"]
    G -->|"Max Attempts"| J["Skip Number"]
    G -->|"Multiple Options"| K["Process Options"]
    G -->|"Code Sent"| L["Extract Masked Email"]
    
    K --> L
    L --> M{"Compare with Target"}
    M -->|"Match"| N["Report Match"]
    M -->|"No Match"| O["Continue to Next"]
```

Sources: [email2phonenumber.py:61-403]()

The Amazon implementation:
1. Creates a session with the Amazon password reset page
2. Obtains necessary tokens and parameters
3. Submits the phone number as a recovery option
4. Processes the response, which can be:
   - An error (captcha, max attempts, etc.)
   - "Phone not registered" message
   - A masked email address for verification

When a masked email appears, it's compared with the target email by checking:
- Email length matches
- First character matches
- Domain part matches

If these conditions are met, the phone number is reported as a potential match.

Sources: [email2phonenumber.py:61-403]()

#### Twitter Password Reset Process

```mermaid
flowchart TD
    A["start_brute_force()"] --> B["get_masked_email_twitter()"]
    B --> C["Initialize Session"]
    C --> D["Get authenticity_token"]
    D --> E["Submit Phone Number"]
    E --> F["Handle Response"]
    
    F --> G{"Response Type?"}
    G -->|"Max Attempts"| H["Skip Number"]
    G -->|"No Email Display"| I["Skip Number"]
    G -->|"Email Displayed"| J["Extract Masked Email"]
    
    J --> K{"Compare with Target"}
    K -->|"Match"| L["Report Match"]
    K -->|"No Match"| M["Continue to Next"]
```

Sources: [email2phonenumber.py:406-524]()

The Twitter implementation:
1. Accesses Twitter's password reset page
2. Extracts the authenticity token
3. Submits the phone number for password recovery
4. Analyzes the response for a masked email
5. Compares this email with the target email

Twitter's comparison is more stringent, checking:
- Email length matches
- First two characters match
- First character after @ matches

Sources: [email2phonenumber.py:406-524]()

## Anti-Detection Mechanisms

The bruteforce function implements several techniques to avoid detection and rate limiting:

### Proxy Rotation

```mermaid
flowchart LR
    A["Phone Numbers List"] --> B["Bruteforce Loop"]
    C["Proxy List"] --> D["set_proxy_list()"]
    D --> E["proxyList Global Variable"]
    E --> F["random.choice(proxyList)"]
    F --> G["Request with Proxy"]
    B --> G
    G --> H["Next Phone Number"]
    H --> B
```

Sources: [email2phonenumber.py:953-966](), [email2phonenumber.py:423](), [email2phonenumber.py:77]()

For each request, the system:
1. Randomly selects a proxy from the provided list
2. Uses this proxy for the HTTP request
3. Rotates to a different proxy for the next attempt

This technique helps avoid IP-based rate limiting and blocking.

### User Agent Rotation

The bruteforce function also rotates User-Agent headers to mimic different browsers:

```mermaid
flowchart TD
    A["userAgents List"] --> B["random.choice(userAgents)"]
    B --> C["HTTP Request with User-Agent"]
    C --> D["Next Request"]
    D --> B
```

Sources: [email2phonenumber.py:27-37](), [email2phonenumber.py:422](), [email2phonenumber.py:76]()

## Command-Line Usage

The bruteforce function is invoked through the command line with various parameters:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `-e EMAIL` | Target's email address | Yes |
| `-m MASK` | Masked phone number pattern (e.g., 555XXX1234) | Either `-m` or `-d` required |
| `-d DICTIONARY` | File with list of phone numbers to try | Either `-m` or `-d` required |
| `-p PROXYLIST` | File with HTTPS proxies list | No |
| `-q` | Quiet mode (only use services that don't alert the victim) | No |
| `-v` | Verbose output (shows detailed progress) | No |

Example usage:
```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com -p /tmp/proxies.txt -q
```

Sources: [email2phonenumber.py:992-1005](), [README.md:39-42]()

## Implementation Process

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Parser"
    participant BF as "start_brute_force()"
    participant Amazon as "get_masked_email_amazon()"
    participant Twitter as "get_masked_email_twitter()"
    participant Services as "External Services"
    
    User->>CLI: bruteforce command with params
    CLI->>CLI: Validate arguments
    
    alt mask provided
        CLI->>CLI: Generate possible numbers
    else dictionary provided
        CLI->>CLI: Load numbers from file
    end
    
    alt proxies provided
        CLI->>CLI: Load and set proxies
    end
    
    CLI->>BF: start_brute_force(numbers, email, quiet, verbose)
    
    alt quiet mode = false
        BF->>Amazon: get_masked_email_amazon(numbers, email, verbose)
        Amazon->>Services: Send password reset requests
        Services->>Amazon: Return masked emails
        Amazon->>BF: Report matches
    end
    
    BF->>Twitter: get_masked_email_twitter(numbers, email, verbose)
    Twitter->>Services: Send password reset requests
    Services->>Twitter: Return masked emails
    Twitter->>BF: Report matches
    
    BF->>User: Display results
```

Sources: [email2phonenumber.py:1040-1072](), [email2phonenumber.py:45-58]()

## Error Handling and Verbose Mode

The bruteforce function implements robust error handling for various scenarios:

| Error Scenario | Handling Approach |
|----------------|-------------------|
| Captcha detected | Skip the current number, continue to next |
| Maximum attempts reached | Log warning, skip to next number |
| Number not registered | Skip to next number |
| Server error (500) | Log warning, skip to next number |
| Unknown response | Log error, exit with details (in verbose mode) |

Verbose mode (`-v` flag) provides detailed logging about:
- Which numbers are being tried
- Why numbers are being skipped
- Non-matching masked emails
- Service-specific errors

Sources: [email2phonenumber.py:317-400](), [email2phonenumber.py:447-450](), [email2phonenumber.py:476-478]()

## Limitations and Considerations

1. **Service Protections**: As noted in the README, many online services have implemented protections against this type of information leakage, including:
   - Requiring email verification before phone recovery
   - Adding captchas
   - Rate limiting
   - Not revealing masked emails

2. **Proxy Requirements**: For effective bruteforcing, a substantial list of working proxies is often necessary to avoid rate limiting and IP blocks.

3. **Success Rate**: The method's success depends on:
   - The service's implementation of password reset
   - Whether the target has associated their phone number with their account
   - How well the target's phone number is masked in responses

Sources: [README.md:8-10]()

## Integration with Other Functions

```mermaid
flowchart LR
    A["Scrape Function"] -->|"Partial Phone Number"| B["Generate Function"]
    B -->|"Possible Phone Numbers List"| C["Bruteforce Function"]
    C -->|"Verified Phone Number"| D["Final Result"]
    
    E["Target Email"] --> A
    E --> C
    F["Proxy List"] --> A
    F --> C
```

The Bruteforce function works best when used as part of the complete email2phonenumber workflow:

1. **[Scrape Function](#4.1)**: Obtains partial phone number digits from various online services
2. **[Generate Function](#4.2)**: Creates a list of valid phone numbers based on the partial information
3. **Bruteforce Function**: Verifies which phone number is actually associated with the target email

Sources: [README.md:14-18](), [email2phonenumber.py:1040-1072]()

## Conclusion

The Bruteforce function represents the final verification step in the email2phonenumber tool's workflow. By systematically testing candidate phone numbers against online services and analyzing the masked email responses, it can determine which phone number is associated with a target email address. 

While the effectiveness of this approach has been reduced by security improvements in many online services, it remains a powerful demonstration of how password reset mechanisms can potentially leak sensitive information when not properly implemented.

---

# Page: Command-line Interface

# Command-line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



This document details the command-line interface (CLI) of the email2phonenumber tool, an OSINT utility designed to find phone numbers associated with email addresses. The CLI provides three main commands that correspond to the tool's core functionality. For information about the tool's core functionality and system architecture, see [Core Functionality](#4) and [System Architecture](#3).

## Interface Overview

The email2phonenumber tool uses Python's `argparse` module to implement a command-line interface with three main subcommands: `scrape`, `generate`, and `bruteforce`. Each of these corresponds to one of the tool's primary functions.

### Command Structure

```mermaid
graph TD
    A["email2phonenumber.py"] --> B["Main Parser"]
    B --> C["scrape command"]
    B --> D["generate command"]
    B --> E["bruteforce command"]
    
    C --> C1["-e EMAIL (required)"]
    C --> C2["-p PROXYLIST (optional)"]
    C --> C3["-q quiet mode (optional)"]
    
    D --> D1["-m MASK (required)"]
    D --> D2["-o FILE (optional)"]
    D --> D3["-q quiet mode (optional)"]
    D --> D4["-p PROXYLIST (optional)"]
    
    E --> E1["-e EMAIL (required)"]
    E --> E2["-m MASK (optional*)"]
    E --> E3["-d DICTIONARY (optional*)"]
    E --> E4["-p PROXYLIST (optional)"]
    E --> E5["-q quiet mode (optional)"]
    E --> E6["-v verbose mode (optional)"]
```

*Note: For the bruteforce command, either -m or -d must be provided, but not both.*

Sources: [email2phonenumber.py:969-1005]()

## Command-line Arguments

### Main Parser

The main parser sets up the overall program and its subcommands. The parser description identifies the tool as "An OSINT tool to find phone numbers associated to email addresses".

### Scrape Command

The `scrape` command extracts partial phone number information from various online services by initiating password reset procedures with the target email address.

| Argument | Required | Description |
|----------|----------|-------------|
| `-e EMAIL` | Yes | Target's email address to search for |
| `-p PROXYLIST` | No | File with list of HTTPS proxies (format: https://127.0.0.1:8080) |
| `-q` | No | Quiet mode - use only services that don't alert the victim |

Sources: [email2phonenumber.py:972-979]()

### Generate Command

The `generate` command creates a list of valid phone numbers based on NANPA's (North American Numbering Plan Administration) public records and a phone number mask.

| Argument | Required | Description |
|----------|----------|-------------|
| `-m MASK` | Yes | Masked 10-digit US phone number (e.g., 555XXX1234) |
| `-o FILE` | No | Output file for the generated phone numbers |
| `-q` | No | Quiet mode - use services that don't alert the victim |
| `-p PROXYLIST` | No | File with list of HTTPS proxies |

Sources: [email2phonenumber.py:981-990]()

### Bruteforce Command

The `bruteforce` command attempts to find the target's phone number by trying potential numbers against online services that reveal partial email information during password reset.

| Argument | Required | Description |
|----------|----------|-------------|
| `-e EMAIL` | Yes | Target's email address |
| `-m MASK` | No* | Masked 10-digit US phone number |
| `-d DICTIONARY` | No* | File with list of phone numbers to try |
| `-p PROXYLIST` | No | File with list of HTTPS proxies |
| `-q` | No | Quiet mode - use services that don't alert the victim |
| `-v` | No | Verbose output mode |

\* One of `-m` or `-d` must be provided, but not both.

Sources: [email2phonenumber.py:992-1005]()

## Command Processing Flow

The following diagram illustrates how the CLI processes commands and their arguments.

```mermaid
flowchart TD
    A["User Input"] --> B["argparse.ArgumentParser"]
    B --> C["Parse Arguments"]
    C --> D{"Which Command?"}
    
    D -->|"scrape"| E["Validate Arguments"]
    E --> F["Set Proxy List (if provided)"]
    F --> G["start_scrapping()"]
    G --> G1["scrape_ebay() (unless quiet)"]
    G --> G2["scrape_last_pass() (unless quiet)"]
    G --> G3["scrape_paypal()"]
    
    D -->|"generate"| H["Validate Mask Format"]
    H --> I["Set Proxy List (if provided)"]
    I --> J["get_possible_phone_numbers()"]
    J --> K{"Output to File?"}
    K -->|"Yes"| L["Write to File"]
    K -->|"No"| M["Print Numbers"]
    
    D -->|"bruteforce"| N["Validate Email/Mask Format"]
    N --> O{"Mask or Dictionary?"}
    O -->|"Mask"| P["get_possible_phone_numbers()"]
    O -->|"Dictionary"| Q["Read Numbers from File"]
    P --> R["Set Proxy List (if provided)"]
    Q --> R
    R --> S["start_brute_force()"]
    S --> S1["get_masked_email_amazon() (unless quiet)"]
    S --> S2["get_masked_email_twitter()"]
```

Sources: [email2phonenumber.py:1016-1075]()

## Argument Validation

The email2phonenumber CLI implements several validation checks:

1. **Email validation** - Ensures the email format is valid using regex
2. **Mask validation** - Verifies the mask is a 10-digit US phone number format
3. **File existence** - Confirms that specified files exist
4. **Command validation** - Checks that a valid command is provided
5. **Mutual exclusivity** - Ensures that for bruteforce, either mask or dictionary is provided, but not both

Sources: [email2phonenumber.py:1021-1069]()

## Usage Examples

### Scrape Command

Scrape online services to find phone number digits associated with an email:

```
python3 email2phonenumber.py scrape -e target@email.com
```

Use quiet mode with a proxy list to avoid alerting the target:

```
python3 email2phonenumber.py scrape -e target@email.com -p /tmp/proxies.txt -q
```

### Generate Command

Generate possible phone numbers based on a partial mask:

```
python3 email2phonenumber.py generate -m 555XXX1234
```

Generate numbers and save them to a dictionary file:

```
python3 email2phonenumber.py generate -m 555XXX1234 -o /tmp/dic.txt
```

### Bruteforce Command

Bruteforce using a phone number mask:

```
python3 email2phonenumber.py bruteforce -e target@email.com -m 555XXX1234
```

Bruteforce with a dictionary file, proxy list, in quiet mode:

```
python3 email2phonenumber.py bruteforce -e target@email.com -d /tmp/dic.txt -p /tmp/proxies.txt -q
```

Enable verbose output for detailed information:

```
python3 email2phonenumber.py bruteforce -e target@email.com -m 555XXX1234 -v
```

Sources: [README.md:30-42]()

## Implementation Details

The CLI implementation connects user input to the core functions of the tool. The mapping between CLI commands and core functions is shown below:

```mermaid
graph TD
    A["argparse Parser"] --> B["scrape command"]
    A --> C["generate command"]
    A --> D["bruteforce command"]
    
    B --> E["start_scrapping()"]
    E --> F["scrape_ebay()"]
    E --> G["scrape_last_pass()"]
    E --> H["scrape_paypal()"]
    
    C --> I["get_possible_phone_numbers()"]
    I --> J["cache_valid_block_numbers()"]
    
    D --> K["start_brute_force()"]
    K --> L["get_masked_email_amazon()"]
    K --> M["get_masked_email_twitter()"]
    
    N["set_proxy_list()"] --> B
    N --> C
    N --> D
```

Sources: [email2phonenumber.py:527-541](), [email2phonenumber.py:45-58](), [email2phonenumber.py:826-887](), [email2phonenumber.py:952-966]()

## Quiet Mode Behavior

The `-q` (quiet) flag modifies the behavior of each command to minimize alerting the target:

1. **Scrape**: Only uses services that don't send notifications to the target (only PayPal, skips eBay and LastPass)
2. **Bruteforce**: Only uses Twitter for verification, skips Amazon

This is important for OSINT operations where stealth is required.

Sources: [email2phonenumber.py:534-540](), [email2phonenumber.py:54-58]()

## Error Handling

The CLI implements various error messages for common issues:

- Invalid email format
- Invalid phone mask format
- Missing or invalid file paths
- Unrecognized commands
- Proxy connection errors
- Rate limiting and captcha detection

These are displayed with color-coded formatting in the terminal to highlight their importance.

Sources: [email2phonenumber.py:1042-1074]()

---

# Page: Proxy and Request Management

# Proxy and Request Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [email2phonenumber.py](email2phonenumber.py)

</details>



## Overview

This page documents the proxy and request management components of the email2phonenumber tool. These components are critical shared utilities that enable the tool to interact with external services while avoiding rate limiting and detection. The system includes mechanisms for proxy list management, user agent rotation, request handling, and caching of external data.

For information about the main functionality modules that use these components, see [Core Functionality](#4).

Sources: [email2phonenumber.py:39-42](), [email2phonenumber.py:952-966]()

## Architecture

The proxy and request management system serves as a foundation for all network interactions in the tool. It consists of four primary components:

```mermaid
flowchart TD
    A["Main Application"] --> B["Proxy Management"]
    A --> C["User Agent Rotation"]
    A --> D["Request Handling"]
    A --> E["Caching Mechanism"]

    B --> F["set_proxy_list()"]
    B --> G["Random Proxy Selection"]

    C --> H["userAgents List"]
    C --> I["random.choice()"]

    D --> J["requests.Session()"]
    D --> K["Error Handling"]

    E --> L["poolingCache Dictionary"]
    E --> M["cache_valid_block_numbers()"]
```

Sources: [email2phonenumber.py:27-42](), [email2phonenumber.py:952-966](), [email2phonenumber.py:891-949]()

## Proxy Management

### Configuration

The tool accepts a file containing a list of HTTPS proxies via the `-p` command-line argument. This is implemented consistently across all three main commands (scrape, generate, and bruteforce).

The proxy list is stored in a global variable:

```mermaid
classDiagram
    class "Global Variables" {
        proxyList = []
        verifyProxy = False
    }
```

Sources: [email2phonenumber.py:39-40](), [email2phonenumber.py:952-966]()

### Proxy Parsing and Loading

The `set_proxy_list()` function reads proxies from the specified file and formats them for use with the requests library. Each proxy is formatted as a dictionary with the protocol as the key and the address:port as the value.

```mermaid
flowchart TD
    A["set_proxy_list()"] --> B["Open proxy file"]
    B --> C["Split file by newlines"]
    C --> D["Format each proxy entry"]
    D --> E["Add to proxyList"]
    F["Command line parsing"] --> G{"Has -p flag?"}
    G -->|"Yes"| A
    G -->|"No"| H["Use direct connections"]
```

Sources: [email2phonenumber.py:952-966](), [email2phonenumber.py:1017-1019](), [email2phonenumber.py:1069-1070]()

### Proxy Usage

For each HTTP request, a proxy is randomly selected from the list (if one is provided):

```python
proxy = random.choice(proxyList) if proxyList else None
```

This randomization helps distribute requests across different IP addresses to avoid detection and rate limiting. The selected proxy is then passed to the request method:

```python
response = session.get(url, proxies=proxy, verify=verifyProxy)
```

Sources: [email2phonenumber.py:77-78](), [email2phonenumber.py:422-423](), [email2phonenumber.py:553-554]()

## User Agent Rotation

### User Agent Pool

The tool maintains a list of common browser user agent strings that are used to mimic legitimate browser traffic:

```mermaid
classDiagram
    class "userAgents" {
        Chrome
        Opera Mini
        Firefox
        Safari
        iPhone
        Internet Explorer
        Edge
        ...
    }
```

Sources: [email2phonenumber.py:27-37]()

### Random Selection

Similar to proxy selection, a user agent is randomly chosen for each request:

```python
user_agent = random.choice(userAgents)
```

This technique helps avoid detection by making each request appear to come from a different browser.

Sources: [email2phonenumber.py:76-77](), [email2phonenumber.py:422-423](), [email2phonenumber.py:552-553]()

## Request Handling

### Session Management

The tool uses the `requests.Session()` object to manage cookies and maintain state across multiple requests to the same service:

```mermaid
flowchart TD
    A["Service Function\n(e.g., scrape_last_pass)"] --> B["Create Session\nsession = requests.Session()"]
    B --> C["Initial Request\nsession.get()"]
    C --> D["Extract Tokens/Cookies"]
    D --> E["Follow-up Request\nsession.post()"]
    E --> F["Parse Response"]
```

Sessions are created for each service interaction rather than being maintained globally, which helps isolate each service's state and reduces the chance of cross-service issues.

Sources: [email2phonenumber.py:78-79](), [email2phonenumber.py:424-425](), [email2phonenumber.py:554-555]()

### Error Handling

The code implements several error handling mechanisms for HTTP responses:

1. **HTTP Status Codes**: Checks for 5xx server errors
2. **Error Messages**: Parses response text for known error patterns (e.g., "We're sorry", "maximum number of attempts")
3. **CAPTCHA Detection**: Identifies when a service has triggered CAPTCHA verification

```mermaid
flowchart TD
    A["Make HTTP Request"] --> B{"Status Code >= 500?"}
    B -->|"Yes"| C["Log Warning\nContinue to Next Number"]
    B -->|"No"| D{"Contains Error Message?"}
    D -->|"Yes"| E["Log Info\nContinue to Next Number"]
    D -->|"No"| F{"CAPTCHA Detected?"}
    F -->|"Yes"| G["Log Info\nContinue to Next Number"] 
    F -->|"No"| H["Process Response"]
```

Sources: [email2phonenumber.py:317-336](), [email2phonenumber.py:472-478]()

## Caching Mechanism

### Pooling Cache

To reduce bandwidth usage and improve performance, the tool implements a caching mechanism for data from the National Pooling website:

```mermaid
classDiagram
    class "poolingCache" {
        Dictionary of area codes
        Each area code maps to exchanges
        Each exchange maps to block numbers
    }
```

The `poolingCache` is structured as a nested dictionary:
- Top level: Area codes
- Second level: Exchanges
- Third level: Valid block numbers for that area code and exchange

Sources: [email2phonenumber.py:42](), [email2phonenumber.py:891-949]()

### Cache Population

The `cache_valid_block_numbers()` function retrieves data from the National Pooling website and populates the cache. It's called when looking up block numbers for a specific area code:

```mermaid
flowchart TD
    A["get_possible_phone_numbers()"] --> B{"Area code in poolingCache?"}
    B -->|"No"| C["cache_valid_block_numbers()"]
    C --> D["Request data from nationalpooling.com"]
    D --> E["Parse HTML response"]
    E --> F["Extract block numbers"]
    F --> G["Store in poolingCache"]
    B -->|"Yes"| H["Use cached data"]
```

Sources: [email2phonenumber.py:864-865](), [email2phonenumber.py:891-949]()

## Integration with Core Modules

The proxy and request management components are used by all three main modules of the tool (Scrape, Generate, and Bruteforce). The following diagram illustrates this integration:

```mermaid
flowchart LR
    A["Proxy & Request Management"] --> B["Scrape Module"]
    A --> C["Generate Module"]
    A --> D["Bruteforce Module"]

    subgraph "Proxy Components"
        E["set_proxy_list()"]
        F["proxyList"]
        G["verifyProxy"]
    end

    subgraph "Request Components"
        H["userAgents"]
        I["requests.Session()"]
        J["random.choice()"]
    end

    subgraph "Cache Components"
        K["poolingCache"]
        L["cache_valid_block_numbers()"]
    end

    E --> F
    H --> J
    J --> B
    J --> C
    J --> D
    F --> B
    F --> C 
    F --> D
    G --> B
    G --> C
    G --> D
    K --> C
    L --> K
```

Sources: [email2phonenumber.py:1017-1019](), [email2phonenumber.py:1027-1028](), [email2phonenumber.py:1069-1072]()

## Best Practices and Considerations

### Proxy Requirements

- Proxies must be HTTPS proxies in the format: `https://127.0.0.1:8080`
- A diverse set of proxies from different IP ranges provides better protection against detection
- Using proxies helps avoid IP bans when performing bruteforce attempts

### Performance Implications

- Each request incurs the overhead of establishing a connection through the proxy
- The random selection of proxies and user agents adds unpredictability to request timing
- The caching mechanism for National Pooling data significantly reduces the number of requests needed for the Generate function

### Security Considerations

- SSL verification is disabled by default (`verify=verifyProxy` where `verifyProxy = False`)
- This may present security risks but allows the use of proxies that use self-signed certificates
- User-provided proxy lists should be trusted sources to avoid potential security issues

Sources: [email2phonenumber.py:20](), [email2phonenumber.py:40-41](), [email2phonenumber.py:976-977](), [email2phonenumber.py:1000-1001]()

## Command-Line Interface

The proxy functionality is accessible through the `-p` flag in all three main commands:

| Command | Syntax | Description |
|---------|--------|-------------|
| scrape | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |
| generate | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |
| bruteforce | `-p PROXYLIST` | A file with a list of HTTPS proxies to use |

For more details on the command-line interface, see [Command-line Interface](#5).

Sources: [email2phonenumber.py:969-1005]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



This page provides practical examples of how to use the email2phonenumber OSINT tool. It covers command-line usage patterns for all three main functions: `scrape`, `generate`, and `bruteforce`. For information on the underlying architecture and design, see [System Architecture](#3). For details about each individual function's implementation, see [Core Functionality](#4).

## Command-Line Interface Overview

The email2phonenumber tool uses a command-line interface with three main subcommands, each with specific parameters:

```
python3 email2phonenumber.py [subcommand] [options]
```

Where `[subcommand]` is one of:
- `scrape` - Extract phone number digits from password reset forms
- `generate` - Create a dictionary of possible phone numbers from a mask
- `bruteforce` - Test phone numbers against password reset forms to find matches

Sources: [email2phonenumber.py:969-1006](), [README.md:13-18]()

## Scrape Function Examples

The scrape function attempts to extract partial phone number information from websites by initiating password reset workflows.

### Basic Usage

```
python3 email2phonenumber.py scrape -e target@email.com
```

This command will check all supported services (eBay, LastPass, PayPal) to obtain any available phone number digits associated with the email address.

### Quiet Mode

To use only services that don't send notifications to the target:

```
python3 email2phonenumber.py scrape -e target@email.com -q
```

When quiet mode is enabled, only PayPal is queried, as shown in the code:

```
if quiet_mode:
    scrape_paypal(email)
else:
    scrape_ebay(email)
    scrape_last_pass(email)
    scrape_paypal(email)
```

### Using Proxies

To use a list of proxies (to avoid rate limiting or IP blocks):

```
python3 email2phonenumber.py scrape -e target@email.com -p /path/to/proxies.txt
```

Sources: [email2phonenumber.py:527-540](), [email2phonenumber.py:974-979](), [README.md:30-32]()

## Scrape Function Output

The scrape function returns different information depending on the service:

- LastPass might return the last 2 digits, the country code information, and the total length of the phone number
- eBay might return the first digit and the last 2 digits
- PayPal might return the first digit and some of the last digits

### Example Output

```
Starting scraping online services...
Scraping Ebay...
Ebay reports that the first digit is: 5
Ebay reports that the last 2 digits are: 12
Scraping Lastpass...
Lastpass reports that the last 2 digits are: 12
Lastpass reports a US phone number
Lastpass reports that the length of the phone number (without country code) is 10 digits
Scraping Paypal...
Paypal reports that the last 2 digits are: 12
Paypal reports that the first digit is: 5
Paypal reports that the length of the phone number (without country code) is 10 digits
```

Sources: [email2phonenumber.py:543-822]()

## Generate Function Examples

The generate function creates a list of valid phone numbers based on a mask (where 'X' represents unknown digits) and NANPA (North American Numbering Plan Administration) data.

### Basic Usage

```
python3 email2phonenumber.py generate -m 555XXX1234
```

This will display all possible valid phone numbers matching the mask, showing them in the console.

### Saving Output to a File

```
python3 email2phonenumber.py generate -m 555XXX1234 -o /tmp/phonelist.txt
```

This will create a file containing all possible phone numbers matching the mask pattern.

### Using the Phone Mask Format

The phone mask should be a 10-digit string where:
- Known digits are represented by their actual value
- Unknown digits are represented by 'X'

Example masks:
- `555XXX1234` - Known area code (555), unknown exchange (XXX), known subscriber number (1234)
- `5XX1XX1234` - Partially known area code and exchange, known subscriber number
- `5551231XXX` - Known area code and exchange, partially known subscriber number

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:981-988](), [README.md:36-38]()

## Phone Number Generation Process

The diagram below illustrates how the generate function processes a phone mask to create valid phone numbers:

```mermaid
flowchart TD
    A["Input: Phone Mask (e.g. 555XXX1234)"] --> B["Download/Check NANPA Data"]
    B --> C["Parse Area Code (First 3 digits)"]
    C --> D["Parse Exchange Code (Next 3 digits)"]
    D --> E["Check National Pooling Database"]
    E --> F["Apply Phone Numbering Plan Rules"]
    F --> G["Generate All Valid Combinations"]
    G --> H["Output Phone Dictionary"]
    
    subgraph "Data Sources"
        I["NANPA allutlzd.zip File"]
        J["National Pooling Database"]
    end
    
    B -.-> I
    E -.-> J
```

Sources: [email2phonenumber.py:826-889](), [email2phonenumber.py:891-949]()

## Bruteforce Function Examples

The bruteforce function tests phone numbers against password reset forms to find a match with the target email address.

### Using with a Phone Mask

```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com
```

This command will:
1. Generate all possible phone numbers matching the mask
2. Test each number against online services (Amazon, Twitter)
3. Compare the masked email returned from the service with the target email

### Using with a Phone Number Dictionary

```
python3 email2phonenumber.py bruteforce -d /tmp/phonelist.txt -e target@email.com
```

This uses a pre-generated list of phone numbers instead of generating them from a mask.

### Quiet Mode

```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com -q
```

In quiet mode, only services that don't notify the target are used (Twitter only).

### Verbose Output

```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com -v
```

This shows detailed information about each attempt, including failed matches.

### Using Proxies

```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com -p /tmp/proxies.txt
```

This routes requests through the provided proxy list to avoid rate limiting or IP blocks.

Sources: [email2phonenumber.py:45-60](), [email2phonenumber.py:992-1005](), [README.md:39-42]()

## Bruteforce Process Diagram

```mermaid
flowchart TD
    A["Input: Email & Phone Numbers"] --> B{"Quiet Mode?"}
    B -->|Yes| C["Use Twitter Only"]
    B -->|No| D["Use Amazon & Twitter"]
    
    C --> E["For Each Phone Number"]
    D --> E
    
    E --> F["Request Password Reset"]
    F --> G["Extract Masked Email"]
    G --> H{"Compare with Target Email"}
    H -->|Match| I["Report Match Found"]
    H -->|No Match| J{"More Numbers?"}
    J -->|Yes| E
    J -->|No| K["No Match Found"]
    
    subgraph "Services Used"
        AZ["Amazon Password Reset"]
        TW["Twitter Password Reset"]
    end
    
    F -.-> AZ
    F -.-> TW
```

Sources: [email2phonenumber.py:45-60](), [email2phonenumber.py:61-404](), [email2phonenumber.py:406-524]()

## Complete Workflow Examples

### Example 1: From Partial Information to Full Phone Number

This example demonstrates a complete workflow using all three functions:

1. First, scrape for partial phone number information:
   ```
   python3 email2phonenumber.py scrape -e target@email.com
   ```

2. Based on the output (e.g., first digit 5, last two digits 12), create a mask:
   ```
   python3 email2phonenumber.py generate -m 5XXXXXXX12 -o /tmp/phonelist.txt
   ```

3. Finally, bruteforce using the generated list:
   ```
   python3 email2phonenumber.py bruteforce -d /tmp/phonelist.txt -e target@email.com
   ```

### Example 2: Quick Check with Quiet Mode

For a more discreet approach that won't alert the target:

1. Scrape only services that don't send notifications:
   ```
   python3 email2phonenumber.py scrape -e target@email.com -q
   ```

2. Generate possible numbers based on partial information:
   ```
   python3 email2phonenumber.py generate -m 5XXXXXXX12 -o /tmp/phonelist.txt
   ```

3. Bruteforce using only services that don't send notifications:
   ```
   python3 email2phonenumber.py bruteforce -d /tmp/phonelist.txt -e target@email.com -q
   ```

Sources: [email2phonenumber.py:969-1075](), [README.md:30-42]()

## End-to-End Command Flow

```mermaid
sequenceDiagram
    participant User
    participant Scrape as "Scrape Function"
    participant Generate as "Generate Function"
    participant Bruteforce as "Bruteforce Function"
    participant Services as "Online Services"
    
    User->>Scrape: scrape -e target@email.com
    Scrape->>Services: Request Password Reset
    Services-->>Scrape: Return Partial Phone Digits
    Scrape-->>User: Display Discovered Digits
    
    User->>Generate: generate -m 5XXXXXXX12 -o phonelist.txt
    Generate->>Generate: Download NANPA Data
    Generate->>Generate: Apply Phone Number Rules
    Generate-->>User: Create Phone Number Dictionary
    
    User->>Bruteforce: bruteforce -d phonelist.txt -e target@email.com
    Bruteforce->>Services: Test Each Phone Number
    Services-->>Bruteforce: Return Masked Emails
    Bruteforce->>Bruteforce: Compare with Target Email
    Bruteforce-->>User: Report Matching Phone Number
```

Sources: [email2phonenumber.py:969-1075](), [README.md:13-42]()

## Working with Proxy Lists

Many websites have anti-scraping measures that might block your IP after too many requests. To mitigate this, the tool allows using proxy lists.

### Proxy File Format

The proxy file should contain one proxy per line in the following format:
```
https://127.0.0.1:8080
https://proxy.example.com:8080
```

### How Proxies Are Used

When providing a proxy list, the tool:
1. Randomly selects a proxy for each request
2. Rotates through the list to distribute requests
3. Helps avoid IP-based rate limiting and blocking

Example usage with proxies:
```
python3 email2phonenumber.py bruteforce -m 555XXX1234 -e target@email.com -p /tmp/proxies.txt
```

Sources: [email2phonenumber.py:952-966](), [email2phonenumber.py:37-43]()

## Logging and Output Format

The tool uses color-coded output to highlight important information:
- Green text indicates successful results
- Yellow text indicates warnings or partial results
- Red text indicates errors

Example of interpreting the output:

```
Starting scraping online services...
Scraping Ebay...
Ebay reports that the first digit is: 5
Ebay reports that the last 2 digits are: 12
[...]
Using Amazon to find victim's phone number...
Possible phone number for target@email.com is: 5551231212
```

Sources: [email2phonenumber.py:15-25](), [email2phonenumber.py:61-404]()

## Common Issues and Troubleshooting

### Captchas and Rate Limiting

If you encounter captchas or rate limiting:
- Use the `-p` option to provide a proxy list
- Add more proxies to your proxy list
- Increase the delay between requests (no built-in option, requires code modification)

### Service Support Limitations

As noted in the README, many originally supported services have implemented protections against information leakage:

```
IMPORTANT: email2phonenumber is a proof-of-concept tool. The supported services (Ebay, Lastpass, Amazon and Twitter) have long added protections to protect from these type of scraping like having to receive a code over email first or simply adding captchas.
```

If you encounter consistent failures with a particular service, it may have implemented additional security measures since the tool was last updated.

Sources: [README.md:8-10](), [email2phonenumber.py:317-336](), [email2phonenumber.py:472-478]()

## Integration with Other Tools

The output from email2phonenumber's generate function can be used with other tools or scripts:

1. Generate a phone number list:
   ```
   python3 email2phonenumber.py generate -m 555XXX1234 -o /tmp/phonelist.txt
   ```

2. Use the list with custom scripts or other tools that accept number lists as input

The author also recommends checking out "Phonerator," a maintained tool that focuses on the phone number generation aspect of this research.

Sources: [README.md:10-11]()

---

# Page: Limitations and Mitigations

# Limitations and Mitigations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [email2phonenumber.py](email2phonenumber.py)

</details>



## Purpose

This page documents the current limitations of the email2phonenumber OSINT tool and the mitigation strategies implemented to address these challenges. It covers how websites have implemented protections against information leakage through password reset flows and how the tool attempts to work around these obstacles.

For information about the tool's core functionality, see [Core Functionality](#4).

## Website Protection Mechanisms

Many originally supported services have implemented protections against the type of information gathering performed by this tool, as noted in the README: "The supported services (Ebay, Lastpass, Amazon and Twitter) have long added protections to protect from these type of scraping."

### CAPTCHA Challenges

Websites now commonly implement CAPTCHA challenges during password reset flows:

- The tool includes specific detection for CAPTCHA challenges: [email2phonenumber.py:332-336]()
- When CAPTCHAs are detected, the tool logs this and continues to the next phone number
- There is no built-in CAPTCHA solving mechanism

```mermaid
flowchart TD
    A["Password Reset Request"] --> B["Website Response"]
    B --> C{"Contains CAPTCHA?"}
    C -->|"Yes"| D["Log Detection"]
    D --> E["Skip to Next Number"]
    C -->|"No"| F["Continue Processing"]
```

Sources: [email2phonenumber.py:332-336](), [README.md:8]()

### Email Verification Requirements

Many services now require verification through email before revealing any phone information:

- The README specifically mentions this limitation: "having to receive a code over email first"
- This creates a closed loop that prevents extracting phone information without email access

```mermaid
flowchart TD
    A["Password Reset Request"] --> B["Email Verification Required"]
    B --> C["Code Sent to Target Email"]
    C --> D["Tool Cannot Proceed"]
    D --> E["Method Ineffective"]
```

Sources: [README.md:8]()

### Rate Limiting

Services implement rate limiting that restricts the number of password reset attempts:

- The tool detects "maximum number of attempts" messages: [email2phonenumber.py:327-331]()
- Twitter explicitly reports when maximum attempts are reached: [email2phonenumber.py:473-477]()
- These limits typically result in temporary or permanent IP blocks

Sources: [email2phonenumber.py:327-331](), [email2phonenumber.py:473-477]()

### Response Masking

Services have changed how they mask information:

- Less revealing masking patterns (fewer visible characters)
- Changed formats that make correlation more difficult
- Some services no longer show partial digits of phone numbers

## Technical Limitations

### Service Coverage

The tool supports a limited set of services, all of which have implemented protections:

| Service  | Function                    | Protection Implemented          |
|----------|-----------------------------|---------------------------------|
| Amazon   | `get_masked_email_amazon()` | CAPTCHA challenges              |
| Twitter  | `get_masked_email_twitter()`| Rate limiting                   |
| eBay     | `scrape_ebay()`             | CAPTCHA challenges              |
| LastPass | `scrape_last_pass()`        | Email verification              |
| PayPal   | `scrape_paypal()`           | Limited information disclosure  |

```mermaid
flowchart LR
    A["email2phonenumber.py"] --> B["Service Functions"]
    
    B --> C["scrape_last_pass()"]
    B --> D["scrape_ebay()"]
    B --> E["scrape_paypal()"]
    B --> F["get_masked_email_amazon()"]
    B --> G["get_masked_email_twitter()"]
    
    C --> H["Protected with Email Verification"]
    D --> I["Protected with CAPTCHA"]
    E --> J["Limited Information Disclosure"]
    F --> K["Implemented CAPTCHA"]
    G --> L["Rate Limiting Protection"]
```

Sources: [email2phonenumber.py:543-611](), [email2phonenumber.py:613-691](), [email2phonenumber.py:694-822](), [email2phonenumber.py:61-404](), [email2phonenumber.py:406-524](), [README.md:8]()

### Geographical Limitations

The tool primarily works with US phone numbers:

- Uses North American Numbering Plan Administration (NANPA) data: [email2phonenumber.py:834-836]()
- Limited support for international number formats: [email2phonenumber.py:597-602]()
- Number generation relies on US-specific numbering rules

Sources: [email2phonenumber.py:834-836](), [email2phonenumber.py:597-602]()

### False Positives

Email pattern matching can lead to false positives:

- Uses regex patterns to match masked emails: [email2phonenumber.py:72](), [email2phonenumber.py:418]()
- Attempts to match several characteristics of the email: [email2phonenumber.py:371-374](), [email2phonenumber.py:502-507]()
- Simple pattern matching may not work for all email formats

## Mitigations Implemented in the Tool

The tool includes several strategies to address the limitations:

### Proxy Rotation

The tool supports proxy rotation to avoid IP-based blocking:

- Users can provide a list of proxies through the `-p` parameter: [email2phonenumber.py:952-966]()
- A new proxy is selected for each request: [email2phonenumber.py:76-77](), [email2phonenumber.py:423]()
- This helps bypass rate limiting and IP blocking

```mermaid
flowchart TD
    A["Request Preparation"] --> B["set_proxy_list()"]
    B --> C["Load Proxies from File"]
    
    D["Service Request"] --> E["Select Random Proxy"]
    E --> F["proxy = random.choice(proxyList)"]
    F --> G["Apply to Request"]
    G --> H["proxies=proxy"]
```

Sources: [email2phonenumber.py:952-966](), [email2phonenumber.py:76-77](), [email2phonenumber.py:423]()

### User Agent Rotation

Random User-Agent headers are used to mimic different browsers:

- A list of common user agent strings is defined: [email2phonenumber.py:27-37]()
- Random selection occurs before each request: [email2phonenumber.py:76](), [email2phonenumber.py:422]()
- This helps avoid browser fingerprinting detection

```mermaid
flowchart TD
    A["Request Preparation"] --> B["Select Random User Agent"]
    B --> C["user_agent = random.choice(userAgents)"]
    C --> D["Include in Request Headers"]
    
    E["userAgents Array"] --> B
```

Sources: [email2phonenumber.py:27-37](), [email2phonenumber.py:76](), [email2phonenumber.py:422]()

### Error Handling and Recovery

The tool handles various error scenarios:

- 500 server errors: [email2phonenumber.py:317-320]()
- Detection of unregistered numbers: [email2phonenumber.py:321-326]()
- CAPTCHA challenges: [email2phonenumber.py:332-336]()
- Rate limiting: [email2phonenumber.py:327-331]()

```mermaid
flowchart TD
    A["Send Request"] --> B{"Check Response"}
    
    B -->|"500 Error"| C["Log Warning & Continue"]
    B -->|"'We're sorry'"| D["Number Not Registered"]
    B -->|"'maximum attempts'"| E["Rate Limited"]
    B -->|"'Enter characters'"| F["CAPTCHA Detected"]
    
    C --> G["Try Next Number"]
    D --> G
    E --> G
    F --> G
```

Sources: [email2phonenumber.py:317-336]()

### Quiet Mode

A quiet mode option (`-q`) restricts the tool to use only services that don't alert the target:

- Limits which services are used: [email2phonenumber.py:535-540]()
- Only uses PayPal for scraping in quiet mode: [email2phonenumber.py:536]()
- Only uses Twitter for bruteforcing in quiet mode: [email2phonenumber.py:55]()

```mermaid
flowchart TD
    A["start_scrapping()"] --> B{"quiet_mode?"}
    
    B -->|"True"| C["scrape_paypal() Only"]
    B -->|"False"| D["Use All Services"]
    
    D --> E["scrape_ebay()"]
    D --> F["scrape_last_pass()"]
    D --> G["scrape_paypal()"]
    
    C --> G
```

Sources: [email2phonenumber.py:535-540](), [email2phonenumber.py:54-58]()

### NANPA Data Integration

The tool uses NANPA data to generate only valid phone numbers:

- Downloads and caches NANPA data: [email2phonenumber.py:834-848]()
- Checks the National Pooling website for valid block numbers: [email2phonenumber.py:891-950]()
- Generates only phone numbers that follow the North American Numbering Plan: [email2phonenumber.py:826-888]()

```mermaid
flowchart TD
    A["get_possible_phone_numbers()"] --> B["Check NANPA Data"]
    B -->|"Missing/Outdated"| C["Download NANPA File"]
    B -->|"Available"| D["Parse NANPA Data"]
    
    D --> E["Find Valid Area Codes & Exchanges"]
    E --> F["cache_valid_block_numbers()"]
    F --> G["Query National Pooling"]
    
    E --> H["Generate Valid Numbers"]
```

Sources: [email2phonenumber.py:826-888](), [email2phonenumber.py:891-950]()

## Current Status and Future Considerations

### Tool Status

According to the README, the tool is no longer actively maintained:

> "email2phonenumber is a proof-of-concept tool I wrote during my research on new OSINT methodologies to obtain a target's phone number. The supported services (Ebay, Lastpass, Amazon and Twitter) have long added protections to protect from these type of scraping like having to receive a code over email first or simply adding captchas. There are of course many other sites that are still leaking phone number digits but I am focused on other research projects."

The author has shifted focus to the "Phonerator" tool, which concentrates on the phone number generation aspect: [README.md:10-11]()

### Potential Improvements

- **New Service Integration**: Sites that still leak phone number information could be added
- **Enhanced Pattern Matching**: More sophisticated algorithms for identifying masked emails
- **International Support**: Adding support for non-US phone numbering plans
- **CAPTCHA Handling**: Integration with CAPTCHA solving services (ethical considerations apply)

## Conclusion

The email2phonenumber tool demonstrates an OSINT methodology that has become increasingly difficult to apply as services improve their security practices. The implemented mitigations partially address these challenges, but the fundamental techniques are less effective now than when the tool was first developed.

The README states that the author welcomes pull requests to add support for new sites that may still be vulnerable to these techniques: [README.md:8]()

Sources: [README.md:8-11]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document outlines the licensing framework of email2phonenumber, legal compliance requirements for its usage, and ethical considerations when employing this OSINT tool. For information about technical limitations of the tool, see [Limitations and Mitigations](#8).

## License Details

email2phonenumber is distributed under the MIT License, a permissive open-source license that governs all components of the codebase.

### License Terms

The complete MIT License text can be found in the [LICENSE:1-21]() file in the repository root. Here are the key provisions:

| Provision | Description |
|-----------|-------------|
| Copyright | Copyright (c) 2019 Martin Vigo |
| Permissions | Use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software |
| Condition | Include copyright notice and permission notice in all copies or substantial portions of the software |
| Warranty | Software provided "AS IS" without warranty of any kind |
| Liability | Authors not liable for any claims or damages arising from the software |

Sources: LICENSE

### License Application to Codebase Components

```mermaid
graph TD
    A["MIT License"] --> B["email2phonenumber.py"]
    A --> C["Scraper Components"]
    A --> D["Generator Components"]
    A --> E["Bruteforce Components"]
    A --> F["Utility Functions"]
    
    C --> C1["scrape_ebay()"]
    C --> C2["scrape_last_pass()"]
    C --> C3["scrape_paypal()"]
    
    D --> D1["get_possible_phone_numbers()"]
    D --> D2["download_nanpa_data()"]
    
    E --> E1["start_brute_force()"]
    E --> E2["get_masked_email_amazon()"]
    E --> E3["get_masked_email_twitter()"]
    
    F --> F1["set_proxy_list()"]
    F --> F2["random_user_agent()"]
```

The MIT License applies to all code components shown in the diagram above, encompassing the entire repository.

Sources: LICENSE

## Legal Compliance Considerations

### Service Terms Compliance

Several functions in email2phonenumber interact with external services that have their own terms of service:

| Function | Service | Potential Legal Concern |
|----------|---------|-------------------------|
| `scrape_ebay()` | eBay | Automated access, data scraping |
| `scrape_last_pass()` | LastPass | Automated access, security testing |
| `scrape_paypal()` | PayPal | Automated access, data scraping |
| `get_masked_email_amazon()` | Amazon | Password reset automation |
| `get_masked_email_twitter()` | Twitter | Password reset automation |

```mermaid
flowchart TD
    A["email2phonenumber Functions"] --> B["External Service Interactions"]
    B --> C["Terms of Service Considerations"]
    B --> D["Automation Restrictions"]
    B --> E["Data Protection Laws"]
    
    C --> F["CFAA Compliance"]
    D --> F
    E --> G["GDPR, CCPA, etc."]
    
    H["Code Components"] --> I["start_scrapping()"]
    H --> J["start_brute_force()"]
    H --> K["set_proxy_list()"]
    H --> L["random_user_agent()"]
    
    I --> B
    J --> B
    K --> D
    L --> D
```

Sources: README.md

### Status of the Tool

As stated in [README.md:8-11](), email2phonenumber is a proof-of-concept research tool. The author notes:

> "The supported services (Ebay, Lastpass, Amazon and Twitter) have long added protections to protect from these type of scraping like having to receive a code over email first or simply adding captchas."

This statement has important legal implications as it indicates that:

1. The tool was designed for research purposes
2. Many of the original techniques may no longer work due to countermeasures
3. Attempting to circumvent these protections may violate terms of service and potentially legal statutes

Sources: README.md

## Ethical Usage Guidelines

When using email2phonenumber, users should adhere to the following ethical guidelines to remain compliant with both the license terms and applicable laws:

1. **Authorization**: Obtain explicit permission before testing any email address
2. **Research Context**: Use primarily for security research or educational purposes
3. **Compliance**: Respect website protections and terms of service
4. **Documentation**: Maintain records of permission and testing activities

### Ethical Usage Decision Framework

```mermaid
flowchart TD
    A["Usage Request"] --> B{"Have Explicit Permission?"}
    B -->|"No"| C["Do Not Use Tool"]
    B -->|"Yes"| D{"Is Usage Legal in Your Jurisdiction?"}
    D -->|"No"| C
    D -->|"Yes"| E{"Respects Service Terms?"}
    E -->|"No"| C
    E -->|"Yes"| F["Proceed with Caution"]
    
    G["Core Functions"] --> H["scrape"]
    G --> I["generate"]
    G --> J["bruteforce"]
    
    H --> K["Requires Permission"]
    I --> L["Lowest Legal Risk"]
    J --> K
```

Sources: README.md

## Derivative Works and Contributions

If you modify email2phonenumber or incorporate it into your own projects:

1. You must maintain the copyright notice: "Copyright (c) 2019 Martin Vigo"
2. You must include the full permission notice from the MIT License
3. You may add your own copyright statement for your modifications
4. You may apply additional restrictions to your modifications, but not to the original code

The author has indicated openness to contributions as stated in [README.md:8-9]():

> "Feel free to submit pull request if you want to add support for new sites."

Sources: LICENSE, README.md

## Alternative Tools

The author recommends an alternative tool called "Phonerator" which focuses on phone number generation and is actively maintained, as mentioned in [README.md:10-11]().

## Attribution

email2phonenumber was developed by Martin Vigo (@martin_vigo). As per the MIT License requirements, this attribution must be preserved in all copies and derivative works.

Sources: README.md, LICENSE