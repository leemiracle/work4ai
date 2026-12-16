# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This page provides a high-level introduction to Yark, a YouTube archiving tool. It covers the purpose, key components, and basic workflows of the system. For detailed information about installation, see [Installation and Setup](#2), and for command-line usage, see [Command Line Interface](#3).

## What is Yark?

Yark is a specialized command-line utility designed for archiving YouTube channels. It enables users to:

- Download videos, metadata, and thumbnails from YouTube channels
- Track changes to video properties (titles, descriptions, view counts) over time
- Browse archived content through a local web-based interface
- Generate reports about changes since the last archive update

The system creates self-contained archives that store both the downloaded content and its associated metadata in a structured format.

Sources: [README.md:1-10](), [pyproject.toml:2-5]()

## System Architecture

**Title: Yark Core Components**
```mermaid
graph TD
    User(("User")) --> CLI["CLI Interface (yark.cli)"]
    CLI --> Channel["Channel Manager (yark.channel)"]
    CLI --> Viewer["Web Viewer (yark.viewer)"]
    CLI --> Reporter["Reporter (yark.reporter)"]
    
    Channel --> VideoMgr["Video Manager (yark.video)"]
    Channel --> YTDLP["yt-dlp Integration"]
    
    VideoMgr --> Element["Element (Change Tracking)"]
    VideoMgr --> Thumbnail["Thumbnail Management"]
    VideoMgr --> Note["Note System"]
    
    Viewer --> FlaskApp["Flask Web Server"]
    
    Channel --> ArchiveStorage["Archive Storage (yark.json)"]
```

Sources: [README.md:12-56](), [pyproject.toml:16-21]()

The system is organized into several key components:

- **CLI Interface**: Entry point for user commands
- **Channel Manager**: Core component for managing YouTube channel archives
- **Video Manager**: Handles video metadata and content
- **Web Viewer**: Flask-based interface for browsing archived content
- **Reporter**: Tracks and reports changes between archive updates

