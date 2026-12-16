<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 3 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/images/cli_dark.png](examples/images/cli_dark.png)
- [examples/images/transition.png](examples/images/transition.png)
- [yark/cli.py](yark/cli.py)

</details>



This page documents the command-line interface (CLI) for Yark, a YouTube archiving tool. The CLI provides commands for creating, managing, refreshing, and viewing YouTube channel archives. For information about the underlying system architecture, see [System Architecture](#4).

## Overview

Yark's CLI is the primary interface for interacting with the system. It provides a set of commands that enable users to perform all core operations, including creating new archives, refreshing content, viewing archived content, and generating reports about changes.

```mermaid
flowchart TD
    User(["User"])
    CLI["CLI Interface"]
    Commands{{"Commands"}}
    New["new command"]
    Refresh["refresh command"]
    View["view command"]
    Report["report command"]
    Channel["Channel Management"]
    Viewer["Web Viewer"]
    Reporter["Reporting System"]
    
    User --> CLI
    CLI --> Commands
    Commands --> New
    Commands --> Refresh
    Commands --> View
    Commands --> Report
    
    New --> Channel
    Refresh --> Channel
    View --> Viewer
    Report --> Reporter
```

Sources: [yark/cli.py:1-229]()

## Command Structure

The CLI parses arguments provided by the user and dispatches to the appropriate functionality based on the command name.

```mermaid
classDiagram
    class CLI {
        +_cli()
        +HELP: str
    }
    
    class Commands {
        +new
        +refresh
        +view
        +report
        +help
        +version
    }
    
    class ChannelOperations {
        +Channel.new()
        +Channel.load()
        +channel.metadata()
        +channel.download()
        +channel.commit()
    }
    
    class ViewerOperations {
        +viewer()
        +launch_browser()
    }
    
    class ReportOperations {
        +reporter.interesting_changes()
        +reporter.print()
    }
    
    CLI --> Commands
    Commands --> ChannelOperations
    Commands --> ViewerOperations
    Commands --> ReportOperations
```

Sources: [yark/cli.py:16-213]()

## Basic Usage

The basic syntax for using Yark's CLI is:

```
yark [command] [arguments] [options]
```

If no arguments are provided, or if invalid commands are given, Yark displays a help message with available commands and basic usage examples.

Sources: [yark/cli.py:12-13](), [yark/cli.py:18-26]()

## Core Commands

### new

Creates a new archive for a YouTube channel.

**Syntax:**
```
yark new [name] [url]
```

**Arguments:**
- `name`: The name for your archive (e.g., "foobar")
- `url`: The URL of the YouTube channel to archive

**Example:**
```
yark new foobar https://www.youtube.com/channel/UCSMdm6bUYIBN0KfS2CVuEPA
```

This command creates a new archive directory with the specified name and initializes it with the channel's metadata.

Sources: [yark/cli.py:38-49](), [README.md:22-26]()

### refresh

Updates an existing archive with new content and metadata from the YouTube channel.

**Syntax:**
```
yark refresh [name] [options]
```

**Arguments:**
- `name`: The name of the archive to refresh

**Options:**
- `--videos=[max]`: Maximum number of recent videos to download
- `--shorts=[max]`: Maximum number of recent shorts to download
- `--livestreams=[max]`: Maximum number of recent livestreams to download
- `--skip-metadata`: Skip downloading metadata updates
- `--skip-download`: Skip downloading video content
- `--format=[str]`: Use a custom yt-dlp format string for downloads

**Examples:**
```
yark refresh demo
yark refresh demo --videos=5
yark refresh demo --shorts=2 --livestreams=25
yark refresh demo --skip-download
```

The refresh command updates metadata for the channel and downloads any new content based on the specified options. After the refresh completes, Yark displays a report of changes since the last refresh.

Sources: [yark/cli.py:52-136](), [README.md:28-36]()

### view

Launches a web-based viewer to browse and interact with archived content.

**Syntax:**
```
yark view [name] [options]
```

**Arguments:**
- `name`: (Optional) The name of the archive to view immediately. If omitted, starts at the archive selection page.

**Options:**
- `--host=[str]`: Custom host address to serve from (default: 127.0.0.1)
- `--port=[int]`: Custom port number to use (default: 7667)

**Examples:**
```
yark view foobar
yark view foobar --port=80
yark view foobar --port=1234 --host=0.0.0.0
```

This command starts a local web server and opens a browser window to display the archived content. The web interface allows for browsing videos, viewing metadata history, and adding notes.

Sources: [yark/cli.py:139-197](), [README.md:38-53]()

### report

Generates a report of the most interesting changes in an archive.

**Syntax:**
```
yark report [name]
```

**Arguments:**
- `name`: The name of the archive to generate a report for

**Example:**
```
yark report foobar
```

This command analyzes the archive and displays a report highlighting significant changes, such as added or deleted videos, or metadata updates.

Sources: [yark/cli.py:199-207]()

## Command Execution Flow

The following diagram illustrates how commands flow through the system:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI (_cli function)"
    participant Channel as "Channel Management"
    participant Viewer as "Web Viewer"
    participant Reporter as "Reporter System"
    
    User->>CLI: yark [command] [args]
    
    alt new command
        CLI->>Channel: Channel.new(path, url)
        Channel-->>CLI: Archive created
    else refresh command
        CLI->>CLI: Parse configuration options
        CLI->>Channel: Channel.load(name)
        alt not skip_metadata
            CLI->>Channel: channel.metadata()
            CLI->>Channel: channel.commit()
        end
        alt not skip_download
            CLI->>Channel: channel.download(config)
        end
        CLI->>Reporter: reporter.print()
    else view command
        CLI->>CLI: Parse host/port options
        CLI->>Viewer: Create viewer app
        CLI->>User: Open web browser
        CLI->>Viewer: Start web server
    else report command
        CLI->>Channel: Channel.load(name)
        CLI->>Reporter: reporter.interesting_changes()
    end
    
    CLI-->>User: Display results
```

Sources: [yark/cli.py:16-213]()

## Configuration Objects

The refresh command uses a `DownloadConfig` object to control what content is downloaded and how it is processed.

```mermaid
classDiagram
    class DownloadConfig {
        +max_videos: int
        +max_livestreams: int
        +max_shorts: int
        +skip_download: bool
        +skip_metadata: bool
        +format: str
        +submit()
    }
    
    class CLI {
        +parse_arguments()
        +configure_download()
    }
    
    class Channel {
        +download(config: DownloadConfig)
        +metadata()
    }
    
    CLI --> DownloadConfig : creates
    DownloadConfig --> Channel : configures
```

Sources: [yark/cli.py:67-120]()

## Error Handling

The CLI implements error handling for various scenarios:

1. Missing arguments
2. Invalid commands
3. Non-existent archives
4. Invalid configuration values

Error messages are displayed to the user with clear descriptions of the issues and, when appropriate, suggestions for resolution.

```mermaid
flowchart TB
    A["User Input"]
    B{"Valid Command?"}
    C{"Sufficient Arguments?"}
    D{"Archive Exists?"}
    E{"Valid Config?"}
    F["Execute Command"]
    G["Display Help"]
    H["Display Error"]
    
    A --> B
    B -->|No| G
    B -->|Yes| C
    C -->|No| H
    C -->|Yes| D
    D -->|No| H
    D -->|Yes| E
    E -->|No| H
    E -->|Yes| F
```

Sources: [yark/cli.py:21-26](), [yark/cli.py:43-46](), [yark/cli.py:62-64](), [yark/cli.py:210-213](), [yark/cli.py:216-219]()

## CLI Source Code Structure

The Yark CLI is implemented in the `cli.py` file, with the main entry point being the `_cli()` function. The file contains:

1. The main CLI function that parses arguments and executes commands
2. Helper functions for error handling
3. Command-specific logic for each operation

The CLI integrates with other Yark components through the `Channel` class for archive management, the `viewer()` function for the web interface, and the reporting system for displaying changes.

Sources: [yark/cli.py:1-229]()

---

