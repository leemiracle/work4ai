<!-- source: DeepWiki mcp.deepwiki.com · repo Datalux/Osintgram · page 4 Core Components · fetched 2026-11-19 -->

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

