<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/nexfil · page 3 Command Line Interface · fetched 2026-11-19 -->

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

