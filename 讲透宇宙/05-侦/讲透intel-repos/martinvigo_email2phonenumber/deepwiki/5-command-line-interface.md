<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 5 Command-line Interface · fetched 2026-11-19 -->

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

