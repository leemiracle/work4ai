<!-- source: DeepWiki mcp.deepwiki.com · repo Owez/yark · page 2 Installation and Setup · fetched 2026-11-19 -->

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

