<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/pwnedOrNot · page 4 Usage Examples · fetched 2026-11-19 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



This page demonstrates practical examples of using pwnedOrNot to check for compromised email accounts and domains through the Have I Been Pwned (HIBP) API. It covers the most common usage scenarios including checking single emails, batch processing multiple emails, and performing domain-specific searches.

For information about installation and setup, see [Installation and Setup](#2).
For details about the command-line interface structure, see [Command Line Interface](#3.1).

## Command-Line Usage Overview

pwnedOrNot offers various command-line options to tailor searches according to your needs. Below is a diagram showing the main usage patterns:

```mermaid
flowchart TD
    subgraph "pwnedOrNot Usage Patterns"
        Start("pwnedornot.py") --> Options("Command-line Options")
        
        Options --> SingleEmail["Single Email Check\n-e/--email"]
        Options --> BatchEmail["Multiple Email Check\n-f/--file"]
        Options --> DomainOptions["Domain Operations"]
        
        DomainOptions --> FilterDomain["Filter Results by Domain\n-d/--domain"]
        DomainOptions --> CheckDomain["Check if Domain is Pwned\n-c/--check"]
        DomainOptions --> ListDomains["List All Pwned Domains\n-l/--list"]
        
        SingleEmail --> NoDumps["Skip Password Dumps\n-n/--nodumps"]
        BatchEmail --> NoDumps
        
        SingleEmail --> FileOut["Output Pwned Emails to File\n-fp/--filepawned"]
        BatchEmail --> FileOut
    end
```

Sources: [pwnedornot.py:6-21](), [README.md:103-149]()

## Checking Single Email

The most basic usage of pwnedOrNot is checking a single email address for breach information and potential password dumps.

### Command Syntax

```
python3 pwnedornot.py -e <email>
# OR
python3 pwnedornot.py --email <email>
```

### Workflow for Single Email Check

```mermaid
sequenceDiagram
    participant User
    participant Script as "pwnedornot.py"
    participant HIBP as "HIBP API"
    participant Dumps as "Password Dumps"
    
    User->>Script: Provide email with -e/--email
    Script->>HIBP: Check breach status
    
    alt Email has been breached
        HIBP->>Script: Return breach information
        Script->>User: Display breach details
        
        Script->>Dumps: Search for password dumps
        Dumps->>Script: Return dump information
        Script->>User: Display found passwords (if any)
    else Email not breached
        HIBP->>Script: Return 404 (not pwned)
        Script->>User: Inform email not pwned
        
        Script->>Dumps: Still check for password dumps
        Dumps->>Script: Return dump information (if any)
        Script->>User: Display found passwords (if any)
    end
```

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:240-306]()

### Example Output

When checking an email, pwnedOrNot will:

1. Connect to the HIBP API to check if the email has been compromised
2. Display detailed breach information including:
   - Breach name/title
   - Affected domain
   - Breach date
   - Types of data compromised
   - Breach verification status
3. Search for passwords in public dumps (unless `--nodumps` is specified)

The function `check()` in [pwnedornot.py:152-196]() handles single email checks, while the `dump()` function in [pwnedornot.py:240-306]() searches for passwords in public dumps.

## Batch Processing

For checking multiple email addresses at once, pwnedOrNot allows reading from a file.

### Command Syntax

```
python3 pwnedornot.py -f <file_name>
# OR
python3 pwnedornot.py --file <file_name>
```

### Input File Format

The input file should contain one email address per line:

```
example1@domain.com
example2@domain.com
example3@domain.com
```

### Batch Processing Flow

```mermaid
flowchart TD
    subgraph "Batch Email Processing"
        Start("pwnedornot.py -f file.txt") --> ReadFile["Read emails from file\nmain() function"]
        ReadFile --> ProcessLoop["Process each email\n(with delay between requests)"]
        
        ProcessLoop --> CheckEmail["Check breach status\ncheck() function"]
        
        CheckEmail --> RateLimit{"Rate Limit\nHit?"}
        RateLimit -->|"Yes"| WaitRetry["Wait for Retry-After\nseconds"]
        WaitRetry --> CheckEmail
        
        RateLimit -->|"No"| DisplayResult["Display results for email"]
        DisplayResult --> CheckDumps["Check password dumps\ndump() function"]
        
        CheckDumps --> NextEmail{"More\nemails?"}
        NextEmail -->|"Yes"| ProcessLoop
        NextEmail -->|"No"| End["Complete"]
        
        OutputOption["Output option\n-fp/--filepawned"] -.-> WriteFile["Write pwned emails\nto output file"]
        DisplayResult --> WriteFile
    end
```

Sources: [pwnedornot.py:129-138](), [pwnedornot.py:182-184]()

### Rate Limiting Consideration

The HIBP API has rate limits. pwnedOrNot handles this by:

1. Adding a delay between requests (`idle_time = 1.6` seconds, defined in [pwnedornot.py:43]())
2. Detecting rate limit responses (HTTP 429)
3. Automatically waiting for the time specified in the `Retry-After` header before retrying

### Saving Pwned Results

You can save email addresses that were found to be pwned to a file using the `-fp/--filepawned` option:

```
python3 pwnedornot.py -f emails.txt -fp pwned_results.txt
```

This functionality is implemented in [pwnedornot.py:182-184]().

## Domain-Specific Searches

pwnedOrNot offers several domain-related search capabilities.

### Filtering Results by Domain

You can filter breach results for a specific domain:

```
python3 pwnedornot.py -e <email> -d <domain_name>
# OR
python3 pwnedornot.py -f <file_name> -d <domain_name>
```

This feature uses the `filtered_check()` function in [pwnedornot.py:197-238]() which adds the domain parameter to the API request.

### Domain-Specific Operations

```mermaid
flowchart TD
    subgraph "Domain Operations"
        Start("pwnedornot.py") --> DomainOps["Domain Operations"]
        
        DomainOps --> FilterOp["Filter Email Results by Domain\n-e <email> -d <domain>"]
        DomainOps --> CheckOp["Check if Domain is Pwned\n-c/--check <domain>"]
        DomainOps --> ListOp["List All Pwned Domains\n-l/--list"]
        
        FilterOp --> Filter["filtered_check()\nShows breaches for email\nonly from specified domain"]
        
        CheckOp --> DomainCheck["domain_check()\nShows all breaches\nfor specified domain"]
        
        ListOp --> DomainsList["domains_list()\nDisplays all domains\nwith known breaches"]
    end
```

Sources: [pwnedornot.py:197-238](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

### Checking if a Domain is Pwned

To check if a specific domain has been pwned:

```
python3 pwnedornot.py -c <domain_name>
# OR 
python3 pwnedornot.py --check <domain_name>
```

This will display all breaches associated with the specified domain, including:
- Breach name
- Date of breach
- Number of accounts affected (PwnCount)
- Types of data compromised
- Detailed description of the breach

This functionality is handled by the `domain_check()` function in [pwnedornot.py:370-405]().

### Listing All Breached Domains

To get a complete list of all domains that have been breached according to HIBP:

```
python3 pwnedornot.py -l
# OR
python3 pwnedornot.py --list
```

This will output all domain names that have appeared in data breaches, followed by a count of the total number of domains. This feature is implemented in the `domains_list()` function in [pwnedornot.py:346-368]().

## Additional Options

### Skipping Password Dumps

Password dump searches can be time-consuming. If you only need breach information, you can skip the password dump search:

```
python3 pwnedornot.py -e <email> -n
# OR
python3 pwnedornot.py -f <file_name> --nodumps
```

This flag is processed in [pwnedornot.py:180-181]() and [pwnedornot.py:226-227]().

### Command Options Reference Table

| Option | Long Option | Description | Function |
|--------|-------------|-------------|----------|
| `-e` | `--email` | Single email check | `check()` |
| `-f` | `--file` | Multiple emails from file | `main()` with file processing |
| `-fp` | `--filepawned` | Output file for pwned emails | File output handling in `check()` |
| `-d` | `--domain` | Filter results by domain | `filtered_check()` |
| `-b` | `--breach` | Get info about specific breach | `breach_info()` |
| `-n` | `--nodumps` | Skip password dump search | Flag checked in `check()` and `filtered_check()` |
| `-l` | `--list` | List all pwned domains | `domains_list()` |
| `-c` | `--check` | Check if domain is pwned | `domain_check()` |

Sources: [pwnedornot.py:6-21](), [README.md:103-149]()

## Error Handling and Response Codes

pwnedOrNot interprets API response codes to provide meaningful feedback. The response codes are defined in [pwnedornot.py:65-73]():

| Code | Meaning | Action |
|------|---------|--------|
| 200 | OK | Process and display breach data |
| 400 | Bad request | Format error in the request |
| 401 | Unauthorized | Invalid or missing API key |
| 403 | Forbidden | Missing user agent in request |
| 404 | Not Pwned | Email or domain not found in breaches |
| 429 | Too many requests | Wait for Retry-After period and retry |
| 503 | Service unavailable | Temporary issue with HIBP service |

When encountering a rate limit (429), pwnedOrNot automatically waits for the specified time and retries the request.

---

