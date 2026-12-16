<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 6 Usage Examples · fetched 2026-11-19 -->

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

