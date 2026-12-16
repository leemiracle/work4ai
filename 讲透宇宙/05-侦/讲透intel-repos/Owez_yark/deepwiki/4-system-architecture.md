<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 4 System Architecture · fetched 2026-11-19 -->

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