For detailed information on these components, see [System Architecture](#4).

## User Workflow

**Title: Yark Command Workflow**
```mermaid
flowchart LR
    User(("User")) --> New["yark new"]
    User --> Refresh["yark refresh"]
    User --> View["yark view"]
    User --> Report["yark report"]
    
    New --> CreateArchive["Create Channel Archive"]
    CreateArchive --> InitialMetadata["Download Initial Metadata"]
    
    Refresh --> LoadArchive["Load Existing Archive"]
    LoadArchive --> UpdateMetadata["Update Metadata"]
    UpdateMetadata --> DownloadContent["Download New Content"]
    DownloadContent --> ReportChanges["Generate Change Report"]
    
    View --> LaunchServer["Launch Web Server"]
    LaunchServer --> OpenBrowser["Open Browser Interface"]
    
    Report --> ShowChanges["Display Interesting Changes"]
```

Sources: [README.md:20-48]()

## Core Commands

The primary way users interact with Yark is through four main commands:

| Command | Format | Description |
|---------|--------|-------------|
| new | `yark new <name> <url>` | Creates a new archive for a YouTube channel |
| refresh | `yark refresh <name>` | Updates an existing archive with new content |
| view | `yark view <name>` | Opens a web interface to browse the archive |
| report | `yark report <name>` | Shows interesting changes since the last refresh |

Sources: [README.md:20-48](), [pyproject.toml:24-25]()

## Archive Format

**Title: Yark Archive Structure**
```mermaid
graph TD
    Archive["Archive Directory (<name>/)"] --> Metadata["yark.json (Metadata File)"]
    Archive --> Backup["yark.bak (Backup File)"]
    Archive --> VideoDir["videos/ (Directory)"]
    Archive --> ThumbnailDir["thumbnails/ (Directory)"]
    
    Metadata --> ChannelData["Channel Metadata"]
    Metadata --> VideosData["Videos Collection"]
    Metadata --> LivestreamsData["Livestreams Collection"]
    Metadata --> ShortsData["Shorts Collection"]
    
    VideoDir --> VideoFiles["Video Files (id.*)"]
    ThumbnailDir --> ThumbnailFiles["Thumbnail Files (hash.png)"]
```

Sources: [README.md:64-76]()

Yark creates a structured directory for each archive containing:

- A JSON metadata file (`yark.json`) with all channel and video information
- A backup file (`yark.bak`) to protect against data corruption
- Directories for videos and thumbnails with appropriate files

For more information on the archive format and structure, see [Archive Format](#5).

## Data Model

**Title: Yark Core Data Classes**
```mermaid
classDiagram
    class Channel {
        +url: str
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
        +reporter: Reporter
        +download(config)
        +commit()
    }
    
    class Video {
        +id: str
        +title: Element
        +description: Element
        +views: Element
        +likes: Element
        +thumbnail: Thumbnail
        +notes: list[Note]
        +update(entry)
    }
    
    class Element {
        +inner: dict[datetime, Any]
        +update(kind, data)
        +changed(): bool
    }
    
    class Reporter {
        +added: list
        +deleted: list
        +updated: list
        +interesting_changes()
    }
    
    Channel "1" --> "*" Video
    Video "1" --> "*" Element
    Video "1" --> "1" Thumbnail
    Video "1" --> "*" Note
    Channel "1" --> "1" Reporter
```

Sources: [README.md:47-52]()

The system uses a structured data model to track changes over time, with the `Element` class storing historical values for video properties like title and view count. Each channel contains collections of videos, livestreams, and shorts, and the `Reporter` tracks changes between archive updates.

For more detailed information on Yark's components and architecture, see [System Architecture](#4).

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed instructions for installing Yark (YouTube Archiving) and setting up your first archive. The guide covers prerequisites, installation methods, initial configuration, and basic archive setup. For information about using Yark's command-line interface after installation, see [Command Line Interface](#3).

## Prerequisites

Before installing Yark, ensure your system meets the following requirements:

| Requirement | Details | Required/Optional |
|-------------|---------|-------------------|
| Python | Version 3.9 or higher | Required |
| FFmpeg | Any recent version | Optional but recommended for video conversion |
| Disk Space | Varies based on archive size | Required |
| Internet Connection | Required for downloading videos and metadata | Required |

Sources: [README.md:12-14](), [pyproject.toml:17]()

## Installation Methods

### Standard Installation (Recommended)

The simplest way to install Yark is using pip:

```shell
pip3 install yark
```

This will install Yark and all its dependencies. To verify your installation was successful, run:

```shell
yark --version
```

Sources: [README.md:16-18](), [pyproject.toml:24-25]()

### Installation from Source

For development purposes or to access the latest features, you can install Yark directly from the GitHub repository:

```shell
git clone https://github.com/Owez/yark
cd yark
pip install -e .
```

## Installation Architecture

The following diagram illustrates the installation process and how Yark's dependencies are structured:

```mermaid
flowchart TD
    User(["User"]) -->|"pip install yark"| PIP["pip"]
    PIP -->|"installs"| Yark["yark package"]
    Yark -->|"registers"| CLI["CLI entry point<br>yark.cli:_cli"]
    
    subgraph "Primary Dependencies"
        YT_DLP["yt-dlp<br>v2024.10.07"]
        Flask["Flask<br>v2.3.1+"]
        Requests["requests<br>v2.28.2+"]
        Progress["progress<br>v1.6"]
        Colorama["colorama<br>v0.4.6+"]
    end
    
    Yark -->|"depends on"| YT_DLP
    Yark -->|"depends on"| Flask
    Yark -->|"depends on"| Requests
    Yark -->|"depends on"| Progress
    Yark -->|"depends on"| Colorama
    
    subgraph "External Requirements"
        Python["Python 3.9+"]
        FFmpeg["FFmpeg<br>(optional)"]
    end
    
    Yark -->|"requires"| Python
    YT_DLP -->|"uses if available"| FFmpeg
```

Sources: [pyproject.toml:16-22](), [README.md:12-18]()

## Creating Your First Archive

After installing Yark, you can create your first archive by following these steps:

1. Choose a name for your archive (e.g., "channel_name")
2. Find the YouTube channel URL you want to archive
3. Run the `yark new` command:

```shell
yark new channel_name https://www.youtube.com/channel/CHANNEL_ID
```

4. Download videos and metadata using the refresh command:

```shell
yark refresh channel_name
```

Sources: [README.md:22-32]()

## Archive Creation Process

The following diagram illustrates what happens when you create a new archive:

```mermaid
sequenceDiagram
    actor User
    participant CLI as "yark CLI"
    participant Channel as "Channel Module"
    participant YT_DLP as "yt-dlp Module"
    participant FS as "File System"
    
    User->>CLI: yark new channel_name channel_url
    CLI->>Channel: Create new Channel(path, url)
    Channel->>FS: Create directory structure
    FS-->>Channel: Directory created
    Channel->>YT_DLP: Fetch initial metadata
    YT_DLP-->>Channel: Return channel metadata
    Channel->>FS: Write yark.json
    Channel-->>CLI: Channel initialized
    CLI-->>User: Archive created successfully
    
    Note over User,FS: After creation, run "yark refresh channel_name" to download content
```

Sources: [README.md:22-32](), [pyproject.toml:1-36]()

## Archive Structure

When you create an archive, Yark establishes a directory structure that follows this pattern:

```mermaid
flowchart TD
    ArchiveRoot["archive_name/"] -->|"contains"| MetadataFile["yark.json<br>Archive metadata"]
    ArchiveRoot -->|"contains"| BackupFile["yark.bak<br>Backup metadata"]
    ArchiveRoot -->|"contains"| VideosDir["videos/<br>Directory for video files"]
    ArchiveRoot -->|"contains"| ThumbnailsDir["thumbnails/<br>Directory for thumbnails"]
    
    MetadataFile -->|"stores"| ChannelInfo["Channel metadata"]
    MetadataFile -->|"stores"| VideosList["List of videos"]
    MetadataFile -->|"stores"| LivesList["List of livestreams"]
    MetadataFile -->|"stores"| ShortsList["List of shorts"]
    
    VideosDir -->|"contains"| VideoFiles["video_id.*<br>Video files"]
    ThumbnailsDir -->|"contains"| ThumbFiles["hash.png<br>Thumbnail files"]
```

Sources: [README.md:64-76]()

## Integration with System Components

This diagram shows how the installation and setup process connects to Yark's core components:

```mermaid
flowchart LR
    User(["User"]) -->|"installs"| Yark["Yark Package"]
    User -->|"creates archive"| CLI["CLI Interface<br>yark.cli"]
    
    CLI -->|"new command"| Channel["Channel Manager<br>yark/channel.py"]
    CLI -->|"refresh command"| Channel
    
    subgraph "Core Components"
        Channel -->|"manages"| Video["Video Manager<br>yark/video.py"]
        Channel -->|"uses"| Downloader["Downloader<br>(yt-dlp)"]
        Channel -->|"manages"| Reporter["Reporter<br>yark/reporter.py"]
    end
    
    subgraph "File System"
        ArchiveDir["Archive Directory"]
        MetadataFile["yark.json"]
        VideoFiles["Video Files"]
        ThumbnailFiles["Thumbnail Files"]
    end
    
    Channel -->|"creates/maintains"| ArchiveDir
    Channel -->|"writes/reads"| MetadataFile
    Downloader -->|"downloads"| VideoFiles
    Downloader -->|"downloads"| ThumbnailFiles
```

Sources: [README.md:20-47](), [pyproject.toml:1-36]()

## Verifying Installation

To ensure Yark is properly installed and working, you can perform these verification steps:

1. Check the version:
   ```shell
   yark --version
   ```

2. List available commands:
   ```shell
   yark --help
   ```

3. Create a test archive with a small YouTube channel to verify functionality:
   ```shell
   yark new test_channel https://www.youtube.com/channel/CHANNEL_ID
   yark refresh test_channel
   ```

If these commands execute without errors, your Yark installation is working correctly.

## Common Installation Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| Missing dependencies | Python packages not installed | Run `pip install -r requirements.txt` |
| FFmpeg not found | FFmpeg not installed or not in PATH | Install FFmpeg and add to system PATH |
| Permission denied | Insufficient permissions | Use `sudo pip install yark` on Linux/Mac or run as administrator on Windows |
| Python version error | Using Python version below 3.9 | Update Python to version 3.9 or higher |

Sources: [README.md:12-14](), [pyproject.toml:17]()

## Next Steps

After successfully installing Yark and creating your first archive, you can:

1. Learn about the full set of commands by viewing the [Command Line Interface](#3) documentation
2. Understand the [System Architecture](#4) for more detail on how Yark works
3. See advanced [Usage Examples](#6) for more complex archiving scenarios

Sources: [README.md:38-51]()

---

# Page: Command Line Interface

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [yark/__init__.py](yark/__init__.py)
- [yark/channel.py](yark/channel.py)
- [yark/errors.py](yark/errors.py)

</details>



This document provides a high-level overview of Yark's software architecture, explaining how its core components interact and function together to enable YouTube channel archiving. For details on how to use Yark, please refer to the [Command Line Interface](#3) documentation.

## System Overview

Yark's architecture follows a modular design with clear separation of concerns. The system is built around a central Channel Management component that coordinates with other specialized components for metadata retrieval, video downloading, and web-based archive viewing.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "Core Components"
        ChannelManager["Channel Manager\n(channel.py)"]
        VideoManager["Video Manager\n(video.py)"]
        Downloader["Downloader\n(yt-dlp integration)"]
        Reporter["Reporter\n(reporter.py)"]
    end
    
    subgraph "User Interfaces"
        CLI["CLI Interface\n(cli.py)"]
        WebViewer["Web Viewer\n(viewer.py)"]
    end
    
    subgraph "Storage"
        ArchiveStorage["Archive Storage\n(yark.json)"]
        VideoFiles["Video Files\n(/videos directory)"]
        ThumbnailFiles["Thumbnail Files\n(/thumbnails directory)"]
    end
    
    User((("User"))) --> CLI
    CLI --> ChannelManager
    CLI --> WebViewer
    CLI --> Reporter
    
    ChannelManager --> VideoManager
    ChannelManager --> Downloader
    ChannelManager --> Reporter
    
    VideoManager --> ThumbnailFiles
    VideoManager --> ArchiveStorage
    
    ChannelManager --> VideoFiles
    ChannelManager --> ArchiveStorage
    
    WebViewer --> ArchiveStorage
    WebViewer --> VideoFiles
    WebViewer --> ThumbnailFiles
    
    Reporter --> ArchiveStorage
```

Sources: [yark/channel.py:1-764](), [yark/__init__.py:1-34]()

## Core Components

### Channel Manager

The Channel Manager is the central component responsible for coordinating all archive operations. It manages the lifecycle of YouTube channel archives, handles metadata retrieval, and orchestrates video downloads.

#### Key Classes and Functions

- `Channel` class: Represents a YouTube channel archive
  - `new(path, url)`: Creates a new channel archive
  - `load(path)`: Loads an existing channel archive
  - `metadata()`: Retrieves and updates channel metadata
  - `download(config)`: Downloads videos according to configuration
  - `commit()`: Saves changes to the archive file
  - `search(id)`: Finds a video by ID within the archive

- `DownloadConfig` class: Configuration for download operations
  - Controls what types and how many videos to download

```mermaid
classDiagram
    class Channel {
        +path: Path
        +version: int
        +url: str
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
        +reporter: Reporter
        +new(path, url): Channel
        +load(path): Channel
        +metadata()
        +download(config)
        +commit()
        +search(id): Video
    }
    
    class DownloadConfig {
        +max_videos: Optional[int]
        +max_livestreams: Optional[int]
        +max_shorts: Optional[int]
        +skip_download: bool
        +skip_metadata: bool
        +format: Optional[str]
        +submit()
    }
    
    Channel -- DownloadConfig: uses
```

Sources: [yark/channel.py:121-616](), [yark/channel.py:39-79]()

### Metadata Retrieval Process

The Channel Manager retrieves metadata from YouTube using the following process:

1. The `metadata()` method initiates metadata download
2. `_download_metadata()` uses yt-dlp to fetch data from YouTube
3. `_parse_metadata()` processes the downloaded data
4. `_parse_metadata_videos()` updates or creates Video objects for each entry
5. Videos are categorized as regular videos, livestreams, or shorts

```mermaid
sequenceDiagram
    participant User
    participant Channel
    participant YoutubeDL
    participant Video
    
    User->>Channel: call metadata()
    Channel->>YoutubeDL: extract_info(url)
    YoutubeDL-->>Channel: return metadata
    
    loop For each video entry
        Channel->>Channel: _parse_metadata_videos()
        alt Video exists
            Channel->>Video: update(entry)
        else Video is new
            Channel->>Video: new(entry)
            Channel->>Reporter: report addition
        end
    end
    
    Channel->>User: metadata updated
```

Sources: [yark/channel.py:177-215](), [yark/channel.py:305-335]()

### Video Manager

The Video Manager handles individual video metadata, content storage, and associated elements such as thumbnails and notes.

#### Key Classes

- `Video`: Represents a YouTube video with metadata history
- `Element`: Tracks changes to individual metadata fields over time
- `Thumbnail`: Manages video thumbnails
- `Note`: Provides user annotation capability for videos

```mermaid
classDiagram
    class Video {
        +id: str
        +title: Element
        +description: Element
        +views: Element
        +likes: Element
        +thumbnail: Thumbnail
        +deleted: Element
        +notes: list[Note]
        +update(entry)
        +downloaded(): bool
        +url(): str
    }
    
    class Element {
        +inner: dict[datetime, Any]
        +update(kind, data)
        +current()
        +changed(): bool
    }
    
    class Thumbnail {
        +id: str
        +path: Path
        +new(url, video): Thumbnail
    }
    
    class Note {
        +id: str
        +timestamp: int
        +title: str
        +body: str
        +new(video, timestamp, title, body): Note
    }
    
    Video "1" --> "*" Element
    Video "1" --> "1" Thumbnail
    Video "1" --> "*" Note
```

Sources: [yark/__init__.py:10-15](), [yark/__init__.py:26]()

### Web Viewer

The Web Viewer is a Flask-based web application that allows users to browse and interact with their archives through a web interface. It renders archive content using Jinja2 templates and provides access to video files and thumbnails.

```mermaid
flowchart TD
    subgraph "Web Viewer Architecture"
        WebServer["Flask Web Server"]
        Routes["Flask Routes"]
        Templates["Jinja2 Templates"]
        
        Routes --> IndexRoute["/"]
        Routes --> ChannelRoute["/channel/<name>"]
        Routes --> VideoRoute["/channel/<name>/<kind>/<id>"]
        Routes --> VideoContentRoute["/archive/<name>/video/<file>"]
        Routes --> ThumbnailRoute["/archive/<name>/thumbnail/<id>"]
        
        WebServer --> Routes
    end
    
    subgraph "Templates"
        IndexTemplate["index.html"]
        ChannelTemplate["channel.html"]
        VideoTemplate["video.html"]
        
        IndexRoute --> IndexTemplate
        ChannelRoute --> ChannelTemplate
        VideoRoute --> VideoTemplate
    end
    
    subgraph "Storage Access"
        VideoContentRoute --> VideoStorage["Video Files"]
        ThumbnailRoute --> ThumbnailStorage["Thumbnail Files"]
        
        ChannelTemplate --> ChannelMetadata["Channel Metadata\n(from yark.json)"]
        VideoTemplate --> VideoMetadata["Video Metadata\n(from yark.json)"]
    end
    
    User((("User"))) --> WebServer
```

Sources: [yark/__init__.py:16](), [yark/__init__.py:27]()

### Reporting System

The Reporting System tracks and reports changes to archives, such as new videos, deleted videos, and metadata updates. It provides users with insights into how a channel's content has changed between refreshes.

```mermaid
classDiagram
    class Reporter {
        +added: list[Video]
        +deleted: list[Video]
        +updated: list[Video]
        +print()
        +interesting_changes()
    }
    
    class Channel {
        +reporter: Reporter
    }
    
    Channel "1" --> "1" Reporter
```

Sources: [yark/channel.py:128]()

## Data Architecture

### Archive Structure

Yark organizes archives in a directory structure with a central metadata file and dedicated directories for videos and thumbnails:

```mermaid
flowchart TD
    Archive["Archive Directory\n(named by user)"] --> Metadata["yark.json\n(All metadata)"]
    Archive --> Backup["yark.bak\n(Backup metadata)"]
    Archive --> VideoDir["videos/\n(Video files)"]
    Archive --> ThumbnailDir["thumbnails/\n(Thumbnail files)"]
    
    Metadata --> ChannelInfo["Channel metadata\n(url, version)"]
    Metadata --> VideosList["videos\n(array of video objects)"]
    Metadata --> LivestreamsList["livestreams\n(array of livestream objects)"]
    Metadata --> ShortsList["shorts\n(array of shorts objects)"]
    
    VideoDir --> VideoFiles["Video files\n(named by video ID)"]
    ThumbnailDir --> ThumbnailFiles["Thumbnail files\n(named by hash)"]
```

Sources: [README.md:63-76]()

### Metadata Format

The core metadata file (`yark.json`) contains a structured representation of the channel and its videos:

```
{
  "version": 3,
  "url": "https://www.youtube.com/channel/[CHANNEL_ID]",
  "videos": [
    {
      "id": "[VIDEO_ID]",
      "title": { "inner": { "[TIMESTAMP]": "Video Title" } },
      "description": { "inner": { "[TIMESTAMP]": "Video Description" } },
      "views": { "inner": { "[TIMESTAMP]": 1234 } },
      "likes": { "inner": { "[TIMESTAMP]": 123 } },
      "thumbnail": { "id": "[THUMBNAIL_ID]", "path": "thumbnails/[HASH].png" },
      "deleted": { "inner": { "[TIMESTAMP]": false } },
      "notes": []
    },
    // More videos...
  ],
  "livestreams": [
    // Livestream objects with same structure as videos
  ],
  "shorts": [
    // Shorts objects with same structure as videos
  ]
}
```

The `Element` class is used to track changes to metadata over time, with each entry containing a timestamp and a value. This enables historical tracking of changes to video attributes.

Sources: [yark/channel.py:604-612]()

### Archive Version Compatibility

Yark maintains backward compatibility with older archive formats through a version migration system:

- Version 1: Initial format with basic video information
- Version 2: Added support for livestreams and shorts
- Version 3: Added deleted video tracking

The `_migrate_archive` function automatically upgrades older archives to the current format when they are loaded.

Sources: [yark/channel.py:20-34](), [yark/channel.py:650-707]()

## Error Handling

Yark implements several custom exception classes to handle specific error scenarios:

| Exception | Purpose |
|-----------|---------|
| `ArchiveNotFoundException` | When an archive cannot be found |
| `VideoNotFoundException` | When a video cannot be found in an archive |
| `NoteNotFoundException` | When a note cannot be found in a video |
| `TimestampException` | When an invalid timestamp is provided |

The system also includes specialized error handling for download-related errors, with retry capability for transient issues.

Sources: [yark/errors.py:1-43](), [yark/channel.py:710-763]()

## Integration with External Systems

### YouTube Data Retrieval

Yark uses yt-dlp to interact with YouTube's services for metadata retrieval and video downloading. This integration is primarily handled in the Channel class:

```mermaid
sequenceDiagram
    participant Channel
    participant YoutubeDL
    participant YouTube as "YouTube API/Site"
    
    Channel->>YoutubeDL: create downloader with settings
    Channel->>YoutubeDL: extract_info(url)
    YoutubeDL->>YouTube: HTTP requests
    YouTube-->>YoutubeDL: metadata response
    YoutubeDL-->>Channel: parsed metadata
    
    Channel->>YoutubeDL: download videos
    YoutubeDL->>YouTube: HTTP requests
    YouTube-->>YoutubeDL: video content
    YoutubeDL-->>Channel: downloaded files
```

The system includes error handling and retry logic to deal with transient connection issues or YouTube-side errors.

Sources: [yark/channel.py:215-304](), [yark/channel.py:337-420]()

## Object Lifecycle Management

### Channel Creation and Loading

```mermaid
stateDiagram-v2
    [*] --> NewChannel: yark new
    [*] --> LoadChannel: yark refresh/view
    
    NewChannel --> MetadataRetrieval: Channel.new()
    LoadChannel --> MetadataRetrieval: Channel.load()
    
    MetadataRetrieval --> VideoDownload: metadata()
    VideoDownload --> ArchiveSaving: download(config)
    ArchiveSaving --> [*]: commit()
```

Sources: [yark/channel.py:130-146](), [yark/channel.py:154-175]()

## Conclusion

Yark's architecture provides a robust system for archiving YouTube content with its modular design, historical tracking of metadata changes, and flexible viewing capabilities. The system's key strengths include:

1. Clear separation of concerns between channel management, video management, and viewing
2. Detailed historical tracking of metadata changes
3. Resilient download process with error handling and retry capability
4. Clean web-based interface for browsing archived content

For more detailed information about specific components, please refer to the following sections:
- [Channel Management](#4.1)
- [Video Management](#4.2) 
- [Web Viewer](#4.3)
- [Reporting System](#4.4)

---

# Page: Channel Management

# Channel Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images/transition.png](examples/images/transition.png)
- [yark/channel.py](yark/channel.py)
- [yark/cli.py](yark/cli.py)

</details>



The Channel Management subsystem is the core component of Yark responsible for handling YouTube channel archives. This documentation covers how Yark manages YouTube channels, including the creation of archives, metadata retrieval, content downloading, and tracking changes to channels over time. For information about how individual videos are managed within a channel, see [Video Management](#4.2).

## Overview

The Channel Management subsystem provides functionality to:
- Create new channel archives
- Load existing archives
- Download and update metadata from YouTube
- Manage video downloads
- Track changes to channel content
- Persist archive data to disk

## Architecture

### Channel Management in Yark's Architecture

```mermaid
flowchart TB
    subgraph "CLI Interface"
        new["yark new"]
        refresh["yark refresh"]
        report["yark report"]
    end
    
    subgraph "Channel Management"
        Channel["Channel Class"]
        DownloadConfig["DownloadConfig Class"]
        VideoLogger["VideoLogger Class"]
    end
    
    subgraph "External API"
        YoutubeDL["yt-dlp API"]
    end
    
    subgraph "Storage"
        Archive["Archive Directory"]
        JSON["yark.json"]
        Backup["yark.bak"]
    end
    
    subgraph "Related Subsystems"
        Reporter["Reporter"]
        VideoManagement["Video Management"]
    end
    
    new --> Channel
    refresh --> Channel
    report --> Reporter
    
    Channel --> DownloadConfig
    Channel --> VideoLogger
    Channel --> YoutubeDL
    Channel --> Archive
    Channel --> JSON
    Channel --> Backup
    Channel --> Reporter
    Channel --> VideoManagement
    
    VideoLogger --> YoutubeDL
```

Sources: [yark/channel.py:121-129](), [yark/channel.py:39-79](), [yark/channel.py:81-118](), [yark/cli.py:15-213]()

### Core Components

```mermaid
classDiagram
    class Channel {
        +path: Path
        +version: int
        +url: str
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
        +reporter: Reporter
        +new(path, url): Channel
        +load(path): Channel
        +metadata()
        +download(config)
        +commit()
        +search(id): Video
    }
    
    class DownloadConfig {
        +max_videos: Optional[int]
        +max_livestreams: Optional[int]
        +max_shorts: Optional[int]
        +skip_download: bool
        +skip_metadata: bool
        +format: Optional[str]
        +submit()
    }
    
    class VideoLogger {
        +downloading(d)
        +debug(msg)
        +info(msg)
        +warning(msg)
        +error(msg)
    }
    
    class Video {
        +id: str
        +title: Element
        +description: Element
        +views: Element
        +likes: Element
        +thumbnail: Thumbnail
        +deleted: Element
        +notes: list[Note]
    }
    
    class Reporter {
        +added: list
        +deleted: list
        +updated: list
        +print()
        +interesting_changes()
    }
    
    Channel --> Video : manages
    Channel --> Reporter : uses
    Channel --> DownloadConfig : uses
    Channel --> VideoLogger : uses
```

Sources: [yark/channel.py:121-129](), [yark/channel.py:39-79](), [yark/channel.py:81-118]()

## Core Classes

### Channel Class

The `Channel` class is the primary component of the Channel Management subsystem, handling all aspects of YouTube channel archiving.

| Method | Purpose |
|--------|---------|
| `new(path, url)` | Creates a new channel archive at the specified path for the given YouTube URL |
| `load(path)` | Loads an existing channel archive from the specified path |
| `metadata()` | Downloads and parses metadata for all videos in the channel |
| `download(config)` | Downloads videos according to the provided configuration |
| `commit()` | Saves the channel data to disk |
| `search(id)` | Searches for a video with the given ID in the channel |

Sources: [yark/channel.py:121-615]()

### DownloadConfig Class

The `DownloadConfig` class provides configuration options for how videos should be downloaded.

| Property | Purpose |
|----------|---------|
| `max_videos` | Maximum number of regular videos to download |
| `max_livestreams` | Maximum number of livestreams to download |
| `max_shorts` | Maximum number of shorts to download |
| `skip_download` | Flag to skip downloading videos entirely |
| `skip_metadata` | Flag to skip downloading metadata |
| `format` | Custom yt-dlp format string for advanced users |

Sources: [yark/channel.py:39-79]()

### VideoLogger Class

The `VideoLogger` class provides logging functionality for video downloads, including progress reporting.

Sources: [yark/channel.py:81-118]()

## Channel Creation and Loading

### Creating a New Channel Archive

New channel archives are created using the static `Channel.new()` method, which:
1. Initializes a new `Channel` object
2. Sets the path and YouTube URL
3. Creates empty lists for videos, livestreams, and shorts
4. Initializes a reporter for tracking changes
5. Commits the initial archive structure to disk

```mermaid
sequenceDiagram
    participant CLI as "CLI"
    participant Channel as "Channel Class"
    participant FS as "File System"
    
    CLI->>Channel: new(path, url)
    Channel->>Channel: Initialize empty lists
    Channel->>Channel: Create Reporter
    Channel->>Channel: commit()
    Channel->>FS: Create directory structure
    Channel->>FS: Write initial yark.json
    Channel-->>CLI: Return Channel object
```

Sources: [yark/channel.py:131-146](), [yark/cli.py:38-49]()

### Loading an Existing Channel Archive

Existing archives are loaded using the static `Channel.load()` method, which:
1. Verifies the archive exists at the specified path
2. Loads the archive data from the yark.json file
3. Checks and migrates the archive version if necessary
4. Constructs a Channel object from the loaded data

Sources: [yark/channel.py:154-175](), [yark/cli.py:122-136]()

### Archive Version Migration

Yark maintains backward compatibility through version migration:
- Archives have a version number (current: 3)
- When loading an archive with an older version, it's automatically migrated
- A backup of the original archive is created before migration
- Each version change includes specific migration logic

Sources: [yark/channel.py:20-34](), [yark/channel.py:650-707]()

## Metadata Management

### Downloading Channel Metadata

The `metadata()` method is responsible for retrieving channel metadata from YouTube:
1. Displays a progress spinner during the download
2. Uses yt-dlp to fetch metadata for the channel
3. Handles errors and retries when necessary
4. Passes the downloaded metadata to the parser

The downloading process is implemented in `_download_metadata()`, which:
1. Configures yt-dlp with appropriate settings
2. First downloads "flat" metadata for all videos
3. Then fetches detailed metadata for each video
4. Handles various error conditions with retries

Sources: [yark/channel.py:177-214](), [yark/channel.py:215-303]()

### Parsing Metadata

The `_parse_metadata()` method processes the downloaded metadata:
1. Separates content into regular videos, livestreams, and shorts
2. Calls `_parse_metadata_videos()` for each content type
3. Checks for deleted videos

The `_parse_metadata_videos()` method:
1. Displays a progress spinner during parsing
2. Updates existing videos with new metadata
3. Adds new videos to the appropriate list
4. Sorts videos by newest first

Sources: [yark/channel.py:305-331](), [yark/channel.py:491-541]()

## Content Download Management

### Download Configuration

The `DownloadConfig` class provides options for controlling what content to download:
- Set maximum number of videos, livestreams, and shorts to download
- Skip downloading content entirely
- Skip metadata updates
- Specify custom download format

The `submit()` method normalizes the configuration:
- If any maximum is specified but others are not, sets unspecified maximums to 0
- If all maximums are 0, automatically sets `skip_download` to true

Sources: [yark/channel.py:39-79](), [yark/cli.py:63-120]()

### Download Process

The `download()` method handles downloading videos:
1. Cleans up any partial downloads from previous runs
2. Configures yt-dlp with appropriate settings
3. Curates a list of videos to download based on configuration
4. Downloads videos with progress reporting
5. Handles errors and retries

```mermaid
flowchart TD
    start[Start download] --> clean["_clean_parts()"]
    clean --> curate["_curate(config)"]
    curate --> check{Any videos to download?}
    check -->|No| done[Done]
    check -->|Yes| download["ydl.download(urls)"]
    
    download --> error{Error?}
    error -->|No| done
    error -->|Yes| handleError["Handle error"]
    
    handleError --> deleted{Video deleted?}
    deleted -->|Yes| skipVideo["Skip video"]
    deleted -->|No| retryCheck{Max retries reached?}
    
    skipVideo --> curate
    
    retryCheck -->|No| wait["Wait and retry"]
    retryCheck -->|Yes| fail["Exit with error"]
    
    wait --> download
```

Sources: [yark/channel.py:337-421](), [yark/channel.py:441-473]()

### Error Handling

Yark implements robust error handling for downloads:
- Retries downloads up to 5 times
- Special handling for private or deleted videos
- Detailed error messages for common failure cases
- Backoff delay between retries

Sources: [yark/channel.py:710-763](), [yark/channel.py:618-647]()

## Archive Persistence

### Archive Structure

A Yark archive consists of:
- A directory with the channel name
- A yark.json file containing all metadata
- A yark.bak backup file
- videos/ directory for downloaded video files
- thumbnails/ directory for downloaded thumbnail images

### Commit Process

The `commit()` method persists the channel data to disk:
1. Creates a backup of the existing yark.json file
2. Ensures all required directories exist
3. Converts the Channel object to a dictionary
4. Writes the dictionary to yark.json

Sources: [yark/channel.py:475-490](), [yark/channel.py:567-583](), [yark/channel.py:604-612]()

## Reporting System

The Channel class maintains a `reporter` property (an instance of the `Reporter` class) that tracks:
- Added videos
- Deleted videos
- Updated video metadata

Changes are tracked during metadata parsing and video download operations. For more information about the reporting system, see [Reporting System](#4.4).

Sources: [yark/channel.py:121-129](), [yark/channel.py:491-549]()

## CLI Integration

The Channel Management subsystem is integrated with the CLI through the following commands:
- `yark new [name] [url]` - Creates a new channel archive
- `yark refresh [name] [args?]` - Updates an existing channel archive
- `yark report [name]` - Generates a report of changes to a channel

Sources: [yark/cli.py:38-49](), [yark/cli.py:52-136](), [yark/cli.py:199-207]()

## Future Development Considerations

When developing or extending the Channel Management subsystem, consider:
- The current archive format version (ARCHIVE_COMPAT = 3)
- The migration path for archives when making format changes
- The error handling and retry logic for robust downloads
- The separation of metadata retrieval and content download operations

Sources: [yark/channel.py:20-34]()

---

# Page: Video Management

# Video Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yark/channel.py](yark/channel.py)
- [yark/video.py](yark/video.py)

</details>



## Purpose and Scope

This document details how Yark manages videos, thumbnails, and associated metadata throughout the archiving process. It covers the data model for representing YouTube videos, the element system for tracking historical changes to video attributes, thumbnail management, and the note system for user annotations. For information about downloading and managing entire channels, see [Channel Management](#4.1), and for information about viewing archived content, see [Web Viewer](#4.3).

## Video Data Model

The core of Yark's video management system is the `Video` class, which represents a single YouTube video with its metadata and associated objects. Each video belongs to a `Channel` and tracks various attributes over time.

```mermaid
classDiagram
    class Video {
        +id: str
        +uploaded: datetime
        +width: int
        +height: int
        +title: Element
        +description: Element
        +views: Element
        +likes: Element
        +thumbnail: Element
        +deleted: Element
        +notes: list[Note]
        +channel: Channel
        +update(entry)
        +downloaded(): bool
        +url(): str
    }
    
    class Element {
        +video: Video
        +inner: dict[datetime, Any]
        +update(kind, data)
        +current()
        +changed(): bool
    }
    
    class Thumbnail {
        +video: Video
        +id: str
        +path: Path
        +new(url, video): Thumbnail
        +load(id, video): Thumbnail
    }
    
    class Note {
        +video: Video
        +id: str
        +timestamp: int
        +title: str
        +body: Optional[str]
        +new(video, timestamp, title, body): Note
    }
    
    class Channel {
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
    }
    
    Video "1" --> "*" Element: has
    Video "1" --> "*" Note: has
    Video --> "1" Channel: belongs to
    Element ..> Thumbnail: may contain
```

Sources: [yark/video.py:18-170](), [yark/channel.py:121-128]()

Each `Video` object contains several properties:
- Basic properties like `id`, `uploaded`, `width`, and `height`
- Dynamic properties tracked via the `Element` system: `title`, `description`, `views`, `likes`, `thumbnail`, and `deleted` status
- A list of user-added `Note` objects
- A reference to its parent `Channel`

The `Video` class provides methods to update metadata, check if the video has been downloaded, and generate URLs.

## Element System for Historical Tracking

One of the key features of Yark is its ability to track changes to video metadata over time. This is implemented through the `Element` class, which stores a history of values for a given attribute.

```mermaid
sequenceDiagram
    participant Y as "YouTube API"
    participant C as "Channel"
    participant V as "Video"
    participant E as "Element"
    participant R as "Reporter"
    
    Y ->> C: Video metadata
    C ->> V: update(entry)
    V ->> E: update("title", new_title)
    
    alt Value has changed
        E ->> E: Store new value with timestamp
        E ->> R: Report change
    end
    
    Note over E: Element inner structure:<br>{datetime1: value1,<br>datetime2: value2, ...}
```

Sources: [yark/video.py:199-264]()

The `Element` class works as follows:
- It contains an `inner` dictionary mapping timestamps (`datetime` objects) to values
- When a value is updated, the new value is stored with the current timestamp if it differs from the current value
- The `current()` method returns the most recent value
- The `changed()` method checks if the value has been modified from its original state

This approach allows Yark to keep a complete history of changes to video attributes, which is useful for tracking how videos evolve over time.

## Thumbnail Management

Yark downloads and stores thumbnails for each video, using the `Thumbnail` class to manage this process.

```mermaid
flowchart TD
    V["Video"] -->|has| TE["thumbnail: Element"]
    TE -->|contains| T["Thumbnail"]
    T -->|stored at| P["Path in thumbnails/ directory"]
    
    subgraph "Thumbnail Creation Process"
        YT["YouTube Thumbnail URL"] --> DL["Download Image"]
        DL --> H["Generate Hash ID"]
        H --> S["Save to thumbnails/hash_id.webp"]
    end
```

Sources: [yark/video.py:267-320]()

Key features of thumbnail management:
- Thumbnails are downloaded from YouTube using the video's thumbnail URL
- Each thumbnail is assigned a unique ID generated by hashing the image content
- Thumbnails are stored in the `thumbnails/` directory with filenames based on their hash IDs
- The `Thumbnail` class provides methods to create new thumbnails and load existing ones

The hash-based ID system ensures that identical thumbnails are not stored multiple times, saving storage space.

## Note System

Yark allows users to add notes to videos, which can be used to mark important points or add commentary.

```mermaid
classDiagram
    class Note {
        +video: Video
        +id: str
        +timestamp: int
        +title: str
        +body: Optional[str]
        +new(video, timestamp, title, body): Note
    }
    
    class Video {
        +notes: list[Note]
        +search(id): Note
    }
    
    Video "1" --> "*" Note: contains
    Note --> "1" Video: references
```

Sources: [yark/video.py:322-360]()

The `Note` class has the following attributes:
- `id`: A unique identifier (UUID)
- `timestamp`: The time position in the video (in seconds)
- `title`: A short title for the note
- `body`: Optional detailed text content

Notes are stored as part of the video's metadata in the archive file. The `Video` class provides a `search` method to find notes by their ID.

## Video Download Process

The video download process is primarily managed by the `Channel` class but is a key part of video management.

```mermaid
flowchart TD
    subgraph "Download Configuration"
        DC["DownloadConfig"]
        DC -->|controls| MV["max_videos"]
        DC -->|controls| ML["max_livestreams"]
        DC -->|controls| MS["max_shorts"]
        DC -->|controls| SD["skip_download"]
        DC -->|controls| SM["skip_metadata"]
        DC -->|controls| FMT["format"]
    end
    
    C["Channel"] -->|calls| DL["download(config)"]
    DL -->|uses| DC
    DL -->|calls| CL["_clean_parts()"]
    DL -->|calls| CR["_curate(config)"]
    CR -->|returns| NDV["List of undownloaded videos"]
    
    NDV -->|passed to| YDL["YoutubeDL"]
    YDL -->|downloads| V["Videos to videos/ directory"]
    
    E["Exceptions"] -->|handled by| EH["_err_dl() and _skip_video()"]
```

Sources: [yark/channel.py:337-422](), [yark/channel.py:39-79]()

The download process works as follows:
1. The `Channel.download()` method is called with a `DownloadConfig` object
2. Old partial downloads are cleaned up with `_clean_parts()`
3. The `_curate()` method selects videos that haven't been downloaded yet
4. The YouTube downloader (`YoutubeDL`) is used to download the videos
5. Videos are saved to the `videos/` directory with filenames based on their IDs
6. Any exceptions are handled by either retrying or skipping problematic videos

The `DownloadConfig` class controls which videos are downloaded:
- `max_videos`, `max_livestreams`, and `max_shorts` limit the number of each type
- `skip_download` can bypass actual downloading to just update metadata
- `format` specifies the desired video format

## Metadata Management

Metadata management is a crucial part of video management, involving both fetching data from YouTube and tracking changes over time.

```mermaid
flowchart TD
    C["Channel"] -->|calls| M["metadata()"]
    M -->|calls| DM["_download_metadata()"]
    DM -->|uses| YDL["YoutubeDL"]
    YDL -->|fetches from| YT["YouTube"]
    
    DM -->|returns| MD["Metadata Dictionary"]
    MD -->|passed to| PM["_parse_metadata()"]
    PM -->|calls| PMV["_parse_metadata_videos()"]
    
    PMV -->|for each entry| UV["Update existing video"]
    PMV -->|for new entries| NV["Create new Video"]
    
    UV -->|calls| VU["Video.update()"]
    VU -->|updates| E["Elements"]
    E -->|reports changes to| R["Reporter"]
```

Sources: [yark/channel.py:177-331](), [yark/video.py:63-76]()

The metadata management process involves:
1. The `Channel.metadata()` method initiates the process
2. `_download_metadata()` uses `YoutubeDL` to fetch data from YouTube
3. `_parse_metadata()` processes the downloaded data
4. For each video entry:
   - If the video already exists, its metadata is updated
   - If it's a new video, a new `Video` object is created
5. The `Video.update()` method updates each element with new values
6. Changes are tracked and reported through the `Reporter` system

The process handles different types of videos (regular videos, livestreams, and shorts) separately, organizing them into different lists within the `Channel` object.

## Detecting Deleted Videos

Yark can detect when videos have been deleted from YouTube and tracks this information.

```mermaid
flowchart TD
    C["Channel"] -->|during download| DE["DownloadError"]
    DE -->|if video is private/deleted| SV["_skip_video()"]
    SV -->|sets| VD["video.deleted = true"]
    
    C -->|after metadata update| RD["_report_deleted()"]
    RD -->|for each video not in metadata| VD
    VD -->|reported via| R["Reporter"]
```

Sources: [yark/channel.py:383-402](), [yark/channel.py:543-548]()

Deleted videos are detected in two ways:
1. During the download process, if a `DownloadError` indicates a video is private or deleted
2. After updating metadata, videos that were not found in the new metadata are marked as deleted

In both cases, the video's `deleted` element is updated and the change is reported through the `Reporter` system.

## Video Representation and Sorting

Videos are represented in a user-friendly format and can be sorted by upload date.

```mermaid
flowchart TD
    V["Video.__repr__()"] -->|formats| T["Title"]
    V -->|formats| VS["Views"]
    V -->|formats| L["Likes"]
    V -->|formats| D["Upload Date"]
    V -->|formats| R["Resolution"]
    
    VS -->|uses| M["_magnitude()"]
    L -->|uses| M
    D -->|uses| EH["_encode_date_human()"]
    
    SR["Video.__lt__()"] -->|compares| UD["uploaded datetime"]
```

Sources: [yark/video.py:150-169](), [yark/video.py:172-196]()

Videos are represented with:
- A truncated title
- View count (formatted with magnitude suffixes like k, m, b)
- Like count (similarly formatted)
- Upload date (in a human-readable format)
- Video dimensions

Videos can be sorted by their upload date using the `__lt__` method, which enables sorting a list of videos from newest to oldest or vice versa.

---

# Page: Web Viewer

# Web Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images/viewer_light.png](examples/images/viewer_light.png)
- [yark/templates/channel.html](yark/templates/channel.html)
- [yark/templates/video.html](yark/templates/video.html)
- [yark/viewer.py](yark/viewer.py)

</details>



The Web Viewer is a Flask-based web application that provides a graphical interface for browsing and interacting with archived YouTube content. It allows users to view downloaded videos, browse channel metadata, track historical changes to video metadata, and add notes with timestamps to videos. This component is activated when using the `yark view` command discussed in the [Command Line Interface](#3).

Sources: [yark/viewer.py:1-2]()

## Architecture Overview

The Web Viewer is implemented as a Flask application with a Blueprint-based routing system. It serves HTML templates, static files, and video content from the archive directory.

### Web Viewer Component Diagram

```mermaid
graph TD
    subgraph "User Interface"
        Browser["Web Browser"]
    end

    subgraph "Web Viewer"
        FlaskApp["Flask Application"]
        Routes["Blueprint Routes"]
        Templates["Jinja2 Templates"]
        FilterFunctions["Template Filters"]
    end

    subgraph "Archive"
        ChannelData["Channel Objects"]
        VideoData["Video Objects"]
        VideoFiles["Video Files"]
        ThumbnailFiles["Thumbnail Files"]
    end

    Browser --> Routes
    Routes --> FlaskApp
    Routes --> ChannelData
    Routes --> VideoData
    Routes --> VideoFiles
    Routes --> ThumbnailFiles
    Routes --> Templates
    Templates --> FilterFunctions
    FlaskApp --> Templates
```

Sources: [yark/viewer.py:1-209]()

### Route Structure

```mermaid
graph LR
    User["User"] --> Index["/"]
    Index --> ChannelRoute["/channel/<name>"]
    Index --> ErrorDisplay["Error Display"]
    ChannelRoute --> VideoList["/channel/<name>/<kind>"]
    VideoList --> VideoDetails["/channel/<name>/<kind>/<id>"]
    VideoDetails --> ArchiveVideo["/archive/<name>/video/<file>"]
    VideoDetails --> ArchiveThumbnail["/archive/<name>/thumbnail/<id>"]
    
    VideoDetails --> NotesAPI["Notes API\n(POST/PATCH/DELETE)"]
    NotesAPI --> ChannelData["Channel Data\n(Save Changes)"]
```

Sources: [yark/viewer.py:27-187]()

## Core Components

### Flask Application

The main Flask application is created by the `viewer()` function in `viewer.py`. This function sets up the application, registers routes, configures logging, and adds template filters for formatting timestamps.

```mermaid
classDiagram
    class Flask {
        register_blueprint()
        template_filter()
        run()
    }
    
    class Blueprint {
        route()
    }
    
    class Routes {
        index()
        channel_empty()
        channel()
        video()
        archive_video()
        archive_thumbnail()
    }
    
    class TimestampUtils {
        _decode_timestamp()
        _encode_timestamp()
    }
    
    Flask --> Blueprint : registers
    Blueprint --> Routes : contains
    Routes --> TimestampUtils : uses
```

Sources: [yark/viewer.py:189-208]()

### Routes

The Web Viewer provides the following key routes:

| Route | HTTP Methods | Description |
|-------|-------------|-------------|
| `/` | GET, POST | Index page for channel selection |
| `/channel/<name>` | GET | Redirects to channel videos |
| `/channel/<name>/<kind>` | GET | Shows videos/livestreams/shorts |
| `/channel/<name>/<kind>/<id>` | GET, POST, PATCH, DELETE | Video details page and note API |
| `/archive/<name>/video/<file>` | GET | Serves video files |
| `/archive/<name>/thumbnail/<id>` | GET | Serves thumbnail images |

The most complex route is the video details route which handles multiple HTTP methods:
- GET: Displays the video with metadata and notes
- POST: Creates a new note
- PATCH: Updates an existing note
- DELETE: Removes a note

Sources: [yark/viewer.py:27-187]()

## Features

### Channel Browsing

The channel page displays a grid of videos with thumbnails, titles, and upload dates. Videos that have been updated since their initial archiving are marked with a special icon (🌀). Only downloaded videos are clickable; videos that haven't been downloaded are displayed with a frosted effect.

The system also tracks and remembers visited channels using cookies to provide quick access to recently viewed channels.

Sources: [yark/templates/channel.html:1-152](), [yark/viewer.py:44-67]()

### Video Playback and Metadata Display

The video page includes:
- An embedded HTML5 video player
- Video title and metadata (views, upload date, likes)
- Link to the original YouTube video
- Download button for the video
- Toggle for showing/hiding the video description

```mermaid
graph TD
    subgraph "Video Page Components"
        VideoPlayer["HTML5 Video Player"]
        MetadataDisplay["Metadata Display"]
        DescriptionToggle["Description Toggle"]
        HistorySection["History Section"]
        GraphsSection["Data Visualization"]
        NotesSection["Notes Section"]
    end
    
    VideoPlayer --> NotesTimestamp["Jump to Timestamp"]
    MetadataDisplay --> YoutubeLink["YouTube Link"]
    MetadataDisplay --> DownloadLink["Download Link"]
    HistorySection --> HistoricalMetadata["Historical Metadata"]
    GraphsSection --> ViewsGraph["Views Graph"]
    GraphsSection --> LikesGraph["Likes Graph"]
    NotesSection --> CreateNote["Create Note"]
    NotesSection --> EditNote["Edit Note"]
    NotesSection --> DeleteNote["Delete Note"]
```

Sources: [yark/templates/video.html:1-536](), [yark/viewer.py:70-175]()

### Metadata History Tracking

The video page displays the history of changes to metadata including:
- Title changes with timestamps
- Description changes with timestamps
- Graphs of views and likes over time

For titles and descriptions, the system shows when each change occurred and allows toggling between different historical versions.

Sources: [yark/templates/video.html:282-422]()

### Note System

The note system allows users to:
1. Create notes with titles, timestamps, and optional message bodies
2. Edit existing notes by clicking on their content
3. Delete notes
4. Jump to specific timestamps in the video by clicking on a note's timestamp

Notes are saved in the channel's metadata file and are persisted between sessions.

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Server as "Flask Server"
    participant Channel as "Channel Object"
    
    User->>Browser: Create note
    Browser->>Server: POST /channel/<name>/<kind>/<id>
    Server->>Channel: Add note to video
    Channel->>Channel: Save metadata
    Server->>Browser: Return success
    Browser->>User: Refresh page with new note

    User->>Browser: Edit note
    Browser->>Server: PATCH /channel/<name>/<kind>/<id>
    Server->>Channel: Update note
    Channel->>Channel: Save metadata
    Server->>Browser: Return success

    User->>Browser: Delete note
    Browser->>Server: DELETE /channel/<name>/<kind>/<id>
    Server->>Channel: Remove note
    Channel->>Channel: Save metadata
    Server->>Browser: Return success
    Browser->>User: Remove note from DOM
```

Sources: [yark/templates/video.html:213-520](), [yark/viewer.py:98-156]()

### Data Visualization

The Web Viewer uses Chart.js to visualize historical data about videos:
- Views over time (line chart)
- Likes over time (line chart)

These charts are only displayed if there is more than one data point available.

Sources: [yark/templates/video.html:356-422]()

## Implementation Details

### Timestamp Handling

The Web Viewer includes utilities for converting between different timestamp formats:
- Human-readable format (MM:SS or HH:MM:SS)
- Integer seconds for internal storage

The `_decode_timestamp()` function parses user input into seconds, while `_encode_timestamp()` converts seconds back to a human-readable format.

Sources: [yark/viewer.py:211-273]()

### Error Handling

The Web Viewer implements error handling for various scenarios:
- Archive not found
- Video not found
- Invalid request parameters
- Invalid timestamps

When errors occur, users are redirected to the index page with an error message, or in the case of API requests, appropriate HTTP status codes are returned.

Sources: [yark/viewer.py:158-174]()

### Template Rendering

The Web Viewer uses Jinja2 templates with custom filters:
- `timestamp` filter formats seconds as human-readable timestamps

The templates include responsive design elements to work well on different screen sizes.

Sources: [yark/viewer.py:202-205](), [yark/templates/video.html:54-67]()

## Usage

The Web Viewer is accessed through the `yark view` command from the Command Line Interface. This starts the Flask development server, which opens a web browser to the index page where users can select a channel to browse.

A typical workflow includes:
1. Starting the viewer with `yark view`
2. Selecting a channel from the index page
3. Browsing videos in the channel
4. Viewing individual videos and their metadata
5. Adding notes at specific timestamps
6. Viewing historical changes to video metadata

Sources: [yark/viewer.py:189-208]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yark/channel.py](yark/channel.py)
- [yark/reporter.py](yark/reporter.py)

</details>



The Reporting System in Yark provides tracking and notification of changes to archived YouTube content. This system monitors and reports on videos being added or removed from YouTube channels, as well as changes to video metadata such as titles and descriptions. It is a critical component that helps users understand how their archived channels evolve over time.

For information about viewing the archived content, see [Web Viewer](#4.3).

## Architecture Overview

The Reporting System is integrated with Yark's core Channel Management functionality and provides feedback during and after refresh operations.

```mermaid
graph TD
    subgraph "Reporting System"
        Reporter["Reporter Class"]
        ReportMethods["Reporting Methods"]
        ChangeTracking["Change Tracking Containers"]
    end

    subgraph "Channel Management"
        Channel["Channel Class"]
        Metadata["Metadata System"]
        Element["Element Class"]
    end

    Channel -->|"has a"| Reporter
    Channel -->|"updates"| ChangeTracking
    Element -->|"notifies"| Reporter
    Reporter -->|"contains"| ChangeTracking
    Reporter -->|"implements"| ReportMethods
    
    subgraph "Change Tracking Containers"
        Added["added: list[Video]"]
        Deleted["deleted: list[Video]"]
        Updated["updated: list[tuple[str, Element]]"]
    end
    
    ChangeTracking --- Added
    ChangeTracking --- Deleted
    ChangeTracking --- Updated
    
    subgraph "Reporting Methods"
        Print["print()"]
        InterestingChanges["interesting_changes()"]
    end
    
    ReportMethods --- Print
    ReportMethods --- InterestingChanges
    
    CLI["CLI Interface"] -->|"calls"| ReportMethods
```

Sources: [yark/reporter.py:1-21](), [yark/channel.py:121-128]()

## Core Components

### Reporter Class

The `Reporter` class is the central component of the reporting system. It tracks three main types of changes:

| Change Type | Container | Description |
|-------------|-----------|-------------|
| Added Videos | `added: list[Video]` | New videos found in the channel |
| Deleted Videos | `deleted: list[Video]` | Videos that were removed from YouTube |
| Updated Elements | `updated: list[tuple[str, Element]]` | Changes to video properties (title, description, etc.) |

Each `Channel` instance has a `Reporter` instance attached to it, which collects and organizes changes detected during metadata refreshes.

Sources: [yark/reporter.py:13-23]()

### Change Detection Flow

```mermaid
sequenceDiagram
    participant CLI as "CLI (refresh command)"
    participant Channel as "Channel"
    participant Downloader as "Metadata Downloader"
    participant Parser as "Metadata Parser"
    participant Reporter as "Reporter"
    
    CLI->>Channel: refresh()
    Channel->>Downloader: _download_metadata()
    Downloader-->>Channel: YouTube metadata
    Channel->>Parser: _parse_metadata(metadata)
    
    par Add New Videos
        Parser->>Reporter: reporter.added.append(video)
    and Mark Deleted Videos
        Parser->>Reporter: reporter.deleted.append(video)
    and Track Updated Elements
        Parser->>Reporter: reporter.add_updated(kind, element)
    end
    
    CLI->>Reporter: print() or interesting_changes()
    Reporter-->>CLI: Formatted report output
```

Sources: [yark/channel.py:175-335](), [yark/reporter.py:25-149]()

## Reporter Implementation

The Reporter implements two main reporting methods:

### Standard Reporting (`print()`)

The `print()` method outputs a summary of all tracked changes with color-coding:

- Green: Added videos
- Red: Deleted videos
- Blue/Cyan: Updated elements

This report is shown automatically after a channel refresh operation and provides a quick overview of all changes.

Example output format:
```
Report for channel_name:
  • Video Title                                                          | 🔥Title
  • New Video Title
  • Deleted Video Title
Yark – 2023-01-01T12:00:00.000000
```

Sources: [yark/reporter.py:25-56]()

### Interesting Changes Reporting (`interesting_changes()`)

The `interesting_changes()` method provides a more detailed analysis that focuses on videos with significant changes. It prioritizes:

1. Videos with multiple types of changes
2. Videos that have been deleted
3. Videos with title or description changes

This report includes links to view the changed content in the Web Viewer.

Example output format:
```
Finding interesting changes in channel_name..
Interesting videos:
  • Video with changed title
    Title x1, Description x2
    http://127.0.0.1:7667/channel/channel_name/videos/video_id

No interesting livestreams/shorts found
Yark – 2023-01-01T12:00:00.000000
```

Sources: [yark/reporter.py:67-149]()

## Integration with Channel Management

The reporting system is closely integrated with the Channel Management subsystem:

```mermaid
classDiagram
    class Channel {
        +path: Path
        +url: str
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
        +reporter: Reporter
        +metadata()
        +download(config)
        +_parse_metadata_videos()
        +_report_deleted()
    }
    
    class Reporter {
        +channel: Channel
        +added: list[Video]
        +deleted: list[Video]
        +updated: list[tuple[str, Element]]
        +print()
        +add_updated(kind, element)
        +reset()
        +interesting_changes()
    }
    
    class Video {
        +id: str
        +title: Element
        +description: Element
        +views: Element
        +deleted: Element
        +update(entry)
    }
    
    class Element {
        +inner: dict[datetime, Any]
        +video: Video
        +update(kind, data)
        +current()
        +changed(): bool
    }
    
    Channel "1" --> "1" Reporter
    Channel "1" --> "*" Video
    Video "1" --> "*" Element
    Reporter ..> Video: tracks
    Reporter ..> Element: tracks
```

Sources: [yark/channel.py:121-142](), [yark/reporter.py:13-23](), [yark/channel.py:491-548]()

### How Changes Are Tracked

1. **New Videos**: When parsing metadata, any video not already in the archive is added to `reporter.added` (line 538 in `channel.py`).
   
2. **Deleted Videos**: The `_report_deleted` method checks for videos marked as deleted and adds them to `reporter.deleted` (lines 543-548 in `channel.py`).
   
3. **Updated Elements**: When a video's property (like title or description) changes, the `Element.update` method calls `reporter.add_updated` to track the change.

Sources: [yark/channel.py:537-539](), [yark/channel.py:543-548]()

## CLI Integration

The reporting system is exposed through the CLI in two main ways:

1. Automatic reports after `refresh` operations
2. The dedicated `report` command, which runs `reporter.interesting_changes()`

When using the `refresh` command, a standard report is shown after completion. When using the `report` command, the more detailed "interesting changes" report is shown.

Sources: [yark/reporter.py:25-56](), [yark/reporter.py:67-149]()

## Advanced Features

### Change History

Each `Element` (like title, description, views) maintains a history of all its values over time, stored in the `inner` dictionary with timestamps as keys. This allows the reporting system to:

1. Detect that a change has occurred
2. Show the history of changes
3. Count the number of times an element has changed

This historical data is used by the `interesting_changes()` method to identify videos with multiple changes over time.

Sources: [yark/reporter.py:67-149]()

### Report Formatting

The reporting system includes utilities for formatting reports:

- Color coding (green for added, red for deleted, blue/cyan for updated)
- Text truncation for long titles or descriptions
- Timestamped watermarks for reports
- Links to view content in the Web Viewer

Sources: [yark/reporter.py:25-56](), [yark/reporter.py:152-155]()

## Usage Examples

### Standard Report (After Refresh)

When refreshing a channel:

```
$ yark refresh channel_name
Downloading metadata... 
Parsing video metadata... 
Report for channel_name:
  • New Video Title
  • Another Video Title                                                | 🔥Title
Yark – 2023-01-01T12:00:00.000000
```

### Interesting Changes Report

When explicitly requesting a report:

```
$ yark report channel_name
Finding interesting changes in channel_name..
Interesting videos:
  • Video with multiple changes
    Title x2, Description x3
    http://127.0.0.1:7667/channel/channel_name/videos/video_id

No interesting livestreams/shorts found
Yark – 2023-01-01T12:00:00.000000
```

---

# Page: Archive Format

# Archive Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [yark/channel.py](yark/channel.py)

</details>



This document describes the structure, format, and versioning of Yark archives. It covers how archives are organized on disk, what metadata is stored, and how data versioning and migration work. For information about creating and managing archives, see [Command Line Interface](#3).

## Archive Directory Structure

Yark archives are designed to be self-contained, human-readable, and easily portable. Each archive is organized as a directory with the following structure:

```mermaid
graph TD
    Archive["Archive Directory (name)"] --> YarkJson["yark.json\n(Primary Metadata File)"]
    Archive --> YarkBak["yark.bak\n(Backup Metadata File)"]
    Archive --> VideosDir["videos/\n(Video Content Directory)"]
    Archive --> ThumbnailsDir["thumbnails/\n(Thumbnail Directory)"]
    
    VideosDir --> VideoFile1["video_id_1.mp4"]
    VideosDir --> VideoFile2["video_id_2.mp4"]
    VideosDir --> VideoFileN["video_id_n.mp4"]
    
    ThumbnailsDir --> Thumb1["hash_1.png"]
    ThumbnailsDir --> Thumb2["hash_2.png"]
    ThumbnailsDir --> ThumbN["hash_n.png"]
```

The archive directory contains:

- **yark.json**: The primary metadata file containing all information about the channel and its videos
- **yark.bak**: An automatic backup of the metadata file created during commits
- **videos/**: Directory storing downloaded video files named by their YouTube ID
- **thumbnails/**: Directory storing thumbnail images named by their hash

Sources: [README.md:64-76](), [yark/channel.py:474-489]()

## Metadata Format

The core of a Yark archive is the `yark.json` file, which contains the metadata for the YouTube channel and all its videos. This file is structured as a JSON object with the following high-level fields:

```mermaid
classDiagram
    class YarkJson {
        version: int
        url: string
        videos: Video[]
        livestreams: Video[]
        shorts: Video[]
    }
    
    class Video {
        id: string
        title: Element
        description: Element
        views: Element
        likes: Element
        thumbnail: Thumbnail
        deleted: Element
        notes: Note[]
    }
    
    class Element {
        inner: Map~datetime, Any~
    }
    
    class Thumbnail {
        id: string
        path: Path
    }
    
    class Note {
        id: string
        timestamp: int
        title: string
        body: string
    }
    
    YarkJson "1" --> "*" Video: contains
    Video "1" --> "*" Element: has properties
    Video "1" --> "1" Thumbnail: has
    Video "1" --> "*" Note: may have
```

### Top-Level Structure

The `yark.json` file contains the following top-level fields:

| Field | Type | Description |
|-------|------|-------------|
| `version` | integer | Archive format version (current: 3) |
| `url` | string | YouTube channel URL |
| `videos` | array | List of regular videos from the channel |
| `livestreams` | array | List of livestreams from the channel |
| `shorts` | array | List of shorts from the channel |

### Video Structure

Each video object in the metadata contains:

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | YouTube video ID |
| `title` | Element | Video title with history |
| `description` | Element | Video description with history |
| `views` | Element | View count with history |
| `likes` | Element | Like count with history |
| `deleted` | Element | Deletion status with history |
| `thumbnail` | Thumbnail | Thumbnail metadata |
| `notes` | array | User-added notes |

### Element Structure

Elements track changes to properties over time:

```json
{
  "inner": {
    "2023-05-01T12:00:00Z": "Original Title",
    "2023-06-15T14:30:00Z": "Updated Title"
  }
}
```

Sources: [yark/channel.py:604-612](), [yark/video.py]()

## Archive Versioning

Yark archives use a versioning system to track changes to the archive format. The current version is defined by the `ARCHIVE_COMPAT` constant and is set to 3.

```mermaid
graph LR
    V1["Version 1\nBasic video metadata"] --> V2["Version 2\n+ Livestreams & Shorts\n+ URL instead of ID"]
    V2 --> V3["Version 3\n+ Deleted status tracking"]
```

Version history:
- **Version 1**: Initial format with basic video metadata
- **Version 2**: Added support for livestreams and shorts, changed channel ID to full URL
- **Version 3**: Added deleted status tracking for videos

Sources: [yark/channel.py:20-34]()

## Archive Migration System

When loading an archive with a version that doesn't match the current `ARCHIVE_COMPAT` version, Yark automatically migrates the archive to the current version.

```mermaid
sequenceDiagram
    actor "User" as U
    participant "Channel.load()" as CL
    participant "_migrate_archive()" as MA
    participant "migrate_step()" as MS
    
    U->>CL: Load archive
    CL->>CL: Read yark.json
    CL->>CL: Check version
    alt Version doesn't match
        CL->>MA: Migrate archive
        MA->>MA: Create backup
        MA->>MS: Start migration
        
        loop until target version
            MS->>MS: Apply version-specific changes
            MS->>MS: Increment version
        end
        
        MS-->>MA: Return migrated data
        MA-->>CL: Return migrated data
    end
    CL-->>U: Return Channel object
```

The migration process:
1. Creates a backup of the existing metadata file as `yark.bak`
2. Applies version-specific changes to upgrade the metadata format
3. Incrementally moves through each version until reaching the target

Sources: [yark/channel.py:650-707]()

## Backup System

Yark creates automatic backups of the metadata file whenever changes are committed to protect against data corruption or accidental modifications.

When a channel's `commit()` method is called, the system:
1. Copies the existing `yark.json` to `yark.bak`
2. Adds timestamp comments to the backup file
3. Writes the updated metadata to `yark.json`

The backup system ensures that users can recover from accidental data loss by restoring from the backup file.

Sources: [yark/channel.py:567-583]()

## Element Change Tracking

A key feature of Yark archives is the ability to track changes to video metadata over time. This is implemented through the `Element` class, which maintains a history of values with timestamps.

```mermaid
graph TD
    subgraph "Element Structure"
        Element["Element"] --> Inner["inner: Map~datetime, value~"]
        Inner --> T1["2023-01-01: 1000 views"]
        Inner --> T2["2023-02-01: 2500 views"]
        Inner --> T3["2023-03-01: 5000 views"]
    end
    
    subgraph "Element Methods"
        Update["update(data)"] --> Inner
        Current["current()"] --> T3
        Changed["changed()"] --> Boolean
    end
```

When refreshing an archive, Yark:
1. Fetches updated metadata from YouTube
2. Compares new values with existing ones
3. Adds new entries to the Element's inner mapping with the current timestamp

This allows Yark to track the evolution of video properties over time and generate reports showing which videos have been modified, added, or deleted.

Sources: [yark/video.py]()

## Video and Thumbnail Storage

Videos and thumbnails are stored separately from the metadata file to keep the archive structure clean and efficient:

### Video Storage
- Videos are stored in the `videos/` directory
- File naming: `{video_id}.{extension}` (e.g., `dQw4w9WgXcQ.mp4`)
- The format depends on the download configuration and available formats

### Thumbnail Storage
- Thumbnails are stored in the `thumbnails/` directory
- File naming: `{hash}.png`
- Thumbnails use a hash-based filename to prevent duplicates

When a video is downloaded, both its content and thumbnail are saved to disk, and references to these files are stored in the metadata.

Sources: [yark/channel.py:343-346](), [README.md:64-76]()

## Working with Archives

Archives are designed to be human-readable and easily inspectable. Users can:

1. Browse the archive directory to see downloaded content
2. Examine the `yark.json` file to view metadata (it's formatted as standard JSON)
3. Access videos directly from the `videos/` directory
4. View thumbnails in the `thumbnails/` directory

For programmatic interaction with archives, use the `Channel` class API which provides methods for loading, modifying, and committing archives.

Sources: [README.md:76-76](), [yark/channel.py:121-176]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/images/transition.png](examples/images/transition.png)
- [examples/madness.py](examples/madness.py)
- [yark/cli.py](yark/cli.py)

</details>



This page provides practical examples of using Yark for different YouTube archiving scenarios. The examples range from basic commands to advanced configuration options, demonstrating how to effectively manage YouTube archives with Yark. For information about the archive format itself, see [Archive Format](#5).

## Basic Workflow

The typical Yark workflow involves creating an archive, refreshing it to download content, and viewing the archived materials through the web interface. The following examples demonstrate these fundamental operations.

```mermaid
flowchart LR
    Start(["Start"]) --> CreateArchive["Create Archive\nyark new"]
    CreateArchive --> RefreshArchive["Download Content\nyark refresh"]
    RefreshArchive --> ViewArchive["Browse Archive\nyark view"]
    RefreshArchive --> GenerateReport["View Changes\nyark report"]
    ViewArchive --> RefreshArchive
    GenerateReport --> RefreshArchive
```

Sources: [README.md:20-47](), [yark/cli.py:12-43]()

### Creating a New Archive

To create a new archive, use the `new` command followed by a name for your archive and the URL of the YouTube channel:

```shell
$ yark new channel_name https://www.youtube.com/channel/UCSMdm6bUYIBN0KfS2CVuEPA
```

This command creates a new directory with the specified name and initializes the archive structure. The archive is now ready to be populated with content.

Sources: [README.md:22-26](), [yark/cli.py:38-49]()

### Refreshing an Archive

Once you've created an archive, you can download videos and metadata using the `refresh` command:

```shell
$ yark refresh channel_name
```

This will download metadata about the channel and its videos, as well as download the video content itself based on default settings. After completion, Yark will display a report showing what has changed since the last refresh.

Sources: [README.md:28-36](), [yark/cli.py:52-136]()

### Viewing the Archive

To browse your archive in a web interface, use the `view` command:

```shell
$ yark view channel_name
```

This launches a local web server and opens your default web browser to display the archive contents. The web interface allows you to watch archived videos and view metadata even when offline.

Sources: [README.md:38-54](), [yark/cli.py:139-197]()

### Generating Reports

To see a summary of the most interesting changes in your archive without refreshing it, use the `report` command:

```shell
$ yark report channel_name
```

This displays information about new videos, deleted videos, and significant metadata changes since the last refresh.

Sources: [yark/cli.py:199-207]()

## Advanced Configuration

Yark provides various configuration options to customize how archives are refreshed and managed. These examples demonstrate more sophisticated usage patterns.

### Configuring Download Parameters

When refreshing an archive, you can specify limits on the number of videos, shorts, and livestreams to download:

```shell
# Download only the 5 most recent regular videos
$ yark refresh channel_name --videos=5

# Download 2 shorts and 25 livestreams, but no regular videos
$ yark refresh channel_name --shorts=2 --livestreams=25

# Download 10 videos and 5 shorts
$ yark refresh channel_name --videos=10 --shorts=5
```

This is useful for managing disk space and focusing on specific content types.

Sources: [yark/cli.py:52-118]()

### Skipping Operations

You can choose to skip certain operations during a refresh:

```shell
# Update metadata but don't download any new videos
$ yark refresh channel_name --skip-download

# Download new videos but don't update metadata
$ yark refresh channel_name --skip-metadata
```

These options are useful for situations where you want to perform only part of the refresh process, such as checking for new videos without downloading them.

Sources: [yark/cli.py:99-101](), [yark/cli.py:103-105]()

### Custom Download Format

For advanced users familiar with yt-dlp formats, Yark allows specifying a custom download format:

```shell
$ yark refresh channel_name --format="bestvideo[height<=720]+bestaudio/best[height<=720]"
```

This is particularly useful for controlling video quality and format to balance between quality and storage requirements.

Sources: [yark/cli.py:107-109]()

### Web Viewer Configuration

When using the web viewer, you can customize the host and port settings:

```shell
# Use a specific port number
$ yark view channel_name --port=8080

# Make the viewer accessible from other devices on the network
$ yark view channel_name --host=0.0.0.0 --port=8080
```

These options are useful for sharing the archive viewer on a local network or when the default port is already in use.

Sources: [yark/cli.py:139-197]()

## Command Relationships and Data Flow

The following diagram illustrates how different Yark commands relate to the underlying data structures and files:

```mermaid
graph TD
    User(["User"]) --> Commands
    
    subgraph "Commands"
        NewCmd["yark new"]
        RefreshCmd["yark refresh"]
        ViewCmd["yark view"]
        ReportCmd["yark report"]
    end
    
    subgraph "Archive Structure"
        ArchiveDir["Archive Directory"]
        MetadataFile["yark.json\nMetadata File"]
        BackupFile["yark.bak\nBackup File"]
        VideosDir["videos/\nVideo Files"]
        ThumbnailsDir["thumbnails/\nThumbnail Files"]
    end
    
    subgraph "Core Components"
        Channel["Channel\n(channel.py)"]
        VideoManager["Video\n(video.py)"]
        Reporter["Reporter\n(reporter.py)"]
        DownloadConfig["DownloadConfig\n(channel.py)"]
    end
    
    NewCmd --> Channel
    RefreshCmd --> Channel
    RefreshCmd --> DownloadConfig
    ViewCmd --> WebViewer["Flask Web Server\n(viewer.py)"]
    ReportCmd --> Reporter
    
    Channel --> MetadataFile
    Channel --> BackupFile
    Channel --> VideosDir
    Channel --> ThumbnailsDir
    Channel --> VideoManager
    Channel --> Reporter
    
    WebViewer --> ArchiveDir
```

Sources: [yark/cli.py:12-213](), [README.md:64-76]()

## Programmatic Usage

Beyond the command line, Yark can be used programmatically in Python scripts. This example demonstrates how to interact with Yark as a library:

```python
from yark import Channel, DownloadConfig
from pathlib import Path

# Create a new channel archive
channel = Channel.new(
    Path("demo"), "https://www.youtube.com/channel/UCSMdm6bUYIBN0KfS2CVuEPA"
)

# Just update metadata and save changes
channel.metadata()
channel.commit()

# Configure download options
config = DownloadConfig()
config.max_videos = 5
config.max_shorts = 10
config.submit()

# Download content with the configuration
channel.download(config)

# Find a specific video by ID
video = channel.search("video_id_here")
print(video.title.current())
```

This approach is useful for integrating Yark into larger applications or automation scripts.

Sources: [examples/madness.py:1-29]()

## Common Scenarios

The following examples demonstrate how to use Yark in specific real-world scenarios.

### Scheduled Archiving

Yark itself doesn't include scheduling capabilities, but you can use system tools like cron to schedule regular archiving:

```shell
# Add to crontab to run daily at 3 AM
0 3 * * * /usr/bin/yark refresh channel_name
```

This approach is useful for automatically keeping archives up-to-date without manual intervention.

Sources: [README.md:60-62]()

### Archive Management Workflow

The following diagram illustrates a typical workflow for managing multiple archives over time:

```mermaid
stateDiagram-v2
    [*] --> CreateArchives: "Set up initial archives"
    CreateArchives --> RegularRefresh: "Schedule regular updates"
    
    state "Create Archives" as CreateArchives {
        [*] --> NewChannel1: "yark new channel1 URL1"
        [*] --> NewChannel2: "yark new channel2 URL2"
        NewChannel1 --> InitialRefresh1: "yark refresh channel1"
        NewChannel2 --> InitialRefresh2: "yark refresh channel2"
    }
    
    state "Regular Refresh" as RegularRefresh {
        [*] --> RefreshCycle
        RefreshCycle --> CheckReports: "yark refresh channel*"
        CheckReports --> ReviewChanges: "yark report channel*"
        ReviewChanges --> BrowseContent: "yark view channel*"
        BrowseContent --> RefreshCycle: "Wait for next cycle"
    }
    
    RegularRefresh --> [*]: "Archive complete"
```

This workflow demonstrates how to manage multiple archives efficiently, ensuring they stay up-to-date while monitoring for important changes.

Sources: [README.md:20-62](), [yark/cli.py:12-213]()

## Performance Considerations

When archiving large channels or managing multiple archives, consider these approaches to optimize performance and storage:

| Scenario | Recommended Approach | Command Example |
|----------|----------------------|----------------|
| Large channel (1000+ videos) | Download in batches | `yark refresh channel --videos=100` |
| Limited storage | Use custom format for lower quality | `yark refresh channel --format="worstvideo+worstaudio/worst"` |
| Quick metadata check | Skip downloads | `yark refresh channel --skip-download` |
| Low bandwidth | Download only recent content | `yark refresh channel --videos=10 --shorts=5 --livestreams=0` |
| System integration | Use programmatic API | See Programmatic Usage section |

Sources: [yark/cli.py:52-118](), [examples/madness.py:1-29]()

## Command Reference Summary

The following table summarizes all Yark commands and their key options:

| Command | Purpose | Key Options | Example |
|---------|---------|-------------|---------|
| `yark new` | Create a new archive | `[name]`, `[url]` | `yark new demo https://youtube.com/channel/...` |
| `yark refresh` | Update an archive | `--videos=N`, `--shorts=N`, `--livestreams=N`, `--skip-download`, `--skip-metadata`, `--format=STR` | `yark refresh demo --videos=10` |
| `yark view` | Launch web viewer | `--port=N`, `--host=STR` | `yark view demo --port=8080` |
| `yark report` | Show interesting changes | None | `yark report demo` |

Sources: [yark/cli.py:12-213](), [README.md:20-62]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [yark/__main__.py](yark/__main__.py)
- [yark/templates/base.html](yark/templates/base.html)

</details>



This guide provides comprehensive information for developers who want to contribute to or extend the Yark YouTube archiving tool. It covers the development environment setup, project structure, workflow, and best practices. For information about using Yark as an end user, see [Command Line Interface](#3) or [Usage Examples](#6).

## Setting Up the Development Environment

Yark uses Poetry for dependency management, which simplifies the setup process for developers.

### Prerequisites

- Python 3.9 or higher
- Git
- Poetry (dependency management tool)

### Installation for Development

1. Clone the repository:
   ```bash
   git clone https://github.com/Owez/yark.git
   cd yark
   ```

2. Install dependencies using Poetry:
   ```bash
   poetry install
   ```

   This will create a virtual environment and install all dependencies, including development dependencies.

3. Activate the Poetry shell:
   ```bash
   poetry shell
   ```

Sources: [pyproject.toml:1-37]()

## Project Structure

Yark follows a modular architecture to maintain separation of concerns and ensure maintainability.

### Directory Layout Diagram

```mermaid
graph TD
    subgraph "Project Root"
        pyproject["pyproject.toml"]
        poetry["poetry.lock"]
        readme["README.md"]
        yark_dir["yark/"]
    end

    subgraph "Yark Package"
        yark_dir --> init["__init__.py"]
        yark_dir --> main["__main__.py"]
        yark_dir --> cli["cli.py"]
        yark_dir --> channel["channel.py"]
        yark_dir --> video["video.py"]
        yark_dir --> reporter["reporter.py"]
        yark_dir --> viewer["viewer.py"]
        yark_dir --> templates["templates/"]
    end

    subgraph "Templates"
        templates --> base["base.html"]
        templates --> index["index.html"]
        templates --> channel_html["channel.html"]
        templates --> video_html["video.html"]
    end

    cli --> channel
    channel --> video
    channel --> reporter
    viewer --> channel
    viewer --> templates

    classDef core fill:#eee,stroke:#333,stroke-width:1px;
    classDef config fill:#eee,stroke:#333,stroke-width:1px;
    class channel,video,reporter,viewer core;
    class pyproject,poetry,readme config;
```

Sources: [pyproject.toml:1-37](), [yark/__main__.py:1-6]()

### Core Modules Overview

| Module | Purpose |
|--------|---------|
| `cli.py` | Command-line interface and entry point for all user commands |
| `channel.py` | Handles YouTube channel metadata and archive management |
| `video.py` | Manages individual video entries, thumbnails and metadata |
| `reporter.py` | Tracks and reports on changes to archived content |
| `viewer.py` | Flask-based web interface for browsing archives |

## Development Workflow

### Core Development Flow

```mermaid
flowchart LR
    subgraph "Development Process"
        direction TB
        setup["Set Up Environment"] --> feature["Develop Feature/Fix"]
        feature --> test["Test Changes"]
        test --> pr["Create Pull Request"]
    end

    subgraph "Testing Methods"
        direction TB
        manual["Manual Testing"] 
        typechecking["Run Type Checking"]
        formatting["Code Formatting"]
    end

    test --> manual
    test --> typechecking
    test --> formatting

    classDef process fill:#eee,stroke:#333,stroke-width:1px;
    classDef testing fill:#eee,stroke:#333,stroke-width:1px;
    class setup,feature,test,pr process;
    class manual,typechecking,formatting testing;
```

Sources: [pyproject.toml:27-32]()

### Using Development Tools

Yark leverages several development tools to ensure code quality:

1. **Type Checking with mypy**:
   ```bash
   poetry run mypy yark
   ```

2. **Code Formatting with Black**:
   ```bash
   poetry run black yark
   ```

3. **Running the CLI during development**:
   ```bash
   poetry run yark [command]
   ```

Sources: [pyproject.toml:24-25](), [pyproject.toml:27-32]()

## System Architecture for Developers

Understanding Yark's architecture is essential for development. The following diagrams illustrate the key components and their interactions.

### Component Architecture Diagram

```mermaid
graph TD
    user["User"] --> cli["CLI (_cli)"]
    
    cli --> new["new_command()"]
    cli --> refresh["refresh_command()"]
    cli --> view["view_command()"]
    cli --> report["report_command()"]
    
    new --> Channel["Channel Class"]
    refresh --> Channel
    view --> Viewer["Flask Viewer"]
    report --> Reporter["Reporter Class"]
    
    Channel --> Video["Video Class"]
    Channel --> Element["Element Class"]
    Channel --> Reporter
    Video --> Thumbnail["Thumbnail Class"]
    Video --> Note["Note Class"]
    
    Viewer --> routes["Flask Routes"]
    routes --> templates["Jinja2 Templates"]
    
    Channel --> ytdlp["yt-dlp Library"]
    
    classDef userInterface fill:#eee,stroke:#333,stroke-width:1px;
    classDef coreClasses fill:#eee,stroke:#333,stroke-width:1px;
    classDef helpers fill:#eee,stroke:#333,stroke-width:1px;
    
    class cli,Viewer,routes userInterface;
    class Channel,Video,Element,Reporter,Thumbnail,Note coreClasses;
    class ytdlp,templates helpers;
```

Sources: [pyproject.toml:16-22]()

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI Interface"
    participant Channel as "Channel Manager"
    participant Video as "Video Manager"
    participant YTDLP as "yt-dlp Library"
    participant FS as "File System"
    participant Viewer as "Web Viewer"
    
    User->>CLI: Executes command
    
    alt new command
        CLI->>Channel: Create new channel
        Channel->>YTDLP: Get channel metadata
        YTDLP-->>Channel: Return metadata
        Channel->>Video: Create video objects
        Channel->>FS: Save metadata (yark.json)
    else refresh command
        CLI->>Channel: Load channel
        Channel->>YTDLP: Get updated metadata
        YTDLP-->>Channel: Return metadata
        Channel->>Video: Update video objects
        Video->>YTDLP: Download videos/thumbnails
        YTDLP-->>FS: Save videos/thumbnails
        Channel->>FS: Update metadata
    else view command
        CLI->>Viewer: Start web server
        Viewer->>FS: Load channel data
        User->>Viewer: Browse in web browser
    else report command
        CLI->>Channel: Load channel
        Channel->>CLI: Get report data
        CLI->>User: Display report
    end
```

Sources: [pyproject.toml:16-22]()

## Package Dependencies

Yark relies on several external libraries to provide its functionality.

### Runtime Dependencies

| Package | Purpose |
|---------|---------|
| `Flask` | Web interface for browsing archived content |
| `requests` | HTTP requests for metadata retrieval |
| `colorama` | Terminal output coloring |
| `yt-dlp` | Core YouTube downloading functionality |
| `progress` | Progress bar display during operations |

### Development Dependencies

| Package | Purpose |
|---------|---------|
| `mypy` | Static type checking |
| `poethepoet` | Task runner for Poetry projects |
| `types-*` | Type stubs for external packages |
| `black` | Code formatting |

Sources: [pyproject.toml:16-22](), [pyproject.toml:27-32]()

## Building and Packaging

Yark uses Poetry for packaging and distribution.

### Building the Package

To build a distribution package:

```bash
poetry build
```

This will create both a source distribution and a wheel in the `dist/` directory.

### Versioning

Version numbers are managed in the `pyproject.toml` file. When releasing a new version:

1. Update the version in `pyproject.toml`
2. Create a Git tag for the release
3. Build and publish the package

Sources: [pyproject.toml:2-3]()

## Web Viewer Development

The web viewer is a Flask application that allows browsing archived content through a web interface.

### Template Structure Diagram

```mermaid
graph TD
    base["base.html (Layout Template)"] --> index["index.html (Home Page)"]
    base --> channel["channel.html (Channel View)"]
    base --> video["video.html (Video Player)"]
    
    index --- listing["Channel Listing"]
    channel --- tabs["Content Tabs<br>(Videos/Livestreams/Shorts)"]
    video --- player["Video Player"]
    video --- metadata["Metadata History"]
    video --- notes["Notes System"]
    
    classDef template fill:#eee,stroke:#333,stroke-width:1px;
    classDef component fill:#eee,stroke:#333,stroke-width:1px;
    
    class base,index,channel,video template;
    class listing,tabs,player,metadata,notes component;
```

Sources: [yark/templates/base.html:1-182]()

### Flask Routes

When developing new functionality for the web viewer, you'll typically work with these routes:

- `/` - Index page showing all archived channels
- `/channel/<name>` - Channel overview
- `/channel/<name>/<kind>/<id>` - Individual video view
- `/archive/<name>/video/<file>` - Video file serving
- `/archive/<name>/thumbnail/<id>` - Thumbnail serving

## Contribution Guidelines

When contributing to Yark, please follow these guidelines:

1. **Code Style**: Follow PEP 8 and use Black for formatting
2. **Type Hints**: Add appropriate type hints to all new functions and classes
3. **Documentation**: Document new features with docstrings and update README if necessary
4. **Testing**: Manually test all changes and ensure type checking passes
5. **Pull Requests**: Create focused PRs with clear descriptions of changes

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Format your code with Black
5. Run type checking with mypy
6. Submit a pull request with a clear description

Sources: [pyproject.toml:27-32]()

## Extension Points

Yark is designed to be extensible. Here are the main extension points for adding new features:

### Adding New CLI Commands

To add a new command to the CLI, update the `cli.py` file with a new command function and add it to the command parser.

### Extending the Web Viewer

To add new views or features to the web interface:

1. Add new route handlers in `viewer.py`
2. Create new templates in the `templates/` directory
3. Update existing templates if necessary

### Custom Metadata Tracking

To track additional metadata for videos or channels:

1. Extend the `Element` class in `video.py` for new metadata types
2. Add new fields to the `Video` or `Channel` classes
3. Update the metadata parsing in the `update` methods

## Troubleshooting Development Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Package dependency conflicts | Run `poetry update` to resolve dependency issues |
| Type checking errors | Review the error message and add appropriate type annotations |
| Import errors during development | Ensure you're running within the Poetry virtual environment |
| Web viewer template changes not appearing | Restart the Flask server to pick up template changes |

## Additional Resources

For more detailed information on specific components of Yark, refer to:

- [Channel Management](#4.1) - Details on how channels are managed
- [Video Management](#4.2) - Information about video handling
- [Web Viewer](#4.3) - In-depth documentation on the web interface
- [API Reference](#7.2) - Comprehensive API documentation

---

# Page: Dependencies and Configuration

# Dependencies and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



## Overview

This document provides detailed information about Yark's dependencies and project configuration for developers who want to contribute to or extend the Yark YouTube archiving tool. It covers the Python packages required to run Yark, development dependencies, and how project configuration is managed.

For information about the general system architecture, see [System Architecture](#4). For API details, see [API Reference](#7.2).

## Core Dependencies

Yark relies on several key Python packages to provide its functionality. These dependencies are specified in the project's Poetry configuration.

### Runtime Dependencies

The following packages are required for Yark to function properly:

| Package | Version | Purpose |
|---------|---------|---------|
| `Flask` | ^2.3.1 | Web framework for the archive viewer interface |
| `requests` | ^2.28.2 | HTTP library for making API calls to YouTube |
| `colorama` | ^0.4.6 | Terminal text formatting and coloring |
| `yt-dlp` | 2024.10.07 | YouTube video downloading engine (fork of youtube-dl) |
| `progress` | ^1.6 | Terminal progress bar display |

### Dependency Relationship Diagram

```mermaid
flowchart TD
    subgraph "Yark Components"
        CLI["CLI Interface (yark.cli)"]
        Viewer["Web Viewer (yark.viewer)"]
        Channel["Channel Manager (yark.channel)"]
        Downloader["Downloader (yark component)"]
    end

    subgraph "Runtime Dependencies"
        Flask --> Viewer
        Requests["requests"] --> Channel
        YtDlp["yt-dlp"] --> Downloader
        Colorama["colorama"] --> CLI
        Progress["progress"] --> Downloader
    end

    Flask -.- WebViewing["Web interface serving"]
    Requests -.- ApiCalls["HTTP requests to YouTube"]
    YtDlp -.- VideoDownloading["Video downloading & extraction"]
    Colorama -.- ConsoleOutput["Terminal output formatting"]
    Progress -.- DownloadProgress["Download progress visualization"]
```

Sources: [pyproject.toml:16-22]()

### Development Dependencies

Yark also includes several dependencies specifically for development:

| Package | Version | Purpose |
|---------|---------|---------|
| `mypy` | ^0.991 | Static type checking |
| `poethepoet` | ^0.18.1 | Task runner for Poetry projects |
| `types-colorama` | ^0.4.15.11 | Type stubs for colorama |
| `types-requests` | ^2.28.11.17 | Type stubs for requests |
| `black` | ^22.12.0 | Code formatter |

These dependencies are only needed when developing the project, not when using it.

Sources: [pyproject.toml:27-32]()

## Project Configuration

Yark uses Poetry for dependency management and packaging. The main configuration file is `pyproject.toml`, which defines the project metadata, dependencies, development dependencies, and entry points.

### Package Structure and Entry Point

```mermaid
flowchart TD
    PyprojectToml["pyproject.toml"] --> PackageConfig["Package Configuration"]
    PyprojectToml --> DependencyConfig["Dependency Configuration"]
    PyprojectToml --> EntryPointConfig["Entry Point Configuration"]
    
    PackageConfig --> Metadata["name, version, description, etc."]
    DependencyConfig --> RuntimeDeps["Runtime Dependencies"]
    DependencyConfig --> DevDeps["Development Dependencies"]
    EntryPointConfig --> CLIEntryPoint["CLI Entry Point: yark.cli:_cli"]
    
    CLIEntryPoint --> YarkCommand["yark Command"]
    YarkCommand --> YarkNew["yark new"]
    YarkCommand --> YarkRefresh["yark refresh"]
    YarkCommand --> YarkView["yark view"]
    YarkCommand --> YarkReport["yark report"]
```

Sources: [pyproject.toml:1-15](), [pyproject.toml:24-25]()

### Package Information

Yark is configured with the following metadata in the `pyproject.toml` file:

| Field | Value |
|-------|-------|
| Name | yark |
| Version | 1.2.12 |
| Description | YouTube archiving made simple. |
| License | MIT |
| Python Requirement | ^3.9 (Python 3.9 or newer) |
| Repository | https://github.com/owez/yark |

Sources: [pyproject.toml:1-14]()

### Command-Line Interface Configuration

The CLI entry point is defined in the `pyproject.toml` file, which maps the `yark` command to the `_cli` function in the `yark.cli` module:

```
[tool.poetry.scripts]
yark = "yark.cli:_cli"
```

This configuration allows users to invoke Yark from the command line using the `yark` command after installation.

Sources: [pyproject.toml:24-25]()

## Dependency Management

Yark uses Poetry for dependency management, which provides a modern way to handle Python package dependencies.

### Installing Dependencies

To set up a development environment for Yark, follow these steps:

1. Make sure you have Poetry installed (https://python-poetry.org/docs/#installation)
2. Clone the repository: `git clone https://github.com/Owez/yark`
3. Install dependencies: `poetry install`

This will create a virtual environment and install all dependencies defined in `pyproject.toml`.

### Managing Dependencies

Poetry uses two files to manage dependencies:

1. **pyproject.toml**: Defines the dependencies with version constraints
2. **poetry.lock**: Contains exact versions of all dependencies and their transitive dependencies

```mermaid
flowchart LR
    Developer(["Developer"]) --> PyprojectToml["pyproject.toml"]
    PyprojectToml --> Poetry["Poetry"]
    Poetry --> PoetryLock["poetry.lock"]
    Poetry --> Dependencies["Installed Dependencies"]
    
    subgraph "Dependency Resolution Flow"
        PyprojectToml -.- VersionSpecs["Version Specifications"]
        PoetryLock -.- ExactVersions["Exact Locked Versions"]
        Dependencies -.- VirtualEnv["Virtual Environment"]
    end
```

Sources: [pyproject.toml:16-32](), [poetry.lock:1-3]()

### Common Poetry Commands

For developers working on Yark, the following Poetry commands are useful:

| Command | Purpose |
|---------|---------|
| `poetry install` | Install all dependencies |
| `poetry add package-name` | Add a new runtime dependency |
| `poetry add --dev package-name` | Add a new development dependency |
| `poetry update` | Update dependencies to their latest allowed versions |
| `poetry run yark` | Run the Yark CLI within the Poetry virtual environment |
| `poetry build` | Build the package for distribution |

## Building and Packaging

Yark is built and packaged using Poetry's build system. The build configuration is specified in the `pyproject.toml` file:

```
[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"
```

This tells packaging tools to use Poetry's build system to create distribution packages.

Sources: [pyproject.toml:34-36]()

### Included Files

Yark includes template files for its web viewer. These are specified in the `pyproject.toml` file:

```
include = [{ path = "templates/*" }]
```

This ensures that the templates are included in the built package, which is necessary for the web viewer functionality.

Sources: [pyproject.toml:14]()

## License Information

Yark is licensed under the MIT License, which is a permissive free software license. This allows for free use, modification, and distribution of the software.

Sources: [LICENSE:1-21](), [pyproject.toml:6]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yark/__init__.py](yark/__init__.py)
- [yark/channel.py](yark/channel.py)
- [yark/errors.py](yark/errors.py)
- [yark/reporter.py](yark/reporter.py)
- [yark/video.py](yark/video.py)

</details>



This document provides a comprehensive reference for developers who want to use Yark's API programmatically. It covers the core classes, methods, and exceptions that comprise Yark's public API. For information about using Yark as a command-line tool, see [Command Line Interface](#3).

## 1. Core API Components

Yark's API is centered around a few key classes that handle different aspects of YouTube archiving. The diagram below illustrates the main components and their relationships:

```mermaid
classDiagram
    class Channel {
        +path: Path
        +url: str
        +videos: list[Video]
        +livestreams: list[Video]
        +shorts: list[Video]
        +reporter: Reporter
        +new(path, url): Channel
        +load(path): Channel
        +metadata()
        +download(config)
        +commit()
        +search(id): Video
    }
    
    class DownloadConfig {
        +max_videos: Optional[int]
        +max_livestreams: Optional[int]
        +max_shorts: Optional[int]
        +skip_download: bool
        +skip_metadata: bool
        +format: Optional[str]
        +submit()
    }
    
    class Video {
        +id: str
        +uploaded: datetime
        +width: int
        +height: int
        +title: Element
        +description: Element
        +views: Element
        +likes: Element
        +thumbnail: Element
        +deleted: Element
        +notes: list[Note]
        +update(entry)
        +downloaded(): bool
        +url(): str
    }
    
    class Element {
        +video: Video
        +inner: dict[datetime, Any]
        +update(kind, data)
        +current()
        +changed(): bool
    }
    
    class Note {
        +video: Video
        +id: str
        +timestamp: int
        +title: str
        +body: Optional[str]
        +new(video, timestamp, title, body): Note
    }
    
    class Thumbnail {
        +video: Video
        +id: str
        +path: Path
        +new(url, video): Thumbnail
        +load(id, video): Thumbnail
    }
    
    class Reporter {
        +channel: Channel
        +added: list[Video]
        +deleted: list[Video]
        +updated: list[tuple[str, Element]]
        +print()
        +add_updated(kind, element)
        +reset()
        +interesting_changes()
    }
    
    Channel "1" --> "*" Video
    Channel "1" --> "1" Reporter
    Channel ..> DownloadConfig: uses
    Video "1" --> "*" Element
    Video "1" --> "*" Note
    Element <|-- Thumbnail
```

Sources: [yark/__init__.py:10-21](), [yark/channel.py:121-129](), [yark/video.py:18-31](), [yark/video.py:199-202](), [yark/video.py:267-271](), [yark/video.py:322-329](), [yark/reporter.py:13-18]()

## 2. Channel Management

The `Channel` class is the central component of Yark's API, providing methods to manage YouTube channel archives.

### 2.1 Channel Class

```mermaid
flowchart LR
    User["Developer Code"] -->|"Channel.new(path, url)"| Create["Create New Channel"]
    User -->|"Channel.load(path)"| Load["Load Existing Channel"]
    
    Create --> Init["Initialize Channel Object"]
    Load --> Deserialize["Deserialize from yark.json"]
    
    Init --> Commit["commit()"]
    Deserialize --> Meta["metadata()"]
    
    Meta --> Download["download(config)"]
    Download --> Commit
    
    Commit --> Save["Save to yark.json"]
```

Sources: [yark/channel.py:121-129](), [yark/channel.py:130-146](), [yark/channel.py:148-175]()

#### Constructor Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `Channel.new(path, url)` | Creates a new channel archive | `path`: Path to the archive directory<br>`url`: YouTube channel URL | `Channel` |
| `Channel.load(path)` | Loads an existing channel archive | `path`: Path to the archive directory | `Channel` |

#### Instance Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `metadata()` | Downloads and updates channel metadata | None | None |
| `download(config)` | Downloads videos according to configuration | `config`: `DownloadConfig` object | None |
| `commit()` | Saves changes to the archive | None | None |
| `search(id)` | Finds a video by its ID | `id`: Video ID string | `Video` |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `path` | `Path` | Path to the archive directory |
| `url` | `str` | YouTube channel URL |
| `videos` | `list[Video]` | List of regular videos |
| `livestreams` | `list[Video]` | List of livestream videos |
| `shorts` | `list[Video]` | List of short videos |
| `reporter` | `Reporter` | Reporter for tracking changes |

Sources: [yark/channel.py:121-129](), [yark/channel.py:130-175](), [yark/channel.py:177-304](), [yark/channel.py:337-429](), [yark/channel.py:431-439](), [yark/channel.py:475-489]()

### 2.2 DownloadConfig Class

The `DownloadConfig` class is used to configure the download behavior when calling `Channel.download()`.

| Property | Type | Description |
|----------|------|-------------|
| `max_videos` | `Optional[int]` | Maximum number of regular videos to download |
| `max_livestreams` | `Optional[int]` | Maximum number of livestreams to download |
| `max_shorts` | `Optional[int]` | Maximum number of shorts to download |
| `skip_download` | `bool` | Skip downloading videos |
| `skip_metadata` | `bool` | Skip updating metadata |
| `format` | `Optional[str]` | yt-dlp format string |

#### Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `submit()` | Normalizes configuration values | None | None |

Sources: [yark/channel.py:39-79]()

## 3. Video Management

### 3.1 Video Class

The `Video` class represents a YouTube video with its metadata and related elements.

```mermaid
flowchart TD
    Video["Video"]
    Element["Element"]
    Thumbnail["Thumbnail"]
    Note["Note"]
    
    Video -->|"title"| Element
    Video -->|"description"| Element
    Video -->|"views"| Element
    Video -->|"likes"| Element
    Video -->|"thumbnail"| Element
    Video -->|"deleted"| Element
    Video -->|"notes"| Note
    
    Element -->|"inner"| History["{timestamp1: value1, timestamp2: value2, ...}"]
    Thumbnail -->|"id"| ThumbnailFile["thumbnails/[hash].webp"]
    Note -->|"id, timestamp, title, body"| NoteData["User Annotations"]
```

Sources: [yark/video.py:18-31]()

#### Constructor Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `Video.new(entry, channel)` | Creates a new video from metadata | `entry`: Dictionary with video data<br>`channel`: Channel the video belongs to | `Video` |

#### Instance Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `update(entry)` | Updates video with new metadata | `entry`: Dictionary with updated video data | None |
| `filename()` | Gets the filename of the downloaded video | None | `Optional[str]` |
| `downloaded()` | Checks if the video has been downloaded | None | `bool` |
| `updated()` | Checks if the video has been updated | None | `bool` |
| `search(id)` | Finds a note by its ID | `id`: Note ID string | `Note` |
| `url()` | Gets the YouTube URL for the video | None | `str` |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `str` | YouTube video ID |
| `uploaded` | `datetime` | Upload date and time |
| `width` | `int` | Video width in pixels |
| `height` | `int` | Video height in pixels |
| `title` | `Element` | Video title |
| `description` | `Element` | Video description |
| `views` | `Element` | View count |
| `likes` | `Element` | Like count |
| `thumbnail` | `Element` | Video thumbnail |
| `deleted` | `Element` | Deletion status |
| `notes` | `list[Note]` | User-added notes |

Sources: [yark/video.py:18-31](), [yark/video.py:32-77](), [yark/video.py:78-108]()

### 3.2 Element Class

The `Element` class is used to track changes to video properties over time.

#### Constructor Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `Element.new(video, data)` | Creates a new element | `video`: Video the element belongs to<br>`data`: Initial value | `Element` |

#### Instance Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `update(kind, data)` | Updates element if the value has changed | `kind`: Type of element for reporting<br>`data`: New value | `Element` |
| `current()` | Gets the most recent value | None | `Any` |
| `changed()` | Checks if the value has changed | None | `bool` |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `video` | `Video` | Video the element belongs to |
| `inner` | `dict[datetime, Any]` | Dictionary of values with timestamps |

Sources: [yark/video.py:199-234]()

### 3.3 Thumbnail Class

The `Thumbnail` class manages video thumbnails.

#### Constructor Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `Thumbnail.new(url, video)` | Downloads and creates a new thumbnail | `url`: Thumbnail URL<br>`video`: Video the thumbnail belongs to | `Thumbnail` |
| `Thumbnail.load(id, video)` | Loads an existing thumbnail | `id`: Thumbnail ID<br>`video`: Video the thumbnail belongs to | `Thumbnail` |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `video` | `Video` | Video the thumbnail belongs to |
| `id` | `str` | Unique thumbnail ID (hash) |
| `path` | `Path` | Path to the thumbnail file |

Sources: [yark/video.py:267-320]()

### 3.4 Note Class

The `Note` class allows users to add annotations to videos.

#### Constructor Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `Note.new(video, timestamp, title, body)` | Creates a new note | `video`: Video the note belongs to<br>`timestamp`: Position in the video (seconds)<br>`title`: Note title<br>`body`: Optional note content | `Note` |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `video` | `Video` | Video the note belongs to |
| `id` | `str` | Unique note ID (UUID) |
| `timestamp` | `int` | Position in the video (seconds) |
| `title` | `str` | Note title |
| `body` | `Optional[str]` | Note content |

Sources: [yark/video.py:322-360]()

## 4. Reporting System

### 4.1 Reporter Class

The `Reporter` class tracks and reports changes to archives.

#### Methods

| Method | Description | Parameters | Return Type |
|--------|-------------|------------|-------------|
| `print()` | Prints a report of changes | None | None |
| `add_updated(kind, element)` | Adds an element to the updated list | `kind`: Type of update<br>`element`: Updated element | None |
| `reset()` | Resets the reporter | None | None |
| `interesting_changes()` | Shows significant changes | None | None |

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `channel` | `Channel` | Channel being reported on |
| `added` | `list[Video]` | Videos added since last report |
| `deleted` | `list[Video]` | Videos deleted since last report |
| `updated` | `list[tuple[str, Element]]` | Elements updated since last report |

Sources: [yark/reporter.py:13-149]()

## 5. Exceptions

Yark defines several custom exceptions for error handling.

| Exception | Description |
|-----------|-------------|
| `ArchiveNotFoundException` | Raised when an archive cannot be found |
| `VideoNotFoundException` | Raised when a video cannot be found in an archive |
| `NoteNotFoundException` | Raised when a note cannot be found in a video |
| `TimestampException` | Raised when an invalid timestamp is provided for a note |

Sources: [yark/errors.py:7-32]()

## 6. Usage Examples

### Creating and Downloading a Channel

```python
from yark import Channel, DownloadConfig

# Create a new channel archive
channel = Channel.new(path="./archives/example", url="https://www.youtube.com/c/ExampleChannel")

# Download metadata
channel.metadata()

# Configure download options
config = DownloadConfig()
config.max_videos = 10  # Only download the 10 most recent videos
config.format = "bestvideo[height<=1080]+bestaudio/best[height<=1080]"  # Limit to 1080p
config.submit()

# Download videos
channel.download(config)

# Save changes
channel.commit()
```

### Loading an Existing Channel and Updating

```python
from yark import Channel, DownloadConfig

# Load an existing channel archive
channel = Channel.load(path="./archives/example")

# Update metadata
channel.metadata()

# Configure download options
config = DownloadConfig()
config.skip_download = True  # Only update metadata, don't download videos
config.submit()

# Apply configuration
channel.download(config)

# Save changes
channel.commit()

# Print report of changes
channel.reporter.print()
```

### Working with Videos and Notes

```python
from yark import Channel, Note

# Load an existing channel archive
channel = Channel.load(path="./archives/example")

# Find a specific video by ID
video = channel.search("dQw4w9WgXcQ")

# Check if the video has been downloaded
if video.downloaded():
    print(f"Video file: {video.filename()}")

# Create a note for the video
note = Note.new(
    video=video,
    timestamp=42,  # 42 seconds into the video
    title="Interesting moment",
    body="This is where something important happens"
)

# Add the note to the video
video.notes.append(note)

# Save changes
channel.commit()
```