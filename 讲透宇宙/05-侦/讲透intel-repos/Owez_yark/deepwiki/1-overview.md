<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 1 Overview · fetched 2026-11-19 -->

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

