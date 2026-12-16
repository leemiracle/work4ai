# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document provides detailed instructions for installing and setting up Nexfil, an OSINT tool for finding user profiles across hundreds of websites. For information about using Nexfil after installation, see [Command Line Interface](#3).

## System Requirements

Before installing Nexfil, ensure your system meets the following requirements:

- **Python**: Version 3.10 or higher
- **Operating System**: Cross-platform (Windows, macOS, Linux)
- **Internet Connection**: Required for both installation and operation
- **Disk Space**: Minimal (~10MB plus dependencies)

```mermaid
graph TD
    A["System Requirements"] --> B["Python ≥ 3.10"]
    A --> C["Any Operating System"]
    A --> D["Internet Connection"]
    A --> E["Minimal Disk Space"]
    
    B --> F["Ready to Install"]
    C --> F
    D --> F
    E --> F
```

Sources: [pyproject.toml:14-20]()

## Installation Methods

### Method 1: Installation via pip (Recommended)

The simplest way to install Nexfil is through pip, Python's package manager:

```bash
pip install nexfil
```

This command installs Nexfil and all required dependencies automatically.

### Method 2: Installation from Source

For the latest development version or to customize the installation:

```bash
# Clone the repository
git clone https://github.com/thewhiteh4t/nexfil.git

# Navigate to the cloned directory
cd nexfil

# Install the package
pip install .
```

```mermaid
flowchart TD
    A["Installation Methods"] --> B["Via pip"]
    A --> C["From Source"]
    
    B --> D["pip install nexfil"]
    C --> E["git clone"]
    E --> F["cd nexfil"]
    F --> G["pip install ."]
    
    D --> H["Nexfil Installed"]
    G --> H
```

Sources: [README.md:49-53](), [pyproject.toml:1-40]()

## Dependencies

Nexfil relies on several Python packages that are automatically installed during the setup process:

| Dependency | Purpose |
|------------|---------|
| aiohttp | Asynchronous HTTP requests for faster profile checking |
| tldextract | Extracts top-level domains for URL analysis |
| requests | HTTP library for making requests to websites |
| packaging | Utilities for version handling |
| undetected_chromedriver | Headless browser automation for complex websites |

```mermaid
graph TD
    A["nexfil"] --> B["aiohttp"]
    A --> C["tldextract"]
    A --> D["requests"]
    A --> E["packaging"]
    A --> F["undetected_chromedriver"]
    
    B --> G["Fast Asynchronous\nHTTP Requests"]
    C --> H["Domain Analysis"]
    D --> I["HTTP Requests"]
    E --> J["Version Management"]
    F --> K["Browser Automation"]
    
    G & H & I & J & K --> L["Complete Nexfil\nFunctionality"]
```

Sources: [pyproject.toml:22-28]()

## Verifying Installation

After installing Nexfil, verify the installation by checking the version:

```bash
nexfil -v
```

This should display the current version of Nexfil (e.g., "nexfil - Find social media profiles on the web | v1.0.5").

You can also check for updates using:

```bash
nexfil -U
```

To view the help menu and available commands:

```bash
nexfil --help
```

Sources: [README.md:57-75]()

## Installation Structure

The following diagram illustrates how Nexfil is installed and its components within your Python environment:

```mermaid
graph TD
    A["pip install nexfil"] --> B["Python Package Installation"]
    
    B --> C["Command Line Tool\nnexfil"]
    B --> D["Core Libraries"]
    
    D --> E["URL Testing Methods"]
    D --> F["URL Store Data"]
    D --> G["Output Handlers"]
    
    C --> H["User Invokes via\nTerminal"]
    H --> I["CLI Arguments\nProcessed"]
    
    I --> J["Execution Flow\nBegins"]
```

Sources: [pyproject.toml:35-36](), [README.md:57-75]()

## Troubleshooting Common Installation Issues

### Python Version Error

If you encounter an error related to Python version:

```
ERROR: Nexfil requires Python 3.10 or later
```

Update your Python installation to version 3.10 or higher.

### Dependency Installation Failures

If a dependency fails to install:

1. Try upgrading pip: `pip install --upgrade pip`
2. Install dependencies manually:
   ```bash
   pip install aiohttp tldextract requests packaging undetected_chromedriver
   ```
3. Then retry installing Nexfil.

### Chromedriver Issues

For problems with the headless browser feature:

1. Ensure Chrome or Chromium is installed on your system
2. For Linux users, you might need additional packages:
   ```bash
   sudo apt install chromium-browser
   # or
   sudo apt install google-chrome-stable
   ```

## Environment-Specific Setup

### Virtual Environment (Recommended)

It's recommended to install Nexfil in a virtual environment to avoid conflicts:

```bash
# Create virtual environment
python -m venv nexfil-env

# Activate virtual environment
# On Windows:
nexfil-env\Scripts\activate
# On macOS/Linux:
source nexfil-env/bin/activate

# Install Nexfil
pip install nexfil
```

```mermaid
flowchart TD
    A["Create Virtual Environment"] --> B["python -m venv nexfil-env"]
    B --> C["Activate Environment"]
    C --> D["Windows:\nnexfil-env\\Scripts\\activate"]
    C --> E["macOS/Linux:\nsource nexfil-env/bin/activate"]
    D & E --> F["pip install nexfil"]
    F --> G["Isolated Nexfil Installation"]
```

Sources: [pyproject.toml:7-40](), [README.md:49-53]()

## Next Steps

After successfully installing Nexfil, you can proceed to:

