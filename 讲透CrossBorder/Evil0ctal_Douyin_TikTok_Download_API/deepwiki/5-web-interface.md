<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 5 Web Interface · fetched 2026-11-17 -->

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Procfile](Procfile)
- [README.md](README.md)
- [app/main.py](app/main.py)
- [app/web/app.py](app/web/app.py)
- [app/web/views/ParseVideo.py](app/web/views/ParseVideo.py)
- [crawlers/utils/logger.py](crawlers/utils/logger.py)

</details>



The Web Interface provides a user-friendly front-end for the Douyin_TikTok_Download_API project. Built with PyWebIO, it offers an accessible way for users to interact with the API's capabilities through their browser without needing to construct API requests manually. This page documents the structure, components, and usage of the web interface.

For information about the underlying API endpoints that power this interface, see [API Reference](#3).

## Architecture Overview

The web interface is implemented using PyWebIO, a Python library for creating simple web applications with pure Python code. This allows for rapid development of interactive web applications without requiring frontend frameworks.

```mermaid
graph TD
    subgraph "Web Interface Components"
        WebApp["MainView Class"]
        Views["View Modules"]
        Utils["ViewsUtils"]
        Config["Configuration"]
    end

    subgraph "Core System"
        API["FastAPI Endpoints"]
        Crawlers["Crawler System"]
    end

    User(["User"]) --> WebApp
    WebApp --> Views
    Views --> Utils
    Config --> WebApp
    Config --> Views
    Views --> Crawlers
    Views --> API
```

Sources: [app/web/app.py](), [app/main.py:142-144](), [README.md:127-130]()

## Component Structure

The web interface is organized into a main application and several view modules that handle specific functionality.

```mermaid
graph TD
    subgraph "Main Application"
        MainView["MainView Class"] --> main_view["main_view() Method"]
    end

    subgraph "View Modules"
        ParseVideo["ParseVideo Module"]
        About["About Module"]
        Document["Document Module"]
        Downloader["Downloader Module"]
        Shortcuts["Shortcuts Module"]
        EasterEgg["EasterEgg Module"]
    end

    subgraph "Utility Components"
        ViewsUtils["ViewsUtils Class"]
    end

    main_view --> ParseVideo
    main_view --> About
    main_view --> Document
    main_view --> Downloader
    main_view --> Shortcuts
    main_view --> EasterEgg
    
    ParseVideo --> ViewsUtils
    About --> ViewsUtils
    Document --> ViewsUtils
    Downloader --> ViewsUtils
    Shortcuts --> ViewsUtils
```

Sources: [app/web/app.py:31-92](), [app/web/views/ParseVideo.py]()

## Navigation and Interface

The web interface presents a simple navigation structure that allows users to access different functionalities.

```mermaid
flowchart TD
    HomePage["Home Page"] --> NavBar["Navigation Bar"]
    HomePage --> FunctionSelector["Function Selector"]
    
    NavBar --> iOSShortcut["iOS Shortcut"]
    NavBar --> OpenAPI["Open API Documentation"]
    NavBar --> Downloader["Downloader"]
    NavBar --> About["About"]
    
    FunctionSelector --> ParseVideo["Batch Parse Video"]
    FunctionSelector --> ParseUserHomepage["Parse User Homepage Video"]
    FunctionSelector --> EasterEgg["Easter Egg"]
    
    ParseVideo --> ResultsPage["Results Page"]
    
    classDef current fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class HomePage,NavBar,FunctionSelector current
```

Sources: [app/web/app.py:37-92]()

## Main Features

### 1. Video Parsing

The primary feature of the web interface is video parsing, which allows users to:

- Submit Douyin/TikTok URLs for processing
- Process multiple URLs at once (batch processing)
- View detailed information about the parsed videos
- Download videos with or without watermarks

The video parsing workflow is as follows:

```mermaid
sequenceDiagram
    participant User
    participant WebInterface as "Web Interface"
    participant HybridCrawler as "HybridCrawler"
    participant API as "Platform APIs"
    
    User->>WebInterface: Submit URL(s)
    WebInterface->>WebInterface: Validate input
    WebInterface->>HybridCrawler: Call hybrid_parsing_single_video()
    HybridCrawler->>HybridCrawler: Identify platform from URL
    HybridCrawler->>API: Request video data
    API-->>HybridCrawler: Return video data
    HybridCrawler-->>WebInterface: Return processed data
    WebInterface->>User: Display results
```

Sources: [app/web/views/ParseVideo.py:76-239](), [app/web/app.py:87-88]()

### Video Parsing Interface

The video parsing interface accepts URLs or share codes from various platforms:

| Platform | Supported URL Types | Example |
|----------|-------------------|---------|
| Douyin | Share code | `7.43 pda:/ 让你在几秒钟之内记住我 https://v.douyin.com/L5pbfdP/ 复制此链接，打开Dou音搜索，直接观看视频！` |
| Douyin | Short URL | `https://v.douyin.com/L4FJNR3/` |
| Douyin | Full URL | `https://www.douyin.com/video/6914948781100338440` |
| TikTok | Short URL | `https://www.tiktok.com/t/ZTR9nDNWq/` |
| TikTok | Full URL | `https://www.tiktok.com/@evil0ctal/video/7156033831819037994` |

Sources: [README.md:262-312](), [app/web/views/ParseVideo.py:22-41]()

### 2. Results Display

After processing URLs, the web interface displays detailed information about each video, including:

- Video metadata (title, author, etc.)
- Preview of video or images
- Direct links to the content with and without watermarks
- Download options
- API links for further programmatic access

This is implemented in the `parse_video` function in the ParseVideo module.

Sources: [app/web/views/ParseVideo.py:126-188]()

## Integration with API

The web interface interacts with the API endpoints to process and retrieve data. Key integration points include:

1. **Video Data Retrieval**: Uses the hybrid crawler to fetch video data from Douyin/TikTok
2. **Download Links**: Generates download links via the API endpoints
3. **API Documentation**: Provides access to the API documentation

```mermaid
graph TD
    subgraph "Web Interface"
        ParseVideo["ParseVideo Module"]
        APIDoc["API Documentation"]
    end
    
    subgraph "API Endpoints"
        Hybrid["/api/hybrid"]
        Download["/api/download"]
        Docs["/docs"]
    end
    
    ParseVideo --> Hybrid
    ParseVideo --> Download
    APIDoc --> Docs
```

Sources: [app/web/views/ParseVideo.py:134-164](), [app/main.py:138-144]()

## Configuration

The web interface is configured through the `config.yaml` file, which allows customization of various aspects:

| Configuration Parameter | Description | Default |
|------------------------|-------------|---------|
| PyWebIO_Theme | Interface theme | Dark |
| Tab_Title | Browser tab title | "Douyin TikTok Downloader" |
| Description | Meta description | Project description |
| Favicon | Site favicon URL | Project logo URL |
| Live2D_Enable | Enable Live2D character | true/false |
| Max_Take_URLs | Maximum URLs to process | Numeric value |
| Easter_Egg | Enable easter egg feature | true/false |

Sources: [app/web/app.py:18-29](), [app/web/views/ParseVideo.py:34]()

## Usage Guide

### Basic Usage

1. Navigate to the home page of the deployed application
2. From the function selector, choose "Batch Parse Video"
3. Paste one or more Douyin/TikTok URLs in the text area
4. Submit the form to process the URLs
5. View the results, including video previews and download options

### Limitations

- The interface has a configurable limit on the number of URLs that can be processed at once
- Some features may be disabled in the demo deployment
- Download functionality may be limited based on server configuration

Sources: [README.md:108-116](), [app/web/views/ParseVideo.py:22-41]()

## Implementation Details

The web interface is implemented using the following key files:

- `app/web/app.py`: Main application class and entry point
- `app/web/views/ParseVideo.py`: Video parsing functionality
- `app/web/views/ViewsUtils.py`: Utility functions for the views
- `app/main.py`: Integration with FastAPI application

When the application starts, it mounts the PyWebIO application at the root URL path, making it the default landing page for users.

Sources: [app/main.py:142-144](), [app/web/app.py:31-92]()

## Deployment

The web interface is deployed as part of the main application. It can be enabled or disabled through the configuration file:

```yaml
Web:
  PyWebIO_Enable: true  # Set to false to disable the web interface
```

When enabled, the web interface is mounted at the root URL path, making it accessible via the base URL of the deployed application.

Sources: [app/main.py:142-144](), [README.md:108-116]()

---

