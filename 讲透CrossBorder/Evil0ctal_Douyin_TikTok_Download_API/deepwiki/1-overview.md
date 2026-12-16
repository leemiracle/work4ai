<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [app/api/router.py](app/api/router.py)
- [app/main.py](app/main.py)

</details>



Douyin_TikTok_Download_API is a high-performance asynchronous system designed to crawl and download video data from multiple social media platforms including Douyin (抖音), TikTok, and Bilibili. The project provides a web interface, RESTful API endpoints, and library functions for extracting video information and downloading watermark-free videos. For deployment instructions, see [Installation and Setup](#2).

Sources: [README.md:10-12](), [README.en.md:10-12]()

## System Architecture

Douyin_TikTok_Download_API follows a modular architecture with distinct components for web interface, API endpoints, and crawling services. The system is designed to be asynchronous and efficient, with a hybrid crawling approach that can intelligently route requests to the appropriate platform-specific crawler.

### High-Level Architecture

```mermaid
graph TD
    User(["User/Client"]) --> WebUI["PyWebIO Web Interface"]
    User --> API["FastAPI Endpoints"]
    User --> iOS["iOS Shortcuts"]
    
    subgraph "Core System"
        WebUI -->|"Calls"| API
        API -->|"Uses"| Crawlers["Crawler System"]
        iOS -->|"Calls"| API
        
        Crawlers --> HybridCrawler["hybrid_parsing module"]
        HybridCrawler --> DouyinCrawler["DouyinWebCrawler"]
        HybridCrawler --> TikTokWebCrawler["TikTokWebCrawler"]
        HybridCrawler --> TikTokAppCrawler["TikTokAppCrawler"]
        HybridCrawler --> BilibiliCrawler["BilibiliWebCrawler"]
        
        Config["Configuration\nconfig.yaml"] --> WebUI
        Config --> API
        Config --> Crawlers
    end
    
    DouyinCrawler -->|"Fetches data"| DouyinAPI[("Douyin API")]
    TikTokWebCrawler -->|"Fetches data"| TikTokAPI[("TikTok API")]
    TikTokAppCrawler -->|"Fetches data"| TikTokAPI
    BilibiliCrawler -->|"Fetches data"| BilibiliAPI[("Bilibili API")]
```

Sources: [app/main.py:36-44](), [README.md:127-130](), [README.en.md:107-110]()

### API Route Structure

The system exposes a comprehensive set of API endpoints organized by platform and functionality:

```mermaid
graph LR
    MainRouter["router (/api)"] --> TikTokWeb["/tiktok/web"]
    MainRouter --> TikTokApp["/tiktok/app"]
    MainRouter --> DouyinWeb["/douyin/web"]
    MainRouter --> BilibiliWeb["/bilibili/web"]
    MainRouter --> HybridAPI["/hybrid"]
    MainRouter --> iOSShortcut["/ios"]
    MainRouter --> Download["/download"]
    
    HybridAPI --> VideoData["/video_data"]
    Download --> DownloadFile["/download"]
    
    TikTokWeb --> TW1["Video data"]
    TikTokWeb --> TW2["User profile"]
    TikTokWeb --> TW3["User posts"]
    TikTokWeb --> TW4["User likes"]
    TikTokWeb --> TW5["Comments"]
    
    DouyinWeb --> DW1["Video data"]
    DouyinWeb --> DW2["User profile"]
    DouyinWeb --> DW3["User posts"]
    DouyinWeb --> DW4["User likes"]
    DouyinWeb --> DW5["Live streams"]
```

Sources: [app/api/router.py:1-29](), [app/main.py:63-92]()

## Core Components

The project is built with three main technology stacks that form its core components:

| Component | Technology | Path | Description |
|-----------|------------|------|-------------|
| Web Interface | PyWebIO | `/app/web` | Provides a user-friendly web interface for interaction |
| API Service | FastAPI | `/app/api` | Offers RESTful API endpoints for programmatic access |
| Crawler System | HTTPX | `/crawlers` | Makes asynchronous requests to target platforms and processes data |

Sources: [README.md:126-144](), [README.en.md:106-124]()

### Web Interface

The web interface is built with PyWebIO, providing a simple and interactive way for users to:
- Submit URLs from Douyin, TikTok, or Bilibili for analysis
- View analyzed video information
- Download videos and image collections without watermarks
- Process multiple URLs in batch

This component is mounted to the FastAPI application when enabled in the configuration.

Sources: [app/main.py:142-144]()

### API Service

The API service is built with FastAPI, offering a comprehensive set of endpoints for:
- Analyzing video data
- Retrieving user profiles and posts
- Accessing comments and responses
- Downloading videos and images
- Managing authentication and security tokens

The API endpoints are organized by platform and functionality, with detailed documentation available through the FastAPI Swagger interface.

Sources: [app/main.py:129-139]()

### Crawler System

The crawler system is the core data extraction component, using HTTPX for asynchronous HTTP requests:

```mermaid
sequenceDiagram
    participant Client
    participant API as "FastAPI Router"
    participant Hybrid as "HybridCrawler"
    participant Platform as "Platform-specific Crawler"
    participant ExternalAPI as "External Platform API"
    
    Client->>API: Request (e.g., /api/hybrid/video_data?url=...)
    API->>Hybrid: hybrid_parsing_single_video(url)
    
    Hybrid->>Hybrid: Identify platform from URL
    
    alt Douyin URL
        Hybrid->>Platform: DouyinWebCrawler.fetch_one_video()
    else TikTok URL
        Hybrid->>Platform: TikTokAppCrawler.fetch_one_video()
    else Bilibili URL
        Hybrid->>Platform: BilibiliWebCrawler.fetch_one_video()
    end
    
    Platform->>Platform: Generate security tokens
    Platform->>ExternalAPI: Authenticated API request
    ExternalAPI->>Platform: Response with video/user data
    Platform->>Hybrid: Processed data
    Hybrid->>API: Formatted response
    API->>Client: JSON response
```

Sources: [README.md:132-136](), [README.en.md:114-116]()

## Supported Platforms and Features

Douyin_TikTok_Download_API supports three main platforms with various features for each:

| Platform | Web Version | App Version | Supported Features |
|----------|-------------|-------------|-------------------|
| Douyin (抖音) | ✓ | - | Video data analysis, User profile, Works data, Comments, Live streams |
| TikTok | ✓ | ✓ | Video data analysis, User profile, Works data, Comments, Playlist data |
| Bilibili | ✓ | - | Video details, Streaming address, User data, Comments, Live broadcasts |

The system handles various URL formats from each platform:

- Douyin sharing codes from the app
- Douyin short URLs and normal website URLs
- TikTok short URLs and normal website URLs
- Batch processing of mixed URLs

Sources: [README.md:169-239](), [README.en.md:147-217]()

## Key Features

### Hybrid Parsing System

The hybrid parsing system can analyze URLs from multiple platforms and route them to the appropriate crawler:

```mermaid
graph TD
    URL["Input URL"] --> Parser["URL Parser (hybrid_parsing)"]
    Parser --> Matcher["Platform Matcher"]
    
    Matcher -->|"Douyin Pattern"| DouyinHandler["DouyinWebCrawler"]
    Matcher -->|"TikTok Pattern"| TikTokHandler["TikTokWebCrawler/TikTokAppCrawler"]
    Matcher -->|"Bilibili Pattern"| BilibiliHandler["BilibiliWebCrawler"]
    
    DouyinHandler --> ResponseFormatter["Response Formatter"]
    TikTokHandler --> ResponseFormatter
    BilibiliHandler --> ResponseFormatter
    
    ResponseFormatter --> Output["Structured Data Output"]
```

Sources: [README.md:242-261](), [README.en.md:222-240]()

### Authentication and Security

The system manages authentication and security tokens for accessing the target platforms:

```mermaid
graph TD
    subgraph "Security Parameters Management"
        DouyinSecurity["Douyin Security Parameters"]
        TikTokSecurity["TikTok Security Parameters"]
        BilibiliSecurity["Bilibili Security Parameters"]
    end
    
    ConfigYAML["config.yaml"] --> DouyinCookies["Douyin Web Cookies"]
    ConfigYAML --> TikTokCookies["TikTok Web Cookies"]
    ConfigYAML --> BilibiliCookies["Bilibili Cookies"]
    
    TokenManager["Token Generation Functions"] --> DouyinSecurity
    TokenManager --> TikTokSecurity
    
    DouyinCrawler["DouyinWebCrawler"] --> TokenManager
    DouyinCrawler --> DouyinCookies
    TikTokCrawler["TikTokWebCrawler"] --> TokenManager
    TikTokCrawler --> TikTokCookies
    BilibiliCrawler["BilibiliWebCrawler"] --> BilibiliSecurity
    BilibiliCrawler --> BilibiliCookies
```

Sources: [README.md:330-337](), [README.en.md:310-317]()

### Download Functionality

The system provides a unified download interface for all platforms:

- Watermark-free video downloads
- Image collection downloads
- Support for iOS shortcuts for in-app downloading
- Option to include or exclude prefixes in downloaded files
- Proxy support for accessing geographically restricted content

Sources: [README.md:173-175](), [README.en.md:151-153]()

## Integration Options

Users can integrate with Douyin_TikTok_Download_API in several ways:

1. **Web Interface**: Access through the provided PyWebIO interface
2. **API Calls**: Make direct HTTP requests to the FastAPI endpoints
3. **iOS Shortcuts**: Use iOS shortcut integration for in-app downloading
4. **Python Library**: Import the crawler modules as a Python package
5. **Docker Container**: Deploy as a containerized application

Sources: [README.md:112-124](), [README.en.md:92-104]()

## Usage Limitations and Considerations

When using Douyin_TikTok_Download_API, be aware of the following:

- Cookie management is required to bypass platform security measures
- TikTok Web API video links may return HTTP 403 errors when accessed directly
- For optimal performance, deploy the system on servers in the United States
- The system is designed for educational and research purposes only

Sources: [README.md:330-341](), [README.en.md:310-317]()

## Summary

Douyin_TikTok_Download_API provides a comprehensive solution for analyzing and downloading videos from Douyin, TikTok, and Bilibili platforms. With its modular architecture, hybrid parsing approach, and multiple interface options, it offers flexibility for different use cases while maintaining high performance through asynchronous processing.

For detailed information on installation and setup, see [Installation and Setup](#2). For API reference documentation, see [API Reference](#3).

---

