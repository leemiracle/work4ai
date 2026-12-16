# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

pwnedOrNot is an Open Source Intelligence (OSINT) tool designed to check if email addresses or domains have been compromised in data breaches. The tool operates in two phases:

1. It tests email addresses using the HaveIBeenPwned (HIBP) API v3 to determine if they have been involved in known data breaches
2. It searches for associated passwords in available public data dumps

This document provides an overview of the pwnedOrNot system architecture, its core components, and how they interact. For detailed installation instructions, see [Installation and Setup](#2), and for specific usage examples, see [Usage Examples](#4).

Sources: [README.md:3-3](), [README.md:20-25]()

## System Architecture

### High-Level Architecture

The pwnedOrNot tool architecture consists of several key components that work together to provide breach information and password recovery functionality.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["pwnedornot.py CLI"]
    end
    
    subgraph "Configuration"
        config["config.json"]
    end
    
    subgraph "External Services"
        HIBP["HaveIBeenPwned API v3"]
        Dumps["Public Password Dumps"]
    end
    
    CLI -->|"reads API key"| config
    CLI -->|"authenticates & queries"| HIBP
    CLI -->|"searches for passwords"| Dumps
    
    User -->|"provides input\n(email/domain)"| CLI
```

Sources: [pwnedornot.py:63-63](), [pwnedornot.py:91-94](), [pwnedornot.py:153-159](), [pwnedornot.py:242-247]()

### Core Components

pwnedOrNot consists of the following key components:

| Component | Description | File Reference |
|-----------|-------------|----------------|
| CLI Interface | Main script that processes user input and displays results | [pwnedornot.py]() |
| Configuration Storage | Manages API key and user settings | [config.json]() |
| HIBP API Integration | Communicates with HaveIBeenPwned API v3 | [pwnedornot.py:153-159](), [pwnedornot.py:242-247]() |
| Password Dump Processing | Searches for passwords in public dumps | [pwnedornot.py:240-306]() |
| Rate Limiting Handler | Manages API rate limits through retry mechanism | [pwnedornot.py:189-193](), [pwnedornot.py:250-254]() |

Sources: [pwnedornot.py:5-30](), [pwnedornot.py:88-108](), [pwnedornot.py:152-196](), [pwnedornot.py:240-306]()

## Functional Workflow

### User Input Processing

pwnedOrNot supports multiple types of input and search options through command-line arguments.

```mermaid
flowchart TD
    Start["main()"] --> Banner["banner()"]
    Banner --> ReadConfig["read_config()"]
    ReadConfig --> InputCheck{"Check input type"}
    
    InputCheck -->|"-l/--list"| DomainsList["domains_list()"]
    InputCheck -->|"-c/--check DOMAIN"| DomainCheck["domain_check()"]
    InputCheck -->|"-b/--breach NAME"| BreachInfo["breach_info()"]
    InputCheck -->|"-e/--email + -d/--domain"| FilteredCheck["filtered_check()"]
    InputCheck -->|"-e/--email only"| Check["check()"]
    InputCheck -->|"-f/--file only"| FileCheck["Process emails from file"]
    InputCheck -->|"-f/--file + -d/--domain"| FileWithDomain["Process emails with domain filter"]
    
    FileCheck -->|"For each email"| Check
    FileWithDomain -->|"For each email"| FilteredCheck
    
    DomainsList --> Quit["quit()"]
    DomainCheck --> Quit
    BreachInfo --> Quit
    FilteredCheck --> Dump["dump()"]
    Check --> Dump
    Dump --> Quit
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:5-30]()

### API Interaction Flow

The tool interacts with multiple HIBP API endpoints based on the user's query type.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "pwnedornot.py"
    participant HIBP as "HaveIBeenPwned API v3"
    participant Dumps as "Public Dumps"
    
    User->>CLI: Provide command line args
    CLI->>CLI: Process arguments
    
    alt Single Email Check
        CLI->>HIBP: GET /api/v3/breachedaccount/{email}
        HIBP->>CLI: Return breach information
        
        alt If breach found and --nodumps not used
            CLI->>HIBP: GET /api/v3/pasteaccount/{email}
            HIBP->>CLI: Return paste information
            CLI->>Dumps: Search for passwords
            Dumps->>CLI: Return passwords if found
        end
    else Domain Check
        CLI->>HIBP: GET /api/v3/breaches?domain={domain}
        HIBP->>CLI: Return domain breach information
    else List All Domains
        CLI->>HIBP: GET /api/v3/breaches
        HIBP->>CLI: Return all breached domains
    else Specific Breach Info
        CLI->>HIBP: GET /api/v3/breach/{breach_name}
        HIBP->>CLI: Return specific breach details
    end
    
    CLI->>User: Display formatted results