1. Learn how to use the command-line interface - See [Command Line Interface](#3)
2. Try the usage examples to get started - See [Usage Examples](#3.1)
3. Explore the advanced features like batch processing - See [Advanced Features](#7)

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



This document provides a comprehensive overview of the Nexfil command line interface (CLI), which serves as the primary entry point for interacting with the tool. The CLI enables users to configure username searches across multiple online platforms, control execution behavior, and manage output.

For information about specific usage examples, see [Usage Examples](#3.1).

## Overview

The Nexfil CLI is designed to offer flexibility in how users can search for social media profiles and online presence. It supports single username searches, comma-separated lists, or batch processing from files. The interface also provides options for controlling timeout settings, proxy configurations, and checking for updates.

```mermaid
graph TD
    User([User]) -->|"Executes"| CLI["nexfil Command"]
    CLI -->|"Processes"| Args["Command Arguments"]
    Args --> SingleMode["Single Username Mode"]
    Args --> ListMode["Comma-separated List Mode"]
    Args --> FileMode["File Input Mode"]
    SingleMode & ListMode & FileMode -->|"Initialize"| Search["Username Search Process"]
    Search -->|"Returns"| Results["Search Results"]
    Results -->|"Displayed in"| Console["Console Output"]
    Results -->|"Saved to"| File["Text File"]
```

Sources: [src/nexfil/cli.py:313-374]()

## Command Line Arguments

Nexfil offers a variety of command-line arguments to control its behavior. These arguments are processed using Python's `argparse` module and provide options for specifying usernames, setting timeouts, and configuring proxy settings.

| Argument | Description | Default |
|----------|-------------|---------|
| `-u` | Specify a single username | None |
| `-f` | Specify a file containing a list of usernames | None |
| `-l` | Specify multiple comma-separated usernames | None |
| `-t` | Specify timeout in seconds | 10 |
| `-v` | Print version information | False |
| `-U` | Check for updates | False |
| `-pm` | Proxy mode (single, file) | 'single' |
| `-proto` | Proxy protocol (http, https) | 'http' |
| `-ph` | Proxy hostname | None |
| `-pp` | Proxy port | None |

### Argument Processing Flow

```mermaid
flowchart TD
    Start[["CLI Start"]] --> ParseArgs["Parse Arguments\n(argparse)"]
    ParseArgs --> CheckVersion{"Version flag\n-v set?"}
    CheckVersion -->|"Yes"| PrintVersion["Print Version\nand Exit"]
    CheckVersion -->|"No"| CheckUpdate{"Update flag\n-U set?"}
    CheckUpdate -->|"Yes"| RunUpdate["Check for Updates\nand Exit"]
    CheckUpdate -->|"No"| CheckInputs{"Username\nprovided?"}
    CheckInputs -->|"No"| PrintHelp["Print Help Message\nand Exit"]
    
    CheckInputs -->|"Yes"| DetermineMode{"Determine\nInput Mode"}
    DetermineMode -->|"-u"| SingleMode["Set MODE='single'"]
    DetermineMode -->|"-f"| FileMode["Set MODE='file'"]
    DetermineMode -->|"-l"| ListMode["Set MODE='list'"]
    
    SingleMode & FileMode & ListMode --> SetupProxy{"Proxy\nConfigured?"}
    SetupProxy -->|"Yes"| EnableProxy["Enable Proxy"]
    SetupProxy -->|"No"| DisableProxy["Disable Proxy"]
    
    EnableProxy & DisableProxy --> Continue["Continue to\nMain Execution"]
```

Sources: [src/nexfil/cli.py:3-107]()

## Execution Modes

Nexfil supports three different execution modes for processing usernames:

### Single Username Mode

When a single username is provided using the `-u` argument, Nexfil will search for that specific username across all supported platforms.

```bash
nexfil -u username
```

### Multiple Usernames Mode

Multiple usernames can be provided as a comma-separated list using the `-l` argument. Nexfil will process each username sequentially.

```bash
nexfil -l "user1,user2,user3"
```

### File Input Mode

A file containing usernames (one per line) can be specified using the `-f` argument. Nexfil will read each username from the file and process them sequentially.

```bash
nexfil -f users.txt
```

Sources: [src/nexfil/cli.py:76-107](), [src/nexfil/cli.py:329-348]()

## Main Execution Flow

The CLI's execution flow is managed by the `cli()` function, which coordinates the entire process from argument parsing to result output.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "cli() Function"
    participant PrintBanner as "print_banner()"
    participant URLStore as "url_store.json"
    participant Main as "main() Function"
    participant Query as "query() Function"
    participant TestMethods as "Test Methods"
    participant AutoSave as "autosave() Function"
    
    User->>CLI: Execute with arguments
    CLI->>PrintBanner: Display banner
    CLI->>URLStore: Load URL templates
    
    alt MODE is "single"
        CLI->>Main: Run main(UNAME, urls_json)
    else MODE is "list"
        loop For each username in ULIST
            CLI->>Main: Run main(uname, urls_json)
        end
    else MODE is "file"
        CLI->>CLI: Read usernames from file
        loop For each username in file
            CLI->>Main: Run main(uname, urls_json)
        end
    end
    
    Main->>Query: Create tasks for each URL
    Query->>TestMethods: Test username with appropriate method
    TestMethods-->>Query: Return results
    
    CLI->>CLI: Collect statistics
    CLI->>AutoSave: Save results to file
    CLI-->>User: Display summary
```

Sources: [src/nexfil/cli.py:256-311](), [src/nexfil/cli.py:313-374]()

## Core Components Interaction

The CLI interacts with several core components of the Nexfil system to perform its functions:

```mermaid
graph TD
    CLI["cli.py"] --> |"Creates tasks"| Query["query() Function"]
    CLI --> |"Reads"| URLStore["url_store.json"]
    Query --> |"Dispatches to"| TestMethod["Test Methods"]
    
    subgraph "Test Methods"
        TestMethod --> Method["test_method()"]
        TestMethod --> String["test_string()"]
        TestMethod --> Redirect["test_redirect()"]
        TestMethod --> API["test_api()"]
        TestMethod --> Alt["test_alt()"]
        TestMethod --> Headless["test_driver()"]
        TestMethod --> URL["test_url()"]
        TestMethod --> Sub["test_sub()"]
    end
    
    CLI --> |"Updates"| Share["share.py\n(Found, Errors, Timeouts)"]
    CLI --> |"Calls"| AutoSave["autosave() Function"]
    CLI --> |"Calls"| Banner["print_banner() Function"]
    CLI --> |"Uses"| Log["write_log.py"]
    
    Share --> AutoSave
```

Sources: [src/nexfil/cli.py:109-127](), [src/nexfil/cli.py:168-225]()

## Proxy Support

Nexfil includes support for HTTP and HTTPS proxies, which can be configured using command-line arguments.

### Proxy Configuration Options

- `-pm`: Proxy mode (single, file)
- `-proto`: Proxy protocol (http, https)
- `-ph`: Proxy hostname
- `-pp`: Proxy port

When proxy settings are provided, they are applied to all HTTP requests made by the tool.

```mermaid
flowchart TD
    Start[["Start"]] --> CheckProxy{"Proxy args\nprovided?"}
    CheckProxy -->|"Yes"| SetUseProxy["Set USE_PROXY=True"]
    CheckProxy -->|"No"| SetUseProxyFalse["Set USE_PROXY=False"]
    
    SetUseProxy --> CreateProxyURL["Create proxy_url\n from PROXY_PROTO, PROXY_HOST, PROXY_PORT"]
    SetUseProxyFalse --> EmptyProxyURL["Set proxy_url=''"]
    
    CreateProxyURL & EmptyProxyURL --> PassToMethods["Pass proxy settings\nto test methods"]
    PassToMethods --> MakeRequests["Make HTTP requests\nwith proxy settings"]
```

Sources: [src/nexfil/cli.py:43-45](), [src/nexfil/cli.py:168-225](), [src/nexfil/cli.py:265-276]()

## Output and Results

Nexfil automatically saves results to text files and displays a summary in the console after execution completes.

### Console Output

Upon completion, the CLI displays:
- Execution time
- Total profiles found
- Number of timeouts
- Number of exceptions

### File Output

Results are automatically saved to a text file in the `~/.local/share/nexfil/dumps/` directory (Unix) or in the current working directory (Windows). The file includes:
- Username(s) searched
- Start and end times
- Statistics (hits, timeouts, errors)
- URLs of found profiles

```mermaid
graph TD
    Complete[["Search Complete"]] --> CollectStats["Collect Statistics"]
    CollectStats --> DisplaySummary["Display Summary in Console"]
    CollectStats --> CheckFound{"Found profiles?"}
    CheckFound -->|"Yes"| SaveResults["Save Results to File"]
    CheckFound -->|"No"| Skip["Skip Save"]
    
    SaveResults --> DetermineFilename{"Determine filename\nbased on MODE"}
    DetermineFilename -->|"single"| SingleFile["username_timestamp.txt"]
    DetermineFilename -->|"list/file"| BatchFile["session_timestamp.txt"]
    
    SingleFile & BatchFile --> WriteFile["Write to file in\n~/.local/share/nexfil/dumps/"]
    WriteFile --> ShowPath["Display saved file path"]
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:352-368]()

## Error Handling and Logging

The Nexfil CLI includes robust error handling and logging to help diagnose issues. Exceptions are caught and logged to a file at `~/.local/share/nexfil/exceptions.log`.

### Types of Errors Tracked

- Network timeouts
- HTTP client errors
- WebDriver exceptions
- File access errors

The CLI maintains three categories of issues:
1. **Found profiles**: Successfully identified profiles
2. **Timeouts**: Requests that exceeded the specified timeout
3. **Errors**: Exceptions encountered during execution

All exceptions are written to the log file using the `log_writer()` function, which helps with troubleshooting and debugging.

Sources: [src/nexfil/cli.py:50-70](), [src/nexfil/cli.py:213-222](), [src/nexfil/cli.py:358-361]()

## Version Management

Nexfil includes functionality to display the current version and check for updates.

### Current Version

The `-v` argument displays the current version of Nexfil and exits.

### Update Checking

The `-U` argument checks for updates by comparing the local version with the version available on GitHub. This is implemented in the `chk_update()` function.

Sources: [src/nexfil/cli.py:1](), [src/nexfil/cli.py:53-69](), [src/nexfil/cli.py:39-41](), [src/nexfil/cli.py:73-74]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



This page provides practical examples demonstrating how to use Nexfil for finding social media profiles across multiple websites. For information about the command line interface structure, see [Command Line Interface](#3).

## Basic Command Syntax

Nexfil offers multiple ways to search for usernames across social platforms:

```
nexfil -u username          # Search for a single username
nexfil -l "user1,user2"     # Search for multiple comma-separated usernames
nexfil -f userlist.txt      # Search using a file containing usernames (one per line)
```

These commands will search for the specified username(s) across all platforms in the URL database and display results in real-time.

Sources: [src/nexfil/cli.py:77-106](), [README.md:77-93]()

## Command Flow

The following diagram illustrates the basic flow of a Nexfil command:

```mermaid
sequenceDiagram
    participant "User" as user
    participant "CLI" as cli
    participant "URL Store" as urls
    participant "Query Function" as query
    participant "Test Methods" as tests
    participant "Internet" as web
    participant "Result Collector" as results

    user->>cli: nexfil -u username
    cli->>urls: Load URL templates
    cli->>query: Process each URL template
    loop For each website
        query->>tests: Dispatch to appropriate test method
        tests->>web: Send request with username
        web-->>tests: Return response
        tests->>results: Process result (success/failure)
    end
    results->>user: Display results
    results->>user: Save results to file
```

Sources: [src/nexfil/cli.py:256-310]()

## Single Username Search

The most basic usage of Nexfil is searching for a single username:

```bash
nexfil -u thewhiteh4t
```

This command:
1. Loads the URL database with templates for all supported websites
2. Replaces the `{username}` placeholder in each URL template with "thewhiteh4t"
3. Tests each URL using the appropriate testing method (HTTP method, string matching, etc.)
4. Displays found profiles in real-time with colorized output
5. Saves results to a timestamped file in the `.local/share/nexfil/dumps/` directory

### Example Output

```
> Target : thewhiteh4t

> Finding Profiles...

> Initializing Chrome Driver...
> Chromedriver is Ready!

[====================] 100%

> Completed In         : 00 Hours 00 Minutes 18 Seconds
> Total Profiles Found : 24
> Total Timeouts       : 2
> Total Exceptions     : 5

> Saved : /home/user/.local/share/nexfil/dumps/thewhiteh4t_1686743128.txt
```

Sources: [src/nexfil/cli.py:256-310](), [src/nexfil/cli.py:357-366]()

## Multiple Username Search

### Comma-Separated List

To search for multiple usernames in a single run:

```bash
nexfil -l "user1,user2,user3"
```

This runs the same search process as the single username, but sequentially for each username in the list.

Sources: [src/nexfil/cli.py:98-105](), [src/nexfil/cli.py:332-334]()

### File Input

For larger lists of usernames, you can use a text file with one username per line:

```bash
nexfil -f usernames.txt
```

This is useful for batch processing of many usernames in automated workflows.

Sources: [src/nexfil/cli.py:96-97](), [src/nexfil/cli.py:336-348]()

## Data Flow Diagram

```mermaid
graph TD
    subgraph "Input Methods"
        singleUser["Single Username (-u)"]
        multiUser["Multiple Usernames (-l)"]
        fileUser["Username File (-f)"]
    end

    subgraph "Nexfil Processing"
        mainFunc["main()"]
        queryFunc["query()"]
        testMethods["Test Methods:
        - test_method
        - test_string
        - test_redirect
        - test_api
        - test_alt
        - test_headless
        - test_url
        - test_sub"]
    end

    subgraph "Output"
        consoleOut["Console Output"]
        fileOut["File Output:
        username_timestamp.txt"]
    end

    singleUser & multiUser & fileUser --> mainFunc
    mainFunc --> queryFunc
    queryFunc --> testMethods
    testMethods --> consoleOut
    testMethods --> fileOut
```

Sources: [src/nexfil/cli.py:168-225](), [src/nexfil/cli.py:256-310]()

## Advanced Usage

### Adjusting Timeout Settings

By default, Nexfil uses a 10-second timeout for requests. This can be modified:

```bash
nexfil -u username -t 15
```

This increases the timeout to 15 seconds, which can be useful for:
- Slow network connections
- Testing sites with high latency
- Reducing timeouts for faster scans

Sources: [src/nexfil/cli.py:9](), [src/nexfil/cli.py:17-23]()

### Using Proxy Configuration

Nexfil supports proxy configurations for anonymous scanning:

```bash
nexfil -u username -proto http -ph 127.0.0.1 -pp 8080
```

You can specify:
- Proxy mode (`-pm`): single (default) or file
- Protocol (`-proto`): http (default) or https
- Proxy host (`-ph`): Hostname or IP address
- Proxy port (`-pp`): Port number

When a proxy is configured, all HTTP requests will be routed through the specified proxy.

Sources: [src/nexfil/cli.py:12-15](), [src/nexfil/cli.py:43-45](), [src/nexfil/cli.py:268-275]()

## Understanding Results

### Output File Format

Nexfil automatically saves results to a text file with the following naming convention:
- For single username: `username_timestamp.txt`
- For multiple usernames: `session_timestamp.txt`

The file contains:
- Nexfil version
- Username(s) searched
- Start and end times
- Number of profiles found
- Number of timeouts and errors
- List of all found profile URLs

```
nexfil v1.0.6
----------------------------------------
Username : thewhiteh4t
Start Time : Sat Jun 10 15:42:08 2023
End Time : Sat Jun 10 15:42:26 2023
Total Hits : 24
Total Timeouts : 2
Total Errors : 5

URLs: 

https://github.com/thewhiteh4t
https://twitter.com/thewhiteh4t
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:227-253]()

### Interpreting Results

During execution, Nexfil provides real-time feedback with the following information:
- Profiles found (displayed immediately when discovered)
- Progress bar showing scan completion percentage
- Summary statistics after completion

The final summary includes:
- Time taken to complete
- Total profiles found
- Total timeouts (connections that didn't respond within the timeout period)
- Total errors (other issues encountered during scanning)

This information helps you assess the reliability of the results and identify potential issues with certain platforms.

Sources: [src/nexfil/cli.py:357-366]()

## Testing Methods Usage

Nexfil uses different testing methods to verify username existence depending on the website. The following diagram shows how testing methods are selected for each URL:

```mermaid
graph TD
    query["query() Function"] --> |"URL with test='method'"| method["test_method()"]
    query --> |"URL with test='string'"| string["test_string()"]
    query --> |"URL with test='redirect'"| redirect["test_redirect()"]
    query --> |"URL with test='api'"| api["test_api()"]
    query --> |"URL with test='alt'"| alt["test_alt()"]
    query --> |"URL with test='headless'"| headless["test_headless()"]
    query --> |"URL with test='url'"| url["test_url()"]
    query --> |"URL with test='subdomain'"| sub["test_sub()"]
    
    method & string & redirect & api & alt & headless & url & sub --> processing["Process Results"]
    processing --> foundList["Found Profiles List"]
    processing --> |"Errors"| errorList["Errors List"]
    processing --> |"Timeouts"| timeoutList["Timeouts List"]
```

The tool automatically selects the appropriate testing method based on the URL store configuration, making it easy to use without manual intervention.

Sources: [src/nexfil/cli.py:168-225]()

## Best Practices

1. **Start with short timeouts**: Use `-t 5` for faster scans, increasing only if you get too many timeouts

2. **Use proxy for privacy**: When conducting sensitive OSINT investigations, use the proxy feature to avoid exposing your IP address

3. **Check for updates**: Run `nexfil -U` periodically to ensure you have the latest version with the most comprehensive website coverage

4. **Batch processing for efficiency**: Use the file input option (`-f`) for large sets of usernames to automate the process

5. **Save and organize results**: The automatic saving feature creates timestamped files; consider organizing these into case-specific folders for investigations

Sources: [src/nexfil/cli.py:53-70](), [README.md:56-75]()

## Example Use Cases

### OSINT Investigation Workflow

```mermaid
flowchart TD
    start["Start Investigation"] --> collectTarget["Collect Target Username"]
    collectTarget --> basicSearch["Basic Search: nexfil -u username"]
    basicSearch --> reviewResults["Review Initial Results"]
    reviewResults --> |"Found profiles"| analyze["Analyze Found Profiles"]
    reviewResults --> |"Few/No results"| tryVariants["Try Username Variants"]
    tryVariants --> variantSearch["Variant Search: nexfil -l 'username,username1,username2'"]
    variantSearch --> reviewResults
    analyze --> documentFindings["Document Findings"]
    documentFindings --> end["End Investigation"]
```

### Username Consistency Check

For individuals or organizations wanting to check username availability across platforms:

```bash
nexfil -u proposed_username
```

This quickly shows which platforms already have the username registered, helping with consistent branding decisions.

Sources: [src/nexfil/cli.py:256-310]()

## Troubleshooting

- **High number of timeouts**: Try increasing the timeout value with `-t` or check network connectivity
- **Chrome driver issues**: Ensure Chrome is installed on your system for headless browser tests
- **Proxy connection errors**: Verify proxy settings and connectivity 
- **File not found errors**: Ensure the path to any username files is correct

If errors persist, check the log file at `~/.local/share/nexfil/exceptions.log` for detailed error information.

Sources: [src/nexfil/cli.py:138](), [src/nexfil/cli.py:214-221]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [src/nexfil/__init__.py](src/nexfil/__init__.py)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/share.py](src/nexfil/share.py)

</details>



This document provides a comprehensive overview of the Nexfil system architecture, detailing how different components interact to find user profiles across multiple online platforms. For specific information about installation, see [Installation and Setup](#2), and for command-line usage, see [Command Line Interface](#3).

## Overview

Nexfil is designed as a modular, asynchronous application that efficiently processes username lookups across hundreds of websites. The architecture prioritizes concurrent execution, error handling, and extensibility through a plug-and-play approach to website testing methods.

```mermaid
graph TD
    User(["User"])-->|"inputs username/options"|CLI["cli.py (Main Interface)"]
    CLI-->|"loads"|URLStore[("url_store.json")]
    CLI-->|"initializes"|AsyncProcessor["Async Processing Engine"]
    
    subgraph "Core Processing"
        AsyncProcessor-->|"dispatches tasks for"|TestMethodRouter["Test Method Router"]
        TestMethodRouter-->|"routes to"|TestMethods["Testing Methods"]
        TestMethods-->|"reports to"|ResultCollector["Result Collector"]
    end
    
    subgraph "Testing Methods"
        TestMethods-->Method["method.py"]
        TestMethods-->String["string_case.py"]
        TestMethods-->Redirect["redirect.py"]
        TestMethods-->API["api.py"]
        TestMethods-->Alt["alt.py"]
        TestMethods-->Headless["headless.py"]
        TestMethods-->URL["url.py"]
        TestMethods-->Sub["sub.py"]
    end
    
    subgraph "Shared State & Output"
        Share["share.py"]
        ResultCollector-->|"updates"|Share
        ResultCollector-->|"writes to"|OutputFile[("Output File")]
        ResultCollector-->|"displays in"|Console["Console Output"]
    end
    
    TestMethods-->|"send requests"|Internet(("Internet"))
    Internet-->|"responses"|TestMethods
```

Sources: [src/nexfil/cli.py:112-129](), [src/nexfil/share.py:1-6]()

## Core Components

Nexfil is structured around several key components that work together to provide its functionality:

### 1. Command Line Interface (`cli.py`)

The CLI serves as the main entry point to the application. It:
- Parses command-line arguments using `argparse`
- Sets up configuration parameters (timeout, proxy settings)
- Initializes the core components
- Orchestrates the flow of execution
- Handles user interruptions and errors

### 2. Asynchronous Processing Engine

The core of Nexfil is its asynchronous processing engine, built on Python's `asyncio` and `aiohttp` libraries. This allows multiple websites to be checked concurrently, significantly improving performance.

### 3. Test Method Router

The system routes username checks to appropriate testing methods based on the URL template specifications. The router is implemented in the `query()` function in `cli.py`.

### 4. Testing Methods

A collection of specialized modules for different types of validation:
- `method.py`: Simple HTTP request tests
- `string_case.py`: Checks for specific strings in responses
- `redirect.py`: Analyzes URL redirects
- `api.py`: Handles API requests
- `alt.py`: Tests alternative URLs
- `headless.py`: Uses a headless browser for JavaScript-heavy sites
- `url.py`: URL validation tests
- `sub.py`: Subdomain checks

### 5. Shared State (`share.py`)

Maintains global state across the application, including:
- Lists of found profiles
- Timed-out requests
- Errors
- Request counters
- Log file paths

### 6. Result Collector

Gathers results from various testing methods and:
- Updates the shared state
- Prepares console output
- Writes results to output files

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/share.py:1-6]()

## Request Processing Flow

This diagram illustrates the sequence of operations from user input to results output:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "cli.py"
    participant Main as "main()"
    participant Query as "query()"
    participant TestMethods as "Test Methods"
    participant Internet as "Internet"
    participant Share as "share.py"
    
    User->>CLI: Run with username/options
    CLI->>CLI: Parse arguments
    CLI->>CLI: Load URL templates
    CLI->>Main: Call main() with username
    
    Main->>Main: Create aiohttp session
    Main->>Main: Initialize Chrome driver (if needed)
    
    loop For each URL template
        Main->>Query: Create query task
        Query->>TestMethods: Route to appropriate test method
        TestMethods->>Internet: Send request
        Internet-->>TestMethods: Return response
        TestMethods->>Share: Update status (found/timeout/error)
        Query->>Query: Update progress counter
    end
    
    Main->>CLI: Return control
    CLI->>CLI: Calculate statistics
    CLI->>CLI: Write results to file
    CLI->>User: Display results
```

Sources: [src/nexfil/cli.py:256-311](), [src/nexfil/cli.py:168-224]()

## Data Architecture

The data architecture of Nexfil is centered around the URL store and the processing of usernames through various test methods:

```mermaid
graph TD
    subgraph "Input Data"
        Username["Username Input"]
        URLStore[("url_store.json")]
        URLTemplate["URL Template Entry"]
    end
    
    subgraph "Processing"
        TestMethod["Test Method Selection"]
        Request["HTTP Request"]
        Response["HTTP Response"]
        Analysis["Response Analysis"]
    end
    
    subgraph "State Data (share.py)"
        FoundList["found[]"]
        TimeoutList["timedout[]"]
        ErrorList["errors[]"]
        Counter["COUNTER"]
    end
    
    subgraph "Output Data"
        ConsoleOutput["Console Output"]
        FileOutput["Results File"]
        LogOutput["Exception Log"]
    end
    
    Username-->Request
    URLStore-->|"contains"|URLTemplate
    URLTemplate-->|"specifies"|TestMethod
    TestMethod-->Request
    Request-->|"generates"|Response
    Response-->Analysis
    Analysis-->|"updates"|FoundList
    Analysis-->|"updates"|TimeoutList
    Analysis-->|"updates"|ErrorList
    Analysis-->|"increments"|Counter
    
    FoundList & TimeoutList & ErrorList & Counter-->ConsoleOutput
    FoundList & TimeoutList & ErrorList-->FileOutput
    ErrorList-->LogOutput
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/share.py:1-6]()

## URL Store Structure

The URL store is a critical component that defines how Nexfil tests each website. It's a JSON file containing templates for hundreds of websites with their specific testing methods.

Each entry in the URL store follows this structure:

| Field | Description |
|-------|-------------|
| `url` | Template URL with `{}` placeholder for username |
| `test` | Test method to use (`method`, `string`, `redirect`, `api`, `alt`, `headless`, `url`, `subdomain`) |
| `data` | Additional data for the test method (e.g., string to match, API payload) |

The URL store is loaded at startup and each entry is processed as an asynchronous task.

Sources: [src/nexfil/cli.py:317-323]()

## Asynchronous Processing Model

Nexfil uses Python's asyncio framework to process multiple requests concurrently, which is crucial for checking hundreds of websites efficiently.

```mermaid
graph TD
    subgraph "Main Function"
        Main["main()"]
        TaskCreation["Create Tasks"]
        TaskGathering["Gather Tasks"]
    end
    
    subgraph "Query Tasks"
        Query1["query() Task 1"]
        Query2["query() Task 2"]
        QueryN["query() Task N..."]
    end
    
    subgraph "HTTP Tasks"
        HTTP1["HTTP Request 1"]
        HTTP2["HTTP Request 2"]
        HTTPN["HTTP Request N..."]
    end
    
    Main-->TaskCreation
    TaskCreation-->Query1 & Query2 & QueryN
    Query1-->HTTP1
    Query2-->HTTP2
    QueryN-->HTTPN
    HTTP1 & HTTP2 & HTTPN-->TaskGathering
    TaskGathering-->Main
```

The main components of the asynchronous model are:

1. **Task Creation**: The `main()` function creates a task for each URL template
2. **Asynchronous Session**: A single `aiohttp.ClientSession` is used for all HTTP requests
3. **Task Processing**: Each task is processed through the `query()` function
4. **Task Gathering**: All tasks are gathered and awaited using `asyncio.gather()`
5. **Progress Tracking**: A counter is incremented as each task completes

Sources: [src/nexfil/cli.py:256-311]()

## Error Handling and Recovery

Nexfil implements a robust error handling system to manage exceptions during the username lookup process:

```mermaid
graph TD
    subgraph "Request Processing"
        Query["query()"]
        Request["HTTP Request"]
        Response["Response Processing"]
    end
    
    subgraph "Error Handling"
        TimeoutHandler["Timeout Handler"]
        ClientErrorHandler["Client Error Handler"]
        WebDriverHandler["WebDriver Error Handler"]
    end
    
    subgraph "Recovery Actions"
        LogError["Log Error"]
        UpdateList["Update Error List"]
        Continue["Continue Processing"]
    end
    
    Query-->Request
    Request-->|"success"|Response
    Request-->|"timeout"|TimeoutHandler
    Request-->|"client error"|ClientErrorHandler
    Request-->|"webdriver error"|WebDriverHandler
    
    TimeoutHandler-->LogError
    ClientErrorHandler-->LogError
    WebDriverHandler-->LogError
    
    LogError-->UpdateList
    UpdateList-->Continue
    Continue-->|"next request"|Query
```

Key error handling features:

1. **Exception Catching**: All HTTP requests are wrapped in try-except blocks
2. **Timeout Management**: Configurable timeout settings to prevent hanging
3. **Error Logging**: Exceptions are written to a log file
4. **Graceful Degradation**: The system continues processing other URLs when one fails
5. **Interrupt Handling**: Clean shutdown on keyboard interrupts

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:368-374]()

## Proxy Configuration

Nexfil supports proxy configuration for all HTTP requests, allowing users to route traffic through specified proxies:

```mermaid
graph TD
    subgraph "Proxy Configuration"
        CLI["CLI Arguments"]
        ProxyMode["Proxy Mode (single/file)"]
        ProxyProtocol["Protocol (http/https)"]
        ProxyHost["Hostname"]
        ProxyPort["Port"]
    end
    
    subgraph "Proxy Integration"
        Session["aiohttp.ClientSession"]
        ChromeDriver["undetected_chromedriver"]
        RequestOptions["Request Options"]
    end
    
    CLI-->ProxyMode & ProxyProtocol & ProxyHost & ProxyPort
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|Session
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|ChromeDriver
    ProxyMode & ProxyProtocol & ProxyHost & ProxyPort-->|"configure"|RequestOptions
```

Proxy settings are configurable through command-line arguments and affect all HTTP requests made by the application.

Sources: [src/nexfil/cli.py:42-45](), [src/nexfil/cli.py:168-173](), [src/nexfil/cli.py:264-276]()

## Dependencies and Required Modules

Nexfil relies on several external modules to provide its functionality:

| Module | Purpose | Usage |
|--------|---------|-------|
| `aiohttp` | Asynchronous HTTP client | Making HTTP requests |
| `asyncio` | Asynchronous programming | Task scheduling and execution |
| `undetected_chromedriver` | Browser automation | Testing JavaScript-heavy sites |
| `tldextract` | Domain parsing | Working with URLs |
| `requests` | Standard HTTP client | Used for updates and utility functions |
| `packaging` | Version parsing | Update checking |

These dependencies are specified in the project configuration and are required for full functionality.

Sources: [pyproject.toml:22-28](), [src/nexfil/cli.py:112-129]()

## Cross-Platform Compatibility

Nexfil is designed to work across different operating systems with specific adaptations:

```mermaid
graph TD
    subgraph "Platform Detection"
        Platform["sys.platform check"]
        Windows["Windows"]
        Unix["Unix/Linux/MacOS"]
    end
    
    subgraph "Platform-Specific Logic"
        EventLoop["Event Loop Policy"]
        HomeDir["Home Directory"]
        PathStructure["Path Structure"]
    end
    
    Platform-->|"is win32"|Windows
    Platform-->|"is not win32"|Unix
    
    Windows-->|"set"|EventLoop
    Windows-->|"use"|HomeDir
    Unix-->|"use default"|EventLoop
    Unix-->|"use $HOME"|HomeDir
    
    HomeDir-->PathStructure
```

Key platform-specific adaptations:
1. **Event Loop Policy**: Windows uses `WindowsSelectorEventLoopPolicy`
2. **Home Directory**: Determined differently for Windows vs Unix systems
3. **File Paths**: Constructed based on platform conventions

Sources: [src/nexfil/cli.py:131-138]()

This system architecture enables Nexfil to efficiently search for profiles across hundreds of websites while providing users with customizable options and robust error handling.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [src/nexfil/__init__.py](src/nexfil/__init__.py)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/share.py](src/nexfil/share.py)
- [src/nexfil/url_store.json](src/nexfil/url_store.json)

</details>



This document describes the core components of Nexfil, explaining their functions and interactions within the system. For a high-level overview of the entire system architecture, see [System Architecture](#4). For details on specific URL testing methods, see [URL Testing Methods](#5).

## 1. Component Overview

Nexfil operates through several interconnected components that work together to search for user profiles across multiple websites. These core components form the foundation of the system's functionality.

```mermaid
graph TD
    CLI["CLI Module (cli.py)"] --> |"loads"| URLStore["URL Store (url_store.json)"]
    CLI --> |"dispatches to"| TestMethods["Test Methods"]
    CLI --> |"updates"| Share["Shared State (share.py)"]
    
    subgraph "Testing Components"
        TestMethods --> Method["Method Tester (method.py)"]
        TestMethods --> String["String Tester (string_case.py)"]
        TestMethods --> Redirect["Redirect Tester (redirect.py)"]
        TestMethods --> API["API Tester (api.py)"]
        TestMethods --> Alt["Alt Tester (alt.py)"]
        TestMethods --> Headless["Headless Browser (headless.py)"]
        TestMethods --> URL["URL Tester (url.py)"]
        TestMethods --> Subdomain["Subdomain Tester (sub.py)"]
    end
    
    Method & String & Redirect & API & Alt & Headless & URL & Subdomain --> |"report results to"| Share
    
    CLI --> |"writes to"| OutputFile["Output File"]
    Share --> |"provides data for"| OutputFile
```

Sources: [src/nexfil/cli.py:110-127](), [src/nexfil/share.py:1-6]()

## 2. Command Line Interface

The CLI module serves as the primary entry point and controller for Nexfil. It processes user inputs, manages the workflow, and coordinates interactions between other components.

### Key Functions:

| Function | Purpose |
|----------|---------|
| `cli()` | Main entry point that initiates the entire process |
| `main()` | Handles primary execution logic for a specific username |
| `query()` | Dispatches username checking tasks to appropriate test methods |
| `autosave()` | Exports results to output files |

### Command Arguments:

The CLI parses various command-line arguments to configure its behavior:

```mermaid
graph TD
    CLI["CLI Module"] --> Args["Command Arguments"]
    Args --> Username["-u (Username)"]
    Args --> FileList["-f (File with usernames)"]
    Args --> CommaList["-l (Comma-separated usernames)"]
    Args --> Timeout["-t (Request timeout)"]
    Args --> ProxyMode["-pm (Proxy mode)"]
    Args --> ProxyProto["-proto (Proxy protocol)"]
    Args --> ProxyHost["-ph (Proxy hostname)"]
    Args --> ProxyPort["-pp (Proxy port)"]
    Args --> Version["-v (Print version)"]
    Args --> Update["-U (Check for updates)"]
```

Sources: [src/nexfil/cli.py:3-35](), [src/nexfil/cli.py:313-374]()

## 3. URL Store

The URL Store is a JSON data file that contains templates for hundreds of websites that Nexfil checks. Each entry in the store defines:

1. A URL template where `{}` is replaced with the username
2. The test method to use for verification
3. Additional data needed for the specific test method

```
{
    "url": "https://github.com/{}",
    "test": null,
    "data": null
}
```

The URL Store is loaded at startup and provides the foundation for all profile searches. The system supports various test methods for different websites, as different platforms require different verification approaches.

Sources: [src/nexfil/url_store.json:1-1692](), [src/nexfil/cli.py:317-323](), [MANIFEST.in:1-3]()

## 4. Test Methods

Nexfil employs multiple specialized testing methods to verify username existence across different platforms. Each method is implemented as a separate module and handles a specific verification approach.

### Testing Method Hierarchy:

```mermaid
graph TD
    Query["query() Function"] --> |"dispatches to"| TestMethods["Test Methods"]
    
    TestMethods --> Method["method.py (HTTP Status Code)"]
    TestMethods --> String["string_case.py (String Matching)"]
    TestMethods --> Redirect["redirect.py (URL Redirection)"]
    TestMethods --> API["api.py (API Response)"]
    TestMethods --> Alt["alt.py (Alternative URL)"]
    TestMethods --> Headless["headless.py (Headless Browser)"]
    TestMethods --> URL["url.py (URL Validation)"]
    TestMethods --> Sub["sub.py (Subdomain Check)"]
    
    Method & String & Redirect & API & Alt & Headless & URL & Sub --> Share["Shared State (share.py)"]
```

The test methods include:

| Method | File | Purpose |
|--------|------|---------|
| HTTP Method | `method.py` | Checks HTTP status codes to determine profile existence |
| String Matching | `string_case.py` | Searches response content for specific strings |
| Redirect Analysis | `redirect.py` | Analyzes HTTP redirects for profile verification |
| API Integration | `api.py` | Makes API requests to verify profile existence |
| Alternative URL | `alt.py` | Tests alternative URL formats |
| Headless Browser | `headless.py` | Uses a browser automation for JavaScript-heavy sites |
| URL Validation | `url.py` | Validates URL structure for profile verification |
| Subdomain Check | `sub.py` | Checks subdomain-based profiles |

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:119-126]()

## 5. Shared State

The `share.py` module maintains global state information that is shared across all components. This includes:

```python
found = []      # List of successfully found profiles
timedout = []   # List of requests that timed out
errors = []     # List of requests that resulted in errors
COUNTER = 0     # Counter for tracking progress
LOG_FILE_PATH = ''  # Path to the log file
```

This shared state allows different components to update and access collective information about the search process.

Sources: [src/nexfil/share.py:1-6](), [src/nexfil/cli.py:127](), [src/nexfil/cli.py:144]()

## 6. Asynchronous Processing

Nexfil uses asynchronous processing to efficiently check multiple websites simultaneously, which is crucial for its performance.

```mermaid
sequenceDiagram
    participant CLI as "CLI Module"
    participant TestMethods as "Test Methods"
    participant Internet as "Internet"
    participant Share as "Shared State"
    
    CLI->>CLI: Parse arguments
    CLI->>CLI: Load URL store
    
    loop For each URL template
        CLI->>+TestMethods: Create task for query()
    end
    
    CLI->>CLI: gather(*tasks)
    
    par Parallel execution
        TestMethods->>Internet: Check URL 1
        TestMethods->>Internet: Check URL 2
        TestMethods->>Internet: Check URL 3
    end
    
    par Process responses
        Internet-->>TestMethods: Response 1
        TestMethods->>Share: Update results
        
        Internet-->>TestMethods: Response 2
        TestMethods->>Share: Update results
        
        Internet-->>TestMethods: Response 3
        TestMethods->>Share: Update results
    end
    
    CLI->>CLI: Display and save results
```

The system leverages Python's `asyncio` and `aiohttp` libraries to:

1. Create asynchronous tasks for each URL to check
2. Execute these tasks in parallel
3. Process results as they become available
4. Update the shared state with findings

Sources: [src/nexfil/cli.py:113-115](), [src/nexfil/cli.py:303-310](), [src/nexfil/cli.py:168-224]()

## 7. Result Handling

Nexfil processes results through several mechanisms:

1. **Real-time Progress Display**: Shows progress as profiles are checked
2. **Results Summary**: Displays total found profiles, timeouts, and errors
3. **Automatic File Export**: Saves results to a timestamped file

### Result Handling Flow:

```mermaid
graph TD
    TestMethods["Test Methods"] --> |"update"| Share["Shared State"]
    Share --> |"provides data for"| Summary["Results Summary"]
    Share --> |"provides data for"| FileExport["File Export"]
    
    FileExport --> OutputFile["Output File"]
    Summary --> Console["Console Output"]
    
    Share --> Found["found[]"]
    Share --> Timedout["timedout[]"]
    Share --> Errors["errors[]"]
```

The output file includes metadata about the search session, including:
- Username(s) searched
- Start and end times
- Statistics (hits, timeouts, errors)
- List of found profile URLs

Sources: [src/nexfil/cli.py:227-366](), [src/nexfil/share.py:1-6]()

## 8. Error Handling and Logging

Nexfil implements comprehensive error handling to manage various failure scenarios:

1. **Try/Except Blocks**: Capture exceptions during processing
2. **Timeout Handling**: Records URLs that time out during checking
3. **Structured Logging**: Writes exceptions to a log file for troubleshooting

This system ensures that individual site failures don't cause the entire process to fail, allowing Nexfil to continue checking other sites even when some encounters errors.

Sources: [src/nexfil/cli.py:213-221](), [src/nexfil/cli.py:367-374](), [src/nexfil/cli.py:50]()

## 9. Component Interactions

The core components interact through a well-defined flow:

```mermaid
graph TD
    User["User Input"] --> CLI["CLI Module"]
    CLI --> |"loads"| URLStore["URL Store"]
    CLI --> |"creates tasks with"| Query["query() Function"]
    
    Query --> |"dispatches to"| TestMethods["Test Methods"]
    TestMethods --> |"update"| Share["Shared State"]
    
    CLI --> |"reads from"| Share
    CLI --> |"generates"| Results["Results Output"]
    Share --> |"provides data for"| Results
```

1. The CLI receives user input (username) and configures the search parameters
2. The URL Store provides templates for sites to check
3. The query function creates asynchronous tasks for each site
4. Test methods execute the checks and update the shared state
5. The CLI reads the final state and generates output

This architecture enables Nexfil to efficiently process hundreds of websites in parallel while maintaining a clean separation of concerns between components.

Sources: [src/nexfil/cli.py:256-311](), [src/nexfil/cli.py:168-224]()

---

# Page: URL Data Store

# URL Data Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/url_store.json](src/nexfil/url_store.json)

</details>



The URL Data Store is a critical component of Nexfil that maintains a comprehensive collection of website templates for searching username profiles across the web. This document explains the structure, usage, and implementation of the URL data store within the Nexfil system.

## Overview

The URL Data Store is implemented as a JSON file that contains templates for hundreds of websites, specifying how to search for and validate user profiles on each platform. Each entry in the store defines:
- A URL pattern for the website
- The test method to use for validation
- Additional data required by the test method

Sources: [src/nexfil/url_store.json:1-1696](), [src/nexfil/cli.py:318-323]()

## Structure and Format

The URL Data Store is structured as a JSON array where each object represents a website to check. The file is located at `src/nexfil/url_store.json` and is included in the package distribution via the MANIFEST.in file.

```mermaid
classDiagram
    class "URLStore" {
        Array of URL Templates
    }
    class "URLTemplate" {
        "url": String with username placeholder
        "test": String or null
        "data": String, Object, or null
    }
    URLStore "1" --> "many" URLTemplate : contains
```

Sources: [src/nexfil/url_store.json:1-10](), [MANIFEST.in:1-3]()

Each URL template in the store follows this format:

```json
{
    "url": "https://github.com/{}",
    "test": null,
    "data": null
}
```

The components of a URL template are:

| Field | Type | Description |
|-------|------|-------------|
| `url` | String | URL template with `{}` as a placeholder for the username |
| `test` | String or null | Test method to use (e.g., "method", "string", "api") |
| `data` | Mixed | Additional data needed for the specific test method |

Sources: [src/nexfil/url_store.json:380-385]()

## URL Pattern Types

The URL Data Store supports multiple ways to incorporate usernames into URL patterns:

1. **Direct Path Integration**: `https://example.com/{}`
2. **Subdomain Format**: `https://{}.example.com/`
3. **Query Parameter**: `https://example.com/search?q={}`

For example, these patterns from the URL store:

```
https://github.com/{}          # Direct path
https://{}.blogspot.com/       # Subdomain
https://namemc.com/search?q={} # Query parameter
```

Sources: [src/nexfil/url_store.json:380-385](), [src/nexfil/url_store.json:111-115](), [src/nexfil/url_store.json:596-601]()

## Test Method Integration

Each URL template specifies a test method that determines how Nexfil validates the existence of a user profile. The testing method is determined by the `test` field and corresponds to specific modules in the codebase.

```mermaid
graph TD
    URLTemplate["URL Template"] --> TestField["test field"]
    TestField --> |"null"| Default["Default HTTP GET"]
    TestField --> |"method"| Method["test_method.py"]
    TestField --> |"string"| String["string_case.py"]
    TestField --> |"redirect"| Redirect["redirect.py"]
    TestField --> |"api"| API["api.py"]
    TestField --> |"alt"| Alt["alt.py"]
    TestField --> |"headless"| Headless["headless.py"]
    TestField --> |"url"| URL["url.py"]
    TestField --> |"subdomain"| Sub["sub.py"]
    
    String --> StringData["data: Error string to match"]
    API --> APIData["data: API endpoint template"]
    Alt --> AltData["data: Alternative URL template"]
    Headless --> HeadlessData["data: XPath selectors object"]
```

Sources: [src/nexfil/cli.py:119-127](), [src/nexfil/url_store.json:22-26](), [src/nexfil/url_store.json:33-39](), [src/nexfil/url_store.json:267-273]()

## Example Test Method Configurations

Different test methods require different types of data in the `data` field:

### String Test Example
```json
{
    "url": "https://robertsspaceindustries.com/citizens/{}",
    "test": "string",
    "data": "404 - Roberts Space Industries"
}
```

### API Test Example
```json
{
    "url": "https://trello.com/{}/activity",
    "test": "api",
    "data": "https://trello.com/1/Members/{}"
}
```

### Headless Browser Test Example
```json
{
    "url": "https://www.alltrails.com/members/{}/lists",
    "test": "headless",
    "data": {
        "found": "/html/body/div[1]/div[4]/div/div[3]/div/div/div/div[1]/article/div[2]/div/div/div[2]/a/div[contains(text(), 'favorites')]",
        "not_found": "/html/body/div[1]/div[4]/div/div/div[2]/div[contains(text(), 'end of the trail')]"
    }
}
```

Sources: [src/nexfil/url_store.json:837-841](), [src/nexfil/url_store.json:896-901](), [src/nexfil/url_store.json:33-39]()

## Loading and Processing the URL Store

The URL Data Store is loaded at runtime from the JSON file. The CLI module reads and parses this file, then processes each URL template by applying the username to it.

```mermaid
sequenceDiagram
    participant CLI as "cli.py"
    participant URLStore as "url_store.json"
    participant Query as "query() function"
    participant Methods as "Test Methods"
    
    CLI->>URLStore: "Load URL templates (Lines 318-323)"
    URLStore-->>CLI: "Return JSON array"
    
    loop "For each URL template"
        CLI->>CLI: "Format URL with username (Line 305)"
        CLI->>Query: "Create async task (Lines 308-309)"
        Query->>Methods: "Dispatch to appropriate test method (Lines 174-204)"
        Methods-->>Query: "Return test result"
        Query-->>CLI: "Collect result"
    end
    
    CLI->>CLI: "Gather all results (Line 310)"
```

Sources: [src/nexfil/cli.py:318-323](), [src/nexfil/cli.py:303-310](), [src/nexfil/cli.py:168-224]()

The loading process is handled in the `cli()` function:

```python
wmsg('Loading URLs...')
url_store_path = path.join(path.dirname(__file__), 'url_store.json')
with open(url_store_path, 'r', encoding='utf-8') as url_store:
    raw_data = url_store.read()
    urls_json = loads(raw_data)
smsg(f'{len(urls_json)} URLs Loaded!', '+')
```

The URL templates are then processed in the `main()` function, which creates asynchronous tasks for each URL:

```python
async with aiohttp.ClientSession(...) as session:
    for block in urls_json:
        curr_url = block['url'].format(uname)
        test = block['test']
        data = block['data']
        task = asyncio.create_task(query(session, driver, curr_url, test, data, uname))
        tasks.append(task)
    await asyncio.gather(*tasks)
```

Sources: [src/nexfil/cli.py:318-323](), [src/nexfil/cli.py:303-310]()

## Dispatching to Test Methods

The `query()` function in `cli.py` handles the dispatching of requests to the appropriate test method based on the URL template's `test` field:

```python
async def query(session, browser, url, test, data, uname):
    if USE_PROXY is False:
        proxy_url = ''
    else:
        proxy_url = f'{PROXY_PROTO}://{PROXY_HOST}:{PROXY_PORT}'
    try:
        if test == 'method':
            await test_method(session, USE_PROXY, proxy_url, url)
        elif test == 'string':
            await test_string(session, USE_PROXY, proxy_url, url, data)
        elif test == 'redirect':
            await test_redirect(session, USE_PROXY, proxy_url, url)
        # ...and so on for other test methods
```

Sources: [src/nexfil/cli.py:168-208]()

## System Integration

The URL Data Store is loaded during system initialization and serves as the foundation for Nexfil's profile searching capabilities. It interacts with the core components of the system as follows:

```mermaid
graph TD
    CLI["cli.py (CLI Interface)"] -->|"reads"| URLStore["url_store.json (URL Store)"]
    CLI -->|"calls"| Main["main() function"]
    Main -->|"processes"| URLStore
    Main -->|"creates tasks"| Query["query() function"]
    
    subgraph "Test Methods"
        Method["test_method.py"]
        String["string_case.py"]
        Redirect["redirect.py"]
        API["api.py"]
        Alt["alt.py"]
        Headless["headless.py"]
        URL["url.py"]
        Sub["sub.py"]
    end
    
    Query -->|"dispatches to"| Method
    Query -->|"dispatches to"| String
    Query -->|"dispatches to"| Redirect
    Query -->|"dispatches to"| API
    Query -->|"dispatches to"| Alt
    Query -->|"dispatches to"| Headless
    Query -->|"dispatches to"| URL
    Query -->|"dispatches to"| Sub
    
    Test[("Test Results")] -->|"collected by"| Share["share.py (Shared State)"]
    Method & String & Redirect & API & Alt & Headless & URL & Sub -->|"update"| Share
```

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:303-310](), [src/nexfil/cli.py:318-323]()

## Extending the URL Store

To add new websites to the URL Data Store, you need to add new URL template objects to the `url_store.json` file. This process requires:

1. Determining the URL pattern for the website
2. Selecting the appropriate test method
3. Providing any additional data required by the test method
4. Adding the new object to the JSON array

For detailed information about the different testing methods that can be specified in the URL Data Store, see [URL Testing Methods](#5).

Sources: [src/nexfil/url_store.json:1-1696]()

## Summary

The URL Data Store is a foundational component of Nexfil, providing a structured repository of website templates for user profile detection. Its flexible JSON format accommodates various website structures and testing methods, enabling Nexfil to efficiently search across hundreds of platforms. The system's asynchronous processing of these templates allows for high-performance profile discovery with minimal code duplication.

Sources: [src/nexfil/cli.py:318-323](), [src/nexfil/url_store.json:1-1696](), [MANIFEST.in:1-3]()

---

# Page: URL Testing Methods

# URL Testing Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MANIFEST.in](MANIFEST.in)
- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/url_store.json](src/nexfil/url_store.json)

</details>



This page documents the various testing methods that Nexfil employs to determine if a username exists on different websites. These methods represent different techniques for checking profile existence across hundreds of websites, each with their own unique response patterns and authentication mechanisms.

For specific implementations of each method, see the individual testing method pages ([HTTP Method Testing](#5.1), [String Matching](#5.2), etc.).

## Overview of Testing Methods

Nexfil employs eight distinct testing methods to check for username existence across various platforms. Each method is specialized to handle different website behaviors and response patterns.

```mermaid
flowchart TD
    subgraph "URL Testing Methods"
        UserInput["Username Input"] --> URLTemplate["URL Template + Username"]
        URLTemplate --> TestMethod["Test Method Selection"]
        TestMethod --> |"Standard HTTP"| Method["Method Test"]
        TestMethod --> |"Response contains text"| String["String Match"]
        TestMethod --> |"Follows redirects"| Redirect["Redirect Analysis"]
        TestMethod --> |"Uses API endpoint"| API["API Request"]
        TestMethod --> |"Alternative URL"| Alt["Alt URL Test"]
        TestMethod --> |"JavaScript-heavy site"| Headless["Headless Browser"]
        TestMethod --> |"URL validation"| URL["URL Test"]
        TestMethod --> |"Subdomain check"| Sub["Subdomain Test"]
    end
    
    Method & String & Redirect & API & Alt & Headless & URL & Sub --> Response["Response Analysis"]
    Response --> |"Success"| Found["Profile Found"]
    Response --> |"Failure"| NotFound["Profile Not Found"]
```

Sources: [src/nexfil/cli.py:168-225](), [src/nexfil/url_store.json:1-1696]()

## How Test Methods are Selected

When Nexfil checks a username against a website, it uses the `url_store.json` file to determine which testing method to use. Each entry in this file contains:

1. A URL template with `{}` placeholder for the username
2. A test method identifier
3. Additional data needed for the test

```
{
    "url": "https://github.com/{}",
    "test": null,
    "data": null
}
```

When no test method (`null`) is specified, Nexfil defaults to a simple HTTP request and status code check. For more complex websites, specific test methods are defined along with supporting data.

Sources: [src/nexfil/url_store.json:1-1696](), [src/nexfil/cli.py:304-310]()

## Test Method Registration

Each website in the URL store has a specific test method registered according to how that site behaves when a profile exists or doesn't exist. The table below shows the distribution of test methods across the URL store:

| Test Method | Description | Example Website |
|-------------|-------------|----------------|
| `null` (default) | Basic HTTP request | GitHub, Reddit |
| `method` | HTTP method-based checks | Quora, VK |
| `string` | Response string matching | Medium, Steam |
| `redirect` | Redirect pattern analysis | GitLab, WordPress |
| `api` | API endpoint requests | Docker Hub, Trello |
| `alt` | Alternative URL checking | VirusTotal |
| `headless` | Headless browser automation | Facebook, Instagram |
| `url` | URL validation | Codechef |
| `subdomain` | Subdomain existence check | Booth.pm |

Sources: [src/nexfil/url_store.json:1-1696]()

## Testing Process Flow

The following diagram illustrates how URL testing methods are used in the overall system flow:

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant URLStore as "URL Store"
    participant Processor as "Query Processor"
    participant TestMethod as "Test Method"
    participant Internet as "Website"
    participant ResultCollector as "Result Collection"
    
    CLI->>URLStore: Load URL templates
    loop For each website
        CLI->>Processor: Process URL template with username
        Processor->>TestMethod: Select appropriate test method
        TestMethod->>Internet: Send request using selected method
        Internet-->>TestMethod: Return response
        TestMethod->>TestMethod: Analyze response
        TestMethod->>ResultCollector: Record result
    end
    ResultCollector->>CLI: Return found profiles
```

Sources: [src/nexfil/cli.py:168-225](), [src/nexfil/cli.py:256-311]()

## Implementation Details

### Method Selection Logic

The query function in `cli.py` acts as the dispatcher for different testing methods:

```python
# Simplified version of the dispatch logic
if test == 'method':
    await test_method(session, USE_PROXY, proxy_url, url)
elif test == 'string':
    await test_string(session, USE_PROXY, proxy_url, url, data)
elif test == 'redirect':
    await test_redirect(session, USE_PROXY, proxy_url, url)
...
```

Sources: [src/nexfil/cli.py:174-186]()

### URL Store Structure

The URL store is a JSON file containing an array of objects, each representing a website to check:

```json
[
    {
        "url": "https://website.com/{}",
        "test": "method_name",
        "data": "additional_data_or_object"
    },
    ...
]
```

Sources: [src/nexfil/url_store.json:1-10](), [MANIFEST.in:1-3]()

## Testing Method Relationship to Website Types

Different types of websites require different testing approaches:

| Website Type | Preferred Test Method | Reason |
|--------------|----------------------|--------|
| Static profile pages | Default/null | Simple HTTP status code is sufficient |
| JavaScript-heavy sites | Headless | Need browser rendering to detect profile existence |
| Single-page applications | String | Need to check rendered content for existence indicators |
| REST API services | API | Can directly query the API endpoint |
| Sites with dynamic URLs | Redirect | Need to analyze redirect patterns |
| Services using subdomains | Subdomain | Check if username-based subdomain exists |

Sources: [src/nexfil/url_store.json:1-1696]()

## Data Requirements by Testing Method

Each testing method requires different types of data to work properly:

```mermaid
flowchart TD
    TestMethod["Test Method"] --> Method["method"]
    TestMethod --> String["string"]
    TestMethod --> Redirect["redirect"]
    TestMethod --> API["api"]
    TestMethod --> Alt["alt"]
    TestMethod --> Headless["headless"]
    TestMethod --> URL["url"]
    TestMethod --> Sub["subdomain"]
    
    Method --- MethodData["No additional data"]
    String --- StringData["Error message to check for"]
    Redirect --- RedirectData["No additional data"]
    API --- APIData["API endpoint URL template"]
    Alt --- AltData["Alternative URL template"]
    Headless --- HeadlessData["XPath expressions for found/not found elements"]
    URL --- URLData["No additional data"]
    Sub --- SubData["No additional data"]
```

Sources: [src/nexfil/url_store.json:1-1696]()

## Common Testing Method Patterns

After analyzing the URL store, certain patterns emerge in how different websites are tested:

1. **Social media platforms**: Often use the default method or headless browser testing
2. **Developer platforms**: Frequently use the default method or API testing
3. **Forums/Community sites**: Commonly use string matching
4. **User-generated content sites**: Often use redirect or URL testing
5. **International websites**: May require specialized string matching for non-English error messages

Sources: [src/nexfil/url_store.json:1-1696]()

## Asynchronous Testing Implementation

Nexfil performs the testing operations asynchronously to maximize efficiency:

```mermaid
flowchart LR
    subgraph "Asynchronous Testing"
        URLList["URL List"] --> TaskCreation["Create Tasks"]
        TaskCreation --> |"Task 1"| Task1["Test Website 1"]
        TaskCreation --> |"Task 2"| Task2["Test Website 2"]
        TaskCreation --> |"Task 3"| Task3["Test Website 3"]
        TaskCreation --> |"Task n"| TaskN["Test Website n"]
        Task1 & Task2 & Task3 & TaskN --> Gather["Gather Results"]
    end
```

This allows Nexfil to test hundreds of websites concurrently, significantly reducing the total search time.

Sources: [src/nexfil/cli.py:256-311]()

## Error Handling

Each testing method includes error handling to ensure resilience:

1. **Timeout handling**: Adds URL to the timedout list
2. **Client errors**: Adds URL to the errors list
3. **WebDriver exceptions**: For headless browser tests

All exceptions are logged for troubleshooting.

Sources: [src/nexfil/cli.py:213-221]()

## Adding New Test Methods

To extend Nexfil with a new testing method:

1. Create a new test module with async test function
2. Import the module in cli.py
3. Add a new condition in the query function
4. Update url_store.json entries to use the new test method

For more information on specific test methods, see the individual method documentation pages linked at the beginning of this document.

Sources: [src/nexfil/cli.py:119-127]()

---

# Page: HTTP Method Testing

# HTTP Method Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/method.py](src/nexfil/method.py)

</details>



This document explains how Nexfil implements HTTP Method Testing, one of the primary techniques used to identify user profiles across various websites. HTTP Method Testing is the simplest and most direct approach in Nexfil's arsenal of testing methods. For information about other testing methods, see [URL Testing Methods](#5).

## Purpose and Function

HTTP Method Testing determines if a user profile exists by making a direct HTTP GET request to a formatted URL containing the username and checking if the response status code indicates an existing page. This method is effective for websites that return standard HTTP status codes (like 200 OK for existing profiles and 404 Not Found for non-existent profiles).

```mermaid
flowchart TD
    Start["Start Test"] --> Request["Make HTTP GET Request"]
    Request --> CheckStatus["Check Response Status"]
    CheckStatus --> Decision{"Status != 404?"}
    Decision -->|"Yes"| Success["Profile Found"]
    Decision -->|"No"| Failure["Profile Not Found"]
    Success --> Report["Report URL as Found"]
    Failure --> End["End Test"]
    Report --> End
```

Sources: [src/nexfil/method.py:6-19]()

## Technical Implementation

The HTTP Method Testing functionality is implemented in the `test_method` function within the `method.py` file. This function performs an asynchronous HTTP GET request and determines if a user profile exists based on the response status code.

```mermaid
classDiagram
    class test_method {
        +async test_method(session, use_proxy, proxy_url, url)
        -Make GET request
        -Evaluate response status
        -Report if found
    }
    
    test_method --> clout: "Reports found URL"
    test_method --> log_writer: "Logs errors"
```

Sources: [src/nexfil/method.py:6-19]()

### Core Function Structure

The `test_method` function accepts four parameters:
- `session`: An aiohttp ClientSession object for making HTTP requests
- `use_proxy`: Boolean flag indicating whether to use a proxy
- `proxy_url`: The proxy URL to use if enabled
- `url`: The target URL to test (formatted with the username)

The function performs the following operations:
1. Makes an asynchronous HTTP GET request to the target URL
2. Checks if the response status is not 404
3. If the status is not 404, reports the URL as a found profile
4. Handles and logs any exceptions that occur during the request

Sources: [src/nexfil/method.py:6-19]()

### Error Handling

The function includes robust error handling for:
- Timeout exceptions: When the request takes too long to complete
- General exceptions: For any other issues that might occur during the request

All exceptions are logged to the application's log file via the `log_writer` function.

Sources: [src/nexfil/method.py:16-19]()

## Integration with the CLI

The HTTP Method Testing functionality is integrated into Nexfil's command-line interface through the `query` function in `cli.py`. This function serves as a dispatcher that routes requests to the appropriate testing method based on the website configuration.

```mermaid
sequenceDiagram
    participant CLI as "Main CLI (cli.py)"
    participant Query as "query Function"
    participant Method as "test_method Function"
    participant Network as "Internet"
    participant Output as "Result Collector"
    
    CLI->>Query: "Call with URL and test='method'"
    Query->>Method: "Pass session, proxy settings, URL"
    Method->>Network: "Make GET request"
    Network-->>Method: "Return response"
    Method->>Method: "Check if status != 404"
    Method->>Output: "Report as found if applicable"
    Method-->>Query: "Return control"
    Query-->>CLI: "Continue to next URL"
```

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/method.py:6-19]()

### Primary and Fallback Usage

HTTP Method Testing is used in two scenarios within Nexfil:

1. **Primary Test**: When a website in the URL store specifies `"test": "method"`, indicating that this is the preferred testing method for that site.
   ```
   if test == 'method':
       await test_method(session, USE_PROXY, proxy_url, url)
   ```

2. **Fallback Test**: When an initial HEAD request returns a 404 status but the website might still respond to GET requests.
   ```
   elif response.status == 404 and test == 'method':
       await test_method(session, USE_PROXY, proxy_url, url)
   ```

Sources: [src/nexfil/cli.py:175-176](), [src/nexfil/cli.py:207-208]()

## Proxy Support

HTTP Method Testing fully supports proxy configuration, enhancing privacy and allowing users to bypass certain restrictions. When proxies are enabled:

1. The CLI parses proxy settings from command line arguments:
   - Protocol (http/https)
   - Host
   - Port

2. The `test_method` function uses these settings when making HTTP requests:
   ```python
   if use_proxy is True:
       response = await session.get(url, proxy=proxy_url, allow_redirects=True)
   else:
       response = await session.get(url, allow_redirects=True)
   ```

Sources: [src/nexfil/cli.py:42-45](), [src/nexfil/method.py:8-11]()

## Advantages and Limitations

### Advantages
- **Simplicity**: Straightforward implementation with minimal complexity
- **Speed**: Faster than more complex methods like headless browser testing
- **Wide Support**: Works on many websites that use standard HTTP status codes

### Limitations
- **Limited Accuracy**: Some websites may return non-404 status codes even for non-existent profiles
- **No Content Analysis**: Cannot analyze page content to verify if a profile truly exists
- **Detection Risk**: Simple HTTP requests may be easier for websites to detect and block

For websites requiring more sophisticated testing approaches, Nexfil offers other methods like [String Matching](#5.2) or [Headless Browser Automation](#5.6).

## Usage in the URL Store

Websites in Nexfil's URL store are configured to use HTTP Method Testing by setting the `"test"` property to `"method"` in their JSON definition:

```json
{
  "url": "https://example.com/users/{}", 
  "test": "method",
  "data": null
}
```

The URL contains a placeholder (`{}`) that gets replaced with the username during testing.

Sources: [src/nexfil/cli.py:319-323]()

## Summary Table: HTTP Method Testing vs. Other Methods

| Aspect | HTTP Method Testing | String Matching | Headless Browser |
|--------|---------------------|-----------------|------------------|
| Implementation | `test_method` in method.py | `test_string` in string_case.py | `test_driver` in headless.py |
| Primary Check | Response status code | Content string matching | DOM elements |
| Speed | Fast | Moderate | Slow |
| Complexity | Low | Medium | High |
| Accuracy | Moderate | High | Very High |
| Resource Usage | Low | Medium | High |

Sources: [src/nexfil/cli.py:168-224]()

---

# Page: String Matching

# String Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/string_case.py](src/nexfil/string_case.py)

</details>



## Purpose and Scope

This document details Nexfil's string matching mechanism, one of several testing methods used to verify the existence of user profiles across websites. String matching works by examining HTTP response content for the presence or absence of specific text patterns that indicate whether a profile exists.

For information about other testing methods, see [URL Testing Methods](#5) for an overview, [HTTP Method Testing](#5.1) for status code verification, and [Redirect Analysis](#5.3) for redirect-based verification.

## Overview

String matching is implemented as a specialized test that allows Nexfil to determine profile existence based on text content rather than just HTTP status codes. This is particularly useful for websites where a 200 OK status is returned regardless of whether a profile exists, but the page content differs.

```mermaid
flowchart TD
    A["CLI Interface"] --> |"dispatches to"| B["test_string()"]
    B --> C{"Make HTTP GET Request"}
    C --> |"Response received"| D{"Check status code"}
    D --> |"404"| E["Profile doesn't exist"]
    D --> |"200, 400, 405, etc."| F{"Check for string in response"}
    F --> |"String NOT found"| G["Profile exists!"]
    F --> |"String found"| H["Profile doesn't exist"]
    C --> |"Timeout/Error"| I["Log error"]
```

Sources: [src/nexfil/string_case.py:7-25](), [src/nexfil/cli.py:176-177]()

## Implementation Details

The string matching test works on an inverse logic principle - it looks for the absence of a specific string that would typically appear on a "not found" page. When this string is absent, it indicates the profile exists.

### Core Function

The `test_string()` function implements the string matching logic:

```mermaid
sequenceDiagram
    participant C as "CLI (query function)"
    participant S as "test_string function"
    participant H as "HTTP Session"
    participant P as "Printer (clout)"
    participant L as "Logger"
    
    C->>S: "Call with URL, search string"
    S->>H: "GET request to URL"
    H-->>S: "Return HTTP response"
    
    alt Status code is 404
        S->>S: "Do nothing (profile doesn't exist)"
    else Status code is acceptable (200, 400, 405, etc.)
        S->>S: "Extract response body text"
        
        alt String NOT found in response
            S->>P: "Report URL as found"
        end
    else Other status codes
        S->>L: "Log unexpected status"
    end
    
    alt Exception occurs
        S->>L: "Log error"
    end
```

Sources: [src/nexfil/string_case.py:8-25]()

### String Matching Process

1. A GET request is sent to the target URL with the username inserted
2. If the response has status code 404, the profile doesn't exist
3. If the response has a valid status code (200, 400, 405, 410, 418, 500, 503), the function checks the content
4. **Key logic**: If the specified string is **NOT** found in the response body, the profile is considered to exist
5. The URL is then reported as a "found" profile using the `clout()` function

Sources: [src/nexfil/string_case.py:8-25]()

### Accept HTTP Status Codes

The string matching test accepts the following HTTP status codes as valid for further content analysis:

| Status Code | Description |
|-------------|-------------|
| 200         | OK          |
| 400         | Bad Request |
| 405         | Method Not Allowed |
| 410         | Gone        |
| 418         | I'm a teapot |
| 500         | Server Error |
| 503         | Service Unavailable |

Sources: [src/nexfil/string_case.py:5]()

## Integration with Nexfil System

### Dispatch Mechanism

String matching is invoked by the main CLI system when processing URLs from the URL store. The dispatch happens in the `query()` function:

```mermaid
graph TD
    A["CLI main()"] --> B["query()"]
    B --> C{"Test type?"}
    C --> |"string"| D["test_string()"]
    C --> |"method"| E["test_method()"]
    C --> |"redirect"| F["test_redirect()"]
    C --> |"api"| G["test_api()"]
    C --> |"alt"| H["test_alt()"]
    C --> |"headless"| I["test_driver()"]
    C --> |"url"| J["test_url()"]
    C --> |"subdomain"| K["test_sub()"]
    
    D --> L["Result Collector"]
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [src/nexfil/cli.py:168-224]()

### URL Store Configuration

The URL store contains entries for websites that should be tested using string matching. Each entry specifies:
- The URL template (with `{}` placeholder for username)
- `test` value set to "string"
- `data` value containing the string to search for

When a URL is configured to use string matching, the system:
1. Replaces `{}` in the URL with the username
2. Makes a GET request to the URL
3. Searches for the specified string in the response body
4. Reports a profile if the string is not found

Sources: [src/nexfil/cli.py:303-310]()

## Error Handling

The string matching component implements error handling for:

1. **Timeout errors**: When the request times out (controlled by global timeout setting)
2. **General exceptions**: Any other exceptions that occur during the request or processing

All errors are logged to the exceptions log file using the `log_writer()` function, which maintains a record of all issues encountered during execution.

Sources: [src/nexfil/string_case.py:22-25](), [src/nexfil/cli.py:214-221]()

## Use Case Example

### Finding profiles where "User not found" text is absent

```mermaid
flowchart LR
    A["Website that returns 200"] --> |"User doesn't exist"| B["Response contains: 'User not found'"]
    A --> |"User exists"| C["Response doesn't contain: 'User not found'"]
    
    D["String Matcher"] --> |"Tests for"| E["Absence of 'User not found'"]
    E --> |"String absent"| F["Profile exists - add to found list"]
    E --> |"String present"| G["Profile doesn't exist - skip"]
```

In this example, the string matcher is configured to look for "User not found" text. When this text is absent from a response, it indicates a valid profile has been found.

Sources: [src/nexfil/string_case.py:20-21]()

## Performance Considerations

String matching requires downloading and parsing the entire response body, which can be more resource-intensive than other methods like status code checking. However, it provides greater accuracy for sites that don't use status codes to indicate profile existence.

The asynchronous implementation in Nexfil ensures that string matching tests can be performed efficiently on multiple sites simultaneously, minimizing the overall impact on performance.

Sources: [src/nexfil/cli.py:303-310]()

---

# Page: Redirect Analysis

# Redirect Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/redirect.py](src/nexfil/redirect.py)

</details>



This page documents Nexfil's redirect analysis capability, one of several testing methods used to identify user profiles across websites. Redirect analysis works by examining HTTP redirect behavior to determine whether a username exists on a particular platform. For information about other testing approaches like string matching or HTTP method testing, see [HTTP Method Testing](#5.1) and [String Matching](#5.2).

## Overview

Redirect analysis leverages a common web pattern where non-existent profiles often redirect to error pages or search pages, while existing profiles either don't redirect or redirect to a canonicalized version of the same URL. By examining this behavior, Nexfil can determine the existence of profiles without needing to parse page content.

```mermaid
flowchart TD
    A["User provides username"] --> B["CLI constructs URL with username"]
    B --> C["test_redirect function called"]
    C --> D["HTTP GET request with allow_redirects=False"]
    D --> E{"Check response for Location header"}
    E -->|"Location header exists"| F{"Compare Location with original URL"}
    F -->|"Same URL"| G["Profile exists (self-redirect)"]
    F -->|"Different URL"| H["Profile likely doesn't exist"]
    E -->|"No Location header"| I["Profile exists (no redirect)"]
    G & I --> J["Add to found profiles list"]
```

Sources: [src/nexfil/redirect.py:1-26](), [src/nexfil/cli.py:168-224]()

## Implementation Details

The redirect analysis functionality is implemented in the `test_redirect` function within the `redirect.py` file. This function:

1. Makes a GET request to the target URL without following redirects
2. Examines the response headers for a `Location` header
3. Determines if a profile exists based on the presence and value of this header

### Function Parameters

The `test_redirect` function accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| session | aiohttp.ClientSession | HTTP session for making requests |
| use_proxy | bool | Flag indicating whether to use a proxy |
| proxy_url | str | URL of the proxy to use if `use_proxy` is True |
| url | str | Target URL to test (with username already inserted) |

Sources: [src/nexfil/redirect.py:6-7]()

### Core Logic

```mermaid
sequenceDiagram
    participant "CLI" as cli
    participant "test_redirect()" as redirect
    participant "HTTP Server" as server
    participant "clout()" as output

    cli->>redirect: Call with session, proxy settings, URL
    redirect->>server: GET request (allow_redirects=False)
    server-->>redirect: HTTP response
    alt Location header exists
        redirect->>redirect: Compare Location with original URL
        alt Same URL (self-redirect)
            redirect->>output: Report URL as found
        else Different URL (redirecting elsewhere)
            redirect->>redirect: Do nothing (profile not found)
        end
    else No Location header
        redirect->>output: Report URL as found
    end
```

Sources: [src/nexfil/redirect.py:6-26]()

## Technical Implementation

The redirect test function performs an HTTP GET request with `allow_redirects=False`, which instructs the HTTP client not to automatically follow redirects. This allows the function to examine the raw redirect response.

### Key Code Snippet

The core decision logic in the `test_redirect` function:

```python
# Check if the response contains a Location header
try:
    location = response.headers['Location']
    if url != location:
        pass  # Different location - likely not a profile
    else:
        await clout(url)  # Same location - profile exists
except KeyError:
    await clout(url)  # No Location header - profile exists
```

Sources: [src/nexfil/redirect.py:18-25]()

### Error Handling

The function implements comprehensive error handling for network and timeout issues:

1. Timeout exceptions: Logged and the function returns
2. Other exceptions: Logged and the function returns
3. Missing Location header: Treated as a positive detection

Sources: [src/nexfil/redirect.py:12-17]()

## Integration with Nexfil System

The redirect analysis is one of several testing methods available in Nexfil. It's integrated into the system via the main `query` function in `cli.py`.

```mermaid
graph TD
    subgraph "cli.py"
        C["query() function"]
    end
    
    subgraph "Test Methods"
        M["method.py: test_method()"]
        S["string_case.py: test_string()"]
        R["redirect.py: test_redirect()"]
        A["api.py: test_api()"]
        AL["alt.py: test_alt()"]
        H["headless.py: test_driver()"]
        U["url.py: test_url()"]
        SU["sub.py: test_sub()"]
    end
    
    C -->|"test='redirect'"| R
    C -->|"test='method'"| M
    C -->|"test='string'"| S
    C -->|"test='api'"| A
    C -->|"test='alt'"| AL
    C -->|"test='headless'"| H
    C -->|"test='url'"| U
    C -->|"test='subdomain'"| SU
    
    R -->|"reports results"| P["printer.py: clout()"]
```

Sources: [src/nexfil/cli.py:168-180]()

### Usage in URL Store

Websites that utilize the redirect testing method have a JSON entry in the URL store with `"test": "redirect"`. When Nexfil processes these entries, it routes the testing to the `test_redirect` function.

## When to Use Redirect Analysis

Redirect analysis is particularly effective for websites that:

1. Return HTTP 3xx status codes for non-existent profiles
2. Use different redirect behaviors for existing vs. non-existing users
3. Have simple redirect logic that doesn't require JavaScript processing

## Advantages and Limitations

### Advantages
- Fast and efficient (doesn't require downloading or parsing page content)
- Works well with websites implementing clean HTTP redirect patterns
- Minimal network bandwidth usage

### Limitations
- May not work with sites using JavaScript-based redirects
- Can produce false positives if site redirect behavior changes
- Some websites might implement more complex redirect patterns

## Conclusion

Redirect analysis provides Nexfil with a lightweight, efficient mechanism for detecting user profiles. By examining how websites handle redirects for existing versus non-existent profiles, Nexfil can quickly determine username existence without downloading full page content or performing complex parsing operations.

Sources: [src/nexfil/redirect.py:1-26](), [src/nexfil/cli.py:168-180]()

---

# Page: API Integration

# API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/api.py](src/nexfil/api.py)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



This page documents the API integration mechanism within Nexfil that enables the tool to identify user profiles by making direct API requests to various platforms.

## Purpose and Scope

The API testing method allows Nexfil to send requests to website APIs and analyze JSON responses to determine if a username exists on a platform. This approach is particularly effective for websites that provide structured API endpoints for user data retrieval, which may not be detectable through standard HTTP method testing or string matching.

For information about other testing methods implemented in Nexfil, see:
- [HTTP Method Testing](#5.1)
- [String Matching](#5.2) 
- [Redirect Analysis](#5.3)

## Implementation Overview

The API testing functionality is primarily implemented in the `test_api` function within the `api.py` module. This function handles sending requests to API endpoints and analyzing the returned JSON data for evidence of existing user profiles.

```mermaid
flowchart TD
    A["test_api function"] --> B["Make GET request to API endpoint"]
    B --> C["Parse JSON response"]
    C --> D["Check specific fields for user data"]
    D --> E{"User data found?"}
    E -->|"Yes"| F["Call clout to mark URL as found"]
    E -->|"No"| G["Return without action"]
```

Sources: [src/nexfil/api.py:6-34]()

## Core API Testing Function

The `test_api` function accepts several parameters:
- `session`: An aiohttp client session for making HTTP requests
- `use_proxy`: Boolean flag indicating whether to use a proxy
- `proxy_url`: The proxy URL to use if enabled
- `url`: The target URL to report if found
- `endpoint`: The actual API endpoint to query, formatted with the username

```mermaid
sequenceDiagram
    participant CLI as "query function (cli.py)"
    participant API as "test_api function (api.py)"
    participant Web as "Web API Endpoint"
    participant Printer as "clout function (printer.py)"
    
    CLI->>API: Call test_api with formatted endpoint
    Note over API: Check if proxy is enabled
    alt use_proxy == True
        API->>Web: GET request with proxy
    else use_proxy == False
        API->>Web: Direct GET request
    end
    Web-->>API: Return JSON response
    API->>API: Parse JSON (loads function)
    Note over API: Check fields: results, users, username
    alt User data found in response
        API->>Printer: Call clout to mark URL as found
    else No user data found
        API->>CLI: Return without action
    end
```

Sources: [src/nexfil/api.py:6-34](), [src/nexfil/cli.py:180-182]()

## API Response Analysis

The `test_api` function uses a specific algorithm to analyze JSON responses and determine if a user exists:

1. It first checks if the HTTP status code is not 404
2. It then parses the JSON response
3. It checks for the presence of data in the following fields:
   - `results`: Often used for search results or user collections
   - `users`: Commonly contains user information in many APIs
   - `username`: Directly contains username data

If any of these fields exist and contain non-empty data, the function considers this evidence that the user exists on the platform.

```mermaid
flowchart TD
    A["Receive API response"] --> B{"Status code != 404?"}
    B -->|"No"| C["Return (not found)"]
    B -->|"Yes"| D["Parse JSON response"]
    D --> E{"JSON response empty?"}
    E -->|"Yes"| C
    E -->|"No"| F["Check key fields"]
    F --> G{"Check 'results' field"}
    G -->|"Exists and not empty"| H["Mark as found (call clout)"]
    G -->|"Empty or doesn't exist"| I{"Check 'users' field"}
    I -->|"Exists and not empty"| H
    I -->|"Empty or doesn't exist"| J{"Check 'username' field"}
    J -->|"Exists and not empty"| H
    J -->|"Empty or doesn't exist"| C
```

Sources: [src/nexfil/api.py:12-31]()

## Integration with Main Workflow

The API testing is integrated into Nexfil's core workflow through the `query` function in `cli.py`, which dispatches different types of tests based on the configuration in the URL store:

```mermaid
flowchart TD
    A["main function (cli.py)"] --> B["Load URL templates from url_store.json"]
    B --> C["Create tasks for each URL template"]
    C --> D["query function (cli.py)"]
    D --> E{"What test type?"}
    E -->|"method"| F["test_method"]
    E -->|"string"| G["test_string"]
    E -->|"redirect"| H["test_redirect"]
    E -->|"api"| I["Format API endpoint with username"]
    I --> J["test_api"]
    E -->|"alt"| K["test_alt"]
    E -->|"headless"| L["test_driver"]
    E -->|"url"| M["test_url"]
    E -->|"subdomain"| N["test_sub"]
    J & F & G & H & K & L & M & N --> O["Update counter and show progress"]
```

When an API test is triggered:
1. The `query` function formats the API endpoint with the target username: `data = data.format(uname)`
2. It then calls `test_api` with the formatted endpoint
3. API results are collected and displayed to the user

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:180-182]()

## Proxy Support

The API testing module supports using proxy servers for requests, which is essential for:
- Avoiding rate limiting
- Accessing geo-restricted APIs
- Maintaining anonymity during reconnaissance

The proxy configuration is handled at the CLI level and passed to the `test_api` function:

```mermaid
flowchart TD
    A["CLI arguments"] --> B["PROXY_PROTO, PROXY_HOST, PROXY_PORT"]
    B --> C{"USE_PROXY == True?"}
    C -->|"Yes"| D["Construct proxy_url string"]
    C -->|"No"| E["Set proxy_url to empty string"]
    D & E --> F["Pass proxy settings to test_api"]
    F --> G{"use_proxy parameter in test_api"}
    G -->|"True"| H["Make request with proxy"]
    G -->|"False"| I["Make direct request"]
```

Sources: [src/nexfil/cli.py:169-172](), [src/nexfil/api.py:8-11]()

## Error Handling

The API testing module implements comprehensive error handling to manage:
- Network connection failures
- Malformed JSON responses
- API throttling or blocking

All exceptions encountered during API testing are caught and logged using the `log_writer` function:

```python
except Exception as exc:
    log_writer(f'api.py, {exc}, {url}')
    return
```

This ensures that errors with individual API endpoints don't disrupt the overall scanning process.

Sources: [src/nexfil/api.py:32-34]()

## Example URL Store Entry

A typical URL store entry for API testing would look like:

```json
{
  "url": "https://example.com/user/{0}",
  "test": "api",
  "data": "https://api.example.com/users?username={0}"
}
```

Where:
- `url`: The profile URL to report if found
- `test`: Specifies that this is an API test
- `data`: The API endpoint template with `{0}` as a placeholder for the username

When processing this entry, Nexfil would:
1. Replace `{0}` in the `data` field with the target username
2. Send a GET request to the resulting API endpoint
3. Analyze the JSON response for user data
4. If found, report the formatted `url` as a match

Sources: [src/nexfil/cli.py:180-182]()

## Performance Considerations

API testing is generally more resource-intensive than simple HTTP method tests, but can provide more reliable results for platforms with complex user verification flows. The asynchronous implementation in Nexfil (using aiohttp) allows for efficient parallel processing of multiple API requests.

Sources: [src/nexfil/cli.py:303-310]()

---

# Page: Alternative URL Testing

# Alternative URL Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/alt.py](src/nexfil/alt.py)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



Alternative URL Testing is a specialized mechanism in Nexfil that verifies the existence of user profiles by checking alternative endpoints or URLs rather than directly testing the main profile URL. This approach is particularly valuable when a website's main profile page doesn't provide a reliable way to determine if a username exists, but an alternative URL (such as an API endpoint) can provide this confirmation.

For information about other testing methods in Nexfil, see [HTTP Method Testing](#5.1), [String Matching](#5.2), or [API Integration](#5.4).

## How Alternative URL Testing Works

In Alternative URL Testing, Nexfil makes a request to an alternative URL (typically an API endpoint or backend service) that can confirm whether the username exists. If this alternative URL returns a 200 status code, the original profile URL is considered "found" and reported to the user.

Diagram: Alternative URL Testing Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Nexfil as "Nexfil System"
    participant URL_Store as "URL Store"
    participant HTTP_Client as "HTTP Client"
    participant Website as "Target Website"
    
    User->>Nexfil: Provide username
    Nexfil->>URL_Store: Load URL configurations
    URL_Store-->>Nexfil: Return URLs with "alt" test type
    
    loop For each alt test URL
        Nexfil->>Nexfil: Format alternative URL with username
        Nexfil->>HTTP_Client: Request alternative URL
        HTTP_Client->>Website: GET alternative URL
        Website-->>HTTP_Client: Return response
        
        alt Response Status = 200
            HTTP_Client-->>Nexfil: Profile exists
            Nexfil->>Nexfil: Add original URL to found list
        else Response Status != 200
            HTTP_Client-->>Nexfil: Profile doesn't exist
        end
    end
    
    Nexfil->>User: Display found profiles
```

Sources: [src/nexfil/alt.py:5-16](), [src/nexfil/cli.py:183-185]()

## Implementation Details

The Alternative URL Testing functionality is implemented through the `test_alt` function in `alt.py`. This function checks if a given alternative URL returns a 200 status code, and if so, reports the original URL as "found."

Diagram: Component Architecture

```mermaid
graph TD
    CLI["cli.py: query()"] --> |"calls"| AltTester["alt.py: test_alt()"]
    CLI --> |"loads"| URLStore[("url_store.json")]
    URLStore --> |"provides"| URLConfig["URL Configuration"]
    URLConfig --> |"specifies"| TestType["test: 'alt'"]
    URLConfig --> |"provides"| OriginalURL["url: Original URL"]
    URLConfig --> |"provides"| AltURLTemplate["data: Alternative URL Template"]
    
    AltTester --> |"makes request to"| AltURL["Formatted Alternative URL"]
    AltURL --> |"on status 200"| Success["Success: Original URL Added to Found List"]
    AltURL --> |"on status !200"| Failure["Failure: No Action"]
    
    AltTester --> |"calls on success"| Printer["printer.py: clout()"]
    AltTester --> |"logs errors to"| Logger["write_log.py: log_writer()"]
```

Sources: [src/nexfil/alt.py:5-16](), [src/nexfil/cli.py:183-185]()

### The `test_alt` Function

The core of Alternative URL Testing is the `test_alt` function in `alt.py`:

```python
async def test_alt(session, use_proxy, proxy_url, url, alt_url):
    try:
        if use_proxy is True:
            response = await session.get(alt_url, proxy=proxy_url, allow_redirects=False)
        else:
            response = await session.get(alt_url, allow_redirects=False)
        if response.status != 200:
            pass
        else:
            await clout(url)
    except Exception as exc:
        log_writer(f'alt.py, {exc}, {url}')
```

This function:
1. Makes a GET request to the alternative URL
2. Does not follow redirects (`allow_redirects=False`)
3. Checks if the response status is 200
4. If the status is 200, calls `clout()` to output the original URL as a match
5. Logs any exceptions to the log file

Sources: [src/nexfil/alt.py:5-16]()

### Integration in the Query Flow

Alternative URL Testing is integrated into the main query processing flow in `cli.py`:

```python
elif test == 'alt':
    data = data.format(uname)
    await test_alt(session, USE_PROXY, proxy_url, url, data)
```

When processing a URL with test type "alt":
1. The system formats the data field (containing the alternative URL template) with the username
2. It calls the `test_alt` function with the original URL and the formatted alternative URL

Sources: [src/nexfil/cli.py:183-185]()

## URL Store Configuration

URLs to be tested with Alternative URL Testing are configured in the `url_store.json` file with the following structure:

```json
{
  "url": "https://website.com/{}/",
  "test": "alt",
  "data": "https://api.website.com/users/{}"
}
```

Where:
- `url`: The primary URL pattern with a placeholder (`{}`) for the username
- `test`: The value "alt" indicates that this URL should be tested using Alternative URL Testing
- `data`: The alternative URL pattern to check, which is formatted with the username

Sources: [src/nexfil/cli.py:183-185]()

## Process Flow

The process flow for Alternative URL Testing is straightforward:

Diagram: Process Flow

```mermaid
flowchart TD
    start["Start"] --> loadURLStore["Load URL Store"]
    loadURLStore --> filterAltURLs["Filter URLs with test='alt'"]
    filterAltURLs --> loopStart["For each URL configuration"]
    
    loopStart --> formatURLs["Format Original and Alt URLs with username"]
    formatURLs --> makeRequest["Make GET Request to Alt URL"]
    
    makeRequest --> checkStatus{"Status = 200?"}
    checkStatus -->|"Yes"| addToFound["Add Original URL to Found List"]
    checkStatus -->|"No"| continue["Continue to Next URL"]
    
    addToFound --> continue
    continue --> loopCheck{"More URLs?"}
    loopCheck -->|"Yes"| loopStart
    loopCheck -->|"No"| finish["End"]
```

Sources: [src/nexfil/cli.py:169-224](), [src/nexfil/alt.py:5-16]()

## Use Cases

Alternative URL Testing is particularly useful in the following scenarios:

### 1. API Endpoints for Profile Verification

Some websites provide API endpoints that can verify the existence of a user profile more reliably than checking the profile page directly:

| Original URL | Alternative URL |
|--------------|------------------|
| `https://example.com/profile/{}` | `https://api.example.com/users/check/{}` |

### 2. Backend Services

Some platforms use separate backend services for user data that can be checked:

| Original URL | Alternative URL |
|--------------|------------------|
| `https://social.example.com/{}` | `https://user-service.example.com/profiles/{}/exists` |

### 3. Alternative Profile Formats

Some sites may have multiple URL formats for accessing the same profile:

| Original URL | Alternative URL |
|--------------|------------------|
| `https://example.com/users/{}` | `https://example.com/u/{}/info` |

Sources: [src/nexfil/alt.py:5-16]()

## Technical Considerations

When using Alternative URL Testing, several technical aspects should be noted:

### 1. No Redirect Following

The implementation uses `allow_redirects=False` when making HTTP requests, meaning it doesn't follow redirects. This is intentional as the test is looking specifically for a 200 status code from the alternative URL.

### 2. Simple Status Code Check

Unlike other testing methods in Nexfil, Alternative URL Testing only checks for a 200 status code and doesn't analyze the response body. This makes it less flexible but faster than methods that parse response content.

### 3. Error Handling

Exceptions encountered during the request are logged but don't halt the overall process, ensuring a failure in one test doesn't stop the entire scan.

### 4. Proxy Support

Alternative URL Testing supports proxy configuration, allowing requests to be routed through a proxy server, which can help avoid rate limiting or access region-restricted services.

Sources: [src/nexfil/alt.py:5-16](), [src/nexfil/cli.py:183-185]()

## Advantages and Limitations

### Advantages

- **Simplicity**: The implementation is straightforward, focusing only on status code checking
- **Efficiency**: By checking only status codes without parsing content, this method is computationally efficient
- **Reliability for API-based sites**: For sites with well-defined API endpoints, this method can produce reliable results

### Limitations

- **Limited to 200 Status Codes**: Only identifies profiles based on a 200 status code
- **No Content Analysis**: Doesn't analyze response content for additional verification
- **No Redirect Following**: May miss matches if the alternative URL redirects to a success page

Sources: [src/nexfil/alt.py:5-16]()

Alternative URL Testing is one of several methods Nexfil employs to find user profiles across the web. It complements other testing strategies to provide comprehensive username lookup capabilities.

---

# Page: Headless Browser Automation

# Headless Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/headless.py](src/nexfil/headless.py)

</details>



## Purpose and Scope

This document details how Nexfil uses headless browser automation to identify user profiles on websites that require JavaScript execution or have complex client-side rendering. Unlike simpler testing methods which rely on HTTP requests (see [HTTP Method Testing](#5.1) and [String Matching](#5.2)), the headless browser approach enables Nexfil to interact with websites that:

1. Rely heavily on JavaScript for content rendering
2. Implement Cloudflare or similar protection mechanisms
3. Have complex DOM structures that need to be traversed
4. Require browser automation to determine profile existence

Sources: [src/nexfil/headless.py:1-47](), [src/nexfil/cli.py:280-302]()

## System Architecture

The headless browser component is one of several testing methods used by Nexfil's URL testing system. Below is a diagram showing how it integrates with the overall system:

### Headless Browser Integration in Nexfil

```mermaid
graph TD
    subgraph "CLI Processing"
        cli["cli.py::cli()"]
        main["cli.py::main()"]
        query["cli.py::query()"]
    end
    
    subgraph "Headless Browser Subsystem"
        driver_init["Initialize Chrome Driver\n(undetected_chromedriver)"]
        test_driver["headless.py::test_driver()"]
        selenium["Selenium WebDriverWait"]
        xpath["XPath Element Detection"]
    end
    
    subgraph "Result Processing"
        clout["printer.py::clout()\nOutput Found Profile"]
        log_writer["write_log.py::log_writer()\nLog Errors"]
    end
    
    cli --> main
    main --> driver_init
    main --> query
    query -- "test == 'headless'" --> test_driver
    driver_init --> test_driver
    test_driver --> selenium
    selenium --> xpath
    xpath -- "Found" --> clout
    xpath -- "Error" --> log_writer
```

Sources: [src/nexfil/cli.py:169-224](), [src/nexfil/headless.py:9-47]()

## Chrome Driver Initialization

Nexfil initializes a headless Chrome browser using the `undetected_chromedriver` package, which helps bypass anti-bot measures on modern websites.

```mermaid
flowchart TD
    A["Start Driver Initialization"] --> B{"Import undetected_chromedriver"}
    
    B -- "Success" --> C["Create ChromeOptions"]
    B -- "Failure" --> D["Set driver = False\nLog 'ModuleNotFoundError'"]
    
    C --> E["Add '--headless' argument"]
    E --> F{"Proxy configured?"}
    
    F -- "Yes" --> G["Add proxy settings"]
    F -- "No" --> H["Continue without proxy"]
    
    G --> I["Set pageLoadStrategy = 'eager'"]
    H --> I
    
    I --> J["Initialize Chrome driver"]
    J -- "Success" --> K["Return driver object"]
    J -- "Failure" --> L["Set driver = False\nLog 'TypeError'"]
    
    D --> M["End: Some sites will be skipped"]
    L --> M
    K --> N["End: Driver Ready"]
```

The driver initialization process includes several fallback mechanisms to handle cases where:
- The `undetected_chromedriver` module is not installed
- Chrome browser is not found on the system
- Proxy settings need to be applied

Sources: [src/nexfil/cli.py:280-302]()

## Element Detection Process

The headless browser testing method works by looking for specific XPath patterns in the DOM to determine if a profile exists.

### Testing Process Flow

```mermaid
sequenceDiagram
    participant query as "cli.py::query()"
    participant driver as "Chrome Driver"
    participant test_driver as "headless.py::test_driver()"
    participant WebDriverWait as "Selenium WebDriverWait"
    participant clout as "printer.py::clout()"
    participant log_writer as "write_log.py::log_writer()"
    
    query ->> driver: driver.get(url)
    query ->> test_driver: test_driver(driver, url, data, timeout)
    
    test_driver ->> test_driver: Check for Cloudflare protection
    
    alt Cloudflare protection detected
        test_driver ->> WebDriverWait: Wait for elements with timeout
        
        alt Element found
            WebDriverWait -->> test_driver: Return matched element
            test_driver ->> test_driver: Check if 'found' element exists
            
            alt Found element exists
                test_driver ->> clout: Report profile found
            end
        else Timeout occurred
            WebDriverWait -->> test_driver: TimeoutException
            test_driver ->> test_driver: Check for Cloudflare Ray ID
            test_driver ->> log_writer: Log "Cloudflare bypass failed" or "Timed out"
        end
    else Normal page
        test_driver ->> WebDriverWait: Wait for elements with timeout
        
        alt Element found
            WebDriverWait -->> test_driver: Return matched element
            test_driver ->> test_driver: Check if 'found' element exists
            
            alt Found element exists
                test_driver ->> clout: Report profile found
            end
        else Timeout occurred
            WebDriverWait -->> test_driver: TimeoutException
            test_driver ->> log_writer: Log "Timed out"
        end
    end
```

Sources: [src/nexfil/headless.py:9-47]()

## XPath-Based Detection

The headless browser automation relies on XPath selectors to determine if a profile exists. The test method expects a data structure containing XPath expressions for both "found" and "not_found" conditions.

### XPath Detection Data Structure

```
{
    "found": "//xpath/to/element/indicating/profile/exists",
    "not_found": "//xpath/to/element/indicating/profile/does/not/exist"
}
```

When testing a URL, the system:
1. Waits for either the "found" or "not_found" element to appear
2. If the "found" element is detected, reports the profile as found
3. If only the "not_found" element is detected, considers the profile not found
4. If neither element appears within the timeout period, logs an error

Sources: [src/nexfil/headless.py:31-46]()

## Cloudflare Protection Handling

Nexfil includes special handling for websites protected by Cloudflare's "I'm Under Attack Mode" or similar JavaScript challenges.

When a page shows "Just a moment" in the title (a common indicator of Cloudflare protection), the system:

1. Waits for the protection page to resolve
2. Checks for the presence of target elements after resolution
3. Reports failure if a "Ray ID" is found in the page source (indicating persistent Cloudflare blocking)

This approach allows Nexfil to test sites with anti-bot protection that would otherwise be inaccessible with simple HTTP requests.

Sources: [src/nexfil/headless.py:10-29]()

## Integration with URL Testing System

The headless browser is one of several testing methods dispatched by the `query` function in `cli.py`. The system selects the appropriate testing method based on the test type specified in the URL store.

### Test Method Selection

```
if test == 'method':
    await test_method(session, USE_PROXY, proxy_url, url)
elif test == 'string':
    await test_string(session, USE_PROXY, proxy_url, url, data)
...
elif test == 'headless' and browser is not False:
    browser.get(url)
    await test_driver(browser, url, data, TOUT)
```

When `test == 'headless'` and a valid browser is available, the system:
1. Navigates to the target URL using the browser
2. Calls `test_driver` to perform the element detection
3. Reports results through the same channels as other test methods

Sources: [src/nexfil/cli.py:174-188]()

## Error Handling

The headless browser system includes robust error handling for various failure scenarios:

| Error Type | Handling Mechanism | Log Message |
|------------|-------------------|-------------|
| WebDriverException | Caught in `query`, added to errors list | Error details logged |
| TimeoutException | Caught in `test_driver` | "Timed out" or "Cloudflare bypass failed" |
| NoSuchElementException | Caught during element checking | Silently ignored (part of normal operation) |
| ModuleNotFoundError | Caught during driver initialization | "undetected_chromedriver not found" |
| TypeError | Caught during driver initialization | "Chrome not found" |

When errors occur, the system logs details to the exception log and continues processing other URLs, ensuring that a single failure doesn't stop the entire scan.

Sources: [src/nexfil/cli.py:214-221](), [src/nexfil/headless.py:23-29](), [src/nexfil/headless.py:43-46]()

## Dependencies

The headless browser automation relies on several external dependencies:

1. `undetected_chromedriver` - A specialized Chrome WebDriver that bypasses modern anti-bot measures
2. `selenium` - The underlying browser automation framework
   - WebDriverWait
   - expected_conditions
   - By selectors
3. Google Chrome - Must be installed on the system

If any of these dependencies are missing, the system gracefully degrades by skipping websites that require headless browser automation.

Sources: [src/nexfil/cli.py:282-296](), [src/nexfil/headless.py:2-6]()

---

# Page: URL and Subdomain Validation

# URL and Subdomain Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/sub.py](src/nexfil/sub.py)
- [src/nexfil/url.py](src/nexfil/url.py)

</details>



## Purpose and Scope

This document details the URL and subdomain validation mechanisms used by Nexfil to identify user profiles across various websites. These validation methods complement the other testing approaches by focusing on URL structure analysis and subdomain comparisons. For information about other testing methods such as HTTP method testing or string matching, see [URL Testing Methods](#5).

## Overview

Nexfil employs two specialized validation techniques to determine whether a username exists on a platform:

1. **URL Validation**: Analyzes the structure of URLs to detect user profiles based on path components
2. **Subdomain Validation**: Compares requested and response URLs to verify subdomain-based profiles

These techniques are particularly useful for platforms that organize user profiles in predictable URL structures or through specific subdomains.

```mermaid
flowchart TD
    subgraph "URL and Subdomain Validation"
        direction TB
        urlTest["test_url(url)"]
        subTest["test_sub(url, resp_url)"]
        
        urlTest -->|"Extracts components\nand validates"| urlResult["URL validation result"]
        subTest -->|"Compares request\nand response URLs"| subResult["Subdomain validation result"]
        
        urlResult & subResult -->|"Pass to"| clout["clout(url)"]
    end
    
    clout -->|"Reports"| found["Found profiles"]
```

Sources: [src/nexfil/url.py:5-28](), [src/nexfil/sub.py:4-8]()

## URL Validation

The URL validation process in Nexfil checks if the constructed URL for a username is different from a base URL derived from the domain. This helps identify user profile pages, which typically have additional path components beyond the base domain.

### Process Flow

```mermaid
flowchart TD
    input["Input URL"] --> extract["Extract components:\n- Protocol\n- Subdomain\n- Domain"]
    extract --> construct["Construct base URL"]
    construct --> compare["Compare with original URL\n(handling trailing slashes)"]
    compare -->|"URLs differ"| found["Profile found\n(clout function)"]
    compare -->|"URLs match"| notfound["No profile\n(pass)"]
```

Sources: [src/nexfil/url.py:5-28]()

### Implementation Details

The URL validation function (`test_url`) performs the following steps:

1. Extracts the URL components using the `tldextract` library
2. Constructs a base URL from the protocol, subdomain (if present), and registered domain
3. Compares the original URL with the constructed base URL, considering trailing slashes
4. If the URLs differ (after accounting for trailing slashes), it indicates a potential user profile

The function handles several edge cases:
- Different trailing slash configurations between the original and base URLs
- Proper subdomain handling for both presence and absence cases
- Protocol preservation in the constructed base URL

```mermaid
sequenceDiagram
    participant Caller as "URL Test Caller"
    participant Validator as "test_url function"
    participant TLD as "tldextract"
    participant Output as "clout function"
    
    Caller->>Validator: test_url(url)
    Validator->>Validator: Convert to string
    Validator->>Validator: Extract protocol
    Validator->>TLD: extract(url)
    TLD-->>Validator: Return domain components
    Validator->>Validator: Construct base_url
    
    Note over Validator: Handle trailing slash cases
    
    alt URLs differ (profile found)
        Validator->>Output: clout(url)
    else URLs match (no profile)
        Validator->>Validator: pass
    end
```

Sources: [src/nexfil/url.py:5-28]()

## Subdomain Validation

The subdomain validation process in Nexfil is simpler than URL validation. It directly compares the requested URL with the response URL to detect any changes that might indicate redirects or subdomain-based user profiles.

### Process Flow

```mermaid
flowchart TD
    input["Input: url, resp_url"] --> compare["Compare input URL with response URL"]
    compare -->|"URLs match"| found["Profile found\n(clout function)"] 
    compare -->|"URLs differ"| notfound["No profile\n(pass)"]
```

Sources: [src/nexfil/sub.py:4-8]()

### Implementation Details

The subdomain validation function (`test_sub`) performs a straightforward comparison:

1. Takes two parameters: the original URL and the response URL
2. Checks if they are identical (after string conversion)
3. If identical, calls the `clout` function to report a successful find
4. Otherwise, does nothing (implying no valid profile was found)

This method is particularly useful for detecting username existence on platforms where valid profiles maintain the original URL structure, while non-existent profiles might redirect to an error page or a different URL.

```mermaid
sequenceDiagram
    participant Caller as "Subdomain Test Caller"
    participant Validator as "test_sub function"
    participant Output as "clout function"
    
    Caller->>Validator: test_sub(url, resp_url)
    
    alt url equals resp_url
        Validator->>Output: clout(url)
    else url differs from resp_url
        Validator->>Validator: pass
    end
```

Sources: [src/nexfil/sub.py:4-8]()

## Integration with Nexfil System

The URL and subdomain validation methods are part of Nexfil's comprehensive testing approach for finding user profiles. They are integrated into the main workflow and dispatched based on the testing method specified in the URL store.

```mermaid
graph TD
    subgraph "Nexfil System"
        CLI["CLI Interface"] -->|"Username input"| Processor["Username Processor"]
        Processor -->|"Dispatch by\ntest method"| TestMethods["Test Methods"]
        
        subgraph "Test Methods"
            Method["Method Tester"]
            String["String Tester"]
            Redirect["Redirect Tester"]
            API["API Tester"]
            Alt["Alt Tester"]
            Headless["Headless Browser"]
            URLTest["URL Tester\n(test_url)"]
            SubTest["Subdomain Tester\n(test_sub)"]
        end
        
        TestMethods -->|"Results"| ResultCollector["Result Collector"]
        ResultCollector -->|"Output"| Display["Display Results"]
    end
```

Sources: [src/nexfil/url.py:5-28](), [src/nexfil/sub.py:4-8]()

## Usage Examples

### URL Validation Example

For a URL like `https://example.com/username`:

1. Base URL would be constructed as `https://example.com`
2. Since these URLs differ (one has a path component), it would be reported as a found profile

### Subdomain Validation Example

For a requested URL `https://username.example.com` and response URL `https://username.example.com`:

1. The URLs match exactly
2. The function would report a found profile

For a requested URL `https://username.example.com` and response URL `https://example.com/not-found`:

1. The URLs differ
2. No profile would be reported (the function would pass)

## Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `test_url(url)` | [src/nexfil/url.py:5-28]() | Validates URLs by comparing the original URL with a constructed base URL |
| `test_sub(url, resp_url)` | [src/nexfil/sub.py:4-8]() | Validates subdomains by comparing requested and response URLs |
| `clout(url)` | [src/nexfil/printer.py]() | Reports and formats successful profile finds |

## Technical Considerations

- The URL validation function uses the `tldextract` library to accurately parse domain components, including proper handling of subdomains and registered domains
- Both functions are implemented as asynchronous (`async`) to fit within Nexfil's asynchronous request model
- The functions are designed to be simple and focused, with the actual output handling delegated to the `clout` function

Sources: [src/nexfil/url.py:1-28](), [src/nexfil/sub.py:1-8]()

---

# Page: Output and Logging

# Output and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nexfil/cli.py](src/nexfil/cli.py)
- [src/nexfil/printer.py](src/nexfil/printer.py)
- [src/nexfil/write_log.py](src/nexfil/write_log.py)

</details>



This document details how the Nexfil system handles output formatting, result collection, and error logging. Nexfil provides rich output capabilities including colored console output, progress indicators, and automatic result saving. It also implements robust logging to track exceptions and system events during execution.

## 1. Console Output

Nexfil uses a structured console output system with color-coded messages to provide clear visual feedback to users. The output system is primarily implemented in the `printer.py` module.

### 1.1 Message Types

Nexfil uses four main types of console messages:

| Function | Purpose | Prefix | Color |
|----------|---------|--------|-------|
| `smsg()` | Success messages | `[+]` | Green |
| `wmsg()` | Warning messages | `[!]` | Yellow |
| `emsg()` | Error messages | `[-]` | Red |
| `pprog()` | Progress indicators | `[>]` | Green |

In addition, the `clout()` function is used specifically for displaying found URLs with highlighted domains.

```mermaid
graph LR
    subgraph "Console Output Functions"
        smsg["smsg()"]
        wmsg["wmsg()"]
        emsg["emsg()"]
        pprog["pprog()"]
        clout["clout()"]
    end
    
    smsg --> |"Green [+]"| Console["Console"]
    wmsg --> |"Yellow [!]"| Console
    emsg --> |"Red [-]"| Console
    pprog --> |"Progress counter"| Console
    clout --> |"Highlighted URL"| Console
    clout --> |"Add to"| found["share.found list"]
```

Sources: [src/nexfil/printer.py:10-43]()

### 1.2 Example Output

The system displays various types of information during execution:

1. Banner and metadata at startup
2. Configuration information (target, timeout, proxy settings)
3. Progress updates during scanning
4. Found profile URLs as they're discovered
5. Summary statistics when completed

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Printer as "printer.py functions"
    participant Console as "Terminal Output"
    
    CLI->>Printer: print_banner()
    Printer->>Console: Display tool banner
    CLI->>Printer: smsg("Target: username", "+")
    Printer->>Console: Show target information
    CLI->>Printer: smsg("Timeout: 10 secs", "+")
    Printer->>Console: Show timeout setting
    CLI->>Printer: wmsg("Finding Profiles...")
    Printer->>Console: Display scanning status
    loop For each URL tested
        CLI->>Printer: pprog(counter)
        Printer->>Console: Update progress counter
    end
    Note over User,Console: When profile found
    CLI->>Printer: clout(found_url)
    Printer->>Console: Show highlighted URL
    Note over User,Console: After completion
    CLI->>Printer: smsg("Completed In: time", ">")
    CLI->>Printer: smsg("Total Profiles Found: count", ">")
    Printer->>Console: Display summary statistics
```

Sources: [src/nexfil/cli.py:147-165](), [src/nexfil/cli.py:357-361]()

## 2. Result Collection and Storage

Nexfil maintains an organized system for collecting and storing results throughout the scanning process.

### 2.1 In-Memory Result Collection

The system uses shared state variables in the `share.py` module to track:

- Found profiles (`share.found`)
- URLs that timed out (`share.timedout`)
- URLs that generated errors (`share.errors`)

These lists are updated asynchronously as the scanning tasks execute.

```mermaid
graph TD
    subgraph "Result Collection"
        query["query() function"]
        clout["clout() function"]
    end
    
    subgraph "Shared State (share.py)"
        found["found list"]
        timedout["timedout list"]
        errors["errors list"]
        counter["COUNTER variable"]
    end
    
    query -->|"Success"| clout
    clout -->|"Add URL"| found
    query -->|"TimeoutError"| timedout
    query -->|"ClientError/WebDriverException"| errors
    query -->|"Increment"| counter
```

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/printer.py:10-20]()

### 2.2 Automatic Result Saving

When Nexfil completes execution, it automatically saves results to a text file if any profiles were found. This functionality is implemented in the `autosave()` function.

- File location: `~/.local/share/nexfil/dumps/`
- Filename format: 
  - Single username mode: `username_timestamp.txt`
  - List/file mode: `session_timestamp.txt`

The file contains:
- Tool version
- Username(s) scanned
- Start and end timestamps
- Statistics (hits, timeouts, errors)
- Complete list of found URLs

```mermaid
graph TD
    subgraph "cli.py"
        main["main() function"]
        cli["cli() function"]
        autosave["autosave() function"]
    end
    
    subgraph "Shared State"
        found["share.found"]
        timedout["share.timedout"]
        errors["share.errors"]
    end
    
    cli -->|"Execution complete"| decision{"Found profiles?"}
    decision -->|"Yes"| autosave
    decision -->|"No"| exit["Exit"]
    
    found --> autosave
    timedout --> autosave
    errors --> autosave
    
    autosave -->|"Write to"| file["Output File"]
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:364-367]()

## 3. Error Handling and Logging

Nexfil implements a robust logging system to track exceptions and important events during execution.

### 3.1 Exception Handling

The system handles various types of exceptions that can occur during scanning:

1. **Timeout Exceptions**: When a request exceeds the configured timeout
2. **Client Errors**: HTTP client-related errors
3. **WebDriver Exceptions**: Errors from headless browser automation
4. **Keyboard Interrupts**: When the user terminates execution

All exceptions are:
1. Added to appropriate tracking lists 
2. Logged to the exception log file
3. In some cases, displayed to the user

```mermaid
graph TD
    subgraph "Exception Handling"
        query["query() function"]
        cli["cli() function"]
    end
    
    subgraph "Exception Types"
        timeout["asyncio.exceptions.TimeoutError"]
        client["aiohttp.ClientError"]
        driver["WebDriverException"]
        keyboard["KeyboardInterrupt"]
    end
    
    query --> timeout
    query --> client
    query --> driver
    cli --> keyboard
    
    timeout -->|"Log + Add to"| timedout["share.timedout"]
    client -->|"Log + Add to"| errors["share.errors"]
    driver -->|"Log + Add to"| errors
    keyboard -->|"Log + Exit"| exit["System Exit"]
```

Sources: [src/nexfil/cli.py:213-221](), [src/nexfil/cli.py:369-374]()

### 3.2 Logging System

Nexfil uses Python's built-in `logging` module to maintain a detailed log of system events and exceptions.

- **Log file location**: `~/.local/share/nexfil/exceptions.log`
- **Log level**: INFO
- **Log format**: `[timestamp] : message`

The `log_writer()` function in `write_log.py` provides a consistent interface for logging throughout the application.

```mermaid
graph LR
    subgraph "Logging Sources"
        query["query() function"]
        cli["cli() function"]
        update["chk_update() function"]
        other["Other functions"]
    end
    
    subgraph "Logging System"
        log_writer["log_writer() function"]
    end
    
    query -->|"Exception details"| log_writer
    cli -->|"Start/End events"| log_writer
    update -->|"Update errors"| log_writer
    other -->|"Various events"| log_writer
    
    log_writer -->|"Write to"| log_file["exceptions.log"]
```

Sources: [src/nexfil/write_log.py:5-13](), [src/nexfil/cli.py:315](), [src/nexfil/cli.py:368]()

### 3.3 Common Logged Events

The system logs various types of events:

| Event Type | Description | Examples |
|------------|-------------|----------|
| System Events | General operational events | Start/end of execution |
| Exceptions | Runtime errors | Timeouts, HTTP errors |
| Configuration | System configuration | Proxy usage notification |
| User Actions | User-triggered events | Keyboard interrupts |

Sources: [src/nexfil/cli.py:315](), [src/nexfil/cli.py:368-373](), [src/nexfil/cli.py:213-221](), [src/nexfil/cli.py:273-275]()

## 4. Output and Logging Flow

The overall flow of output and logging in Nexfil can be visualized as follows:

```mermaid
graph TD
    start["Start Execution"] --> banner["Display Banner"]
    banner --> config["Show Configuration"]
    config --> scan["Begin Scanning"]
    
    scan --> progress["Update Progress"]
    scan --> result{"URL Result"}
    
    result -->|"Found"| found_url["Display URL + Add to found list"]
    result -->|"Timeout"| timeout["Add to timedout list + Log"]
    result -->|"Error"| error["Add to errors list + Log"]
    
    found_url & timeout & error --> more{"More URLs?"}
    more -->|"Yes"| scan
    more -->|"No"| summary["Display Summary Statistics"]
    
    summary --> has_found{"Found any profiles?"}
    has_found -->|"Yes"| save["Save results to file"]
    has_found -->|"No"| complete["Complete execution"]
    save --> complete
    
    complete --> end["End Execution + Log"]
```

Sources: [src/nexfil/cli.py:313-374]()

## 5. Output File Structure

The output files generated by Nexfil follow a consistent structure:

```
nexfil v1.0.6
----------------------------------------
Username : username
Start Time : Mon Jan 01 12:34:56 2023
End Time : Mon Jan 01 12:36:45 2023
Total Hits : 15
Total Timeouts : 3
Total Errors : 2

URLs : 

https://example.com/username
https://another-site.com/user/username
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:236-252]()

## 6. Integration with Command Line Interface

For more information about how output and logging integrate with the command line interface, see [Command Line Interface](#3).

Sources: [src/nexfil/cli.py:313-374]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



This document provides an in-depth overview of Nexfil's advanced features that enhance its functionality beyond basic username searches. These features include proxy configuration, batch processing of multiple usernames, and other operational capabilities that improve the tool's flexibility and efficiency in OSINT investigations.

For basic usage information, see [Overview](#1) and [Command Line Interface](#3). For details on the core testing methods, refer to [URL Testing Methods](#5).

## 1. Proxy Configuration

Nexfil supports HTTP and HTTPS proxies to route requests through alternative network paths. This capability is useful for:

- Avoiding IP-based rate limiting
- Accessing geo-restricted platforms
- Maintaining anonymity during OSINT operations

### 1.1 Proxy Command Line Arguments

The following command line arguments control proxy functionality:

| Argument | Description | Default |
|----------|-------------|---------|
| `-pm` | Proxy mode (`single` or `file`) | `single` |
| `-proto` | Proxy protocol (`http` or `https`) | `http` |
| `-ph` | Proxy hostname | None |
| `-pp` | Proxy port | None |

When both `-ph` and `-pp` are provided, proxy functionality is enabled automatically.

### 1.2 Proxy Implementation

```mermaid
sequenceDiagram
    participant "User" as user
    participant "CLI" as cli
    participant "Connection Manager" as conn
    participant "Test Methods" as methods
    participant "Website" as web

    user->>cli: nexfil -u username -ph proxy.example.com -pp 8080
    cli->>cli: Set USE_PROXY = True
    cli->>cli: Display proxy configuration
    cli->>conn: Initialize session with proxy
    conn->>methods: Pass proxy URL to test methods
    
    loop For each website
        methods->>web: Send request via proxy
        web-->>methods: Return response
    end
```

Proxy configuration is processed in the CLI module and then passed to each test method. When a proxy is configured, Nexfil logs this information for troubleshooting purposes.

Sources: [src/nexfil/cli.py:12-15](), [src/nexfil/cli.py:43-45](), [src/nexfil/cli.py:168-172](), [src/nexfil/cli.py:268-276]()

## 2. Batch Processing

Nexfil offers multiple ways to process multiple usernames in a single execution, saving time when conducting investigations across multiple potential identities.

### 2.1 Batch Processing Modes

```mermaid
graph TD
    A["Start Nexfil"] --> B{"Choose Mode"}
    
    B -->|"-u username"| C["Single Mode"]
    B -->|"-l user1,user2,user3"| D["List Mode"]
    B -->|"-f usernames.txt"| E["File Mode"]
    
    C --> F["Process Single Username"]
    D --> G["Split Comma-Separated List"]
    G --> H["Process Each Username"]
    E --> I["Read Usernames from File"]
    I --> J["Process Each Username"]
    
    F & H & J --> K["Save Results"]
```

### 2.2 Single Username Mode

The most basic mode processes a single username:

```
nexfil -u username
```

### 2.3 Multiple Username Mode

Process multiple comma-separated usernames:

```
nexfil -l "user1,user2,user3"
```

This mode:
1. Parses the comma-separated list
2. Processes each username sequentially
3. Combines results in a single output file

### 2.4 File Input Mode

Process usernames from a file (one username per line):

```
nexfil -f usernames.txt
```

The file processing:
1. Reads each line from the specified file
2. Strips whitespace
3. Processes each username sequentially

Sources: [src/nexfil/cli.py:6-8](), [src/nexfil/cli.py:85-105](), [src/nexfil/cli.py:329-348]()

## 3. Runtime Configuration

### 3.1 Timeout Settings

Set custom timeout values for network requests using the `-t` parameter:

```
nexfil -u username -t 15
```

This value (in seconds) controls:
- Socket connection timeout
- Socket read timeout
- Headless browser operations timeout

Default timeout is 10 seconds if not specified.

```mermaid
graph LR
    A["CLI Timeout Parameter"] --> B["aiohttp.ClientTimeout"]
    A --> C["Headless Browser Timeout"]
    
    B --> D["Socket Connect Timeout"]
    B --> E["Socket Read Timeout"]
    
    D & E & C --> F["Error Handling"]
    F --> G["Timeout Lists"]
    F --> H["Log Writer"]
```

Sources: [src/nexfil/cli.py:9](), [src/nexfil/cli.py:265](), [src/nexfil/cli.py:214-215]()

### 3.2 Update Checking

Nexfil includes a mechanism to check for new versions:

```
nexfil -U
```

This feature:
1. Fetches metadata from the GitHub repository
2. Compares the current version with the latest version
3. Notifies the user if an update is available

Sources: [src/nexfil/cli.py:11](), [src/nexfil/cli.py:53-70]()

## 4. Result Management

### 4.1 Automatic Result Saving

Nexfil automatically saves results to a file in the user's local data directory:

| Mode | Filename Format |
|------|-----------------|
| Single username | `username_timestamp.txt` |
| List/File mode | `session_timestamp.txt` |

The saved file includes:
- Tool version
- Username(s) processed
- Start and end times
- Total hits, timeouts, and errors
- All discovered profile URLs

For Linux systems, results are saved to `$HOME/.local/share/nexfil/dumps/`
For Windows systems, results are saved to the current working directory.

### 4.2 Output Structure

```
nexfil v1.0.6
----------------------------------------
Username : username
Start Time : Sun Jan 21 12:34:56 2024
End Time : Sun Jan 21 12:35:15 2024
Total Hits : 42
Total Timeouts : 3
Total Errors : 5

URLs : 

https://example.com/username
https://another-site.com/user/username
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:138-142](), [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:364-367]()

## 5. Error Handling and Logging

Nexfil includes comprehensive error handling and logging mechanisms to maintain a record of issues encountered during execution.

### 5.1 Exception Logging

All exceptions are logged to `$HOME/.local/share/nexfil/exceptions.log`. This includes:
- Network errors
- Timeouts
- Headless browser exceptions
- File handling errors

This logging facilitates troubleshooting when running batch operations or when using proxy configurations.

```mermaid
graph TD
    A["Exception Occurs"] --> B{"Exception Type"}
    
    B -->|"TimeoutError"| C["Add to timeouts list"]
    B -->|"ClientError"| D["Add to errors list"]
    B -->|"WebDriverException"| E["Add to errors list"]
    
    C & D & E --> F["Write to log file"]
    F --> G["Continue processing"]
    
    H["Program End"] --> I["Display Statistics"]
    I --> J["Save Results"]
```

Sources: [src/nexfil/cli.py:138](), [src/nexfil/cli.py:214-221](), [src/nexfil/cli.py:365-373]()

## 6. Planned Features

According to the project documentation, several advanced features are planned for future releases:

1. **Enhanced Proxy Support**: The existing `-pm file` option suggests planned support for using multiple proxies from a file.

2. **Additional Output Formats**: JSON and CSV file formats for easier integration with other tools and better data analysis.

3. **Tor Support**: Integration with the Tor network for enhanced anonymity during OSINT operations.

Sources: [README.md:41-47]()

These advanced features make Nexfil a versatile and powerful tool for OSINT investigations, providing flexibility in how searches are conducted, managing network requests through proxies, and efficiently handling results from multiple platforms.

---

# Page: Proxy Configuration

# Proxy Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



## Purpose and Scope

This page documents the proxy configuration capabilities in Nexfil, explaining how to configure proxy settings when performing username lookups across online platforms. The proxy functionality allows users to route their requests through an intermediate server, which can be useful for anonymity, bypassing geo-restrictions, or avoiding rate limiting.

Sources: [src/nexfil/cli.py:12-15](), [src/nexfil/cli.py:43-45]()

## Proxy Configuration Parameters

Nexfil provides several command-line parameters that allow you to configure proxy settings:

| Parameter | Description | Default | Required |
|-----------|-------------|---------|----------|
| `-pm` | Proxy mode (single, file) | single | No |
| `-proto` | Proxy protocol (http, https) | http | No |
| `-ph` | Proxy hostname | None | Yes (for proxy use) |
| `-pp` | Proxy port | None | Yes (for proxy use) |

Both the proxy hostname (`-ph`) and proxy port (`-pp`) must be specified for proxy functionality to be enabled.

Sources: [src/nexfil/cli.py:12-15](), [src/nexfil/cli.py:21-22]()

## How Proxy Configuration Works

### Proxy Activation Flow

Nexfil's proxy functionality is activated only when both the proxy hostname and port are provided. When these parameters are specified, Nexfil constructs a proxy URL using the specified protocol, hostname, and port.

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Parse Arguments"]
    B --> C{"Both -ph and -pp\nspecified?"}
    C -->|"Yes"| D["Set USE_PROXY = True"]
    C -->|"No"| E["Set USE_PROXY = False"]
    D --> F["Construct proxy URL\n{PROXY_PROTO}://{PROXY_HOST}:{PROXY_PORT}"]
    F --> G["Apply proxy to all HTTP requests"]
    F --> H["Apply proxy to headless browser\n(if used)"]
```

Sources: [src/nexfil/cli.py:43-45](), [src/nexfil/cli.py:169-172](), [src/nexfil/cli.py:268-275]()

### Proxy Implementation in Request Methods

Nexfil integrates the configured proxy across all its testing methods. The proxy URL is constructed during the query process and passed to each specific testing function.

```mermaid
flowchart LR
    A["query() function"] --> B["Construct proxy_url"]
    
    B --> C["test_method()"]
    B --> D["test_string()"]
    B --> E["test_redirect()"]
    B --> F["test_api()"]
    B --> G["test_alt()"]
    B --> H["aiohttp.session.head()"]
    B --> I["Chrome headless browser"]
    
    C & D & E & F & G & H & I --> J["Internet"]
    J --> K["Target Websites"]
```

Sources: [src/nexfil/cli.py:168-224](), [src/nexfil/cli.py:285-286]()

## Detailed Implementation

### Proxy URL Construction

When proxy settings are enabled, Nexfil constructs a proxy URL in the format `{protocol}://{hostname}:{port}`. This URL is then used across all HTTP requests.

```python
if USE_PROXY is False:
    proxy_url = ''
else:
    proxy_url = f'{PROXY_PROTO}://{PROXY_HOST}:{PROXY_PORT}'
```

Sources: [src/nexfil/cli.py:169-172]()

### HTTP Request Implementation

For HTTP requests using the `aiohttp` library, the proxy is applied to session requests as follows:

```mermaid
sequenceDiagram
    participant CLI as "Nexfil CLI"
    participant Session as "aiohttp.ClientSession"
    participant Proxy as "Proxy Server"
    participant Website as "Target Website"
    
    CLI->>Session: Create session with proxy configuration
    note over CLI,Session: if USE_PROXY is True
    
    Session->>Proxy: Route request through proxy
    Proxy->>Website: Forward request to target
    Website->>Proxy: Return response
    Proxy->>Session: Forward response
    Session->>CLI: Process response
```

Sources: [src/nexfil/cli.py:190-195](), [src/nexfil/cli.py:303-304]()

### Headless Browser Proxy Configuration

For websites that require browser rendering, Nexfil uses a headless Chrome browser. When proxy settings are enabled, the proxy is configured for the browser as well:

```python
if USE_PROXY is True:
    options.add_argument(f'--proxy-server={proxy_proto}://{proxy_host}:{proxy_port}')
```

Sources: [src/nexfil/cli.py:285-286]()

## Using Proxy Configuration

### Basic Usage Example

To run Nexfil with a proxy, you need to specify at minimum the proxy hostname and port:

```bash
nexfil -u username -ph proxy.example.com -pp 8080
```

This will route all requests through the specified proxy using the default HTTP protocol.

### Advanced Usage Example

For more advanced configuration, you can specify the proxy protocol:

```bash
nexfil -u username -proto https -ph proxy.example.com -pp 8080
```

This configuration will use HTTPS for the proxy connection.

Sources: [src/nexfil/cli.py:12-15](), [README.md:71-74]()

## Proxy Modes

Nexfil supports different proxy modes, specified with the `-pm` parameter:

1. **Single mode (default)**: Uses a single proxy server for all requests
2. **File mode**: Although mentioned in the command-line help, this feature may still be under development

```mermaid
graph TD
    subgraph "Nexfil System"
        A["CLI Interface"]
        B["Proxy Configuration"]
        C["Request Methods"]
        
        A -->|"Parameters"| B
        B -->|"Proxy URL"| C
    end
    
    subgraph "External Systems"
        D["Proxy Server"]
        E["Target Websites"]
        
        C -->|"HTTP/HTTPS Requests"| D
        D -->|"Forwarded Requests"| E
    end
```

Sources: [src/nexfil/cli.py:12](), [src/nexfil/cli.py:21](), [src/nexfil/cli.py:270]()

## Verification of Proxy Usage

When a proxy is successfully configured, Nexfil will display confirmation messages in the console output:

```
[+] Proxy      : ON
[+] Proxy Mode : single
[+] Proxy Type : http
[+] Proxy Host : proxy.example.com
[+] Proxy Port : 8080
```

These messages confirm that your proxy settings have been applied correctly and will be used for all requests.

Sources: [src/nexfil/cli.py:268-275]()

## Limitations and Considerations

1. Both proxy hostname and port must be specified for proxy functionality to be enabled
2. The file proxy mode mentioned in the help text may not be fully implemented yet
3. Proxy use may affect the speed of requests, potentially increasing timeouts
4. Some websites may detect and block requests coming from known proxy servers

Sources: [src/nexfil/cli.py:43-45](), [README.md:47]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [src/nexfil/cli.py](src/nexfil/cli.py)

</details>



## Purpose and Scope

This document explains how to process multiple usernames simultaneously using Nexfil's batch processing feature. Batch processing allows you to efficiently search for profiles across hundreds of websites for multiple usernames in a single execution, rather than running separate commands for each username. For information about using proxies with Nexfil, see [Proxy Configuration](#7.1).

## Overview

Nexfil provides three distinct methods for specifying usernames to process:

1. Single username mode (default)
2. Comma-separated list mode
3. File input mode

The batch processing feature follows the same workflow for each username, executing the full range of tests across all sites while maintaining separate results for each username.

```mermaid
flowchart TD
    User["User Input"] --> CLI["Command Line Interface"]
    CLI --> ParseArgs["Parse Arguments"]
    ParseArgs --> DetermineMode["Determine Mode"]
    
    DetermineMode --> SingleMode["Single Mode (-u)"]
    DetermineMode --> ListMode["List Mode (-l)"]
    DetermineMode --> FileMode["File Mode (-f)"]
    
    SingleMode --> |"1 username"| ProcessUser["Process Username"]
    ListMode --> |"Parse comma list"| ExtractUsers["Extract Usernames"]
    FileMode --> |"Read file"| ReadUsers["Read Usernames"]
    
    ExtractUsers --> |"Multiple usernames"| ProcessUser
    ReadUsers --> |"Multiple usernames"| ProcessUser
    
    ProcessUser --> RunTests["Run Tests"]
    RunTests --> CollectResults["Collect Results"]
    CollectResults --> SaveResults["Save Results"]
```

Sources: [src/nexfil/cli.py:85-105](), [src/nexfil/cli.py:313-374]()

## Batch Processing Modes

### Single Username Mode

While not technically batch processing, the single mode provides the baseline functionality and serves as a comparison point.

**Usage:**
```bash
nexfil -u username
```

In this mode, Nexfil processes a single username and saves results in a file named with the pattern `username_timestamp.txt`.

Sources: [src/nexfil/cli.py:85-95](), [src/nexfil/cli.py:330]()

### Comma-Separated List Mode

This mode allows you to specify multiple usernames directly on the command line, separated by commas.

**Usage:**
```bash
nexfil -l "user1,user2,user3"
```

When using this mode:
1. The system parses the comma-separated string into individual usernames
2. Whitespace is automatically stripped from each username
3. Each username is processed sequentially
4. Results are saved in a single session file

Sources: [src/nexfil/cli.py:98-105](), [src/nexfil/cli.py:331-334]()

### File Input Mode

This mode reads usernames from a text file, with each username on a separate line.

**Usage:**
```bash
nexfil -f users.txt
```

When using this mode:
1. The system reads the specified file line by line
2. Each line is treated as a separate username (after stripping whitespace)
3. Each username is processed sequentially
4. Results are saved in a single session file

Sources: [src/nexfil/cli.py:96-97](), [src/nexfil/cli.py:335-348]()

## Implementation Details

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (cli.py)"
    participant Processor as "Username Processor (main())"
    participant ResultSaver as "Result Saver (autosave())"
    participant FileSystem as "File System"
    
    User->>CLI: Execute with batch parameters
    CLI->>CLI: Parse arguments
    CLI->>CLI: Determine MODE (single, list, file)
    
    alt single mode
        CLI->>Processor: Process single username
    else list mode
        CLI->>CLI: Split comma-separated string
        loop For each username in list
            CLI->>CLI: Strip whitespace
            CLI->>Processor: Process username
        end
    else file mode
        CLI->>FileSystem: Read username file
        FileSystem-->>CLI: Return file contents
        loop For each line in file
            CLI->>CLI: Strip whitespace
            CLI->>Processor: Process username
        end
    end
    
    Processor-->>CLI: Return results
    CLI->>ResultSaver: Save results
    alt single mode
        ResultSaver->>FileSystem: Save as username_timestamp.txt
    else list or file mode
        ResultSaver->>FileSystem: Save as session_timestamp.txt
    end
    ResultSaver-->>CLI: Confirm save
    CLI-->>User: Display completion message
```

Sources: [src/nexfil/cli.py:227-253](), [src/nexfil/cli.py:313-374]()

### Mode Selection Logic

The implementation determines which mode to use based on the command-line arguments provided:

```python
if UNAME is not None:
    MODE = 'single'
    # Validate username
elif FNAME is not None:
    MODE = 'file'
elif ULIST is not None:
    MODE = 'list'
    # Parse comma-separated list
```

Sources: [src/nexfil/cli.py:85-105]()

### Processing Logic

Based on the selected mode, the system processes usernames differently:

```python
if MODE == 'single':
    asyncio.run(main(UNAME, urls_json))
elif MODE == 'list':
    for uname in ULIST:
        ULIST[ULIST.index(uname)] = uname.strip()
        asyncio.run(main(uname, urls_json))
elif MODE == 'file':
    ulist = []
    with open(FNAME, 'r') as wdlist:
        tmp = wdlist.readlines()
        for user in tmp:
            ulist.append(user.strip())
    for uname in ulist:
        uname = uname.strip()
        asyncio.run(main(uname, urls_json))
```

Sources: [src/nexfil/cli.py:327-348]()

## Result Handling

The `autosave()` function handles saving results differently based on the processing mode:

| Mode | Filename Format | Contents |
|------|----------------|----------|
| Single | `username_timestamp.txt` | Results for a single username |
| List | `session_timestamp.txt` | Results for all usernames in the list |
| File | `session_timestamp.txt` | Results for all usernames from the file |

The saved file contains:
- Version information
- Username(s) processed
- Start and end timestamps
- Statistics (total hits, timeouts, errors)
- List of found profile URLs

Sources: [src/nexfil/cli.py:227-253]()

### Result File Structure

```
nexfil v1.0.6
----------------------------------------
Username : user1, user2, user3
Start Time : Thu Jan 01 00:00:00 2023
End Time : Thu Jan 01 00:00:30 2023
Total Hits : 15
Total Timeouts : 2
Total Errors : 1

URLs : 

https://example1.com/user1
https://example2.com/user1
https://example1.com/user2
...
----------------------------------------
```

Sources: [src/nexfil/cli.py:237-252]()

## Best Practices

1. **File Format for Username Lists**:
   - One username per line
   - Avoid extra spaces (though the system will strip them)
   - Avoid empty lines

2. **Performance Considerations**:
   - Processing multiple usernames will increase execution time
   - Using the file mode is recommended for large numbers of usernames
   - Consider adjusting the timeout parameter (`-t`) for batch processing

3. **Result Management**:
   - Results are saved automatically in the `~/.local/share/nexfil/dumps/` directory (Unix) or the current working directory (Windows)
   - Each session creates a separate result file
   - Review `session_timestamp.txt` files for batch processing results

Sources: [src/nexfil/cli.py:131-142](), [src/nexfil/cli.py:227-253]()

## Error Handling

During batch processing, errors with individual usernames are logged but do not interrupt the overall process. This ensures that even if processing fails for one username, the system continues with the remaining usernames.

Error information is captured in three categories:
- Successful profile matches (found)
- Connection timeouts (timedout)
- Processing errors (errors)

All exceptions are logged to the error log file located at `~/.local/share/nexfil/exceptions.log`.

Sources: [src/nexfil/cli.py:214-221](), [src/nexfil/cli.py:350-374]()

## Related Features

- For information about configuring proxies to use with batch processing, see [Proxy Configuration](#7.1)
- The batch processing feature works with all URL testing methods described in [URL Testing Methods](#5)