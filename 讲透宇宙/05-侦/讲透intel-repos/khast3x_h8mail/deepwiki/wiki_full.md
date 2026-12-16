# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/__init__.py](h8mail/__init__.py)
- [setup.py](setup.py)

</details>



This document describes the different methods available for installing and setting up h8mail, an email OSINT and breach hunting tool. h8mail can be installed via package managers, Docker, or from source code, depending on your requirements and environment.

For information about configuring h8mail after installation, see [Configuration](#4.1).

## System Requirements

Before installing h8mail, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python Version | 3.6 or 3.7 |
| Dependencies | `requests` library |
| Operating Systems | Windows, Linux, macOS |

Sources: [setup.py:32-34]()

## Installation Methods Overview

There are three primary methods to install h8mail:

```mermaid
graph TD
    Install["Installation Methods"] --> Pip["pip package manager"]
    Install --> Docker["Docker container"]
    Install --> Source["Source code installation"]
    
    Pip --> PyPI["PyPI repository"]
    PyPI --> PipCommand["pip3 install h8mail"]
    
    Docker --> DockerHub["Docker Hub"]
    DockerHub --> DockerImage["kh4st3x00/h8mail image"]
    
    Source --> GitHub["GitHub repository"]
    GitHub --> Clone["git clone"]
    Clone --> Setup["setup.py install"]
```

Sources: [README.md:57](), [README.md:7]()

## Package Installation

The recommended and simplest method to install h8mail is using pip:

```bash
pip3 install h8mail
```

This command installs h8mail from the Python Package Index (PyPI) along with its dependencies. When installed via pip, h8mail creates a console script entry point that makes the `h8mail` command available system-wide.

```mermaid
flowchart TD
    PipInstall["pip3 install h8mail"] --> SetupPy["setup.py execution"]
    SetupPy --> InstallDeps["Install dependencies (requests)"]
    SetupPy --> CreateEntryPoint["Create console script entry point"]
    CreateEntryPoint --> EntryPointMapping["h8mail = h8mail.__main__:main"]
    EntryPointMapping --> CommandAvailable["h8mail command available"]
```

Sources: [README.md:57](), [setup.py:46](), [setup.py:18-22]()

The package requires only the `requests` library as a dependency, which pip will automatically install if not already present on your system.

## Docker Installation

For containerized usage, h8mail is available as a Docker image:

```bash
# Pull the Docker image
docker pull kh4st3x00/h8mail

# Run h8mail within a container
docker run -it kh4st3x00/h8mail --help
```

Running h8mail in a Docker container provides isolation and ensures consistent environment across different systems. This method is particularly useful in security-focused environments or when you don't want to install Python packages directly on your system.

Sources: [README.md:7]()

## Installation from Source

To install h8mail directly from the source code:

```bash
# Clone the repository
git clone https://github.com/khast3x/h8mail.git

# Enter the directory
cd h8mail

# Install dependencies
pip3 install -r requirements.txt

# Install h8mail
python3 setup.py install
```

This method is useful for accessing the latest unreleased features or for development purposes.

Sources: [setup.py:25-50]()

## Package Structure

After installation, h8mail has the following package structure:

```mermaid
graph TD
    Package["h8mail Package"] --> Init["__init__.py: Top-level package"]
    Package --> Main["__main__.py: CLI entry point"]
    Package --> Utils["utils/: Helper modules"]
    
    Utils --> Version["version.py: Version information"]
    Utils --> Helpers["Other utility modules"]
    
    Main --> ArgumentParser["Argument parsing functionality"]
    Main --> Runner["Core runner execution"]
```

Sources: [h8mail/__init__.py:1-9](), [setup.py:46]()

## Verification

To verify that h8mail has been correctly installed, run:

```bash
h8mail --help
```

This command should display the help message showing all available command-line options. If this command works, h8mail is properly installed and ready to use.

The output should look similar to this:

```
usage: h8mail [-h] [-t USER_TARGETS [USER_TARGETS ...]]
              [-u USER_URLS [USER_URLS ...]] [-q USER_QUERY] [--loose]
              [-c CONFIG_FILE [CONFIG_FILE ...]] [-o OUTPUT_FILE]
              [-j OUTPUT_JSON] [-bc BC_PATH] [-sk]
              [-k CLI_APIKEYS [CLI_APIKEYS ...]]
              [-lb LOCAL_BREACH_SRC [LOCAL_BREACH_SRC ...]]
              [-gz LOCAL_GZIP_SRC [LOCAL_GZIP_SRC ...]] [-sf]
              [-ch [CHASE_LIMIT]] [--power-chase] [--hide] [--debug]
              [--gen-config]

Email information and password lookup tool
```

Sources: [README.md:87-157]()

## Integration with Other Systems

h8mail has been included in several security-focused Linux distributions:

- BlackArch Linux
- Tsurugi DFIR VM
- CSI Linux
- Trace Labs OSINT VM

This indicates its utility and reliability for security research and digital forensics.

Sources: [README.md:232-236]()

---

# Page: Package Installation

# Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [h8mail/__init__.py](h8mail/__init__.py)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing h8mail using package managers. For Docker-based installation, please refer to [Docker Installation](#2.2).

## Overview

h8mail is a Python-based tool designed for email OSINT and breach hunting. The package is available through PyPI (Python Package Index), making installation straightforward on most platforms. As noted in the README, h8mail has a minimal dependency footprint, requiring only the `requests` library.

```mermaid
flowchart TD
    Start["Begin Installation"] --> Check["Check Python Version\n(3.6+ Required)"]
    Check --> Install["Install via pip"]
    Install --> Verify["Verify Installation"]
    Verify --> Config["Optional: Generate Config File"]
    
    style Start fill:#f9f9f9
    style Check fill:#f9f9f9
    style Install fill:#f9f9f9
    style Verify fill:#f9f9f9
    style Config fill:#f9f9f9
```

Sources: [README.md:57](), [setup.py:32-33]()

## System Requirements

Before installing h8mail, ensure your system meets these requirements:

| Requirement | Details |
|-------------|---------|
| Python Version | 3.6 or higher |
| Operating Systems | Windows, Linux, macOS |
| Disk Space | Minimal (<5MB) |
| Dependencies | requests library (automatically installed) |

Sources: [README.md:5-6](), [setup.py:32-33]()

## Installation via pip

The recommended installation method is using pip, Python's package manager:

```bash
pip3 install h8mail
```

This command will:
1. Download the h8mail package from PyPI
2. Install the required dependency (`requests`)
3. Set up the command-line entry point

Sources: [README.md:57](), [README.md:41]()

## Code Structure Relationship

```mermaid
flowchart TD
    subgraph "Package Management"
        PyPI["PyPI Repository"] --> Package["h8mail Package"]
        Package --> Setup["setup.py"]
        Setup --> EntryPoint["Entry Point:\nh8mail.__main__.main()"]
    end
    
    subgraph "Runtime Components"
        EntryPoint --> CLI["Command Line Interface"]
        CLI --> Runner["h8mail Core Runner"]
    end
    
    Setup -.-> Dependencies["Dependencies:\nrequests"]
```

Sources: [setup.py:46-50](), [README.md:41]()

## Installation from Source

For developers or users who want to install from source:

1. Clone the repository:
   ```bash
   git clone https://github.com/khast3x/h8mail.git
   cd h8mail
   ```

2. Install using setup.py:
   ```bash
   python3 setup.py install
   ```

Alternatively, you can use the Makefile:
```bash
make install
```

Sources: [Makefile:74-75]()

## Verifying Installation

After installation, verify that h8mail is properly installed by running:

```bash
h8mail --help
```

You should see the help menu with available commands and options, similar to the one shown in the README.

Sources: [README.md:86-157]()

## Package Dependencies Analysis

```mermaid
graph TD
    h8mail["h8mail Package"] --> Requests["requests Library"]
    
    subgraph "Entry Point Structure"
        EntryPoint["h8mail = h8mail.__main__:main"] --> MainModule["__main__.py"]
        MainModule --> RunnerModule["Runner Module"]
    end
    
    h8mail --- EntryPoint
```

Sources: [setup.py:18-22](), [setup.py:46]()

## Optional: Generating Configuration File

After installation, you can generate a configuration file template to set up API keys:

```bash
h8mail --gen-config
# or
h8mail -g
```

This creates an `h8mail_config.ini` file in your current working directory.

Sources: [README.md:154-156]()

## Troubleshooting Common Issues

### Permission Errors

If you encounter permission errors during installation, try:

```bash
pip3 install h8mail --user
```

### Command Not Found

If `h8mail` command is not found after installation, ensure that your Python scripts directory is in your PATH.

For Linux/macOS:
```bash
export PATH="$PATH:$(python3 -m site --user-base)/bin"
```

For Windows:
```bash
# Add to your PATH environment variable
%APPDATA%\Python\Python3x\Scripts
```

## Distribution Availability

h8mail is included in several specialized security distributions:

- BlackArch Linux
- Tsurugi DFIR VM
- CSI Linux
- Trace Labs OSINT VM

Sources: [README.md:232-236]()

## Upgrading h8mail

To upgrade to the latest version:

```bash
pip3 install --upgrade h8mail
```

This ensures you have the most recent features and security updates.

---

# Page: Docker Installation

# Docker Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [h8mail/__main__.py](h8mail/__main__.py)

</details>



This document provides instructions for installing and running h8mail using Docker. Docker allows you to run h8mail in an isolated container without having to install it or its dependencies directly on your system. For information about installing h8mail as a Python package, see [Package Installation](#2.1).

## Overview of Docker Installation

h8mail can be installed and run using Docker in two ways:
1. Pulling the pre-built image from Docker Hub
2. Building a custom Docker image from source

Using Docker with h8mail offers several advantages:
- Consistent environment across different operating systems
- No need to install Python or dependencies on your host system
- Isolation from other system components
- Easy to upgrade by pulling a new image

```mermaid
flowchart TD
    User["User"] --> |"Pull Image"| DockerHub["Docker Hub Repository\nkh4st3x00/h8mail"]
    User --> |"Build Image"| LocalBuild["Local Dockerfile Build"]
    DockerHub --> Container["Docker Container\nRunning h8mail"]
    LocalBuild --> Container
    Container --> |"Execute Commands"| H8mailCLI["h8mail CLI"]
    H8mailCLI --> |"Process Targets"| Results["Search Results"]
```

Sources: [Dockerfile:1-10](), [README.md:7]()

## Prerequisites

Before using h8mail with Docker, ensure that:
1. Docker is installed on your system
   - [Docker Desktop](https://www.docker.com/products/docker-desktop) for Windows/Mac
   - Docker Engine for Linux
2. You have internet access to pull the image (for pre-built option)

## Using the Pre-built Docker Image

The official h8mail Docker image is available on Docker Hub as `kh4st3x00/h8mail`.

### Pulling the Image

To download the latest h8mail Docker image:

```bash
docker pull kh4st3x00/h8mail
```

### Basic Usage

The h8mail Docker container is configured with `h8mail` as its entrypoint, meaning any arguments you pass to `docker run` will be passed directly to the h8mail command.

To view the h8mail help message:

```bash
docker run --rm kh4st3x00/h8mail -h
```

### Running h8mail with Docker

When running h8mail in Docker, you'll need to consider:
1. How to pass input files to the container
2. How to retrieve output files from the container

To achieve this, you can use Docker volumes to mount directories from your host system into the container.

```mermaid
flowchart LR
    subgraph "Host System"
        HostInput["Input Files\n(targets.txt, config.ini)"]
        HostOutput["Output Files\n(results.csv, results.json)"]
    end
    
    subgraph "Docker Container"
        ContainerInput["/mnt/input/"]
        ContainerOutput["/mnt/output/"]
        H8mail["h8mail Command"]
    end
    
    HostInput --> |"Volume Mount"| ContainerInput
    ContainerInput --> H8mail
    H8mail --> ContainerOutput
    ContainerOutput --> |"Volume Mount"| HostOutput
```

Sources: [Dockerfile:7-9]()

### Examples

#### Query a single email target:

```bash
docker run --rm kh4st3x00/h8mail -t target@example.com
```

#### Query using a targets file (with volume mounting):

```bash
docker run --rm -v $(pwd):/data kh4st3x00/h8mail -t /data/targets.txt
```

#### Query with API keys from a config file and output to CSV:

```bash
docker run --rm -v $(pwd):/data kh4st3x00/h8mail -t /data/targets.txt -c /data/config.ini -o /data/results.csv
```

#### Search local breach files:

```bash
docker run --rm -v $(pwd):/data -v /path/to/breaches:/breaches kh4st3x00/h8mail -t /data/targets.txt -lb /breaches
```

## Building a Custom Docker Image

If you want to modify h8mail or use a specific version, you can build your own Docker image from the source code.

### Clone the Repository

```bash
git clone https://github.com/khast3x/h8mail.git
cd h8mail
```

### Build the Docker Image

```bash
docker build -t h8mail .
```

This command builds a Docker image using the Dockerfile in the h8mail repository.

Let's look at what happens during the build process:

```mermaid
flowchart TD
    BaseImage["Python 3 Alpine Base Image"] --> AddPackages["Install git and bash"]
    AddPackages --> CreateWorkdir["Create /h8mail workdir"]
    CreateWorkdir --> InstallRequests["Install requests Python package"]
    InstallRequests --> CopyCode["Copy h8mail code to container"]
    CopyCode --> InstallH8mail["Run setup.py install"]
    InstallH8mail --> SetEntrypoint["Set h8mail as entrypoint"]
    SetEntrypoint --> Image["Final h8mail Docker Image"]
```

Sources: [Dockerfile:1-10]()

The Dockerfile performs the following steps:
1. Starts with Python 3 Alpine as the base image
2. Installs git and bash packages
3. Creates and sets a working directory called 'h8mail'
4. Installs the Python 'requests' package
5. Copies the h8mail codebase into the container
6. Runs setup.py to install h8mail
7. Sets 'h8mail' as the entrypoint and '-h' as the default command

### Run Your Custom Image

After building your custom image, you can run it the same way as the pre-built image:

```bash
docker run --rm h8mail -t target@example.com
```

## Best Practices

1. **Mount volumes for persistent data**: Use `-v` flag to mount directories for input and output files.
2. **Use the --rm flag**: This removes the container after it exits, preventing unused containers from accumulating.
3. **Consider using Docker Compose** for complex setups with multiple volume mounts or environment variables.

## Troubleshooting

### Common Issues

1. **Permission issues with mounted volumes**:
   - Ensure the directory you're mounting has appropriate permissions
   - Try using absolute paths for mounting directories

2. **Container exits immediately**:
   - This is normal behavior as h8mail exits after completing its task
   - Check the command output for any errors

3. **Unable to pull the Docker image**:
   - Verify your internet connection
   - Check if Docker Hub is accessible from your network

Sources: [Dockerfile:1-10](), [README.md:7]()

## Advanced Configuration

### Using Environment Variables for API Keys

Instead of using a config file, you can pass API keys as environment variables:

```bash
docker run --rm -e HUNTERIO_KEY=your_key_here kh4st3x00/h8mail -t target@example.com
```

### Creating a Docker Compose File

For more complex setups, you might want to create a `docker-compose.yml` file:

```yaml
version: '3'
services:
  h8mail:
    image: kh4st3x00/h8mail
    volumes:
      - ./input:/data/input
      - ./output:/data/output
    command: -t /data/input/targets.txt -o /data/output/results.csv
```

Then run it with:

```bash
docker-compose up
```

Sources: [Dockerfile:7-9]()

## Summary

Running h8mail in Docker provides a clean, isolated environment for your OSINT investigations. Whether you use the pre-built image or build your own, Docker makes it easy to use h8mail across different operating systems without dealing with dependencies or installation issues.

Remember that while Docker provides isolation, you still need to manage API keys and sensitive data securely. Consider using environment variables or mounted config files for API keys rather than hardcoding them in your Docker commands.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



This page explains the fundamental concepts and components of h8mail, providing a technical overview of how the system works. It covers the core architecture, data flow, and key classes that power h8mail's email breach hunting capabilities. For specific installation instructions, see [Installation](#2), and for detailed command line usage, see [Command Line Interface](#4).

## System Overview

h8mail is an email OSINT and breach hunting tool that searches for compromised credentials across multiple data sources. The system consists of several key components that work together to provide comprehensive breach information for target emails or other identifiers.

```mermaid
graph TD
    Input["User Input"] -->|"targets, URLs, files"| Parser["Argument Parser"]
    Parser --> Runner["h8mail Runner"]
    Runner --> TargetFactory["Target Factory"]
    TargetFactory -->|"creates"| Target["Target Objects"]
    
    Target -->|"query"| ExternalAPIs["External API Services"]
    Target -->|"query"| LocalSearch["Local Search"]
    
    ExternalAPIs -->|"results"| Target
    LocalSearch -->|"results"| Target
    
    Target -->|"aggregated data"| Results["Results"]
    Results --> OutputFormats["Output Formats"]
    
    subgraph "Data Sources"
        ExternalAPIs
        LocalFiles["Local Breach Files"]
        BreachComp["Breach Compilation"]
    end
    
    subgraph "Output Formats"
        Console["Console Output"]
        CSV["CSV Export"]
        JSON["JSON Export"]
    end
    
    LocalSearch --> LocalFiles
    LocalSearch --> BreachComp
    
    OutputFormats --> Console
    OutputFormats --> CSV
    OutputFormats --> JSON
    
    Target -->|"related emails"| Chase["Chase System"]
    Chase -->|"new targets"| TargetFactory
```

Sources: [h8mail/utils/run.py:131-227](), [h8mail/utils/classes.py:35-103]()

## Target System

The Target System is the core of h8mail, responsible for processing individual email addresses or other identifiers and querying various data sources for breach information.

### Target Class

The `target` class is the main class used to create and follow breach data for each input target. It manages API requests, stores found data, and keeps track of compromised credential counts.

```mermaid
classDiagram
    class target {
        +String target_data
        +Int pwned
        +List data
        +Dict headers
        +Boolean debug
        +make_request()
        +get_hibp3()
        +get_scylla()
        +get_hunterio_public()
        +get_hunterio_private()
        +get_intelx()
        +get_emailrepio()
        +get_snusbase()
        +get_leaklookup_pub()
        +get_leaklookup_priv()
        +get_dehashed()
        +get_breachdirectory()
        +not_exists()
    }
```

Sources: [h8mail/utils/classes.py:35-103](), [h8mail/utils/classes.py:113-900]()

### Target Factory

The Target Factory creates `target` objects for each user input and initiates the appropriate API requests based on user configuration. This function:

1. Receives a list of email targets and user arguments
2. Fetches API keys from config files or command line
3. Creates a `target` object for each target
4. Executes appropriate methods on each target based on available API keys
5. Handles chasing logic for discovering related emails

```mermaid
flowchart TD
    Init["Initialize Targets"] -->|"remove duplicates"| GetConfig["Get API Keys"]
    GetConfig --> TargetLoop["Process Each Target"]
    
    subgraph "Target Processing"
        TargetLoop --> CreateTarget["Create target Object"]
        CreateTarget --> DefaultChecks["Perform Default Checks"]
        DefaultChecks --> APIChecks["Perform API-Key Specific Checks"]
        APIChecks --> ChaseCheck["Chase Related Emails?"]
        ChaseCheck -->|"Yes"| ChaseEmails["Find & Process Related Emails"]
        ChaseCheck -->|"No"| FinishTarget["Add to Finished Targets"]
        ChaseEmails --> FinishTarget
    end
    
    TargetLoop -->|"all targets processed"| ReturnTargets["Return Processed Targets"]
```

Sources: [h8mail/utils/run.py:33-128]()

## Data Sources

h8mail queries multiple data sources to find breach information for targets. These sources can be categorized into external APIs and local breach data.

### External API Services

h8mail supports various external API services that provide breach information:

| Service | API Method | Purpose | Key Required |
|---------|------------|---------|--------------|
| HaveIBeenPwned (v3) | `get_hibp3()` | Email breach data | Yes |
| Hunter.io | `get_hunterio_public()` / `get_hunterio_private()` | Related emails | Public: No, Private: Yes |
| Emailrep.io | `get_emailrepio()` | Email reputation | Optional |
| Snusbase | `get_snusbase()` | Cleartext passwords, hashes | Yes |
| Leak-Lookup | `get_leaklookup_pub()` / `get_leaklookup_priv()` | Breach data | Yes |
| Scylla.so | `get_scylla()` | Breach data | No |
| Dehashed | `get_dehashed()` | Comprehensive breach data | Yes |
| IntelX.io | `get_intelx()` | Comprehensive breach data | Yes |
| BreachDirectory.org | `get_breachdirectory()` | Breach data | Yes |

Sources: [h8mail/utils/classes.py:113-900](), [h8mail/utils/run.py:76-116]()

### Local Breach Data

h8mail can search through local breach files for target information:

```mermaid
graph LR
    BreachInput["Breach Input"]
    
    BreachInput --> TextFiles["Plain Text Files"]
    BreachInput --> GZipFiles["GZip Compressed Files"]
    BreachInput --> BreachComp["Breach Compilation"]
    
    TextFiles -->|"local_search()"| Targets["Target Objects"]
    GZipFiles -->|"local_gzip_search()"| Targets
    BreachComp -->|"breachcomp_check()"| Targets
    
    subgraph "Local Breach Target"
        LBT["local_breach_target Class"]
        LBT --> |"target"| TargetData["Target Data"]
        LBT --> |"filepath"| FilePath["File Path"]
        LBT --> |"line"| Line["Line Number"]
        LBT --> |"content"| Content["Breach Content"]
    end
    
    TextFiles --> LBT
    GZipFiles --> LBT
```

Sources: [h8mail/utils/classes.py:13-32](), [h8mail/utils/run.py:194-218]()

### Local Breach Target

The `local_breach_target` class is used when performing local file searches. This class stores found data to be later appended to the existing target objects.

```mermaid
classDiagram
    class local_breach_target {
        +String target
        +String filepath
        +Int line
        +String content
        +dump()
    }
```

Sources: [h8mail/utils/classes.py:13-32]()

## Request System

The request system in h8mail is responsible for making HTTP requests to the various API endpoints and handling the responses. It's implemented in the `make_request` method of the `target` class.

```mermaid
flowchart TD
    MakeRequest["make_request()"] -->|"Prepare request"| SendRequest["Send HTTP Request"]
    SendRequest --> HandleResponse["Handle Response"]
    HandleResponse -->|"Success"| ProcessData["Process Data"]
    HandleResponse -->|"Error"| LogError["Log Error"]
    
    subgraph "Request Parameters"
        URL["URL"]
        Method["Method (GET/POST)"]
        Headers["Headers (User-Agent)"]
        Timeout["Timeout"]
        Data["Request Data"]
        Auth["Authentication"]
    end
    
    URL --> MakeRequest
    Method --> MakeRequest
    Headers --> MakeRequest
    Timeout --> MakeRequest
    Data --> MakeRequest
    Auth --> MakeRequest
    
    ProcessData --> TargetData["Update Target Data"]
```

Sources: [h8mail/utils/classes.py:67-111]()

## Chase System

The Chase System is a feature that allows h8mail to discover and follow related email addresses found during the search process. This creates a feedback loop that can uncover additional breached accounts.

```mermaid
flowchart TD
    Target["Target Email"] --> Process["Process Target"]
    Process -->|"Find related emails"| RelatedEmails["Related Emails"]
    RelatedEmails -->|"Chase limit > 0"| NewTargets["Add as New Targets"]
    NewTargets --> TargetFactory["Target Factory"]
    TargetFactory --> Process
    
    subgraph "Chase Sources"
        Hunter["Hunter.io API"]
        Emailrep["Emailrep.io"]
        Snusbase["Snusbase"]
        LeakLookup["Leak-Lookup"]
    end
    
    Hunter --> RelatedEmails
    Emailrep --> RelatedEmails
    Snusbase --> RelatedEmails
    LeakLookup --> RelatedEmails
    
    Process -->|"Chase limit = 0"| FinishTarget["Finish Target Processing"]
```

Sources: [h8mail/utils/run.py:119-126]()

## Output System

The Output System in h8mail is responsible for presenting the results of the breach search to the user. Results can be displayed in the console and optionally exported to CSV or JSON formats.

```mermaid
flowchart TD
    BreachedTargets["Breached Targets"] --> PrintResults["print_results()"]
    PrintResults --> Console["Console Output"]
    
    BreachedTargets --> OutputCheck["Check Output Options"]
    OutputCheck -->|"CSV requested"| SaveCSV["save_results_csv()"]
    OutputCheck -->|"JSON requested"| SaveJSON["save_results_json()"]
    
    SaveCSV --> CSVFile["CSV File"]
    SaveJSON --> JSONFile["JSON File"]
    
    BreachedTargets --> PrintSummary["print_summary()"]
    PrintSummary --> SummaryOutput["Summary Statistics"]
```

Target data structure in the output:

| Field | Description |
|-------|-------------|
| `target` | The email or identifier being searched |
| `pwned` | Count of breach occurrences found |
| `data` | List of tuples containing (source, data) |

Sources: [h8mail/utils/run.py:220-226]()

## Data Flow

This diagram illustrates the complete data flow through the h8mail system, from user input to output presentation:

```mermaid
flowchart TD
    UserInput["User Input"] -->|"parse_args()"| ParsedArgs["Parsed Arguments"]
    ParsedArgs --> ProcessTargets["Process Targets"]
    
    subgraph "Target Processing"
        ProcessTargets --> ExtractEmails["Extract Emails"]
        ExtractEmails --> DeduplicateTargets["Deduplicate Targets"]
        DeduplicateTargets --> TargetFactory["target_factory()"]
        TargetFactory --> BreachedTargets["Breached Targets"]
    end
    
    BreachedTargets --> LocalBreachCheck["Check Local Breaches"]
    
    subgraph "Local Breach Processing"
        LocalBreachCheck -->|"--bc-path"| BreachComp["breachcomp_check()"]
        LocalBreachCheck -->|"--local-breach"| LocalSearch["local_search()"]
        LocalBreachCheck -->|"--gzip"| GzipSearch["local_gzip_search()"]
    end
    
    LocalBreachCheck --> FinalizeResults["Finalize Results"]
    FinalizeResults --> OutputResults["Output Results"]
    
    subgraph "Output Processing"
        OutputResults --> PrintConsole["Print to Console"]
        OutputResults -->|"--output"| SaveCSV["Save to CSV"]
        OutputResults -->|"--json"| SaveJSON["Save to JSON"]
    end
```

Sources: [h8mail/utils/run.py:131-227]()

## Key Configuration Concepts

h8mail's behavior can be customized through various configuration options:

1. **API Keys**: Required for most external services, can be provided via config file or command line
2. **Query Types**: Supports different types of queries (email, username, password, ip, hash, domain)
3. **Output Control**: Options for formatting output and hiding sensitive data
4. **Search Options**: Controls for local breach searches and processing methods
5. **Chase Settings**: Configuration for following related emails

```mermaid
graph TD
    Config["Configuration Options"]
    
    Config --> APIConfig["API Configuration"]
    Config --> QueryConfig["Query Configuration"]
    Config --> OutputConfig["Output Configuration"]
    Config --> SearchConfig["Search Configuration"]
    Config --> ChaseConfig["Chase Configuration"]
    
    APIConfig --> ConfigFile["Configuration File"]
    APIConfig --> CLIKeys["Command Line Keys"]
    
    QueryConfig --> EmailQuery["Email Query"]
    QueryConfig --> CustomQuery["Custom Query"]
    QueryConfig --> LooseSearch["Loose Search"]
    
    OutputConfig --> ConsoleOutput["Console Output"]
    OutputConfig --> CSVOutput["CSV Output"]
    OutputConfig --> JSONOutput["JSON Output"]
    OutputConfig --> HidePasswords["Hide Passwords"]
    
    SearchConfig --> LocalBreaches["Local Breaches"]
    SearchConfig --> GzipBreaches["Gzip Breaches"]
    SearchConfig --> BreachComp["Breach Compilation"]
    SearchConfig --> SingleFile["Single File Mode"]
    
    ChaseConfig --> ChaseLimit["Chase Limit"]
    ChaseConfig --> PowerChase["Power Chase"]
```

Sources: [h8mail/utils/run.py:228-356]()

## Summary

h8mail's architecture is built around several core concepts:

1. **The Target System**: Processes individual targets (emails, usernames, etc.) through the `target` class
2. **Data Sources**: Queries both external APIs and local breach files for information
3. **Request System**: Handles HTTP requests to various services through `make_request()`
4. **Chase System**: Discovers and follows related email addresses
5. **Output System**: Presents results in console, CSV, or JSON formats

These components work together to provide a comprehensive breach hunting tool that can search multiple sources and present useful results to security researchers.

Sources: [h8mail/utils/run.py:131-227](), [h8mail/utils/classes.py:35-103]()

---

# Page: Target System

# Target System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/chase.py](h8mail/utils/chase.py)
- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



The Target System is the core component of h8mail that processes individual email addresses or other identifiers (like usernames, passwords, IPs, hashes, or domains) to discover if they have been compromised in data breaches. This page explains how the Target System works, how it interacts with external APIs and local breach data, and how it stores and processes found information.

For information about the various data sources h8mail can query, see [Data Sources](#3.2). For details on the Chase functionality that finds related email addresses, see [Chase System](#5.3).

## Core Components

The Target System consists of several key components that work together to process targets and retrieve breach information:

1. **Target Class** - Defines the primary data structure for managing individual targets
2. **Target Factory** - Creates and processes collections of targets from user input
3. **API Integration Methods** - Connect to various external breach databases
4. **Local Breach Search Integration** - Links targets to local breach data

### Target Class Structure

```mermaid
classDiagram
    class target {
        +String target
        +Int pwned
        +List data
        +Dict headers
        +Boolean debug
        +__init__(target_data, debug)
        +not_exists(pattern)
        +make_request(url, method, timeout, etc.)
        +get_hibp3(api_key)
        +get_emailrepio(api_key)
        +get_scylla(user_query)
        +get_hunterio_public()
        +get_hunterio_private(api_key)
        +get_snusbase(api_url, api_key, user_query)
        +get_leaklookup_pub(api_key)
        +get_leaklookup_priv(api_key, user_query)
        +get_weleakinfo_priv(api_key, user_query)
        +get_weleakinfo_pub(api_key)
        +get_dehashed(api_email, api_key, user_query)
        +get_intelx(api_keys)
        +get_breachdirectory(user, passw, user_query)
    }
    
    class local_breach_target {
        +String target
        +String filepath
        +Int line
        +String content
        +__init__(target_data, fp, ln, content)
        +dump()
    }
    
    target --> local_breach_target : "converted via local_to_targets()"
```

Sources: [h8mail/utils/classes.py:13-35](), [h8mail/utils/classes.py:35-901]()

The `target` class is the fundamental unit of the Target System. It contains methods for querying various breach databases and APIs, and stores found data in a structured format.

## Target Processing Workflow

The following diagram illustrates how a target is processed through the h8mail system:

```mermaid
flowchart TD
    A["User Input"] --> B["Target Factory"]
    B --> |"Creates targets"| C["target objects"]
    C --> |"API queries"| D["External APIs"]
    D --> |"Results"| C
    C --> |"Local search"| E["Local Breach Files"]
    E --> |"Results"| F["local_breach_target objects"]
    F --> |"Convert via local_to_targets()"| C
    C --> G["Results Output"]
    
    subgraph "Target Processing Flow"
        C
        D
        E
        F
    end
```

Sources: [h8mail/utils/run.py:33-128](), [h8mail/utils/run.py:131-226]()

## Target Initialization and Data Storage

When a target is created, it initializes several key attributes:

- `target` - The email address or identifier being investigated
- `pwned` - A counter that tracks how many breaches were found
- `data` - A list of tuples storing found breach information
- `headers` - HTTP headers used for API requests

The target object's data structure stores breach information as tuples in the format `(source_type, breach_data)`. For example:

```
('HIBP3', 'Adobe')
('SCYLLA_PASSWORD', 'password123')
('EMAILREP_SOCIAL', 'Twitter')
```

This format allows for easy categorization and display of breach information by source.

Sources: [h8mail/utils/classes.py:41-58]()

## Target Factory

The Target Factory is responsible for creating and processing multiple target objects, managing API configurations, and handling the chase functionality.

```mermaid
flowchart TD
    A["target_factory()"] --> B["Parse config file"]
    B --> C["Get API keys"]
    C --> D["For each target"]
    D --> E["Create target object"]
    E --> F["Process default queries"]
    F --> G["Process API queries"]
    G --> H["Process local searches"]
    H --> I["Chase related emails?"]
    I --> |"Yes"| J["Recursive call to target_factory()"]
    I --> |"No"| K["Return finished targets"]
    J --> K
    
    subgraph "Target Factory Process"
        D
        E
        F
        G
        H
        I
    end
```

Sources: [h8mail/utils/run.py:33-128]()

The `target_factory` function in `run.py` manages the creation and processing of target objects:

1. It receives a list of email addresses and user arguments
2. It fetches API keys from config files
3. For each target, it creates a new `target` object
4. It runs appropriate API queries based on available API keys
5. It handles the chase logic to find related emails
6. It returns a list of processed target objects

## Making API Requests

The `target` class uses a common `make_request` method to handle all HTTP requests to external APIs:

```mermaid
flowchart LR
    A["target.make_request()"] --> B["Format request"]
    B --> C["Send HTTP request"]
    C --> D["Process response"]
    D --> |"Success"| E["Return response"]
    D --> |"Failure"| F["Error handling"]
    F --> G["Log error"]
    G --> E
```

Sources: [h8mail/utils/classes.py:67-111]()

This method provides a standardized way to handle API requests with proper error handling, debugging, and consistent HTTP headers. It supports various HTTP methods, timeouts, redirects, and authentication methods.

## API Integration Architecture

The Target System integrates with multiple external APIs to gather breach information:

```mermaid
flowchart TD
    A["target object"] --> B["make_request()"]
    
    B --> C["HaveIBeenPwned v3"]
    B --> D["Hunter.io"]
    B --> E["EmailRep.io"]
    B --> F["Snusbase"]
    B --> G["Leak-Lookup"]
    B --> H["IntelX.io"]
    B --> I["Dehashed.com"]
    B --> J["Scylla.so"]
    B --> K["BreachDirectory.org"]
    
    subgraph "API Services"
        C
        D
        E
        F
        G
        H
        I
        J
        K
    end
    
    L["API Keys Config"] --> A
```

Sources: [h8mail/utils/classes.py:114-900]()

Each API integration method in the `target` class follows a similar pattern:

1. Log the search attempt
2. Format the appropriate API URL and parameters
3. Make the request using the `make_request` method
4. Parse the response and extract breach data
5. Add findings to the target's `data` list
6. Increment the `pwned` counter when breaches are found

## Target System and Chase Integration

The Target System integrates with the Chase System to find related email addresses:

```mermaid
flowchart TD
    A["target_factory()"] --> B["Create target object"]
    B --> C["Process APIs"]
    C --> D["Chase enabled?"]
    D --> |"No"| E["Return targets"]
    D --> |"Yes"| F["Call chase()"]
    F --> G["Extract related emails"]
    G --> H["Recursive call to target_factory()"]
    H --> E
    
    subgraph "Chase Integration"
        D
        F
        G
        H
    end
```

Sources: [h8mail/utils/run.py:118-127](), [h8mail/utils/chase.py:7-46]()

When the chase functionality is enabled:

1. After processing a target, the system checks if chase is enabled
2. If enabled, it extracts related email addresses from the target's data
3. These new email addresses are added to the target list
4. The target factory is called recursively with the new targets
5. This continues until the chase limit is reached

## Local Breach Target Integration

The Target System also integrates with the Local Search System through the `local_breach_target` class:

```mermaid
flowchart TD
    A["Local breach files"] --> B["local_search()"]
    B --> C["Find matches"]
    C --> D["Create local_breach_target objects"]
    D --> E["local_to_targets()"]
    E --> F["Update target objects"]
    
    subgraph "Local Breach Integration"
        B
        C
        D
        E
    end
```

Sources: [h8mail/utils/classes.py:13-33](), [h8mail/utils/run.py:194-218]()

The `local_breach_target` class stores information about matches found in local breach files:
- `target` - The email address that matched
- `filepath` - The file where the match was found
- `line` - The line number of the match
- `content` - The content of the matching line

The `local_to_targets` function then converts these objects into data that can be added to the main target objects.

## Data Flow Through the Target System

The following diagram shows the complete data flow through the Target System:

```mermaid
flowchart TD
    A["User Input"] --> B["h8mail()"]
    B --> C["target_factory()"]
    C --> D["Create target objects"]
    D --> E["Process APIs"]
    E --> F["Store results in target.data"]
    
    B --> G["Local breach search"]
    G --> H["Create local_breach_target objects"]
    H --> I["local_to_targets()"]
    I --> F
    
    F --> J["print_results()"]
    F --> K["save_results_csv()"]
    F --> L["save_results_json()"]
    
    subgraph "Target Data Flow"
        D
        E
        F
        G
        H
        I
    end
```

Sources: [h8mail/utils/run.py:131-226]()

## Target Attributes and Methods

The table below summarizes the key attributes and methods of the `target` class:

| Attribute/Method | Description |
|------------------|-------------|
| `target` | The email address or identifier being investigated |
| `pwned` | Counter for tracking found breaches |
| `data` | List of tuples storing breach information |
| `headers` | HTTP headers for API requests |
| `not_exists(pattern)` | Checks if a pattern already exists in the data |
| `make_request(...)` | Common method for making HTTP requests |
| `get_*` methods | Individual methods for querying specific APIs |

Sources: [h8mail/utils/classes.py:35-111]()

## Conclusion

The Target System is the core component of h8mail that handles the processing of individual email addresses or other identifiers. It provides a unified interface for querying multiple breach databases and APIs, and stores the results in a structured format. The system is modular and extensible, allowing for easy addition of new data sources.

The Target System works in conjunction with the [Local Search System](#5.2) to find matches in local breach files, and with the [Chase System](#5.3) to find related email addresses. The results from the Target System can be formatted and output in various ways, as described in the [Output System](#3.3).

---

# Page: Data Sources

# Data Sources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/breachcompilation.py](h8mail/utils/breachcompilation.py)
- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/intelx.py](h8mail/utils/intelx.py)
- [h8mail/utils/intelx_helpers.py](h8mail/utils/intelx_helpers.py)
- [h8mail/utils/localgzipsearch.py](h8mail/utils/localgzipsearch.py)
- [h8mail/utils/localsearch.py](h8mail/utils/localsearch.py)
- [h8mail/utils/summary.py](h8mail/utils/summary.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the various data sources h8mail can use to find breached credentials and related information. It explains both external API services and local file sources, how they're integrated into the system, and how they can be configured. For information about how targets are processed, see [Target System](#3.1), and for details on configuring API keys, see [Configuration](#4.1).

## Data Sources Overview

h8mail is designed to query multiple data sources to find breached credentials and related information for target emails or other identifiers. These sources can be broadly categorized into two types:

1. **External API Services** - Third-party services that provide breach data via APIs
2. **Local Breach Files** - Local files containing breach data that h8mail can search through

### Data Source Architecture

```mermaid
flowchart TD
    Target["Target Class"]
    
    subgraph "External API Services"
        HIBP["HaveIBeenPwned v3"]
        Hunter["Hunter.io"]
        EmailRep["EmailRep.io"]
        Snusbase["Snusbase"]
        LeakLookup["Leak-Lookup"]
        IntelX["IntelX.io"]
        Dehashed["Dehashed.com"]
        Scylla["Scylla.so"]
        BreachDir["BreachDirectory.org"]
    end
    
    subgraph "Local Data Sources"
        TextFiles["Plain Text Files"]
        GzipFiles["GZip Compressed Files"]
        BreachComp["Breach Compilation"]
    end
    
    subgraph "Search Functions"
        local_search["local_search()"]
        local_gzip_search["local_gzip_search()"]
        breachcomp_check["breachcomp_check()"]
    end
    
    Target --> HIBP
    Target --> Hunter
    Target --> EmailRep
    Target --> Snusbase
    Target --> LeakLookup
    Target --> IntelX
    Target --> Dehashed
    Target --> Scylla
    Target --> BreachDir
    
    TextFiles --> local_search
    GzipFiles --> local_gzip_search
    BreachComp --> breachcomp_check
    
    local_search --> Target
    local_gzip_search --> Target
    breachcomp_check --> Target
```

Sources: [h8mail/utils/classes.py:35-833](), [h8mail/utils/localsearch.py:1-161](), [h8mail/utils/localgzipsearch.py:1-129](), [h8mail/utils/breachcompilation.py:1-96]()

## External API Services

h8mail integrates with numerous external API services to search for breached credentials. Each service provides different types of data, with some requiring API keys for access.

### Supported API Services

Below is a table of all the external API services that h8mail can query:

| Service | Data Provided | API Key Required | Method |
|---------|--------------|-----------------|--------|
| HaveIBeenPwned v3 | Number of breaches, paste URLs | Yes | `get_hibp3()` |
| Hunter.io (Public) | Number of related emails | No | `get_hunterio_public()` |
| Hunter.io (Private) | Cleartext related emails | Yes | `get_hunterio_private()` |
| Snusbase | Cleartext passwords, hashes, usernames, IPs | Yes | `get_snusbase()` |
| Leak-Lookup (Public) | Number of breaches | Yes (Free) | `get_leaklookup_pub()` |
| Leak-Lookup (Private) | Cleartext passwords, hashes, usernames, IPs | Yes | `get_leaklookup_priv()` |
| EmailRep.io | Last seen in breaches, social profiles | Yes (Free) | `get_emailrepio()` |
| Scylla.so | Cleartext passwords, hashes, usernames, IPs | No | `get_scylla()` |
| Dehashed.com | Cleartext passwords, hashes, usernames, IPs | Yes | `get_dehashed()` |
| IntelX.io | Cleartext passwords, hashes, usernames, IPs, etc. | Yes (Free trial) | `get_intelx()` |
| BreachDirectory.org | Cleartext passwords, hashes, usernames | Yes (Free) | In development |

Sources: [h8mail/utils/classes.py:113-833](), [README.md:63-76]()

### API Integration Flow

Each API service is integrated via dedicated methods in the `target` class. These methods handle authentication, query construction, and processing of results.

```mermaid
sequenceDiagram
    participant Runner as "h8mail Runner"
    participant Target as "Target Class"
    participant API as "External API"
    
    Runner->>Target: Create target object
    Runner->>Target: Call API methods with keys
    Target->>Target: Prepare request headers
    Target->>API: make_request(url, method, data)
    API-->>Target: Return API response
    Target->>Target: Parse response JSON
    Target->>Target: Extract breach data
    Target->>Target: Store in target.data
    Target->>Target: Increment target.pwned
    Target-->>Runner: Return updated target
```

Sources: [h8mail/utils/classes.py:67-111](), [h8mail/utils/classes.py:113-156]()

### How API Results are Processed

All API results are processed and stored in the `target.data` list as tuples in the format `(source_tag, data)`. For example:

- HIBP data is stored as `("HIBP3", service_name)`
- EmailRep data is stored as `("EMAILREP_INFO", reputation_info)`
- Snusbase passwords are stored as `("SNUS_PASSWORD", password)`

Each time breached data is found, the `target.pwned` counter is incremented.

## Local Data Sources

h8mail can search through local files containing breach data. This is useful for large offline breach collections or data that's not accessible via APIs.

### Types of Local Breach Files

h8mail supports three types of local data sources:

1. **Plain Text Files** - Uncompressed text files containing breach data
2. **Gzip Compressed Files** - Compressed text files in .gz format
3. **Breach Compilation** - A specific dataset with a hierarchical structure

### Local File Search Workflow

```mermaid
flowchart TD
    Start["Start Local Search"] --> FileType{"File Type?"}
    
    FileType -->|"Plain Text"| SingleFile{"Single File Mode?"}
    FileType -->|"GZip"| GzipSingle{"Single File Mode?"}
    FileType -->|"Breach Compilation"| BreachComp["breachcomp_check()"]
    
    SingleFile -->|"Yes"| SingleSearch["local_search_single()"]
    SingleFile -->|"No"| MultiSearch["local_search() with worker pool"]
    
    GzipSingle -->|"Yes"| SingleGzip["local_search_single_gzip()"]
    GzipSingle -->|"No"| MultiGzip["local_gzip_search() with worker pool"]
    
    SingleSearch --> ResultsProcess["Process results into local_breach_target objects"]
    MultiSearch --> ResultsProcess
    SingleGzip --> ResultsProcess
    MultiGzip --> ResultsProcess
    BreachComp --> ResultsProcess
    
    ResultsProcess --> LocalToTargets["local_to_targets() to add data to target objects"]
    
    LocalToTargets --> End["End Local Search"]
```

Sources: [h8mail/utils/localsearch.py:14-35](), [h8mail/utils/localsearch.py:89-109](), [h8mail/utils/localgzipsearch.py:64-90](), [h8mail/utils/breachcompilation.py:37-60]()

### Plain Text Search

For plain text files, h8mail uses the `local_search()` function, which:

1. Creates a pool of worker processes (one per file)
2. Each worker searches for targets in its assigned file
3. When found, creates a `local_breach_target` object
4. Results are combined and returned to be added to target objects

In single-file mode, used for stability with large files, h8mail uses `local_search_single()` instead, which processes files sequentially with a progress bar.

Sources: [h8mail/utils/localsearch.py:89-109](), [h8mail/utils/localsearch.py:126-160]()

### Gzip Compressed Search

For gzip compressed files, h8mail follows a similar process using `local_gzip_search()` and `local_search_single_gzip()` functions, which decompress files on-the-fly while searching.

Sources: [h8mail/utils/localgzipsearch.py:64-90](), [h8mail/utils/localgzipsearch.py:93-128]()

### Breach Compilation Search

The Breach Compilation is a specific dataset with a hierarchical structure. h8mail supports searching this using the `breachcomp_check()` function, which:

1. Navigates the hierarchical directory structure based on the first character of the target
2. Searches specific files for the target
3. Processes and cleans results to ensure they're relevant to the target

Sources: [h8mail/utils/breachcompilation.py:37-60]()

## IntelX Integration

h8mail features a special integration with IntelX.io, which has a more complex API. This integration allows for searching through documents stored in IntelX's database.

```mermaid
flowchart TD
    Start["get_intelx() called"] --> SearchInit["intelx_getsearch() initiates search"]
    SearchInit --> GetCapabilities["Get available buckets"]
    GetCapabilities --> SearchFiles["Search for files containing target"]
    SearchFiles --> ProcessFiles["Process each found file"]
    
    ProcessFiles --> DownloadFile["Download file contents"]
    DownloadFile --> SearchLocal["Search file locally for target"]
    SearchLocal --> AddResults["Add results to target.data"]
    AddResults --> Cleanup["Clean up temporary files"]
    
    Cleanup --> End["End IntelX search"]
```

The IntelX integration:
1. Uses a custom client library
2. Searches for documents containing the target
3. Downloads matching documents
4. Searches locally within those documents
5. Adds any found data to the target

Sources: [h8mail/utils/classes.py:199-277](), [h8mail/utils/intelx_helpers.py:1-46](), [h8mail/utils/intelx.py:1-539]()

## Data Source Integration

All data sources, whether external APIs or local files, ultimately integrate their results into the `target` object's data structure.

```mermaid
flowchart TD
    subgraph "Data Sources"
        APIs["External APIs"]
        Local["Local Files"]
        BreachC["Breach Compilation"]
    end
    
    subgraph "h8mail Core"
        Runner["h8mail Runner"]
        Target["Target Class"]
        
        subgraph "Target Data Structure"
            TargetStr["target (string)"]
            Data["data (list of tuples)"]
            Pwned["pwned (counter)"]
        end
    end
    
    APIs --> |"API-specific methods"| Data
    Local --> |"local_to_targets()"| Data
    BreachC --> |"breachcomp_check()"| Data
    
    Runner --> Target
    Target --> TargetStr
    Target --> Data
    Target --> Pwned
    
    Data --> |"Formatted for"| Output["Output System"]
```

Sources: [h8mail/utils/classes.py:35-59](), [h8mail/utils/localsearch.py:14-35]()

### Results Storage Format

Results from all data sources are stored in a standardized format in the `target.data` list, which consists of tuples with the format `(source_tag, data)`:

- Source tag identifies the data source (e.g., "HIBP3", "SNUS_PASSWORD", "LOCALSEARCH")
- Data contains the actual breach information (password, username, service name, etc.)

This standardized format allows the [Output System](#3.3) to process results from all sources consistently.

## Common Data Source Operations

Regardless of the specific data source, h8mail performs some common operations:

1. **Authentication** - Managing API keys and authentication headers
2. **Request Handling** - Making HTTP requests with appropriate parameters
3. **Response Processing** - Parsing responses and extracting relevant data
4. **Error Handling** - Managing timeouts, rate limits, and other errors
5. **Data Storage** - Storing results in a consistent format
6. **Performance Optimization** - Using multiprocessing for local searches

The core of these operations is implemented in the `make_request()` method of the `target` class, which handles HTTP communication with external APIs, and in the various search functions for local files.

Sources: [h8mail/utils/classes.py:67-111]()

---

# Page: Output System

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [h8mail/utils/colors.py](h8mail/utils/colors.py)
- [h8mail/utils/print_json.py](h8mail/utils/print_json.py)
- [h8mail/utils/print_results.py](h8mail/utils/print_results.py)
- [h8mail/utils/url.py](h8mail/utils/url.py)

</details>



The Output System in h8mail is responsible for formatting and presenting search results from various breach sources. It provides multiple output formats including console output with colorized formatting, JSON export, and CSV export. This page documents how h8mail transforms raw breach data into user-friendly formats.

For information about how breach data is collected, see [Data Sources](#3.2).

## Overview

The Output System processes target objects (containing emails and their associated breach data) and presents them in a structured, readable format. It supports:

1. Console output with color formatting for readability
2. JSON export for programmatic access
3. CSV export for spreadsheet analysis
4. Privacy features to hide sensitive data like passwords

```mermaid
flowchart TD
    Results["Target Objects\nwith breach data"] --> OutputSystem["Output System"]
    OutputSystem --> Console["Console Output\n(print_results.py)"]
    OutputSystem --> JSONExport["JSON Export\n(print_json.py)"]
    OutputSystem --> CSVExport["CSV Export"]
    
    subgraph "Configuration"
        HideOption["--hide option"]
    end
    
    HideOption --> OutputSystem
```

Sources: [h8mail/utils/print_results.py](), [h8mail/utils/print_json.py]()

## Console Output

The console output is the default and most feature-rich presentation method, using colored text to distinguish different types of information.

### Console Output Components

```mermaid
flowchart TD
    Target["Target Object"] --> PrintResults["print_results()"]
    PrintResults --> TargetHeader["Print Target Header\n(print_res_header)"]
    PrintResults --> ResultLoop["Loop through\ntarget data"]
    ResultLoop --> FormatResult["Format and print\neach result\n(print_result)"]
    
    subgraph "Output Formatting Types"
        PassFormat["Password Result"]
        LocalFormat["Local Search Result"]
        HashFormat["Hash Result"]
        EmailFormat["Email Result"]
        UserFormat["Username Result"]
        SourceFormat["Source Result"]
        IPFormat["IP Result"]
        DefaultFormat["Default Result"]
    end
    
    FormatResult --> PassFormat
    FormatResult --> LocalFormat
    FormatResult --> HashFormat
    FormatResult --> EmailFormat
    FormatResult --> UserFormat
    FormatResult --> SourceFormat
    FormatResult --> IPFormat
    FormatResult --> DefaultFormat
```

Sources: [h8mail/utils/print_results.py:1-60](), [h8mail/utils/colors.py:102-241]()

### Color Coding System

The console output uses a sophisticated color coding system to make different types of information visually distinct:

| Result Type | Color | Description |
|-------------|-------|-------------|
| Passwords | Green | Passwords found in breaches |
| Source names | Light Blue | Name of breach source (HIBP, HUNTER, etc.) |
| Targets | Pink | The email address being searched |
| IP addresses | Red | IP addresses found in breaches |
| Usernames | Light Cyan | Usernames associated with the target |
| General text | Light Grey | Other breach information |

Sources: [h8mail/utils/colors.py:1-100]()

### Privacy Protection

The `--hide` option masks sensitive information in the console output:

- Passwords are partially masked, showing only the first 4 characters
- Local breach data has the last 5 characters masked

```python
# Example of password masking
if "PASS" in t.data[i][0]:
    c.print_result(
        t.target, t.data[i][1][:4] + "********", t.data[i][0]
    )
```

Sources: [h8mail/utils/print_results.py:17-23]()

## JSON Export

The JSON export functionality converts target objects into a structured JSON format for programmatic access or storage.

### JSON Structure

```mermaid
flowchart TD
    TargetObjects["Target Objects"] --> SaveResultsJSON["save_results_json()"]
    SaveResultsJSON --> GenerateSourceArrays["generate_source_arrays()"]
    GenerateSourceArrays --> JSONData["JSON Data Structure"]
    JSONData --> WriteToFile["Write to file"]
    
    subgraph "JSON Structure"
        Root["Root Object"]
        Targets["targets: Array"]
        Target["target: Object"]
        TargetEmail["target: String"]
        PwnCount["pwn_num: Number"]
        Data["data: Array of Arrays"]
    end
    
    Root --> Targets
    Targets --> Target
    Target --> TargetEmail
    Target --> PwnCount
    Target --> Data
```

Sources: [h8mail/utils/print_json.py:1-34]()

The JSON output has the following structure:

```json
{
  "targets": [
    {
      "target": "email@example.com",
      "pwn_num": 5,
      "data": [
        ["SOURCE:BreachName", "PASS:password123", "USER:username"],
        ["SOURCE:AnotherBreach", "PASS:secret", "IP:192.168.1.1"]
      ]
    }
  ]
}
```

The `generate_source_arrays` function organizes breach data into arrays, grouping related information by source (e.g., all data from a single breach is grouped together).

Sources: [h8mail/utils/print_json.py:5-19]()

## CSV Export

The CSV export provides a tabular format of the breach data, suitable for importing into spreadsheet software or databases. The CSV export is specified using the `-o` or `--output` command-line option.

While the specific implementation details are not present in the provided files, the CSV format likely includes:

- The target email address
- The breach source
- Type of data found (password, username, etc.)
- The actual breach data

## Integration with Command Line Interface

The output system is tightly integrated with the command-line interface, which provides several options for controlling output:

```mermaid
flowchart LR
    CLI["Command Line Interface"] --> OutputOptions["Output Options"]
    OutputOptions --> ConsoleOut["Default Console Output"]
    OutputOptions --> CSVOut["-o/--output: CSV output"]
    OutputOptions --> JSONOut["-j/--json: JSON output"]
    OutputOptions --> HideOption["--hide: Hide sensitive data"]
    
    ConsoleOut --> PrintResults["print_results()"]
    CSVOut --> CSVExport["CSV Export"]
    JSONOut --> JSONExport["save_results_json()"]
    HideOption --> PrintResults
```

Sources: System architecture diagrams

## Output Processing Flow

The overall flow of data through the output system follows this pattern:

```mermaid
flowchart TD
    Runner["h8mail Runner"] --> ResultsAggregator["Results Aggregator"]
    ResultsAggregator --> TargetObjects["Target Objects with data"]
    TargetObjects --> OutputSystem["Output System"]
    
    subgraph "Output Processing"
        OutputSystem --> FormatDecision{"Output Format?"}
        FormatDecision -->|"Console (default)"| Print["print_results()"]
        FormatDecision -->|"JSON (-j)"| JSON["save_results_json()"]
        FormatDecision -->|"CSV (-o)"| CSV["CSV Export"]
        
        Print --> ConsoleDisplay["Console Display"]
        JSON --> JSONFile["JSON File"]
        CSV --> CSVFile["CSV File"]
    end
```

Sources: System architecture diagrams, [h8mail/utils/print_results.py:1-60](), [h8mail/utils/print_json.py:23-34]()

## Conclusion

The Output System in h8mail provides flexible, readable representations of breach data through multiple formats. The colorized console output offers immediate visual feedback, while JSON and CSV exports enable integration with other tools and systems for further analysis.

Understanding the Output System is essential for interpreting h8mail results and integrating them into your security workflows.

---

# Page: Command Line Interface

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

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/gen_config.py](h8mail/utils/gen_config.py)
- [h8mail/utils/helpers.py](h8mail/utils/helpers.py)

</details>



This page explains how to configure h8mail, focusing on API keys and other settings necessary for using the tool's full capabilities. The configuration system in h8mail provides flexibility in how API keys and other settings are specified, allowing both configuration files and command-line options.

For information about command-line usage patterns and examples, see [Usage Examples](#4.2).

## Configuration Methods

h8mail offers three primary methods for configuration:

1. **Configuration Files** - Create a config file with your API keys
2. **Command-line API Keys** - Pass API keys directly via command-line arguments
3. **Generated Template** - Generate a template configuration file to fill in

### Configuration Methods Overview

```mermaid
flowchart TD
    User["User"]
    ConfigFile["Configuration File"]
    CLIArgs["Command-line API Keys"]
    GenConfig["Generated Template"]
    ConfigSystem["h8mail Configuration System"]
    
    User -->|"Creates"| ConfigFile
    User -->|"Passes"| CLIArgs
    User -->|"Generates & modifies"| GenConfig
    
    ConfigFile -->|"-c/--config"| ConfigSystem
    CLIArgs -->|"-k/--apikey"| ConfigSystem
    GenConfig -->|"After editing"| ConfigFile
    
    ConfigSystem -->|"Provides to"| APIServices["API Services"]
```

Sources: [h8mail/utils/helpers.py:116-148](), [README.md:84-156]()

## Configuration Files

h8mail uses INI-format configuration files to store API keys and settings. These files are passed to h8mail using the `-c` or `--config` flag.

### Structure

Configuration files use the INI format with a single `[h8mail]` section containing key-value pairs for API settings:

```ini
[h8mail]
hunterio = your_api_key
hibp = your_api_key
leak-lookup_pub = your_api_key
```

Multiple configuration files can be specified, which will be loaded in the order provided.

### Creating a Configuration Template

h8mail provides a built-in command to generate a template configuration file:

```bash
h8mail --gen-config
# or
h8mail -g
```

This generates a `h8mail_config.ini` file in the current working directory with commented examples for all supported services.

```mermaid
flowchart LR
    GenConfigCmd["--gen-config/-g\nCommand"]
    GenConfigFunc["gen_config_file()\nFunction"]
    ConfigTemplate["h8mail_config.ini"]
    
    GenConfigCmd -->|"Calls"| GenConfigFunc
    GenConfigFunc -->|"Writes"| ConfigTemplate
    ConfigTemplate -->|"Edit & use with\n-c/--config"| Runner["h8mail Runner"]
```

Sources: [h8mail/utils/gen_config.py:6-33](), [README.md:153-156]()

## Command-line API Keys

For one-time usage or when you don't want to create a configuration file, you can pass API keys directly on the command line:

```bash
h8mail -t target@example.com -k "hibp=your_api_key,hunterio=your_api_key"
```

The format for specifying keys is `"KEY=VALUE,KEY=VALUE"`.

## Configuration Loading Process

```mermaid
flowchart TD
    Start["Start h8mail"]
    ParseArgs["Parse Command Line Arguments"]
    CheckConfigFile{"Config file\nspecified?"}
    ReadConfigFile["Read Configuration File(s)"]
    CheckCLIKeys{"CLI keys\nspecified?"}
    ParseCLIKeys["Parse & Add CLI Keys"]
    ReturnConfig["Return Configuration"]
    
    Start --> ParseArgs
    ParseArgs --> CheckConfigFile
    
    CheckConfigFile -->|"Yes"| ReadConfigFile
    CheckConfigFile -->|"No"| CheckCLIKeys
    
    ReadConfigFile --> CheckCLIKeys
    
    CheckCLIKeys -->|"Yes"| ParseCLIKeys
    CheckCLIKeys -->|"No"| ReturnConfig
    
    ParseCLIKeys --> ReturnConfig
```

Sources: [h8mail/utils/helpers.py:116-148]()

## Supported API Services

h8mail integrates with several breach hunting and OSINT services. Each requires different API keys or credentials. The following table lists the supported services and their configuration parameters:

| Service | Configuration Key | Status | Function | 
|---------|------------------|--------|----------|
| HaveIBeenPwned (v3) | `hibp` | Requires API key | Email breach search |
| Hunter.io | `hunterio` | Requires API key for premium features | Related email discovery |
| Snusbase | `snusbase_token` | Requires API key | Breach data search |
| Leak-Lookup (Public) | `leak-lookup_pub` | Free, limited | Breach counting |
| Leak-Lookup (Private) | `leak-lookup_priv` | Requires API key | Detailed breach data |
| Emailrep.io | `emailrep` | Free with API key | Email reputation data |
| Dehashed | `dehashed_email`, `dehashed_key` | Requires credentials | Comprehensive breach data |
| IntelX.io | `intelx_key`, `intelx_maxfile` | Requires API key | Advanced intel search |
| Breachdirectory.org | `breachdirectory_user`, `breachdirectory_pass` | Requires credentials | Breach data search |

Sources: [README.md:62-77](), [h8mail/utils/gen_config.py:10-27]()

## Configuration Processing

When h8mail runs, it processes configuration in the following order:

1. Read configuration file(s) if specified with `-c/--config`
2. Process command-line API keys if provided with `-k/--apikey`
3. Merge both sources, with command-line keys taking precedence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant ConfigParser as "ConfigParser"
    participant Runner as "h8mail Runner"
    participant APIs as "API Services"
    
    User->>CLI: Run h8mail with config options
    CLI->>ConfigParser: Pass user_args
    
    alt Config file specified
        ConfigParser->>ConfigParser: Read config file(s)
    end
    
    alt CLI keys specified
        ConfigParser->>ConfigParser: Parse CLI keys
        ConfigParser->>ConfigParser: Add to config object
    end
    
    ConfigParser->>Runner: Return config object
    Runner->>APIs: Make API requests with keys
```

Sources: [h8mail/utils/helpers.py:116-148]()

## Configuration Examples

### Basic Configuration File Example

```ini
[h8mail]
hibp = your_hibp_api_key
hunterio = your_hunterio_api_key
```

### Command-line API Keys Example

```bash
h8mail -t target@example.com -k "hibp=your_api_key,hunterio=your_api_key"
```

### Using Configuration File with CLI Command

```bash
h8mail -t targets.txt -c h8mail_config.ini -o results.csv
```

### Multiple Configuration Files

```bash
h8mail -t targets.txt -c main_config.ini api_keys.ini -o results.csv
```

### Configuration with Local Breach Files

```bash
h8mail -t targets.txt -c config.ini -bc ../BreachCompilation/
```

Sources: [README.md:166-207]()

## Obtaining API Keys

Most services require either registration or paid subscriptions to obtain API keys. Here are general steps to obtain keys for some commonly used services:

1. **HaveIBeenPwned**: Visit https://haveibeenpwned.com/API/Key to purchase an API key
2. **Hunter.io**: Create an account at https://hunter.io and access your API key from your account settings
3. **Snusbase**: Purchase access at https://snusbase.com
4. **Leak-Lookup**: Register at https://leak-lookup.com to obtain API keys

After obtaining your API keys, add them to your configuration file or pass them using the command-line options described above.

## Skipping API Services

If you want to skip external API calls (for example, when searching only local breach files), you can use the `-sk` or `--skip-defaults` flag:

```bash
h8mail -t targets.txt -bc ../BreachCompilation/ -sk
```

This is useful for:
- Privacy-conscious operations
- Offline usage
- Scenarios where you only want to search local files

Sources: [README.md:186-188]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/utils/version.py](h8mail/utils/version.py)
- [tests/test_h8mail.py](tests/test_h8mail.py)

</details>



This page provides practical examples of how to use h8mail in various scenarios. h8mail is an email OSINT and breach hunting tool that helps you discover if email addresses have been compromised in data breaches. This document demonstrates common command patterns and usage techniques to help you get the most out of h8mail.

For information about configuring h8mail and API keys, see [Configuration](#4.1). For the complete command line interface reference, see [Command Line Interface](#4).

## Basic Command Structure

Before diving into specific examples, let's understand the basic command structure of h8mail:

```
h8mail -t TARGET [OPTIONS]
```

Where:
- `-t` or `--targets` specifies the email addresses or files to search for
- `[OPTIONS]` includes additional parameters like API configurations, output formats, and search methods

Sources: [README.md:86-157]()

## Basic Usage Examples

### Single Target Query

The simplest way to use h8mail is to check a single email address:

```bash
h8mail -t target@example.com
```

This command will check the email address against default free services like HunterIO (public) and Scylla.so.

### Multiple Targets Query

You can specify multiple targets directly in the command line:

```bash
h8mail -t target1@example.com target2@example.com admin@company.com
```

### Reading Targets from a File

To process a list of targets from a file (one email per line):

```bash
h8mail -t targets.txt
```

Sources: [README.md:166-168](), [tests/test_h8mail.py:32-39]()

## Target Flow Diagram

Here's how h8mail processes targets from different input sources:

```mermaid
graph TD
    subgraph "Input Sources"
        DirectTarget["Direct Email Input"]
        TargetFile["Target File"]
        URLs["URL Content"]
    end
    
    subgraph "h8mail Processing"
        CLI["Command Line Interface"]
        Parser["Argument Parser"]
        Runner["h8mail Runner"]
        TargetObjects["Target Objects"]
    end
    
    DirectTarget --> CLI
    TargetFile --> CLI
    URLs --> CLI
    
    CLI --> Parser
    Parser --> Runner
    Runner --> TargetObjects
    
    subgraph "Output Options"
        ConsoleOutput["Console Output"]
        CSVFile["CSV File"]
        JSONFile["JSON File"]
    end
    
    TargetObjects --> ConsoleOutput
    TargetObjects --> CSVFile
    TargetObjects --> JSONFile
```

Sources: [README.md:87-111]()

## Configuration and API Integration Examples

### Using Configuration File

To use API keys stored in a configuration file:

```bash
h8mail -t targets.txt -c config.ini
```

This allows accessing premium services that require authentication.

### Writing Results to a CSV File

```bash
h8mail -t targets.txt -c config.ini -o pwned_targets.csv
```

### Passing API Keys Directly

You can pass API keys directly from the command line:

```bash
h8mail -t targets.txt -k "snusbase_token=YOUR_TOKEN" "hunterio=YOUR_KEY"
```

Sources: [README.md:170-178]()

## API Service Integration Diagram

This diagram shows how different API services are used with h8mail:

```mermaid
graph LR
    subgraph "h8mail"
        Target["Target Class"]
        Config["Config Handling"]
    end
    
    subgraph "API Services"
        HIBP["HaveIBeenPwned"]
        Hunter["Hunter.io"]
        Snusbase["Snusbase"]
        LeakLookup["Leak-Lookup"]
        EmailRep["EmailRep.io"]
        Dehashed["Dehashed"]
        IntelX["IntelX.io"]
        Scylla["Scylla.so"]
        BreachDir["BreachDirectory.org"]
    end
    
    APIKeys["API Keys"] --> Config
    Config --> Target
    Target --> HIBP
    Target --> Hunter
    Target --> Snusbase
    Target --> LeakLookup
    Target --> EmailRep
    Target --> Dehashed
    Target --> IntelX
    Target --> Scylla
    Target --> BreachDir
```

Sources: [README.md:62-77]()

## Local Search Examples

### Searching Local Breach Compilation

To search against a local copy of the Breach Compilation:

```bash
h8mail -t targets.txt -bc /path/to/BreachCompilation/
```

### Searching Local Breach Files (Plaintext)

```bash
h8mail -t targets.txt -lb /path/to/breach/file.txt
```

You can specify multiple files or directories:

```bash
h8mail -t targets.txt -lb /path/to/breach1.txt /path/to/breach2.txt /path/to/directory/
```

### Searching Compressed Files (GZip)

For compressed files:

```bash
h8mail -t targets.txt -gz /path/to/breach.gz
```

Or search all .gz files in a directory:

```bash
h8mail -t targets.txt -gz /path/to/compressed/breaches/
```

### Skip Online API Checks

To only search locally (skip online API checks):

```bash
h8mail -t targets.txt -bc /path/to/BreachCompilation/ -sk
```

The `-sk` or `--skip-defaults` flag skips the default online checks.

### Single File Mode

When dealing with very large files, use single file mode for better stability:

```bash
h8mail -t targets.txt -lb huge_breach.txt -sf
```

Sources: [README.md:175-189](), [tests/test_h8mail.py:93-109]()

## Local Search Process Diagram

```mermaid
graph TD
    subgraph "Input Sources"
        EmailTargets["Email Targets"]
    end
    
    subgraph "Local Search Options"
        TextBreaches["Plain Text Files (-lb)"]
        GzipBreaches["Gzip Files (-gz)"]
        BreachComp["Breach Compilation (-bc)"]
    end
    
    subgraph "Processing Modes"
        MultiProcess["Multi-Process Mode (Default)"]
        SingleFile["Single File Mode (-sf)"]
    end
    
    EmailTargets --> Runner["h8mail Runner"]
    Runner --> TextBreaches
    Runner --> GzipBreaches
    Runner --> BreachComp
    
    TextBreaches --> |"Default"| MultiProcess
    GzipBreaches --> |"Default"| MultiProcess
    TextBreaches --> |"With -sf"| SingleFile
    GzipBreaches --> |"With -sf"| SingleFile
    
    MultiProcess --> Results["Results"]
    SingleFile --> Results
    BreachComp --> Results
```

Sources: [README.md:126-143](), [tests/test_h8mail.py:93-109]()

## Advanced Query Examples

### Querying by Username

h8mail can search for usernames instead of emails:

```bash
h8mail -t JSmith89 -q username -k "dehashed_email=user@email.com" "dehashed_key=YOUR_KEY"
```

### Querying by IP Address

```bash
h8mail -t 42.202.0.42 -q ip -c h8mail_config.ini
```

### Querying by Domain

```bash
h8mail -t example.com -q domain -c h8mail_config.ini
```

### Querying by Hash

```bash
h8mail -t 5f4dcc3b5aa765d61d8327deb882cf99 -q hash -c h8mail_config.ini
```

### Using Loose Search

The loose search option disables strict email pattern matching:

```bash
h8mail -t "john smith" --loose -lb employee_directory.txt
```

Sources: [README.md:196-207]()

## Chase Feature Examples

The chase feature allows you to find and add related emails to your search.

### Basic Chase

To find up to 10 related emails for each target using Hunter.io:

```bash
h8mail -t admin@company.com -ch 10 -k "hunterio=YOUR_KEY"
```

### Power Chase

Power chase uses all available APIs to find related emails:

```bash
h8mail -t admin@company.com -ch 10 --power-chase -c config.ini
```

Sources: [README.md:193-207]()

## Chase Feature Diagram

```mermaid
graph TD
    subgraph "Input"
        InitialTargets["Initial Target Emails"]
    end
    
    subgraph "Chase Process"
        Runner["h8mail Runner"]
        ChaseLogic["Chase Logic (-ch)"]
        PowerChase["Power Chase (--power-chase)"]
        Services["API Services"]
    end
    
    subgraph "Output"
        ExpandedTargets["Expanded Target List"]
        Results["Final Results"]
    end
    
    InitialTargets --> Runner
    Runner --> ChaseLogic
    ChaseLogic --> |"Number Limit"| Services
    PowerChase --> |"Enable All APIs"| Services
    Services --> |"Related Emails"| ExpandedTargets
    ExpandedTargets --> |"Additional Searches"| Runner
    Runner --> Results
```

Sources: [README.md:144-150]()

## URL Processing Examples

### Extract Emails from a URL

```bash
h8mail -u "https://example.com/contact"
```

### Extract Emails from Multiple URLs

```bash
h8mail -u "https://example.com/team" "https://example.com/about"
```

### Extract Emails from URLs in a File

```bash
h8mail -u urls.txt
```

Sources: [README.md:209-214](), [tests/test_h8mail.py:111-119]()

## Output Options Examples

### CSV Output

To save results to a CSV file:

```bash
h8mail -t targets.txt -o results.csv
```

### JSON Output

To save results to a JSON file:

```bash
h8mail -t targets.txt -j results.json
```

### Hide Sensitive Data

For demonstrations or screenshots, you can hide sensitive information:

```bash
h8mail -t targets.txt --hide
```

This will only show the first 4 characters of passwords in the output.

Sources: [README.md:121-124](), [README.md:151-152]()

## Data Flow Table

Here's a summary of common h8mail command patterns and their purposes:

| Command Pattern | Purpose | Example |
|-----------------|---------|---------|
| `-t TARGET` | Check single or multiple targets | `h8mail -t admin@company.com` |
| `-t FILE` | Check targets from a file | `h8mail -t targets.txt` |
| `-c CONFIG` | Use API keys from config file | `h8mail -t targets.txt -c config.ini` |
| `-k "KEY=VALUE"` | Use API keys from command line | `h8mail -t targets.txt -k "hunterio=KEY"` |
| `-o FILE` | Write CSV output | `h8mail -t targets.txt -o results.csv` |
| `-j FILE` | Write JSON output | `h8mail -t targets.txt -j results.json` |
| `-bc PATH` | Search Breach Compilation | `h8mail -t targets.txt -bc /path/to/bc/` |
| `-lb PATH` | Search local breach files | `h8mail -t targets.txt -lb /path/to/breaches/` |
| `-gz PATH` | Search gzip compressed files | `h8mail -t targets.txt -gz /path/to/compressed/` |
| `-sf` | Use single file mode | `h8mail -t targets.txt -lb huge_file.txt -sf` |
| `-sk` | Skip default online checks | `h8mail -t targets.txt -lb local.txt -sk` |
| `-ch LIMIT` | Chase related emails | `h8mail -t admin@company.com -ch 10` |
| `--power-chase` | Chase using all APIs | `h8mail -t admin@company.com -ch 10 --power-chase` |
| `-q TYPE` | Custom query type | `h8mail -t username -q username` |
| `-u URL` | Extract emails from URLs | `h8mail -u "https://example.com/contact"` |
| `--hide` | Hide sensitive data | `h8mail -t targets.txt --hide` |

Sources: [README.md:86-157]()

## Combining Options for Complex Searches

h8mail's power comes from combining different options for complex searches. Here are some advanced examples:

### Comprehensive Breach Check with Local and Online Sources

```bash
h8mail -t executives.txt -c config.ini -lb local_breaches/ -bc /path/to/BreachCompilation/ -o results.csv -j results.json
```

This command:
- Checks targets in `executives.txt`
- Uses API keys from `config.ini`
- Searches local breach files in `local_breaches/` directory
- Searches Breach Compilation database
- Outputs results to both CSV and JSON formats

### Chase Related Emails and Check Them Against Local Breaches

```bash
h8mail -t ceo@company.com -ch 5 -c config.ini -lb employee_credentials.txt -o company_exposure.csv
```

This command:
- Starts with the CEO's email
- Finds up to 5 related emails per target
- Uses API keys from config file
- Checks all found emails against local breach file
- Outputs results to CSV

Sources: [README.md:162-207]()

## Conclusion

This page has demonstrated the various ways to use h8mail for email OSINT and breach hunting. By combining different command options, you can tailor the tool to your specific needs, whether you're checking a single email or conducting a comprehensive security assessment of an entire organization.

Remember that while h8mail is a powerful tool for security research, it should be used responsibly and ethically. Always ensure you have appropriate authorization before conducting security assessments.

For more information about h8mail's architecture and systems, see [Technical Architecture](#5).

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/helpers.py](h8mail/utils/helpers.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



This document provides an in-depth explanation of h8mail's internal architecture and design. It covers the core components that make up the system, their interactions, and implementation details for developers and technical users.

For information about using h8mail, see the [Command Line Interface](#4) page. For details on specific data sources, see the [Data Sources](#3.2) page.

## System Overview

h8mail is an email OSINT (Open Source Intelligence) and breach hunting tool designed to discover compromised credentials by querying various data sources. The system follows a modular architecture with distinct components handling different aspects of the investigation process.

### High-Level Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface"
        CLI["Command Line Interface"]
    end
    
    subgraph "Core Processing"
        Runner["h8mail Runner"]
        TargetFactory["Target Factory"]
        Target["Target Class"]
    end
    
    subgraph "Search Systems"
        APISystem["API Integration System"]
        LocalSystem["Local Search System"]
        ChaseSystem["Chase System"]
    end
    
    subgraph "Output Systems"
        ResultsPrinter["Results Printer"]
        CSVExport["CSV Export"]
        JSONExport["JSON Export"]
    end
    
    CLI --> Runner
    Runner --> TargetFactory
    TargetFactory --> Target
    Target --> APISystem
    Runner --> LocalSystem
    Target --> ChaseSystem
    ChaseSystem --> TargetFactory
    Target --> ResultsPrinter
    ResultsPrinter --> CSVExport
    ResultsPrinter --> JSONExport
```

Sources: [h8mail/utils/run.py:30-131](), [h8mail/utils/classes.py:35-41]()

## Core Components

### Runner System

The Runner system orchestrates the overall process flow and serves as the central coordination point. It's primarily implemented in the `h8mail()` and `target_factory()` functions.

The `h8mail()` function:
- Processes command-line arguments
- Manages target extraction from various inputs (direct emails, files, URLs)
- Initiates the target factory process
- Handles local breach searches
- Coordinates the output of results

The `target_factory()` function:
- Creates target objects for each input
- Fetches API configuration
- Initiates API queries based on available keys
- Handles chase functionality (searching for related emails)

```mermaid
flowchart TD
    h8mail["h8mail() Function"] -->|"Process Arguments"| ParseTargets["Parse Targets"]
    ParseTargets -->|"Email List"| TargetFactory["target_factory() Function"]
    
    TargetFactory -->|"Get API Keys"| ConfigLoader["get_config_from_file()"]
    TargetFactory -->|"For Each Target"| CreateTarget["Create Target Object"]
    
    CreateTarget -->|"If API Keys Available"| QueryAPIs["Query Available APIs"]
    CreateTarget -->|"If scylla online"| QueryScylla["Query Scylla"]
    
    TargetFactory -->|"If Chase Enabled"| ChaseEmails["Chase Related Emails"]
    ChaseEmails -->|"New Targets"| TargetFactory
    
    h8mail -->|"If Local Sources"| LocalSearch["Local Breach Search"]
    h8mail -->|"If BC Path"| BreachComp["Breach Compilation Check"]
    
    QueryAPIs -->|"Results"| TargetResults["Target Results"]
    QueryScylla -->|"Results"| TargetResults
    LocalSearch -->|"Results"| LocalResults["Local Breach Results"]
    BreachComp -->|"Results"| BreachCompResults["Breach Comp Results"]
    
    LocalResults -->|"Convert"| TargetResults
    BreachCompResults -->|"Convert"| TargetResults
    
    TargetResults -->|"Print"| PrintResults["Print Results"]
    PrintResults -->|"If Output File"| CSVOutput["Save CSV"]
    PrintResults -->|"If JSON Output"| JSONOutput["Save JSON"]
```

Sources: [h8mail/utils/run.py:131-226](), [h8mail/utils/run.py:33-128]()

### Target Class

The `target` class is the core data structure in h8mail. It represents an entity being investigated (typically an email address) and stores all discovered data. The class is implemented with numerous methods to query different data sources.

Key attributes of the `target` class:
- `target`: The email or entity being investigated
- `pwned`: A counter tracking the number of breaches found
- `data`: A list storing all the found data pairs (source, information)
- `headers`: HTTP headers for API requests
- `debug`: Flag for enabling detailed debug output

```mermaid
classDiagram
    class target {
        +String target
        +Integer pwned
        +List~Tuple~ data
        +Dictionary headers
        +Boolean debug
        +make_request(url, method, params, etc)
        +not_exists(pattern)
        +get_hibp3(api_key)
        +get_emailrepio(api_key)
        +get_scylla(user_query)
        +get_hunterio_public()
        +get_hunterio_private(api_key)
        +get_snusbase(api_url, api_key, user_query)
        +get_leaklookup_pub(api_key)
        +get_leaklookup_priv(api_key, user_query)
        +get_dehashed(api_email, api_key, user_query)
        +get_breachdirectory(user, passw, user_query)
    }
    
    class local_breach_target {
        +String target
        +String filepath
        +Integer line
        +String content
        +dump()
    }
```

Sources: [h8mail/utils/classes.py:35-900](), [h8mail/utils/classes.py:13-32]()

## API Integration System

The API Integration System enables h8mail to query various external breach databases and OSINT services. Each API service has a dedicated method in the `target` class that handles authentication, request formation, response parsing, and data extraction.

### API Request Architecture

```mermaid
graph TD
    subgraph "Target Class"
        make_request["make_request() Method"]
        
        hibp["get_hibp3()"]
        emailrep["get_emailrepio()"]
        scylla["get_scylla()"]
        hunterio_pub["get_hunterio_public()"]
        hunterio_priv["get_hunterio_private()"]
        snusbase["get_snusbase()"]
        leaklookup_pub["get_leaklookup_pub()"]
        leaklookup_priv["get_leaklookup_priv()"]
        dehashed["get_dehashed()"]
        breachdirectory["get_breachdirectory()"]
        intelx["get_intelx()"]
    end
    
    hibp --> make_request
    emailrep --> make_request
    scylla --> make_request
    hunterio_pub --> make_request
    hunterio_priv --> make_request
    snusbase --> make_request
    leaklookup_pub --> make_request
    leaklookup_priv --> make_request
    dehashed --> make_request
    breachdirectory --> make_request
    
    make_request --> ExternalAPIs["External API Services"]
    
    subgraph "Configuration"
        ConfigFile["Configuration File"]
        CLIKeys["Command Line API Keys"]
    end
    
    ConfigFile --> APIKeys["API Keys"]
    CLIKeys --> APIKeys
    APIKeys --> hibp
    APIKeys --> emailrep
    APIKeys --> hunterio_priv
    APIKeys --> snusbase
    APIKeys --> leaklookup_pub
    APIKeys --> leaklookup_priv
    APIKeys --> dehashed
    APIKeys --> breachdirectory
    APIKeys --> intelx
```

The `make_request()` method provides a standardized interface for all API calls, handling common HTTP operations like:
- Setting appropriate headers
- Managing timeouts and redirects
- Error handling
- Debug output when enabled

All API methods follow a similar pattern:
1. Log the attempt to query the service
2. Construct the appropriate request URL and parameters
3. Make the API request via `make_request()`
4. Parse the response JSON
5. Extract relevant data and add it to the target's `data` list
6. Increment the `pwned` counter when breaches are found

Sources: [h8mail/utils/classes.py:67-111](), [h8mail/utils/classes.py:114-193](), [h8mail/utils/classes.py:279-358]()

### API Configuration

API keys are managed through a configuration system that supports:
1. Configuration files specified with `-c/--config`
2. Direct command-line API keys with `-k/--apikey`

The `get_config_from_file()` function in `helpers.py` reads these configurations and creates a dictionary of available API keys, which is then passed to the target factory.

Sources: [h8mail/utils/helpers.py:116-148](), [h8mail/utils/run.py:43-44]()

## Local Search System

The Local Search System allows h8mail to search through local breach files for target information. It supports multiple file formats and search modes:

1. Plain text files (`-lb/--local-breach`)
2. Gzip compressed files (`-gz/--gzip`)
3. Breach Compilation format (`-bc/--breachcomp`)

```mermaid
flowchart TD
    subgraph "Local Search Entry Points"
        local_search["local_search()"]
        local_gzip_search["local_gzip_search()"]
        breachcomp_check["breachcomp_check()"]
    end
    
    subgraph "File Operations"
        find_files["find_files()"]
        local_search_single["local_search_single()"]
        local_search_single_gzip["local_search_single_gzip()"]
    end
    
    subgraph "Processing Modes"
        single_file["Single File Mode"]
        multi_process["Multi-Process Mode"]
    end
    
    subgraph "Results Handling"
        local_breach_target["local_breach_target Objects"]
        local_to_targets["local_to_targets()"]
    end
    
    h8mail["h8mail() Function"] --> find_files
    find_files -->|"Text Files"| local_search
    find_files -->|"Gzip Files"| local_gzip_search
    h8mail -->|"BC Path"| breachcomp_check
    
    local_search -->|"If --single-file"| local_search_single
    local_search -->|"Otherwise"| multi_process
    
    local_gzip_search -->|"If --single-file"| local_search_single_gzip
    local_gzip_search -->|"Otherwise"| multi_process
    
    local_search_single --> local_breach_target
    multi_process --> local_breach_target
    local_search_single_gzip --> local_breach_target
    breachcomp_check -->|"Direct"| target_data["Target data"]
    
    local_breach_target --> local_to_targets
    local_to_targets --> target_data
```

The system supports both single-file mode (for better progress visibility) and multi-process mode (for performance) when searching through breach files.

Local search results are collected in `local_breach_target` objects which are later converted to format compatible with the main target objects using the `local_to_targets()` function.

Sources: [h8mail/utils/run.py:191-218](), [h8mail/utils/helpers.py:15-37](), [h8mail/utils/classes.py:13-32]()

## Chase System

The Chase System is an advanced feature that allows h8mail to discover related email addresses from initial targets. This creates a recursive search capability to uncover connected compromised accounts.

```mermaid
flowchart TD
    subgraph "Chase System"
        chase["chase() Function"]
        
        subgraph "Data Sources"
            hunter_related["Hunter.io Related Emails"]
            emailrep_related["EmailRep Related Profiles"]
            snusbase_related["Snusbase Related Emails"]
            leaklookup_related["Leak-Lookup Related Emails"]
        end
    end
    
    target_factory["target_factory() Function"] -->|"Process Target"| target["Target Object"]
    target -->|"If Chase Enabled"| chase
    
    chase --> hunter_related
    chase --> emailrep_related
    chase --> snusbase_related
    chase --> leaklookup_related
    
    hunter_related -->|"Collect"| related_emails["Related Emails List"]
    emailrep_related -->|"Collect"| related_emails
    snusbase_related -->|"Collect"| related_emails
    leaklookup_related -->|"Collect"| related_emails
    
    related_emails -->|"Recursive Call"| target_factory
```

Chase can operate in two modes:
1. Standard chase (`-ch/--chase`): Limited to Hunter.io related emails
2. Power chase (`--power-chase`): Searches for related emails across all API services

The chase depth is controlled by the chase limit parameter, which decrements with each recursive call to prevent endless searching.

Sources: [h8mail/utils/run.py:119-127](), [h8mail/utils/chase.py]()

## Data Flow Architecture

This diagram illustrates the complete flow of data through the h8mail system:

```mermaid
flowchart TD
    UserInput["User Input"] -->|"CLI Arguments"| ArgumentParser["Argument Parser"]
    ArgumentParser -->|"Parsed Args"| Runner["h8mail Runner"]
    
    Runner -->|"Extract"| InputTargets["Input Targets"]
    InputTargets -->|"Email List"| TargetFactory["Target Factory"]
    
    ConfigFiles["Config Files"] -->|"Load"| APIConfig["API Configuration"]
    CLIKeys["CLI API Keys"] -->|"Parse"| APIConfig
    APIConfig -->|"Pass to"| TargetFactory
    
    TargetFactory -->|"Create"| TargetObjects["Target Objects"]
    
    subgraph "API Processing"
        TargetObjects -->|"Query"| APIServices["External API Services"]
        APIServices -->|"Results"| TargetData["Target Data"]
    end
    
    subgraph "Local Processing"
        Runner -->|"Identify"| LocalFiles["Local Breach Files"]
        LocalFiles -->|"Search"| LocalSearch["Local Search System"]
        LocalSearch -->|"Results"| LocalFindings["Local Breach Findings"]
        LocalFindings -->|"Convert"| TargetData
    end
    
    subgraph "Chase Processing"
        TargetData -->|"Extract Related"| ChaseSystem["Chase System"]
        ChaseSystem -->|"New Targets"| TargetFactory
    end
    
    TargetData -->|"Format"| ResultsOutput["Results Output"]
    
    ResultsOutput -->|"Display"| ConsoleOutput["Console Output"]
    ResultsOutput -->|"Write"| CSVExport["CSV Export"]
    ResultsOutput -->|"Write"| JSONExport["JSON Export"]
```

Sources: [h8mail/utils/run.py:131-226](), [h8mail/utils/helpers.py:151-168](), [h8mail/utils/print_json.py]()

## Command Line Parser Architecture

The h8mail system uses argparse to process command-line arguments. The parser is configured with various argument groups that control different aspects of the system:

```mermaid
graph TD
    subgraph "Argument Parser"
        Parser["ArgumentParser"]
        
        subgraph "Target Options"
            Targets["-t/--targets"]
            URLs["-u/--url"]
            Query["-q/--custom-query"]
            Loose["--loose"]
        end
        
        subgraph "API Options"
            Config["-c/--config"]
            APIKey["-k/--apikey"]
            SkipDefaults["-sk/--skip-defaults"]
        end
        
        subgraph "Output Options"
            Output["-o/--output"]
            JSON["-j/--json"]
            Hide["--hide"]
        end
        
        subgraph "Search Options"
            BreachComp["-bc/--breachcomp"]
            LocalBreach["-lb/--local-breach"]
            Gzip["-gz/--gzip"]
            SingleFile["-sf/--single-file"]
        end
        
        subgraph "Misc Options"
            Chase["-ch/--chase"]
            PowerChase["--power-chase"]
            Debug["--debug"]
            GenConfig["-g/--gen-config"]
        end
    end
    
    Parser --> UserArgs["User Arguments"]
    UserArgs --> Runner["h8mail Runner"]
```

Sources: [h8mail/utils/run.py:228-358]()

## Component Interactions

The interactions between h8mail components follow a well-defined flow that makes the system modular and extensible:

1. The command-line interface parses user arguments to determine targets and search options
2. The h8mail runner coordinates the overall process
3. The target factory creates and processes target objects
4. Each target queries configured API services
5. Local search systems process breach files for matches
6. The chase system finds and adds related targets
7. Results are collected, formatted, and output

This modular design allows for easy extension with new data sources or output formats, as each component has a clear, focused responsibility.

## API Integration Table

The following table shows the mapping between API endpoints and the methods that handle them:

| API Service | Target Class Method | Configuration Key | Query Types |
|-------------|---------------------|------------------|-------------|
| HaveIBeenPwned v3 | `get_hibp3()` | `hibp` | email |
| EmailRep.io | `get_emailrepio()` | `emailrep` | email |
| Hunter.io (public) | `get_hunterio_public()` | - | email |
| Hunter.io (private) | `get_hunterio_private()` | `hunterio` | email |
| Snusbase | `get_snusbase()` | `snusbase_token`, `snusbase_url` | email, username, password, hash, ip, domain |
| Leak-Lookup (public) | `get_leaklookup_pub()` | `leak-lookup_pub` | email |
| Leak-Lookup (private) | `get_leaklookup_priv()` | `leak-lookup_priv` | email, username, password, ip, domain |
| WeLeakInfo (public) | `get_weleakinfo_pub()` | `weleakinfo_pub` | email |
| WeLeakInfo (private) | `get_weleakinfo_priv()` | `weleakinfo_priv` | email, username, password, hash, ip, domain |
| Dehashed | `get_dehashed()` | `dehashed_key`, `dehashed_email` | email, username, password, hash, ip, domain |
| BreachDirectory.org | `get_breachdirectory()` | `breachdirectory_user`, `breachdirectory_pass` | email, username, password, domain |
| Scylla.so | `get_scylla()` | - | email, username, password, hash, ip, domain |
| IntelX.io | `get_intelx()` | `intelx_key`, `intelx_maxfile` | email |

Sources: [h8mail/utils/classes.py:114-900](), [h8mail/utils/run.py:77-116]()

## Extensibility

h8mail's architecture is designed to be easily extensible:

1. **Adding a new API service**: Create a new method in the `target` class that follows the existing pattern, then add it to the `target_factory` function.

2. **Adding a new search type**: Implement a new search function, then add it to the h8mail function's processing logic.

3. **Adding a new output format**: Create a new formatting function and add it to the output handling section of the h8mail function.

This modular approach ensures that h8mail can be readily adapted to new data sources and requirements.

For more specific implementation details about individual components, see:
- [API Integration System](#5.1)
- [Local Search System](#5.2)
- [Chase System](#5.3)

---

# Page: API Integration System

# API Integration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/classes.py](h8mail/utils/classes.py)
- [h8mail/utils/intelx.py](h8mail/utils/intelx.py)
- [h8mail/utils/intelx_helpers.py](h8mail/utils/intelx_helpers.py)

</details>



## Overview

The API Integration System in h8mail is responsible for querying various external APIs to gather intelligence about target email addresses or other identifiers. This system enables h8mail to access multiple breach databases, reputation services, and OSINT sources to provide comprehensive information about potential security exposures.

For information about searching through local breach files, see [Local Search System](#5.2).

Sources: [h8mail/utils/classes.py:1-3]()

## Architecture Overview

The API Integration System revolves around the `target` class, which contains methods for interfacing with each supported external API. Each API integration follows a similar pattern but accommodates the specific requirements of individual services.

### Core Components Diagram

```mermaid
graph TD
    subgraph "API Integration System"
        Target["target Class"]
        MakeRequest["make_request Method"]
        APIHandlers["API-Specific Handlers"]
        ErrorHandling["Error Handling"]
    end

    Target --> MakeRequest
    Target --> APIHandlers
    APIHandlers --> ErrorHandling
    MakeRequest --> ErrorHandling

    subgraph "External API Services"
        HIBP["HaveIBeenPwned v3"]
        IntelX["IntelX.io"]
        EmailRep["EmailRep.io"]
        Scylla["Scylla.so"]
        Hunter["Hunter.io"]
        Snusbase["Snusbase"]
        LeakLookup["Leak-Lookup"]
        Dehashed["Dehashed.com"]
        BreachDir["BreachDirectory.org"]
    end

    MakeRequest --> |"HTTP Requests"| ExternalAPIs["External APIs"]
    ExternalAPIs --> HIBP
    ExternalAPIs --> IntelX
    ExternalAPIs --> EmailRep
    ExternalAPIs --> Scylla
    ExternalAPIs --> Hunter
    ExternalAPIs --> Snusbase
    ExternalAPIs --> LeakLookup
    ExternalAPIs --> Dehashed
    ExternalAPIs --> BreachDir

    subgraph "Configuration"
        APIKeys["API Keys"]
        CLIOptions["CLI Options"]
        ConfigFile["Config File"]
    end

    APIKeys --> Target
    CLIOptions --> Target
    ConfigFile --> APIKeys
```

Sources: [h8mail/utils/classes.py:35-111]()

## The Target Class

The `target` class is the cornerstone of the API integration system. It contains:

1. A consistent interface for all API requests via the `make_request` method
2. Specialized methods for each supported API service
3. Data storage for breach information and query results
4. Error handling for API interactions

### Structure and Properties

```mermaid
classDiagram
    class target {
        +String target
        +Int pwned
        +List data
        +Bool debug
        +Dict headers
        +make_request()
        +not_exists()
        +get_hibp3()
        +get_hibp3_pastes()
        +get_intelx()
        +get_emailrepio()
        +get_scylla()
        +get_hunterio_public()
        +get_hunterio_private()
        +get_snusbase()
        +get_leaklookup_pub()
        +get_leaklookup_priv()
        +get_dehashed()
        +get_breachdirectory()
    }
```

Sources: [h8mail/utils/classes.py:35-59]()

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `target` | String | The email address or identifier being investigated |
| `pwned` | Integer | Counter for the number of breaches/exposures found |
| `data` | List | Storage for all results found in API responses |
| `debug` | Boolean | Flag to enable/disable debug mode |
| `headers` | Dictionary | HTTP headers used for API requests |

Sources: [h8mail/utils/classes.py:41-58]()

## Request Handling System

The `make_request` method serves as the central HTTP client for all API integrations. It provides a consistent interface for all external API calls while supporting various HTTP methods, authentication options, and error handling.

### Request Flow Diagram

```mermaid
sequenceDiagram
    participant TargetMethod as "API-Specific Method"
    participant MakeRequest as "make_request"
    participant ExternalAPI as "External API"
    
    TargetMethod->>MakeRequest: Call with URL and parameters
    MakeRequest->>MakeRequest: Set headers & options
    MakeRequest->>ExternalAPI: Send HTTP request
    alt Request succeeds
        ExternalAPI->>MakeRequest: Return response
        MakeRequest->>TargetMethod: Return processed response
        TargetMethod->>TargetMethod: Parse data and update target.data
    else Request fails
        ExternalAPI->>MakeRequest: Error response
        MakeRequest->>TargetMethod: Error handling
        TargetMethod->>TargetMethod: Log failure
    end
```

Sources: [h8mail/utils/classes.py:67-111]()

### `make_request` Method Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `url` | String | The API endpoint URL | Required |
| `meth` | String | HTTP method to use | "GET" |
| `timeout` | Integer | Request timeout in seconds | 20 |
| `redirs` | Boolean | Whether to follow redirects | True |
| `data` | Dictionary | Data for POST requests | None |
| `params` | Dictionary | URL parameters | None |
| `verify` | Boolean | Verify SSL certificates | True |
| `auth` | Tuple | Authentication credentials | None |

Sources: [h8mail/utils/classes.py:67-77]()

## Supported APIs

The h8mail API Integration System supports multiple external services that provide breach data and email intelligence.

### API Services Table

| API Name | Purpose | Method | Authentication |
|----------|---------|--------|---------------|
| HaveIBeenPwned v3 | Check for breached accounts & pastes | GET | API Key Header |
| IntelX.io | Advanced intelligence search | Custom | API Key |
| EmailRep.io | Email reputation and associated profiles | GET | Optional API Key |
| Scylla.so | Breach data search | GET | None |
| Hunter.io | Domain email discovery | GET | API Key (private mode) |
| Snusbase | Breach data search | POST | API Key |
| Leak-Lookup | Breach data search | POST | API Key |
| Dehashed.com | Comprehensive breach data | GET | API Auth |
| BreachDirectory.org | Breach data search | GET | Username/Password |

Sources: [h8mail/utils/classes.py:114-900]()

### API Integration Patterns

Each API integration follows a similar pattern:

1. Log the start of the API query
2. Construct the appropriate URL and parameters
3. Make the API request using `make_request`
4. Parse the response data
5. Update the target's `data` list with relevant information
6. Increment the `pwned` counter if breaches are found
7. Handle any errors or exceptional cases

Sources: [h8mail/utils/classes.py:114-900]()

## Special Case: IntelX Integration

The IntelX API integration is more complex than others due to its advanced features and different workflow. It uses dedicated helper classes rather than direct API calls.

### IntelX Integration Flow

```mermaid
graph TD
    Target["target.get_intelx()"] --> IntelXClass["intelx Class"]
    IntelXClass --> GET_CAPABILITIES["GET_CAPABILITIES()"]
    IntelXClass --> Search["search()"]
    
    Search --> INTEL_SEARCH["INTEL_SEARCH()"]
    INTEL_SEARCH --> INTEL_SEARCH_RESULT["INTEL_SEARCH_RESULT()"]
    
    Target --> intelx_getsearch["intelx_getsearch()"]
    intelx_getsearch --> Search
    
    Search --> FILE_READ["FILE_READ()"]
    FILE_READ --> |"Downloads file"| LocalFile["Local File"]
    LocalFile --> LocalSearch["local_search()"]
    LocalSearch --> TargetData["Target Data"]
```

Sources: [h8mail/utils/classes.py:199-277](), [h8mail/utils/intelx_helpers.py:1-46](), [h8mail/utils/intelx.py:1-539]()

### Implementation Details

The IntelX integration:

1. Creates an instance of the `intelx` class with the user's API key
2. Checks capabilities and available "buckets" (data sources)
3. Performs a search for the target
4. Downloads resulting files that may contain the target information
5. Uses the local search functionality to scan these files
6. Updates the target's data with any findings

Sources: [h8mail/utils/classes.py:199-277](), [h8mail/utils/intelx_helpers.py:8-45]()

## Data Storage and Result Handling

All API results are stored in the `target.data` list as tuples containing:

1. A source identifier (e.g., "HIBP3", "EMAILREP_INFO")
2. The actual data retrieved from the API

### Result Storage Pattern

```mermaid
graph TD
    APIResponse["API Response"] --> |"Parse"| RelevantData["Relevant Data"]
    RelevantData --> |"Format"| StorageTuple["(Source_ID, Data_Value)"]
    StorageTuple --> |"Append to"| TargetData["target.data List"]
    
    subgraph "Example Data Tuples"
        HIBP3["('HIBP3', 'Adobe')"]
        EmailRep["('EMAILREP_INFO', 'Reputation: Good')"]
        Password["('SNUS_PASSWORD', 'p@ssw0rd123')"]
    end
    
    TargetData --> HIBP3
    TargetData --> EmailRep
    TargetData --> Password
```

Sources: [h8mail/utils/classes.py:127-137](), [h8mail/utils/classes.py:306-358]()

## Error Handling

The API Integration System implements robust error handling throughout:

1. Each API method has its own try/except block to catch and report errors
2. HTTP status codes are checked to ensure valid responses
3. Debug information is logged when enabled
4. Failed API requests don't prevent other APIs from being queried

### API Error Handling Example

For most API integrations, error handling follows this pattern:

```
try:
    # API request code
    if response.status_code not in [200, 404]:
        # Handle unexpected status code
    # Process successful response
except Exception as ex:
    # Log error and continue
```

Sources: [h8mail/utils/classes.py:114-150](), [h8mail/utils/classes.py:279-368]()

## Configuration System

API keys and settings are provided to the API Integration System through:

1. Command-line arguments
2. Configuration files
3. Environment variables (in some cases)

Each API integration method accepts the required authentication parameters and configures requests accordingly.

Sources: [h8mail/utils/classes.py:114-120](), [h8mail/utils/classes.py:279-287]()

## Extending with New APIs

To add a new API to the system, follow these steps:

1. Add a new method to the `target` class (e.g., `get_new_api`)
2. Use the standard patterns for request handling and error management
3. Parse the API response and store results in the `target.data` list
4. Increment the `pwned` counter when appropriate
5. Update the command-line interface to accept new API configuration

Sources: [h8mail/utils/classes.py:35-901]()

---

# Page: Local Search System

# Local Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/breachcompilation.py](h8mail/utils/breachcompilation.py)
- [h8mail/utils/localgzipsearch.py](h8mail/utils/localgzipsearch.py)
- [h8mail/utils/localsearch.py](h8mail/utils/localsearch.py)
- [h8mail/utils/summary.py](h8mail/utils/summary.py)

</details>



## Purpose and Scope

The Local Search System is a core component of h8mail that enables searching for target email addresses in local breach data files. This document covers the implementation details, architecture, and functionality of all local search capabilities in h8mail, including plain text file search, gzip compressed file search, and the specialized Breach Compilation search. For information about how h8mail integrates with external APIs for target searching, see [API Integration System](#5.1).

## System Overview

The Local Search System provides mechanisms to search for target email addresses in local files containing breach data. It supports three primary types of local searches:

1. **Plain Text File Search**: Searches for email targets in uncompressed text files
2. **GZip File Search**: Searches for email targets in gzip-compressed files
3. **Breach Compilation Search**: Specialized search for the Breach Compilation dataset format

Each search type can operate in either multi-process mode (for performance) or single-file mode (for stability with large files).

```mermaid
flowchart TD
    subgraph "h8mail Local Search System"
        LS["Local Search System"]
        LS --> PTFS["Plain Text File Search"]
        LS --> GFS["GZip File Search"] 
        LS --> BCS["Breach Compilation Search"]
        
        PTFS --> MPTF["Multi-Process Text Search\n(local_search)"]
        PTFS --> SPTF["Single-Process Text Search\n(local_search_single)"]
        
        GFS --> MPGF["Multi-Process GZip Search\n(local_gzip_search)"]
        GFS --> SPGF["Single-Process GZip Search\n(local_search_single_gzip)"]
        
        BCS --> NB["New Breachcomp\n(breachcomp_check)"]
        BCS --> OB["Old Breachcomp\n(old_breachcomp_check)"]
    end
```

Sources: [h8mail/utils/localsearch.py:89-109](), [h8mail/utils/localsearch.py:126-160](), [h8mail/utils/localgzipsearch.py:64-90](), [h8mail/utils/localgzipsearch.py:93-128](), [h8mail/utils/breachcompilation.py:37-60](), [h8mail/utils/breachcompilation.py:62-95]()

## Key Components and Implementation

### Local Search for Plain Text Files

The plain text search system provides two modes for searching through files:

1. **Multi-process mode**: Distributes file searches across multiple processes for performance
2. **Single-process mode**: Sequential search for improved stability with large files

```mermaid
classDiagram
    class local_search {
        +pool: Pool
        +found_list: list
        +async_results: list
        +files_to_parse: list
        +target_list: list
    }
    
    class worker {
        +filepath: string
        +target_list: list
        +found_list: list
        +size: int
    }
    
    class local_search_single {
        +files_to_parse: list
        +target_list: list
        +found_list: list
        +lines_no: int
    }
    
    class local_breach_target {
        +target: string
        +filepath: string
        +line: int
        +content: string
    }
    
    local_search --> worker: "creates worker\nprocesses"
    worker --> local_breach_target: "creates when\ntarget found"
    local_search_single --> local_breach_target: "creates when\ntarget found"
```

Sources: [h8mail/utils/localsearch.py:89-109](), [h8mail/utils/localsearch.py:49-87](), [h8mail/utils/localsearch.py:126-160]()

The multi-process search function `local_search` creates a worker pool, with one worker process assigned to each file in the list of files to search. Each worker process:

1. Opens the specified file
2. Searches each line for occurrences of targets
3. Creates `local_breach_target` objects for matches found
4. Returns a list of all matches

The single-process function `local_search_single` performs similar operations but sequentially, processing one file after another, and provides progress reporting.

### Local Search for GZip Files

The GZip search system mirrors the plain text search system but is specialized for handling gzip-compressed files:

```mermaid
classDiagram
    class local_gzip_search {
        +pool: Pool
        +found_list: list
        +async_results: list
        +files_to_parse: list
        +target_list: list
    }
    
    class gzip_worker {
        +filepath: string
        +target_list: list
        +found_list: list
        +size: int
    }
    
    class local_search_single_gzip {
        +files_to_parse: list
        +target_list: list
        +found_list: list
    }
    
    class local_breach_target {
        +target: string
        +filepath: string
        +line: int
        +content: string
    }
    
    local_gzip_search --> gzip_worker: "creates worker\nprocesses"
    gzip_worker --> local_breach_target: "creates when\ntarget found"
    local_search_single_gzip --> local_breach_target: "creates when\ntarget found"
```

Sources: [h8mail/utils/localgzipsearch.py:64-90](), [h8mail/utils/localgzipsearch.py:21-61](), [h8mail/utils/localgzipsearch.py:93-128]()

The GZip search functions use Python's native `gzip` library to read and decompress files line by line. This approach allows efficient searching without completely decompressing the files into memory.

### Breach Compilation Search

The Breach Compilation search is a specialized search mechanism for the Breach Compilation dataset, which has a specific directory structure:

```mermaid
flowchart TD
    subgraph "Breach Compilation Structure"
        BC["Breach Compilation Root Directory"]
        BC --> DATA["data/"]
        DATA --> ALPHA["a/, b/, c/, ..."]
        DATA --> SYM["symbols/"]
        ALPHA --> FILES["Text Files with\nEmail:Password"]
    end

    subgraph "Search Flow"
        TARGET["Target Email"] --> FIRST["First Character\nof Email"]
        FIRST --> |"Alphanumeric"| NAVIGATE["Navigate to\nCorresponding Directory"]
        FIRST --> |"Non-alphanumeric"| SYMBOLS["Navigate to\nsymbols/ Directory"]
        NAVIGATE --> SEARCH["Search Files\nfor Target"]
        SYMBOLS --> SEARCH
        SEARCH --> |"Match Found"| CLEAN["Clean Results\n(clean_targets)"]
        CLEAN --> RESULTS["Add to Target\nData as BC_PASS"]
    end
```

Sources: [h8mail/utils/breachcompilation.py:37-60](), [h8mail/utils/breachcompilation.py:17-35]()

The `breachcomp_check` function:
1. Navigates through the Breach Compilation directory structure based on the first character of the target email
2. When a matching file is found, searches for the target email in that file
3. Appends any matches found to the target's data with the identifier "BC_PASS"
4. Cleans results to ensure only exact matches are kept

## Data Flow

This diagram illustrates how data flows through the Local Search System:

```mermaid
sequenceDiagram
    participant Main as "h8mail Runner"
    participant LS as "Local Search System"
    participant Worker as "Worker Processes"
    participant LBT as "local_breach_target"
    participant Target as "Target Objects"
    
    Main->>LS: Request search with target_list
    LS->>LS: Determine file type (text/gzip/breachcomp)
    alt Plain Text Files
        LS->>Worker: Distribute files to workers
        Worker->>LBT: Create for each match
        Worker->>LS: Return local_breach_targets
    else GZip Files
        LS->>Worker: Distribute files to gzip workers
        Worker->>LBT: Create for each match
        Worker->>LS: Return local_breach_targets
    else Breach Compilation
        LS->>LS: Navigate directory structure
        LS->>LS: Search files & clean results
        LS->>LS: Add results directly to targets
    end
    
    LS->>Main: Return local_breach_targets
    Main->>Target: Integrate results with local_to_targets
```

Sources: [h8mail/utils/localsearch.py:14-35](), [h8mail/utils/breachcompilation.py:37-60]()

## Integration with Target System

The Local Search System integrates with the main Target System through the `local_to_targets` function, which:

1. Takes a list of target objects and local breach targets
2. Finds the corresponding email in the target list
3. Appends the found data to the target's data attribute
4. Increments the target's pwned counter

```mermaid
classDiagram
    class Target {
        +target: string
        +data: list
        +pwned: int
        +dump()
    }
    
    class local_breach_target {
        +target: string
        +filepath: string
        +line: int
        +content: string
    }
    
    class local_to_targets {
        +targets: list[Target]
        +local_results: list[local_breach_target]
        +user_args: object
    }
    
    local_to_targets --> Target: "Updates"
    local_to_targets --> local_breach_target: "Processes"
```

Sources: [h8mail/utils/localsearch.py:14-35]()

## Multi-process vs. Single-process Mode

The Local Search System provides two operational modes:

1. **Multi-process mode**: 
   - Utilizes Python's `multiprocessing.Pool` to distribute workload
   - Creates one worker process per file
   - Provides significant performance benefits on multi-core systems
   - Preferred for processing many smaller files

2. **Single-process mode**:
   - Processes files sequentially
   - Provides real-time progress reporting
   - More memory-efficient for very large files
   - More stable for certain file types
   - Activated with the `-sf/--single-file` command line option

Sources: [h8mail/utils/localsearch.py:89-109](), [h8mail/utils/localsearch.py:126-160](), [h8mail/utils/localgzipsearch.py:64-90](), [h8mail/utils/localgzipsearch.py:93-128]()

## Error Handling and Character Encoding

The Local Search System includes robust error handling:

1. **Character Encoding**: 
   - Attempts to decode lines using CP437 encoding
   - Falls back to raw data if decoding fails
   - Reports decoding errors but continues processing

2. **Process Management**:
   - Handles keyboard interrupts (CTRL+C) gracefully
   - Terminates worker pool when interrupted
   - Sets timeouts for worker processes

3. **File Operations**:
   - Handles file access errors
   - Reports problems with specific files while continuing with others

Sources: [h8mail/utils/localsearch.py:64-66](), [h8mail/utils/localsearch.py:73-76](), [h8mail/utils/localgzipsearch.py:41-54](), [h8mail/utils/localgzipsearch.py:110-124]()

## Performance Considerations

The Local Search System includes several optimizations for performance:

1. **Line Counting**: Uses a specialized function `raw_in_count` to efficiently count lines in large files
2. **Progress Reporting**: Provides real-time progress indicators for single-process searches
3. **Worker Pool**: Dynamically allocates file processing to available CPU cores
4. **Memory Efficiency**: Processes files line by line rather than loading entire files into memory
5. **GZip Handling**: Decompresses gzipped files on the fly rather than fully decompressing them first

| Search Mode | Best For | Considerations |
|-------------|----------|----------------|
| Multi-process (Default) | Many smaller files | Higher CPU usage, better throughput |
| Single-process (`-sf`) | Very large files | Lower memory usage, progress reporting |
| GZip Compressed | Compressed breach data | Slightly slower due to decompression |
| Breach Compilation | BreachCompilation dataset | Specialized directory structure |

Sources: [h8mail/utils/localsearch.py:38-46](), [h8mail/utils/localsearch.py:112-123](), [h8mail/utils/localgzipsearch.py:13-18]()

## Summary

The Local Search System provides a flexible and efficient mechanism for searching through local breach data files for target email addresses. It supports multiple file formats, offers both multi-process and single-process search modes, and seamlessly integrates with the main Target System of h8mail.

The system's modular design allows for specialized handling of different file types while maintaining a consistent interface for the rest of the application. This enables h8mail to efficiently process large volumes of breach data locally, complementing the online API search capabilities described in [API Integration System](#5.1).

---

# Page: Chase System

# Chase System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [h8mail/utils/chase.py](h8mail/utils/chase.py)
- [h8mail/utils/run.py](h8mail/utils/run.py)

</details>



## Purpose and Scope

The Chase System in h8mail provides a powerful feature for recursively discovering and targeting related email addresses. When enabled, it allows h8mail to automatically add newly discovered email addresses to the investigation queue, creating a chain of related targets. This document focuses specifically on the implementation, workflow, and usage of the Chase System. For information about the overall email targeting system, see [Target System](#3.1), and for information about the various data sources that feed into the Chase System, see [Data Sources](#3.2).

## Overview

The Chase System is a recursive discovery mechanism that expands your initial target list by following leads from discovered information. When h8mail finds related email addresses through its various data sources, the Chase System can automatically add these newly discovered addresses to your target list, allowing for deeper investigation and broader coverage of potentially compromised accounts within an organization or related to an individual.

```mermaid
flowchart TD
    subgraph "Chase System Overview"
        A["Initial Target Email"]
        B["API Queries"]
        C["Related Emails Found"]
        D["New Target List"]
        E["Recursive Processing"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E -->|Repeat until chase limit| B
    end
```

Sources: [h8mail/utils/chase.py:7-46](), [h8mail/utils/run.py:119-126]()

## Core Components

The Chase System consists of two main components:

1. **The chase() function** - Core logic for identifying related emails from a target's data
2. **Integration with target_factory()** - Recursive processing of discovered emails

### Chase Function

The `chase()` function in `chase.py` is the heart of the system. It extracts related email addresses from a target's data based on specific conditions and returns them as a list of new targets to investigate.

```mermaid
classDiagram
    class chase {
        +function chase(target, user_args)
        -Examine target.data
        -Extract related emails
        -Return new_targets list
    }
    
    class Target {
        +String target
        +List data
        +Various methods
    }
    
    class UserArgs {
        +Int chase_limit
        +Boolean power_chase
        +Boolean debug
    }
    
    chase --> Target : processes
    chase --> UserArgs : references
```

Sources: [h8mail/utils/chase.py:7-46]()

### Integration with Target Factory

The `target_factory()` function in `run.py` integrates the Chase System into the broader h8mail workflow. It manages the recursion and depth limits of the chasing process.

```mermaid
flowchart TD
    A["target_factory()"]
    B["Process current target"]
    C["Chase limit > 0?"]
    D["chase() function"]
    E["Recursive target_factory() call"]
    F["Add to finished targets"]
    G["Return all targets"]
    
    A --> B
    B --> C
    C -->|Yes| D
    C -->|No| F
    D --> E
    E --> F
    F --> G
```

Sources: [h8mail/utils/run.py:33-128](), particularly [h8mail/utils/run.py:119-126]()

## Chase Modes

The Chase System operates in two distinct modes, controlled by command-line arguments:

### Standard Chase Mode

In standard chase mode, only related emails discovered through Hunter.io are followed. This provides a more controlled expansion of your target list.

### Power Chase Mode

Power chase mode expands the scope to include related emails from all API services and even attempts to extract email patterns from various fields in the data. This provides more aggressive discovery but may include more false positives.

| Mode | Command Line Option | Sources Used | Behavior |
|------|---------------------|--------------|----------|
| Standard Chase | `-ch N` | Hunter.io only | Only follows emails marked with "HUNTER_RELATED" |
| Power Chase | `-ch N --power-chase` | All APIs + pattern matching | Follows any data marked with "RELATED" or "EMAIL" and also looks for email patterns in other fields |

Sources: [h8mail/utils/chase.py:23-45](), [h8mail/utils/run.py:320-334]()

## Workflow

The following diagram illustrates the complete Chase System workflow, from command-line arguments to recursive processing:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant Runner as "h8mail Runner"
    participant Factory as "target_factory()"
    participant Chase as "chase() function"
    
    User->>CLI: h8mail -t email@example.com -ch 2
    CLI->>Runner: Parse arguments
    Runner->>Factory: Pass targets and args
    
    loop For each target
        Factory->>Factory: Process target with APIs
        Factory->>Chase: Call chase() if chase_limit > 0
        Chase-->>Factory: Return list of related emails
        Factory->>Factory: Decrement chase_limit
        Factory->>Factory: Recursive call with new targets
    end
    
    Factory-->>Runner: Return all processed targets
    Runner-->>User: Display results
```

Sources: [h8mail/utils/run.py:119-126](), [h8mail/utils/chase.py:7-46]()

## Implementation Details

### Related Email Identification

The Chase System identifies related emails differently based on whether power chase is enabled:

1. **Standard Chase**:
   - Only targets emails explicitly marked as "HUNTER_RELATED" in the data

2. **Power Chase**:
   - Targets any data marked as "RELATED" or "EMAIL"
   - Additionally uses regex pattern matching to find emails in other fields

```mermaid
flowchart TD
    A["chase() function"]
    B{"power_chase enabled?"}
    
    C["Look for HUNTER_RELATED tag"]
    D["Look for any RELATED or EMAIL tag"]
    E["Apply regex pattern matching"]
    
    F["Add to new_targets list"]
    G["Return new_targets"]
    
    A --> B
    B -->|No| C
    B -->|Yes| D
    D --> E
    C --> F
    D --> F
    E --> F
    F --> G
```

Sources: [h8mail/utils/chase.py:18-46]()

### Recursion Management

The Chase System manages recursion through the `chase_limit` parameter:

1. Initial value is set by the user via command line
2. For each level of recursion, the limit is decremented
3. When the limit reaches zero, chasing stops

This prevents infinite loops and controls the depth of the investigation.

Sources: [h8mail/utils/run.py:119-126]()

## Command Line Interface

The Chase System is controlled through two command line arguments:

```
-ch/--chase [LIMIT]      Add related emails from hunter.io to ongoing target list.
                         Define number of emails per target to chase. 
                         Requires hunter.io private API key if used without power-chase.

--power-chase            Add related emails from ALL API services to ongoing target list.
                         Use with --chase.
```

Sources: [h8mail/utils/run.py:320-334]()

## Code Flow

The following diagram illustrates the code flow when the Chase System is engaged:

```mermaid
flowchart TD
    CLI["Parse CLI arguments\nrun.py:parse_args()"]
    Main["h8mail() entry point\nrun.py:131"]
    Factory["target_factory()\nrun.py:33"]
    Process["Process current target\nwith API queries"]
    ChaseCheck{"user_args.chase_limit > 0?"}
    ChaseFunction["chase(current_target, user_args)\nchase.py:7"]
    RecursiveCall["Recursive target_factory() call\nwith chase results\nrun.py:123"]
    
    CLI --> Main
    Main --> Factory
    Factory --> Process
    Process --> ChaseCheck
    ChaseCheck -->|Yes| ChaseFunction
    ChaseFunction --> RecursiveCall
    RecursiveCall --> Factory
    ChaseCheck -->|No| Factory
```

Sources: [h8mail/utils/run.py:119-127](), [h8mail/utils/chase.py:7-46]()

## Usage Examples

### Basic Chase

To chase related emails from Hunter.io with a recursion depth of 2:

```
h8mail -t target@example.com -ch 2
```

### Power Chase

To chase related emails from all sources with a recursion depth of 3:

```
h8mail -t target@example.com -ch 3 --power-chase
```

### Chase with API Key

For optimal results with standard chase, provide a Hunter.io API key:

```
h8mail -t target@example.com -ch 2 -k "hunterio=your_api_key_here"
```

## Integration with h8mail Architecture

The following diagram shows how the Chase System integrates with the broader h8mail architecture:

```mermaid
flowchart TD
    subgraph "Command Line Interface"
        CLI["CLI Arguments\nParsing"]
    end
    
    subgraph "Core Runner"
        Runner["h8mail()\nrun.py:131"]
        Factory["target_factory()\nrun.py:33"]
    end
    
    subgraph "Target Processing"
        Target["Target Class\nclasses.py"]
        APIQueries["API Queries\n(HIBP, Hunter.io, etc.)"]
    end
    
    subgraph "Chase System"
        Chase["chase()\nchase.py:7"]
        RelatedEmails["Related Email\nExtraction"]
        Recursion["Recursive\nProcessing"]
    end
    
    CLI --> Runner
    Runner --> Factory
    Factory --> Target
    Target --> APIQueries
    APIQueries --> Target
    
    Factory -->|If chase_limit > 0| Chase
    Chase --> RelatedEmails
    RelatedEmails --> Recursion
    Recursion -->|New targets| Factory
```

Sources: [h8mail/utils/run.py:33-128](), [h8mail/utils/run.py:119-126](), [h8mail/utils/chase.py:7-46]()

## Considerations and Limitations

- **API Key Requirements**: Standard chase mode requires a Hunter.io API key for optimal results
- **Performance**: Higher chase limit values can significantly increase runtime as the number of targets grows exponentially
- **Rate Limiting**: API services may impose rate limits that affect chase performance
- **Relevance**: Not all discovered emails may be relevant to your investigation; use power chase with caution

## Summary

The Chase System is a powerful feature in h8mail that extends the tool's capability beyond single-target reconnaissance. By automatically discovering and investigating related email addresses, it provides a more comprehensive view of potential security exposures across related accounts and organizations. The system's configurable depth and two distinct modes (standard and power) offer flexibility to meet various investigation needs.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [h8mail/utils/version.py](h8mail/utils/version.py)
- [tests/test_h8mail.py](tests/test_h8mail.py)

</details>



This guide is intended for developers who want to contribute to the h8mail project. It covers the development environment setup, code organization, testing procedures, and the build and package process. For user documentation and installation instructions, see the [Installation](#2) page.

## Getting Started

This section covers the necessary steps to set up a development environment for h8mail.

### Prerequisites

Before you begin, make sure you have the following installed:

- Python 3.6 or higher
- pip (Python package manager)
- git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/khast3x/h8mail.git
   cd h8mail
   ```

2. Install h8mail in development mode:
   ```bash
   pip install -e .
   ```

This installs h8mail in "editable" mode, allowing you to modify the code without reinstalling the package.

### Project Structure

```mermaid
graph TD
    Root["h8mail Repository"] --> h8mail["h8mail/"]
    Root --> tests["tests/"]
    Root --> docs["docs/"]
    Root --> setup["setup.py"]
    Root --> makefiles["Makefile"]
    Root --> ci[".travis.yml"]
    
    h8mail --> utils["utils/"]
    h8mail --> main["__main__.py"]
    h8mail --> init["__init__.py"]
    
    utils --> run["run.py"]
    utils --> classes["classes.py"]
    utils --> helpers["helpers.py"]
    utils --> localsearch["localsearch.py"]
    utils --> localgzipsearch["localgzipsearch.py"]
    utils --> version["version.py"]
```

Sources: [h8mail/utils/version.py](), [tests/test_h8mail.py]()

## Development Workflow

The typical development workflow for contributing to h8mail involves:

```mermaid
flowchart TD
    subgraph "Development Cycle"
        direction LR
        setup["1. Setup Environment"] --> feature["2. Implement Feature/Fix"]
        feature --> test["3. Write/Run Tests"]
        test --> lint["4. Code Formatting"]
        lint --> pr["5. Submit Pull Request"]
    end
    
    test --> |"Tests Fail"| feature
    lint --> |"Formatting Issues"| feature
```

### Coding Standards

h8mail follows these coding standards:

1. **Code Formatting**: The project uses Black for code formatting
2. **Editor Configuration**: Use the provided .editorconfig file
3. **Indentation**: 4 spaces (as defined in .editorconfig)
4. **Line Endings**: LF (Unix-style)
5. **Character Encoding**: UTF-8

Sources: [.editorconfig]()

## Testing

Testing is a crucial part of the development process. h8mail uses Python's unittest framework.

### Test Structure

```mermaid
graph TD
    Tests["TestH8mail Class"] --> Setup["setUp()"]
    Tests --> TearDown["tearDown()"]
    Tests --> Simple["test_000_simple()"]
    Tests --> LocalFiles["test_002_local_files_txt_gz()"]
    Tests --> Url["test_003_url()"]
    
    Setup --> MakeTempDir["make_temp_directory()"]
    TearDown --> CleanFiles["Clean temp files"]
    
    LocalFiles --> TxtLocal["TXT LOCAL Test"]
    LocalFiles --> TxtSingleFile["TXT LOCAL-SINGLFILE Test"]
    LocalFiles --> GzLocal["GZ LOCAL Test"]
    LocalFiles --> GzSingleFile["GZ LOCAL-SINGLEFILE Test"]
```

Sources: [tests/test_h8mail.py:64-119]()

### Running Tests

You can run tests using different methods:

1. Using Python's setup.py:
   ```bash
   python setup.py test
   ```

2. Using Make:
   ```bash
   make test
   ```

3. Running a specific test:
   ```bash
   python -m unittest tests.test_h8mail.TestH8mail.test_000_simple
   ```

### Adding New Tests

When adding new features, you should also add corresponding tests:

1. Add a new test method to the `TestH8mail` class in `tests/test_h8mail.py`
2. Follow the naming convention `test_XXX_description()`
3. Use the `print_test_banner()` function to make test output readable
4. Create test data using the existing helper functions or add new ones as needed

Sources: [tests/test_h8mail.py:23-28](), [tests/test_h8mail.py:31-62]()

## Building and Packaging

This section covers how to build and package h8mail for distribution.

### Version Management

The version number is stored in `h8mail/utils/version.py`. Update this file when preparing a new release.

```python
__version__ = "2.5.6"  # Current version
```

Sources: [h8mail/utils/version.py:1-2]()

### Build Process

```mermaid
flowchart LR
    Update["Update Version"] --> Clean["Clean Build Artifacts"]
    Clean --> Test["Run Tests"]
    Test --> Build["Build Packages"]
    Build --> Release["Upload to PyPI"]
    
    subgraph "Build Steps"
        Build --> Source["Source Distribution"]
        Build --> Wheel["Wheel Distribution"]
    end
```

### Building Packages

You can build distribution packages using Make:

```bash
make dist
```

This command:
1. Cleans old build artifacts
2. Builds a source distribution (sdist)
3. Builds a wheel distribution (bdist_wheel)

The resulting packages will be in the `dist/` directory.

Sources: [Makefile:69-72]()

### Releasing a New Version

To release a new version:

1. Update the version in `h8mail/utils/version.py`
2. Run tests to ensure everything works
3. Build distribution packages
4. Release to PyPI using:
   ```bash
   make release
   ```

This will upload the distribution packages to PyPI using twine.

Sources: [Makefile:66-67]()

## Development Commands

The Makefile provides several useful commands for development:

| Command | Description |
|---------|-------------|
| `make clean` | Remove all build, test, coverage, and Python artifacts |
| `make lint` | Format code with Black |
| `make test` | Run tests |
| `make coverage` | Check code coverage and generate a report |
| `make dist` | Build source and wheel packages |
| `make install` | Install the package to the active Python's site-packages |

Use `make help` to see all available commands.

Sources: [Makefile:29-75]()

## Continuous Integration

h8mail uses Travis CI for continuous integration. The CI process:

1. Sets up a Python 3.6 environment
2. Installs h8mail in development mode
3. Runs the tests

```mermaid
flowchart TD
    Push["Push to GitHub"] --> Travis["Travis CI"]
    Travis --> Setup["Setup Python 3.6"]
    Setup --> Install["pip install -e ."]
    Install --> Test["python setup.py test"]
    Test --> |"Success"| Success["Build Passed"]
    Test --> |"Failure"| Failure["Build Failed"]
```

Sources: [.travis.yml:1-15]()

## Submitting Issues and Pull Requests

When submitting issues, please use the provided issue template and ensure that:

1. You have checked the wiki for answers to your question
2. You include your h8mail version, Python version, and OS
3. You provide a clear description of the issue
4. You include the commands you ran and the output/error messages

For pull requests:

1. Make sure all tests pass
2. Format your code with Black
3. Update documentation if necessary
4. Follow the existing code style

Sources: [.github/ISSUE_TEMPLATE.md:1-24]()

## Next Steps

For more specific information about the testing framework, see [Testing](#6.1), and for further details on building and packaging, see [Building and Packaging](#6.2).

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.travis.yml](.travis.yml)
- [Makefile](Makefile)
- [h8mail/utils/version.py](h8mail/utils/version.py)
- [tests/test_h8mail.py](tests/test_h8mail.py)

</details>



This page outlines the testing system for h8mail, including how to run existing tests and how to create new ones when contributing to the project. This documentation focuses on the automated test suite and test infrastructure. For information about building and packaging h8mail, see [Building and Packaging](#6.2).

## Testing Overview

h8mail uses Python's built-in `unittest` framework for testing its functionality. The test suite verifies core components like local file searching, target processing, and URL handling.

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        unittest["Python unittest Framework"]
        travis["Travis CI Integration"]
        makefile["Makefile test targets"]
    end

    subgraph "Test Suite"
        test_class["TestH8mail Class"]
        setup["setUp() - Creates temp files"]
        teardown["tearDown() - Cleans up files"]
        test_methods["Test Methods"]
    end

    subgraph "Test Cases"
        simple["test_000_simple - Basic targeting"]
        local_files["test_002_local_files_txt_gz - Local file search"]
        url_tests["test_003_url - URL-based targets"]
    end

    unittest --> test_class
    travis --> makefile
    makefile --> unittest
    
    test_class --> setup
    test_class --> teardown
    test_class --> test_methods
    
    test_methods --> simple
    test_methods --> local_files
    test_methods --> url_tests
    
    simple --> h8mail_run["run.h8mail()"]
    local_files --> h8mail_run
    url_tests --> h8mail_run
```

Sources: [tests/test_h8mail.py:6-21](), [.travis.yml:12-15](), [Makefile:56-58]()

## Running Tests

h8mail provides multiple ways to run tests depending on your needs.

### Running All Tests

To run the entire test suite:

```bash
# Using setup.py
python setup.py test

# Using Makefile
make test
```

### Test Coverage

To check code coverage:

```bash
# Using Makefile
make coverage
```

This runs the tests with coverage analysis, generates a report, and opens the HTML coverage report in your browser.

Sources: [Makefile:56-58](), [Makefile:60-64]()

## Test Structure

The test suite is organized in a single file called `test_h8mail.py` in the `tests` directory. It contains a primary test class `TestH8mail` that extends `unittest.TestCase`.

```mermaid
classDiagram
    class TestH8mail {
        +setUp()
        +tearDown()
        +test_000_simple()
        +test_002_local_files_txt_gz()
        +test_003_url()
    }
    
    unittest.TestCase <|-- TestH8mail
    
    class TestHelpers {
        +print_test_banner()
        +make_temp_directory()
    }
    
    TestH8mail ..> TestHelpers: uses
    
    note for TestH8mail "Main test class that sets up environment\nfor testing h8mail functionality"
    note for TestHelpers "Helper functions for banner printing\nand temporary file creation"
```

Sources: [tests/test_h8mail.py:23-29](), [tests/test_h8mail.py:31-61](), [tests/test_h8mail.py:64-119]()

### Test Setup and Teardown

Tests use temporary directories and files containing test data for email addresses and credentials:

1. `setUp()`: Creates a temporary directory with test files:
   - `test-emails.txt`: Contains test email addresses
   - `test-creds.txt`: Contains test credentials
   - `test-creds.tar.gz`: Compressed version of credentials

2. `tearDown()`: Cleans up by removing the temporary directory and its contents

Sources: [tests/test_h8mail.py:67-75](), [tests/test_h8mail.py:80-83]()

### Test Data Generation

The `make_temp_directory()` function creates the test data environment with predictable data:

| File | Contents |
|------|----------|
| test-emails.txt | - john.smith@gmail.com<br>- test@evilcorp.com<br>- notfound@email.com<br>- Invalid entries |
| test-creds.txt | - john.smith@gmail.com:SecretPASS<br>- test@evilcorp.com:An0therSECRETpassw0rd<br>- Invalid entries |
| test-creds.tar.gz | Compressed version of test-creds.txt |

Sources: [tests/test_h8mail.py:31-61]()

## Test Cases

The test suite contains several test cases that verify different aspects of h8mail:

### Basic Functionality Test

`test_000_simple`: Tests the most basic functionality of h8mail with a single target email.

```python
def test_000_simple(self):
    """Simple test"""
    run.print_banner()
    print_test_banner("VANILLA")
    user_args = run.parse_args(["-t", "test@example.com"])
    run.h8mail(user_args)
```

Sources: [tests/test_h8mail.py:85-91]()

### Local File Search Test

`test_002_local_files_txt_gz`: Tests the local file search functionality using both text and gzip files, in both multi-process and single-file modes.

```python
def test_002_local_files_txt_gz(self):
    """Local file search Test"""
    # Test text file search
    user_args_lb = run.parse_args(["-t", self.filetargets, "-lb", self.filetxt, "-sk"])
    run.h8mail(user_args_lb)
    # Test single-file mode
    user_args_lb = run.parse_args(["-t", self.filetargets, "-lb", self.filetxt, "-sk", "-sf"])
    run.h8mail(user_args_lb)
    
    # Test gzip file search
    user_args_gz = run.parse_args(["-t", self.filetargets, "-gz", self.filegz, "-sk"])
    run.h8mail(user_args_gz)
    # Test gzip single-file mode
    user_args_gz = run.parse_args(["-t", self.filetargets, "-gz", self.filegz, "-sk", "-sf"])
    run.h8mail(user_args_gz)
```

Sources: [tests/test_h8mail.py:93-109]()

### URL Target Test

`test_003_url`: Tests the ability to load targets from URLs, both clean and "messy" URLs.

```python
def test_003_url(self):
    # Test URL target loading from raw GitHub file
    user_args_lb = run.parse_args(["-u", "https://raw.githubusercontent.com/khast3x/h8mail/master/tests/test_email.txt"])
    run.h8mail(user_args_lb)
    # Test messy URL handling
    user_args_lb = run.parse_args(["-u", "https://raw.githubusercontent.com/khast3x/h8mail/master/tests/test_email.txt"])
    run.h8mail(user_args_lb)
```

Sources: [tests/test_h8mail.py:111-119]()

## Test Execution Flow

The following diagram illustrates how the test suite interacts with the h8mail system:

```mermaid
sequenceDiagram
    participant Test as TestH8mail
    participant Args as run.parse_args()
    participant Runner as run.h8mail()
    participant Target as Target Class
    participant Local as Local Search

    Test->>Test: setUp() - Create temp files
    
    Note over Test,Local: Basic Test
    Test->>Args: parse_args(["-t", "test@example.com"])
    Args-->>Test: user_args
    Test->>Runner: h8mail(user_args)
    Runner->>Target: Create target
    
    Note over Test,Local: Local File Test
    Test->>Args: parse_args(["-t", targets, "-lb", localfile, "-sk"])
    Args-->>Test: user_args_lb
    Test->>Runner: h8mail(user_args_lb)
    Runner->>Local: Execute local search
    Local-->>Runner: Return results
    
    Note over Test,Local: URL Test
    Test->>Args: parse_args(["-u", url])
    Args-->>Test: user_args_url
    Test->>Runner: h8mail(user_args_url)
    Runner->>Runner: Fetch URL content
    Runner->>Target: Create targets from URL
    
    Test->>Test: tearDown() - Clean up temp files
```

Sources: [tests/test_h8mail.py:85-119]()

## Continuous Integration

h8mail uses Travis CI for continuous integration testing. The configuration in `.travis.yml` sets up a Python 3.6 environment, installs h8mail in development mode, and runs the test suite using `python setup.py test`.

```yaml
language: python
python:
  - 3.6

install: pip install -e .

script: python setup.py test
```

Sources: [.travis.yml:1-15]()

## Writing New Tests

When adding new functionality to h8mail, you should add corresponding tests. Follow these guidelines:

1. Add new test methods to the `TestH8mail` class in `tests/test_h8mail.py`
2. Name test methods with `test_` prefix, followed by a number for ordering
3. Use `self.temp_dir` for accessing the temporary test directory
4. Use descriptive docstrings to explain what each test covers
5. Follow the pattern of creating arguments with `run.parse_args()` and then calling `run.h8mail()`

Example test method template:

```python
def test_new_feature(self):
    """Test description"""
    print_test_banner("NEW FEATURE")
    
    # Set up any special test requirements
    
    # Call h8mail with appropriate arguments
    user_args = run.parse_args(["-t", "test@example.com", "--new-feature"])
    run.h8mail(user_args)
    
    # Add assertions if needed
```

After adding new tests, verify they work by running:

```bash
make test
```

And check code coverage:

```bash
make coverage
```

Sources: [tests/test_h8mail.py:64-119](), [Makefile:56-64]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [h8mail/__init__.py](h8mail/__init__.py)
- [h8mail/__main__.py](h8mail/__main__.py)
- [setup.py](setup.py)

</details>



This document explains how to build, package, and distribute h8mail from source code. For installation instructions, see [Installation](#2) and its sub-pages.

## Overview

h8mail can be packaged in several formats:
- Python package (source distribution and wheel)
- Docker container

This page covers the build and packaging process for developers who want to contribute to h8mail or create their own distribution.

## Project Structure for Building

The h8mail project includes several key files that control its packaging process:

```mermaid
graph TD
    subgraph "Main Build Files"
        setup["setup.py"]
        version["h8mail/utils/version.py"]
        makefile["Makefile"]
        dockerfile["Dockerfile"]
    end
    
    subgraph "Package Entry Points"
        main["h8mail/__main__.py"]
        init["h8mail/__init__.py"]
    end
    
    subgraph "Documentation Files"
        pypi["PyPi.rst"]
    end
    
    setup --> |"reads version from"| version
    setup --> |"reads description from"| pypi
    makefile --> |"calls"| setup
    dockerfile --> |"runs"| setup
    init --> |"imports from"| version
    main --> |"entry point for"| setup
```

Sources: [setup.py:1-51](), [Dockerfile:1-10](), [Makefile:1-76](), [h8mail/__main__.py:1-18](), [h8mail/__init__.py:1-9]()

## Building from Source

### Prerequisites

To build h8mail from source, you need:
- Python 3.6 or higher
- pip
- git (to clone the repository)

### Build Process

```mermaid
flowchart TD
    clone["Clone Repository"] --> install_deps["Install Dependencies"]
    install_deps --> build["Build Package"]
    build --> |"For local use"| install["Install Locally"]
    build --> |"For distribution"| dist["Create Distribution Packages"]
    dist --> |"Optional"| publish["Publish to PyPI"]
    
    install_deps --> |"requests package"| build
```

Sources: [setup.py:18-22](), [Makefile:69-75]()

### Setup.py Configuration

The `setup.py` file defines how the package is built and what metadata is included. Key configuration elements include:

| Configuration | Value/Description |
|---------------|------------------|
| Name | h8mail |
| Version | Imported from h8mail/utils/version.py |
| Description | Email OSINT and password breach hunting tool |
| Dependencies | requests |
| Entry Point | h8mail = h8mail.__main__:main |
| Python Compatibility | Python 3.6+ |
| License | BSD license |

Sources: [setup.py:24-51]()

### Using the Makefile

The project includes a Makefile with several targets to simplify building and packaging:

```mermaid
graph TD
    make_clean["make clean"] --> |"removes build artifacts"| clean_state["Clean State"]
    clean_state --> make_dist["make dist"]
    make_dist --> |"builds packages"| dist_packages["Source & Wheel Packages"]
    dist_packages --> make_release["make release"]
    make_release --> |"uploads to PyPI"| pypi["PyPI Repository"]
    
    clean_state --> make_install["make install"]
    make_install --> |"installs locally"| local_install["Local Installation"]
```

Sources: [Makefile:32-75]()

### Common Make Commands

The most frequently used Make commands for building and packaging are:

| Command | Purpose |
|---------|---------|
| `make clean` | Remove all build artifacts and temporary files |
| `make dist` | Build source and wheel distribution packages |
| `make install` | Install h8mail locally |
| `make release` | Upload packages to PyPI (requires credentials) |

Sources: [Makefile:32-75]()

## Package Distribution

### Creating Distribution Packages

To create distribution packages, run:

```
make dist
```

This command will:
1. Clean any previous build artifacts
2. Run `python3 setup.py sdist` to create a source distribution
3. Run `python3 setup.py bdist_wheel` to create a wheel package
4. List the created packages in the `dist/` directory

Sources: [Makefile:69-72]()

### Distribution Package Contents

```mermaid
graph TD
    h8mail_pkg["h8mail package"] --> main_module["h8mail/__main__.py"]
    h8mail_pkg --> init_module["h8mail/__init__.py"]
    h8mail_pkg --> utils["h8mail/utils/"]
    h8mail_pkg --> other["Other modules"]
    
    main_module --> |"entry point"| run_util["utils/run.py:main()"]
    init_module --> |"imports"| version["utils/version.py"]
    
    metadata["Package Metadata"] --> setup_py["From setup.py"]
    metadata --> pypi_rst["From PyPi.rst"]
```

Sources: [setup.py:24-51](), [h8mail/__main__.py:1-18](), [h8mail/__init__.py:1-9]()

## Docker Packaging

### Docker Build Process

h8mail can be packaged as a Docker container using the provided Dockerfile.

```mermaid
flowchart TD
    base["Base Image: python:3-alpine"] --> install_deps["Install Dependencies:
    git, bash, requests"]
    install_deps --> copy["Copy Project Files"]
    copy --> setup_install["Run: python setup.py install"]
    setup_install --> entrypoint["Set Entrypoint: h8mail"]
    entrypoint --> default_cmd["Set Default Command: -h"]
```

Sources: [Dockerfile:1-10]()

### Building the Docker Image

To build the Docker image:

```
docker build -t h8mail .
```

### Running h8mail in Docker

Once built, you can run h8mail in Docker with:

```
docker run h8mail [options]
```

For example:
```
docker run h8mail -t test@example.com
```

Sources: [Dockerfile:8-9]()

## Development Setup

### Setting Up a Development Environment

```mermaid
flowchart LR
    clone["Clone Repository"] --> install_deps["Install Dependencies"]
    install_deps --> develop["Install in Development Mode"]
    develop --> modify["Make Code Changes"]
    modify --> test["Run Tests"]
    test --> |"If passing"| build["Build Package"]
    test --> |"If failing"| modify
    
    develop --> |"pip install -e ."| modify
```

### Code Quality and Testing

The Makefile includes targets for maintaining code quality:

| Command | Purpose |
|---------|---------|
| `make lint` | Format code with black |
| `make test` | Run tests |
| `make coverage` | Generate code coverage report |

Sources: [Makefile:53-64]()

## Version Management

The version number is stored in `h8mail/utils/version.py` and is imported by both `setup.py` and `__init__.py`. When releasing a new version, update this file with the new version number.

Sources: [setup.py:10](), [h8mail/__init__.py:5]()

## Entry Point Configuration

h8mail is configured to be available as a command-line tool through the entry point defined in `setup.py`:

```
entry_points={"console_scripts": ["h8mail = h8mail.__main__:main"]}
```

This maps the `h8mail` command to the `main()` function in `h8mail.__main__`.

Sources: [setup.py:46](), [h8mail/__main__.py:1-18]()

## Package Dependencies

h8mail has minimal dependencies, requiring only the `requests` package. This is defined in the `requirements`, `setup_requirements`, and `test_requirements` lists in `setup.py`.

Sources: [setup.py:18-22]()

## Summary

Building and packaging h8mail is straightforward thanks to the well-structured `setup.py` file and comprehensive Makefile. Developers can easily create Python packages or Docker containers depending on their distribution needs.