<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document introduces h8mail, an email OSINT (Open Source Intelligence) and breach hunting tool that helps users discover if email addresses have been compromised in data breaches. It provides a high-level understanding of h8mail's purpose, architecture, and core functionality. For detailed installation instructions, see [Installation](#2), and for usage examples, see [Usage Examples](#4.2).

## What is h8mail?

h8mail is a command-line tool designed to search for compromised credentials and sensitive information related to email addresses. It leverages various data sources, including:

- External breach notification APIs and services
- Local breach data files and collections
- Compressed breach compilations

The tool supports pattern matching, URL parsing, and various search options to help security professionals, penetration testers, and individuals verify if their credentials have been exposed in data breaches.

```mermaid
graph TD
    subgraph "h8mail Overview"
        UserInput["User Input"]
        h8mail["h8mail Core"]
        DataSources["Data Sources"]
        Results["Results"]
        
        UserInput -->|"Emails, URLs, Files"| h8mail
        h8mail -->|"Queries"| DataSources
        DataSources -->|"Breach Data"| h8mail
        h8mail -->|"Processed Findings"| Results
    end
    
    subgraph "Data Sources"
        APIs["External APIs"]
        LocalFiles["Local Breach Files"]
        GzipFiles["Compressed (.gz) Files"]
        BreachComp["Breach Compilation"]
    end
    
    DataSources --- APIs
    DataSources --- LocalFiles
    DataSources --- GzipFiles
    DataSources --- BreachComp
```

Sources: [README.md:8-25]()

## Core Features

h8mail provides a robust set of features for breach hunting and email reconnaissance:

| Feature Category | Capabilities |
|-----------------|--------------|
| Input Processing | • Email pattern matching<br>• URL parsing for emails<br>• Loose pattern searching<br>• Bulk file reading |
| Search Options | • Local file search (cleartext)<br>• Compressed (.gz) file search<br>• Breach Compilation search<br>• Multiple API integrations |
| Advanced Features | • Related email discovery<br>• "Chase" functionality to add found emails to search<br>• Custom queries for usernames, IPs, hashes, etc. |
| Output Options | • Console output with color formatting<br>• CSV export<br>• JSON export<br>• Option to hide passwords for demonstrations |

The tool is designed to be flexible, allowing users to combine different search methods and data sources according to their needs.

Sources: [README.md:36-53]()

## System Architecture

h8mail follows a modular architecture with clear separation between input processing, target handling, data source querying, and result presentation.

```mermaid
flowchart TD
    CLI["Command Line Interface"]
    Runner["h8mail Runner"]
    Target["Target Class"]
    LocalSearch["Local Search System"]
    APIServices["API Services"]
    Results["Results Processing"]
    
    CLI -->|"Parses Arguments"| Runner
    Runner -->|"Creates"| Target
    Runner -->|"Initializes"| LocalSearch
    Target -->|"Queries"| APIServices
    LocalSearch -->|"Searches"| LocalFiles["Local Files"]
    Target -->|"Stores Findings"| Results
    LocalSearch -->|"Provides Findings"| Results
    Results -->|"Formats Output"| OutputFormat["Console/CSV/JSON"]
    
    subgraph "Chase Functionality"
        Target -->|"Discovers Related Emails"| ChaseLogic["Chase Logic"]
        ChaseLogic -->|"Adds New Targets"| Runner
    end
```

### Key Components

1. **Command Line Interface**: Processes user arguments and configures the tool's behavior
2. **Runner**: Core component that orchestrates the entire process
3. **Target Class**: Represents each email/entity being investigated
4. **Local Search System**: Handles searching through local breach files
5. **API Services**: Integrates with external breach notification services
6. **Results Processing**: Aggregates and formats findings

Sources: [README.md:57-158]()

## Supported Data Sources

h8mail can query multiple data sources to find breach information:

### External APIs

```mermaid
graph TD
    Target["Target Class"] --> APIIntegration["API Integration"]
    
    APIIntegration --> HIBP["HaveIBeenPwned v3"]
    APIIntegration --> Hunter["Hunter.io"]
    APIIntegration --> Snusbase["Snusbase"]
    APIIntegration --> LeakLookup["Leak-Lookup"]
    APIIntegration --> EmailRep["Emailrep.io"]
    APIIntegration --> Scylla["Scylla.so"]
    APIIntegration --> Dehashed["Dehashed"]
    APIIntegration --> IntelX["IntelX.io"]
    APIIntegration --> BreachDir["BreachDirectory.org"]
    
    subgraph "API Configuration"
        ConfigFile["Configuration File"]
        CLIApiKeys["Command Line API Keys"]
    end
    
    ConfigFile --> Target
    CLIApiKeys --> Target
```

### Local Data Sources

h8mail can search through various local data sources:

- Plain text breach files
- Gzip compressed breach files
- The "Breach Compilation" dataset (a large collection of breached credentials)

The tool uses multiprocessing for efficient searching through large files, with options for both parallel and single-file processing modes.

Sources: [README.md:62-76]()

## Input and Output System

### Input Types

h8mail accepts several types of input:

- Direct email addresses
- URLs to parse for email addresses
- Files containing targets
- Custom queries (username, hash, IP, domain, password)

### Output Formats

Results can be presented in multiple formats:

- Console output with visual formatting
- CSV files for spreadsheet analysis
- JSON for programmatic processing

A "hide" option is available to mask sensitive information like passwords (showing only the first 4 characters), making the tool suitable for demonstrations.

```mermaid
graph LR
    subgraph "Input Sources" 
        Emails["Email Addresses"]
        URLs["URLs"]
        Files["Files"]
        CustomQuery["Custom Queries"]
    end
    
    subgraph "h8mail Core"
        InputProcessor["Input Processor"]
        Runner["Core Runner"]
        DataSourceQuerier["Data Source Querier"]
        ResultAggregator["Result Aggregator"]
    end
    
    subgraph "Output Formats"
        Console["Console Output"]
        CSV["CSV Export"]
        JSON["JSON Export"]
    end
    
    Emails --> InputProcessor
    URLs --> InputProcessor
    Files --> InputProcessor
    CustomQuery --> InputProcessor
    
    InputProcessor --> Runner
    Runner --> DataSourceQuerier
    DataSourceQuerier --> ResultAggregator
    ResultAggregator --> Console
    ResultAggregator --> CSV
    ResultAggregator --> JSON
```

Sources: [README.md:85-156]()

## Chase Functionality

A unique feature of h8mail is its "chase" capability, which allows for discovering and targeting related email addresses:

1. When enabled, h8mail identifies related email addresses to the original targets
2. These new addresses are automatically added to the target list
3. The tool continues its breach hunting process on these additional targets
4. This can be limited to a specific number of related emails per target

The "power-chase" option extends this functionality by using all available API services to find related emails, creating a more comprehensive search.

Sources: [README.md:144-150]()

## Integration with Other Tools

h8mail is designed to work well in a security toolchain:

- It can read input from other tools' outputs
- Its output formats (especially JSON and CSV) can be easily processed by other tools
- It's included in several security-focused Linux distributions:
  - BlackArch Linux
  - Tsurugi DFIR VM
  - CSI Linux
  - Trace Labs OSINT VM

Sources: [README.md:232-237]()

## Summary

h8mail provides a comprehensive solution for email breach hunting with support for multiple data sources, flexible input/output options, and advanced features like related email chasing. Its modular architecture makes it adaptable to various security investigation workflows and use cases.

For installation instructions, see [Installation](#2), and for detailed usage examples, see [Usage Examples](#4.2). For more information about h8mail's internal architecture, refer to [Technical Architecture](#5).

---

