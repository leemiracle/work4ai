<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 4 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/run.py](h8mail/utils/run.py)
- [h8mail/utils/version.py](h8mail/utils/version.py)
- [tests/test_h8mail.py](tests/test_h8mail.py)

</details>



This page provides comprehensive documentation of h8mail's command line interface (CLI), including all available options, their purposes, and usage patterns. The CLI is the primary method for interacting with h8mail, allowing users to specify targets, configure data sources, customize searches, and control output formats. For configuration details of API keys and external services, see [Configuration](#4.1).

## Overview of CLI Structure

h8mail's command line interface is organized into logical groups of related options, making it easier to understand and use the tool effectively.

```mermaid
graph TD
    subgraph "h8mail CLI Structure"
        CLI["h8mail Command"] --> Parser["Argument Parser"]
        Parser --> TargetOptions["Target Options"]
        Parser --> ApiOptions["API Options"]
        Parser --> OutputOptions["Output Options"]
        Parser --> SearchOptions["Search Options"]
        Parser --> MiscOptions["Miscellaneous Options"]
    end
```

Sources: [h8mail/utils/run.py:228-356]()

## Command Syntax

The basic command syntax for h8mail is:

```
h8mail [options]
```

At minimum, h8mail requires either target email addresses (via `-t/--targets`) or URLs to parse for emails (via `-u/--url`). All other options are optional and modify how h8mail searches for and presents information.

## Target Specification Options

These options control what h8mail will search for:

```mermaid
graph LR
    subgraph "Target Options"
        TargetOptions["Target Specification"] --> t["-t/--targets"]
        TargetOptions --> u["-u/--url"]
        TargetOptions --> q["-q/--custom-query"]
        TargetOptions --> loose["--loose"]
    end
```

| Option | Description | Example |
|--------|-------------|---------|
| `-t, --targets` | Specify email addresses directly or files containing email addresses. Supports email pattern matching and filepath globing. | `h8mail -t user@example.com` or `h8mail -t emails.txt` |
| `-u, --url` | Specify URLs or files containing URLs to parse for email addresses. Requires URLs to start with http:// or https://. | `h8mail -u https://example.com` |
| `-q, --custom-query` | Perform custom queries beyond email addresses. Supports username, password, IP, hash, and domain searches. | `h8mail -t johndoe -q username` |
| `--loose` | Disable email pattern recognition to allow looser search patterns with spaces as separators. | `h8mail -t "john smith" --loose` |

Sources: [h8mail/utils/run.py:237-263]()

## API Configuration Options

These options control which external services h8mail will use and how it authenticates with them:

```mermaid
graph LR
    subgraph "API Options"
        ApiOptions["API Configuration"] --> c["-c/--config"]
        ApiOptions --> k["-k/--apikey"]
        ApiOptions --> sk["-sk/--skip-defaults"]
    end
```

| Option | Description | Example |
|--------|-------------|---------|
| `-c, --config` | Specify configuration file(s) containing API keys. | `h8mail -t user@example.com -c config.ini` |
| `-k, --apikey` | Pass API keys directly through command line in "K=V,K=V" format. | `h8mail -t user@example.com -k "hibp=YOURKEY"` |
| `-sk, --skip-defaults` | Skip default free API checks (Scylla and HunterIO). Useful for local-only searches. | `h8mail -t user@example.com -sk` |

Sources: [h8mail/utils/run.py:264-297]()

## Output Formatting Options

These options control how h8mail presents its findings:

```mermaid
graph LR
    subgraph "Output Options"
        OutputOptions["Output Formatting"] --> o["-o/--output"]
        OutputOptions --> j["-j/--json"]
        OutputOptions --> hide["--hide"]
    end
```

| Option | Description | Example |
|--------|-------------|---------|
| `-o, --output` | Write results to a CSV file. | `h8mail -t user@example.com -o results.csv` |
| `-j, --json` | Write results to a JSON file. | `h8mail -t user@example.com -j results.json` |
| `--hide` | Only show the first 4 characters of found passwords. Useful for demonstrations. | `h8mail -t user@example.com --hide` |

Sources: [h8mail/utils/run.py:271-276](), [h8mail/utils/run.py:335-341]()

