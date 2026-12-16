<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/CHANGELOG.md](doc/CHANGELOG.md)

</details>



This document provides an introduction to Osintgram, an OSINT (Open Source Intelligence) tool designed for collecting and analyzing data from Instagram accounts. This page covers the general purpose, features, architecture, and workflow of the Osintgram system.

For information about installation and setup, see [Installation and Setup](#2).

## Purpose and Scope

Osintgram is a Python-based command-line tool that allows users to gather intelligence from public Instagram profiles. It provides an interactive shell for executing various reconnaissance commands to collect information such as user details, followers, media, location data, and more.

The tool is designed for educational purposes to demonstrate OSINT capabilities and techniques that can be performed on social media platforms.

Sources: [README.md:9-15]()

## Key Features

Osintgram provides numerous commands to gather different types of information from target Instagram accounts:

| Category | Commands | Description |
|----------|----------|-------------|
| User Information | `info` | Basic profile information |
| Social Network | `followers`, `followings`, `fwersemail`, `fwingsemail`, `fwersnumber`, `fwingsnumber` | Information about followers and followings |
| Media Analysis | `photos`, `stories`, `propic`, `captions`, `mediatype` | Access to user's media content |
| Interactions | `wcommented`, `wtagged`, `tagged`, `comments` | User interaction data |
| Location Data | `addrs` | Address information from geotagged photos |
| Content Analysis | `hashtags`, `photodes` | Analysis of content patterns |

All commands can output results to the console, and optionally save them as text or JSON files for further analysis.

Sources: [README.md:19-44](), [doc/CHANGELOG.md:1-153]()

## System Architecture

Osintgram follows a modular design pattern with clear separation of concerns between its components.

```mermaid
graph TD
    subgraph "User Interface"
        A["main.py CLI"] 
    end

    subgraph "Core Components"
        B["Osintgram Class (src/Osintgram.py)"]
        C["Configuration (credentials.ini)"]
    end

    subgraph "External Services"
        D["Instagram Private API"]
    end

    subgraph "Output System"
        E["Console Output"]
        F["File Output (text/json)"]
        G["Media Downloads"]
    end

    A -->|"Command Processing"| B
    B -->|"Authentication"| C
    B -->|"API Requests"| D
    D -->|"Response Data"| B
    B -->|"Results"| E
    B -->|"FILE=y"| F
    B -->|"photos/stories/propic"| G
```

Sources: [README.md:57-85]()

## Workflow

The typical workflow for using Osintgram follows these steps:

```mermaid
flowchart LR
    A["Authentication with Instagram"] --> B["Set Target Username"]
    B --> C["Execute Commands"]
    C --> D["View/Export Results"]
    D --> C
```

1. **Authentication**: The user's Instagram credentials (from `credentials.ini`) are used to authenticate with Instagram's API.
2. **Target Selection**: The user specifies a target Instagram username for analysis.
3. **Command Execution**: Various commands are executed to gather specific information.
4. **Output Handling**: Results are displayed in the console and optionally saved to files.

Sources: [README.md:81-84]()

## Command Interface

Osintgram can be used in two primary modes:

1. **Interactive Shell**: Run the tool and execute commands interactively
   ```
   python3 main.py <target_username>
   ```

2. **Direct Command Execution**: Execute a single command and exit
   ```
   python3 main.py <target_username> --command <command>
   ```

The command interface includes features like tab completion, history, and interactive prompts.

Sources: [README.md:81-84](), [doc/CHANGELOG.md:5-7]()

## Deployment Options

Osintgram offers three deployment methods:

```mermaid
graph TD
    subgraph "Deployment Options"
        A["Local Python Installation"] 
        B["Docker Container"]
        C["Docker Compose"]
    end

    subgraph "Requirements"
        D["Python 3 + Dependencies"]
        E["Docker"]
        F["Docker Compose"]
    end

    A -->|"Requires"| D
    B -->|"Requires"| E
    C -->|"Requires"| E
    C -->|"Requires"| F

    subgraph "Configuration"
        G["credentials.ini"]
    end

    A -->|"Uses"| G
    B -->|"Uses"| G
    C -->|"Uses"| G
```

1. **Local Python Installation**: Install dependencies with pip and run directly.
2. **Docker Container**: Build and run using the provided Dockerfile.
3. **Docker Compose**: Use docker-compose with the provided Makefile for simplified deployment.

All methods require proper configuration of Instagram credentials in the `credentials.ini` file.

Sources: [README.md:90-153]()

## Important Notes

- **Disclaimer**: Osintgram is intended for educational purposes only. The contributors do not assume any responsibility for how this tool is used.
- **Account Security**: It is advisable not to use your primary Instagram account when using this tool to avoid potential account restrictions.
- **Private Profiles**: Osintgram can only gather information from public profiles or profiles that your account follows.
- **Rate Limiting**: Instagram may implement rate limiting or require additional verification if suspicious activity is detected.

Sources: [README.md:15-17](), [README.md:52-54]()

## Limitations

- Cannot access content from private profiles unless you are following them
- Subject to Instagram's API limitations and changes
- May trigger Instagram's security mechanisms that require additional verification steps

Sources: [README.md:52-54]()

---

