# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker_reqs.txt](docker_reqs.txt)
- [requirements.txt](requirements.txt)

</details>



This document details the various methods for installing and configuring Osintgram on your system. Osintgram can be deployed through three primary methods: local Python installation, Docker containers, or Docker Compose. Each method has specific prerequisites and setup procedures that will be covered in detail.

For information about using Osintgram's commands after installation, see [Features and Commands](#5).

## Prerequisites

Before installing Osintgram, ensure you meet these general requirements:

- Python 3.9+ (for local installation)
- Docker (for container-based installation)
- Docker Compose (for Makefile-assisted installation)
- Instagram account credentials (required for all installation methods)
- Internet connection

## Installation Methods Overview

Osintgram offers three installation approaches, each suited to different environments and user preferences:

```mermaid
flowchart TD
    Start["Choose Installation Method"]
    Python["Local Python Installation"]
    Docker["Docker Container"]
    DockerCompose["Docker Compose with Makefile"]
    
    Start --> Python
    Start --> Docker
    Start --> DockerCompose
    
    Python --> PythonSteps["1. Clone repo
    2. Create virtual environment
    3. Install dependencies
    4. Configure credentials"]
    
    Docker --> DockerSteps["1. Clone repo
    2. Build Docker image
    3. Run container
    4. Mount volume for output"]
    
    DockerCompose --> ComposeSteps["1. Clone repo
    2. Run 'make setup'
    3. Run 'make run'"]
    
    PythonSteps --> Usage["Osintgram
    Ready for Use"]
    DockerSteps --> Usage
    ComposeSteps --> Usage
```

Sources: [README.md:57-172](). [Dockerfile:1-27](). [Makefile:1-40]()

## Method 1: Local Python Installation

This method involves installing Osintgram directly on your system using Python.

### Steps:

1. **Clone the repository**
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   ```

3. **Activate the virtual environment**
   - On Windows (PowerShell): `.\venv\Scripts\activate.ps1`
   - On Linux/macOS/Git Bash: `source venv/bin/activate`

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Configure credentials**
   Create or edit `config/credentials.ini` with your Instagram login details:
   ```ini
   [Credentials]
   username = your_instagram_username
   password = your_instagram_password
   ```

6. **Run Osintgram**
   - Interactive mode: `python3 main.py <target_username>`
   - Direct command execution: `python3 main.py <target_username> --command <command_name>`

Sources: [README.md:57-85](). [requirements.txt:1-7]()

## Method 2: Docker Installation

Using Docker provides an isolated environment to run Osintgram without affecting your local system.

### Steps:

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Configure credentials**
   Create or edit `config/credentials.ini` with your Instagram login details.

3. **Build the Docker image**
   ```bash
   docker build -t osintgram .
   ```

4. **Run the container**
   ```bash
   docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target_username>
   ```

### Key Docker Run Options:

| Option | Purpose |
|--------|---------|
| `--rm` | Removes the container after execution to prevent clutter |
| `-i` | Enables interactive mode for command input |
| `-t` | Allocates a pseudo-TTY for colored output |
| `-v "$PWD/output:/home/osintgram/output"` | Mounts the local output directory to the container |

Sources: [README.md:90-125](). [Dockerfile:1-27]()

## Method 3: Docker Compose with Makefile

This method simplifies the Docker setup process using Docker Compose and make commands.

```mermaid
flowchart TD
    Start["Docker Compose Setup"]
    Setup["make setup"]
    Run["make run"]
    Dev["make build-run-testing"]
    Clean["make cleanup-testing"]
    
    Start --> Setup
    Setup --> Run
    
    subgraph "Development Workflow"
        Setup --> Dev
        Dev --> Clean
    end
    
    Run --> Usage["Osintgram Running"]
    Clean --> Done["Container Removed"]
```

### Steps:

1. **Clone the repository** (if you haven't already)
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Run the setup command** to configure credentials
   ```bash
   make setup
   ```
   This will prompt you for your Instagram username and password.

3. **Run Osintgram**
   ```bash
   make run
   ```
   This will build the Docker container, prompt for a target username, and run Osintgram.

### Additional Makefile Commands:

| Command | Description |
|---------|-------------|
| `make setup` | Interactive setup for Instagram credentials |
| `make run` | Builds and runs Osintgram in a container |
| `make build-run-testing` | Builds and runs a container for development/testing |
| `make cleanup-testing` | Removes the testing container |

Sources: [README.md:126-153](). [Makefile:1-40]()

## Configuration Details

Regardless of installation method, Osintgram requires proper configuration to function correctly.

### Credential Configuration

The `config/credentials.ini` file stores your Instagram login information:

```ini
[Credentials]
username = your_instagram_username
password = your_instagram_password
```

### Output Configuration

Osintgram creates an `output` directory to store downloaded media and data files. When using Docker, this directory is mounted to the container using volume mapping.

```mermaid
flowchart LR
    Config["Configuration Files"]
    Creds["credentials.ini"]
    Settings["settings.json"]
    
    User["User Input"]
    
    Osintgram["Osintgram Core"]
    
    Output["Output Directory"]
    Media["Downloaded Media"]
    Data["Data Files"]
    
    Config --> Creds
    Config --> Settings
    
    Creds --> Osintgram
    Settings --> Osintgram
    User --> Osintgram
    
    Osintgram --> Output
    Output --> Media
    Output --> Data
```

Sources: [README.md:77-79](). [Dockerfile:22-24]()

## Troubleshooting Common Installation Issues

### Virtual Environment Issues
If you have trouble with the virtual environment:
- Ensure you have Python 3.9+ installed
- Try creating the virtual environment with `python -m venv venv` instead of `python3`
- On Windows, you may need to run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` before activating

### Docker Issues
- Ensure Docker is properly installed and running with `docker --version`
- If you get permission errors, you may need to run Docker commands with `sudo` or add your user to the Docker group

### Instagram Authentication Issues
- Ensure your credentials are correct in `config/credentials.ini`
- Instagram may sometimes require additional verification steps when logging in from a new device

## Version Control and Updates

To update Osintgram to the latest stable version:

```bash
git checkout master
git pull origin master
```

For the development version with the latest features:

```bash
git checkout development
git pull origin development
```

If using Docker, rebuild your image after updating:

```bash
docker build -t osintgram .
```

Sources: [README.md:155-172]()

## Next Steps