## Search Options

These options control how h8mail searches local files for breaches:

```mermaid
graph LR
    subgraph "Search Options"
        SearchOptions["Local Search Configuration"] --> bc["-bc/--breachcomp"]
        SearchOptions --> lb["-lb/--local-breach"]
        SearchOptions --> gz["-gz/--gzip"]
        SearchOptions --> sf["-sf/--single-file"]
    end
```

| Option | Description | Example |
|--------|-------------|---------|
| `-bc, --breachcomp` | Path to the breach compilation torrent folder. Uses the query.sh script included in the torrent. | `h8mail -t user@example.com -bc /path/to/BreachCompilation` |
| `-lb, --local-breach` | Local cleartext breach files to scan. Supports files or folders. Uses multiprocessing. | `h8mail -t user@example.com -lb /path/to/breaches/` |
| `-gz, --gzip` | Local gzip compressed breach files to scan. Supports files or folders. | `h8mail -t user@example.com -gz /path/to/compressed/` |
| `-sf, --single-file` | Process large breach files sequentially with progress bar. Disables concurrent search. | `h8mail -t user@example.com -lb huge_breach.txt -sf` |

Sources: [h8mail/utils/run.py:277-319]()

## Miscellaneous Options

Additional options that modify h8mail's behavior:

```mermaid
graph LR
    subgraph "Miscellaneous Options"
        MiscOptions["Other Features"] --> ch["-ch/--chase"]
        MiscOptions --> pc["--power-chase"]
        MiscOptions --> debug["--debug"]
        MiscOptions --> g["-g/--gen-config"]
    end
```

| Option | Description | Example |
|--------|-------------|---------|
| `-ch, --chase` | Add related emails from hunter.io to the ongoing target list. Requires specifying the number of emails to chase per target. | `h8mail -t user@example.com -ch 10` |
| `--power-chase` | Add related emails from ALL API services to the target list. Use with `--chase`. | `h8mail -t user@example.com -ch 10 --power-chase` |
| `--debug` | Print request debug information for troubleshooting. | `h8mail -t user@example.com --debug` |
| `-g, --gen-config` | Generate a configuration file template in the current directory and exit. | `h8mail --gen-config` |

Sources: [h8mail/utils/run.py:320-356]()

## CLI Processing Flow

The following diagram illustrates how the command line arguments are processed and how they influence the execution flow of h8mail:

```mermaid
flowchart TD
    CLI["User Command"] --> Parser["parse_args()"]
    Parser --> UserArgs["user_args Object"]
    UserArgs --> H8mail["h8mail() Function"]
    
    H8mail --> TargetCheck{"Targets or URLs\nspecified?"}
    TargetCheck -->|No| Exit["Exit with error"]
    TargetCheck -->|Yes| ProcessTargets["Process Targets"]
    
    ProcessTargets --> URLCheck{"URL targets?"}
    URLCheck -->|Yes| TargetURLs["target_urls()"]
    URLCheck -->|No| EmailTargets["Process Email Targets"]
    
    TargetURLs --> MergeTargets["Merge All Targets"]
    EmailTargets --> MergeTargets
    
    MergeTargets --> TargetFactory["target_factory()"]
    TargetFactory --> LocalSearches{"Local searches\nrequested?"}
    
    LocalSearches -->|Yes| BreachComp{"Breach Compilation\npath specified?"}
    BreachComp -->|Yes| RunBreachComp["breachcomp_check()"]
    
    LocalSearches -->|Yes| LocalBreaches{"Local breaches\nspecified?"}
    LocalBreaches -->|Yes| RunLocalSearch["local_search()"]
    
    LocalSearches -->|Yes| GzipBreaches{"Gzip breaches\nspecified?"}
    GzipBreaches -->|Yes| RunGzipSearch["local_gzip_search()"]
    
    RunBreachComp --> ResultsProcessing["Process Results"]
    RunLocalSearch --> ResultsProcessing
    RunGzipSearch --> ResultsProcessing
    LocalSearches -->|No| ResultsProcessing
    
    ResultsProcessing --> PrintResults["print_results()"]
    PrintResults --> OutputResults{"Output files\nrequested?"}
    
    OutputResults -->|CSV| SaveCSV["save_results_csv()"]
    OutputResults -->|JSON| SaveJSON["save_results_json()"]
    OutputResults -->|No| Exit2["Exit"]
    
    SaveCSV --> Exit2
    SaveJSON --> Exit2
```

