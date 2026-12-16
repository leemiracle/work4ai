<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 5 Archive Format · fetched 2026-11-19 -->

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