```

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:240-306](), [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## Key Functions and Data Processing

### Main Function Architecture

The architecture of pwnedOrNot is organized around several key functions that handle different aspects of the tool's operation.

```mermaid
classDiagram
    class main {
        +Process arguments
        +Call appropriate functions
    }
    
    class check {
        +Check breach status for email
        +Display breach information
        +Call dump() if needed
    }
    
    class filtered_check {
        +Check breach status with domain filter
        +Display filtered breach information
        +Call dump() if needed
    }
    
    class dump {
        +Search for passwords in public dumps
        +Display found passwords
    }
    
    class breach_info {
        +Get information about specific breach
        +Display breach details
    }
    
    class domains_list {
        +Get list of all breached domains
        +Display domain names
    }
    
    class domain_check {
        +Check if domain is breached
        +Display domain breach information
    }
    
    main --> check
    main --> filtered_check
    main --> breach_info
    main --> domains_list
    main --> domain_check
    check --> dump
    filtered_check --> dump
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239](), [pwnedornot.py:240-306](), [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

### Data Processing Flow

This diagram illustrates how data flows through the system and gets processed.

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["User Input"]
        Args["ArgumentParser"]
        Input --> Args
        Args --> InputType{"Input Type"}
    end
    
    subgraph "API Interaction"
        SingleEmail["check()"]
        DomainFiltered["filtered_check()"]
        BreachInfo["breach_info()"]
        DomainsList["domains_list()"]
        DomainCheck["domain_check()"]
        
        InputType -->|"Email"| SingleEmail
        InputType -->|"Email + Domain"| DomainFiltered
        InputType -->|"Breach Name"| BreachInfo
        InputType -->|"List Domains"| DomainsList
        InputType -->|"Check Domain"| DomainCheck
    end
    
    subgraph "Response Processing"
        ProcessResponse["Process API Response"]
        RetryHandler["Handle Rate Limiting"]
        PasswordSearch["dump()"]
        
        SingleEmail --> ProcessResponse
        DomainFiltered --> ProcessResponse
        BreachInfo --> ProcessResponse
        DomainsList --> ProcessResponse
        DomainCheck --> ProcessResponse
        
        ProcessResponse -->|"Status 429"| RetryHandler
        RetryHandler --> SingleEmail
        
        ProcessResponse -->|"Status 200 & !nodumps"| PasswordSearch
    end
    
    subgraph "Output"
        DisplayResults["Display Formatted Results"]
        WriteToFile["Write Results to File"]
        
        ProcessResponse --> DisplayResults
        PasswordSearch --> DisplayResults
        ProcessResponse -->|"--filepawned option"| WriteToFile
    end
```

Sources: [pwnedornot.py:5-30](), [pwnedornot.py:109-150](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239](), [pwnedornot.py:240-306]()

## Key Features

pwnedOrNot provides several key features for checking breach information:

1. **Email breach checking**: Check if individual email addresses have been compromised
2. **Batch processing**: Process multiple email addresses from a file
3. **Domain filtering**: Filter breach results by domain name
4. **Domain breach checking**: Check if entire domains have been compromised
5. **Password recovery**: Search for compromised passwords in public dumps
6. **API rate limit handling**: Automatically handle HIBP API rate limiting with retries
7. **Breach details**: Display comprehensive information about breaches

Sources: [README.md:42-63](), [pwnedornot.py:5-30]()

## API Integration

pwnedOrNot integrates with the HaveIBeenPwned API v3, which requires authentication with an API key. The tool interacts with the following endpoints:

| Endpoint | Function | Purpose |
|----------|----------|---------|
| `/api/v3/breachedaccount/{email}` | `check()` | Get breach information for an email |
| `/api/v3/breachedaccount/{email}?domain={domain}` | `filtered_check()` | Get domain-filtered breach information |
| `/api/v3/pasteaccount/{email}` | `dump()` | Get paste information for email |
| `/api/v3/breach/{breach_name}` | `breach_info()` | Get information about specific breach |
| `/api/v3/breaches` | `domains_list()` | Get list of all breached domains |
| `/api/v3/breaches?domain={domain}` | `domain_check()` | Check if domain is breached |

The tool handles various API response codes as defined in the `response_codes` dictionary:

| Code | Description | Handling |
|------|-------------|----------|
| 200 | OK | Process and display breach information |
| 404 | Not Pwned | Display "not pwned" message |
| 429 | Too many requests | Wait for rate limit and retry |
| Others | Various errors | Display error message |

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:153-159](), [pwnedornot.py:242-247](), [pwnedornot.py:309-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

## Deployment Options

pwnedOrNot can be deployed in multiple ways:

1. **Native Installation**: Using the `install.sh` script on Linux systems (including Kali, Ubuntu, BlackArch, Nethunter, and Termux)
2. **Package Manager**: Installation via package manager on BlackArch Linux (`pacman -S pwnedornot`)
3. **Docker Deployment**: Containerized deployment using the provided Dockerfile

Native and Docker installations both set up the required configuration directory structure and install necessary dependencies.

Sources: [README.md:72-94]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



This document explains the various installation methods and initial configuration options for pwnedOrNot. It covers native installation on different operating systems, Docker deployment, and the necessary configuration steps to get the tool up and running. For information about using the tool after installation, see [Core Functionality](#3) and [Usage Examples](#4).

## Prerequisites

Before installing pwnedOrNot, ensure you have the following:

- Python 3 and pip3
- Git (for cloning the repository)
- An API key from the HaveIBeenPwned service (https://haveibeenpwned.com/API/v3)
- Internet connection (required for API interactions)

```mermaid
flowchart LR
    subgraph "Prerequisites"
        python["Python 3"]
        pip["pip3"]
        git["Git"]
        api["HIBP API Key"]
        internet["Internet Connection"]
    end
    
    subgraph "Installation Methods"
        native["Native Installation"]
        docker["Docker Deployment"]
        package["Package Manager (BlackArch)"]
    end
    
    python --> native
    pip --> native
    git --> native
    
    python -.-> docker
    pip -.-> docker
    git --> docker
    
    package --> blackarch["BlackArch Linux"]
    
    native --> config["Configuration Setup"]
    docker --> config
    blackarch --> config
    
    api --> config
    config --> ready["Ready to Use"]
```

Sources: [README.md:64-71](), [README.md:22-24]()

## Installation Methods

pwnedOrNot can be installed in three primary ways:

### 1. Native Installation

This method works for Ubuntu, Kali Linux, Nethunter, and Termux environments.

```bash
git clone https://github.com/thewhiteh4t/pwnedOrNot.git
cd pwnedOrNot
chmod +x install.sh
./install.sh
```

The `install.sh` script:
- Installs the required Python packages (`requests` and `html2text`)
- Creates a configuration directory at `~/.config/pwnedornot/`
- Copies the `config.json` file to the configuration directory

Sources: [README.md:72-80](), [install.sh:1-19]()

### 2. BlackArch Linux Installation

If you're using BlackArch Linux, you can install pwnedOrNot directly from the package manager:

```bash
pacman -S pwnedornot
```

This method uses the system's package manager to handle all dependencies and configuration automatically.

Sources: [README.md:82-86]()

### 3. Docker Deployment

For containerized deployment, you can use Docker:

```bash
git clone https://github.com/thewhiteh4t/pwnedOrNot.git
docker build -t pon .
docker run -it pon
```

The Dockerfile:
- Uses Alpine Linux as the base image
- Installs Python 3, pip, and development tools
- Copies the repository contents to the container
- Runs the installation script inside the container

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        clone["git clone repository"]
        build["docker build -t pon ."]
        run["docker run -it pon"]
    end
    
    subgraph "Dockerfile Execution"
        alpine["FROM alpine:latest"]
        apk["Install Python and pip"]
        copy["Copy repository files"]
        install["Execute install.sh"]
    end
    
    clone --> build
    build --> run
    
    build --> alpine
    alpine --> apk
    apk --> copy
    copy --> install
```

Sources: [README.md:88-94](), [Dockerfile:1-12]()

## Installation Process Details

The `install.sh` script handles the core installation process:

```mermaid
flowchart TD
    start["Start Installation"]
    deps["Install Dependencies
    - requests
    - html2text"]
    mkdir["Create ~/.config/pwnedornot directory"]
    copy["Copy config.json to configuration directory"]
    finish["Installation Complete"]
    
    start --> deps
    deps --> mkdir
    mkdir --> copy
    copy --> finish
```

Sources: [install.sh:1-19]()

## Configuration Setup

After installation, you need to configure the API key required to use the HaveIBeenPwned service.

### API Key Configuration

1. Purchase an API key from the HaveIBeenPwned website: https://haveibeenpwned.com/API/v3
2. Open the configuration file located at `~/.config/pwnedornot/config.json`
3. Add your API key to the configuration file

The configuration file will be automatically created during installation but requires your API key to be added manually.

### Configuration File Structure

The `config.json` file contains:
- The API key for HaveIBeenPwned API
- Other configuration settings for the tool

```mermaid
flowchart TD
    subgraph "Configuration Process"
        purchase["Purchase API Key from HIBP"]
        locate["Locate config.json in ~/.config/pwnedornot/"]
        edit["Edit config.json"]
        add["Add API Key"]
        save["Save Configuration File"]
    end
    
    purchase --> locate
    locate --> edit
    edit --> add
    add --> save
    
    save --> use["Ready to Use pwnedOrNot"]
```

Sources: [README.md:22-24](), [install.sh:12-16]()

## Verification

To verify your installation is working correctly:

1. Make sure the API key is properly configured in the config file
2. Run a basic command to test the functionality:

```bash
python3 pwnedornot.py -h
```

This should display the help menu with all available options.

Sources: [README.md:103-105]()

## System Compatibility

pwnedOrNot has been tested on various operating systems:

| Operating System | Support |
|------------------|---------|
| Kali Linux       | ✓       |
| BlackArch Linux  | ✓       |
| Kali Nethunter   | ✓       |
| Termux           | ✓       |
| Windows          | Limited (recommended via WSL2 or VM) |

Windows users are advised to use Kali Linux through WSL2 or a virtual machine for the best experience.

Sources: [README.md:64-70]()

## Updates

To update pwnedOrNot to the latest version:

```bash
cd pwnedOrNot
git pull
```

This will fetch and apply any updates from the repository.

Sources: [README.md:96-100]()

## Troubleshooting

Common installation issues and their solutions:

1. **Missing Python dependencies**: If you encounter any errors related to missing Python modules, manually install them using:
   ```bash
   pip3 install requests html2text
   ```

2. **Permission issues**: If you encounter permission issues during installation, ensure you have the necessary permissions to:
   - Execute install.sh
   - Create directories in your home folder
   - Install Python packages

3. **Configuration directory issues**: If the configuration directory isn't created properly, manually create it and copy the config file:
   ```bash
   mkdir -p ~/.config/pwnedornot
   cp config.json ~/.config/pwnedornot/
   ```

Sources: [install.sh:1-19]()

---

# Page: Native Installation

# Native Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.sh](install.sh)

</details>



## Purpose and Scope

This document details the process of installing pwnedOrNot directly on a system using the native installation method. This installation approach is suitable for users who want to run pwnedOrNot directly on their host system without virtualization or containerization. For Docker-based deployment, see [Docker Deployment](#2.2). For API key configuration after installation, see [API Key Configuration](#2.3).

## Prerequisites

Before installing pwnedOrNot, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Operating System | Ubuntu, Kali Linux, BlackArch Linux, Kali Nethunter, or Termux |
| Python | Python 3.x |
| Git | For cloning the repository |
| Internet connection | For downloading dependencies |

Sources: [README.md:64-70]()

## Installation Process

The installation process follows a straightforward sequence of steps that prepare your system to run pwnedOrNot.

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Change to Repository Directory"]
    B --> C["Make install.sh Executable"]
    C --> D["Run install.sh"]
    D --> E["Configuration Complete"]
    
    subgraph "install.sh Execution"
        F["Install Python Dependencies"] --> G["Create Configuration Directory"]
        G --> H["Copy Configuration File"]
    end
    
    D -.-> F
```

### Step-by-Step Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/thewhiteh4t/pwnedOrNot.git
   ```

2. **Navigate to the project directory**

   ```bash
   cd pwnedOrNot
   ```

3. **Make the installation script executable**

   ```bash
   chmod +x install.sh
   ```

4. **Run the installation script**

   ```bash
   ./install.sh
   ```

Sources: [README.md:75-80]()

## Installation Script Details

The `install.sh` script performs several key actions to set up pwnedOrNot:

```mermaid
flowchart TD
    A["install.sh"] --> B["Install Python Dependencies"]
    A --> C["Create Configuration Directory"]
    A --> D["Copy Configuration File"]
    
    B --> B1["requests package"]
    B --> B2["html2text package"]
    
    C --> C1["$HOME/.config/pwnedornot/"]
    
    D --> D1["config.json transferred to configuration directory"]
```

### Python Dependencies

The script installs the following Python packages using pip3:

| Package | Purpose |
|---------|---------|
| requests | For making HTTP requests to the HaveIBeenPwned API |
| html2text | For converting HTML responses to readable text |

### Configuration Setup

The script creates a dedicated configuration directory in the user's home directory and copies the default configuration file:

1. Creates directory: `$HOME/.config/pwnedornot`
2. Copies `config.json` from the repository to this directory

Sources: [install.sh:1-19]()

## Installation for Specific Platforms

### Ubuntu / Kali Linux / Nethunter / Termux

Follow the standard installation process described above.

### BlackArch Linux

BlackArch Linux users can install pwnedOrNot directly from the package manager:

```bash
pacman -S pwnedornot
```

Sources: [README.md:82-86]()

## Post-Installation Configuration

After installation, you'll need to configure your HaveIBeenPwned API key in the configuration file. This step is essential as the tool requires an API key to function.

```mermaid
flowchart LR
    A["Installation Completed"] --> B["Edit config.json"]
    B --> C["Add HIBP API Key"]
    C --> D["Ready to Use pwnedOrNot"]
    
    subgraph "Configuration File Location"
        E["$HOME/.config/pwnedornot/config.json"]
    end
    
    B -.-> E
```

The configuration file is located at:
```
$HOME/.config/pwnedornot/config.json
```

For detailed instructions on configuring your API key, see [API Key Configuration](#2.3).

Sources: [README.md:22-24](), [install.sh:15-16]()

## Directory Structure After Installation

The installation creates the following structure:

```
$HOME/
└── .config/
    └── pwnedornot/
        └── config.json  # Configuration file with API key
```

The source code remains in the directory where you cloned the repository.

Sources: [install.sh:12-16]()

## System Compatibility

The native installation method has been tested and confirmed to work on the following systems:

| System | Compatibility | Notes |
|--------|---------------|-------|
| Kali Linux | ✓ | Fully tested |
| BlackArch Linux | ✓ | Available as a package |
| Kali Nethunter | ✓ | Mobile platform |
| Termux | ✓ | Android terminal emulator |
| Ubuntu | ✓ | Standard installation |
| Windows | Limited | Use WSL2 or VM recommended |

Sources: [README.md:64-70]()

## Troubleshooting Installation Issues

If you encounter errors during installation, consider the following solutions:

1. **Permission errors**: Ensure you have sufficient permissions to install packages and create directories
2. **Python dependency errors**: Try installing the dependencies manually:
   ```bash
   pip3 install requests html2text
   ```
3. **Configuration directory issues**: Create the directory manually if needed:
   ```bash
   mkdir -p $HOME/.config/pwnedornot
   ```

Sources: [install.sh:4-5]()

## Updating pwnedOrNot

To update an existing installation to the latest version:

```bash
cd pwnedOrNot
git pull
```

Sources: [README.md:96-100]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document explains how to deploy pwnedOrNot using Docker containerization technology. Docker provides an isolated, consistent environment for running pwnedOrNot without installing dependencies directly on your host system. For native installation instructions, see [Native Installation](#2.1).

## Introduction to Docker Deployment

Docker deployment offers several advantages for pwnedOrNot users:

- Consistent execution environment regardless of host OS
- Isolation from host system dependencies
- Simplified setup process
- Easy portability across different systems

pwnedOrNot's Docker implementation uses Alpine Linux as a lightweight base image to minimize container size while providing all necessary functionality.

Sources: [README.md:88-94](), [Dockerfile:1-12]()

## Docker Container Architecture

The pwnedOrNot Docker container is structured as follows:

```mermaid
flowchart TD
    subgraph "Docker Container"
        AlpineLinux["Alpine Linux Base Image"] --> PythonEnv["Python3 Environment"]
        PythonEnv --> PwnedOrNot["pwnedOrNot Application"]
        PwnedOrNot --> ConfigDir["~/.config/pwnedornot/"]
        ConfigDir --> ConfigFile["config.json"]
    end
    
    subgraph "External Services" 
        PwnedOrNot -->|"HTTP API Requests"| HIBP["HaveIBeenPwned API"]
        PwnedOrNot -->|"Search Requests"| Dumps["Public Password Dumps"]
    end
    
    User["User Terminal"] -->|"docker run -it"| PwnedOrNot
```

The container includes:
- Alpine Linux as the base system
- Python 3 and necessary dependencies
- pwnedOrNot application code
- Configuration directory with API key configuration

Sources: [Dockerfile:1-12]()

## Prerequisites

Before deploying pwnedOrNot with Docker, ensure you have:

1. Docker installed on your system
2. Git to clone the repository (or download the source code)
3. A HaveIBeenPwned API key (can be purchased from [HaveIBeenPwned website](https://haveibeenpwned.com/API/v3))
4. Internet connection for building the container and accessing the API

Sources: [README.md:22-24](), [README.md:88-94]()

## Deployment Process

The Docker deployment process involves three main steps: cloning the repository, building the Docker image, and running the container.

```mermaid
sequenceDiagram
    participant User
    participant Local as Local System
    participant Docker as Docker Engine
    participant Container as pwnedOrNot Container
    
    User->>Local: git clone repository
    User->>Docker: docker build -t pon .
    
    Docker->>Docker: Pull Alpine Linux image
    Docker->>Docker: Install Python dependencies
    Docker->>Docker: Copy pwnedOrNot code
    Docker->>Docker: Run install.sh
    Docker->>User: Image built successfully
    
    User->>Docker: docker run -it pon
    Docker->>Container: Create and start container
    Container->>User: Interactive shell in container
```

### Step-by-step Deployment Instructions

1. **Clone the repository**:
   ```bash
   git clone https://github.com/thewhiteh4t/pwnedOrNot.git
   cd pwnedOrNot
   ```

2. **Build the Docker image**:
   ```bash
   docker build -t pon .
   ```
   This command builds a Docker image named "pon" using the Dockerfile in the current directory.

3. **Run the container**:
   ```bash
   docker run -it pon
   ```
   The `-it` flags provide an interactive terminal session with the container.

Sources: [README.md:88-94](), [Dockerfile:1-12]()

## Docker Image Build Process

The Docker image build process follows these steps as defined in the Dockerfile:

| Step | Dockerfile Command | Description |
|------|-------------------|-------------|
| 1 | `FROM alpine:latest` | Uses Alpine Linux as the base image |
| 2 | `RUN apk update` | Updates the package index |
| 3 | `RUN apk add python3 py3-pip python3-dev` | Installs Python and dependencies |
| 4 | `RUN rm -rf /var/cache/apk/*` | Cleans up cache to reduce image size |
| 5 | `WORKDIR /root` | Sets the working directory |
| 6 | `COPY . /root/pwnedornot/` | Copies all repository files to the container |
| 7 | `WORKDIR /root/pwnedornot/` | Changes working directory to the app folder |
| 8 | `RUN chmod +x install.sh` | Makes the install script executable |
| 9 | `RUN ./install.sh` | Runs the installation script |

The installation script (`install.sh`) creates the necessary configuration directory structure and installs required Python packages.

Sources: [Dockerfile:1-12]()

## API Key Configuration in Docker

When running pwnedOrNot in a Docker container, you still need to configure your API key. There are two approaches:

### Option 1: Configure after container startup

1. Start the container with:
   ```bash
   docker run -it pon
   ```

2. Once inside the container, edit the config.json file:
   ```bash
   nano ~/.config/pwnedornot/config.json
   ```

3. Add your API key to the file in the format:
   ```json
   {"apikey": "your_api_key_here"}
   ```

### Option 2: Using a custom Dockerfile (recommended for production)

You can create a custom Dockerfile that includes your API key:

```dockerfile
FROM thewhiteh4t/pwnedornot:latest
RUN mkdir -p ~/.config/pwnedornot/
RUN echo '{"apikey": "your_api_key_here"}' > ~/.config/pwnedornot/config.json
```

Then build and run this custom image:
```bash
docker build -t pon-with-key .
docker run -it pon-with-key
```

For more details on API key configuration, see [API Key Configuration](#2.3).

Sources: [README.md:22-24]()

## Using pwnedOrNot in Docker

Once your container is running, you can use pwnedOrNot with the same commands as in a native installation:

```bash
python3 pwnedornot.py -h  # Show help
python3 pwnedornot.py -e email@example.com  # Check a single email
python3 pwnedornot.py -f emails.txt  # Check multiple emails from a file
```

### Data Persistence

By default, data inside the Docker container is not persistent. If you need to preserve output files or input lists between container restarts, consider using Docker volumes:

```bash
docker run -it -v $(pwd)/data:/data pon
```

This mounts the `data` directory from your current location to `/data` inside the container, allowing files to persist.

Sources: [README.md:102-149]()

## Docker Container File Structure

The following diagram shows the key file structure within the Docker container:

```mermaid
graph TD
    Root["/root/pwnedornot/"] -->|"Main Script"| PwnedOrNot["pwnedornot.py"]
    Root -->|"Install Script"| Install["install.sh"]
    Root -->|"Requirements"| Requirements["requirements.txt"]
    
    Home["/root/"] -->|"Config Directory"| ConfigDir["~/.config/pwnedornot/"]
    ConfigDir -->|"API Configuration"| Config["config.json"]
```

Key files and their purposes:
- `/root/pwnedornot/pwnedornot.py`: The main application script
- `/root/pwnedornot/install.sh`: Installation script (already executed during build)
- `/root/.config/pwnedornot/config.json`: Stores your API key

Sources: [Dockerfile:7-12]()

## Troubleshooting Docker Deployment

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Container exits immediately | Interactive flag `-it` missing | Run with `docker run -it pon` |
| API errors | Missing or invalid API key | Configure API key in container |
| Network-related errors | Docker network configuration | Check Docker networking, ensure outbound internet access |
| Permission errors | File permission issues | Run commands with appropriate permissions inside container |
| "No such file or directory" errors | Incorrect paths | Ensure you're in the correct directory (/root/pwnedornot/) |

## Docker vs. Native Installation

| Feature | Docker Deployment | Native Installation |
|---------|-------------------|---------------------|
| Environment isolation | High (containerized) | Low (installed on host) |
| System requirements | Docker engine only | Python and all dependencies |
| Setup complexity | Simple, three commands | More steps, varies by platform |
| Performance | Slight overhead | Native performance |
| Updates | Requires rebuilding image | Simple git pull |
| Portability | High (works across platforms) | Varies by OS compatibility |

Sources: [README.md:72-94](), [Dockerfile:1-12]()

## Performance Considerations

The Alpine-based Docker container is designed to be lightweight but includes all necessary dependencies for pwnedOrNot to function properly. The container size is minimized by:

1. Using Alpine Linux as the base (much smaller than Ubuntu/Debian)
2. Cleaning package caches after installation
3. Including only necessary Python packages

For most uses, the Docker container performs equivalently to a native installation, with the added benefits of isolation and consistency.

Sources: [Dockerfile:1-7]()

---

# Page: API Key Configuration

# API Key Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json](config.json)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

This document explains how to configure and manage the API key required for pwnedOrNot to interact with the HaveIBeenPwned (HIBP) API. The API key is essential for authenticating requests to retrieve breach information about email addresses and domains.

For information about installation methods, see [Installation and Setup](#2), [Native Installation](#2.1), or [Docker Deployment](#2.2).

## Configuration File Overview

pwnedOrNot stores the API key in a JSON configuration file located in the user's home directory. This allows the tool to remember the API key between sessions without requiring the user to input it each time.

```mermaid
flowchart TD
    subgraph "Configuration Location"
        HomeDir["Home Directory (~/ or %USERPROFILE%)"] --> ConfigDir[".config/"]
        ConfigDir --> PwnedDir["pwnedornot/"]
        PwnedDir --> ConfigFile["config.json"]
    end
```

Sources: [pwnedornot.py:63]()

### Configuration File Structure

The `config.json` file is a simple JSON object with a single key-value pair:

```json
{
    "api_key": "your-api-key-here"
}
```

When first installed, the `api_key` value is empty and must be populated either manually or through the application's prompt.

Sources: [config.json:1-3]()

## Obtaining an API Key

To use pwnedOrNot effectively, you need a valid HaveIBeenPwned API key:

1. Visit the HaveIBeenPwned API key page: https://haveibeenpwned.com/API/Key
2. Follow the registration process to obtain your personal API key
3. Keep this key secure as it's tied to your account and has usage limits

```mermaid
sequenceDiagram
    participant User
    participant HIBP as "HaveIBeenPwned Website"
    participant PwnedOrNot
    
    User->>HIBP: Visit haveibeenpwned.com/API/Key
    HIBP->>User: Display registration form
    User->>HIBP: Complete registration & payment
    HIBP->>User: Provide API key
    User->>PwnedOrNot: Configure with API key
```

Sources: [pwnedornot.py:98-99]()

## API Key Configuration Process

pwnedOrNot handles API key configuration through two methods:

### Automatic Configuration During Runtime

When pwnedOrNot runs, it automatically checks for an API key in the configuration file:

1. The tool reads the `config.json` file from the predetermined path
2. If a valid key is found, it proceeds with the operation
3. If no key is found, it prompts the user to enter one
4. The entered key is saved to the configuration file for future use

```mermaid
flowchart TD
    StartApp["Start pwnedOrNot"] --> ReadConfig["Read API configuration"]
    ReadConfig --> CheckKey{"API key exists?"}
    CheckKey -->|"Yes"| UseKey["Use existing API key"]
    CheckKey -->|"No"| PromptUser["Prompt user for API key"]
    PromptUser --> SaveKey["Save API key to config.json"]
    SaveKey --> UseKey
    UseKey --> Proceed["Proceed with operation"]
```

Sources: [pwnedornot.py:88-107]()

### Manual Configuration

You can also manually edit the `config.json` file to add or update your API key:

1. Locate the configuration file in `~/.config/pwnedornot/config.json` (Linux/macOS) or `%USERPROFILE%\.config\pwnedornot\config.json` (Windows)
2. Open the file in any text editor
3. Update the value for the `api_key` field
4. Save the file

## How the API Key is Used

Once configured, the API key is included in all requests to the HaveIBeenPwned API as part of the request headers.

### Request Headers

The API key is added to the request headers under the `hibp-api-key` field, along with a User-Agent identifier:

```
User-Agent: pwnedOrNot
hibp-api-key: your-api-key-here
```

This authentication mechanism allows pwnedOrNot to access the HaveIBeenPwned API endpoints with proper authorization.

Sources: [pwnedornot.py:96]()

### Authentication and Request Flow

```mermaid
sequenceDiagram
    participant User
    participant PwnedOrNot
    participant Config as "config.json"
    participant HIBPAPI as "HaveIBeenPwned API"
    
    User->>PwnedOrNot: Execute command
    PwnedOrNot->>Config: "read_config()" loads API key
    Config-->>PwnedOrNot: Return API key
    PwnedOrNot->>PwnedOrNot: Set headers with API key
    
    alt Key is valid
        PwnedOrNot->>HIBPAPI: Send request with API key
        HIBPAPI-->>PwnedOrNot: Return breach data (200 OK)
        PwnedOrNot->>User: Display results
    else Key is invalid
        PwnedOrNot->>HIBPAPI: Send request with API key
        HIBPAPI-->>PwnedOrNot: Return unauthorized (401)
        PwnedOrNot->>User: Display error message
    else Rate limit exceeded
        PwnedOrNot->>HIBPAPI: Send request with API key
        HIBPAPI-->>PwnedOrNot: Return rate limit error (429)
        PwnedOrNot->>PwnedOrNot: Wait for rate limit period
        PwnedOrNot->>HIBPAPI: Retry request
    end
```

Sources: [pwnedornot.py:152-195](), [pwnedornot.py:65-73]()

## Error Handling

pwnedOrNot handles various API error conditions related to the API key:

| Status Code | Description | Tool Response |
|-------------|-------------|---------------|
| 200 | OK | Processes the breach data |
| 401 | Unauthorized | Indicates invalid API key |
| 403 | Forbidden | Indicates missing user agent |
| 429 | Too many requests | Waits and retries based on Retry-After header |

If an API key is invalid or unauthorized, you'll need to obtain a new valid key and update your configuration.

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:190-193]()

## API Key Security Considerations

The API key is stored in plaintext in the configuration file, so standard security practices should be followed:

1. Ensure the configuration directory has appropriate permissions
2. Do not share your configuration file or API key with others
3. If you suspect your key has been compromised, regenerate it on the HaveIBeenPwned website

Sources: [pwnedornot.py:91-96]()

---

# Page: Core Functionality

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



This document provides a technical overview of the core components and architecture that power the pwnedOrNot tool. It focuses on the main script's structure, execution flow, and key functions that enable the retrieval and processing of breach information from the Have I Been Pwned (HIBP) API. For information about the command-line interface specifically, see [Command Line Interface](#3.1). For details on API integration, see [HIBP API Integration](#3.2).

## Main Script Architecture

The pwnedOrNot tool is primarily implemented in a single Python script (`pwnedornot.py`) that serves as both the entry point and the core implementation. The script follows a procedural programming paradigm with distinct functions handling specific responsibilities.

### Component Overview

```mermaid
graph TD
    subgraph "Command Line Processing"
        CLI["ArgumentParser"]
        Options["CLI Options"]
        CLI --> Options
    end

    subgraph "Core Components"
        Main["main()"]
        Config["read_config()"]
        Banner["banner()"]
        Router["Route Selection"]
    end

    subgraph "Request Handlers"
        Check["check()"]
        FilteredCheck["filtered_check()"]
        DomainCheck["domain_check()"]
        DomainsList["domains_list()"]
        BreachInfo["breach_info()"]
    end

    subgraph "Data Processing"
        Dump["dump()"]
        OutputFile["File Output"]
    end

    Options --> Main
    Main --> Banner
    Main --> Config
    Main --> Router
    Router -->|"email"| Check
    Router -->|"email+domain"| FilteredCheck
    Router -->|"domain check"| DomainCheck
    Router -->|"list domains"| DomainsList
    Router -->|"breach info"| BreachInfo
    Check --> Dump
    FilteredCheck --> Dump
    Dump --> OutputFile

    style Main fill:#fff,stroke:#000,stroke-width:2px
    style Check fill:#fff,stroke:#000,stroke-width:2px
    style Dump fill:#fff,stroke:#000,stroke-width:2px
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:3-31]()

## Execution Flow

The script follows a straightforward execution flow starting from argument parsing to specific action execution.

```mermaid
flowchart TD
    Start["Script Start"] --> Banner["Display Banner"]
    Banner --> ReadConfig["Read API Key Configuration"]
    ReadConfig --> CheckFilePawned["Check if Output File Exists"]
    CheckFilePawned --> RouteSelection{"Command Selection"}
    
    RouteSelection -->|"--list"| DomainsList["List All Pwned Domains"]
    RouteSelection -->|"--check"| DomainCheck["Check Domain"]
    RouteSelection -->|"--breach"| BreachInfo["Get Breach Information"]
    RouteSelection -->|"--email & --domain"| FilteredCheck["Check Email with Domain Filter"]
    RouteSelection -->|"--email only"| Check["Check Single Email"]
    RouteSelection -->|"--file only"| FileProcess["Process Email File"]
    RouteSelection -->|"--file & --domain"| FilteredFileProcess["Process File with Domain Filter"]
    RouteSelection -->|"No Args"| Error["Show Error Message"]
    
    FileProcess --> FileLoop["For Each Email in File"]
    FilteredFileProcess --> FilteredFileLoop["For Each Email in File"]
    
    FileLoop --> Check
    FilteredFileLoop --> FilteredCheck
    
    DomainsList --> End["End Execution"]
    DomainCheck --> End
    BreachInfo --> End
    Check --> PWNStatus{"Is Pwned?"}
    FilteredCheck --> PWNStatus
    
    PWNStatus -->|"Yes"| ShowBreaches["Display Breach Information"]
    PWNStatus -->|"No"| SkipDumps{"Skip Dumps?"}
    
    ShowBreaches --> SkipDumps
    
    SkipDumps -->|"No"| FindDumps["Search Password Dumps"]
    SkipDumps -->|"Yes"| End
    
    FindDumps --> End
    Error --> End
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-405]()

## Core Functions

The script is composed of several key functions, each responsible for specific operations within the application workflow.

### Initialization and Configuration

Two functions handle the initialization process:

1. **banner()**: Displays the tool's ASCII art banner and version information
2. **read_config()**: Reads the API key from the configuration file and prompts for one if missing

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant Banner as "banner()"
    participant Config as "read_config()"
    participant ConfigFile as "~/.config/pwnedornot/config.json"
    
    Main->>Banner: Call to display banner
    Banner->>Main: Return after displaying banner
    
    Main->>Config: Call to read configuration
    Config->>ConfigFile: Read API key
    
    alt API Key exists
        ConfigFile->>Config: Return API key
        Config->>Main: Set global API key and user agent
    else API Key missing
        Config->>User: Prompt for API key
        User->>Config: Provide API key
        Config->>ConfigFile: Write new API key
        Config->>Main: Set global API key and user agent
    end
```

Sources: [pwnedornot.py:75-87](), [pwnedornot.py:88-107]()

### Email Breach Checking Functions

Two primary functions handle the checking of email addresses against the HIBP API:

1. **check()**: Checks if a single email has been breached
2. **filtered_check()**: Checks if an email has been breached with a domain filter

#### check() Function Flow

```mermaid
flowchart TD
    Start["check() Call"] --> ShowMessage["Display checking message"]
    ShowMessage --> APIRequest["Request HIBP API"]
    APIRequest --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"200 (Found)"| ShowPwned["Display 'pwned' message"]
    StatusCheck -->|"404 (Not Found)"| ShowNotPwned["Display 'not pwned' message"]
    StatusCheck -->|"429 (Rate Limit)"| HandleRateLimit["Get retry time from header"]
    StatusCheck -->|"Other Error"| ShowError["Display error message"]
    
    ShowPwned --> ParseResponse["Parse JSON response"]
    ParseResponse --> DisplayBreaches["Display breach details"]
    DisplayBreaches --> CheckNoDumps{"--nodumps flag?"}
    
    ShowNotPwned --> CheckNoDumps
    
    CheckNoDumps -->|"No"| CallDump["Call dump() function"]
    CheckNoDumps -->|"Yes"| End["End Function"]
    
    HandleRateLimit --> Sleep["Sleep for retry time"]
    Sleep --> RecursiveCall["Call check() again"]
    
    CallDump --> End
    ShowError --> End
```

Sources: [pwnedornot.py:152-196]()

#### dump() Function Flow

The `dump()` function searches for password dumps associated with a breached email:

```mermaid
flowchart TD
    Start["dump() Call"] --> Message["Display looking for dumps message"]
    Message --> APIRequest["Request pastes from HIBP API"]
    APIRequest --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"429 (Rate Limit)"| HandleRateLimit["Get retry time from header"]
    StatusCheck -->|"Not 200"| NoDumps["Display 'No Dumps Found'"]
    StatusCheck -->|"200 (Found)"| ProcessDumps["Process dump data"]
    
    HandleRateLimit --> Sleep["Sleep for retry time"]
    Sleep --> RecursiveCall["Call dump() again"]
    
    ProcessDumps --> InitList["Initialize dumps list"]
    InitList --> LoopItems["Loop through paste items"]
    
    LoopItems --> CheckSource{"Source Type?"}
    
    CheckSource -->|"Pastebin"| FormatURL["Format Pastebin URL"]
    CheckSource -->|"AdHocUrl"| UseURL["Use direct URL"]
    
    FormatURL --> TryAccess["Try to access paste"]
    UseURL --> TryAccess
    
    TryAccess --> CheckAccess{"Accessible?"}
    CheckAccess -->|"Yes"| AddToDumps["Add to dumps list"]
    CheckAccess -->|"No"| ContinueLoop["Continue to next item"]
    
    AddToDumps --> UpdateCount["Update dumps count"]
    UpdateCount --> ContinueLoop
    
    ContinueLoop --> LoopComplete{"Loop Complete?"}
    LoopComplete -->|"No"| LoopItems
    LoopComplete -->|"Yes"| CheckDumpsFound{"Dumps Found?"}
    
    CheckDumpsFound -->|"Yes"| DisplayPasswords["Display passwords section"]
    CheckDumpsFound -->|"No"| End["End Function"]
    
    DisplayPasswords --> ProcessDumpsList["Process each dump URL"]
    ProcessDumpsList --> SearchPattern["Search for email pattern"]
    SearchPattern --> DisplayMatches["Display matching passwords"]
    DisplayMatches --> End
```

Sources: [pwnedornot.py:240-306]()

### Domain-Related Functions

Three functions handle domain-related operations:

1. **domain_check()**: Checks if a specific domain has been breached
2. **domains_list()**: Lists all known breached domains
3. **breach_info()**: Gets detailed information about a specific breach

```mermaid
sequenceDiagram
    participant User
    participant Main as "main()"
    participant DomainCheck as "domain_check()"
    participant DomainsList as "domains_list()"
    participant BreachInfo as "breach_info()"
    participant HIBPAPI as "HIBP API"
    
    alt domain_check
        Main->>DomainCheck: Call with domain name
        DomainCheck->>HIBPAPI: Request domain breaches
        HIBPAPI->>DomainCheck: Return breach data
        DomainCheck->>Main: Display formatted results
    else domains_list
        Main->>DomainsList: Call for all domains
        DomainsList->>HIBPAPI: Request all breaches
        HIBPAPI->>DomainsList: Return all breach data
        DomainsList->>Main: Extract and display domains
    else breach_info
        Main->>BreachInfo: Call with breach name
        BreachInfo->>HIBPAPI: Request specific breach
        HIBPAPI->>BreachInfo: Return breach details
        BreachInfo->>Main: Display formatted info
    end
```

Sources: [pwnedornot.py:307-405]()

## API Response Handling

pwnedOrNot uses a structured approach to handle different API response status codes:

| Status Code | Description | Tool Behavior |
|-------------|-------------|--------------|
| 200 | OK | Processes result data for display |
| 400 | Bad request | Shows error message |
| 401 | Unauthorized | Shows API key error |
| 403 | Forbidden | Shows user agent error |
| 404 | Not pwned | Shows "not pwned" message |
| 429 | Rate limit | Waits and retries based on header |
| 503 | Service unavailable | Shows error message |

```mermaid
flowchart TD
    Start["API Response"] --> StatusCheck{"Status Code"}
    
    StatusCheck -->|"200"| Success["Process success response"]
    StatusCheck -->|"404"| NotFound["Process 'not pwned' response"]
    StatusCheck -->|"429"| RateLimit["Handle rate limiting"]
    StatusCheck -->|"Other"| Error["Display error message"]
    
    RateLimit --> ExtractHeader["Extract 'Retry-After' header"]
    ExtractHeader --> Sleep["Sleep for specified duration"]
    Sleep --> RetryRequest["Retry the request"]
    
    Success --> End["Continue execution"]
    NotFound --> End
    Error --> End
    RetryRequest --> Start
```

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:152-196](), [pwnedornot.py:197-239]()

## Configuration Management

The tool manages its configuration through a JSON file stored in the user's home directory.

```mermaid
flowchart LR
    subgraph "Configuration System"
        ConfigFile["~/.config/pwnedornot/config.json"]
        ReadConfig["read_config()"]
        UserInput["User Input"]
        GlobalVars["Global Variables:
        - key
        - useragent"]
    end
    
    ConfigFile -->|"Read"| ReadConfig
    ReadConfig -->|"Missing Key"| UserInput
    UserInput -->|"New Key"| ConfigFile
    ReadConfig -->|"Set"| GlobalVars
    GlobalVars -->|"Used by"| APIRequests["All API Request Functions"]
```

Sources: [pwnedornot.py:88-107](), [pwnedornot.py:38-63]()

## Error Handling and Rate Limiting

The script incorporates robust error handling, particularly for API rate limiting:

```mermaid
flowchart TD
    Request["API Request"] --> Response{"Response Type"}
    
    Response -->|"Rate Limit (429)"| ExtractRetry["Extract 'Retry-After' value"]
    Response -->|"Other Error"| HandleError["Display appropriate error"]
    Response -->|"Success"| ProcessResponse["Process response data"]
    
    ExtractRetry --> Sleep["Sleep for specified duration"]
    Sleep --> RetryRequest["Retry original request"]
    
    HandleError --> End["End or continue based on context"]
    ProcessResponse --> End
    RetryRequest --> Request
```

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:240-306]()

## Integration Points

The core script integrates with several external systems and components:

1. **HaveIBeenPwned API**: Primary data source for breach information
2. **Pastebin**: Source for potential password dumps
3. **AdHocURLs**: Additional sources for password dumps
4. **Configuration System**: For storing and retrieving the API key
5. **File System**: For input and output file handling

```mermaid
graph TD
    subgraph "pwnedOrNot Core"
        Main["main()"]
        Check["check()"]
        FilteredCheck["filtered_check()"]
        Dump["dump()"]
        DomainCheck["domain_check()"]
        DomainsList["domains_list()"]
        BreachInfo["breach_info()"]
    end
    
    subgraph "External Services"
        HIBPAPI["HaveIBeenPwned API"]
        Pastebin["Pastebin.com"]
        AdHocURLs["AdHoc URLs"]
    end
    
    subgraph "Local System"
        Config["Configuration File"]
        InputFile["Input File"]
        OutputFile["Output File"]
    end
    
    Main --> Check
    Main --> FilteredCheck
    Main --> DomainCheck
    Main --> DomainsList
    Main --> BreachInfo
    
    Check --> HIBPAPI
    FilteredCheck --> HIBPAPI
    DomainCheck --> HIBPAPI
    DomainsList --> HIBPAPI
    BreachInfo --> HIBPAPI
    
    Check --> Dump
    FilteredCheck --> Dump
    
    Dump --> Pastebin
    Dump --> AdHocURLs
    
    Main --> Config
    Main --> InputFile
    Main --> OutputFile
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-306]()

## Summary

The core functionality of pwnedOrNot centers around its ability to query the HaveIBeenPwned API and process the responses to provide users with comprehensive information about data breaches affecting their email addresses or domains. The script employs a modular design with dedicated functions for different operations, robust error handling, and configurable options to customize the search process.

Sources: [pwnedornot.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



This document details the command line interface (CLI) for pwnedOrNot, an OSINT tool that checks for compromised email accounts. The CLI allows users to interact with the tool through various command-line arguments to perform different operations such as checking individual emails, processing multiple emails from a file, filtering results by domain, and more.

For information about the HIBP API integration used by this CLI, see [HIBP API Integration](#3.2).

## Command Line Arguments

pwnedOrNot's CLI is built using Python's `argparse` library and provides various options for interacting with the tool. The following table lists all available command line arguments:

| Argument | Long Form | Description | Required |
|----------|-----------|-------------|----------|
| `-e` | `--email` | Email address to test | No |
| `-f` | `--file` | File with multiple email addresses | No |
| `-fp` | `--filepawned` | Output file for pwned email addresses | No |
| `-d` | `--domain` | Filter results by domain name | No |
| `-b` | `--breach` | Get information about a specific breach | No |
| `-n` | `--nodumps` | Skip password dump checking | No |
| `-l` | `--list` | Get list of all pwned domains | No |
| `-c` | `--check` | Check if a domain is pwned | No |

Sources: [pwnedornot.py:5-21](), [README.md:106-116]()

## CLI Architecture

### Command Line Argument Flow

```mermaid
flowchart TD
    start["CLI Entry Point"] --> parse["Parse Arguments"]
    parse --> check_args["Check Arguments"]
    
    check_args --> |"--list"| list_domains["domains_list()"]
    check_args --> |"--check DOMAIN"| domain_check["domain_check()"]
    check_args --> |"--breach BREACH"| breach_info["breach_info()"]
    
    check_args --> |"--email + --domain"| filtered_check["filtered_check()"]
    check_args --> |"--email only"| check["check()"]
    
    check_args --> |"--file + --domain"| file_domain["Process each email with filtered_check()"]
    check_args --> |"--file only"| file_only["Process each email with check()"]
    
    list_domains --> results["Display Results"]
    domain_check --> results
    breach_info --> results
    filtered_check --> |"if not --nodumps"| dump["dump()"]
    check --> |"if not --nodumps"| dump
    file_domain --> results
    file_only --> results
    dump --> results
```

Sources: [pwnedornot.py:109-150]()

### Function Mapping

```mermaid
classDiagram
    class "ArgumentParser" {
        parse_args()
    }
    
    class "main()" {
        process arguments
        call appropriate functions
    }
    
    class "check()" {
        check email breach status
        display breach information
        call dump() if needed
    }
    
    class "filtered_check()" {
        check email breach for domain
        display filtered breach info
        call dump() if needed
    }
    
    class "dump()" {
        search for password dumps
        display found passwords
    }
    
    class "breach_info()" {
        get specific breach details
        display breach information
    }
    
    class "domains_list()" {
        fetch all breached domains
        display domain list
    }
    
    class "domain_check()" {
        check if domain is breached
        display domain breach info
    }
    
    "ArgumentParser" -- "main()"
    "main()" -- "check()"
    "main()" -- "filtered_check()"
    "main()" -- "breach_info()"
    "main()" -- "domains_list()"
    "main()" -- "domain_check()"
    "check()" -- "dump()"
    "filtered_check()" -- "dump()"
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-195](), [pwnedornot.py:197-238](), [pwnedornot.py:240-306](), [pwnedornot.py:307-344](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## Basic Usage

### Single Email Check

To check a single email address for breaches:

```bash
python3 pwnedornot.py -e example@domain.com
```

This invokes the `check()` function which:
1. Queries the HIBP API for the provided email
2. Displays breach information if the email is found in any breaches
3. Automatically searches for password dumps related to the email

Sources: [pwnedornot.py:152-195](), [README.md:120-123]()

### Multiple Email Check

To check multiple email addresses from a file:

```bash
python3 pwnedornot.py -f emails.txt
```

This reads each line from the file as an email address and processes each one using the `check()` function with a delay between requests to respect API rate limits.

Sources: [pwnedornot.py:129-137](), [README.md:125-128]()

### Domain Filtering

To filter breach results by a specific domain:

```bash
python3 pwnedornot.py -e example@domain.com -d adobe.com
```

This invokes the `filtered_check()` function which only displays breaches associated with the specified domain.

Sources: [pwnedornot.py:197-238](), [README.md:130-133]()

### Skip Password Dumps

To only check breach information and skip searching for password dumps:

```bash
python3 pwnedornot.py -e example@domain.com -n
```

This adds the `nodumps` flag which prevents the tool from calling the `dump()` function.

Sources: [pwnedornot.py:180-181](), [README.md:135-138]()

### Domain Related Operations

To get a list of all breached domains:

```bash
python3 pwnedornot.py -l
```

To check if a specific domain has been breached:

```bash
python3 pwnedornot.py -c domain.com
```

Sources: [pwnedornot.py:346-368](), [pwnedornot.py:370-405](), [README.md:140-148]()

## Execution Workflow

### Decision Tree

```mermaid
flowchart TD
    start["pwnedornot.py"] --> main["main()"]
    main --> banner["banner()"]
    main --> read_config["read_config()"]
    
    read_config --> decision["Check CLI arguments"]
    
    decision --> |"list_domain is True"| domains_list["domains_list()"]
    decision --> |"check_domain is set"| domain_check["domain_check()"]
    decision --> |"breach_name is set"| breach_info["breach_info()"]
    decision --> |"addr and domain are set"| filtered_check["filtered_check()"]
    decision --> |"addr is set, domain is None"| check["check()"]
    decision --> |"file is set, domain is None"| process_file["Process each email with check()"]
    decision --> |"file and domain are set"| process_file_domain["Process each email with filtered_check()"]
    
    check --> |"if nodumps != True"| dump["dump()"]
    filtered_check --> |"if nodumps is not True"| dump
    
    domains_list --> quit["quit()"]
    domain_check --> quit
    breach_info --> quit
    dump --> quit
    process_file --> quit
    process_file_domain --> quit
```

Sources: [pwnedornot.py:109-150]()

## Output Structure and Format

When using pwnedOrNot, the output structure varies depending on the operation but follows a consistent color-coded format. For each email check, the output includes:

1. Check status (pwned or not pwned)
2. If pwned:
   - Total number of breaches
   - For each breach:
     - Breach name/title
     - Domain
     - Breach date
     - Breached information types
     - Fabrication status
     - Verification status
     - Retirement status
     - Spam list status
3. Password dump information (if available and not skipped)

For domain checks, the output includes similar breach information but specifically for the queried domain.

Sources: [pwnedornot.py:152-195](), [pwnedornot.py:370-405]()

## API Rate Limiting Handling

pwnedOrNot includes built-in handling for the HIBP API rate limits. When a rate limit is encountered (status code 429), the tool:

1. Extracts the retry delay from the response headers
2. Displays a message indicating the wait time
3. Pauses for the specified duration
4. Automatically retries the request

This process is implemented in each function that interacts with the API, ensuring consistent rate limit handling throughout the tool.

Sources: [pwnedornot.py:189-193](), [pwnedornot.py:232-236](), [pwnedornot.py:336-340](), [pwnedornot.py:250-254]()

## Error Handling

The CLI handles various error scenarios:

1. Invalid arguments - Displays a help message
2. API errors - Shows the status code and description
3. Connection issues - Gracefully handles connection failures
4. Keyboard interrupt - Allows users to safely exit the program

Each error case is handled with appropriate user feedback to ensure a smooth experience.

Sources: [pwnedornot.py:148-150](), [pwnedornot.py:194-195](), [pwnedornot.py:417-419]()

## Example Use Cases

### Security Audit Workflow

```mermaid
flowchart LR
    A["Prepare email list\n(company domain)"] --> B["Run batch check\npython3 pwnedornot.py -f emails.txt"]
    B --> C["Save pwned emails\npython3 pwnedornot.py -f emails.txt -fp pwned.txt"]
    C --> D["Filter by specific breach\npython3 pwnedornot.py -f pwned.txt -d critical-service.com"]
    D --> E["Check for exposed passwords\n(without --nodumps flag)"]
```

Sources: [README.md:125-148]()

### Domain Breach Assessment

```mermaid
flowchart LR
    A["Check if domain is pwned\npython3 pwnedornot.py -c domain.com"] --> B["List all breaches\npython3 pwnedornot.py -l"]
    B --> C["Get specific breach details\npython3 pwnedornot.py -b breach_name"]
    C --> D["Check key email accounts\npython3 pwnedornot.py -f critical_emails.txt"]
```

Sources: [README.md:140-148](), [pwnedornot.py:370-405](), [pwnedornot.py:307-344]()

## Integration with Other Components

The CLI interacts with other major components of the pwnedOrNot system:

1. **Configuration Management**: Reads API keys from the config file
2. **HIBP API Integration**: Sends requests to various HIBP API endpoints
3. **Password Dump Processing**: Searches and processes password dumps when needed

The CLI serves as the primary interface between the user and these underlying components, orchestrating the workflow based on user input.

Sources: [pwnedornot.py:88-107](), [pwnedornot.py:152-195](), [pwnedornot.py:240-306]()

---

# Page: HIBP API Integration

# HIBP API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



## Overview

This document details how pwnedOrNot integrates with the Have I Been Pwned (HIBP) API v3. The integration enables the tool to check if email addresses or domains have been compromised in data breaches, retrieve breach information, and search for password dumps associated with compromised accounts.

For information about command-line options and usage, see [Command Line Interface](#3.1). For details on password dump processing, see [Password Dump Processing](#3.3).

## API Key Authorization

The HIBP API v3 requires an API key for authentication. pwnedOrNot manages this key through a configuration process.

```mermaid
flowchart TD
    A["Start API Key Process"] --> B{"Read config.json"}
    B -->|"Key exists"| C["Use existing key"]
    B -->|"Key not found"| D["Prompt for API key"]
    D --> E["Save key to config.json"]
    E --> C
    C --> F["Create User-Agent header with key"]
    F --> G["End Process"]
```

**API Key Configuration Flow**

Sources: [pwnedornot.py:88-107]()

The API key is stored in `~/.config/pwnedornot/config.json` and is loaded by the `read_config()` function. If no key is found, the user is prompted to enter one, which is then saved to the configuration file.

```
useragent = {'User-Agent': 'pwnedOrNot', 'hibp-api-key': key}
```

This `useragent` header is included in all API requests to authenticate with the HIBP service.

Sources: [pwnedornot.py:88-107]()

## API Endpoints and Functions

pwnedOrNot interacts with six primary HIBP API endpoints, each corresponding to a specific function in the code.

```mermaid
flowchart LR
    Client["pwnedOrNot Client"]
    
    subgraph "Email-Based Endpoints"
        EP1["breachedaccount/{email}"]
        EP2["breachedaccount/{email}?domain={domain}"]
        EP3["pasteaccount/{email}"]
    end
    
    subgraph "Domain-Based Endpoints"
        EP4["breach/{breach_name}"]
        EP5["breaches"]
        EP6["breaches?domain={domain}"]
    end
    
    Client --> EP1
    Client --> EP2
    Client --> EP3
    Client --> EP4
    Client --> EP5
    Client --> EP6
    
    EP1 --> F1["check()"]
    EP2 --> F2["filtered_check()"]
    EP3 --> F3["dump()"]
    EP4 --> F4["breach_info()"]
    EP5 --> F5["domains_list()"]
    EP6 --> F6["domain_check()"]
```

**HIBP API Endpoints and Corresponding Functions**

Sources: [pwnedornot.py:152-405]()

The following table details each endpoint and its corresponding function:

| API Endpoint | Function | Purpose | Code Reference |
|--------------|----------|---------|----------------|
| `/api/v3/breachedaccount/{email}` | `check()` | Check if an email has been breached | [pwnedornot.py:152-196]() |
| `/api/v3/breachedaccount/{email}?domain={domain}` | `filtered_check()` | Check if an email has been breached in a specific domain | [pwnedornot.py:197-238]() |
| `/api/v3/pasteaccount/{email}` | `dump()` | Look for password dumps associated with an email | [pwnedornot.py:240-306]() |
| `/api/v3/breach/{breach_name}` | `breach_info()` | Get detailed information about a specific breach | [pwnedornot.py:307-344]() |
| `/api/v3/breaches` | `domains_list()` | Get a list of all breached domains | [pwnedornot.py:346-368]() |
| `/api/v3/breaches?domain={domain}` | `domain_check()` | Check if a specific domain has been breached | [pwnedornot.py:370-405]() |

Sources: [pwnedornot.py:152-405]()

## Request-Response Flow

The tool follows a consistent pattern for API requests and response handling.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tool as "pwnedOrNot"
    participant API as "HIBP API"
    
    User->>Tool: Provide email/domain
    Tool->>Tool: Load API key
    Tool->>API: Make API request with headers
    
    alt Status 200 (OK)
        API->>Tool: Return breach data
        Tool->>Tool: Parse JSON response
        Tool->>User: Display formatted results
    else Status 404 (Not Found)
        API->>Tool: Return not pwned
        Tool->>User: Display "not pwned" message
    else Status 429 (Rate Limit)
        API->>Tool: Return retry-after header
        Tool->>Tool: Sleep for specified time
        Tool->>API: Retry request
    else Other Status Codes
        API->>Tool: Return error
        Tool->>User: Display error message
    end
```

**API Request-Response Flow**

Sources: [pwnedornot.py:152-405]()

### Response Handling

The tool handles various HTTP status codes returned by the API:

```python
response_codes = {
    200: "OK",
    400: "Bad request — the account does not comply with an acceptable format (i.e. it's an empty string)",
    401: "Unauthorised — either no API key was provided or it wasn't valid",
    403: "Forbidden — no user agent has been specified in the request",
    404: "Not Pwned",
    429: "Too many requests — the rate limit has been exceeded",
    503: "Service unavailable — usually returned by Cloudflare if the underlying service is not available",
}
```

Each response code is handled appropriately:

- **200 (OK)**: The response contains breach information, which is parsed and displayed
- **404 (Not Found)**: The email or domain has not been pwned
- **429 (Too Many Requests)**: The rate limit has been exceeded, and the tool waits for the specified time before retrying
- **Other codes**: An error message is displayed

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:161-195]()

## Rate Limiting Mechanism

HIBP API implements rate limiting to prevent abuse. pwnedOrNot handles this by respecting the `Retry-After` header in the API response.

```mermaid
flowchart TD
    A["Make API Request"] --> B{"Check Status Code"}
    B -->|"Status 200"| C["Process Response"]
    B -->|"Status 404"| D["Not Pwned"]
    B -->|"Status 429"| E["Rate Limited"]
    
    E --> F["Extract Retry-After value"]
    F --> G["Sleep for specified time"]
    G --> A
    
    C --> Z["End"]
    D --> Z
```

**Rate Limiting Handling Flow**

Sources: [pwnedornot.py:189-193](), [pwnedornot.py:232-236](), [pwnedornot.py:250-254](), [pwnedornot.py:336-340]()

When a 429 status code is received, the tool extracts the `Retry-After` value from the response headers, waits for the specified time, and then retries the request:

```python
retry_sleep = float(rqst.headers['Retry-After'])
print(f' {Y}[ retry in {retry_sleep}s]{W}')
sleep(retry_sleep)
check()  # Retry the request
```

Sources: [pwnedornot.py:189-193]()

## Deep Dive: Email Breach Check

The `check()` function demonstrates the standard workflow for checking if an email has been compromised.

```mermaid
flowchart TD
    A["check() Function"] --> B["Make API Request to
    /api/v3/breachedaccount/{email}"]
    B --> C{"Status Code?"}
    
    C -->|"200"| D["Parse JSON Response"]
    D --> E["Display Breach Information"]
    E --> F{"Skip Dumps?"}
    F -->|"No"| G["Call dump() Function"]
    F -->|"Yes"| H["End"]
    G --> H
    
    C -->|"404"| I["Display Not Pwned"]
    I --> J{"Skip Dumps?"}
    J -->|"No"| G
    J -->|"Yes"| H
    
    C -->|"429"| K["Get Retry-After Time"]
    K --> L["Sleep"]
    L --> A
    
    C -->|"Other"| M["Display Error"]
    M --> H
```

**Email Breach Check Process**

Sources: [pwnedornot.py:152-196]()

The function:
1. Makes a request to the `/api/v3/breachedaccount/{email}` endpoint
2. Handles the response based on the status code
3. For a 200 response, it:
   - Parses the JSON response
   - Displays breach information
   - Optionally calls the `dump()` function to search for password dumps
4. For a 404 response, it displays "not pwned"
5. For a 429 response, it retries after waiting for the specified time

## Deep Dive: Password Dump Search

The `dump()` function searches for password dumps associated with a compromised email.

```mermaid
flowchart TD
    A["dump() Function"] --> B["Make API Request to
    /api/v3/pasteaccount/{email}"]
    B --> C{"Status Code?"}
    
    C -->|"200"| D["Parse JSON Response"]
    D --> E["Extract Dump URLs"]
    E --> F{"Source Type?"}
    
    F -->|"Pastebin"| G["Construct Pastebin URL"]
    F -->|"AdHocUrl"| H["Use Direct URL"]
    
    G --> I["Request Dump Content"]
    H --> I
    I --> J["Search for Email & Password"]
    J --> K{"Password Found?"}
    
    K -->|"Yes"| L["Display Password"]
    K -->|"No"| M["Continue to Next Dump"]
    
    L --> N["End"]
    M --> N
    
    C -->|"429"| O["Get Retry-After Time"]
    O --> P["Sleep"]
    P --> A
    
    C -->|"Other"| Q["Display No Dumps Found"]
    Q --> N
```

**Password Dump Search Process**

Sources: [pwnedornot.py:240-306]()

The function:
1. Makes a request to the `/api/v3/pasteaccount/{email}` endpoint
2. For a 200 response, it:
   - Iterates through the pastes
   - For Pastebin sources, constructs a URL to the raw paste
   - For AdHocUrl sources, uses the direct URL
   - Requests the dump content
   - Searches for the email and associated password
   - Displays any found passwords
3. For a 429 response, it retries after waiting
4. For other responses, it displays "No Dumps Found"

## Domain-Specific Operations

pwnedOrNot provides three main domain-related operations:

1. **Filtered Email Check**: Checks if an email has been breached in a specific domain using `filtered_check()`
2. **Domain Check**: Checks if a domain has been breached using `domain_check()`
3. **Listing All Domains**: Lists all breached domains using `domains_list()`

```mermaid
flowchart LR
    A["Domain Operations"]
    
    A --> B["filtered_check()
    /api/v3/breachedaccount/{email}?domain={domain}"]
    
    A --> C["domain_check()
    /api/v3/breaches?domain={domain}"]
    
    A --> D["domains_list()
    /api/v3/breaches"]
    
    B --> E["Check email breaches
    in specific domain"]
    
    C --> F["Check if domain
    has been breached"]
    
    D --> G["List all
    breached domains"]
```

**Domain-Related Operations**

Sources: [pwnedornot.py:197-238](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## Error Handling

pwnedOrNot implements comprehensive error handling for API interactions:

1. **HTTP Status Codes**: Checks and handles various status codes returned by the API
2. **Response Timeout**: Sets a 10-second timeout for all API requests to prevent hanging
3. **Connection Errors**: Catches and handles connection exceptions
4. **Rate Limiting**: Respects API rate limits using the `Retry-After` header
5. **Keyboard Interrupts**: Gracefully handles user interruptions

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:411-419]()

## Full API Integration Process

```mermaid
flowchart TD
    A["Start pwnedOrNot"] --> B["Load API Key"]
    B --> C["Parse Command-Line Arguments"]
    
    C --> D{"Operation Type?"}
    
    D -->|"Email"| E["check()"]
    D -->|"Email + Domain"| F["filtered_check()"]
    D -->|"Breach Name"| G["breach_info()"]
    D -->|"Domain Check"| H["domain_check()"]
    D -->|"List Domains"| I["domains_list()"]
    D -->|"File of Emails"| J["Process each email"]
    
    J --> K{"Domain specified?"}
    K -->|"Yes"| L["filtered_check() for each"]
    K -->|"No"| M["check() for each"]
    
    E --> N{"Pwned?"}
    F --> N
    N -->|"Yes"| O["Display breach info"]
    N -->|"No"| P["Display not pwned"]
    
    O --> Q{"Skip dumps?"}
    P --> Q
    Q -->|"No"| R["dump()"]
    Q -->|"Yes"| S["End"]
    
    R --> S
    G --> S
    H --> S
    I --> S
    L --> S
    M --> S
```

**Complete API Integration Process**

Sources: [pwnedornot.py:109-150]()

## Summary

The HIBP API integration in pwnedOrNot provides a comprehensive set of functions to check for breached accounts, retrieve breach information, and search for compromised passwords. The integration handles authentication, rate limiting, and error conditions to provide a robust experience for users checking their online security.

Key integration points include:
- API key authentication through the request headers
- Six distinct API endpoints for different types of queries
- Sophisticated rate limit handling
- Comprehensive error checking and response parsing
- Optional password dump searching for compromised accounts

For information about rate limiting and more detailed error handling, see [Rate Limiting and Error Handling](#3.4).

---

# Page: Password Dump Processing

# Password Dump Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

This document describes how the pwnedOrNot tool searches for and processes password dumps for compromised email accounts. It covers the interaction with the Have I Been Pwned API's paste account endpoint, the processing of different dump sources (Pastebin and AdHocUrl), and the password extraction techniques used by the tool. For information about general breach checking, see [HIBP API Integration](#3.2).

## Overview of Password Dump Processing

Password dumps are collections of leaked credentials (typically email and password combinations) that have been made publicly available through various breaches. pwnedOrNot attempts to find passwords associated with compromised email addresses by searching through these public dumps.

The password dump processing feature is an optional component that can be skipped using the `--nodumps` flag if users only want breach information without searching for passwords.

Sources: [pwnedornot.py:16-17](), [pwnedornot.py:240-306]()

## Password Dump Search Process

### Password Dump Processing Workflow

```mermaid
flowchart TD
    A["Start dump()"] --> B["Check for password dumps using HIBP API"]
    B --> C{"Status code?"}
    C -->|"429 (Rate limited)"| D["Wait for retry period"]
    D --> B
    C -->|"!= 200 (Not found)"| E["Print 'No Dumps Found'"]
    C -->|"200 (Found)"| F["Print 'Dumps Found'"]
    F --> G["Process each dump source"]
    G --> H{"Source type?"}
    H -->|"Pastebin"| I["Build Pastebin URL"]
    H -->|"AdHocUrl"| J["Use provided URL"]
    I --> K["Request dump content"]
    J --> K
    K --> L{"Status code == 200?"}
    L -->|"Yes"| M["Add to dumplist"]
    L -->|"No"| N["Skip dump"]
    
    M --> O{"All dumps processed?"}
    N --> O
    O -->|"No"| G
    O -->|"Yes"| P{"dumplist empty?"}
    P -->|"Yes"| Q["End process"]
    P -->|"No"| R["Extract passwords from dumps"]
    R --> S["Display found passwords"]
    S --> Q
```

Sources: [pwnedornot.py:240-306]()

### API Interaction for Password Dumps

When the user doesn't skip password dumps (using the `--nodumps` flag), the tool queries the HIBP API's paste account endpoint to find services where the email address appears in data breaches that published the data publicly.

```mermaid
sequenceDiagram
    participant "pwnedOrNot" as pon
    participant "HIBP API" as api
    participant "Dump Source" as dump
    
    pon->>api: GET /api/v3/pasteaccount/{email}
    Note over pon,api: Uses API key in 'hibp-api-key' header
    
    alt Rate Limited
        api->>pon: 429 Too Many Requests + Retry-After header
        pon->>pon: Wait for specified time
        pon->>api: Retry request
    else No Dumps Found
        api->>pon: Status code != 200
        pon->>pon: Print "No Dumps Found"
    else Dumps Found
        api->>pon: 200 OK with dump metadata
        pon->>pon: Process each dump
        
        loop For each dump
            alt Source is Pastebin
                pon->>dump: GET https://www.pastebin.com/raw/{Id}
            else Source is AdHocUrl
                pon->>dump: GET {Id} (direct URL)
            end
            
            alt Source accessible
                dump->>pon: 200 OK with dump content
                pon->>pon: Search for email:password pattern
                pon->>pon: Display found passwords
            else Source not accessible
                dump->>pon: Error or non-200 status
                pon->>pon: Skip dump
            end
        end
    end
```

Sources: [pwnedornot.py:240-256]()

## Dump Sources and Processing

pwnedOrNot supports retrieving password dumps from two sources:

| Source Type | Description | URL Construction | 
|-------------|-------------|------------------|
| Pastebin | Public pastes on Pastebin.com | `https://www.pastebin.com/raw/{Id}` |
| AdHocUrl | Direct URLs to password dumps | Uses the Id field directly as URL |

The tool attempts to access each source and adds successful connections to a list for password extraction.

Sources: [pwnedornot.py:262-287]()

## Password Extraction Techniques

Once the tool has access to dump content, it employs pattern matching to find passwords associated with the target email address.

```mermaid
flowchart TD
    A["Start password extraction"] --> B["For each dump in dumplist"]
    B --> C["Request dump content"]
    C --> D{"Connection successful?"}
    D -->|"No"| E["Skip dump"]
    D -->|"Yes"| F["Try first pattern match"]
    F --> G{"Match found?"}
    G -->|"Yes"| H["Display password"]
    G -->|"No"| I["Try second pattern match"]
    I --> J{"Match found?"}
    J -->|"Yes"| K["Display line containing email"]
    J -->|"No"| L["Continue to next dump"]
    
    H --> M{"More dumps?"}
    K --> M
    L --> M
    E --> M
    
    M -->|"Yes"| B
    M -->|"No"| N["End password extraction"]
```

The tool uses two pattern matching techniques:

1. **Exact pattern matching**: Searches for the pattern `{email}:{password}` using regex
2. **Line-based matching**: If exact pattern fails, searches for any line containing the email address

Sources: [pwnedornot.py:289-305]()

## Pattern Matching Implementation

The code uses Python's `re.search()` function to perform pattern matching on dump contents:

1. First attempt: `{}:(\w+)`.format(addr)` - Looks for email:password format and captures the password
2. Second attempt: `(.*{}.*)`.format(addr)` - Captures any line containing the email address

These patterns are applied to each line of the dump content, and any matches are displayed to the user.

Sources: [pwnedornot.py:296-303]()

## Integration with Main Workflow

Password dump processing is integrated into the main workflow but can be disabled:

```mermaid
flowchart TD
    A["check() or filtered_check()"] --> B{"nodumps == True?"}
    B -->|"Yes"| C["Skip password dumps"]
    B -->|"No"| D["Call dump() function"]
    D --> E["Process dumps as described above"]
    C --> F["Continue with next email"]
    E --> F
```

The `dump()` function is called from both `check()` and `filtered_check()` functions when the `nodumps` parameter is not set to True, allowing users to control whether they want to include password searches in their queries.

Sources: [pwnedornot.py:180-181](), [pwnedornot.py:226-227]()

## Limitations and Considerations

When using the password dump processing functionality, be aware of the following:

1. **Accessibility**: Not all dumps remain accessible over time. Some may be removed or moved.
2. **Rate limiting**: HIBP API has rate limits that may delay processing.
3. **Password presence**: Not all dumps contain passwords; some may only include email addresses.
4. **Processing time**: Searching through dumps adds significant processing time to each query.
5. **False negatives**: The pattern matching techniques may miss passwords that don't follow expected formats.

As noted in the README:

> The chances of finding passwords depends upon the following factors:
> - If public dumps are available for the email address
> - If the public dumps are accessible
>   - Sometimes the dumps are removed
> - If the public dump contains password
>   - Sometimes a dump contains only email addresses

Sources: [README.md:55-62]()

## Command Line Options

The password dump processing can be controlled through the command line:

| Option | Description |
|--------|-------------|
| `-n, --nodumps` | Skip password dump processing and only show breach information |

Example usage:
```
python3 pwnedornot.py -e <email> -n
```

Sources: [pwnedornot.py:16-17](), [README.md:136-138]()

---

# Page: Rate Limiting and Error Handling

# Rate Limiting and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

This document describes how pwnedOrNot manages API rate limits enforced by the HaveIBeenPwned (HIBP) API and handles various error conditions that may occur during operation. Understanding these mechanisms is crucial for efficient usage of the tool, especially when processing large datasets or troubleshooting issues.

For information about the general API integration with HaveIBeenPwned, see [HIBP API Integration](#3.2).

## Response Codes Overview

The pwnedOrNot tool recognizes and handles various HTTP response codes from the HIBP API. These codes provide information about the status of requests and guide the tool's behavior.

```mermaid
flowchart TD
    A["HIBP API Request"] --> B["HTTP Response"]
    B --> C{"Response Code"}
    
    C -->|"200"| D["Success - Data Found"]
    C -->|"404"| E["Not Pwned - No Breach Found"]
    C -->|"429"| F["Rate Limited - Too Many Requests"]
    C -->|"401"| G["Unauthorized - Invalid API Key"]
    C -->|"403"| H["Forbidden - No User Agent"]
    C -->|"400"| I["Bad Request - Invalid Format"]
    C -->|"503"| J["Service Unavailable"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:3px
```

The tool maps these responses to human-readable descriptions in a dictionary structure:

| Response Code | Description |
|--------------|-------------|
| 200 | OK - Request succeeded and data was returned |
| 400 | Bad request - the account does not comply with an acceptable format |
| 401 | Unauthorized - either no API key was provided or it wasn't valid |
| 403 | Forbidden - no user agent has been specified in the request |
| 404 | Not Pwned - No breach data found for the query |
| 429 | Too many requests - the rate limit has been exceeded |
| 503 | Service unavailable - usually returned by Cloudflare if the underlying service is not available |

Sources: [pwnedornot.py:65-73]()

## Rate Limiting Mechanisms

The HIBP API implements rate limiting to prevent abuse and ensure fair usage. pwnedOrNot implements two strategies to handle these limitations:

### 1. Proactive Throttling

When processing multiple email addresses from a file, pwnedOrNot introduces a deliberate delay between requests to avoid triggering rate limits:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Tool as "pwnedOrNot"
    participant API as "HIBP API"
    
    User->>Tool: Process file with multiple emails
    activate Tool
    
    loop For each email in file
        Tool->>API: Send request
        API->>Tool: Return response
        Note over Tool: Sleep for idle_time (1.6s)
    end
    
    deactivate Tool
    Tool->>User: Display results
```

The tool uses a global `idle_time` variable set to 1.6 seconds to space out requests when processing multiple emails.

Sources: [pwnedornot.py:43](), [pwnedornot.py:137](), [pwnedornot.py:147]()

### 2. Reactive Handling

When a rate limit is encountered (response code 429), pwnedOrNot:
1. Extracts the required wait time from the `Retry-After` header
2. Pauses execution for the specified duration
3. Automatically retries the request after the waiting period

```mermaid
flowchart TD
    A["API Request"] --> B["Response Code Check"]
    B -->|"200, 404, etc."| C["Process Response Normally"]
    B -->|"429 (Rate Limited)"| D["Extract Retry-After Value"]
    D --> E["Sleep for Specified Duration"]
    E --> F["Retry Same Request"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

This mechanism can be found in several functions that interact with the API, including `check()`, `filtered_check()`, `breach_info()`, and `dump()`.

Sources: [pwnedornot.py:189-193](), [pwnedornot.py:232-236](), [pwnedornot.py:336-340](), [pwnedornot.py:250-254]()

## Error Handling Flow

The following diagram illustrates the complete error and response handling logic implemented in pwnedOrNot:

```mermaid
flowchart TD
    subgraph "pwnedOrNot"
        A["API Request Function"] -->|"send request"| B["HTTP Request to HIBP"]
        B -->|"response"| C{"Check Status Code"}
        
        C -->|"200"| D["Process Success Response"]
        C -->|"404"| E["Handle Not Found Case"]
        C -->|"429"| F["Handle Rate Limit"]
        C -->|"Other Errors"| G["Display Error Message"]
        
        F -->|"extract retry time"| H["Sleep(retry_sleep)"]
        H -->|"wait complete"| I["Retry Same Request"]
        I --> A
    end
    
    subgraph "Exception Handling"
        B -->|"timeout/connection error"| J["Handle Network Exceptions"]
    end
```

For each API endpoint interaction, pwnedOrNot implements a consistent pattern of:
1. Making the request
2. Checking the status code
3. Handling each status code appropriately
4. For rate limits (429), implementing automatic retries

Sources: [pwnedornot.py:152-195](), [pwnedornot.py:197-238](), [pwnedornot.py:307-344](), [pwnedornot.py:240-305]()

## Function-Specific Error Handling

Different functions in pwnedOrNot handle errors slightly differently based on their specific purpose:

### Email Breach Checking Functions

The `check()` and `filtered_check()` functions handle:

- 200: Display breach information and optionally search for password dumps
- 404: Report that the email is not pwned and optionally search dumps
- 429: Wait and retry automatically

```mermaid
sequenceDiagram
    participant User as "User"
    participant Check as "check()/filtered_check()"
    participant API as "HIBP API"
    participant Dump as "dump()"
    
    User->>Check: Check email
    Check->>API: Request breach data
    
    alt Success (200)
        API->>Check: Return breach data
        Check->>User: Display breach information
        opt If nodumps != True
            Check->>Dump: Search for password dumps
        end
    else Not Found (404)
        API->>Check: 404 Not Found
        Check->>User: Display "not pwned"
        opt If nodumps != True
            Check->>Dump: Search for password dumps
        end
    else Rate Limited (429)
        API->>Check: 429 + Retry-After header
        Check->>Check: Sleep for retry_sleep
        Check->>API: Retry request
    else Other Error
        API->>Check: Error status code
        Check->>User: Display error description
    end
```

Sources: [pwnedornot.py:152-195](), [pwnedornot.py:197-238]()

### Password Dump Processing

The `dump()` function uses a simpler error handling pattern, primarily focused on handling rate limits:

- 429: Wait and retry
- Non-200: Report no dumps found
- 200: Process the dumps and look for passwords

Sources: [pwnedornot.py:240-305]()

## General Exception Handling

Beyond API-specific error handling, pwnedOrNot also implements general exception handling:

1. Keyboard Interrupts: The tool gracefully exits when Ctrl+C is pressed
2. Connection Errors: Handled when searching password dumps
3. Timeouts: All API requests include a 10-second timeout parameter

```mermaid
flowchart TD
    A["pwnedOrNot Main Process"] --> B["Try Block"]
    B --> C{"Exception Type"}
    
    C -->|"KeyboardInterrupt"| D["Display Interruption Message"]
    C -->|"ConnectionError"| E["Skip Current Operation"]
    C -->|"Timeout"| F["Request Fails"]
    
    D --> G["Exit Program"]
    E --> H["Continue Processing"]
    F --> I["Function-specific Error Handling"]
```

Sources: [pwnedornot.py:411-419](), [pwnedornot.py:274-275](), [pwnedornot.py:286-287](), [pwnedornot.py:158]()

## Rate Limiting Best Practices

When using pwnedOrNot, consider these best practices to avoid rate limiting issues:

1. Use the built-in file processing for batch operations rather than scripting multiple individual calls
2. The tool already implements appropriate delays between requests when processing files
3. Be aware that aggressive usage might still trigger rate limits, especially with the free tier API key
4. When rate limits are encountered, the tool will automatically handle them, but this will increase processing time

## Status Code Checking Implementation

The core mechanism that enables consistent error handling throughout pwnedOrNot is the response code dictionary and the pattern of checking status codes against this dictionary:

```python
for code, desc in response_codes.items():
    if sc == code:
        # Handle specific status code
```

This pattern appears in all functions that interact with the API, ensuring consistent error handling throughout the codebase.

Sources: [pwnedornot.py:161-195](), [pwnedornot.py:208-238](), [pwnedornot.py:316-344](), [pwnedornot.py:356-368]()

## Summary

pwnedOrNot implements comprehensive rate limiting and error handling mechanisms that:

1. Proactively throttle requests to prevent hitting rate limits
2. Reactively handle rate limits when they occur
3. Provide clear feedback on different error conditions
4. Implement consistent patterns for handling various HTTP status codes
5. Include general exception handling for robustness

These mechanisms ensure the tool can operate reliably even when faced with API limitations or network issues, making it suitable for both small and large-scale data processing tasks.

---

# Page: Usage Examples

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

# Page: Checking Single Email

# Checking Single Email

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



This page documents how to use pwnedOrNot to check if a single email address has been compromised in data breaches. For checking multiple emails at once, see [Batch Processing](#4.2). For domain-specific searches, see [Domain-Specific Searches](#4.3).

## Purpose

The single email check feature allows you to quickly determine if an individual email address has been exposed in any known data breaches indexed by HaveIBeenPwned (HIBP). When a breach is found, the tool provides detailed information about the breach and attempts to locate associated passwords in public dumps.

## Usage

To check a single email address, use the following command:

```bash
python3 pwnedornot.py -e <email>
```

or

```bash
python3 pwnedornot.py --email <email>
```

### Options

When checking a single email, you can use these additional options:

| Option | Description |
|--------|-------------|
| `-d DOMAIN`, `--domain DOMAIN` | Filter results by a specific domain name |
| `-n`, `--nodumps` | Skip the password dump search phase |
| `-fp FILE`, `--filepawned FILE` | Write pwned email to an output file |

Sources: [pwnedornot.py:6-21](), [README.md:111-116]()

## Single Email Check Workflow

The following diagram illustrates the workflow when checking a single email address:

```mermaid
flowchart TD
    Start(["Start"]) --> ValidateArgs["Validate arguments"]
    ValidateArgs --> CheckAPIKey["Read API key configuration"]
    CheckAPIKey --> CheckEmail["Check email breach status"]
    CheckEmail --> HIBPRequest["Request to HaveIBeenPwned API"]
    HIBPRequest --> StatusCheck{"Check HTTP status code"}
    
    StatusCheck -->|"200 (Pwned)"| ShowBreaches["Display breach information"]
    StatusCheck -->|"404 (Not pwned)"| NotifyNotPwned["Display 'not pwned' message"]
    StatusCheck -->|"429 (Rate limited)"| RetryAfter["Wait for retry period"]
    RetryAfter --> CheckEmail
    
    ShowBreaches --> DumpsCheck{"Skip dumps check?"}
    NotifyNotPwned --> DumpsCheck
    
    DumpsCheck -->|"Yes (-n flag)"| End(["End"])
    DumpsCheck -->|"No"| CheckDumps["Check password dumps"]
    
    CheckDumps --> DumpsFound{"Dumps found?"}
    DumpsFound -->|"Yes"| ProcessDumps["Process and display passwords"]
    DumpsFound -->|"No"| NoDumpsMessage["Display 'No Dumps Found' message"]
    
    ProcessDumps --> End
    NoDumpsMessage --> End
```

Sources: [pwnedornot.py:109-150](), [pwnedornot.py:152-195](), [pwnedornot.py:240-305]()

## API Integration

pwnedOrNot integrates with the HaveIBeenPwned API v3, which requires an API key for authentication. The tool handles the entire API interaction process including authentication, rate limiting, and response processing.

```mermaid
sequenceDiagram
    participant User
    participant Tool as "pwnedornot.py"
    participant Config as "config.json"
    participant HIBP as "HaveIBeenPwned API"
    participant Dumps as "Public Password Dumps"
    
    User->>Tool: Execute with email parameter
    Tool->>Config: Read API key
    Note over Tool,Config: If no key is found, prompts user to enter one
    
    Tool->>HIBP: Request breach data for email
    Note over Tool,HIBP: GET /api/v3/breachedaccount/{email}
    
    alt Email found in breaches
        HIBP->>Tool: Return breach information (200 OK)
        Tool->>User: Display breach details
        
        opt If not using --nodumps flag
            Tool->>HIBP: Request paste account data
            Note over Tool,HIBP: GET /api/v3/pasteaccount/{email}
            HIBP->>Tool: Return paste information
            Tool->>Dumps: Fetch paste contents
            Dumps->>Tool: Return dump contents
            Tool->>User: Display found passwords
        end
        
    else Email not found in breaches
        HIBP->>Tool: Return 404 Not Found
        Tool->>User: Display "not pwned" message
        
        opt If not using --nodumps flag
            Tool->>HIBP: Request paste account data
            Note over Tool,HIBP: GET /api/v3/pasteaccount/{email}
            HIBP->>Tool: Return paste information (if any)
            Tool->>Dumps: Fetch paste contents
            Dumps->>Tool: Return dump contents
            Tool->>User: Display found passwords (if any)
        end
        
    else Rate limit exceeded
        HIBP->>Tool: Return 429 Too Many Requests
        HIBP->>Tool: Include Retry-After header
        Tool->>Tool: Wait for specified retry period
        Tool->>HIBP: Retry request after waiting
    end
```

Sources: [pwnedornot.py:152-195](), [pwnedornot.py:240-305](), [pwnedornot.py:65-73]()

## Implementation Details

### API Request

When you run the command to check a single email, pwnedOrNot makes an HTTP GET request to the HIBP API. The request includes:

- The email address as part of the URL path
- The API key in the request headers
- User-Agent header identifying the tool
- Parameter to ensure full breach details are returned

```
GET https://haveibeenpwned.com/api/v3/breachedaccount/{email}
Headers:
  - User-Agent: pwnedOrNot
  - hibp-api-key: {your-api-key}
Parameters:
  - truncateResponse: false
```

The tool handles various response status codes:
- 200: Email has been pwned (found in breaches)
- 404: Email not pwned
- 429: Rate limit exceeded (tool will automatically retry)
- Others: Various error conditions

Sources: [pwnedornot.py:152-195]()

### Password Dump Search

If a breach is found (or even if not, unless the `--nodumps` flag is used), pwnedOrNot proceeds to search for the email in public password dumps:

1. Makes a request to HIBP paste account API endpoint
2. Processes the response to get a list of pastes containing the email
3. For each paste:
   - Retrieves the paste content from its source (e.g., Pastebin, AdHocUrl)
   - Searches for patterns like `email:password` in the content
   - If no direct pattern is found, searches for any line containing the email
   - Displays any found passwords or relevant lines

Sources: [pwnedornot.py:240-305]()

## Understanding the Output

### Breach Information

When an email is found in a breach, you'll see output like this:

```
[+] Checking Breach status for example@email.com [ pwned ]

[+] Total Breaches : 3

[+] Breach      : BreachName1 
[+] Domain      : domain1.com 
[+] Date        : 2019-01-01 
[+] BreachedInfo: ['Emails', 'Passwords', 'Names'] 
[+] Fabricated  : False 
[+] Verified    : True 
[+] Retired     : False 
[+] Spam        : False

[+] Breach      : BreachName2
...
```

The output provides the following information for each breach:
- **Breach**: Name of the breach
- **Domain**: The website domain associated with the breach
- **Date**: When the breach occurred
- **BreachedInfo**: Types of data exposed in the breach
- **Fabricated**: Whether the breach is fabricated
- **Verified**: Whether the breach has been verified
- **Retired**: Whether the breach is retired
- **Spam**: Whether the breach is from a spam list

Sources: [pwnedornot.py:164-177]()

### Password Dump Results

If password dumps are found, you'll see output like this:

```
[+] Looking for Dumps... [ Dumps Found ]

[+] Dumps Found : 2

[+] Passwords : 

[+] password123
[+] example@email.com:p@ssw0rd!
```

The tool will display either the full line containing the email or just the password if it can extract it from a pattern like `email:password`.

Sources: [pwnedornot.py:258-305]()

## Error Handling

pwnedOrNot includes robust error handling for various scenarios:

1. **API Key Missing**: If no API key is found in the configuration, the tool prompts you to enter one
2. **Rate Limiting**: If the HIBP API returns a 429 status code, the tool waits for the specified retry period and automatically tries again
3. **Connection Issues**: The tool handles connection problems when accessing dumps
4. **Unavailable Dumps**: Not all dumps may be accessible; the tool gracefully handles these situations

Sources: [pwnedornot.py:87-107](), [pwnedornot.py:190-193](), [pwnedornot.py:250-254]()

## Example Command

To check a single email address and skip password dump search:

```bash
python3 pwnedornot.py -e example@email.com -n
```

To check a single email and filter results by a specific domain:

```bash
python3 pwnedornot.py -e example@email.com -d adobe.com
```

Sources: [README.md:120-138]()

---

# Page: Batch Processing

# Batch Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

This document covers the batch processing functionality in pwnedOrNot, which allows users to check multiple email addresses for breaches in a single operation. Batch processing reads email addresses from a file, processes them sequentially, and outputs the results to the console and optionally to a file. For checking individual email addresses, see [Checking Single Email](#4.1).

## Command-Line Arguments

pwnedOrNot provides specific command-line arguments for batch processing:

| Argument | Description |
|----------|-------------|
| `-f, --file FILE` | Specify a file containing multiple email addresses (one per line) |
| `-fp, --filepawned FILE` | Specify an output file to save compromised email addresses |
| `-d, --domain DOMAIN` | (Optional) Filter results by domain name |
| `-n, --nodumps` | (Optional) Skip password dump checking |

Sources: [pwnedornot.py:8-11](), [README.md:125-138]()

## Batch Processing Workflow

### Workflow Diagram

```mermaid
flowchart TD
    A["main()"] --> B{"File specified?"}
    B -->|Yes| C["Open file"]
    B -->|No| Z["Other operations"]
    
    C --> D["Read line"]
    D --> E{"Empty line?"}
    E -->|Yes| D
    E -->|No| F["Set addr = line"]
    
    F --> G{"Domain specified?"}
    G -->|Yes| H["filtered_check()"]
    G -->|No| I["check()"]
    
    H --> J["Sleep (idle_time)"]
    I --> J
    
    J --> K{"More lines?"}
    K -->|Yes| D
    K -->|No| L["Close file"]
    
    H --> M{"Email pwned?"}
    I --> M
    
    M -->|Yes| N{"filepawned specified?"}
    N -->|Yes| O["Write email to output file"]
    
    style A stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
```

Sources: [pwnedornot.py:129-147]()

## Implementation Details

### Reading Input Files

The batch processing begins when the `-f` or `--file` argument is provided. The file path is stored in the `file` variable. The main function checks if the file option is specified and then opens the file to read email addresses:

```python
if file is not None and domain is None:
    print(f'{G}[+] {C}Reading Emails Addresses from {W}{file}\n')
    with open(file) as dict:
        for line in dict:
            line = line.strip()
            addr = line
            if addr != '':
                check()
                sleep(idle_time)
```

Each non-empty line is read from the file and assigned to the `addr` variable, which is then used in the `check()` function.

Sources: [pwnedornot.py:129-138]()

### Domain Filtering in Batch Mode

When both a file (`-f`) and domain (`-d`) are specified, the tool filters breach results to show only those related to the specified domain:

```python
elif file != None and domain != None:
    print(f'{G}[+] {C}Reading Emails Addresses from {W}{file}\n')
    print(f'{G}[+] {C}Domain : {W}{domain}')
    with open(file) as dict:
        for line in dict:
            line = line.strip()
            addr = line
            if addr != '':
                filtered_check()
                sleep(idle_time)
```

In this case, the `filtered_check()` function is called instead of the regular `check()` function.

Sources: [pwnedornot.py:138-147]()

### System Components Diagram

```mermaid
graph TD
    subgraph "Batch Processing Components"
        fileInput["File Input (-f)"]
        fileOutput["File Output (-fp)"]
        domainFilter["Domain Filter (-d)"]
        nodumpsOption["Skip Dumps Option (-n)"]
    end
    
    subgraph "Core Functions"
        check["check()"]
        filteredCheck["filtered_check()"]
        dump["dump()"]
    end
    
    subgraph "External Services"
        hibpAPI["HaveIBeenPwned API"]
        pastebin["Pastebin/AdHocUrl"]
    end
    
    fileInput --> |"main() loop"| check
    fileInput --> |"main() loop with domain"| filteredCheck
    domainFilter --> filteredCheck
    
    check --> |"if not nodumps"| dump
    filteredCheck --> |"if not nodumps"| dump
    
    check --> hibpAPI
    filteredCheck --> hibpAPI
    dump --> pastebin
    
    check --> |"if filepawned"| fileOutput
    filteredCheck --> |"if filepawned"| fileOutput
    
    nodumpsOption --> |"prevents"| dump
```

Sources: [pwnedornot.py:129-189]()

## Rate Limiting and Performance

### Rate Limiting Considerations

The HIBP API implements rate limiting, which is especially important in batch processing where multiple requests are made. When the API returns a 429 status code (Too Many Requests), the tool pauses for the duration specified in the `Retry-After` header before continuing:

```python
elif sc == 429:
    retry_sleep = float(rqst.headers['Retry-After'])
    print(f' {Y}[ retry in {retry_sleep}s]{W}')
    sleep(retry_sleep)
    check()
```

Additionally, there's a built-in delay (`idle_time`, default 1.6 seconds) between checking each email to prevent excessive requests.

Sources: [pwnedornot.py:189-193](), [pwnedornot.py:137](), [pwnedornot.py:147]()

### Processing Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant FileSystem as "File System"
    participant Main as "main()"
    participant Check as "check()/filtered_check()"
    participant API as "HIBP API"
    participant Dump as "dump()"
    
    User->>Main: Run with -f option
    Main->>FileSystem: Open input file
    loop For each email in file
        Main->>FileSystem: Read line
        Main->>Check: Process email
        Check->>API: Request breach info
        
        alt Email is pwned
            API->>Check: Return breach data
            Check->>User: Display breach info
            opt If not using --nodumps
                Check->>Dump: Check for password dumps
                Dump->>User: Display password info (if found)
            end
            opt If --filepawned specified
                Check->>FileSystem: Write email to output file
            end
        else Email not pwned
            API->>Check: 404 Not Found
            Check->>User: Display "not pwned"
        else Rate limited
            API->>Check: 429 Too Many Requests
            Check->>Check: Wait for rate limit
            Check->>API: Retry request
        end
        
        Main->>Main: Sleep for idle_time
    end
```

Sources: [pwnedornot.py:152-189](), [pwnedornot.py:240-305]()

## Output Options

### Console Output

By default, pwnedOrNot displays detailed information about each breach to the console, including:

- Breach status (pwned or not pwned)
- Breach details (if pwned): title, domain, date, data classes, etc.
- Password information (if found in dumps)

The colored output makes it easy to distinguish between pwned (green) and not pwned (red) status.

Sources: [pwnedornot.py:164-178]()

### File Output

When the `-fp` or `--filepawned` option is specified, emails that are found to be pwned are saved to the specified output file:

```python
if filepawned is not None:
    with open(filepawned, 'a') as fileout:
        fileout.write(''+addr+'\n')
```

This feature is particularly useful for further processing or analysis of compromised accounts.

Sources: [pwnedornot.py:182-184]()

## Example Usage

### Basic Batch Processing

Check multiple emails from a file:

```bash
python3 pwnedornot.py -f emails.txt
```

### Batch Processing with Domain Filter

Check multiple emails and filter results by domain:

```bash
python3 pwnedornot.py -f emails.txt -d adobe.com
```

### Batch Processing with Output File

Check multiple emails and save pwned emails to a file:

```bash
python3 pwnedornot.py -f emails.txt -fp pwned_emails.txt
```

### Skip Password Dump Checking

For faster processing, skip checking password dumps:

```bash
python3 pwnedornot.py -f emails.txt -n
```

Sources: [README.md:125-138]()

## Technical Implementation Considerations

### File Handling

The input file is processed line by line using a simple Python `for` loop with the file object, making it memory-efficient even for large files. Each line is stripped of whitespace and empty lines are skipped.

### Error Handling

The tool includes basic error handling for file operations but does not specifically trap file-not-found errors or permission issues. Users should ensure the input file exists and is readable.

### Security Considerations

- Email addresses from the input file are sent to the HIBP API and may be logged in API server logs
- If the `filepawned` option is used, ensure the output file is stored securely
- API requests are made over HTTPS, ensuring data is encrypted in transit

Sources: [pwnedornot.py:129-147](), [pwnedornot.py:152-189]()

---

# Page: Domain-Specific Searches

# Domain-Specific Searches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pwnedornot.py](pwnedornot.py)

</details>



## Purpose and Scope

This document details the domain-specific search capabilities of pwnedOrNot, focusing on how to search for breach information related to specific domains rather than individual email addresses. These features allow users to filter breach results by domain, check if a specific domain has been compromised, and retrieve a comprehensive list of all breached domains recorded in the HaveIBeenPwned (HIBP) database.

For information about checking individual email addresses or processing multiple email addresses from a file, see [Checking Single Email](#4.1) and [Batch Processing](#4.2) respectively.

## Domain-Specific Search Capabilities

pwnedOrNot offers three primary domain-related search functionalities:

1. **Filtering breach results by domain** - Narrow down breach results for an email to a specific domain
2. **Checking if a domain is pwned** - Check if a specific domain has been breached
3. **Listing all pwned domains** - Retrieve a complete list of all breached domains

These functionalities are exposed through command-line arguments and connect to different HIBP API endpoints.

Sources: [pwnedornot.py:12-21](), [README.md:130-148]()

## Command-Line Arguments for Domain Searches

pwnedOrNot provides specific command-line arguments to facilitate domain-specific searches:

| Argument | Description | Function |
|----------|-------------|----------|
| `-d, --domain` | Filter breach results by domain name | Narrows email breach results to specified domain |
| `-c, --check` | Check if a domain is pwned | Retrieves breach information for the specified domain |
| `-l, --list` | List all pwned domains | Gets a comprehensive list of all breached domains |

Sources: [pwnedornot.py:12-21](), [README.md:113-116]()

## Domain Search Workflow

The following diagram illustrates the workflow for domain-specific searches in pwnedOrNot:

```mermaid
flowchart TD
    subgraph "pwnedOrNot Domain Search Options"
        Start([Start pwnedOrNot]) --> ParseArgs["Parse Command-Line Arguments"]
        ParseArgs --> CheckDomainType{"Domain Search Type"}
        
        CheckDomainType -->|"-l/--list"| DomainsList["domains_list()"]
        CheckDomainType -->|"-c/--check domain"| DomainCheck["domain_check()"]
        CheckDomainType -->|"email + -d/--domain"| FilteredCheck["filtered_check()"]
        
        DomainsList --> DisplayAllDomains["Display All Breached Domains"]
        DomainCheck --> DisplayDomainBreaches["Display Domain Breach Information"]
        FilteredCheck --> DisplayFilteredResults["Display Domain-Filtered Breach Results"]
    end
```

Sources: [pwnedornot.py:109-149]()

## 1. Filtering Breach Results by Domain

This feature allows users to filter breach results for an email address by a specific domain name. This is useful when you're only interested in breaches related to a particular website or service.

### Usage

```
# Filter breach results for an email by domain
python3 pwnedornot.py -e <email> -d <domain name>

# Filter breach results for multiple emails from a file by domain
python3 pwnedornot.py -f <file name> --domain <domain name>
```

### Implementation Details

When filtering breach results by domain, pwnedOrNot uses the `filtered_check()` function which calls the HIBP API with a domain parameter. The tool makes a request to the `/breachedaccount/{email}?domain={domain}` endpoint.

```mermaid
sequenceDiagram
    participant "User" as user
    participant "pwnedOrNot CLI" as cli
    participant "filtered_check()" as func
    participant "HIBP API" as api
    
    user->>cli: "-e email@example.com -d adobe.com"
    cli->>func: "Call filtered_check()"
    func->>api: "GET /api/v3/breachedaccount/{email}?domain={domain}"
    api->>func: "Return domain-filtered breach data"
    func->>user: "Display filtered breach results"
```

The function handles different response codes from the API:
- 200: Breaches found for the email on the specified domain
- 404: No breaches found for the email on the specified domain
- 429: Rate limit exceeded (with automatic retry)

Sources: [pwnedornot.py:197-238](), [pwnedornot.py:125-126](), [pwnedornot.py:138-147]()

## 2. Checking if a Domain is Pwned

This feature allows users to check if a specific domain has been involved in any data breaches. It returns detailed information about all breaches associated with the domain.

### Usage

```
python3 pwnedornot.py -c <domain name>
# OR
python3 pwnedornot.py --check <domain name>
```

### Implementation Details

When checking if a domain is pwned, pwnedOrNot uses the `domain_check()` function which calls the HIBP API endpoint `/breaches?domain={domain}`. This endpoint returns information about all breaches associated with the specified domain.

The function processes and displays comprehensive breach information including:
- Breach title and date
- Number of accounts affected (PwnCount)
- Status flags (Fabricated, Verified, Retired, Spam)
- Types of data compromised
- Description of the breach

Sources: [pwnedornot.py:370-405](), [README.md:145-148]()

## 3. Listing All Pwned Domains

This feature retrieves and displays a complete list of all domains that have been involved in data breaches according to the HIBP database.

### Usage

```
python3 pwnedornot.py -l
# OR
python3 pwnedornot.py --list
```

### Implementation Details

When listing all pwned domains, pwnedOrNot uses the `domains_list()` function which calls the HIBP API endpoint `/breaches`. This endpoint returns information about all known data breaches, from which the tool extracts and displays the domain names.

The function also displays a count of the total number of breached domains at the end of the list.

Sources: [pwnedornot.py:346-368](), [README.md:140-144]()

## API Interaction Architecture

The following diagram illustrates how pwnedOrNot's domain search functions interact with the HIBP API endpoints:

```mermaid
flowchart LR
    subgraph "pwnedOrNot Domain Functions"
        filtered_check["filtered_check()"]
        domain_check["domain_check()"]
        domains_list["domains_list()"]
    end
    
    subgraph "HIBP API Endpoints"
        ep1["GET /api/v3/breachedaccount/{email}?domain={domain}"]
        ep2["GET /api/v3/breaches?domain={domain}"]
        ep3["GET /api/v3/breaches"]
    end
    
    filtered_check -->|"requests domain-filtered breach info"| ep1
    domain_check -->|"requests breaches for domain"| ep2
    domains_list -->|"requests all breaches"| ep3
    
    ep1 -->|"returns"| data1["Domain-filtered breach data"]
    ep2 -->|"returns"| data2["Domain breach information"]
    ep3 -->|"returns"| data3["All breached domains list"]
```

Sources: [pwnedornot.py:197-238](), [pwnedornot.py:370-405](), [pwnedornot.py:346-368]()

## Detailed Function Flow

The following diagram provides a detailed view of the internal implementation of the domain-specific search functions:

```mermaid
flowchart TD
    subgraph "domains_list()"
        dl_start["Start domains_list()"] --> dl_fetch["Fetch list of breaches"]
        dl_fetch --> dl_process{"Process response"}
        dl_process -->|"Status 200"| dl_extract["Extract domain names"]
        dl_extract --> dl_display["Display domain names"]
        dl_process -->|"Other status"| dl_error["Display error"]
    end
    
    subgraph "domain_check()"
        dc_start["Start domain_check()"] --> dc_fetch["Fetch domain breaches"]
        dc_fetch --> dc_process{"Process response"}
        dc_process -->|"Status 200"| dc_check{"Any breaches?"}
        dc_check -->|"Yes"| dc_display["Display breach details"]
        dc_check -->|"No"| dc_notfound["Display 'Not Breached'"]
        dc_process -->|"Status 404"| dc_notfound
        dc_process -->|"Other status"| dc_error["Display error"]
    end
    
    subgraph "filtered_check()"
        fc_start["Start filtered_check()"] --> fc_fetch["Fetch filtered breaches"]
        fc_fetch --> fc_process{"Process response"}
        fc_process -->|"Status 200"| fc_display["Display filtered results"]
        fc_process -->|"Status 404"| fc_notfound["Display 'Not Pwned'"]
        fc_process -->|"Status 429"| fc_retry["Wait and retry"]
        fc_process -->|"Other status"| fc_error["Display error"]
        fc_display -->|"If --nodumps not set"| fc_dumps["Check for password dumps"]
        fc_notfound -->|"If --nodumps not set"| fc_dumps
        fc_retry --> fc_start
    end
```

Sources: [pwnedornot.py:346-368](), [pwnedornot.py:370-405](), [pwnedornot.py:197-238]()

## Code Structure Mapping

This diagram maps the command-line arguments to the functions and code structures that implement domain-specific searches:

```mermaid
flowchart LR
    subgraph "Command-Line Arguments"
        arg_domain["-d/--domain"]
        arg_check["-c/--check"]
        arg_list["-l/--list"]
    end
    
    subgraph "Main Function Control Flow"
        main["main()"]
        cond1{"list_domain is True"}
        cond2{"check_domain"}
        cond3{"addr && domain"}
        cond4{"file && domain"}
    end
    
    subgraph "Domain Functions"
        domains_list["domains_list()"]
        domain_check["domain_check()"]
        filtered_check["filtered_check()"]
    end
    
    arg_domain -->|"sets domain var"| main
    arg_check -->|"sets check_domain var"| main
    arg_list -->|"sets list_domain var"| main
    
    main --> cond1
    main --> cond2
    main --> cond3
    main --> cond4
    
    cond1 -->|"True"| domains_list
    cond2 -->|"True"| domain_check
    cond3 -->|"True"| filtered_check
    cond4 -->|"True"| filtered_check
```

Sources: [pwnedornot.py:109-149](), [pwnedornot.py:12-21]()

## Sample Output

### Filtering Breach Results by Domain

When filtering breach results by domain (e.g., `-e user@example.com -d adobe.com`), the output will show only breaches related to the specified domain:

```
[+] Checking Breach status for user@example.com [ pwned ]

[+] Breach      : Adobe 
[+] Domain      : adobe.com 
[+] Date        : 2013-10-04 
[+] BreachedInfo: ['Email addresses', 'Password hints', 'Passwords', 'Usernames'] 
[+] Fabricated  : False 
[+] Verified    : True 
[+] Retired     : False 
[+] Spam        : False

[+] Looking for Dumps... [ Dumps Found ]

[+] Dumps Found : 2

[+] Passwords : 

[+] password123
```

### Checking if a Domain is Pwned

When checking if a domain is pwned (e.g., `-c adobe.com`), the output will show all breaches associated with that domain:

```
[+] Domain Name : adobe.com [ pwned ]

[+] Breach      : Adobe
[+] Domain      : adobe.com
[+] Date        : 2013-10-04
[+] Pwn Count   : 152445165
[+] Fabricated  : False
[+] Verified    : True
[+] Retired     : False
[+] Spam        : False
[+] Data Types  : ['Email addresses', 'Password hints', 'Passwords', 'Usernames']
[+] Description : In October 2013, 153 million Adobe accounts were breached...
```

### Listing All Pwned Domains

When listing all pwned domains (e.g., `-l`), the output will show a list of all domains in the HIBP database:

```
[+] Fetching List of Breached Domains...

[+] 000webhost.com
[+] 126.com
[+] 17.com
[+] 500px.com
...
[+] zynga.com

[+] Total : 652
```

Sources: [README.md:130-148]()

## Usage Tips

1. When checking a specific domain, use the domain name only (e.g., `adobe.com`) without the protocol (http/https) or www prefix.

2. Combine domain filtering with the `--nodumps` flag to speed up searches if you're only interested in breach information and not password dumps:
   ```
   python3 pwnedornot.py -e example@email.com -d adobe.com -n
   ```

3. When filtering email breach results by domain, you can process multiple emails from a file:
   ```
   python3 pwnedornot.py -f emails.txt -d linkedin.com
   ```

4. The domain-specific search results provide valuable information for security research and assessment of an organization's historical security incidents.

Sources: [README.md:130-148](), [pwnedornot.py:12-21]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pwnedornot.py](pwnedornot.py)

</details>



This document provides a technical overview of the internal code structure, design patterns, and implementation details of the pwnedOrNot tool. It is intended for developers who need to understand the codebase for maintenance, extension, or integration purposes.

## 1. Code Organization Overview

pwnedOrNot is primarily implemented in a single Python script that follows a functional programming style. The main file contains all core functionality without utilizing external modules beyond the standard Python library and a few dependencies for HTTP requests and HTML parsing.

```mermaid
graph TD
    A["Main Entry Point"]
    B["Argument Parser"]
    C["Configuration Manager"]
    D["Core Functions"]
    E["API Client"]
    F["Output Formatter"]
    
    A --> B
    A --> C
    A --> D
    D --> E
    D --> F
    
    subgraph "Core Functions"
        D1["check()"]
        D2["filtered_check()"]
        D3["dump()"]
        D4["breach_info()"]
        D5["domains_list()"]
        D6["domain_check()"]
    end
    
    D --> D1
    D --> D2
    D --> D3
    D --> D4
    D --> D5
    D --> D6
```

**Title: High-level Component Architecture of pwnedOrNot**

Sources: [pwnedornot.py:411-416]()

## 2. Initialization and Configuration Flow

The application follows a specific initialization sequence to set up its environment and handle configuration.

```mermaid
sequenceDiagram
    participant User
    participant "main()" as main
    participant "banner()" as banner
    participant "read_config()" as config
    participant "ConfigFile" as file
    
    User->>main: Execute script
    main->>banner: Display banner
    banner->>main: Return
    main->>config: Read configuration
    config->>file: Open config.json
    alt Config exists with API key
        file->>config: Return API key
        config->>main: Set API key and user agent
    else Missing or empty API key
        file->>config: Return empty config
        config->>User: Prompt for API key
        User->>config: Provide API key
        config->>file: Save API key
        config->>main: Set API key and user agent
    end
    main->>main: Process command-line arguments
```

**Title: Initialization and Configuration Flow**

Sources: [pwnedornot.py:109-115](), [pwnedornot.py:88-107](), [pwnedornot.py:75-86]()

## 3. Command-Line Interface Structure

The application uses Python's `argparse` library to create a flexible command-line interface with various options for different usage scenarios.

```mermaid
classDiagram
    class ArgumentParser {
        add_argument()
        parse_args()
    }
    
    class Arguments {
        email: String
        file: String
        filepawned: String
        domain: String
        breach: String
        nodumps: Boolean
        list: Boolean
        check: String
    }
    
    ArgumentParser --> Arguments: creates
```

**Title: Command-Line Argument Structure**

Sources: [pwnedornot.py:3-30]()

The table below shows the available command-line arguments and their purpose:

| Argument | Flag | Description |
|----------|------|-------------|
| Email | `-e`, `--email` | Specify a single email address to check |
| File | `-f`, `--file` | Load multiple email addresses from a file |
| File Pawned | `-fp`, `--filepawned` | Output file for storing pwned email addresses |
| Domain | `-d`, `--domain` | Filter results by domain name |
| Breach | `-b`, `--breach` | Get information about a specific breach |
| No Dumps | `-n`, `--nodumps` | Skip password dump checks |
| List | `-l`, `--list` | Get a list of all pwned domains |
| Check | `-c`, `--check` | Check if a specific domain is pwned |

Sources: [pwnedornot.py:5-21]()

## 4. Control Flow Architecture

The `main()` function acts as a router that directs the program flow based on the command-line arguments provided by the user.

```mermaid
flowchart TD
    A["main()"]
    B{"list_domain?"}
    C{"check_domain?"}
    D{"breach_name?"}
    E{"addr + domain?"}
    F{"addr only?"}
    G{"file + domain?"}
    H{"file only?"}
    
    I["domains_list()"]
    J["domain_check()"]
    K["breach_info()"]
    L["filtered_check()"]
    M["check()"]
    N["Process file without domain filter"]
    O["Process file with domain filter"]
    P["Error: Invalid arguments"]
    
    A --> B
    B -->|Yes| I
    B -->|No| C
    C -->|Yes| J
    C -->|No| D
    D -->|Yes| K
    D -->|No| E
    E -->|Yes| L
    E -->|No| F
    F -->|Yes| M
    F -->|No| G
    G -->|Yes| O
    G -->|No| H
    H -->|Yes| N
    H -->|No| P
```

**Title: Main Function Control Flow**

Sources: [pwnedornot.py:109-150]()

## 5. Core Functions Implementation

The application is structured around six core functions that handle different aspects of the breach checking process.

### 5.1 Check Functions

Two main functions handle the process of checking if an email has been breached:

```mermaid
flowchart TD
    A["check()"]
    B["filtered_check()"]
    
    C["HTTP Request to HIBP API"]
    D{"Status Code?"}
    E["Process Breach Data"]
    F["Call dump() for Password Info"]
    G["Wait and Retry"]
    H["Handle Error"]
    
    A --> C
    B --> C
    C --> D
    D -->|200| E
    E --> F
    D -->|404| F
    D -->|429| G
    G --> C
    D -->|Other| H
```

**Title: Email Breach Check Functions Flow**

Sources: [pwnedornot.py:152-196](), [pwnedornot.py:197-238]()

### 5.2 Password Dump Processing

The `dump()` function searches for leaked passwords associated with a breached email:

```mermaid
flowchart TD
    A["dump()"]
    B["Request to HIBP API /pasteaccount endpoint"]
    C{"Status Code?"}
    D["Extract dump URLs"]
    E{"Source Type?"}
    F["Process Pastebin URLs"]
    G["Process AdHocUrls"]
    H["Search for passwords in each dump"]
    I["Display found passwords"]
    J["Wait and Retry"]
    K["No dumps found"]
    
    A --> B
    B --> C
    C -->|200| D
    C -->|429| J
    C -->|Other| K
    J --> B
    D --> E
    E -->|Pastebin| F
    E -->|AdHocUrl| G
    F --> H
    G --> H
    H --> I
```

**Title: Password Dump Processing Flow**

Sources: [pwnedornot.py:240-306]()

### 5.3 Breach and Domain Functions

Three additional functions handle breach-specific and domain-specific information:

```mermaid
flowchart TD
    A["breach_info()"]
    B["domains_list()"]
    C["domain_check()"]
    
    D["Request to specific HIBP API endpoint"]
    E{"Status Code?"}
    F["Process and display data"]
    G["Wait and Retry"]
    H["Handle Error/Not Found"]
    
    A --> D
    B --> D
    C --> D
    D --> E
    E -->|200| F
    E -->|429| G
    G --> D
    E -->|404| H
    E -->|Other| H
```

**Title: Breach and Domain Information Functions**

Sources: [pwnedornot.py:307-345](), [pwnedornot.py:346-368](), [pwnedornot.py:370-405]()

## 6. API Integration Architecture

The tool integrates with the Have I Been Pwned API v3 through a series of HTTP requests to different endpoints. 

```mermaid
classDiagram
    class HIBP_API {
        breachedaccount/{email}
        breachedaccount/{email}?domain={domain}
        pasteaccount/{email}
        breach/{breach_name}
        breaches
        breaches?domain={domain}
    }
    
    class APIClient {
        useragent: Dictionary
        response_codes: Dictionary
        check()
        filtered_check()
        dump()
        breach_info()
        domains_list()
        domain_check()
    }
    
    APIClient --> HIBP_API: requests
```

**Title: HIBP API Integration Architecture**

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:153-159](), [pwnedornot.py:198-205](), [pwnedornot.py:243-247](), [pwnedornot.py:308-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

The table below shows the API endpoints used and their purpose:

| Function | Endpoint | Purpose |
|----------|----------|---------|
| `check()` | `GET /api/v3/breachedaccount/{email}` | Retrieve breach information for a specific email |
| `filtered_check()` | `GET /api/v3/breachedaccount/{email}?domain={domain}` | Retrieve domain-filtered breach information |
| `dump()` | `GET /api/v3/pasteaccount/{email}` | Retrieve password dumps for an email |
| `breach_info()` | `GET /api/v3/breach/{breach_name}` | Get details about a specific breach |
| `domains_list()` | `GET /api/v3/breaches` | List all breached domains |
| `domain_check()` | `GET /api/v3/breaches?domain={domain}` | Check if a domain has been breached |

Sources: [pwnedornot.py:153-159](), [pwnedornot.py:198-205](), [pwnedornot.py:243-247](), [pwnedornot.py:308-313](), [pwnedornot.py:349-353](), [pwnedornot.py:372-376]()

## 7. Error Handling and Rate Limiting

The application implements sophisticated error handling, particularly for API rate limiting, which is a common limitation when working with the HIBP API.

```mermaid
sequenceDiagram
    participant Script
    participant HIBP as "HIBP API"
    
    Script->>HIBP: Send API request
    
    alt Status 200 (Success)
        HIBP->>Script: Return data
        Script->>Script: Process and display data
    else Status 404 (Not Found)
        HIBP->>Script: Return 404
        Script->>Script: Display "not pwned" message
    else Status 429 (Rate Limited)
        HIBP->>Script: Return 429 with Retry-After header
        Script->>Script: Extract retry time from header
        Script->>Script: Sleep for retry duration
        Script->>HIBP: Retry request after waiting
    else Other status codes
        HIBP->>Script: Return error code
        Script->>Script: Display error message
    end
```

**Title: Error Handling and Rate Limiting Sequence**

Sources: [pwnedornot.py:65-73](), [pwnedornot.py:160-195](), [pwnedornot.py:207-238](), [pwnedornot.py:248-257]()

## 8. Data Processing Architecture

The tool follows a consistent pattern for processing the JSON data returned by the API:

```mermaid
flowchart TD
    A["API Response"]
    B["Decode JSON"]
    C["Parse into Python Objects"]
    D["Extract Relevant Information"]
    E["Format for Display"]
    F["Optional: Save to File"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
```

**Title: Data Processing Pipeline**

Sources: [pwnedornot.py:164-177](), [pwnedornot.py:212-225](), [pwnedornot.py:258-267](), [pwnedornot.py:319-333](), [pwnedornot.py:359-366](), [pwnedornot.py:382-398]()

## 9. Configuration Management

The tool uses a JSON-based configuration file to store the API key needed for HIBP API authentication:

```mermaid
flowchart TD
    A["read_config()"]
    B{"Config file exists?"}
    C["Load existing config"]
    D{"API key present?"}
    E["Prompt user for API key"]
    F["Save new API key"]
    G["Set useragent headers with key"]
    
    A --> B
    B -->|Yes| C
    B -->|No| E
    C --> D
    D -->|Yes| G
    D -->|No| E
    E --> F
    F --> G
```

**Title: Configuration Management Flow**

Sources: [pwnedornot.py:88-107](), [pwnedornot.py:63]()

## 10. Password Searching Methodology

The tool employs regular expressions to search for patterns that might indicate passwords in data dumps:

```mermaid
flowchart TD
    A["dump() function"]
    B["Fetch dump URLs"]
    C["Process each dump URL"]
    D["Request dump content"]
    E["Regex search for passwords"]
    F{"Pattern: email:password?"}
    G{"Pattern: *email*?"}
    H["Display found passwords"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|Match found| H
    F -->|No match| G
    G -->|Match found| H
    G -->|No match| C
```

**Title: Password Search Algorithm**

Sources: [pwnedornot.py:290-303]()

## Conclusion

pwnedOrNot features a straightforward, functional architecture that efficiently interacts with the HIBP API. The single-file design simplifies maintenance while still providing comprehensive error handling, especially for API rate limiting. The modular function structure allows for clear separation of concerns between the different types of checks and operations the tool can perform.