Sources: [h8mail/utils/run.py:131-226](), [h8mail/utils/run.py:360-371]()

## Command Execution Process

When executing h8mail from the command line, the following sequence occurs:

1. The `main()` function is called
2. The banner is printed and the latest version is checked
3. Command line arguments are parsed by `parse_args()`
4. If `--gen-config` is specified, a config template is generated and the program exits
5. Otherwise, the `h8mail()` function is called with the parsed arguments
6. Target emails are collected from user input, files, or by parsing URLs
7. The `target_factory()` function processes each target email
8. If local searches are requested, appropriate search functions are called
9. Results are printed to the console
10. If output files are specified, results are saved in CSV or JSON format

Sources: [h8mail/utils/run.py:360-371](), [h8mail/utils/run.py:131-226]()

## Usage Examples

Here are common usage patterns for h8mail:

### Basic Queries

Query for a single target email:
```bash
h8mail -t target@example.com
```

Query multiple targets:
```bash
h8mail -t target1@example.com target2@example.com
```

Query targets from a file:
```bash
h8mail -t targets.txt
```

### Using API Keys

Query with API keys from a configuration file:
```bash
h8mail -t targets.txt -c config.ini
```

Query with API keys specified on the command line:
```bash
h8mail -t targets.txt -k "hibp=YOURAPIKEY" "snusbase_token=YOURTOKEN"
```

### Local Breach Searches

Search local breach files:
```bash
h8mail -t targets.txt -lb /path/to/breaches/ -sk
```

Search gzipped breach files:
```bash
h8mail -t targets.txt -gz /path/to/compressed/ -sk
```

Search the Breach Compilation:
```bash
h8mail -t targets.txt -bc /path/to/BreachCompilation/
```

### Advanced Features

Chase related emails:
```bash
h8mail -t admin@company.com -ch 10 -k "hunterio=APIKEY"
```

Custom query for usernames:
```bash
h8mail -t johndoe -q username -k "dehashed_email=user@email.com" "dehashed_key=KEY"
```

Parse URLs for email addresses:
```bash
h8mail -u https://company.com/team
```

Export results to both CSV and JSON:
```bash
h8mail -t targets.txt -o results.csv -j results.json
```

Sources: [README.md:162-216]()

## Integration with Core System

The command line interface serves as the entry point for h8mail. It translates user inputs into structured data that the core system can process. Here's how it integrates with the rest of the application:

```mermaid
graph TD
    subgraph "Command Line Interface"
        CLI["Command Line Input"] --> Parser["parse_args()"]
        Parser --> UserArgs["user_args Object"]
    end
    
    subgraph "Core Runner"
        UserArgs --> Runner["h8mail()"]
        Runner --> TargetFactory["target_factory()"]
    end
    
    subgraph "Target Processing"
        TargetFactory --> Targets["Target Objects"]
        Targets --> APIQueries["API Service Queries"]
    end
    
    subgraph "Local Search"
        Runner --> LocalSearches["Local Breach Searches"]
        LocalSearches --> BreachComp["breachcomp_check()"]
        LocalSearches --> LocalSearch["local_search()"]
        LocalSearches --> GzipSearch["local_gzip_search()"]
    end
    
    subgraph "Output System"
        Runner --> Results["Process Results"]
        Results --> PrintResults["print_results()"]
        Results --> SaveCSV["save_results_csv()"]
        Results --> SaveJSON["save_results_json()"]
    end
```

Sources: [h8mail/utils/run.py:33-128](), [h8mail/utils/run.py:131-226]()

The command line interface sets up the configuration that drives the entire h8mail system. It determines:

1. Which targets to search for
2. Which APIs and services to query 
3. Which local files to search
4. How to present and save the results
5. Whether to use advanced features like email chasing

All these settings are captured in the `user_args` object, which is passed to the core system components to guide their operation.

Sources: [h8mail/utils/run.py:228-356](), [h8mail/utils/run.py:131-226]()

---

