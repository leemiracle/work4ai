<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 3 Architecture · fetched 2026-11-19 -->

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

