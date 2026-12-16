<!-- source: DeepWiki mcp.deepwiki.com · repo martinvigo/email2phonenumber · page 7 Usage Examples · fetched 2026-11-19 -->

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

