<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 1 Overview · fetched 2026-11-19 -->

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