After installation, refer to the [Features and Commands](#5) documentation to learn how to use Osintgram effectively.

For information about the system architecture and components, see [Architecture](#3).

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/settings.json](config/settings.json)
- [main.py](main.py)
- [src/Osintgram.py](src/Osintgram.py)

</details>



This document provides a high-level overview of the Osintgram system architecture, explaining the key components and their interactions. For information about installation procedures, see [Installation and Setup](#2), and for detailed explanation of core components, see [Core Components](#4).

## System Overview

Osintgram is an OSINT (Open Source Intelligence) tool designed to collect and analyze data from Instagram profiles. The architecture follows a modular approach with a clear separation between the user interface, core functionality, and output handling.

### Overall System Architecture

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"] --> CLI["Command Line Interface<br>main.py"]
    end
    
    subgraph "Core Components"
        CLI --> OsintgramCore["Osintgram Core<br>src/Osintgram.py"]
        Config["Configuration<br>credentials.ini<br>settings.json"] --> OsintgramCore
    end
    
    subgraph "External Services"
        OsintgramCore --> Instagram["Instagram API"]
        OsintgramCore --> Geolocation["Geolocation Services<br>Nominatim"]
    end
    
    subgraph "Output System"
        OsintgramCore --> Console["Console Output"]
        OsintgramCore --> FileOutput["Text Files"]
        OsintgramCore --> JsonOutput["JSON Files"]
        OsintgramCore --> MediaOutput["Downloaded Media"]
    end
```

Sources: [src/Osintgram.py:23-36](), [main.py:108-121]()

## Core Components

### 1. Command Line Interface

The CLI serves as the entry point to Osintgram, implemented in `main.py`. It provides:

- Command parsing using argparse
- Interactive command shell with tab completion
- Command mapping to corresponding Osintgram methods

```mermaid
classDiagram
    class Main {
        +commands: dict
        +printlogo()
        +cmdlist()
        +signal_handler()
        +completer(text, state)
        +_quit()
    }
    
    class ArgParser {
        +id: str
        +cookies: bool
        +json: bool
        +file: bool
        +command: str
        +output: str
    }
    
    Main --> ArgParser: uses
    Main --> Osintgram: creates and calls
```

The CLI maps user commands to specific methods in the Osintgram class through a command dictionary:

```
commands = {
    'followers': api.get_followers,
    'followings': api.get_followings,
    'info': api.get_user_info,
    ...
}
```

Sources: [main.py:108-121](), [main.py:125-153]()

### 2. Osintgram Core

The `Osintgram` class (`src/Osintgram.py`) is the central component that handles:

- Authentication with Instagram API
- Data retrieval and processing
- Output formatting and storage

```mermaid
classDiagram
    class Osintgram {
        -api: AppClient
        -target_id: str
        -is_private: bool
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
        +setTarget(target)
        +data_retrieval_methods()
        +output_methods()
    }
    
    class AppClient {
        +username_info()
        +user_feed()
        +user_followers()
        +user_following()
        +media_comments()
        +user_reel_media()
    }
    
    class Config {
        +getUsername()
        +getPassword()
    }
    
    Osintgram --> AppClient: uses
    Osintgram --> Config: uses
```

The Osintgram class provides numerous methods for different types of data retrieval:
- User information (`get_user_info()`)
- Network analysis (`get_followers()`, `get_followings()`)
- Content analysis (`get_captions()`, `get_hashtags()`)
- Media retrieval (`get_user_photo()`, `get_user_stories()`)
- Location data (`get_addrs()`)

Sources: [src/Osintgram.py:23-1172]()

### 3. Configuration System

Osintgram uses two main configuration files:

1. **`credentials.ini`**: Stores Instagram username and password
2. **`settings.json`**: Stores session tokens and cookies for persistent logins

The system handles authentication by:
1. Checking for existing settings in `settings.json`
2. Reusing authentication if available
3. Performing new login if settings expired or don't exist
4. Saving new session tokens after successful login

Sources: [src/Osintgram.py:1098-1154](), [.gitignore:6-7]()

## Data Flow

The following diagram illustrates how data flows through the Osintgram system:

```mermaid
flowchart TD
    User["User"] -->|"Command (e.g., followers)"| CLI[main.py]
    CLI -->|"Authentication request"| Auth[Login Process]
    Auth -->|"Credentials"| CredFile["credentials.ini"]
    Auth -->|"Session data"| Settings["settings.json"]
    Auth -->|"API client"| Osintgram["Osintgram class"]
    
    CLI -->|"Command execution"| Osintgram
    Osintgram -->|"API requests"| Instagram["Instagram API"]
    Instagram -->|"Raw data"| Osintgram
    
    Osintgram -->|"Process data"| Output["Output Handler"]
    
    Output -->|"Display"| Console["Console output<br>(PrettyTable format)"]
    Output -->|"writeFile=True"| Files["Text files<br>(output/target_command.txt)"]
    Output -->|"jsonDump=True"| JSON["JSON files<br>(output/target_command.json)"]
    Output -->|"Media commands"| Media["Media files<br>(output/target_*.jpg/mp4)"]
```

The key data flow steps are:

1. **Command Input**: User enters a command via CLI
2. **Authentication**: System authenticates with Instagram API
3. **Target Selection**: Sets the target Instagram user
4. **Data Retrieval**: Makes API requests to fetch requested data
5. **Data Processing**: Processes and formats the retrieved data
6. **Output Handling**: Displays results and/or saves to files based on settings

Sources: [src/Osintgram.py:38-50](), [src/Osintgram.py:1074-1096](), [main.py:187-193]()

## Command Execution Flow

The following diagram details how commands are processed from user input to execution:

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant Osintgram as Osintgram.py
    participant API as Instagram API
    
    User->>Main: Run a command (e.g., "followers")
    Main->>Main: Look up command in dictionary
    Main->>Osintgram: Call corresponding method
    Osintgram->>Osintgram: Check if private profile
    Osintgram->>API: Make API request
    API->>Osintgram: Return data
    Osintgram->>Osintgram: Process data
    
    alt writeFile is True
        Osintgram->>Osintgram: Write to text file
    end
    
    alt jsonDump is True
        Osintgram->>Osintgram: Export to JSON
    end
    
    Osintgram->>User: Display result to console
```

Sources: [main.py:167-201](), [src/Osintgram.py:314-378]()

## Output System

Osintgram offers three primary output methods:

1. **Console Output**: Formatted tables using PrettyTable
2. **Text Files**: Saved in `output/<target>_<command>.txt`
3. **JSON Files**: Structured data in `output/<target>_<command>.json`

Users can toggle these options during runtime with commands:
- `FILE=y/n`: Enable/disable text file output
- `JSON=y/n`: Enable/disable JSON file output

Downloaded media (photos, profile pictures, stories) are saved in the target's output directory.

Sources: [src/Osintgram.py:165-169](), [src/Osintgram.py:172-175](), [main.py:23-27]()

## Integration with External Services

### Instagram API Integration

Osintgram uses the `instagram_private_api` library to interact with Instagram's private API. The integration handles:

- Authentication and session management
- API rate limiting and error handling
- Data retrieval for various Instagram entities

```mermaid
graph TD
    Osintgram["Osintgram Class"] --> AppClient["AppClient<br>(instagram_private_api)"]
    AppClient --> APIRequests["Instagram API Endpoints"]
    
    APIRequests --> UserInfo["User Information"]
    APIRequests --> MediaFeed["User Media Feed"]
    APIRequests --> Followers["Followers List"]
    APIRequests --> Following["Following List"]
    APIRequests --> Comments["Media Comments"]
    APIRequests --> Stories["User Stories"]
```

### Geolocation Services

For geographical data analysis, Osintgram utilizes the Nominatim geolocation service through the `geopy` library. This allows:

- Converting coordinates from Instagram posts to addresses
- Displaying location history of the target user

Sources: [src/Osintgram.py:13-15](), [src/Osintgram.py:26](), [src/Osintgram.py:114-179]()

## Error Handling

Osintgram implements several error handling mechanisms:

1. **Private Profile Detection**: Checks if a profile is private before attempting to access data
2. **API Error Handling**: Catches and processes various Instagram API errors
3. **Session Management**: Handles expired sessions with automatic re-login
4. **User Input Validation**: Validates user inputs to prevent errors

Sources: [src/Osintgram.py:1162-1171](), [src/Osintgram.py:584-588](), [src/Osintgram.py:1120-1137]()

## Deployment Architecture

Osintgram supports multiple deployment options:

```mermaid
graph TD
    subgraph "Deployment Options"
        Local["Local Python<br>Installation"]
        Docker["Docker<br>Container"]
        DockerCompose["Docker Compose<br>Deployment"]
    end
    
    Local -->|"Run directly"| Python["python3 main.py"]
    Docker -->|"Build & run"| DockerRun["docker run"]
    DockerCompose -->|"Use Makefile"| Compose["docker-compose"]
    
    Python --> Osintgram["Osintgram Application"]
    DockerRun --> Osintgram
    Compose --> Osintgram
```

For detailed deployment instructions, see [Deployment](#7).

Sources: [.gitignore:5]()

## Summary

The Osintgram architecture follows these key principles:

1. **Modularity**: Clear separation between UI, core functionality, and output
2. **Command-based Design**: Extensible command system for easy feature addition
3. **Flexible Output**: Multiple output formats for different use cases
4. **Session Persistence**: Efficient Instagram API usage with session management
5. **Multiple Deployment Options**: Support for various deployment scenarios

This design allows for both interactive use and integration into larger OSINT workflows.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/Osintgram.py](src/Osintgram.py)

</details>



This document provides a detailed overview of the core components that form the foundation of Osintgram. These components work together to enable Instagram Open Source Intelligence (OSINT) gathering. For installation instructions, see [Installation and Setup](#2), and for specific features and commands, see [Features and Commands](#5).

## Core Architecture Overview

The Osintgram system consists of the following core components:

1. **Osintgram Class** - The central engine that powers all intelligence gathering operations
2. **Command-Line Interface** - The user interaction layer that accepts commands and displays results
3. **Configuration System** - Manages credentials, settings, and session persistence

These components form a modular architecture that allows for extensible OSINT operations on Instagram targets.

```mermaid
classDiagram
    class Main {
        +commands: dict
        +api: Osintgram
        +printlogo()
        +cmdlist()
        +completer(text, state)
        +run()
    }
    
    class Osintgram {
        -api: Client
        -target_id: str
        -is_private: bool
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
        +setTarget(target)
        +get_user_info()
        +get_followers()
        +get_followings()
        +get_hashtags()
        ... and other methods
    }
    
    class Config {
        +getUsername()
        +getPassword()
        +readCredentials()
    }
    
    class PrintColors {
        +BLACK, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE
        +printout(text, colour)
    }

    Main --> Osintgram : creates and uses
    Osintgram --> Config : uses for credentials
    Osintgram --> PrintColors : uses for output formatting
```

Sources: [main.py:121-122](), [src/Osintgram.py:23-36]()

## Component Interactions Flow

The following diagram illustrates how commands flow through the Osintgram system:

```mermaid
flowchart TD
    User["User Input"] --> Main["main.py\nCLI Interface"]
    Main --> CommandParser["Command Parser\nand Dispatcher"]
    CommandParser --> OsintgramMethods["Osintgram Methods\n(API Operations)"]
    OsintgramMethods --> InstagramAPI["Instagram API"]
    InstagramAPI --> OsintgramMethods
    OsintgramMethods --> ResultProcessing["Result Processing"]
    ResultProcessing --> OutputHandler["Output Handler"]
    OutputHandler --> ConsoleOutput["Console Output"]
    OutputHandler --> FileOutput["File Output\n(when enabled)"]
    OutputHandler --> JSONOutput["JSON Output\n(when enabled)"]
    Config["Configuration\n(credentials.ini/settings.json)"] --> OsintgramMethods
```

Sources: [main.py:168-201](), [src/Osintgram.py:37-50]()

## 1. Osintgram Class

The `Osintgram` class is the core engine that handles all Instagram OSINT operations. It connects to the Instagram API, processes data, and generates output.

### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `api` | `Client` | Instagram Private API client instance |
| `target_id` | `str` | ID of the target Instagram user |
| `is_private` | `bool` | Whether target profile is private |
| `writeFile` | `bool` | Flag to enable saving output to text files |
| `jsonDump` | `bool` | Flag to enable exporting data as JSON |
| `output_dir` | `str` | Directory for saving output files |

### Core Methods

The class implements numerous methods for different OSINT operations:

- **Authentication and Setup**
  - `login(u, p)`: Handles authentication with Instagram
  - `setTarget(target)`: Sets the target for intelligence gathering
  - `check_private_profile()`: Verifies if target profile is accessible
  
- **Data Collection Methods**
  - `get_user_info()`: Basic profile information
  - `get_followers()`: List of target's followers
  - `get_followings()`: List of accounts the target follows
  - `get_hashtags()`: Hashtags used by the target
  - `get_user_photo()`: Downloads target's photos
  - `get_user_stories()`: Downloads target's stories
  - `get_people_who_commented()`: Identifies commenters
  - `get_people_who_tagged()`: Identifies users who tagged the target

- **Utility Methods**
  - `__get_feed__()`: Internal method to retrieve the user's feed
  - `set_write_file(flag)`: Toggles file output
  - `set_json_dump(flag)`: Toggles JSON export

Sources: [src/Osintgram.py:23-1667]()

## 2. Command-Line Interface

The Command-Line Interface (CLI) is implemented in `main.py` and serves as the entry point for user interaction. It handles command parsing, tab completion, and dispatches commands to the appropriate methods in the Osintgram class.

### Components of the CLI

1. **Argument Parser**: Uses Python's `argparse` to process command-line arguments:
   - Target username (required)
   - Output options (file, JSON)
   - Single command mode
   - Output directory for media

2. **Command Dictionary**: Maps command strings to methods in the Osintgram class:

```python
commands = {
    'list':         cmdlist,
    'help':         cmdlist,
    'followers':    api.get_followers,
    'followings':   api.get_followings,
    'info':         api.get_user_info,
    'photos':       api.get_user_photo,
    # ... and many more
}
```

3. **Command Loop**: Continuously accepts and processes user input until exit command is given

4. **Tab Completion**: Provides command auto-completion using either `gnureadline` or `pyreadline` (platform dependent)

### Command Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command-Line Interface\n(main.py)"
    participant Commands as "Command Dictionary\n(commands)"
    participant Osintgram as "Osintgram Class\n(src/Osintgram.py)"
    participant Instagram as "Instagram API"
    
    User->>CLI: Enter command
    CLI->>Commands: Look up command
    alt Command exists
        Commands->>Osintgram: Call corresponding method
        Osintgram->>Instagram: Make API requests
        Instagram-->>Osintgram: Return data
        Osintgram-->>CLI: Process and format results
        CLI-->>User: Display output
    else Command is output toggle
        CLI->>Osintgram: Toggle output settings
        Osintgram-->>CLI: Confirm settings change
        CLI-->>User: Display confirmation
    else Unknown command
        CLI-->>User: Display error message
    end
```

Sources: [main.py:108-201](), [main.py:125-153]()

## 3. Configuration System

The Configuration System manages credentials, settings, and persistent session data across executions.

### Components

1. **Credentials Management**:
   - Stores Instagram credentials in `credentials.ini`
   - Provides methods to retrieve credentials securely
   - Used during login process

2. **Session Persistence**:
   - Saves authenticated session in `settings.json`
   - Allows reuse of session to minimize login frequency 
   - Handles session expiration and renewal

3. **Output Configuration**:
   - Controls file output settings (enabled/disabled)
   - Controls JSON export settings (enabled/disabled)
   - Manages output directory for files and media

### Configuration Flow

```mermaid
flowchart TD
    Start["Program Start"] --> CheckSettings["Check for\nExisting Settings"]
    CheckSettings --> ConfigExists{"settings.json\nexists?"}
    
    ConfigExists -- Yes --> LoadConfig["Load Cached\nSettings"]
    ConfigExists -- No --> NewConfig["Create New\nAuthentication"]
    
    LoadConfig --> TryLogin["Attempt Login\nwith Cached Session"]
    TryLogin --> SessionValid{"Session\nValid?"}
    
    SessionValid -- Yes --> UseSession["Use Existing\nSession"]
    SessionValid -- No --> RenewSession["Perform New\nAuthentication"]
    
    NewConfig --> GetCreds["Get Credentials\nfrom credentials.ini"]
    RenewSession --> GetCreds
    GetCreds --> PerformLogin["Perform Login"]
    
    PerformLogin --> SaveSession["Save Session\nto settings.json"]
    SaveSession --> UseSession
    
    UseSession --> Ready["System Ready"]
```

Sources: [src/Osintgram.py:1098-1154](), [src/Osintgram.py:40-42](), [src/Osintgram.py:1158-1171]()

## Component Data Flow

The following diagram illustrates how data flows through the core components during a typical operation:

```mermaid
flowchart TD
    UserInput["User Command\nInput"] --> CommandParser["Command Parser\n(main.py)"]
    CommandParser --> OsintgramMethod["Osintgram Method\n(e.g., get_followers)"]
    
    OsintgramMethod --> PrivateCheck{"Check if\nProfile Private"}
    PrivateCheck -- Private --> FollowPrompt["Prompt User to\nSend Follow Request"]
    PrivateCheck -- Public or Following --> APIRequest["Make API\nRequest"]
    
    APIRequest --> DataProcessing["Process Raw\nData"]
    DataProcessing --> OutputFormat["Format for\nDisplay"]
    
    OutputFormat --> ConsoleOutput["Console Output"]
    
    WriteFlag{"writeFile\nenabled?"} -- Yes --> FileOutput["Write to\nText File"]
    WriteFlag -- No --> SkipFile["Skip File\nOutput"]
    
    JSONFlag{"jsonDump\nenabled?"} -- Yes --> JSONOutput["Export to\nJSON File"]
    JSONFlag -- No --> SkipJSON["Skip JSON\nExport"]
    
    OutputFormat --> WriteFlag
    OutputFormat --> JSONFlag
```

Sources: [src/Osintgram.py:314-376](), [src/Osintgram.py:1074-1096](), [main.py:185-194]()

## Core Components in the Codebase

The core components are primarily implemented in the following files:

1. **main.py**: Entry point, CLI, command handling, and argument parsing
2. **src/Osintgram.py**: Main class implementing all OSINT operations
3. **src/config.py**: Handles credentials and configuration (imported by Osintgram.py)
4. **src/printcolors.py**: Utility for colored terminal output
5. **config/credentials.ini**: Stores Instagram authentication credentials
6. **config/settings.json**: Stores persistent session data

These components work together to form a modular, extensible system for Instagram OSINT operations, with clear separation of concerns between user interaction, data processing, and output handling.

---

# Page: Osintgram Class

# Osintgram Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Osintgram.py](src/Osintgram.py)

</details>



## Purpose and Overview

The Osintgram class is the core component of the Osintgram tool that handles interactions with the Instagram private API. It provides functionality to retrieve and analyze Instagram data related to target profiles, including user information, followers, followings, media, location data, and more. This class is responsible for authentication, data retrieval, processing, and output formatting.

For information about how to interact with the Osintgram class through the command-line interface, see [Command-Line Interface](#4.2).

Sources: [src/Osintgram.py:23-26]()

## Class Structure

```mermaid
classDiagram
    class Osintgram {
        -api: Client
        -target_id: str
        -is_private: bool
        -following: bool
        -target: str
        -writeFile: bool
        -jsonDump: bool
        -cli_mode: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
        +setTarget(target)
        +login(u, p)
        +get_user_info()
        +get_followers()
        +get_followings()
        +get_user_photo()
        +get_user_stories()
        +get_hashtags()
        +get_addrs()
        +get_captions()
        +check_private_profile()
    }
```

The Osintgram class contains several attributes to maintain state and numerous methods to perform various OSINT operations against a target Instagram profile.

Sources: [src/Osintgram.py:23-36]()

## Initialization and Setup

### Constructor

The Osintgram class is initialized with the following parameters:

```python
def __init__(self, target, is_file, is_json, is_cli, output_dir, clear_cookies)
```

- `target`: Instagram username to target
- `is_file`: Flag to enable writing results to text files
- `is_json`: Flag to enable exporting results to JSON files
- `is_cli`: Flag to indicate CLI mode operation
- `output_dir`: Directory where output files will be saved
- `clear_cookies`: Flag to clear cached authentication cookies

During initialization, the class:
1. Sets the output directory
2. Retrieves Instagram credentials from configuration
3. Clears cookies if specified
4. Logs in to Instagram API
5. Sets the target and creates output directory structure for the target

Sources: [src/Osintgram.py:38-49]()

### Target Setting

```mermaid
flowchart TD
    A["setTarget(target)"] --> B["Get user info via API"]
    B --> C["Store target_id"]
    C --> D["Check if profile is private"]
    D --> E["Check if currently following"]
    E --> F["Print target banner"]
    F --> G["Create output directory for target"]
```

The `setTarget` method:
1. Stores the target username
2. Retrieves the target's user ID and privacy status
3. Checks if the authenticated user is following the target
4. Displays target information
5. Creates an output directory specific to the target

Sources: [src/Osintgram.py:55-63]()

## Authentication

```mermaid
flowchart TD
    A["login(username, password)"] --> B{"Settings file exists?"}
    B -- "No" --> C["Create new API client with direct authentication"]
    B -- "Yes" --> D["Load cached settings"]
    D --> E["Create API client with cached settings"]
    C --> F["Save authentication settings"]
    E -- "Authentication expired" --> C
    E -- "Success" --> G["Return authenticated client"]
    F --> G
```

The authentication process involves:
1. Checking for cached authentication in `settings.json`
2. Reusing cached authentication when available
3. Handling authentication expiration with re-login
4. Handling API errors and challenges
5. Saving authentication data for future use

Sources: [src/Osintgram.py:1098-1137](), [src/Osintgram.py:1150-1154]()

## Data Retrieval Methods

The Osintgram class contains several private methods to retrieve data from the Instagram API:

### Feed Retrieval

The `__get_feed__` method retrieves the target user's feed posts using pagination to collect all available posts.

```python
def __get_feed__(self):
    data = []
    result = self.api.user_feed(str(self.target_id))
    data.extend(result.get('items', []))
    next_max_id = result.get('next_max_id')
    while next_max_id:
        results = self.api.user_feed(str(self.target_id), max_id=next_max_id)
        data.extend(results.get('items', []))
        next_max_id = results.get('next_max_id')
    return data
```

Sources: [src/Osintgram.py:65-77]()

### Comments Retrieval

The `__get_comments__` method retrieves all comments for a specific media post using pagination.

Sources: [src/Osintgram.py:79-91]()

## Core Functionality

The Osintgram class provides numerous methods to collect different types of information about a target. These methods generally follow a similar pattern:

```mermaid
flowchart TD
    A["Method call"] --> B{"Is profile private?"}
    B -- "Yes" --> C["Show private profile message"]
    B -- "No" --> D["Retrieve data from API"]
    D --> E["Process and format data"]
    E --> F{"Write to file enabled?"}
    F -- "Yes" --> G["Save to text file"]
    F -- "No" --> H["Skip file output"]
    E --> I{"JSON dump enabled?"}
    I -- "Yes" --> J["Export to JSON file"]
    I -- "No" --> K["Skip JSON output"]
    E --> L["Display formatted output"]
```

### User Information

The `get_user_info()` method retrieves comprehensive information about the target user, including:
- User ID
- Full name
- Biography
- Follower and following counts
- Business account status
- Verification status
- Contact information (email, phone)
- Profile picture URL
- Connected Facebook page
- Location information

Sources: [src/Osintgram.py:510-588]()

### Follower and Following Collection

The `get_followers()` and `get_followings()` methods retrieve the list of followers and users followed by the target, respectively. Both methods:

1. Use pagination to retrieve all users
2. Format data in a PrettyTable for display
3. Write results to files if enabled
4. Export to JSON if enabled

Sources: [src/Osintgram.py:314-378](), [src/Osintgram.py:380-443]()

### Media Retrieval

Several methods handle media retrieval:

- `get_user_photo()`: Downloads photos from the target's feed
- `get_user_propic()`: Downloads the target's profile picture
- `get_user_stories()`: Downloads the target's active stories
- `get_media_type()`: Analyzes the types of media (photos vs videos) posted by the target

Sources: [src/Osintgram.py:847-916](), [src/Osintgram.py:917-945](), [src/Osintgram.py:946-974](), [src/Osintgram.py:623-669]()

### Location Data

The `get_addrs()` method extracts location information from the target's posts:

1. Retrieves the target's feed
2. Collects latitude and longitude data
3. Uses geolocation to convert coordinates to addresses
4. Presents addresses with timestamps in a table

Sources: [src/Osintgram.py:114-179]()

### Hashtag Analysis

The `get_hashtags()` method analyzes hashtags used by the target:

1. Retrieves all posts
2. Extracts hashtags from captions
3. Counts frequency of each hashtag
4. Sorts hashtags by frequency

Sources: [src/Osintgram.py:445-508]()

### Interaction Analysis

The class provides methods to analyze user interactions:

- `get_people_who_commented()`: Lists users who commented on target's posts
- `get_people_who_tagged()`: Lists users who tagged the target
- `get_people_tagged_by_user()`: Lists users tagged by the target
- `get_comment_data()`: Retrieves all comments with details

Sources: [src/Osintgram.py:671-727](), [src/Osintgram.py:729-795](), [src/Osintgram.py:975-1046](), [src/Osintgram.py:272-311]()

### Contact Information Collection

Several methods specialize in retrieving contact information:

- `get_fwersemail()`: Retrieves emails from target's followers
- `get_fwingsemail()`: Retrieves emails from users followed by target
- `get_fwersnumber()`: Retrieves phone numbers from target's followers
- `get_fwingsnumber()`: Retrieves phone numbers from users followed by target

Sources: [src/Osintgram.py:1173-1277](), [src/Osintgram.py:1279-1383](), [src/Osintgram.py:1491-1596](), [src/Osintgram.py:1385-1489]()

## Private Profile Handling

```mermaid
flowchart TD
    A["check_private_profile()"] --> B{"Is profile private?"}
    B -- "No" --> C["Return false (continue operation)"]
    B -- "Yes" --> D{"Is authenticated user following target?"}
    D -- "Yes" --> C
    D -- "No" --> E["Display private profile message"]
    E --> F["Prompt to send follow request"]
    F -- "Yes" --> G["Send follow request"]
    F -- "No" --> H["Return true (abort operation)"]
    G --> H
```

The `check_private_profile()` method:
1. Checks if the target profile is private and if the authenticated user is following it
2. If private and not following, displays a message and offers to send a follow request
3. Returns true if the operation should be aborted due to private profile restrictions

Sources: [src/Osintgram.py:1162-1171]()

## Output Management

The class provides comprehensive output management:

### Console Output

Most methods display formatted results in the console using:
- PrettyTable for tabular data
- Colored text via the PrintColors utility

### File Output

If enabled (`writeFile = True`), results are saved to text files in the target's output directory.

### JSON Export

If enabled (`jsonDump = True`), results are exported to JSON files for machine consumption.

Sources: [src/Osintgram.py:1074-1084](), [src/Osintgram.py:1086-1096]()

## Summary

The Osintgram class is the engine of the Osintgram tool, providing a comprehensive set of methods to:

1. Authenticate with Instagram's private API
2. Target specific Instagram profiles
3. Retrieve various types of data (user info, followers, media, etc.)
4. Process and format the retrieved data
5. Output the data to the console, text files, and JSON files
6. Handle private profiles and authentication challenges

This class is extensively used by the command-line interface to execute various OSINT commands against target Instagram profiles.

Sources: [src/Osintgram.py:23-1667]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [src/artwork.py](src/artwork.py)
- [src/printcolors.py](src/printcolors.py)

</details>



This document describes the Command-Line Interface (CLI) of Osintgram, which serves as the primary means for users to interact with the tool. The CLI provides both command-line arguments for initial configuration and an interactive shell for executing commands.

For information about the core Osintgram functionality that the CLI interacts with, see [Osintgram Class](#4.1).

## Overview

The Osintgram CLI is implemented in the main.py file, which serves as the entry point to the application. It provides two primary interaction modes:

1. **Command-line argument mode** - Configure the tool and optionally execute a single command
2. **Interactive shell mode** - Run multiple commands within a session with tab completion support

```mermaid
flowchart TD
    User["User"] -->|"Executes"| MainPy["main.py"]
    MainPy -->|"Parses arguments"| ArgParse["ArgumentParser"]
    ArgParse -->|"Creates instance"| OsintgramAPI["Osintgram API"]
    MainPy -->|"Two modes"| Modes["Execution Modes"]
    Modes --> SingleCmd["Single Command Mode\n-c/--command"]
    Modes --> Interactive["Interactive Shell Mode\n(Default)"]
    Interactive -->|"Processes"| CommandLoop["Command Processing Loop"]
    SingleCmd -->|"Executes"| Command["Specific Command"]
    CommandLoop -->|"Executes"| CommandDict["Commands Dictionary"]
    CommandDict -->|"Calls methods on"| OsintgramAPI
```

Sources: [main.py:108-121](), [main.py:168-201]()

## Command-Line Arguments

Osintgram accepts several command-line arguments for initial configuration:

| Argument | Short | Description |
|----------|-------|-------------|
| `id` | (positional) | Required. Instagram username to analyze |
| `--cookies` | `-C` | Clear previous cookies |
| `--json` | `-j` | Save commands output as JSON files |
| `--file` | `-f` | Save output to text files |
| `--command` | `-c` | Run in single command mode & execute provided command |
| `--output` | `-o` | Specify directory to store downloaded photos |

Example usage:
```
python main.py username -f -j -o ./output_folder
```

The argument parsing is handled using Python's `argparse` module, which creates a user-friendly help message and validates the input.

Sources: [main.py:108-118]()

## Command Dictionary

Osintgram implements a dictionary-based command dispatching system that maps command strings to their corresponding function implementations. When a user enters a command, the system looks up the command in this dictionary and executes the associated function.

```mermaid
classDiagram
    class CommandDictionary {
        "list" -> cmdlist()
        "help" -> cmdlist()
        "quit" -> _quit()
        "exit" -> _quit()
        "addrs" -> api.get_addrs()
        "cache" -> api.clear_cache()
        "captions" -> api.get_captions()
        "commentdata" -> api.get_comment_data()
        "comments" -> api.get_total_comments()
        ...additional commands...
    }
```

Sources: [main.py:125-153]()

## Interactive Shell

The interactive shell is the default mode of operation for Osintgram. It provides a command prompt where users can enter commands to be executed one at a time.

Key features of the interactive shell include:

1. **Tab Completion** - Pressing Tab will autocomplete commands
2. **Command History** - Navigate through previously entered commands using up/down arrows
3. **Signal Handling** - Gracefully handle Ctrl+C interruptions
4. **Special Settings Commands** - Configure output options directly from the shell

```mermaid
flowchart TD
    Start["Start Interactive Shell"] --> Logo["Display Logo\n(printlogo())"]
    Logo --> CommandPrompt["Display Command Prompt"]
    CommandPrompt -->|"User Input"| InputCmd["Read Command Input"]
    InputCmd --> LookupCmd["Look up in commands dictionary"]
    LookupCmd -->|"Command found"| ExecuteCmd["Execute Command Function"]
    LookupCmd -->|"Special command\n(FILE=y/n, JSON=y/n)"| ToggleSetting["Toggle Output Setting"]
    LookupCmd -->|"Command not found"| ErrorMsg["Display Error Message"]
    ExecuteCmd --> CommandPrompt
    ToggleSetting --> CommandPrompt
    ErrorMsg --> CommandPrompt
    CommandPrompt -->|"quit/exit"| End["End Program"]
```

Sources: [main.py:19-28](), [main.py:168-201]()

### Tab Completion Implementation

Osintgram implements tab completion using either the `gnureadline` library (on Unix systems) or `pyreadline` (on Windows). This provides a more user-friendly experience by helping users discover and enter commands more efficiently.

The tab completion is implemented using the `completer` function which matches the current input text with the available commands:

Sources: [main.py:88-93](), [main.py:101-106](), [main.py:157-162]()

### Signal Handling

The CLI implements signal handling to gracefully catch keyboard interrupts (Ctrl+C) and exit the program without abrupt termination:

Sources: [main.py:83-85](), [main.py:100](), [main.py:156]()

## Available Commands

The following commands are available in Osintgram's interactive shell:

| Command | Description |
|---------|-------------|
| `list` or `help` | Display list of all available commands |
| `FILE=y/n` | Enable/disable saving output to text files |
| `JSON=y/n` | Enable/disable exporting to JSON files |
| `addrs` | Get all registered addresses by target photos |
| `cache` | Clear cache of the tool |
| `captions` | Get target's photos captions |
| `commentdata` | Get a list of all the comments on the target's posts |
| `comments` | Get total comments of target's posts |
| `followers` | Get target followers |
| `followings` | Get users followed by target |
| `fwersemail` | Get email of target followers |
| `fwingsemail` | Get email of users followed by target |
| `fwersnumber` | Get phone number of target followers |
| `fwingsnumber` | Get phone number of users followed by target |
| `hashtags` | Get hashtags used by target |
| `info` | Get target info |
| `likes` | Get total likes of target's posts |
| `mediatype` | Get target's posts type (photo or video) |
| `photodes` | Get description of target's photos |
| `photos` | Download target's photos in output folder |
| `propic` | Download target's profile picture |
| `stories` | Download target's stories |
| `tagged` | Get list of users tagged by target |
| `target` | Set new target |
| `wcommented` | Get a list of user who commented target's photos |
| `wtagged` | Get a list of user who tagged target |
| `quit` or `exit` | Exit the program |

Sources: [main.py:30-80](), [main.py:125-153]()

## Command Processing Flow

The following diagram illustrates the complete flow of command processing in Osintgram, from user input to command execution:

```mermaid
sequenceDiagram
    participant User
    participant MainPy as "main.py"
    participant ArgParser as "ArgumentParser"
    participant OsintgramAPI as "Osintgram API"
    
    User->>MainPy: Execute with arguments
    MainPy->>ArgParser: Parse arguments
    ArgParser->>MainPy: Return parsed args
    MainPy->>OsintgramAPI: Initialize with args
    
    alt Single Command Mode (-c option)
        MainPy->>MainPy: Look up command in dictionary
        MainPy->>OsintgramAPI: Execute command method
        OsintgramAPI->>MainPy: Return results
        MainPy->>User: Display results
        MainPy->>User: Exit program
    else Interactive Shell Mode
        MainPy->>User: Display logo and help info
        loop Until exit command
            User->>MainPy: Enter command
            MainPy->>MainPy: Process command input
            alt Command is in dictionary
                MainPy->>OsintgramAPI: Execute command method
                OsintgramAPI->>MainPy: Return results
                MainPy->>User: Display results
            else Command is settings toggle (FILE=y/n, JSON=y/n)
                MainPy->>OsintgramAPI: Update settings
            else Unknown command
                MainPy->>User: Display "Unknown command"
            end
        end
    end
```

Sources: [main.py:108-121](), [main.py:168-201]()

## Output Handling

The Osintgram CLI provides colored console output using the `printcolors.py` module. It automatically detects terminal support for colors and adjusts output accordingly.

Two primary output settings can be toggled during runtime:

1. `FILE=y/n` - Enable/disable saving results to text files (format: `<target username>_<command>.txt`)
2. `JSON=y/n` - Enable/disable exporting results to JSON files (format: `<target username>_<command>.json`)

These settings can be provided as command-line arguments (`-f` and `-j` respectively) or changed during the interactive session.

Sources: [main.py:19-28](), [src/printcolors.py:1-26]()

## Integration with Core API

The CLI serves as a front-end for the Osintgram class, which contains the core functionality. All commands in the command dictionary map to methods in the Osintgram class.

```mermaid
classDiagram
    class MainPy {
        +printlogo()
        +cmdlist()
        +signal_handler()
        +completer()
        +_quit()
        +run()
    }
    
    class OsintgramAPI {
        -api: Client
        -target_id: str
        -is_private: bool
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +get_user_info()
        +get_followers()
        +get_followings()
        +get_hashtags()
        +get_user_photo()
        ...additional methods...
    }
    
    MainPy --> OsintgramAPI : creates and calls
```

Sources: [main.py:3](), [main.py:121](), [main.py:125-153]()

## Conclusion

The Command-Line Interface of Osintgram provides a flexible and user-friendly way to interact with the tool. It supports both one-off command execution and interactive sessions with features like tab completion. The CLI handles all user input, processes commands through a dictionary-based dispatch system, and delegates the actual functionality to the Osintgram class.

For information about the commands and their functionality, see [Features and Commands](#5).
For information about how output is formatted and saved, see [Output System](#6).

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/credentials.ini](config/credentials.ini)
- [config/settings.json](config/settings.json)

</details>



This page documents the configuration system of Osintgram, explaining how to set up credentials and configure operational settings to customize the tool's behavior. For information about command-line options and runtime parameters, see [Command-Line Interface](#4.2).

## Overview

Osintgram utilizes a dual-configuration approach with separate files for authentication credentials and operational settings. This separation provides better security by keeping sensitive login information isolated from general configuration settings.

```mermaid
flowchart TD
    subgraph "Configuration System"
        creds["credentials.ini
        (Authentication)"]
        settings["settings.json
        (Operational Settings)"]
    end
    
    creds -->|"Provides login info"| auth["Authentication Process"]
    settings -->|"Configures behavior"| osint["Osintgram Core"]
    
    auth --> osint
    osint --> output["Output Handling"]
```

Sources: [config/credentials.ini:1-3](), [config/settings.json:1-2](), [.gitignore:6-7]()

## Configuration Files

Osintgram uses two primary configuration files, both located in the `config/` directory:

| File | Purpose | Format | Required? |
|------|---------|--------|-----------|
| `credentials.ini` | Stores Instagram login credentials | INI | Yes |
| `settings.json` | Stores operational settings | JSON | No (uses defaults) |

Both files are excluded from version control in the `.gitignore` file for security reasons, ensuring that your personal credentials and settings are not accidentally committed to the repository.

Sources: [config/credentials.ini:1-3](), [config/settings.json:1-2](), [.gitignore:6-7]()

## Authentication Configuration

The `credentials.ini` file contains the Instagram account login details that Osintgram will use to access the Instagram API. This file must be configured before using the tool.

### Structure

The credentials file follows a standard INI format with a `[Credentials]` section containing two key properties:

```ini
[Credentials]
username = your_instagram_username
password = your_instagram_password
```

### Setup Process

1. Copy or rename the sample file `config/credentials.ini` 
2. Edit the file to add your Instagram username and password
3. Save the file in the same location

The file is loaded during the initialization of the Osintgram class and used to authenticate with Instagram's API.

Sources: [config/credentials.ini:1-3]()

## Operational Settings

The `settings.json` file stores operational configuration that controls how Osintgram behaves during execution. This file uses a JSON format for flexibility and extensibility.

### Structure

The settings file is a JSON object that can contain various configuration options:

```json
{
  "output_dir": "custom/path/to/output",
  "clear_cookies": false
}
```

### Default Settings

When the `settings.json` file is empty or missing, Osintgram uses default values for all operational settings:

| Setting | Default Value | Description |
|---------|---------------|-------------|
| `output_dir` | "output" | Directory where output files are saved |
| `clear_cookies` | false | Whether to clear authentication cookies between sessions |
| `FILE` | false | Whether to save output to text files |
| `JSON` | false | Whether to save output to JSON files |

Sources: [config/settings.json:1-2]()

## Configuration Loading Process

The configuration loading occurs at different stages of the application's execution:

```mermaid
sequenceDiagram
    participant "main.py" as Main
    participant "Osintgram" as Core
    participant "credentials.ini" as Creds
    participant "settings.json" as Settings
    participant "Instagram API" as API
    
    Main->>Core: Initialize Osintgram instance
    Core->>Settings: Load settings
    Core->>Creds: Read credentials
    Core->>API: Authenticate with credentials
    Note over Core: Store configuration in memory
    Main->>Core: Execute commands with configured settings
```

Sources: [config/credentials.ini:1-3](), [config/settings.json:1-2]()

## Runtime Configuration

In addition to file-based configuration, Osintgram allows certain settings to be modified at runtime through commands in the interactive shell:

```mermaid
flowchart LR
    subgraph "Runtime Configuration Commands"
        cmd1["FILE=y/n
        (Enable/disable text output)"]
        cmd2["JSON=y/n
        (Enable/disable JSON output)"]
    end
    
    cmd1 -->|"Updates setting"| runtime["Runtime Config State"]
    cmd2 -->|"Updates setting"| runtime
    
    runtime -->|"Affects"| output["Output Behavior"]
```

These runtime settings override the corresponding settings from the `settings.json` file for the current session only.

Sources: [.gitignore:6-7]()

## Configuration System Architecture

The following diagram illustrates how the configuration components integrate with the rest of the Osintgram system:

```mermaid
classDiagram
    class Osintgram {
        -api: Client
        -target_id: str
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
    }
    
    class ConfigLoader {
        +load_credentials()
        +load_settings()
    }
    
    class credentials_ini {
        +username: str
        +password: str
    }
    
    class settings_json {
        +output_dir: str
        +clear_cookies: bool
    }
    
    Osintgram --> ConfigLoader: uses
    ConfigLoader --> credentials_ini: reads
    ConfigLoader --> settings_json: reads
```

The Osintgram class initializes with configuration parameters that can be provided directly or loaded from the configuration files.

## Best Practices

1. **Credential Security**
   - Never commit your `credentials.ini` file to version control
   - Use a test account rather than your primary Instagram account
   - Consider using environment variables for credentials in production environments

2. **Configuration Management**
   - Make a backup of your configuration files before making changes
   - Use the default settings until you have a specific need to change them
   - Be aware that some settings (like output formats) can be changed at runtime

3. **Docker Considerations**
   - When using Docker, you'll need to ensure your configuration files are properly mounted or included in the container
   - For Docker deployments, see [Docker Deployment](#7.2) for specific instructions

Sources: [.gitignore:6-7](), [config/credentials.ini:1-3](), [config/settings.json:1-2]()

## Troubleshooting

If you encounter configuration-related issues:

1. Verify both configuration files exist in the correct location
2. Check that your `credentials.ini` file contains valid Instagram credentials
3. Ensure the JSON syntax in `settings.json` is valid if you've made manual changes
4. Check file permissions to ensure the application can read the configuration files
5. For authentication issues, try clearing cookies by setting `clear_cookies` to `true`

---

# Page: Features and Commands

# Features and Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/COMMANDS.md](doc/COMMANDS.md)
- [main.py](main.py)
- [src/Osintgram.py](src/Osintgram.py)

</details>



This page provides a comprehensive guide to the command-line features and commands available in Osintgram. Osintgram is an OSINT (Open Source Intelligence) tool designed to collect and analyze data from Instagram profiles through a command-line interface. For information about installation and setup, see [Installation and Setup](#2).

## Overview of Features

Osintgram offers a wide range of features for Instagram reconnaissance, organized into several functional categories:

```mermaid
flowchart TD
    User["User"] --> CLI["Osintgram CLI"]
    
    CLI --> UserInfo["User Information<br>Commands"]
    CLI --> SocialAnalysis["Social Network<br>Analysis Commands"]
    CLI --> MediaAnalysis["Media Analysis<br>Commands"]
    CLI --> UserInteractions["User Interaction<br>Commands"]
    CLI --> LocationData["Location Data<br>Commands"]
    CLI --> ConfigSettings["Configuration<br>Settings"]
    
    UserInfo --> InfoFeatures["- Basic account info<br>- Profile picture"]
    SocialAnalysis --> SocialFeatures["- Followers/Followings<br>- Emails/Phone numbers"]
    MediaAnalysis --> MediaFeatures["- Download photos/stories<br>- Analyze captions/hashtags"]
    UserInteractions --> InteractionFeatures["- Comments analysis<br>- Tagged users"]
    LocationData --> LocationFeatures["- Location extraction<br>- GPS data"]
    ConfigSettings --> ConfigFeatures["- File output<br>- JSON export"]
```

Sources: [main.py:30-80](), [src/Osintgram.py:22-1667]()

## Command Categories

Osintgram's commands are organized into functional categories based on the type of information they retrieve or the actions they perform.

### User Information Commands

These commands provide basic information about the target Instagram account:

| Command | Description |
|---------|-------------|
| `info` | Displays comprehensive profile information including ID, full name, biography, follower count, etc. |
| `propic` | Downloads the target's profile picture in high resolution |

Sources: [src/Osintgram.py:510-586](), [src/Osintgram.py:917-944]()

### Social Network Analysis Commands

These commands allow analysis of the target's social connections:

| Command | Description |
|---------|-------------|
| `followers` | Lists users who follow the target |
| `followings` | Lists users whom the target follows |
| `fwersemail` | Extracts email addresses of the target's followers |
| `fwingsemail` | Extracts email addresses of users the target follows |
| `fwersnumber` | Extracts phone numbers of the target's followers |
| `fwingsnumber` | Extracts phone numbers of users the target follows |

Sources: [src/Osintgram.py:314-443](), [src/Osintgram.py:1173-1596]()

### Media Analysis Commands

These commands retrieve and analyze the target's media content:

| Command | Description |
|---------|-------------|
| `photos` | Downloads photos from the target's profile |
| `stories` | Downloads the target's Instagram stories |
| `captions` | Extracts photo captions from the target's posts |
| `hashtags` | Lists hashtags used by the target |
| `mediatype` | Analyzes media types (photos vs. videos) posted by the target |
| `photodes` | Gets descriptions of target's photos |

Sources: [src/Osintgram.py:181-236](), [src/Osintgram.py:445-508](), [src/Osintgram.py:623-669](), [src/Osintgram.py:797-845](), [src/Osintgram.py:847-915](), [src/Osintgram.py:946-973]()

### User Interaction Commands

These commands analyze interactions between the target and other users:

| Command | Description |
|---------|-------------|
| `wcommented` | Lists users who commented on the target's posts |
| `wtagged` | Lists users who tagged the target in their posts |
| `tagged` | Lists users tagged by the target in their posts |
| `comments` | Shows the total number of comments on the target's posts |
| `commentdata` | Gets comprehensive data about comments on target's posts |
| `likes` | Shows the total number of likes on the target's posts |

Sources: [src/Osintgram.py:239-271](), [src/Osintgram.py:272-312](), [src/Osintgram.py:590-621](), [src/Osintgram.py:671-727](), [src/Osintgram.py:729-795](), [src/Osintgram.py:975-1046](), [src/Osintgram.py:1598-1656]()

### Location Data Commands

These commands extract location information from the target's posts:

| Command | Description |
|---------|-------------|
| `addrs` | Extracts location data (GPS coordinates and addresses) from the target's posts |

Sources: [src/Osintgram.py:114-179]()

### Configuration Commands

These commands control the tool's behavior and output preferences:

| Command | Description |
|---------|-------------|
| `FILE=y/n` | Enables/disables saving results to text files |
| `JSON=y/n` | Enables/disables exporting results to JSON files |
| `target` | Changes the current target Instagram account |
| `cache` | Clears the tool's cache and cookies |
| `list` or `help` | Displays a list of available commands |
| `exit` or `quit` | Exits the application |

Sources: [main.py:19-27](), [main.py:125-153](), [src/Osintgram.py:108-112](), [src/Osintgram.py:1074-1096](), [src/Osintgram.py:1658-1666]()

## Command Execution Flow

When you execute a command in Osintgram, it follows this general workflow:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "main.py (CLI)"
    participant OG as "Osintgram Class"
    participant Instagram as "Instagram API"
    participant Output as "Output System"
    
    User->>CLI: Enters command
    CLI->>OG: Calls corresponding method
    OG->>Instagram: Makes API request(s)
    Instagram-->>OG: Returns data
    OG->>OG: Processes data
    
    alt Output to console
        OG->>Output: Formats for console display
        Output-->>User: Displays results
    end
    
    alt FILE=y enabled
        OG->>Output: Creates TXT file
        Output-->>User: Saves to output directory
    end
    
    alt JSON=y enabled
        OG->>Output: Creates JSON file
        Output-->>User: Saves to output directory
    end
```

Sources: [main.py:168-201](), [src/Osintgram.py:22-113]()

## Detailed Command Usage

### User Information Commands

#### `info`

Retrieves and displays comprehensive information about the target Instagram account. This includes:
- User ID
- Full name
- Biography
- Follower count
- Following count
- Business account status
- Verification status
- Contact information (email, phone number)
- Profile picture URL
- Location information (if available)

The information is displayed in the console and can be saved to a file or exported as JSON based on your configuration settings.

```
Run a command: info
[ID] 12345678
[FULL NAME] John Doe
[BIOGRAPHY] This is my biography
[FOLLOWED] 1000
[FOLLOW] 500
[BUSINESS ACCOUNT] False
[VERIFIED ACCOUNT] False
[HD PROFILE PIC] https://instagram.com/profile_pic.jpg
```

Sources: [src/Osintgram.py:510-586]()

#### `propic`

Downloads the target's profile picture in high resolution to the output directory. The file is saved as `<target_username>_propic.jpg`.

```
Run a command: propic
Target propic saved in output folder
```

Sources: [src/Osintgram.py:917-944]()

### Social Network Analysis Commands

#### `followers`

Retrieves a list of the target's followers, including their user ID, username, and full name. The results are displayed in a table format.

```
Run a command: followers
Searching for target followers...
Catched 100 followers

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:314-378]()

#### `followings`

Retrieves a list of accounts the target is following, including their user ID, username, and full name. The results are displayed in a table format.

```
Run a command: followings
Searching for target followings...
Catched 100 followings

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:380-443]()

#### `fwersemail` and `fwingsemail`

These commands extract email addresses from the target's followers (`fwersemail`) or accounts the target follows (`fwingsemail`). You can choose to retrieve all email addresses or specify a specific number.

```
Run a command: fwersemail
Searching for emails of target followers... this can take a few minutes
Do you want to get all emails? y/n: y

+----------+------------+------------+-------------------+
| ID       | Username   | Full Name  | Email             |
+----------+------------+------------+-------------------+
| 12345678 | user1      | User One   | user1@example.com |
| 23456789 | user2      | User Two   | user2@example.com |
+----------+------------+------------+-------------------+
```

Sources: [src/Osintgram.py:1173-1277](), [src/Osintgram.py:1279-1383]()

#### `fwersnumber` and `fwingsnumber`

These commands extract phone numbers from the target's followers (`fwersnumber`) or accounts the target follows (`fwingsnumber`). You can choose to retrieve all phone numbers or specify a specific number.

```
Run a command: fwingsnumber
Searching for phone numbers of users followed by target... this can take a few minutes
Do you want to get all phone numbers? y/n: n
How many phone numbers do you want to get? 5

+----------+------------+------------+---------------+
| ID       | Username   | Full Name  | Phone         |
+----------+------------+------------+---------------+
| 12345678 | user1      | User One   | +1234567890   |
| 23456789 | user2      | User Two   | +2345678901   |
+----------+------------+------------+---------------+
```

Sources: [src/Osintgram.py:1385-1489](), [src/Osintgram.py:1491-1596]()

### Media Analysis Commands

#### `photos`

Downloads the target's photos to the output directory. You can choose to download all photos or specify a number of the most recent ones.

```
Run a command: photos
How many photos you want to download (default all): 10
Downloaded 10 photos
Woohoo! We downloaded 10 photos (saved in output folder)
```

Sources: [src/Osintgram.py:847-915]()

#### `stories`

Downloads the target's current Instagram stories to the output directory. Both photos and videos are downloaded.

```
Run a command: stories
Searching for target stories...
3 target stories saved in output folder
```

Sources: [src/Osintgram.py:946-973]()

#### `captions`

Extracts and displays all captions used by the target in their posts.

```
Run a command: captions
Searching for target captions...
Found 50
Woohoo! We found 50 captions

This is my first post!
Enjoying a day at the beach #summer
...
```

Sources: [src/Osintgram.py:181-236]()

#### `hashtags`

Retrieves all hashtags used by the target in their posts and presents them in order of frequency.

```
Run a command: hashtags
Searching for target hashtags...
10. #instagram
8. #photo
5. #love
...
```

Sources: [src/Osintgram.py:445-508]()

#### `mediatype`

Analyzes the types of media (photos vs. videos) posted by the target and shows the count of each.

```
Run a command: mediatype
Searching for target captions...
Checked 100 posts
Woohoo! We found 80 photos and 20 video posted by target
```

Sources: [src/Osintgram.py:623-669]()

#### `photodes`

Retrieves descriptions of the target's photos as provided by Instagram's accessibility features.

```
Run a command: photodes
Woohoo! We found 20 descriptions

+-------+--------------------------------------+
| Photo | Description                          |
+-------+--------------------------------------+
| 1     | Image may contain: person, smiling   |
| 2     | Image may contain: beach, ocean      |
+-------+--------------------------------------+
```

Sources: [src/Osintgram.py:797-845]()

### User Interaction Commands

#### `wcommented`

Identifies users who have commented on the target's posts and sorts them by comment frequency.

```
Run a command: wcommented
Searching for users who commented...

+----------+----------+------------+------------+
| Comments | ID       | Username   | Full Name  |
+----------+----------+------------+------------+
| 15       | 12345678 | user1      | User One   |
| 10       | 23456789 | user2      | User Two   |
+----------+----------+------------+------------+
```

Sources: [src/Osintgram.py:671-727]()

#### `wtagged`

Lists users who have tagged the target in their posts, sorted by frequency.

```
Run a command: wtagged
Searching for users who tagged target...
Woohoo! We found 10 photos

+-------+----------+------------+------------+
| Photos | ID       | Username   | Full Name  |
+-------+----------+------------+------------+
| 5     | 12345678 | user1      | User One   |
| 3     | 23456789 | user2      | User Two   |
+-------+----------+------------+------------+
```

Sources: [src/Osintgram.py:729-795]()

#### `tagged`

Retrieves a list of users who have been tagged by the target in their posts.

```
Run a command: tagged
Searching for users tagged by target...
Woohoo! We found 15 (25) users

+-------+------------+------------+----------+
| Posts | Full Name  | Username   | ID       |
+-------+------------+------------+----------+
| 5     | User One   | user1      | 12345678 |
| 3     | User Two   | user2      | 23456789 |
+-------+------------+------------+----------+
```

Sources: [src/Osintgram.py:975-1046]()

#### `comments`

Shows the total number of comments received on all of the target's posts.

```
Run a command: comments
Searching for target total comments...
500 comments in 100 posts
```

Sources: [src/Osintgram.py:239-271]()

#### `commentdata`

Retrieves detailed information about all comments on the target's posts, including the comment text, the commenter's username, and the post ID.

```
Run a command: commentdata
Retrieving all comments, this may take a moment...

+----------+----------+------------+------------------+
| POST ID  | ID       | Username   | Comment          |
+----------+----------+------------+------------------+
| 12345678 | 98765432 | user1      | Great photo!     |
| 12345678 | 87654321 | user2      | Love it!         |
+----------+----------+------------+------------------+
```

Sources: [src/Osintgram.py:272-312]()

#### `likes`

Shows the total number of likes received on all of the target's posts.

```
Run a command: likes
Searching for target total likes...
1500 likes in 100 posts
```

Sources: [src/Osintgram.py:590-621]()

### Location Data Commands

#### `addrs`

Extracts location data from the target's posts, including GPS coordinates and addresses, along with the timestamp of each post.

```
Run a command: addrs
Searching for target localizations...
Woohoo! We found 10 addresses

+------+----------------------------------------+---------------------+
| Post | Address                                | time                |
+------+----------------------------------------+---------------------+
| 1    | 123 Main St, New York, NY 10001, USA   | 2023-01-15 12:30:45 |
| 2    | 456 Park Ave, Los Angeles, CA 90001    | 2023-01-10 09:15:30 |
+------+----------------------------------------+---------------------+
```

Sources: [src/Osintgram.py:114-179]()

### Configuration Commands

#### `FILE=y/n`

Controls whether command output is saved to text files in the output directory. With `FILE=y`, all command results are saved to files named `<target_username>_<command>.txt`.

```
Run a command: FILE=y
Write to file: enabled
```

Sources: [src/Osintgram.py:1074-1084]()

#### `JSON=y/n`

Controls whether command output is exported to JSON files in the output directory. With `JSON=y`, all command results are exported to files named `<target_username>_<command>.json`.

```
Run a command: JSON=y
Export to JSON: enabled
```

Sources: [src/Osintgram.py:1086-1096]()

#### `target`

Changes the current target Instagram account.

```
Run a command: target
Insert new target username: new_target
```

Sources: [src/Osintgram.py:108-112]()

#### `cache`

Clears the tool's cache and cookies.

```
Run a command: cache
Cache Cleared.
```

Sources: [src/Osintgram.py:1658-1666]()

## Output System Architecture

Osintgram provides multiple ways to review and store the retrieved data:

```mermaid
flowchart TD
    Command["Command Execution"] --> Processing["Data Processing"]
    Processing --> OutputFormats["Output Formats"]
    
    OutputFormats --> Console["Console Display<br>Default for all commands"]
    OutputFormats --> TextFile["Text Files<br>Enabled with FILE=y"]
    OutputFormats --> JSONFile["JSON Files<br>Enabled with JSON=y"]
    OutputFormats --> MediaDownload["Media Downloads<br>photos, stories, propic"]
    
    Console --> PrettyTable["PrettyTable<br>Formatted tables"]
    Console --> ColoredOutput["Colored Output<br>Enhanced readability"]
    
    TextFile --> OutputDir["Output Directory<br>/output/<target>/"]
    JSONFile --> OutputDir
    MediaDownload --> OutputDir
    
    subgraph "Output Configuration"
    FILE["FILE=y/n command"]
    JSON["JSON=y/n command"]
    end
    
    FILE --> TextFile
    JSON --> JSONFile
```

Sources: [src/Osintgram.py:32-35](), [src/Osintgram.py:1074-1096]()

## Private Profile Handling

Many commands will not work if the target account is private and you are not following them. Osintgram detects this situation and provides an option to send a follow request:

```
Impossible to execute command: user has private profile
Do you want send a follow request? [Y/N]:
```

If you select 'Y', a follow request will be sent to the target. The command can be executed after the target accepts the follow request.

Sources: [src/Osintgram.py:1162-1171]()

## Command Line Arguments

In addition to the interactive shell, Osintgram supports several command-line arguments for more flexible usage:

| Argument | Description |
|----------|-------------|
| `id` | Target Instagram username (required) |
| `-C`, `--cookies` | Clear previous cookies |
| `-j`, `--json` | Save command output as JSON files |
| `-f`, `--file` | Save output to text files |
| `-c`, `--command` | Run in single command mode and execute the provided command |
| `-o`, `--output` | Specify the directory where to store photos and other outputs |

Example usage:
```
python3 main.py username -f -j -c info
```
This command will retrieve information about the user "username", save the output to both text and JSON files, and then exit.

Sources: [main.py:108-121]()

## Command Reference Table

Below is a comprehensive reference table of all available commands in Osintgram:

| Command | Category | Description | Private Profile Compatible |
|---------|----------|-------------|---------------------------|
| `info` | User Information | Get target profile information | Yes |
| `propic` | User Information | Download target profile picture | Yes |
| `followers` | Social Network | Get target followers | No |
| `followings` | Social Network | Get users followed by target | No |
| `fwersemail` | Social Network | Get email of target followers | No |
| `fwingsemail` | Social Network | Get email of users followed by target | No |
| `fwersnumber` | Social Network | Get phone number of target followers | No |
| `fwingsnumber` | Social Network | Get phone number of users followed by target | No |
| `photos` | Media | Download target's photos | No |
| `stories` | Media | Download target's stories | No |
| `captions` | Media | Get target's photo captions | No |
| `hashtags` | Media | Get hashtags used by target | No |
| `mediatype` | Media | Get target's posts type (photo or video) | No |
| `photodes` | Media | Get target's photos descriptions | No |
| `wcommented` | User Interaction | Get users who commented on target's photos | No |
| `wtagged` | User Interaction | Get users who tagged target | No |
| `tagged` | User Interaction | Get users tagged by target | No |
| `comments` | User Interaction | Get total comments on target's posts | No |
| `commentdata` | User Interaction | Get detailed comment data | No |
| `likes` | User Interaction | Get total likes on target's posts | No |
| `addrs` | Location | Get addresses from target's posts | No |
| `FILE=y/n` | Configuration | Enable/disable saving to text files | Yes |
| `JSON=y/n` | Configuration | Enable/disable exporting to JSON | Yes |
| `target` | Configuration | Change target Instagram account | Yes |
| `cache` | Configuration | Clear the tool's cache | Yes |
| `list`/`help` | Configuration | Show available commands | Yes |
| `exit`/`quit` | Configuration | Exit the application | Yes |

Sources: [main.py:125-153](), [doc/COMMANDS.md:1-127]()

---

# Page: Output System

# Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [output/dont_delete_this_folder.txt](output/dont_delete_this_folder.txt)
- [src/Osintgram.py](src/Osintgram.py)

</details>



## Overview

The Output System in Osintgram manages how data is presented to users and saved to storage. It handles console display, text file creation, JSON data exports, and media downloads from Instagram. This component is responsible for transforming the raw data retrieved from Instagram into readable, shareable formats.

For information about the Osintgram core functionality, see [Osintgram Class](#4.1).

Sources: [src/Osintgram.py:31-35](), [main.py:23-27]()

## Architecture

The Output System is integrated into the Osintgram class and interacts with multiple commands to produce various types of output.

### Output System Architecture Diagram

```mermaid
flowchart TD
    Command["Command Execution"]
    DataCollection["Data Collection"]
    OutputSystem["Output System"]
    
    Command --> DataCollection
    DataCollection --> OutputSystem
    
    subgraph "Output Types"
        ConsoleOutput["Console Output"]
        FileOutput["Text File Output"]
        JsonOutput["JSON Export"]
        MediaOutput["Media Downloads"]
    end
    
    OutputSystem --> ConsoleOutput
    OutputSystem --> FileOutput
    OutputSystem --> JsonOutput
    OutputSystem --> MediaOutput
    
    OutputConfig["Output Configuration
    - writeFile: boolean
    - jsonDump: boolean
    - output_dir: string"] --> OutputSystem
```

Sources: [src/Osintgram.py:31-35](), [src/Osintgram.py:1074-1096]()

### Data Flow Diagram

```mermaid
flowchart TD
    CommandInvocation["Command Invocation
    From main.py"] --> OsintgramMethod["Osintgram Method
    (e.g., get_followers)"]
    
    OsintgramMethod --> InstagramAPI["Instagram API Request"]
    InstagramAPI --> RawData["Raw Data Response"]
    RawData --> Formatting["Data Formatting
    (e.g., PrettyTable)"]
    
    Formatting --> OutputDecision["Output Decision"]
    
    OutputDecision -->|"Always"| Console["Console Output
    (via printcolors)"]
    
    OutputDecision -->|"if writeFile=True"| TextFile["Text File
    output/target_command.txt"]
    
    OutputDecision -->|"if jsonDump=True"| JsonFile["JSON File
    output/target_command.json"]
    
    OutputDecision -->|"if media command"| MediaFile["Media File
    output/target_*.jpg/.mp4"]
```

Sources: [src/Osintgram.py:38-49](), [src/Osintgram.py:165-175](), [src/Osintgram.py:306-312]()

## Output Configuration

Osintgram provides two main configuration options for the output system:

1. **File Output** - Controls whether command results are saved as text files
2. **JSON Export** - Controls whether data is exported in JSON format

These options can be toggled through commands or command-line arguments:

| Setting | Command | CLI Flag | Description |
|---------|---------|----------|-------------|
| File Output | `FILE=y` / `FILE=n` | `-f` / `--file` | Save output to text files |
| JSON Export | `JSON=y` / `JSON=n` | `-j` / `--json` | Export data as JSON files |
| Output Directory | N/A | `-o` / `--output` | Specify custom output directory |

Sources: [main.py:23-27](), [main.py:113-116](), [main.py:187-194](), [src/Osintgram.py:1074-1096]()

## Output Types

### Console Output

All command results are displayed in the console by default. Osintgram uses:

- **Colored output** via `printcolors.py` for emphasis and readability
- **Tabular data** via `PrettyTable` for structured information
- **Progress indicators** for long-running commands

Example of console output formatting:

```mermaid
flowchart LR
    Data["Raw Data"] --> Format["Format<br>(PrettyTable)"]
    Format --> ColorHandler["printcolors.py"]
    ColorHandler --> Terminal["Terminal Display"]
```

Sources: [src/Osintgram.py:141-146](), [src/Osintgram.py:93-106](), [src/Osintgram.py:702-713]()

### Text File Output

When file output is enabled (`writeFile = True`), command results are saved to text files in the output directory. The naming convention follows `output_dir/target_username/command_name.txt`.

The file content mirrors what is displayed in the console, including formatted tables from PrettyTable.

#### Text File Output Example

```
# Example file path: output/instagram_user/followers.txt

+----------+------------+------------+
| ID       | Username   | Full Name  |
+----------+------------+------------+
| 12345678 | user1      | User One   |
| 23456789 | user2      | User Two   |
+----------+------------+------------+
```

Sources: [src/Osintgram.py:165-169](), [src/Osintgram.py:366-370](), [src/Osintgram.py:432-435]()

### JSON Export

When JSON export is enabled (`jsonDump = True`), structured data is saved in JSON format. This provides a machine-readable format for further analysis or integration with other tools.

#### JSON Export Example

```json
{
  "followers": [
    {
      "id": "12345678",
      "username": "user1",
      "full_name": "User One"
    },
    {
      "id": "23456789",
      "username": "user2",
      "full_name": "User Two"
    }
  ]
}
```

Sources: [src/Osintgram.py:172-175](), [src/Osintgram.py:372-376](), [src/Osintgram.py:437-441]()

### Media Downloads

For commands that retrieve media (`photos`, `propic`, `stories`), the output system downloads and saves files to the output directory. Media files include:

- Profile pictures (`.jpg`)
- User photos (`.jpg`)
- Stories (`.jpg` or `.mp4`)

The file naming convention typically follows: `output_dir/target_username_[media_id].extension`

Sources: [src/Osintgram.py:847-916](), [src/Osintgram.py:917-945](), [src/Osintgram.py:946-973]()

## Output Directory Structure

```mermaid
flowchart TD
    OutputRoot["output/"] --> TargetDir["target_username/"]
    
    TargetDir --> TextFiles["Text Files
    - target_followers.txt
    - target_info.txt
    - etc."]
    
    TargetDir --> JsonFiles["JSON Files
    - target_followers.json
    - target_info.json
    - etc."]
    
    TargetDir --> MediaFiles["Media Files
    - target_propic.jpg
    - target_12345.jpg
    - target_67890.mp4
    - etc."]
```

Sources: [src/Osintgram.py:60-63]()

## Implementation Details

### Output Directory Initialization

The output directory is initialized during the creation of an Osintgram instance and when setting a target:

```python
# In __init__
self.output_dir = output_dir or self.output_dir

# In setTarget
self.output_dir = self.output_dir + "/" + str(self.target)
Path(self.output_dir).mkdir(parents=True, exist_ok=True)
```

This ensures that each target has its own subdirectory for output files.

Sources: [src/Osintgram.py:38-39](), [src/Osintgram.py:62-63]()

### Writing to Files

Osintgram uses a consistent pattern for writing to text files:

```python
if self.writeFile:
    file_name = self.output_dir + "/" + self.target + "_command.txt"
    file = open(file_name, "w")
    file.write(str(output_data))
    file.close()
```

This pattern appears in almost all command methods that produce output.

Sources: [src/Osintgram.py:165-169](), [src/Osintgram.py:215-232](), [src/Osintgram.py:254-258]()

### JSON Export Pattern

Similarly, JSON exports follow a consistent pattern:

```python
if self.jsonDump:
    json_data['key'] = data_list
    json_file_name = self.output_dir + "/" + self.target + "_command.json"
    with open(json_file_name, 'w') as f:
        json.dump(json_data, f)
```

Each command that supports JSON export structures its data before serialization.

Sources: [src/Osintgram.py:172-175](), [src/Osintgram.py:226-229](), [src/Osintgram.py:261-267]()

### Media Download Implementation

Media downloads use `urllib.request.urlretrieve()` to fetch files from Instagram:

```python
url = item["image_versions2"]["candidates"][0]["url"]
photo_id = item["id"]
end = self.output_dir + "/" + self.target + "_" + photo_id + ".jpg"
urllib.request.urlretrieve(url, end)
```

Different media types (profile pictures, photos, stories) have specialized download handling.

Sources: [src/Osintgram.py:887-890](), [src/Osintgram.py:932-935](), [src/Osintgram.py:961-968]()

## Console Output Formatting

The output system uses different formatting techniques for different types of data:

| Data Type | Formatting Method | Example Commands |
|-----------|-------------------|------------------|
| User Info | Colored text | `info` |
| Lists | PrettyTable | `followers`, `followings` |
| Statistics | Colored counters | `likes`, `comments` |
| Progress | Inline counters | `photos`, `captions` |

The `printcolors.py` module provides color-coded output for different types of information:

```python
pc.printout("[ID] ", pc.GREEN)
pc.printout(str(data['pk']) + '\n')
```

Sources: [src/Osintgram.py:517-520](), [src/Osintgram.py:702-713](), [src/Osintgram.py:620-621]()

## Integration with Command System

```mermaid
flowchart LR
    Command["Command Input
    main.py"] --> CommandDispatcher["Command Dispatcher
    commands dictionary"]
    
    CommandDispatcher --> OsintgramMethod["Osintgram Method
    (e.g., get_followers)"]
    
    OsintgramMethod --> DataProcessing["Data Processing"]
    
    DataProcessing --> OutputSystem["Output System"]
    
    OutputSystem --> Console["Console Output"]
    OutputSystem --> Files["File Output"]
    OutputSystem --> JSON["JSON Export"]
    OutputSystem --> Media["Media Download"]
    
    OutputFlags["Output Flags
    writeFile, jsonDump"] --> OutputSystem
```

Sources: [main.py:125-153](), [main.py:185-194]()

## Usage Examples

### Enabling File Output

To enable saving results to text files:

```
FILE=y
```

This sets the `writeFile` flag to `True` in the Osintgram class.

### Enabling JSON Export

To enable exporting data as JSON:

```
JSON=y
```

This sets the `jsonDump` flag to `True` in the Osintgram class.

### Command Line Arguments

When running Osintgram, you can specify output options via command-line arguments:

```
python3 main.py username -f -j -o custom_output_dir
```

This enables both file output and JSON export, with a custom output directory.

Sources: [main.py:23-27](), [main.py:113-116](), [main.py:187-194]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)

</details>



This document details the various methods to deploy and run Osintgram. The tool offers flexible deployment options to accommodate different user preferences and environments. For information about installing and setting up Osintgram, see [Installation and Setup](#2).

## Deployment Options Overview

Osintgram supports three primary deployment methods:

1. **Local Python Installation** - Running directly in a Python environment
2. **Docker Container** - Running in an isolated Docker container
3. **Docker Compose** - Using Docker Compose with Makefile support

The choice of deployment method depends on your specific requirements, environment constraints, and familiarity with the different technologies.

```mermaid
flowchart TD
    User["User"] --> DeploymentOptions["Deployment Options"]
    DeploymentOptions --> LocalPython["Local Python Installation"]
    DeploymentOptions --> DockerContainer["Docker Container"]
    DeploymentOptions --> DockerCompose["Docker Compose with Makefile"]
    
    LocalPython --> VirtualEnv["Python Virtual Environment"]
    VirtualEnv --> PythonRun["Run: python3 main.py <target>"]
    
    DockerContainer --> DockerBuild["Build: docker build -t osintgram ."]
    DockerBuild --> DockerRun["Run: docker run --rm -it osintgram <target>"]
    
    DockerCompose --> ComposeRun["Run: docker-compose run osintgram <target>"]
    DockerCompose --> MakefileRun["Run: make run"]
    
    PythonRun --> OsintgramInstance["Osintgram Instance"]
    DockerRun --> OsintgramInstance
    ComposeRun --> OsintgramInstance
    MakefileRun --> OsintgramInstance
```

Sources: [README.md:57-64](), [README.md:90-96](), [README.md:126-135]()

## 1. Local Python Installation

The local Python installation method involves running Osintgram directly on your machine within a Python environment. This approach offers the most direct access to the code and is ideal for development or customization.

### Prerequisites

- Python 3.x installed
- Git installed (for cloning the repository)

### Deployment Steps

1. Clone the repository
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   ```

2. Navigate to the directory
   ```bash
   cd Osintgram
   ```

3. Create and activate a virtual environment
   ```bash
   python3 -m venv venv
   
   # On Windows PowerShell
   .\venv\Scripts\activate.ps1
   
   # On Linux/macOS/Git Bash
   source venv/bin/activate
   ```

4. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

5. Configure credentials
   - Manually edit `config/credentials.ini` with your Instagram username and password
   - OR run the setup command: `make setup` (if make is available)

6. Run the application
   ```bash
   python3 main.py <target_username>
   ```

```mermaid
sequenceDiagram
    participant User
    participant Shell
    participant PythonEnv as "Python Virtual Environment"
    participant Osintgram
    participant Instagram as "Instagram API"
    
    User->>Shell: git clone repository
    User->>Shell: cd Osintgram
    User->>Shell: python3 -m venv venv
    User->>Shell: activate venv
    User->>PythonEnv: pip install -r requirements.txt
    User->>PythonEnv: configure credentials.ini
    User->>PythonEnv: python3 main.py <target>
    PythonEnv->>Osintgram: initialize
    Osintgram->>Instagram: authenticate
    Osintgram->>Osintgram: set target
    User->>Osintgram: enter commands
    Osintgram->>Instagram: API requests
    Instagram->>Osintgram: data responses
    Osintgram->>User: display results
```

Sources: [README.md:57-84]()

## 2. Docker Container Deployment

Running Osintgram in a Docker container provides an isolated environment with all dependencies pre-configured. This approach is ideal for users who want a clean, reproducible environment without affecting their local system.

### Prerequisites

- Docker installed ([Docker installation guide](https://docs.docker.com/get-docker/))
- Credentials configured (in `config/credentials.ini`)

### Deployment Steps

1. Build the Docker image
   ```bash
   docker build -t osintgram .
   ```

2. Run the container
   ```bash
   docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target>
   ```

### Docker Container Structure

The Osintgram Docker image uses a multi-stage build process to optimize the container size and security:

```mermaid
flowchart TD
    subgraph "Build Stage"
        PythonBuild["Python 3.9.2 Alpine"]
        Wheels["Python Wheels"]
        BuildDeps["Build Dependencies"]
    end
    
    subgraph "Final Container"
        PythonRuntime["Python 3.9.2 Alpine"]
        OsintgramUser["Non-root User: osintgram"]
        AppFiles["Application Files"]
        ConfigDir["Configuration Directory"]
    end
    
    PythonBuild --> BuildDeps
    BuildDeps --> Wheels
    Wheels --> PythonRuntime
    PythonRuntime --> OsintgramUser
    OsintgramUser --> AppFiles
    OsintgramUser --> ConfigDir
    AppFiles --> Entrypoint["Entrypoint: python main.py"]
```

### Docker Run Command Options

| Option | Description |
|--------|-------------|
| `--rm` | Removes the container after execution (prevents clutter) |
| `-i` | Interactive mode (allows input for commands) |
| `-t` | Allocates a pseudo-TTY (enables colored output) |
| `-v "$PWD/output:/home/osintgram/output"` | Mounts local output directory to container |

Sources: [README.md:90-125](), [Dockerfile:1-27]()

## 3. Docker Compose Deployment

Docker Compose provides a streamlined way to define and run the Osintgram container. This method is particularly useful for users who prefer a more declarative approach or want to integrate Osintgram with other services.

### Prerequisites

- Docker installed
- Docker Compose installed ([Docker Compose installation guide](https://docs.docker.com/compose/install/))
- Credentials configured (in `config/credentials.ini`)

### Deployment Steps

1. Run using Docker Compose
   ```bash
   docker-compose run osintgram <target>
   ```

### Using the Makefile

The Osintgram repository provides a Makefile with convenient commands to simplify deployment:

| Command | Description |
|---------|-------------|
| `make setup` | Interactive setup for Instagram credentials |
| `make run` | Builds and runs the container (prompts for target) |
| `make build-run-testing` | Creates a container for development/testing |
| `make cleanup-testing` | Removes the testing container |

```mermaid
flowchart LR
    User["User"] --> Makefile["Makefile Commands"]
    
    Makefile --> Setup["make setup"]
    Makefile --> Run["make run"]
    Makefile --> TestBuild["make build-run-testing"]
    Makefile --> Cleanup["make cleanup-testing"]
    
    Setup --> Credentials["Create credentials.ini"]
    Run --> DockerCompose["docker-compose build & run"]
    TestBuild --> DevContainer["Development Container"]
    Cleanup --> RemoveContainer["Remove Dev Container"]
    
    DockerCompose --> Osintgram["Osintgram Interactive Shell"]
    DevContainer --> Shell["Shell Access for Development"]
```

Sources: [README.md:126-153](), [Makefile:1-40]()

## Deployment Considerations

### Output Directory

All deployment methods save output (photos, text files, JSON files) to the `output` directory. When using Docker or Docker Compose, this directory is mounted from your local filesystem to preserve data after the container stops.

### Credentials Management

Regardless of deployment method, Osintgram requires Instagram credentials to function:

1. Create `config/credentials.ini` manually, or
2. Use `make setup` to generate it interactively

### Resource Consumption

| Deployment Method | Resource Footprint | Isolation | Ease of Use |
|-------------------|-------------------|-----------|-------------|
| Local Python | Minimal | Low | Medium |
| Docker Container | Medium | High | Medium |
| Docker Compose | Medium | High | High |

### Development Workflow

For developers looking to modify Osintgram:

1. Local Python installation offers the most direct access to the code
2. For Docker-based development, use `make build-run-testing` to create a development container
3. Use `make cleanup-testing` to clean up when finished

Sources: [README.md:155-172](), [Makefile:25-40]()

## Troubleshooting

### Common Issues

1. **Container exits immediately**: Ensure you're using the `-it` flags with `docker run` to enable interactive mode
2. **Authentication failures**: Check that your credentials are correctly configured in `config/credentials.ini`
3. **Missing output files**: Verify that the volume mount is correct when using Docker

### Container Access

To access a running container for debugging:

```bash
docker exec -it <container_id> /bin/sh
```

Sources: [README.md:51-55]()

---

# Page: Local Python Installation

# Local Python Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docker_reqs.txt](docker_reqs.txt)
- [requirements.txt](requirements.txt)

</details>



This document provides step-by-step instructions for installing and running Osintgram directly with Python on your local machine. This is one of three deployment options available for Osintgram - for information about containerized deployments, see [Docker Deployment](#7.2) and [Docker Compose Deployment](#7.3).

## Prerequisites

Before installing Osintgram, ensure your system meets the following requirements:

- Python 3.6 or higher installed
- Git installed (for cloning the repository)
- Internet connection to download dependencies
- Valid Instagram account credentials

## Installation Process

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to Directory"]
    B --> C["Create Virtual Environment"]
    C --> D["Activate Virtual Environment"]
    D --> E["Install Dependencies"]
    E --> F["Configure Credentials"]
    F --> G["Run Osintgram"]
    
    G --> H["Interactive Mode"] 
    G --> I["Direct Command Mode"]
```

Sources: [README.md:57-86]()

### 1. Clone the Repository

First, clone the Osintgram repository from GitHub:

```bash
git clone https://github.com/Datalux/Osintgram.git
```

Navigate to the Osintgram directory:

```bash
cd Osintgram
```

Sources: [README.md:59-65]()

### 2. Set Up Python Virtual Environment

It's recommended to use a virtual environment to isolate the dependencies:

```bash
python3 -m venv venv
```

Activate the virtual environment:

- On Windows PowerShell:
  ```powershell
  .\venv\Scripts\activate.ps1
  ```

- On Linux and Git Bash:
  ```bash
  source venv/bin/activate
  ```

Sources: [README.md:67-73]()

### 3. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

The requirements file includes the following dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| requests | 2.24.0 | HTTP requests handling |
| requests-toolbelt | 0.9.1 | Additional utilities for requests |
| geopy | ≥2.0.0 | Geocoding services integration |
| prettytable | 0.7.2 | Formatted table output |
| instagram-private-api | 1.6.0 | Instagram API access |
| gnureadline | ≥8.0.0 | Command-line features (non-Windows) |
| pyreadline | 2.1 | Command-line features (Windows) |

Sources: [README.md:75](), [requirements.txt:1-7]()

### 4. Configure Credentials

Open the `credentials.ini` file in the `config` folder and add your Instagram account credentials:

```bash
# Manual method
nano config/credentials.ini
```

Alternatively, use the provided setup command:

```bash
make setup
```

This will prompt you to enter your Instagram username and password.

Sources: [README.md:77-79]()

## Running Osintgram

Osintgram can be run in two different modes:

### Interactive Mode

```bash
python3 main.py <target_username>
```

This launches an interactive shell where you can execute multiple commands against the target.

### Direct Command Mode

```bash
python3 main.py <target_username> --command <command>
```

This executes a single command and then exits.

Sources: [README.md:81-84]()

## Local Python Installation Architecture

```mermaid
graph TD
    subgraph "Local Python Environment"
        Python["Python 3.6+"] --> VEnv["Virtual Environment"]
        VEnv --> Dependencies["Python Dependencies"]
        Dependencies --> InstagramAPI["instagram-private-api"]
        Dependencies --> Geopy["geopy"]
        Dependencies --> Other["Other Libraries"]
    end
    
    subgraph "Osintgram Files"
        MainScript["main.py"] --> OsintgramClass["src/Osintgram.py"]
        Config["config/credentials.ini"] --> OsintgramClass
        Settings["config/settings.json"] --> OsintgramClass
    end
    
    VEnv --> MainScript
    
    subgraph "Output"
        OsintgramClass --> Console["Console Output"]
        OsintgramClass --> FileOutput["File Output (./output/)"]
    end
    
    User["User"] --> MainScript
    InstagramAPI --> Instagram["Instagram Service"]
```

Sources: [README.md:57-86](), [requirements.txt:1-7]()

## Dependency Management

```mermaid
classDiagram
    class VirtualEnvironment {
        venv/
        Isolates dependencies
        Prevents conflicts
    }
    
    class PythonDependencies {
        requirements.txt
        Core libraries needed
    }
    
    class InstagramPrivateAPI {
        version 1.6.0
        Interfaces with Instagram
        Handles authentication
        Manages API requests
    }
    
    class GeoPy {
        version ≥2.0.0
        Geocoding functionality
        Location data processing
    }
    
    class Requests {
        version 2.24.0
        HTTP request handling
    }
    
    class OtherDependencies {
        prettytable
        readline libraries
        Utility functions
    }
    
    VirtualEnvironment --> PythonDependencies: contains
    PythonDependencies --> InstagramPrivateAPI: includes
    PythonDependencies --> GeoPy: includes
    PythonDependencies --> Requests: includes
    PythonDependencies --> OtherDependencies: includes
```

Sources: [requirements.txt:1-7]()

## Platform-Specific Considerations

Osintgram's installation process has slight variations depending on your operating system:

1. **Windows users:**
   - Use PowerShell to activate the virtual environment: `.\venv\Scripts\activate.ps1`
   - The system automatically installs `pyreadline==2.1` for Windows

2. **Linux/macOS users:**
   - Use Bash to activate the virtual environment: `source venv/bin/activate`
   - The system automatically installs `gnureadline>=8.0.0` for non-Windows platforms

Sources: [requirements.txt:6-7]()

## Troubleshooting

### Common Issues

1. **Instagram API Connection Issues**
   - Ensure your credentials are correct in the `credentials.ini` file
   - Instagram may block repeated requests - try using a different account
   - If you encounter a "challenge_required" error, follow the provided link to verify your account

2. **Dependency Problems**
   - If you encounter errors with dependencies, try upgrading pip:
     ```bash
     pip install --upgrade pip
     ```
   - Then reinstall the requirements:
     ```bash
     pip install -r requirements.txt --force-reinstall
     ```

3. **Virtual Environment Issues**
   - If you have problems with the virtual environment, try creating a new one:
     ```bash
     rm -rf venv
     python3 -m venv venv
     ```
   - Then activate it and reinstall dependencies

Sources: [README.md:52-55]()

## Summary

Local Python installation is the most straightforward method to deploy Osintgram, requiring only Python and its dependencies. This approach provides full access to all features and is ideal for users who want direct control over the installation or need to make customizations to the codebase.

For users who prefer containerized solutions, refer to [Docker Deployment](#7.2) or [Docker Compose Deployment](#7.3) for alternative deployment methods.

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [README.md](README.md)

</details>



This document provides a technical guide for deploying Osintgram using Docker containers. Docker deployment offers an isolated, consistent environment for running Osintgram without worrying about dependency conflicts, system compatibility issues, or complex setup procedures.

For information about running Osintgram directly with Python, see [Local Python Installation](#7.1). For information about using Docker Compose for a more managed deployment, see [Docker Compose Deployment](#7.3).

## Prerequisites

Before deploying Osintgram with Docker, ensure you have the following prerequisites:

1. Docker installed on your system
2. Instagram credentials configured in `config/credentials.ini` file
3. Basic understanding of Docker commands

## Docker Deployment Architecture

Title: Docker Deployment Architecture for Osintgram

```mermaid
flowchart TD
    HostSystem["Host System"] -- "Build" --> DockerImage["Docker Image"]
    DockerImage -- "Run" --> OsintgramContainer["Osintgram Container"]
    
    subgraph "Container"
    EntryPoint["ENTRYPOINT: python main.py"] --> MainPy["main.py"]
    MainPy --> OsintgramClass["src/Osintgram.py"]
    OsintgramClass --> APIClient["Instagram API Client"]
    end
    
    ConfigIni["config/credentials.ini"] -. "Volume Mount" .-> OsintgramContainer
    OutputDir["output/ Directory"] -. "Volume Mount" .-> OsintgramContainer
    
    User["User"] -- "Interacts" --> OsintgramContainer
```

Sources: [Dockerfile:21-26](), [README.md:104-126]()

## Docker Image Structure

Title: Osintgram Docker Image Structure

```mermaid
flowchart TD
    subgraph "Docker Image"
    PythonBase["Python 3.9.2 Alpine"] --> NonRootUser["Non-root user: osintgram"]
    NonRootUser --> AppFiles["Application Files"]
    AppFiles --> MainPyFile["main.py (Entry Point)"]
    AppFiles --> SrcDirectory["src/ directory"]
    SrcDirectory --> OsintgramPyFile["Osintgram.py"]
    SrcDirectory --> ArtworkPyFile["Artwork.py"]
    SrcDirectory --> PrintColorsPyFile["PrintColors.py"]
    AppFiles --> ConfigDirectory["config/ directory"]
    ConfigDirectory --> CredentialsIniFile["credentials.ini"]
    end
    
    subgraph "Mounted Volumes"
    HostOutput["Host output/ directory"] <--> ContainerOutput["Container output/ directory"]
    end
    
    DockerEntryPoint["ENTRYPOINT: python main.py"] --> MainPyFile
```

Sources: [Dockerfile:10-26]()

## Building and Running with Docker

### Building the Docker Image

To build the Osintgram Docker image, navigate to the root directory of the Osintgram repository and run:

```bash
docker build -t osintgram .
```

This command builds a Docker image with the tag `osintgram` using the Dockerfile in the current directory.

### Running Osintgram in a Docker Container

Once you have built the image, you can run Osintgram in a Docker container using:

```bash
docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target>
```

Where:
- `<target>` is the Instagram account you want to target for reconnaissance
- `-i` enables an interactive terminal to use commands within the container
- `-t` allocates a pseudo-TTY which allows colored output
- `-v "$PWD/output:/home/osintgram/output"` mounts a volume to save output files to your local filesystem
- `--rm` removes the container filesystem on completion to prevent cruft build-up

Sources: [README.md:108-124]()

## Docker Execution Workflow

Title: Docker Execution Workflow with Osintgram Code

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker"
    participant MainPy as "main.py"
    participant OsintgramPy as "src/Osintgram.py"
    
    User->>Docker: "docker build -t osintgram ."
    Docker->>Docker: "Build image using Dockerfile"
    Docker-->>User: "Image built successfully"
    
    User->>Docker: "docker run -it osintgram <target>"
    Docker->>MainPy: "Create container & run entrypoint"
    MainPy->>MainPy: "Parse arguments"
    MainPy->>OsintgramPy: "Create Osintgram instance"
    OsintgramPy->>OsintgramPy: "Authenticate with credentials.ini"
    OsintgramPy->>OsintgramPy: "Set target to <target>"
    MainPy-->>User: "Interactive prompt ready"
    
    User->>MainPy: "Enter command (e.g., 'info')"
    MainPy->>OsintgramPy: "Call corresponding method"
    OsintgramPy->>OsintgramPy: "Process command"
    OsintgramPy-->>User: "Display results"
    
    User->>MainPy: "Exit"
    MainPy->>Docker: "Exit command"
    Docker-->>User: "Container removed (if --rm flag used)"
```

Sources: [Dockerfile:26](), [README.md:116-124]()

## Understanding the Dockerfile

The Osintgram Docker image is built using a multi-stage approach to minimize the final image size.

### Stage 1: Build Stage

The first stage uses Python 3.9.2 on Alpine 3.13 to build wheel packages of the required dependencies:

```
FROM python:3.9.2-alpine3.13 as build
WORKDIR /wheels
RUN apk add --no-cache \
    ncurses-dev \
    build-base
COPY docker_reqs.txt /opt/osintgram/requirements.txt
RUN pip3 wheel -r /opt/osintgram/requirements.txt
```

This stage installs the necessary build tools and creates wheel packages for all dependencies.

### Stage 2: Final Image

The second stage creates the actual Osintgram image:

```
FROM python:3.9.2-alpine3.13
WORKDIR /home/osintgram
RUN adduser -D osintgram

COPY --from=build /wheels /wheels
COPY --chown=osintgram:osintgram requirements.txt /home/osintgram/
RUN pip3 install -r requirements.txt -f /wheels \
  && rm -rf /wheels \
  && rm -rf /root/.cache/pip/* \
  && rm requirements.txt

COPY --chown=osintgram:osintgram src/ /home/osintgram/src
COPY --chown=osintgram:osintgram main.py /home/osintgram/
COPY --chown=osintgram:osintgram config/ /home/osintgram/config
USER osintgram

ENTRYPOINT ["python", "main.py"]
```

This stage:
1. Creates a new image based on Python 3.9.2 Alpine
2. Creates a non-root user called "osintgram"
3. Copies the wheel packages from the build stage
4. Installs the dependencies from the wheels and removes unnecessary files
5. Copies the application files and sets appropriate ownership
6. Sets the non-root user as the active user
7. Configures the entry point to run Python with main.py

Sources: [Dockerfile:1-26]()

## Volume Mounting for Persistent Data

When running Osintgram in a Docker container, you'll want to persist the output data to your host system. This is achieved by mounting volumes.

### Output Directory

The most important directory to mount is the `output` directory, which stores all the data collected by Osintgram:

```bash
docker run --rm -it -v "$PWD/output:/home/osintgram/output" osintgram <target>
```

This command mounts your local `output` directory to the container's `/home/osintgram/output` directory, ensuring all collected data is saved to your host system.

Sources: [README.md:117]()

## Docker Security Considerations

The Dockerfile is designed with security in mind:

| Security Feature | Implementation | Benefit |
|------------------|----------------|---------|
| Non-root User | Container runs as user "osintgram" | Reduces privilege escalation risk if container is compromised |
| Alpine Base | Uses Alpine Linux as base image | Smaller attack surface due to minimal package set |
| Multi-stage Build | Build tools not included in final image | Reduces image size and potential vulnerabilities |
| Clean-up | Removes temporary files and caches | Reduces image size and attack surface |

Sources: [Dockerfile:12](), [Dockerfile:24]()

## Troubleshooting Docker Deployment

### Common Issues and Solutions

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Container fails to start | Missing Instagram credentials | Configure credentials in `config/credentials.ini` before building the image or mount the config file as a volume |
| "Permission denied" errors | Volume mount permissions issue | Ensure the host directories have appropriate permissions or use `--user` flag with Docker |
| Slow performance | Container resource limitations | Allocate more resources to Docker in Docker Desktop settings |
| Networking issues | Docker network configuration | Check Docker network settings or use `--network=host` flag (Linux only) |

### Checking Logs

If you're experiencing issues, you can check the logs of your Docker container:

```bash
docker logs <container_id>
```

## Best Practices for Docker Deployment

1. **Always use the latest version**: Ensure you're using the latest version of both Docker and Osintgram.
2. **Mount volumes for persistence**: Always mount the output directory to persist data.
3. **Use the `--rm` flag**: Use this flag to automatically remove containers after they exit.
4. **Tag your images appropriately**: Use meaningful tags when building custom images.
5. **Consider using Docker Compose for more complex setups**: For advanced usage, consider using Docker Compose as described in [Docker Compose Deployment](#7.3).

Sources: [README.md:104-135]()

## Conclusion

Deploying Osintgram with Docker provides a consistent, isolated environment that works across different platforms. The Docker deployment method is particularly useful for:

1. Avoiding dependency conflicts with other Python applications
2. Ensuring consistent behavior across different operating systems
3. Simplifying the installation process
4. Isolating the application for security purposes

By following the instructions in this document, you should be able to successfully deploy and run Osintgram using Docker containers.

---

# Page: Docker Compose Deployment

# Docker Compose Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)

</details>



This page documents how to deploy Osintgram using Docker Compose with the provided Makefile. Docker Compose offers a streamlined alternative to [Docker Deployment](#7.2) by simplifying container management and providing predefined workflows through make commands.

## Prerequisites

Before using Docker Compose with Osintgram, ensure you have:

1. Docker installed - [Docker installation guide](https://docs.docker.com/get-docker/)
2. Docker Compose installed - [Docker Compose installation guide](https://docs.docker.com/compose/install/)
3. Git clone of the Osintgram repository

```mermaid
flowchart TD
    A["Prerequisites Check"]
    B["Docker Installed?"]
    C["Docker Compose Installed?"]
    D["Osintgram Repository Cloned?"]
    E["Ready for Deployment"]
    F["Install Missing Components"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| F
    C -->|"Yes"| D
    C -->|"No"| F
    D -->|"Yes"| E
    D -->|"No"| F
    F --> A
```

Sources: [README.md:96-99]()

## Docker Compose Setup

Osintgram provides a `make setup` command to configure your Instagram credentials:

1. Navigate to the Osintgram directory
2. Run `make setup`
3. Enter your Instagram username and password when prompted
4. The command creates the required configuration files:
   - `config/credentials.ini` - Contains your Instagram login details
   - `config/settings.json` - Initial empty settings file

```mermaid
sequenceDiagram
    participant User
    participant Makefile as "make setup"
    participant ConfigFiles as "Configuration Files"
    
    User->>Makefile: Execute "make setup"
    Makefile->>User: Prompt for Instagram username
    User->>Makefile: Enter username
    Makefile->>User: Prompt for Instagram password
    User->>Makefile: Enter password
    Makefile->>ConfigFiles: Create config directory if needed
    Makefile->>ConfigFiles: Write credentials.ini with username/password
    Makefile->>ConfigFiles: Initialize empty settings.json
    Makefile->>User: Confirm setup successful
```

Sources: [Makefile:3-12](), [README.md:146]()

## Basic Usage

Once setup is complete, you can run Osintgram with Docker Compose using the `make run` command:

1. Execute `make run` from the repository root
2. The command:
   - Checks for the config folder
   - Removes any old container instances
   - Builds the Docker image
   - Prompts for target Instagram username
   - Runs the container with the specified target

```mermaid
flowchart TD
    A["Execute 'make run'"]
    B["Check for config folder"]
    C["Remove old containers"]
    D["Build Docker image"]
    E["Prompt for target username"]
    F["Run container with target"]
    G["Interactive Osintgram shell"]
    H["Error: Config not found"]
    
    A --> B
    B -->|"Config exists"| C
    B -->|"Config missing"| H
    H -->|"Run 'make setup' first"| A
    C --> D
    D --> E
    E --> F
    F --> G
```

Sources: [Makefile:14-23](), [README.md:138]()

## Docker Compose Architecture

When using Docker Compose, Osintgram runs in a container with mounted volumes to persist data between sessions.

```mermaid
flowchart LR
    subgraph "Host Machine"
        A["config/"]
        B["output/"]
        C["Makefile"]
        D["docker-compose.yml"]
    end
    
    subgraph "Docker Container"
        E["Osintgram Application"]
        F["/home/osintgram/config"]
        G["/home/osintgram/output"]
    end
    
    A <-->|"Volume Mount"| F
    B <-->|"Volume Mount"| G
    C -->|"Orchestrates"| D
    D -->|"Defines"| E
```

Key components:
- **config directory**: Contains credentials.ini and settings.json, mounted into the container
- **output directory**: Where downloaded media and results are stored
- **docker-compose.yml**: Defines the container configuration
- **Makefile**: Provides convenience commands for setup and execution

Sources: [README.md:126-134]()

## Development Workflow

For development or debugging purposes, Osintgram provides additional commands:

1. `make build-run-testing`: Builds and runs a container in detached mode without starting the main application
2. `make cleanup-testing`: Removes the testing container when done

This workflow allows developers to:
- Access the container environment for debugging
- Test changes without restarting the entire application
- Execute commands manually within the container

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Make as "Makefile"
    participant Docker as "Docker Environment"
    
    Dev->>Make: make setup
    Note over Make: Configure credentials
    Dev->>Make: make build-run-testing
    Make->>Docker: Build container
    Make->>Docker: Run with "sleep infinity"
    Make->>Dev: Container ready for development
    Dev->>Docker: Connect to container and develop/test
    Dev->>Make: make cleanup-testing
    Make->>Docker: Remove development container
```

Sources: [Makefile:25-39](), [README.md:149-153]()

## Make Command Reference

The following table summarizes the available make commands for Docker Compose deployment:

| Command | Description | Usage |
|---------|-------------|-------|
| `make setup` | Sets up Instagram credentials | Run once before first use |
| `make run` | Builds and runs Osintgram container | Standard usage for reconnaissance |
| `make build-run-testing` | Launches container for development | For testing and debugging |
| `make cleanup-testing` | Removes testing container | After finishing development |

Sources: [Makefile:1-39](), [README.md:141-153]()

## Detailed Command Breakdown

### make setup

This command:
1. Creates a `config` directory if it doesn't exist
2. Initializes an empty `settings.json` file
3. Prompts for Instagram username and password
4. Creates `credentials.ini` with the provided credentials

Sources: [Makefile:3-12]()

### make run

This command:
1. Checks if the config folder exists
2. Removes any old Docker containers with `docker-compose rm -fs`
3. Builds the Docker image with `docker-compose build`
4. Prompts for the target Instagram username
5. Runs the container with `docker-compose run --rm osintgram [username]`

Sources: [Makefile:14-23]()

### make build-run-testing

This command:
1. Checks if the config folder exists
2. Removes any old Docker containers
3. Builds the Docker image
4. Runs the container in detached mode with name "osintgram-testing"
5. Uses `sleep infinity` as the entrypoint to keep the container running

Sources: [Makefile:25-35]()

### make cleanup-testing

This command:
1. Shuts down and removes the testing container with `docker-compose down`

Sources: [Makefile:37-39]()

## Troubleshooting

Common issues and their solutions:

1. **Config folder not found**
   - Error message: "Config folder not found! Please run 'make setup' before running this command."
   - Solution: Run `make setup` to create necessary configuration files

2. **Docker container fails to start**
   - Possible cause: Incorrect Instagram credentials
   - Solution: Verify credentials in `config/credentials.ini` or run `make setup` again

3. **Changes not persisting**
   - Possible cause: Container volume mounting issue
   - Solution: Ensure proper permissions on the local `output` directory

Sources: [README.md:102](), [Makefile:17](), [Makefile:28]()

## Related Resources

- For general deployment information, see [Deployment](#7)
- For direct Docker deployment without Compose, see [Docker Deployment](#7.2)
- For local Python deployment, see [Local Python Installation](#7.1)

---

# Page: Utility Components

# Utility Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/artwork.py](src/artwork.py)
- [src/printcolors.py](src/printcolors.py)

</details>



## Purpose and Scope

This document describes the utility components of Osintgram that provide supporting functionality to the main application. These components enhance the user experience through visual elements and formatting, but are not central to the core data collection functionality. For information about the core components that handle Instagram data retrieval and processing, see [Core Components](#4).

## Overview

Osintgram includes several utility components that provide auxiliary functionality to improve user experience and presentation. These components are modular, focused on specific tasks, and are used throughout the application to maintain consistent visual styling and output formatting.

```mermaid
graph TD
    subgraph "Utility Components"
        PC["PrintColors Module"]
        AW["Artwork Module"]
    end
    
    subgraph "Core System"
        MC["Main CLI<br>(main.py)"]
        OG["Osintgram Core<br>(src/Osintgram.py)"]
    end
    
    MC -->|"Uses for colored output"| PC
    MC -->|"Uses for logo display"| AW
    OG -->|"Uses for colored output"| PC
```

Sources: [src/printcolors.py](), [src/artwork.py]()

## PrintColors Module

The `PrintColors` module provides functionality for displaying colored text in terminal output, enhancing readability and user experience by visually differentiating different types of information.

### Features

- Color constants for 8 standard terminal colors
- Environment detection to determine if color output is supported
- Formatted text output with specified colors

### Implementation Details

The module defines color constants and provides functions to detect terminal color support and print colored text:

```mermaid
classDiagram
    class PrintColors {
        +BLACK: int
        +RED: int
        +GREEN: int
        +YELLOW: int
        +BLUE: int
        +MAGENTA: int
        +CYAN: int
        +WHITE: int
        +has_colours(stream): bool
        +printout(text, colour): void
    }
```

Sources: [src/printcolors.py:3-25]()

### Color Support Detection

The `has_colours` function checks if the terminal supports colored output by:
1. Verifying the output stream has an `isatty` attribute and is a TTY
2. Using the `curses` library to detect color support

```mermaid
flowchart TD
    A["has_colours(stream)"] --> B{"Has isatty<br>attribute?"}
    B -->|"No"| C["Return False"]
    B -->|"Yes"| D{"Is TTY?"}
    D -->|"No"| C
    D -->|"Yes"| E["Check curses<br>for color support"]
    E --> F{"Colors > 2?"}
    F -->|"Yes"| G["Return True"]
    F -->|"No"| C
    E -->|"Exception"| C
```

Sources: [src/printcolors.py:6-14]()

### Text Output Function

The `printout` function displays text with the specified color if the terminal supports colors:

- Takes parameters for the text and desired color (defaulting to WHITE)
- Uses ANSI escape sequences for coloring when supported
- Falls back to plain text when color is not supported

Sources: [src/printcolors.py:20-25]()

## Artwork Module

The `Artwork` module contains ASCII art used for branding and visual identity in the application. It provides a recognizable logo that is displayed when the application starts.

### Implementation

The module consists of a single string variable containing the ASCII art representation of the "Osintgram" logo:

```mermaid
classDiagram
    class Artwork {
        +ascii_art: string
    }
```

The ASCII art logo is a stylized text representation of "Osintgram" stored as a raw string.

Sources: [src/artwork.py:1-8]()

## Integration with Core Components

These utility components are integrated with the core application to provide consistent styling and branding.

```mermaid
sequenceDiagram
    participant User
    participant MainCLI as "Main CLI (main.py)"
    participant Artwork
    participant PrintColors
    participant Osintgram as "Osintgram Core"
    
    User->>MainCLI: Start application
    MainCLI->>Artwork: Get ASCII logo
    Artwork-->>MainCLI: Return logo
    MainCLI->>PrintColors: Print logo with color
    PrintColors-->>User: Display colored logo
    
    User->>MainCLI: Execute command
    MainCLI->>Osintgram: Process command
    Osintgram->>PrintColors: Format output
    PrintColors-->>User: Display colored results
```

Sources: [src/printcolors.py](), [src/artwork.py]()

### Usage in Application

| Component | Primary Usage | Implementation |
|-----------|---------------|----------------|
| PrintColors | Format console output with colors to enhance readability | Used by both main.py and Osintgram.py to highlight different types of information |
| Artwork | Display application logo at startup | Used by main.py in the printlogo() function to show the ASCII art logo |

## Code Usage Examples

### PrintColors Usage

The PrintColors module is typically used in the following way:

1. Import the module
2. Use the color constants and printout function to display colored text
3. Different colors can be used for different types of information (errors, warnings, success messages, etc.)

For example, to print an error message in red:
```python
from src.printcolors import printout, RED
printout("Error: Unable to connect to Instagram", RED)
```

### Artwork Usage

The ASCII art from the Artwork module is typically displayed when the application starts:

```python
from src.artwork import ascii_art
print(ascii_art)
```

Or with color:
```python
from src.artwork import ascii_art
from src.printcolors import printout, CYAN
printout(ascii_art, CYAN)
```

## Summary

The utility components in Osintgram provide important supporting functionality:

1. **PrintColors**: Enhances user experience by providing colored terminal output
2. **Artwork**: Establishes visual identity through ASCII art logo

While not central to the core functionality of data retrieval and analysis, these components contribute significantly to the usability and aesthetic quality of the application. They represent common patterns in command-line applications where visual feedback and branding help create a more polished user interface.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [config/settings.json](config/settings.json)
- [doc/CHANGELOG.md](doc/CHANGELOG.md)
- [docker_reqs.txt](docker_reqs.txt)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This guide provides comprehensive information for developers who want to contribute to or modify the Osintgram codebase. It covers development environment setup, project structure, contribution workflow, and best practices. For general usage information, see [Overview](#1), and for deployment options, refer to [Deployment](#7).

## Development Environment Setup

### Prerequisites

Before beginning development on Osintgram, ensure you have the following:

- Python 3.6 or higher
- Git
- Basic understanding of Instagram API concepts
- Text editor or IDE (VSCode, PyCharm, etc.)

### Setting Up Local Environment

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Datalux/Osintgram.git
   cd Osintgram
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Linux/macOS
   source venv/bin/activate
   # On Windows
   venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure credentials:**
   Create a `credentials.ini` file in the root directory with your Instagram credentials:
   ```ini
   [Credentials]
   username = your_username
   password = your_password
   ```

5. **Create settings file:**
   Ensure an empty `settings.json` file exists in the `config` directory.

Sources: [requirements.txt](), [.gitignore]()

## Project Architecture

### High-Level Architecture

The following diagram illustrates the high-level architecture of Osintgram:

```mermaid
graph TD
    subgraph "Core Components"
        CLI["Command Line Interface<br>main.py"]
        OsintgramCore["Osintgram Core<br>src/Osintgram.py"]
        Output["Output System"]
        Config["Configuration<br>credentials.ini<br>settings.json"]
    end
    
    User["User"] --> CLI
    CLI --> OsintgramCore
    OsintgramCore --> Instagram["Instagram API"]
    OsintgramCore --> Geolocation["Geolocation Services"]
    OsintgramCore --> Output
    
    Output --> Console["Console Output"]
    Output --> FileOutput["Text Files"]
    Output --> JsonOutput["JSON Files"]
    Output --> MediaOutput["Downloaded Media"]
    
    Config --> OsintgramCore
```

Sources: [src/Osintgram.py](), [main.py](), [config/settings.json]()

### Development Class Structure

The following diagram shows the key classes and their relationships in the Osintgram codebase:

```mermaid
classDiagram
    class Osintgram {
        -api: Client
        -target_id: str
        -is_private: bool
        -writeFile: bool
        -jsonDump: bool
        -output_dir: str
        +__init__(target, is_file, is_json, is_cli, output_dir, clear_cookies)
        +setTarget(target)
        +get_user_info()
        +get_followers()
        +get_followings()
        +various command methods()
    }
    
    class Main {
        +printlogo()
        +cmdlist()
        +signal_handler()
        +completer(text, state)
        +run()
    }
    
    class PrintColors {
        +BLACK, RED, GREEN, YELLOW, BLUE, MAGENTA, CYAN, WHITE
        +has_colours(stream)
        +printout(text, colour)
    }
    
    class Artwork {
        +ascii_art: str
    }
    
    Main --> Osintgram: creates
    Main --> PrintColors: uses
    Main --> Artwork: uses
    Osintgram --> PrintColors: uses
```

Sources: [src/Osintgram.py](), [main.py](), [src/printcolors.py](), [src/Artwork.py]()

## Key Files and Directories

Understanding the project structure is essential for effective development:

| Path | Description |
|------|-------------|
| `main.py` | Entry point, implements CLI and command handling |
| `src/Osintgram.py` | Core class implementing all Instagram data collection functions |
| `src/printcolors.py` | Utility for colored console output |
| `src/Artwork.py` | ASCII art for the application banner |
| `requirements.txt` | Python dependencies |
| `credentials.ini` | User credentials (not tracked in git) |
| `config/settings.json` | Configuration settings |
| `output/` | Directory for storing command outputs |
| `doc/` | Documentation including changelog |

Sources: [.gitignore](), [requirements.txt](), [doc/CHANGELOG.md]()

## Development Workflow

### Command Implementation Pattern

When adding new commands to Osintgram, follow this workflow pattern:

```mermaid
flowchart TD
    A["Identify New Feature Need"] --> B["Add Method to Osintgram Class"]
    B --> C["Implement API Interactions"]
    C --> D["Add Output Formatting"]
    D --> E["Register Command in main.py"]
    E --> F["Document Command in Wiki"]
    F --> G["Update CHANGELOG.md"]
```

Sources: [src/Osintgram.py](), [main.py](), [doc/CHANGELOG.md]()

### Adding a New Command

To add a new command to Osintgram, follow these steps:

1. **Add a method to the Osintgram class** in `src/Osintgram.py` that implements the functionality:
   ```python
   def get_new_feature(self):
       # Implement your feature
       # Use Instagram API through self.api
       # Format output appropriately
       # Handle the file/JSON output if needed
   ```

2. **Register the command in `main.py`** by adding it to the command list and command handler:
   ```python
   # Add to cmdlist() function
   "newfeature    Get new feature data\n"
   
   # Add to command handling in run() function
   elif cmd == "newfeature":
       osintgram.get_new_feature()
   ```

3. **Update documentation** including this wiki and `doc/CHANGELOG.md`

Sources: [src/Osintgram.py](), [main.py](), [doc/CHANGELOG.md]()

## Output System

Osintgram provides multiple output options that your development should support:

### Output Pattern Diagram

```mermaid
flowchart TD
    A["Command Execution"] --> B{"Output Settings Check"}
    B -->|"Console Only"| C["Format for Console"]
    B -->|"FILE=y"| D["Write to Text File"]
    B -->|"JSON=y"| E["Write to JSON File"]
    C --> F["Print to Console"]
    D --> F
    E --> F
```

### Implementing File Output

When implementing a new command that needs to support file output, follow this pattern in your method:

```python
def get_new_feature(self):
    # Get data from Instagram API
    data = self.api.get_something()
    
    # Process data
    results = process_data(data)
    
    # Prepare output
    if self.writeFile:
        file_name = "newfeature_" + self.target + ".txt"
        file_path = os.path.join(self.output_dir, file_name)
        with open(file_path, "w") as f:
            for item in results:
                f.write(f"{item}\n")
    
    # JSON output
    if self.jsonDump:
        json_data = {"newfeature": results}
        json_file_name = "newfeature_" + self.target + ".json"
        json_file_path = os.path.join(self.output_dir, json_file_name)
        with open(json_file_path, "w") as f:
            json.dump(json_data, f)
    
    # Console output
    for item in results:
        print(item)
```

Sources: [src/Osintgram.py]()

## Handling Instagram API

The Osintgram project uses the `instagram-private-api` library to interact with Instagram. When working with the API:

1. **Use the existing API client** available through `self.api` in the Osintgram class
2. **Handle rate limiting** by adding appropriate delays when necessary
3. **Handle authentication errors** gracefully
4. **Check for target privacy** using `self.is_private` before accessing private data

Example pattern:

```python
def get_user_data(self):
    try:
        # Check if target is private and we're not following
        if self.is_private and not self.following:
            print("Target is private and you are not following them")
            return
            
        # Make API call
        response = self.api.user_info(self.target_id)
        
        # Process and output data
        # ...
        
    except Exception as e:
        print(f"Error: {e}")
```

Sources: [src/Osintgram.py](), [requirements.txt]()

## Testing

Currently, Osintgram does not have a formal testing framework. As a best practice for development:

1. **Manually test all changes** before submitting
2. **Test with both public and private profiles**
3. **Test all output formats** (console, file, JSON)
4. **Verify Docker compatibility** if making significant changes

## Contributing to Osintgram

### Contribution Workflow

```mermaid
flowchart LR
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Test Changes"]
    D --> E["Update Documentation"]
    E --> F["Submit Pull Request"]
```

### Pull Request Guidelines

1. **Create a descriptive branch name** related to your feature or fix
2. **Make focused, atomic commits** with clear messages
3. **Document all new functionality**
4. **Update the CHANGELOG.md** with your changes under an "Unreleased" section
5. **Ensure compatibility** with all deployment methods (local Python, Docker, Docker Compose)

Sources: [doc/CHANGELOG.md]()

## Version Control Practices

Osintgram follows standard Git practices:

1. **Feature branches** should be created for new features or fixes
2. **Commit messages** should be clear and descriptive
3. **Changes should be atomic** and focused on a single issue
4. **Sensitive files** like credentials are excluded via `.gitignore`

Sources: [.gitignore](), [doc/CHANGELOG.md]()

## Release Process

Based on the changelog, Osintgram follows a semantic versioning approach:

1. **Major versions** for significant changes or API breaking changes
2. **Minor versions** for new features and enhancements
3. **Patch versions** for bug fixes

When preparing for a release:

1. **Update CHANGELOG.md** with all changes since the last release
2. **Test all functionality** with different deployment options
3. **Ensure documentation** is up to date

Sources: [doc/CHANGELOG.md]()

## Docker Development

If you're developing with Docker:

1. **Use the provided Dockerfile** for testing changes
2. **Test with Docker Compose** if making significant changes
3. **Update docker_reqs.txt** if adding new dependencies

```bash
# Build and run with Docker
docker build -t osintgram .
docker run -it osintgram

# Or use Docker Compose
docker-compose up
```

Sources: [docker_reqs.txt]()

## Dependency Management

The project dependencies are listed in `requirements.txt` and `docker_reqs.txt`. When adding or updating dependencies:

1. **Add to both files** if needed for all environments
2. **Test compatibility** with existing dependencies
3. **Pin specific versions** when necessary for stability

Sources: [requirements.txt](), [docker_reqs.txt]()

## Additional Development Resources

- Instagram Private API Documentation: https://github.com/ping/instagram_private_api
- Python Requests Library: https://requests.readthedocs.io/
- ReadLine Documentation: https://docs.python.org/3/library/readline.html

## Conclusion

This development guide provides the foundation for contributing to Osintgram. By following these guidelines and patterns, you can effectively modify the codebase and add new features while maintaining compatibility with the existing architecture and deployment options.

For specific questions or assistance, create an issue on the GitHub repository or reach out to the project maintainers.