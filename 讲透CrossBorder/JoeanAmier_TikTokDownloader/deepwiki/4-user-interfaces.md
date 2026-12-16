<!-- source: DeepWiki mcp.deepwiki.com · repo JoeanAmier/TikTokDownloader · page 4 User Interfaces · fetched 2026-11-17 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [src/application/main_monitor.py](src/application/main_monitor.py)
- [src/application/main_server.py](src/application/main_server.py)
- [src/application/main_terminal.py](src/application/main_terminal.py)

</details>



TikTokDownloader provides multiple user interfaces to interact with its core functionality, allowing users to choose the interface that best suits their needs and workflow. This document describes the four available interfaces and how they connect to the core system components.

For information about the core functionality and components that power these interfaces, see [Core Components](#2.1). For details about authentication mechanisms used across all interfaces, see [Authentication Mechanisms](#2.3).

## Interface Architecture

TikTokDownloader is designed around a modular architecture where different user interfaces access the same core functionality. The application entry point in `main.py` initializes the `TikTokDownloader` class, which then launches the selected interface mode.

```mermaid
graph TD
    User([User]) --> |"Interacts with"| Interfaces
    
    subgraph "Interface Modes"
        Terminal["Terminal Interactive Mode"]
        WebUI["Web UI Mode"]
        WebAPI["Web API Mode"]
        Monitor["Background Monitor Mode"]
    end
    
    main.py --> |"Initializes"| TikTokDownloader["TikTokDownloader Class"]
    TikTokDownloader --> |"Runs selected mode"| Interfaces
    
    subgraph "Core System"
        TikTok["TikTok Class"]
        Parameter["Parameter Class"]
        Extractor["Extractor"]
        Downloader["Downloader"]
        RecordManager["Record Manager"]
    end
    
    Interfaces --> TikTok
    Interfaces --> Parameter
    
    TikTok --> Extractor
    TikTok --> Downloader
    TikTok --> RecordManager
```

Sources: [main.py:1-19]()

## Terminal Interactive Mode

The Terminal Interactive Mode provides a text-based command-line interface for direct user interaction. This is the default mode when running the application without specific arguments.

### Operation Flow

```mermaid
sequenceDiagram
    actor User
    participant Terminal as "Terminal Interface"
    participant TikTokDownloader as "TikTokDownloader"
    participant TikTok as "TikTok Class"
    participant Downloader as "Downloader"
    
    User->>Terminal: Select operation
    Terminal->>TikTokDownloader: Process selection
    TikTokDownloader->>TikTok: Execute operation
    TikTok->>Downloader: Request download
    Downloader-->>TikTok: Download results
    TikTok-->>TikTokDownloader: Operation results
    TikTokDownloader-->>Terminal: Format results
    Terminal-->>User: Display results
```

### Features

- Menu-driven interface with hierarchical navigation
- Support for all core functionality including:
  - Batch downloading of account posts, liked videos, collections
  - Downloading content from individual links
  - Managing cookies and authentication
  - Configuring download parameters
- Progress indicators with detailed status messages
- Error handling with user-friendly feedback
- Direct command-line control for advanced users

### Usage Structure

The terminal interface presents a hierarchical menu structure:

1. Main menu (mode selection)
2. Operation type (e.g., batch download, single link)
3. Specific parameters (e.g., account ID, URL)
4. Configuration options (e.g., quality settings, output format)

This structure allows users to navigate through options and easily select their desired operation.

Sources: [README.md:68-79]()

## Web UI Mode

The Web UI Mode provides a graphical interface accessed through a web browser, making it more intuitive for users who prefer visual interaction.

### Architecture

```mermaid
graph TD
    User([User]) --> |"Accesses"| WebBrowser["Web Browser"]
    WebBrowser --> |"HTTP Request"| WebServer["Web Server"]
    
    subgraph "Web UI Implementation"
        WebServer --> StaticFiles["Static Files (HTML/CSS/JS)"]
        WebServer --> BackendRoutes["Backend Routes"]
        
        BackendRoutes --> TikTokDownloader["TikTokDownloader"]
        StaticFiles --> |"AJAX Requests"| BackendRoutes
    end
    
    TikTokDownloader --> TikTok["TikTok Class"]
    TikTok --> |"Downloads"| ContentFiles["Content Files"]
```

### Features

- Form-based interface for entering URLs and configuration
- Visual progress indicators and status updates
- Configuration management through UI forms
- Cookie handling with browser integration option
- Results display with thumbnails and metadata
- Mobile-friendly responsive design
- Real-time status updates during download operations

The Web UI runs on a local web server, allowing access via web browser while maintaining the security of local operation. It can also be configured for LAN access to allow remote control within a trusted network.

Sources: [README.md:80-86]()

## Web API Mode

The Web API Mode provides a RESTful interface for programmatic access to TikTokDownloader functionality, enabling integration with other systems and automation of downloads.

### Architecture

```mermaid
graph TD
    Client([API Client]) --> |"HTTP Request"| APIServer["API Server"]
    
    subgraph "Web API Implementation"
        APIServer --> APIRoutes["API Routes"]
        APIRoutes --> TikTokDownloader["TikTokDownloader"]
    end
    
    TikTokDownloader --> TikTok["TikTok Class"]
    TikTok --> |"Results"| APIRoutes
    APIRoutes --> |"JSON Response"| Client
```

### API Endpoints

The API provides endpoints for different operations:

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|---------------|
| `/api/download` | POST | Download content from URL | `url`, `options` |
| `/api/account` | POST | Download account content | `account_id`, `type` |
| `/api/live` | GET | Get live stream info | `room_id` |
| `/api/comment` | GET | Get comment data | `post_id` |

All endpoints return structured JSON responses with appropriate status codes and error messages when applicable.

### Example Response

```json
{
  "status": "success",
  "data": {
    "title": "Example Video",
    "author": "username",
    "download_url": "/downloads/video_12345.mp4",
    "cover_image": "/images/cover_12345.jpg",
    "statistics": {
      "likes": 1000,
      "comments": 50,
      "shares": 25
    }
  }
}
```

Sources: [README.md:87-90]()

## Background Monitor Mode

The Background Monitor Mode operates as a service, periodically checking for new content from specified sources and automatically downloading it without user intervention.

### Operation Flow

```mermaid
graph TD
    Timer([Scheduler]) --> |"Triggers"| Monitor["Background Monitor"]
    
    subgraph "Monitor Implementation"
        Monitor --> AccountsCheck["Check Accounts"]
        Monitor --> LiveCheck["Check Live Streams"]
        
        AccountsCheck --> NewContentFound["New Content Detection"]
        LiveCheck --> StreamDetection["Stream Detection"]
        
        NewContentFound --> Download["Download Content"]
        StreamDetection --> StreamDownload["Download Stream"]
    end
    
    Monitor --> TikTokDownloader["TikTokDownloader"]
    TikTokDownloader --> TikTok["TikTok Class"]
    
    Download --> TikTok
    StreamDownload --> TikTok
```

### Features

- Automatic monitoring of specified accounts or hashtags
- Configurable check intervals
- Download of new content as it appears
- Support for monitoring multiple sources simultaneously
- Logging of monitoring activities and download results
- Filtering options to download only specific types of content
- Incremental downloading with detection of already processed content

This mode is particularly useful for archiving content from frequently updated accounts or capturing live streams without constant manual intervention.

Sources: [README.md:46-47]()

## Interface Selection and Configuration

Users select which interface to use when starting the application. The TikTokDownloader class initializes the appropriate mode based on this selection:

```mermaid
graph TD
    Start([Start]) --> |"Run main.py"| TikTokDownloader["TikTokDownloader"]
    TikTokDownloader --> InterfaceSelection["Interface Selection"]
    
    InterfaceSelection --> |"Option 1"| Terminal["Terminal Mode"]
    InterfaceSelection --> |"Option 2"| WebUI["Web UI Mode"]
    InterfaceSelection --> |"Option 3"| WebAPI["Web API Mode"]
    InterfaceSelection --> |"Option 4"| Monitor["Monitor Mode"]
    
    Terminal --> TikTok["TikTok Core Functionality"]
    WebUI --> TikTok
    WebAPI --> TikTok
    Monitor --> TikTok
```

Each interface can be further configured through settings in the `settings.json` file, allowing customization of behavior, appearance, and operational parameters.

## Deployment Options

TikTokDownloader supports several deployment configurations:

1. **Local Execution**: Running directly on the user's machine
2. **Docker Container**: Containerized deployment via Docker
3. **LAN Access**: Configured to allow access from other devices on the local network
4. **Private Server**: Deployed to a private server for continuous operation
5. **Public Server**: Deployed with authentication for broader access

For more information about deployment options, see [Deployment Options](#1.2).

Sources: [README.md:145-165]()

## Common Interface Capabilities

While each interface presents a different user experience, they all provide access to these core capabilities:

1. **Content Download**: All interfaces enable downloading videos, images, and other content
2. **Account Operations**: Access to account-based features like downloading posts or liked videos
3. **Live Stream Handling**: Capabilities for detecting and downloading live streams
4. **Configuration Management**: Ways to adjust system settings and parameters
5. **Authentication**: Methods for managing cookies and user authentication
6. **Progress Reporting**: Feedback on operation progress and completion status

These capabilities are implemented in the core system components and exposed through each interface in a manner appropriate to that interface's interaction model.

Sources: [README.md:22-66]()

---

