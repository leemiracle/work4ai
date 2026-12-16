# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Procfile](Procfile)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [app/api/router.py](app/api/router.py)
- [app/main.py](app/main.py)
- [app/web/app.py](app/web/app.py)
- [app/web/views/ParseVideo.py](app/web/views/ParseVideo.py)
- [crawlers/utils/logger.py](crawlers/utils/logger.py)

</details>



This document provides a comprehensive overview of the Douyin_TikTok_Download_API system architecture, detailing the main components and their interactions. It covers the high-level design of the system, component relationships, data flow patterns, and deployment architecture. For information about installation and configuration, see [Installation and Setup](#2).

## High-Level Architecture Overview

The Douyin_TikTok_Download_API is structured as a modular system with clear separation of concerns, following modern web application architecture principles.

### Core Components Diagram

```mermaid
graph TD
    User(["User/Client"]) --> WebUI["PyWebIO Web Interface"]
    User --> API["FastAPI Endpoints"]
    User --> iOS["iOS Shortcuts"]
    
    subgraph "Core System"
        WebUI -->|Calls| API
        API -->|Uses| Crawlers["Crawler System"]
        iOS -->|Calls| API
        
        Crawlers --> HybridCrawler["HybridCrawler"]
        HybridCrawler --> DouyinCrawler["DouyinWebCrawler"]
        HybridCrawler --> TikTokWebCrawler["TikTokWebCrawler"]
        HybridCrawler --> TikTokAppCrawler["TikTokAppCrawler"]
        HybridCrawler --> BilibiliCrawler["BilibiliWebCrawler"]
        
        Config["Configuration\nconfig.yaml"] --> WebUI
        Config --> API
        Config --> Crawlers
    end
    
    DouyinCrawler -->|Fetches data| DouyinAPI[("Douyin API")]
    TikTokWebCrawler -->|Fetches data| TikTokAPI[("TikTok API")]
    TikTokAppCrawler -->|Fetches data| TikTokAPI
    BilibiliCrawler -->|Fetches data| BilibiliAPI[("Bilibili API")]
```

Sources: [app/main.py](), [app/api/router.py](), [README.md]()

The system consists of three primary layers:

1. **User Interface Layer**
   - Web interface built with PyWebIO
   - RESTful API endpoints with FastAPI
   - iOS shortcut integration

2. **Core System Layer**
   - Hybrid Crawler (central dispatcher)
   - Platform-specific crawlers
   - Centralized configuration

3. **External Services Layer**
   - Target platforms' APIs (Douyin, TikTok, Bilibili)

## API Architecture

The API is the primary interface for programmatic access to the system's functionality. It's organized as a hierarchical structure of routers and endpoints.

### API Router Structure

```mermaid
graph LR
    subgraph "API Router"
        MainRouter["Main API Router\n/api"] --> TikTokWeb["/tiktok/web"]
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
    end
```

Sources: [app/api/router.py](), [app/main.py:62-92]()

The API router is defined in `app/api/router.py` and organizes endpoints into logical groups:

| Router | Prefix | Purpose |
|--------|--------|---------|
| tiktok_web | /api/tiktok/web | TikTok web platform endpoints |
| tiktok_app | /api/tiktok/app | TikTok mobile app endpoints |
| douyin_web | /api/douyin/web | Douyin platform endpoints |
| bilibili_web | /api/bilibili/web | Bilibili platform endpoints |
| hybrid_parsing | /api/hybrid | Cross-platform parsing endpoints |
| ios_shortcut | /api/ios | iOS shortcut integration |
| download | /api/download | Media download functionality |

## Crawler System Architecture

The crawler system is the core of the application, responsible for fetching and processing data from various social media platforms.

### Crawler Component Structure

```mermaid
graph TD
    subgraph "Crawler System"
        HybridCrawler["HybridCrawler\n/crawlers/hybrid/hybrid_crawler.py"]
        
        subgraph "Platform-specific Crawlers"
            DouyinCrawler["DouyinWebCrawler\n/crawlers/douyin/web/"]
            TikTokWebCrawler["TikTokWebCrawler\n/crawlers/tiktok/web/"]
            TikTokAppCrawler["TikTokAppCrawler\n/crawlers/tiktok/app/"]
            BilibiliCrawler["BilibiliWebCrawler\n/crawlers/bilibili/web/"]
        end
        
        HybridCrawler --> DouyinCrawler
        HybridCrawler --> TikTokWebCrawler
        HybridCrawler --> TikTokAppCrawler
        HybridCrawler --> BilibiliCrawler
        
        subgraph "Utilities"
            Logger["Logger\n/crawlers/utils/logger.py"]
            TokenManager["Token Manager"]
        end
        
        DouyinCrawler --> Logger
        TikTokWebCrawler --> Logger
        TikTokAppCrawler --> Logger
        BilibiliCrawler --> Logger
        
        DouyinCrawler --> TokenManager
        TikTokWebCrawler --> TokenManager
        TikTokAppCrawler --> TokenManager
    end
```

Sources: [crawlers/utils/logger.py](), [app/web/views/ParseVideo.py:12-14]()

The crawler system is organized as follows:

1. **HybridCrawler**: Central component that dispatches requests to platform-specific crawlers
2. **Platform-specific Crawlers**: Specialized crawlers for each supported platform
3. **Utilities**: Shared functionality like logging and token management

## Data Flow Architecture

The data flow through the system follows a consistent pattern from user request to response.

### Request Processing Flow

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

Sources: [app/web/views/ParseVideo.py:114-115]()

The typical data flow process:

1. Client sends a request with a URL to parse
2. The API routes the request to the appropriate endpoint
3. The HybridCrawler identifies the platform from the URL
4. The request is dispatched to the appropriate platform-specific crawler
5. The crawler authenticates and fetches data from the external API
6. The data is processed, formatted, and returned to the client

## Web Interface Architecture

The web interface provides a user-friendly way to interact with the system's functionality.

### Web Interface Component Structure

```mermaid
graph TD
    subgraph "Web Interface"
        MainView["MainView\n/app/web/app.py"]
        
        subgraph "Views"
            ParseVideo["ParseVideo\n/app/web/views/ParseVideo.py"]
            About["About"]
            Document["Document"]
            Downloader["Downloader"]
            Shortcuts["Shortcuts"]
            ViewsUtils["ViewsUtils"]
        end
        
        MainView --> ParseVideo
        MainView --> About
        MainView --> Document
        MainView --> Downloader
        MainView --> Shortcuts
        
        ParseVideo --> ViewsUtils
        About --> ViewsUtils
        Document --> ViewsUtils
        Downloader --> ViewsUtils
        Shortcuts --> ViewsUtils
        
        ParseVideo -->|Uses| HybridCrawler["HybridCrawler"]
    end
```

Sources: [app/web/app.py](), [app/web/views/ParseVideo.py](), [app/main.py:141-144]()

The web interface is composed of:

1. **MainView**: The central controller that renders the main page and handles navigation
2. **Specialized Views**: Components that implement specific functionality:
   - **ParseVideo**: Core functionality for parsing and displaying video data
   - **About**: Information about the project
   - **Document**: API documentation
   - **Downloader**: Video download interface
   - **Shortcuts**: iOS shortcut documentation
3. **ViewsUtils**: Shared utilities used across different views

The web interface is integrated with FastAPI through the `asgi_app` adapter:

```python
# From app/main.py
if config['Web']['PyWebIO_Enable']:
    webapp = asgi_app(lambda: MainView().main_view())
    app.mount("/", webapp)
```

## Security and Authentication

The system implements various security mechanisms to interact with external APIs.

### Security Parameter Management

```mermaid
graph TD
    subgraph "Platform Security Parameters"
        DouyinSecurity["Douyin Security"]
        TikTokSecurity["TikTok Security"]
        BilibiliSecurity["Bilibili Security"]
        
        DouyinSecurity --> msToken["msToken"]
        DouyinSecurity --> ttwid["ttwid"]
        DouyinSecurity --> verifyFp["verifyFp"]
        DouyinSecurity --> s_v_web_id["s_v_web_id"]
        DouyinSecurity --> XBogus["X-Bogus"]
        DouyinSecurity --> ABogus["A-Bogus"]
        
        TikTokSecurity --> TikTok_msToken["msToken"]
        TikTokSecurity --> TikTok_ttwid["ttwid"]
        TikTokSecurity --> TikTok_XBogus["X-Bogus"]
        
        BilibiliSecurity --> wrid["w_rid"]
    end
    
    subgraph "Cookie Management"
        ConfigYAML["config.yaml"]
        ConfigYAML --> DouyinCookies["Douyin Web Cookies"]
        ConfigYAML --> TikTokCookies["TikTok Web Cookies"]
        ConfigYAML --> BilibiliCookies["Bilibili Cookies"]
    end
    
    DouyinCrawler["Douyin Web Crawler"] --> DouyinSecurity
    DouyinCrawler --> DouyinCookies
    TikTokCrawler["TikTok Crawler"] --> TikTokSecurity
    TikTokCrawler --> TikTokCookies
    BilibiliCrawler["Bilibili Crawler"] --> BilibiliSecurity
    BilibiliCrawler --> BilibiliCookies
```

Sources: [README.md:330-341]()

Security features include:

1. **Authentication Parameters**:
   - Platform-specific tokens (msToken, ttwid, verifyFp, etc.)
   - X-Bogus and A-Bogus parameters for Douyin and TikTok

2. **Cookie Management**:
   - Cookies stored in platform-specific config.yaml files
   - Used to authenticate requests to external APIs

3. **Token Generation**:
   - Dynamic generation of security tokens as needed

## Deployment Options

The system supports multiple deployment methods to accommodate different use cases.

### Deployment Architecture

```mermaid
graph TD
    subgraph "Deployment Options"
        PIP["Python Package\ndouyin-tiktok-scraper"]
        Docker["Docker Container"]
        Linux["Linux System Service"]
    end
    
    PIP --> PipUsage["from douyin_tiktok_scraper.scraper import Scraper"]
    
    Docker --> DockerPull["docker pull evil0ctal/douyin_tiktok_download_api"]
    Docker --> DockerRun["docker run -d -p 80:80 evil0ctal/douyin_tiktok_download_api"]
    
    Linux --> LinuxInstall["wget -O install.sh URL && sudo bash install.sh"]
    Linux --> LinuxService["systemctl start/stop Douyin_TikTok_Download_API.service"]
    
    PipUsage --> CustomApp["Custom Application"]
    DockerRun --> WebApp["Web Application\nhttp://localhost/"]
    LinuxService --> ServiceApp["System Service\nhttp://server-ip/"]
```

Sources: [README.md:342-462](), [Procfile:1-2]()

The system can be deployed in three main ways:

1. **Python Package**:
   - Install via pip: `pip install douyin-tiktok-scraper`
   - Use as a library in custom Python applications

2. **Docker Container**:
   - Pull official image: `docker pull evil0ctal/douyin_tiktok_download_api`
   - Run with appropriate port mapping
   - Access via web browser at http://localhost/

3. **Linux System Service**:
   - Install using the provided installation script
   - Manage with systemctl commands
   - Access via web browser at the server's IP address

Each deployment option has its advantages and is suitable for different scenarios.

## Project File Structure

The project follows a logical file organization that reflects the system architecture:

```
./Douyin_TikTok_Download_API/
├─app/
│  ├─api/               # FastAPI endpoints
│  │  ├─endpoints/      # API endpoint implementations
│  │  └─models/         # Data models
│  ├─download/          # Download functionality
│  └─web/               # PyWebIO web interface
│      └─views/         # Web interface views
└─crawlers/
  ├─bilibili/
  │  └─web/             # Bilibili web crawler
  ├─douyin/
  │  └─web/             # Douyin web crawler
  ├─hybrid/             # Hybrid crawler (dispatcher)
  ├─tiktok/
  │  ├─app/             # TikTok app crawler
  │  └─web/             # TikTok web crawler
  └─utils/              # Shared utilities
```

Sources: [README.md:146-167]()

This structure allows for easy navigation and maintenance of the codebase, with clear separation between different system components.

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [Screenshots/api_image_result.png](Screenshots/api_image_result.png)
- [Screenshots/api_video_result.png](Screenshots/api_video_result.png)
- [Screenshots/home.png](Screenshots/home.png)
- [Screenshots/multi_results.png](Screenshots/multi_results.png)
- [Screenshots/single_result.png](Screenshots/single_result.png)
- [Screenshots/tiktok_API.png](Screenshots/tiktok_API.png)
- [app/api/router.py](app/api/router.py)
- [app/main.py](app/main.py)

</details>



This page provides a comprehensive overview of the key features and capabilities of the Douyin_TikTok_Download_API system. This document covers the core functionalities, supported platforms, and the various interfaces available for interacting with the system. For installation instructions, please refer to [Installation and Setup](#2).

## Supported Platforms

The Douyin_TikTok_Download_API system provides comprehensive support for multiple social media platforms through its specialized crawlers:

```mermaid
graph TD
    subgraph "Platform Support"
        MainSystem["Douyin_TikTok_Download_API"]
        
        MainSystem --> DouyinSupport["Douyin Web Support"]
        MainSystem --> TikTokWebSupport["TikTok Web Support"]
        MainSystem --> TikTokAppSupport["TikTok App Support"]
        MainSystem --> BilibiliSupport["Bilibili Web Support"]
        
        DouyinSupport --> DW1["Video data extraction"]
        DouyinSupport --> DW2["User profile data"]
        DouyinSupport --> DW3["User posts & likes"]
        DouyinSupport --> DW4["Live stream data"]
        DouyinSupport --> DW5["Comment data"]
        
        TikTokWebSupport --> TW1["Video data extraction"]
        TikTokWebSupport --> TW2["User profile data"]
        TikTokWebSupport --> TW3["User posts & likes"]
        TikTokWebSupport --> TW4["Comment data"]
        
        TikTokAppSupport --> TA1["Mobile app data extraction"]
        
        BilibiliSupport --> BW1["Video data extraction"]
        BilibiliSupport --> BW2["User profile data"]
        BilibiliSupport --> BW3["Favorites & Collections"]
        BilibiliSupport --> BW4["Live stream data"]
        BilibiliSupport --> BW5["Comment data"]
    end
```

Sources: [README.md:155-241](). [README.en.md:155-217]()

## API Interface

The system exposes a well-organized RESTful API structure that provides access to all platform-specific crawlers and functionality:

```mermaid
graph LR
    subgraph "API Structure"
        MainRouter["Main API Router (/api)"]
        
        MainRouter --> HybridAPI["Hybrid API (/hybrid)"]
        MainRouter --> DouyinWeb["Douyin Web API (/douyin/web)"]
        MainRouter --> TikTokWeb["TikTok Web API (/tiktok/web)"]
        MainRouter --> TikTokApp["TikTok App API (/tiktok/app)"]
        MainRouter --> BilibiliWeb["Bilibili Web API (/bilibili/web)"]
        MainRouter --> iOSShortcut["iOS Shortcut API (/ios)"]
        MainRouter --> Download["Download API (/download)"]
        
        HybridAPI --> H1["video_data - Universal URL parsing"]
        
        DouyinWeb --> DW1["Video data"]
        DouyinWeb --> DW2["User profile"]
        DouyinWeb --> DW3["User posts"]
        DouyinWeb --> DW4["User likes"]
        DouyinWeb --> DW5["Live streams"]
        DouyinWeb --> DW6["Comments"]
        DouyinWeb --> DW7["Security tokens"]
        
        TikTokWeb --> TW1["Video data"]
        TikTokWeb --> TW2["User profile"]
        TikTokWeb --> TW3["User posts"]
        TikTokWeb --> TW4["User likes"]
        TikTokWeb --> TW5["Comments"]
        TikTokWeb --> TW6["Security tokens"]
        
        BilibiliWeb --> BW1["Video details"]
        BilibiliWeb --> BW2["Video streaming address"]
        BilibiliWeb --> BW3["User published works"]
        BilibiliWeb --> BW4["User favorites"]
        BilibiliWeb --> BW5["Live room info"]
    end
```

Sources: [app/api/router.py:1-29](), [README.md:155-241](), [README.en.md:155-217]()

## Hybrid Parsing System

A key feature of the Douyin_TikTok_Download_API is its hybrid parsing capability, which enables automatic platform detection and processing of URLs from different platforms through a unified interface:

```mermaid
sequenceDiagram
    participant Client
    participant Router as "APIRouter"
    participant HybridCrawler as "HybridCrawler"
    participant PlatformCrawlers as "Platform-specific Crawlers"
    participant ExternalAPIs as "External Platform APIs"

    Client->>Router: Request with URL (any platform)
    Router->>HybridCrawler: hybrid_parsing_single_video(url)
    
    HybridCrawler->>HybridCrawler: Identify platform from URL pattern
    
    alt Douyin URL
        HybridCrawler->>PlatformCrawlers: DouyinWebCrawler.fetch_one_video()
    else TikTok URL
        HybridCrawler->>PlatformCrawlers: TikTokWebCrawler.fetch_one_video()
    else TikTok App URL
        HybridCrawler->>PlatformCrawlers: TikTokAppCrawler.fetch_one_video()
    else Bilibili URL
        HybridCrawler->>PlatformCrawlers: BilibiliWebCrawler.fetch_one_video()
    end
    
    PlatformCrawlers->>PlatformCrawlers: Generate security tokens
    PlatformCrawlers->>ExternalAPIs: Make authenticated API request
    ExternalAPIs->>PlatformCrawlers: Return video/user data
    PlatformCrawlers->>HybridCrawler: Return processed data
    HybridCrawler->>Router: Return standardized response
    Router->>Client: JSON response
```

Sources: [README.md:225-240](), [README.en.md:222-237]()

## Authentication and Security Features

The system implements sophisticated security and authentication mechanisms to interact with various platform APIs:

```mermaid
graph TD
    subgraph "Security System"
        ConfigYAML["config.yaml Files"]
        TokenManager["Token Generation System"]
        
        ConfigYAML --> DouyinConfig["Douyin Web Cookies\nand Configuration"]
        ConfigYAML --> TikTokWebConfig["TikTok Web Cookies\nand Configuration"]
        ConfigYAML --> TikTokAppConfig["TikTok App Cookies\nand Configuration"]
        ConfigYAML --> BilibiliConfig["Bilibili Web Cookies\nand Configuration"]
        
        TokenManager --> SecurityParams["Security Parameters"]
        
        SecurityParams --> D1["Douyin Parameters:\nmsToken, ttwid, verifyFp,\ns_v_web_id, X-Bogus, A-Bogus"]
        SecurityParams --> T1["TikTok Parameters:\nmsToken, ttwid, X-Bogus"]
        SecurityParams --> B1["Bilibili Parameters:\nw_rid"]
        
        DouyinCrawler["Douyin Web Crawler"] --> TokenManager
        DouyinCrawler --> DouyinConfig
        
        TikTokWebCrawler["TikTok Web Crawler"] --> TokenManager
        TikTokWebCrawler --> TikTokWebConfig
        
        TikTokAppCrawler["TikTok App Crawler"] --> TokenManager
        TikTokAppCrawler --> TikTokAppConfig
        
        BilibiliCrawler["Bilibili Web Crawler"] --> TokenManager
        BilibiliCrawler --> BilibiliConfig
    end
```

The system includes sophisticated security features:
- Generation of platform-specific tokens required for API requests (msToken, ttwid, X-Bogus, etc.)
- Management of cookies and authentication data through config.yaml files
- Implementation of X-Bogus and A-Bogus algorithms for Douyin and TikTok API requests
- Secure handling of platform-specific authentication mechanisms

Sources: [README.md:310-336](), [README.en.md:328-341]()

## URL Processing Capabilities

The system supports a wide range of URL formats and link sharing conventions from the various platforms:

| Platform | Supported URL Formats |
|----------|----------------------|
| Douyin   | Share codes (e.g., `7.43 pda:/ 让你在几秒钟之内记住我 https://v.douyin.com/L5pbfdP/ 复制此链接，打开Dou音搜索，直接观看视频！`) |
|          | Short URLs (e.g., `https://v.douyin.com/L4FJNR3/`) |
|          | Normal URLs (e.g., `https://www.douyin.com/video/6914948781100338440`) |
|          | Discovery page URLs (e.g., `https://www.douyin.com/discover?modal_id=7069543727328398622`) |
| TikTok   | Short URLs (e.g., `https://www.tiktok.com/t/ZTR9nDNWq/`) |
|          | Normal URLs (e.g., `https://www.tiktok.com/@evil0ctal/video/7156033831819037994`) |
| Mixed    | Batch processing of multiple URLs from different platforms |

The system can extract necessary information from these different URL formats and process them appropriately.

Sources: [README.md:243-290](), [README.en.md:242-291]()

## Web Interface Features

The system provides a user-friendly web interface built with PyWebIO:

- Batch URL analysis capability for Douyin, TikTok, and Bilibili videos
- Automatic platform detection from input URLs
- Online video/image album downloading
- Watermark-free video downloading
- Language switching between English and Chinese
- Web-based visualization of parsed data
- Clean, responsive user interface

Sources: [README.md:126-133](), [README.en.md:126-133]()

## iOS Shortcut Integration

The system provides specialized API endpoints for integration with iOS Shortcuts:

- Dedicated iOS Shortcut API endpoints for easy mobile integration
- Ability to download watermark-free videos directly within iOS apps
- Clipboard reading functionality for quick URL parsing
- In-app download capabilities

Sources: [README.md:67-69](), [README.en.md:68-70]()

## Python Library

The Douyin_TikTok_Download_API can be used as a Python library, making it easy to integrate into other projects:

- Available as a PyPI package: `douyin-tiktok-scraper`
- Simple async API for hybrid parsing of URLs
- Functions for accessing all platform-specific features
- Example usage:

```python
import asyncio
from douyin_tiktok_scraper.scraper import Scraper

api = Scraper()

async def hybrid_parsing(url: str) -> dict:
    # Hybrid parsing(Douyin/TikTok URL)
    result = await api.hybrid_parsing(url)
    print(f"The hybrid parsing result:\n {result}")
    return result

asyncio.run(hybrid_parsing(url=input("Paste Douyin/TikTok/Bilibili share URL here: ")))
```

Sources: [README.md:223-239](), [README.en.md:221-240]()

## Platform-Specific Features

### Douyin Web API Features

- Video data analysis and extraction
- User profile information retrieval
- User homepage works, likes, and collections data
- User compiled works data
- Live streaming data retrieval
- Comment data retrieval
- Security token generation (msToken, verifyFp, s_v_web_id)
- X-Bogus and A-Bogus parameter generation
- User and video ID extraction utilities

Sources: [README.md:156-200](), [README.en.md:156-200]()

### TikTok Web API Features

- Video data extraction
- User profile information retrieval
- User homepage works, likes, and fan data
- User compiled works and playlist data
- Comment data retrieval
- Security token generation (msToken, ttwid)
- X-Bogus parameter generation
- User ID extraction utilities (sec_user_id, unique_id)

Sources: [README.md:202-222](), [README.en.md:180-200]()

### Bilibili Web API Features

- Video details extraction
- Video streaming address retrieval
- User published works data
- User favorites information
- User profile information
- Popular video information retrieval
- Comment and reply data retrieval
- User dynamics retrieval
- Live stream information and video streaming
- Live broadcast partition information

Sources: [README.md:224-239](), [README.en.md:201-217]()

## Performance Characteristics

The system offers high-performance data retrieval capabilities:

- Asynchronous architecture for efficient processing
- Fast API response times compared to official APIs
- Batch processing of multiple URLs in a single request
- Efficient crawling algorithms to minimize request overhead
- Server-side video downloading to bypass client-side restrictions

The benchmark screenshots in the repository show the system's performance compared to official APIs, demonstrating significantly faster response times.

Sources: [README.md:443-482](), [README.en.md:442-454]()

## Integration Architecture

The following diagram illustrates how the different components of the system integrate together:

```mermaid
graph TD
    subgraph "User Interfaces"
        Web["PyWebIO Web Interface"]
        API["FastAPI Endpoints"]
        iOS["iOS Shortcuts"]
    end
    
    subgraph "Core System"
        HybridCrawler["HybridCrawler"]
        DouyinCrawler["DouyinWebCrawler"]
        TikTokWebCrawler["TikTokWebCrawler"]
        TikTokAppCrawler["TikTokAppCrawler"]
        BilibiliCrawler["BilibiliWebCrawler"]
        DownloadService["Download Service"]
    end
    
    subgraph "External APIs"
        DouyinAPI["Douyin API"]
        TikTokAPI["TikTok API"]
        BilibiliAPI["Bilibili API"]
    end
    
    Web --> API
    iOS --> API
    
    API --> HybridCrawler
    API --> DouyinCrawler
    API --> TikTokWebCrawler
    API --> TikTokAppCrawler
    API --> BilibiliCrawler
    API --> DownloadService
    
    HybridCrawler --> DouyinCrawler
    HybridCrawler --> TikTokWebCrawler
    HybridCrawler --> TikTokAppCrawler
    HybridCrawler --> BilibiliCrawler
    
    DouyinCrawler --> DouyinAPI
    TikTokWebCrawler --> TikTokAPI
    TikTokAppCrawler --> TikTokAPI
    BilibiliCrawler --> BilibiliAPI
    
    DownloadService --> DouyinAPI
    DownloadService --> TikTokAPI
    DownloadService --> BilibiliAPI
```

Sources: [app/api/router.py:1-29](), [README.md:105-145](), [README.en.md:106-146]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [requirements.txt](requirements.txt)
- [start.sh](start.sh)

</details>



This document provides detailed instructions for installing and configuring the Douyin_TikTok_Download_API system. For an overview of the system's architecture and features, see [Overview](#1) and [System Architecture](#1.1).

## System Requirements

Before installing the Douyin_TikTok_Download_API, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Linux (recommended), macOS, or Windows |
| Python | Python 3.8 or higher |
| Network | Access to Douyin, TikTok, and Bilibili services |
| Server Location | US-based server recommended for optimal performance |

### Required Python Dependencies

The system requires several Python libraries that will be automatically installed during setup:

```
fastapi==0.110.2
httpx==0.27.0
pywebio==1.8.3
uvicorn==0.29.0
pydantic==2.7.0
PyYAML==6.0.1
```

A complete list of dependencies can be found in the requirements.txt file.

Sources: [requirements.txt:1-37]()

## Installation Methods

The Douyin_TikTok_Download_API can be installed using three different methods, depending on your needs and environment.

```mermaid
flowchart LR
    subgraph "Installation Methods"
        direction TB
        A["1. Linux One-Click Script"] --> A1["System Service"]
        B["2. Docker Container"] --> B1["Isolated Container"]
        C["3. Python Package"] --> C1["Library Integration"]
    end

    A1 --> D["Full API + Web Interface"]
    B1 --> D
    C1 --> E["API Functions Only"]

    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [README.md:342-462](), [bash/install.sh:1-62]()

### Method 1: Linux One-Click Installation

This method provides a complete system service installation using a bash script.

1. Run the installation script:

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh && sudo bash install.sh
```

2. The script will:
   - Install required packages (Git, Python3, PIP)
   - Clone the repository to `/www/wwwroot/Douyin_TikTok_Download_API`
   - Create a Python virtual environment
   - Install dependencies
   - Set up and start a system service

3. After installation, the service will be running at `http://localhost:80`

#### Service Management

Control the service using the following commands:

```bash
# Start the service
sudo systemctl start Douyin_TikTok_Download_API.service

# Stop the service
sudo systemctl stop Douyin_TikTok_Download_API.service

# Enable auto-start at boot
sudo systemctl enable Douyin_TikTok_Download_API.service

# Disable auto-start
sudo systemctl disable Douyin_TikTok_Download_API.service
```

#### Updating the Installation

To update an existing installation:

```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```

Sources: [bash/install.sh:1-62](), [bash/update.sh:1-32](), [daemon/Douyin_TikTok_Download_API.service:1-15]()

### Method 2: Docker Deployment

Docker provides a simple, isolated deployment option that works across platforms.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker Engine"
    participant Image as "evil0ctal/douyin_tiktok_download_api"
    participant Container as "douyin_tiktok_api Container"
    participant API as "API Server (port 80)"
    
    User->>Docker: docker pull evil0ctal/douyin_tiktok_download_api:latest
    Docker->>Image: Pull image
    User->>Docker: docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
    Docker->>Container: Create and start container
    Container->>API: Start API server
    User->>API: Access API at http://localhost
```

1. Pull the Docker image:

```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

2. Run the container:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

3. Verify the container is running:

```bash
docker ps
```

#### Advanced Docker Configuration

For advanced users, you can customize the Docker deployment:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -v /path/to/your/data:/data \
  evil0ctal/douyin_tiktok_download_api
```

To stop and remove the container:

```bash
docker stop douyin_tiktok_api
docker rm douyin_tiktok_api
```

Sources: [README.md:382-462]()

### Method 3: Python Package (Library Usage)

To use the API as a library in your Python projects:

1. Install the package:

```bash
pip install douyin-tiktok-scraper
```

2. Basic usage example:

```python
import asyncio
from douyin_tiktok_scraper.scraper import Scraper

api = Scraper()

async def hybrid_parsing(url: str) -> dict:
    # Hybrid parsing (Douyin/TikTok URL)
    result = await api.hybrid_parsing(url)
    print(f"The hybrid parsing result:\n {result}")
    return result

asyncio.run(hybrid_parsing(url=input("Paste Douyin/TikTok/Bilibili share URL here: ")))
```

Sources: [README.md:242-261]()

## Configuration

After installation, you'll need to configure the system for optimal performance. The system uses YAML configuration files for different components.

```mermaid
graph TD
    subgraph "Configuration Files Structure"
        MainConfig["config.yaml\n(Main configuration)"]
        
        MainConfig --> WebConfig["app/web/config.yaml\n(Web interface settings)"]
        MainConfig --> APIConfig["app/api/config.yaml\n(API settings)"]
        
        subgraph "Crawler Configurations"
            DouyinConfig["crawlers/douyin/web/config.yaml\n(Douyin crawler settings)"]
            TikTokWebConfig["crawlers/tiktok/web/config.yaml\n(TikTok web crawler settings)"]
            TikTokAppConfig["crawlers/tiktok/app/config.yaml\n(TikTok app crawler settings)"]
            BilibiliConfig["crawlers/bilibili/web/config.yaml\n(Bilibili crawler settings)"]
        end
    end
    
    style MainConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style DouyinConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TikTokWebConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
    style TikTokAppConfig fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [app/main.py:52-56](), [README.md:446-451]()

### Critical Configuration: Platform Cookies

**Important:** For the API to function correctly, you must update the cookie configurations for each platform:

1. Obtain the cookies from your browser after logging into:
   - Douyin website
   - TikTok website

2. Update the following cookie configuration files:
   - `/crawlers/douyin/web/config.yaml`
   - `/crawlers/tiktok/web/config.yaml`
   - `/crawlers/tiktok/app/config.yaml`

**Note:** Without valid cookies, the API will encounter rate limiting and may not function correctly.

Sources: [README.md:331-337]()

### Server Configuration

The main server settings are in `config.yaml` at the project root:

```yaml
API:
  Host_IP: "0.0.0.0"  # Change to specific IP if needed
  Host_Port: 80       # Web server port
  Version: "4.0.0"    # Current version
  Docs_URL: "/docs"   # API documentation URL
  Redoc_URL: "/redoc" # Redoc documentation URL

Web:
  PyWebIO_Enable: true  # Enable/disable web interface
```

After changing configuration, restart the service to apply changes:

```bash
sudo systemctl restart Douyin_TikTok_Download_API.service
```

Sources: [app/main.py:52-146]()

## Deployment Recommendations

### Server Location

It's recommended to deploy the service on US-based servers for optimal access to TikTok services. Some regions may experience connectivity issues or rate limiting.

### Resource Requirements

Minimum recommended server specifications:

| Resource | Minimum Requirement |
|----------|---------------------|
| CPU | 1 core |
| RAM | 1 GB |
| Disk | 10 GB |
| Network | 5 Mbps |

For high-traffic deployments, consider scaling resources accordingly.

### Security Considerations

Since the API works with third-party authentication credentials (cookies):

1. Restrict access to your API server if deployed publicly
2. Use HTTPS if exposing the API endpoint over the internet
3. Regularly update cookies as they expire

Sources: [README.md:342-345]()

## Troubleshooting

If you encounter issues after installation:

1. Check if the service is running:
   ```bash
   sudo systemctl status Douyin_TikTok_Download_API.service
   ```

2. Verify API accessibility:
   ```bash
   curl http://localhost/api/hybrid/video_data?url=https://www.douyin.com/video/7126745726494821640
   ```

3. Update cookies if you receive authentication errors

4. Check logs for detailed error information:
   ```bash
   journalctl -u Douyin_TikTok_Download_API.service -f
   ```

For further troubleshooting assistance, see [Troubleshooting and FAQ](#7).

Sources: [README.md:331-341]()

---

# Page: Requirements

# Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/main.py](app/main.py)
- [requirements.txt](requirements.txt)

</details>



This page outlines the necessary requirements for setting up and running the Douyin_TikTok_Download_API. It covers hardware, software, network, and configuration prerequisites. For detailed installation instructions, see [Installation Methods](#2.2), and for configuration details, see [Configuration](#2.3).

## Hardware Requirements

The Douyin_TikTok_Download_API has modest hardware requirements for basic operation, but requirements may scale with user load.

### Minimum Requirements

- **CPU**: 1 core (2+ cores recommended for production)
- **RAM**: 1GB (2GB+ recommended for production)
- **Storage**: 1GB for the application and dependencies
- **Network**: Stable internet connection

### Production Recommendations

For handling multiple concurrent requests:

- **CPU**: 4+ cores
- **RAM**: 4GB+
- **Storage**: 10GB+ (especially if storing downloaded videos temporarily)
- **Network**: High-bandwidth connection (100Mbps+)

Sources: [README.md:342-346]()

## Software Requirements

### Operating System

- **Recommended**: Linux (Ubuntu 20.04 LTS tested)
- **Alternative**: Any OS supporting Docker (Windows, macOS, Linux)

### Python Requirements

- **Python version**: 3.8 or higher (based on PyPI package metadata)

```mermaid
flowchart TD
    subgraph "Python Dependencies"
        Python["Python 3.8+"] --> Core["Core Dependencies"]
        Python --> Networking["Networking Libraries"]
        Python --> WebUI["Web Interface"]
        Python --> Security["Security Libraries"]
        
        Core --> FastAPI["fastapi 0.110.2"]
        Core --> Pydantic["pydantic 2.7.0"]
        Core --> PyYAML["PyYAML 6.0.1"]
        
        Networking --> HTTPX["httpx 0.27.0"]
        Networking --> Uvicorn["uvicorn 0.29.0"]
        Networking --> WebSockets["websockets 12.0"]
        
        WebUI --> PyWebIO["pywebio 1.8.3"]
        WebUI --> PyWebIOBattery["pywebio-battery 0.6.0"]
        WebUI --> Tornado["tornado 6.4"]
        
        Security --> Crypto["pycryptodomex 3.20.0"]
        Security --> BrowserCookie["browser-cookie3 0.19.1"]
        Security --> GMSSL["gmssl 3.2.2"]
    end
```

Sources: [requirements.txt:1-38]()

### Key Dependencies

The system depends on several Python packages to function properly:

| Package | Version | Purpose |
|---------|---------|---------|
| FastAPI | 0.110.2 | API framework |
| PyWebIO | 1.8.3 | Web interface |
| HTTPX | 0.27.0 | HTTP client for API requests |
| Pydantic | 2.7.0 | Data validation |
| uvicorn | 0.29.0 | ASGI server |
| PyYAML | 6.0.1 | Configuration parsing |
| browser-cookie3 | 0.19.1 | Cookie management |
| tenacity | ~=9.0.0 | Retry mechanism |
| gmssl | 3.2.2 | Cryptographic operations |

For a complete list of dependencies, refer to the requirements.txt file.

Sources: [requirements.txt:1-38]()

## Network Requirements

### Connectivity

- **Server Location**: US-based servers recommended for optimal performance
- **Firewall Configuration**: Outbound access to the following domains required:
  - `*.douyin.com` (Douyin API)
  - `*.tiktok.com` (TikTok API)
  - `*.bilibili.com` (Bilibili API)

### Port Configuration

- Default HTTP port (80) for the API and web interface
- Configurable in the configuration file

```mermaid
flowchart TD
    subgraph "Network Connectivity Requirements"
        Client["Client"] -->|"HTTP/HTTPS"| API["API Server (Port 80)"]
        
        API -->|"HTTPS"| DouyinAPI["Douyin API\n*.douyin.com"]
        API -->|"HTTPS"| TikTokAPI["TikTok API\n*.tiktok.com"]
        API -->|"HTTPS"| BilibiliAPI["Bilibili API\n*.bilibili.com"]
        
        DouyinAPI -.->|"Response"| API
        TikTokAPI -.->|"Response"| API
        BilibiliAPI -.->|"Response"| API
        
        API -.->|"HTTP/HTTPS"| Client
    end
```

Sources: [README.md:346](), [app/main.py:59-60]()

## External Service Requirements

### Account Requirements

- **Douyin/TikTok Accounts**: While not strictly required, logged-in accounts provide better API access
- **Browser Cookies**: Cookies from logged-in browser sessions for Douyin and TikTok

### API Authentication

- Douyin Web Cookies
- TikTok Web Cookies
- Authentication tokens (generated by the system or provided in configuration)

```mermaid
flowchart LR
    subgraph "Authentication Flow"
        Config["config.yaml"] -->|"Cookies"| TokenGen["Token Generator"]
        TokenGen -->|"msToken\nttwid\nverifyFp\ns_v_web_id"| DouyinSecurity["Douyin Security Params"]
        TokenGen -->|"msToken\nttwid"| TikTokSecurity["TikTok Security Params"]
        
        DouyinSecurity -->|"X-Bogus\nA-Bogus"| DouyinReq["Douyin API Requests"]
        TikTokSecurity -->|"X-Bogus"| TikTokReq["TikTok API Requests"]
        
        BilibiliCookies["Bilibili Cookies"] -->|"w_rid"| BilibiliReq["Bilibili API Requests"]
    end
```

Sources: [README.md:334-337]()

## Configuration Requirements

### Configuration Files

The system requires several configuration files:

- Main configuration: `config.yaml`
- Platform-specific configurations:
  - `/crawlers/douyin/web/config.yaml`
  - `/crawlers/tiktok/web/config.yaml`
  - `/crawlers/tiktok/app/config.yaml`
  - `/crawlers/bilibili/web/config.yaml`

### Required Configuration Parameters

- API host and port settings
- Cookie values for platform authentication
- Security token configurations

Sources: [README.md:446-450](), [app/main.py:52-56]()

## Deployment Requirements

### Environment Options

1. **Direct Linux Installation**
   - Ubuntu 20.04 LTS recommended
   - Python virtual environment
   - Systemd service for process management

2. **Docker Deployment**
   - Docker Engine 19.03+
   - No additional system requirements
   - Accessible via port mapping (default 80)

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Linux["Linux Direct Installation"] -->|"Install Script"| LinuxDep["System Service\n(systemd)"]
        Docker["Docker Deployment"] -->|"docker pull"| DockerDep["Container\n(exposed port 80)"]
        
        LinuxDep -->|"Start"| Running["Running API\nand Web Interface"]
        DockerDep -->|"Start"| Running
    end
```

Sources: [README.md:343-446]()

## Browser Requirements

For users of the web interface:

- Modern web browser with JavaScript support
- For administrators configuring the system:
  - Browser capable of accessing Douyin/TikTok websites
  - Ability to extract cookies from browser sessions

Sources: [README.md:334-337]()

## Special Considerations

### Regional Access

- Server should be able to access Douyin and TikTok platforms
- US-based servers recommended for optimal accessibility
- May require proxies or VPNs in regions where these services are restricted

### Cookie Management

- Regularly updated cookies required for stable operation
- Browser extension or manual extraction needed for cookie renewal
- Cookie rotation may be necessary for high-volume usage

Sources: [README.md:336-341]()

## Compatibility

The system is designed to work with the following platforms:

- Douyin Web API
- TikTok Web API
- TikTok App API
- Bilibili Web API

Compatibility with other social media platforms is not guaranteed.

Sources: [app/main.py:62-91]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [docker-compose.yml](docker-compose.yml)
- [start.py](start.py)
- [start.sh](start.sh)

</details>



This page details the various methods for installing and deploying the Douyin_TikTok_Download_API system. It covers Linux system service installation, Docker deployment, and Python package installation. For configuration information after installation, please see [Configuration](#2.3).

## Installation Methods Overview

The Douyin_TikTok_Download_API system can be installed through three primary methods, each suitable for different use cases:

```mermaid
flowchart TD
    User([User]) --> Decision["Choose Installation Method"]
    
    Decision --> LinuxMethod["Linux System Service"]
    Decision --> DockerMethod["Docker Container"]
    Decision --> PIPMethod["Python Package"]
    
    LinuxMethod --> |"install.sh"| SystemService["System Service\n(systemd)"]
    DockerMethod --> |"docker run/docker-compose"| Container["Docker Container"]
    PIPMethod --> |"pip install"| PythonLib["Python Library"]
    
    SystemService --> |"systemctl start"| API["FastAPI Service\n(/api)"]
    Container --> API
    PythonLib --> |"import"| CodeImport["Python Import\n(in your code)"]
    
    API --> WebInterface["Web Interface\n(PyWebIO)"]
    API --> APIEndpoints["API Endpoints"]
    
    subgraph "System Components"
        WebInterface
        APIEndpoints
    end
```

Sources: [README.md:343-384](), [Dockerfile:1-27](), [README.md:241-261]()

## Prerequisites for All Installation Methods

Before proceeding with installation, ensure your system meets these minimum requirements:

| Requirement | Details |
|-------------|---------|
| **Python**  | Python 3.8+ |
| **Network** | Stable internet connection |
| **Location**| Ideally, a server in a region that can access both Douyin and TikTok |
| **Storage** | At least 500MB of free disk space |

Additionally, for optimal functionality:
- A server located in a region that can access both Douyin and TikTok (US-based servers recommended)
- Valid cookies for Douyin and TikTok (for reliable API access)

Sources: [README.md:331-342]()

## Method 1: Linux System Service Installation

This method creates a system service that automatically starts on boot and can be managed through systemctl commands.

### One-Click Installation Script

The project provides a bash script for automatic installation on Linux (primarily tested on Ubuntu):

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh && sudo bash install.sh
```

This script performs the following actions:

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Git
    participant Python
    participant SystemD

    User->>System: Execute install.sh
    System->>System: Update package lists
    System->>System: Install git, python3, pip3, python3-venv
    System->>System: Create /www/wwwroot directory
    System->>Git: Clone repository
    System->>Python: Create virtual environment (venv)
    System->>Python: Install dependencies (requirements.txt)
    System->>SystemD: Create service file
    System->>SystemD: Enable service
    System->>SystemD: Start service
    System->>User: Installation complete
```

Sources: [bash/install.sh:1-62](), [daemon/Douyin_TikTok_Download_API.service:1-15]()

### Service Management

After installation, you can manage the service using these commands:

| Action | Command |
|--------|---------|
| **Start service** | `sudo systemctl start Douyin_TikTok_Download_API.service` |
| **Stop service** | `sudo systemctl stop Douyin_TikTok_Download_API.service` |
| **Enable autostart** | `sudo systemctl enable Douyin_TikTok_Download_API.service` |
| **Disable autostart** | `sudo systemctl disable Douyin_TikTok_Download_API.service` |
| **Check status** | `sudo systemctl status Douyin_TikTok_Download_API.service` |

Sources: [README.md:365-375]()

### Updating the Installation

To update an existing installation:

```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```

The update script:
1. Pulls the latest changes from the repository
2. Updates dependencies in the virtual environment
3. Restarts the service to apply changes

Sources: [bash/update.sh:1-32](), [README.md:377-380]()

## Method 2: Docker Installation

Docker provides an isolated, consistent environment for running the application.

### Option 1: Using Docker Run

Pull and run the Docker image directly:

```bash
# Pull the latest image
docker pull evil0ctal/douyin_tiktok_download_api:latest

# Run the container
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

Sources: [README.md:391-407]()

### Option 2: Using Docker Compose

For more advanced configuration, use Docker Compose:

1. Create a docker-compose.yml file:

```yaml
version: "3.9"
services:
  douyin_tiktok_download_api:
    image: evil0ctal/douyin_tiktok_download_api
    container_name: douyin_tiktok_api
    restart: always
    ports:
      - "80:80"
    volumes:
      - ./douyin_web/config.yaml:/app/crawlers/douyin/web/config.yaml
      - ./tiktok_web/config.yaml:/app/crawlers/tiktok/web/config.yaml
      - ./tiktok_app/config.yaml:/app/crawlers/tiktok/app/config.yaml
```

2. Start the container:

```bash
docker-compose up -d
```

```mermaid
flowchart LR
    subgraph "Host System"
        ConfigFiles["Configuration Files\n(on host)"]
        DockerEngine["Docker Engine"]
    end
    
    subgraph "Docker Container"
        direction TB
        App["start.py\n(Entry Point)"]
        PyWebIO["PyWebIO Interface"]
        FastAPI["FastAPI Endpoints"]
        Crawlers["Crawler Modules"]
        
        App --> FastAPI
        App --> PyWebIO
        FastAPI --> Crawlers
    end
    
    DockerEngine --> |"Creates"| Container
    ConfigFiles --> |"Mounted as volumes\n(config.yaml files)"| Crawlers
    
    Internet(["Internet"]) --> |"Port 80"| DockerEngine
```

Sources: [docker-compose.yml:1-18](), [README.md:430-443]()

### Docker Container Management

| Action | Command |
|--------|---------|
| **View running containers** | `docker ps` |
| **Stop container** | `docker stop douyin_tiktok_api` |
| **Remove container** | `docker rm douyin_tiktok_api` |
| **View logs** | `docker logs douyin_tiktok_api` |

Sources: [README.md:452-462]()

## Method 3: Python Package Installation

For integrating the API functionality into your own Python projects, you can install the package from PyPI.

```bash
pip install douyin-tiktok-scraper
```

Basic usage example:

```python
import asyncio
from douyin_tiktok_scraper.scraper import Scraper

api = Scraper()

async def hybrid_parsing(url: str) -> dict:
    # Hybrid parsing (Douyin/TikTok URL)
    result = await api.hybrid_parsing(url)
    print(f"The hybrid parsing result:\n {result}")
    return result

asyncio.run(hybrid_parsing(url=input("Paste Douyin/TikTok/Bilibili share URL here: ")))
```

**Note**: According to the documentation, this package may need updates to work with the latest version of the API.

Sources: [README.md:241-261]()

## Verifying Installation

After installation, you can verify the system is working by:

1. Accessing the web interface at `http://[your-server-ip]`
2. Accessing the API documentation at `http://[your-server-ip]/docs`

The main components that should be running:

```mermaid
flowchart TD
    subgraph "Douyin_TikTok_Download_API"
        MainProcess["start.py\nMain Process"] --> WebServer["FastAPI Server"]
        WebServer --> WebUI["PyWebIO Interface\n(/ endpoint)"]
        WebServer --> APIRouter["API Router\n(/api endpoint)"]
        
        APIRouter --> HybridAPI["Hybrid API\n(/api/hybrid)"]
        APIRouter --> DouyinAPI["Douyin API\n(/api/douyin)"] 
        APIRouter --> TikTokAPI["TikTok API\n(/api/tiktok)"]
        APIRouter --> BilibiliAPI["Bilibili API\n(/api/bilibili)"]
        APIRouter --> DownloadAPI["Download API\n(/api/download)"]
        APIRouter --> iOSAPI["iOS Shortcut API\n(/api/ios)"]
    end
```

Sources: [app/main.py:125-145](), [start.py:36-41]()

## Common Installation Issues

| Issue | Solution |
|-------|----------|
| **API returns no data** | Update the cookies in the corresponding config.yaml files (see [Configuration](#2.3)) |
| **Service fails to start** | Check logs with `sudo journalctl -u Douyin_TikTok_Download_API.service` |
| **Docker container exits** | Check container logs with `docker logs douyin_tiktok_api` |
| **Permission issues** | Ensure proper file permissions or run with sudo where needed |

Sources: [README.md:331-342]()

## Conclusion

Choose the installation method that best fits your use case:
- **Linux Service**: For dedicated servers with persistent deployments
- **Docker**: For simplified installation with isolated environments
- **Python Package**: For integration into existing Python applications

After installation, proceed to [Configuration](#2.3) to set up the system properly with valid cookies and other parameters.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/main.py](app/main.py)
- [config.yaml](config.yaml)
- [crawlers/douyin/web/config.yaml](crawlers/douyin/web/config.yaml)
- [crawlers/douyin/web/models.py](crawlers/douyin/web/models.py)

</details>



This page documents the configuration system for the Douyin_TikTok_Download_API project. It explains how to properly configure the API service and web interface by modifying the various configuration files in the repository. Configuration files control all aspects of the system including network settings, API behavior, web interface appearance, and platform-specific authentication parameters.

For information about installing the system, see [Installation Methods](#2.2).

## Configuration Overview

The Douyin_TikTok_Download_API project uses YAML configuration files to manage settings across different components. Understanding the configuration structure is essential for properly deploying and customizing the system.

```mermaid
graph TD
    subgraph "Configuration Files"
        MainConfig["Main Config\n(config.yaml)"]
        
        subgraph "Platform-Specific Configs"
            DouyinConfig["Douyin Web Config\n(/crawlers/douyin/web/config.yaml)"]
            TikTokWebConfig["TikTok Web Config\n(/crawlers/tiktok/web/config.yaml)"]
            TikTokAppConfig["TikTok App Config\n(/crawlers/tiktok/app/config.yaml)"]
            BilibiliConfig["Bilibili Web Config\n(/crawlers/bilibili/web/config.yaml)"]
        end
    end
    
    subgraph "System Components"
        API["FastAPI Service"]
        WebUI["PyWebIO Interface"]
        
        subgraph "Crawlers"
            HybridCrawler["Hybrid Crawler"]
            DouyinCrawler["Douyin Web Crawler"]
            TikTokWebCrawler["TikTok Web Crawler"]
            TikTokAppCrawler["TikTok App Crawler"]
            BilibiliCrawler["Bilibili Web Crawler"]
        end
        
        Download["Download Manager"]
    end
    
    MainConfig --> API
    MainConfig --> WebUI
    MainConfig --> Download
    
    DouyinConfig --> DouyinCrawler
    TikTokWebConfig --> TikTokWebCrawler
    TikTokAppConfig --> TikTokAppCrawler
    BilibiliConfig --> BilibiliCrawler
    
    DouyinCrawler --> HybridCrawler
    TikTokWebCrawler --> HybridCrawler
    TikTokAppCrawler --> HybridCrawler
    BilibiliCrawler --> HybridCrawler
```

*Configuration Files Relationship Diagram*

Sources: [config.yaml](), [crawlers/douyin/web/config.yaml](), [app/main.py:52-56]()

## Main Configuration File

The main configuration file (`config.yaml`) located in the project root directory controls global settings for the entire system. This file is divided into three main sections: Web, API, and iOS_Shortcut.

### Web Configuration Section

This section controls the PyWebIO web interface:

```yaml
Web:
  # APP Switch
  PyWebIO_Enable: true    # Enable APP | 启用APP

  # APP Information
  Domain: https://douyin.wtf    # Web domain | Web域名

  # APP Configuration
  PyWebIO_Theme: minty    # PyWebIO theme | PyWebIO主题
  Max_Take_URLs: 30       # Maximum number of URLs that can be taken at a time

  # Web Information
  Tab_Title: Douyin_TikTok_Download_API    # Web title | Web标题
  Description: Douyin_TikTok_Download_API is a free open-source API service...
  Favicon: https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/logo/logo192.png

  # Fun Configuration
  Easter_Egg: true        # Enable Easter Egg | 启用彩蛋
  Live2D_Enable: true
  Live2D_JS: https://fastly.jsdelivr.net/gh/TikHubIO/TikHub_live2d@latest/autoload.js
```

### API Configuration Section

This section controls the FastAPI service:

```yaml
API:
  # Network Configuration
  Host_IP: 0.0.0.0        # default IP | 默认IP
  Host_Port: 80           # default port is 80 | 默认端口为80
  Docs_URL: /docs         # API documentation URL | API文档URL
  Redoc_URL: /redoc       # API documentation URL | API文档URL

  # API Information
  Version: V4.1.2         # API version | API版本
  Update_Time: 2025/03/16 # API update time | API更新时间
  Environment: Demo       # API environment | API环境

  # Download Configuration
  Download_Switch: true   # Enable download function | 启用下载功能

  # File Configuration
  Download_Path: "./download"  # Default download directory | 默认下载目录
  Download_File_Prefix: "douyin.wtf_"  # Default download file prefix
```

### iOS Shortcut Configuration Section

This section contains information about the iOS shortcut integration:

```yaml
iOS_Shortcut:
  iOS_Shortcut_Version: 7.0
  iOS_Shortcut_Update_Time: 2024/07/05
  iOS_Shortcut_Link: https://www.icloud.com/shortcuts/06f891a026df40cfa967a907feaea632
  iOS_Shortcut_Link_EN: https://www.icloud.com/shortcuts/06f891a026df40cfa967a907feaea632
  iOS_Shortcut_Update_Note: 重构了快捷指令以兼容TikHub API。
  iOS_Shortcut_Update_Note_EN: Refactored the shortcut to be compatible with the TikHub API.
```

Here's a summary of key configuration parameters in the main configuration file:

| Section | Key | Description | Default Value |
|---------|-----|-------------|---------------|
| Web | PyWebIO_Enable | Enable/disable web interface | true |
| Web | Domain | Web domain for the service | https://douyin.wtf |
| Web | Max_Take_URLs | Maximum URLs processed at once | 30 |
| API | Host_IP | Listening IP address | 0.0.0.0 |
| API | Host_Port | Listening port | 80 |
| API | Download_Switch | Enable/disable download functionality | true |
| API | Download_Path | Directory for downloaded files | "./download" |
| API | Download_File_Prefix | Prefix for downloaded files | "douyin.wtf_" |

Sources: [config.yaml:1-53](), [app/main.py:59-60](), [app/main.py:94-96]()

## Platform-Specific Configuration Files

The system includes separate configuration files for each platform crawler. These files contain platform-specific settings, especially authentication parameters.

### Douyin Web Configuration

The most critical platform-specific configuration is for Douyin web crawler (`crawlers/douyin/web/config.yaml`), which requires valid cookies for authentication:

```yaml
TokenManager:
  douyin:
    headers:
      Accept-Language: zh-CN,zh;q=0.8,zh-TW;q=0.7,zh-HK;q=0.5,en-US;q=0.3,en;q=0.2
      User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36...
      Referer: https://www.douyin.com/
      Cookie: __ac_nonce=067d687ac00d70af16eab; __ac_signature=_02B4Z6wo00f...
    
    proxies:
      http:
      https:
    
    msToken:
      url: https://mssdk.bytedance.com/web/report
      magic: 538969122
      version: 1
      dataType: 8
      strData: fWOdJTQR3/jwmZqBBsPO6tdNEc1jX7YTwPg0Z8CT+j3HScLFbj...
```

```mermaid
flowchart LR
    subgraph "Configuration Loading Process"
        A["Load main config.yaml"] --> B["Initialize API settings"]
        B --> C["Initialize Web interface"]
        C --> D["Load platform-specific configurations"]
        D --> E["Initialize crawlers with platform configs"]
    end
    
    subgraph "API Request Flow"
        F["Client Request"] --> G["FastAPI Router"]
        G --> H["Hybrid Crawler"]
        H --> I["Platform-specific Crawler"]
        I --> J["Add auth tokens from config"]
        J --> K["Make external API request"]
    end
```

*Configuration Loading and Usage Flow*

Sources: [crawlers/douyin/web/config.yaml:1-30](), [app/main.py:52-56]()

## Authentication and Security Configuration

Authentication parameters are a critical part of the configuration. Each platform requires different security tokens and cookies to function correctly.

### Cookie Configuration

The platform-specific configuration files contain cookies and other security parameters needed for authentication with the respective platforms. The most important one to modify is the `Cookie` field in the Douyin web configuration:

```yaml
# Comment from config file:
# 你唯一需要修改的地方就是这里的Cookie，然后保存后重启程序即可。
# The only place you need to modify is the Cookie here, and then save and restart the program.
Cookie: __ac_nonce=067d687ac00d70af16eab; __ac_signature=_02B4Z6wo00f018O6kmgAAIDAR1H8JrcivBPDi5bAAJdBcf; ttwid=1%7C46sVJ6G5zO0ZRKBqbFef2B13U3CqP9gLwQEH8IV2y6A%7C1742112685%7Cae649397cca7dde21884d5f8e3e3d53eb2361aa64af04cd6889fa71d7f23344b; ...
```

### Security Token Managers

The system uses several token management utilities that are configured in the platform-specific files:

| Platform | Token Type | Description |
|----------|------------|-------------|
| Douyin | msToken | Session token for requests |
| Douyin | ttwid | Authentication token |
| Douyin | verifyFp | Verification fingerprint |
| Douyin | X-Bogus | Signature for request URLs |
| TikTok | msToken | Session token for requests |
| TikTok | ttwid | Authentication token |
| TikTok | X-Bogus | Signature for request URLs |

The token configuration parameters are used by the `TokenManager` class to generate or validate security tokens:

```mermaid
graph TD
    subgraph "Security Token System"
        Config["Platform Configs\n(config.yaml files)"] --> TM["TokenManager"]
        TM --> Tokens["Generated Security Tokens"]
        
        subgraph "Token Types"
            msToken["msToken"]
            ttwid["ttwid"]
            verifyFp["verifyFp"]
            XBogus["X-Bogus"]
            ABogus["A-Bogus"]
        end
        
        Tokens --> msToken
        Tokens --> ttwid
        Tokens --> verifyFp
        Tokens --> XBogus
        Tokens --> ABogus
        
        Crawlers["Platform Crawlers"] --> TM
        msToken --> Requests["API Requests"]
        ttwid --> Requests
        verifyFp --> Requests
        XBogus --> Requests
        ABogus --> Requests
    end
```

*Security Token Configuration and Flow*

Sources: [crawlers/douyin/web/config.yaml:9-11](), [crawlers/douyin/web/config.yaml:17-24](), [crawlers/douyin/web/models.py:42](), [crawlers/douyin/web/models.py:71]()

## Configuration Loading Process

The configuration files are loaded during application startup. The main application file (`app/main.py`) loads the main configuration file and initializes the system components:

```python
# Load Config
config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'config.yaml')
with open(config_path, 'r', encoding='utf-8') as file:
    config = yaml.safe_load(file)

Host_IP = config['API']['Host_IP']
Host_Port = config['API']['Host_Port']
```

The platform-specific configuration files are loaded by their respective crawler modules when needed.

## Recommended Configuration Changes

When deploying the system, you should modify these configuration items:

1. **Douyin Cookie**: Update the `Cookie` field in `crawlers/douyin/web/config.yaml` with valid cookies from a web browser session
2. **Network Settings**: Set appropriate `Host_IP` and `Host_Port` in the main `config.yaml` if you're not using the defaults
3. **Download Path**: Customize the `Download_Path` if you need to store downloads in a specific location
4. **Web Domain**: Update the `Domain` in the Web section if you're hosting the service under a specific domain

## Configuration Validation and Troubleshooting

While the system doesn't have explicit configuration validation, issues with configuration typically manifest as authentication failures when accessing platform APIs. If you encounter API errors, check:

1. Cookie values in platform-specific configuration files
2. Network configuration (IP and port settings)
3. Download path permissions (if using download functionality)

Sources: [README.md:333-341]()

## Best Practices

1. **Keep cookies updated**: Platform cookies expire regularly. Keep them updated for continued functionality.
2. **Use region-appropriate servers**: Deploy in regions where the target platforms (Douyin/TikTok) are accessible.
3. **Monitor log files**: Check application logs for configuration-related issues.
4. **Backup configurations**: Before making changes, backup your configuration files.

Sources: [README.md:345-346]()

This page provided an overview of the configuration system in the Douyin_TikTok_Download_API project. For information about deploying the system, see [Deployment Options](#6).

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/router.py](app/api/router.py)

</details>



This document provides a comprehensive reference for all API endpoints available in the Douyin_TikTok_Download_API system. These endpoints enable parsing and downloading content from Douyin, TikTok, and Bilibili platforms. For installation instructions, refer to [Installation and Setup](#2). For information about the crawler system that powers these APIs, see [Crawler System](#4).

## API Structure Overview

The API is organized into several modules, each serving specific platforms or functions:

```mermaid
graph TD
    subgraph "API Router Structure"
        MainRouter["Main API Router (/api)"]
        
        MainRouter --> TikTokWeb["/tiktok/web"]
        MainRouter --> TikTokApp["/tiktok/app"]
        MainRouter --> DouyinWeb["/douyin/web"]
        MainRouter --> BilibiliWeb["/bilibili/web"]
        MainRouter --> HybridAPI["/hybrid"]
        MainRouter --> iOSShortcut["/ios"]
        MainRouter --> Download["/download"]
        
        HybridAPI --> VideoData["/video_data"]
        Download --> DownloadFile["/download"]
    end
```

Sources: [app/api/router.py:10-29]()

## Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant Router as "FastAPI Router"
    participant Hybrid as "HybridCrawler"
    participant Platform as "Platform Crawler"
    participant ExternalAPI as "External Platform API"
    
    Client->>Router: Request (e.g., /api/hybrid/video_data?url=...)
    Router->>Hybrid: Forward to appropriate handler
    
    Hybrid->>Hybrid: Identify platform from URL
    
    alt Douyin URL
        Hybrid->>Platform: DouyinWebCrawler.fetch_one_video()
    else TikTok URL
        Hybrid->>Platform: TikTokWebCrawler.fetch_one_video()
    else Bilibili URL
        Hybrid->>Platform: BilibiliWebCrawler.fetch_one_video()
    end
    
    Platform->>Platform: Generate security tokens
    Platform->>ExternalAPI: Authenticated API request
    ExternalAPI->>Platform: Response with video/user data
    Platform->>Hybrid: Processed data
    Hybrid->>Router: Formatted response
    Router->>Client: JSON response
```

Sources: [README.en.md:115-122]()

## Authentication and Security

Most API endpoints require security parameters when interacting with platform APIs:

```mermaid
graph TD
    subgraph "Platform Security Parameters"
        DouyinSecurity["Douyin Security"]
        TikTokSecurity["TikTok Security"]
        BilibiliSecurity["Bilibili Security"]
        
        DouyinSecurity --> msToken["msToken"]
        DouyinSecurity --> ttwid["ttwid"]
        DouyinSecurity --> verifyFp["verifyFp"]
        DouyinSecurity --> s_v_web_id["s_v_web_id"]
        DouyinSecurity --> XBogus["X-Bogus"]
        DouyinSecurity --> ABogus["A-Bogus"]
        
        TikTokSecurity --> TikTok_msToken["msToken"]
        TikTokSecurity --> TikTok_ttwid["ttwid"]
        TikTokSecurity --> TikTok_XBogus["X-Bogus"]
        
        BilibiliSecurity --> wrid["w_rid"]
    end
    
    subgraph "Cookie Management"
        ConfigYAML["config.yaml"]
        ConfigYAML --> DouyinCookies["Douyin Web Cookies"]
        ConfigYAML --> TikTokCookies["TikTok Web Cookies"]
        ConfigYAML --> BilibiliCookies["Bilibili Cookies"]
    end
```

Sources: [README.en.md:310-318]()

## Supported URL Formats

The API accepts various URL formats from different platforms:

| Platform | URL Format Example |
|----------|-------------------|
| Douyin Share Code | `7.43 pda:/ 让你在几秒钟之内记住我 https://v.douyin.com/L5pbfdP/ 复制此链接，打开Dou音搜索，直接观看视频！` |
| Douyin Short URL | `https://v.douyin.com/L4FJNR3/` |
| Douyin Web URL | `https://www.douyin.com/video/6914948781100338440` |
| Douyin Discovery URL | `https://www.douyin.com/discover?modal_id=7069543727328398622` |
| TikTok Short URL | `https://www.tiktok.com/t/ZTR9nDNWq/` |
| TikTok Web URL | `https://www.tiktok.com/@evil0ctal/video/7156033831819037994` |

Sources: [README.en.md:246-292]()

## API Endpoints

### 3.1 Hybrid API

The Hybrid API can handle URLs from multiple platforms, automatically detecting the platform and routing to the appropriate crawler.

#### `/api/hybrid/video_data`

**Description**: Parse a video URL from Douyin, TikTok, or Bilibili and return its metadata.

**Request Parameters**:
- `url` (string, required): The video URL to parse
- `minimal` (boolean, optional, default=false): If true, returns minimal video information

**Response**: JSON with video metadata (title, author, download URLs, etc.)

**Example**:
```
GET /api/hybrid/video_data?url=https://www.douyin.com/video/6914948781100338440
```

Sources: [README.en.md:303-304]()

### 3.2 Douyin Web API

Endpoints for interacting with Douyin (Chinese version of TikTok).

#### `/api/douyin/web/video_data`

**Description**: Parse a Douyin video URL and return video metadata.

**Request Parameters**:
- `url` (string, required): The Douyin video URL
- `minimal` (boolean, optional, default=false): If true, returns minimal information

**Response**: JSON with video metadata

#### `/api/douyin/web/user_info`

**Description**: Get information about a Douyin user.

**Request Parameters**:
- `sec_user_id` (string, required): The Douyin user ID

**Response**: JSON with user information

#### `/api/douyin/web/user_videos`

**Description**: Get videos posted by a Douyin user.

**Request Parameters**:
- `sec_user_id` (string, required): The Douyin user ID
- `max_cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=20): Number of videos to return

**Response**: JSON with list of videos and pagination information

#### `/api/douyin/web/user_likes`

**Description**: Get videos liked by a Douyin user.

**Request Parameters**:
- `sec_user_id` (string, required): The Douyin user ID
- `max_cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=20): Number of videos to return

**Response**: JSON with list of videos and pagination information

#### `/api/douyin/web/live_info`

**Description**: Get information about a Douyin live stream.

**Request Parameters**:
- `web_rid` (string, required): The Douyin live room ID

**Response**: JSON with live stream information

#### `/api/douyin/web/video_comments`

**Description**: Get comments on a Douyin video.

**Request Parameters**:
- `aweme_id` (string, required): The Douyin video ID
- `cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=20): Number of comments to return

**Response**: JSON with list of comments and pagination information

#### Security Token Endpoints

Douyin Web API also provides endpoints for generating security tokens:

- `/api/douyin/web/generate_ms_token`
- `/api/douyin/web/generate_verify_fp`
- `/api/douyin/web/generate_s_v_web_id`
- `/api/douyin/web/generate_x_bogus`
- `/api/douyin/web/generate_a_bogus`

#### ID Extraction Endpoints

- `/api/douyin/web/extract_user_id`
- `/api/douyin/web/extract_video_id`
- `/api/douyin/web/extract_live_room_id`

Sources: [README.en.md:156-179]()

### 3.3 TikTok Web API

Endpoints for interacting with TikTok (international version).

#### `/api/tiktok/web/video_data`

**Description**: Parse a TikTok video URL and return video metadata.

**Request Parameters**:
- `url` (string, required): The TikTok video URL
- `minimal` (boolean, optional, default=false): If true, returns minimal information

**Response**: JSON with video metadata

#### `/api/tiktok/web/user_info`

**Description**: Get information about a TikTok user.

**Request Parameters**:
- `sec_user_id` (string, required): The TikTok user ID

**Response**: JSON with user information

#### `/api/tiktok/web/user_videos`

**Description**: Get videos posted by a TikTok user.

**Request Parameters**:
- `sec_user_id` (string, required): The TikTok user ID
- `cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=30): Number of videos to return

**Response**: JSON with list of videos and pagination information

#### `/api/tiktok/web/user_likes`

**Description**: Get videos liked by a TikTok user.

**Request Parameters**:
- `sec_user_id` (string, required): The TikTok user ID
- `cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=30): Number of videos to return

**Response**: JSON with list of videos and pagination information

#### `/api/tiktok/web/user_followers`

**Description**: Get followers of a TikTok user.

**Request Parameters**:
- `sec_user_id` (string, required): The TikTok user ID
- `max_time` (integer, optional): Pagination parameter
- `count` (integer, optional, default=20): Number of followers to return

**Response**: JSON with list of users and pagination information

#### `/api/tiktok/web/user_following`

**Description**: Get users followed by a TikTok user.

**Request Parameters**:
- `sec_user_id` (string, required): The TikTok user ID
- `max_time` (integer, optional): Pagination parameter
- `count` (integer, optional, default=20): Number of following to return

**Response**: JSON with list of users and pagination information

#### `/api/tiktok/web/video_comments`

**Description**: Get comments on a TikTok video.

**Request Parameters**:
- `video_id` (string, required): The TikTok video ID
- `cursor` (integer, optional, default=0): Pagination cursor
- `count` (integer, optional, default=20): Number of comments to return

**Response**: JSON with list of comments and pagination information

#### Security Token Endpoints

- `/api/tiktok/web/generate_ms_token`
- `/api/tiktok/web/generate_tt_wid`
- `/api/tiktok/web/generate_x_bogus`

#### ID Extraction Endpoints

- `/api/tiktok/web/extract_user_id`
- `/api/tiktok/web/extract_video_id`
- `/api/tiktok/web/get_user_unique_id`

Sources: [README.en.md:180-201]()

### 3.4 TikTok App API

The TikTok App API provides endpoints for interacting with TikTok through its app API, which may offer different functionality compared to the web API.

Specific endpoints are similar to the TikTok Web API but use app-specific methods to retrieve data.

Sources: [app/api/router.py:13-14]()

### 3.5 Bilibili Web API

Endpoints for interacting with Bilibili, a popular Chinese video sharing platform.

#### `/api/bilibili/web/video_info`

**Description**: Get information about a Bilibili video.

**Request Parameters**:
- `bvid` (string, required): The Bilibili video ID (BV format)

**Response**: JSON with video information

#### `/api/bilibili/web/video_stream`

**Description**: Get streaming URLs for a Bilibili video.

**Request Parameters**:
- `bvid` (string, required): The Bilibili video ID (BV format)
- `cid` (string, optional): The Bilibili video part ID

**Response**: JSON with video stream URLs in different qualities

#### `/api/bilibili/web/user_info`

**Description**: Get information about a Bilibili user.

**Request Parameters**:
- `mid` (string, required): The Bilibili user ID

**Response**: JSON with user information

#### `/api/bilibili/web/user_videos`

**Description**: Get videos posted by a Bilibili user.

**Request Parameters**:
- `mid` (string, required): The Bilibili user ID
- `page` (integer, optional, default=1): Page number
- `pagesize` (integer, optional, default=30): Number of videos per page

**Response**: JSON with list of videos and pagination information

#### `/api/bilibili/web/user_favorites`

**Description**: Get all favorites information of a Bilibili user.

**Request Parameters**:
- `mid` (string, required): The Bilibili user ID

**Response**: JSON with user favorites information

#### `/api/bilibili/web/favorites_videos`

**Description**: Get videos in a specified Bilibili favorites collection.

**Request Parameters**:
- `media_id` (string, required): The favorites collection ID

**Response**: JSON with list of videos in the favorites

#### `/api/bilibili/web/video_comments`

**Description**: Get comments on a Bilibili video.

**Request Parameters**:
- `oid` (string, required): The Bilibili video ID
- `type` (integer, optional, default=1): Comment type
- `page` (integer, optional, default=1): Page number
- `sort` (integer, optional, default=2): Sort method (2 for hot, 0 for time)

**Response**: JSON with list of comments and pagination information

#### `/api/bilibili/web/live_info`

**Description**: Get information about a Bilibili live stream.

**Request Parameters**:
- `room_id` (string, required): The Bilibili live room ID

**Response**: JSON with live stream information

Sources: [README.en.md:202-218]()

### 3.6 Download API

The Download API provides endpoints for downloading videos or picture albums.

#### `/api/download`

**Description**: Download a video or picture album from Douyin, TikTok, or Bilibili.

**Request Parameters**:
- `url` (string, required): The URL of the content to download
- `prefix` (boolean, optional, default=true): Whether to add a prefix to the downloaded file name
- `with_watermark` (boolean, optional, default=false): Whether to download the video with watermark

**Response**: The actual file to be downloaded (video or ZIP file for picture albums)

**Example**:
```
GET /api/download?url=https://www.douyin.com/video/6914948781100338440&prefix=true&with_watermark=false
```

Sources: [README.en.md:305]()

### 3.7 iOS Shortcut API

The iOS Shortcut API enables integration with iOS shortcuts for easy downloading of watermark-free videos directly on iOS devices.

#### `/api/ios`

**Description**: Process requests from iOS shortcuts.

**Request Parameters**:
- `url` (string, required): The URL of the content to process
- Various other parameters depending on the specific functionality

**Response**: JSON with processed data or download links

Sources: [app/api/router.py:25-26]()

## Response Format Example

Below is an example of a typical response from the `/api/hybrid/video_data` endpoint:

```json
{
  "status": "success",
  "message": "Successfully parsed video data",
  "platform": "douyin",
  "data": {
    "aweme_id": "7156033831819037994",
    "desc": "Video title/description",
    "create_time": 1668405749,
    "author": {
      "uid": "MS4wLjABAAAAOCNkaYVIwP1AOmH-Yhx8U4OiU2aRpsvW6_NM7adF2qs",
      "short_id": "12345678",
      "nickname": "Username",
      "signature": "User bio",
      "avatar_larger": {
        "uri": "avatar-url",
        "url_list": ["https://p3.douyinpic.com/avatar.jpg"]
      },
      "follower_count": 1000,
      "total_favorited": 5000
    },
    "video": {
      "play_addr": {
        "uri": "video-url",
        "url_list": ["https://aweme.snssdk.com/video.mp4"]
      },
      "cover": {
        "uri": "cover-url",
        "url_list": ["https://p3.douyinpic.com/cover.jpg"]
      },
      "duration": 15000,
      "width": 1080,
      "height": 1920,
      "ratio": "720p"
    },
    "statistics": {
      "digg_count": 1000,
      "comment_count": 100,
      "share_count": 50
    },
    "music": {
      "id": 7156033843873506000,
      "title": "Music title",
      "author": "Music author",
      "play_url": {
        "uri": "music-url",
        "url_list": ["https://sf16-ies-music.tiktokcdn.com/music.mp3"]
      }
    }
  }
}
```

## Error Handling

All API endpoints return standard HTTP status codes:

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 400 | Bad request (invalid parameters) |
| 403 | Forbidden (authentication issues) |
| 404 | Not found (invalid URL or resource not found) |
| 500 | Internal server error |

Error responses include a JSON body with error details:

```json
{
  "status": "error",
  "message": "Detailed error message",
  "error_code": "ERROR_CODE"
}
```

## Rate Limiting

The API implements rate limiting to prevent abuse. Responses include the following headers:

- `X-RateLimit-Limit`: Maximum requests allowed in the time window
- `X-RateLimit-Remaining`: Remaining requests in the current time window
- `X-RateLimit-Reset`: Time when the rate limit resets (Unix timestamp)

When rate limits are exceeded, the API returns a 429 (Too Many Requests) status code.

---

# Page: Hybrid API

# Hybrid API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/tiktok_app.py](app/api/endpoints/tiktok_app.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/hybrid/hybrid_crawler.py](crawlers/hybrid/hybrid_crawler.py)
- [crawlers/tiktok/app/app_crawler.py](crawlers/tiktok/app/app_crawler.py)

</details>



The Hybrid API provides a unified interface for processing and extracting data from multiple video platforms (Douyin, TikTok, and Bilibili) through a single endpoint. This API serves as an abstraction layer that intelligently routes requests to the appropriate platform-specific crawlers based on the URL pattern, returning standardized response data regardless of the source platform.

For platform-specific API endpoints, see [Douyin Web API](#3.2), [TikTok Web API](#3.3), [TikTok App API](#3.4), and [Bilibili Web API](#3.5).

## Endpoints

The Hybrid API exposes the following endpoint:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/hybrid/video_data` | GET | Parse video data from multiple platforms (Douyin, TikTok, Bilibili) |

Sources: [app/api/router.py:23-23]()

## Request Parameters

The video_data endpoint accepts the following parameters:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `url` | string | Yes | URL of the video to parse (Douyin, TikTok, or Bilibili) |
| `minimal` | boolean | No | If true, returns a reduced data set with only essential information (default: false) |

## Architecture Overview

The Hybrid API functions as a facade over multiple platform-specific crawler systems, routing requests to the appropriate crawler based on URL analysis.

```mermaid
graph TD
    Client["Client"] --> |"Request to /api/hybrid/video_data"| HybridAPI["Hybrid API Endpoint"]
    
    HybridAPI --> HybridCrawler["HybridCrawler"]
    
    HybridCrawler --> |"URL contains 'douyin'"| DouyinWebCrawler["DouyinWebCrawler"]
    HybridCrawler --> |"URL contains 'tiktok'"| TikTokAPPCrawler["TikTokAPPCrawler"]
    
    DouyinWebCrawler --> |"fetch_one_video()"| DouyinAPI["Douyin API"]
    TikTokAPPCrawler --> |"fetch_one_video()"| TikTokAPI["TikTok API"]
    
    DouyinAPI --> HybridCrawler
    TikTokAPI --> HybridCrawler
    
    HybridCrawler --> |"Process and standardize data"| HybridAPI
    HybridAPI --> |"Standardized response"| Client
```

Sources: [crawlers/hybrid/hybrid_crawler.py:41-46](), [crawlers/hybrid/hybrid_crawler.py:47-203]()

## Request Flow

The following sequence diagram illustrates how a request is processed through the Hybrid API system:

```mermaid
sequenceDiagram
    participant Client
    participant HybridAPI as "Hybrid API (/api/hybrid/video_data)"
    participant HybridCrawler
    participant DouyinCrawler as "DouyinWebCrawler"
    participant TikTokCrawler as "TikTokAPPCrawler"
    participant PlatformAPI as "Platform API (Douyin/TikTok)"
    
    Client->>HybridAPI: GET /api/hybrid/video_data?url=...&minimal=true
    HybridAPI->>HybridCrawler: hybrid_parsing_single_video(url, minimal)
    
    HybridCrawler->>HybridCrawler: Analyze URL to determine platform
    
    alt URL contains "douyin"
        HybridCrawler->>DouyinCrawler: get_aweme_id(url)
        DouyinCrawler-->>HybridCrawler: aweme_id
        HybridCrawler->>DouyinCrawler: fetch_one_video(aweme_id)
        DouyinCrawler->>PlatformAPI: API Request
        PlatformAPI-->>DouyinCrawler: Raw Response
        DouyinCrawler-->>HybridCrawler: Parsed Data
    else URL contains "tiktok"
        HybridCrawler->>TikTokCrawler: get_aweme_id(url)
        TikTokCrawler-->>HybridCrawler: aweme_id
        HybridCrawler->>TikTokCrawler: fetch_one_video(aweme_id)
        TikTokCrawler->>PlatformAPI: API Request
        PlatformAPI-->>TikTokCrawler: Raw Response
        TikTokCrawler-->>HybridCrawler: Parsed Data
    end
    
    alt minimal=true
        HybridCrawler->>HybridCrawler: Process and minimize data
    end
    
    HybridCrawler-->>HybridAPI: Standardized Response
    HybridAPI-->>Client: JSON Response
```

Sources: [crawlers/hybrid/hybrid_crawler.py:47-203]()

## Implementation Details

### HybridCrawler Class

The core of the Hybrid API is the `HybridCrawler` class, which initializes and manages platform-specific crawlers:

```mermaid
classDiagram
    class HybridCrawler {
        +DouyinWebCrawler douyinWebCrawler
        +TikTokWebCrawler tikTokWebCrawler
        +TikTokAPPCrawler tikTokAPPCrawler
        +hybrid_parsing_single_video(url, minimal) async
    }
    
    HybridCrawler --> DouyinWebCrawler: uses
    HybridCrawler --> TikTokWebCrawler: uses
    HybridCrawler --> TikTokAPPCrawler: uses
    
    class DouyinWebCrawler {
        +get_aweme_id(url) async
        +fetch_one_video(aweme_id) async
    }
    
    class TikTokWebCrawler {
        +get_aweme_id(url) async
        +fetch_one_video(aweme_id) async
    }
    
    class TikTokAPPCrawler {
        +fetch_one_video(aweme_id) async
    }
```

Sources: [crawlers/hybrid/hybrid_crawler.py:41-46]()

### URL Processing Logic

The `hybrid_parsing_single_video` method is the main function that performs:

1. URL analysis to determine the platform (Douyin or TikTok)
2. Extraction of the video ID (aweme_id) from the URL
3. Data retrieval through the appropriate platform-specific crawler
4. Optional data minimization and standardization

The method processes different content types (videos and images) and handles platform-specific data structures to produce a consistent output format.

Sources: [crawlers/hybrid/hybrid_crawler.py:47-203]()

## Response Data Structure

### Full Response

When `minimal=false` (default), the API returns the complete platform response, which varies between platforms but contains comprehensive information about the video, author, statistics, etc.

### Minimal Response

When `minimal=true`, the API returns a standardized structure with the following key elements:

| Field | Type | Description |
|-------|------|-------------|
| `type` | string | Content type ("video" or "image") |
| `platform` | string | Source platform ("douyin" or "tiktok") |
| `aweme_id` | string | Unique ID of the content |
| `desc` | string | Description/caption of the content |
| `create_time` | integer | Creation timestamp |
| `author` | object | Creator information |
| `music` | object | Background music information |
| `statistics` | object | Engagement statistics (likes, comments, shares) |
| `cover_data` | object | Thumbnail images for the content |
| `hashtags` | array | Hashtags used in the content |
| `video_data` or `image_data` | object | Platform-specific media URLs (with and without watermark) |

Sources: [crawlers/hybrid/hybrid_crawler.py:106-121](), [crawlers/hybrid/hybrid_crawler.py:135-143](), [crawlers/hybrid/hybrid_crawler.py:155-160](), [crawlers/hybrid/hybrid_crawler.py:175-183](), [crawlers/hybrid/hybrid_crawler.py:195-200]()

## Platform-Specific Processing

### Douyin Processing

For Douyin content, the system:
1. Identifies the content type (video or image album)
2. For videos:
   - Extracts both watermarked and non-watermarked video URLs
   - Provides high-quality and standard-quality options
3. For image albums:
   - Extracts lists of images with and without watermarks

Sources: [crawlers/hybrid/hybrid_crawler.py:128-160]()

### TikTok Processing

For TikTok content, the system:
1. Identifies the content type (video or image album)
2. For videos:
   - Extracts both watermarked and non-watermarked video URLs
   - Provides high-quality and standard-quality options
3. For image albums:
   - Extracts lists of images with and without watermarks

Sources: [crawlers/hybrid/hybrid_crawler.py:162-200]()

## Usage Examples

### Basic Video Data Retrieval

```
GET /api/hybrid/video_data?url=https://www.tiktok.com/@username/video/1234567890
```

### Minimal Data Retrieval

```
GET /api/hybrid/video_data?url=https://v.douyin.com/abc123/&minimal=true
```

### Supported URL Formats

The Hybrid API supports various URL formats from both Douyin and TikTok platforms:

- Douyin share codes: `7.43 pda:/ 标题 https://v.douyin.com/L5pbfdP/ 复制此链接，打开Dou音搜索，直接观看视频！`
- Douyin short URLs: `https://v.douyin.com/L4FJNR3/`
- Douyin web URLs: `https://www.douyin.com/video/6914948781100338440`
- TikTok short URLs: `https://www.tiktok.com/t/ZTR9nDNWq/`
- TikTok web URLs: `https://www.tiktok.com/@evil0ctal/video/7156033831819037994`

Sources: [README.en.md:246-291]()

## Error Handling

The API returns standard HTTP error codes with detailed error messages:

- 400 Bad Request: When the URL is invalid or cannot be parsed
- 404 Not Found: When the content is not found or has been removed
- 500 Internal Server Error: For server-side errors

Errors are returned as JSON objects containing:
- Error code
- Router path
- Request parameters

Sources: [app/api/endpoints/tiktok_app.py:42-48]()

---

# Page: Douyin Web API

# Douyin Web API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/douyin_web.py](app/api/endpoints/douyin_web.py)
- [app/api/router.py](app/api/router.py)
- [app/web/views/Document.py](app/web/views/Document.py)
- [crawlers/douyin/web/web_crawler.py](crawlers/douyin/web/web_crawler.py)

</details>



This page documents the Douyin Web API component of the Douyin_TikTok_Download_API system, which provides endpoints for interacting with Douyin's web platform. This API enables developers to fetch video data, user information, live streams, comments, and more from Douyin's web interface without having to implement the complex authentication and request handling required by Douyin directly.

For TikTok-specific functionality, see [TikTok Web API](#3.3) and [TikTok App API](#3.4).

## System Context

This diagram shows where the Douyin Web API fits within the overall system architecture:

```mermaid
graph LR
    Client["Client"] --> Router["API Router (/api)"]
    Router --> DouyinWebRouter["Douyin Web Router (/douyin/web)"]
    DouyinWebRouter --> DouyinWebCrawler["DouyinWebCrawler"]
    DouyinWebCrawler --> DouyinAPI["Douyin Web Platform API"]
```

Sources: [app/api/router.py:17-17](), [app/api/endpoints/douyin_web.py:9-11](), [crawlers/douyin/web/web_crawler.py:70-70]()

## Endpoint Categories

The Douyin Web API provides six categories of endpoints:

```mermaid
graph TD
    API["Douyin Web API"] --> Video["Video Data Endpoints"]
    API --> User["User Data Endpoints"]
    API --> Live["Live Streaming Endpoints"]
    API --> Comment["Comment Endpoints"]
    API --> Security["Security Token Endpoints"]
    API --> URL["URL Parsing Endpoints"]
    
    Video --> V1["fetch_one_video"]
    Video --> V2["fetch_user_post_videos"]
    Video --> V3["fetch_user_like_videos"]
    Video --> V4["fetch_user_collection_videos"]
    Video --> V5["fetch_user_mix_videos"]
    
    User --> U1["handler_user_profile"]
    
    Live --> L1["fetch_user_live_videos"]
    Live --> L2["fetch_user_live_videos_by_room_id"]
    Live --> L3["fetch_live_gift_ranking"]
    
    Comment --> C1["fetch_video_comments"]
    Comment --> C2["fetch_video_comment_replies"]
    
    Security --> S1["generate_real_msToken"]
    Security --> S2["generate_ttwid"]
    Security --> S3["generate_verify_fp"]
    Security --> S4["generate_s_v_web_id"]
    Security --> S5["generate_x_bogus"]
    Security --> S6["generate_a_bogus"]
    
    URL --> P1["get_sec_user_id"]
    URL --> P2["get_all_sec_user_id"]
    URL --> P3["get_aweme_id"]
    URL --> P4["get_all_aweme_id"]
    URL --> P5["get_webcast_id"]
    URL --> P6["get_all_webcast_id"]
```

Sources: [app/api/endpoints/douyin_web.py:13-1070]()

## Video Data Endpoints

These endpoints allow you to retrieve video content and collections from Douyin.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/fetch_one_video` | GET | Retrieves data for a single video | `aweme_id` |
| `/fetch_user_post_videos` | GET | Gets videos posted by a user | `sec_user_id`, `max_cursor`, `count` |
| `/fetch_user_like_videos` | GET | Gets videos liked by a user | `sec_user_id`, `max_cursor`, `counts` |
| `/fetch_user_collection_videos` | GET | Gets videos collected by a user | `cookie`, `max_cursor`, `counts` |
| `/fetch_user_mix_videos` | GET | Gets videos from a user's mix/collection | `mix_id`, `max_cursor`, `counts` |

Sources: [app/api/endpoints/douyin_web.py:14-242](), [crawlers/douyin/web/web_crawler.py:89-174]()

### Example: Fetching a Single Video

Request:
```
GET /api/douyin/web/fetch_one_video?aweme_id=7372484719365098803
```

Response:
```json
{
  "code": 200,
  "router": "/api/douyin/web/fetch_one_video",
  "data": {
    "aweme_detail": {
      "aweme_id": "7372484719365098803",
      "desc": "Video description",
      "create_time": 1234567890,
      "author": {
        "uid": "12345678",
        "nickname": "User Name",
        "signature": "User Bio"
      },
      "video": {
        "play_addr": {
          "url_list": ["https://video-url.com"]
        }
      }
    }
  }
}
```

## User Data Endpoints

This endpoint allows you to retrieve information about Douyin users.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/handler_user_profile` | GET | Gets profile information for a user | `sec_user_id` |

Sources: [app/api/endpoints/douyin_web.py:427-465](), [crawlers/douyin/web/web_crawler.py:213-222]()

## Live Streaming Endpoints

These endpoints allow you to access live streaming content and related data.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/fetch_user_live_videos` | GET | Gets live stream data for a user | `webcast_id` |
| `/fetch_user_live_videos_by_room_id` | GET | Gets live stream data by room ID | `room_id` |
| `/fetch_live_gift_ranking` | GET | Gets gift-giving user rankings in a live room | `room_id`, `rank_type` |
| `/fetch_live_room_product_result` | GET | Gets product information in a live room | `cookie`, `room_id`, `author_id`, `limit` |

Sources: [app/api/endpoints/douyin_web.py:246-423](), [crawlers/douyin/web/web_crawler.py:177-210]()

## Comment Endpoints

These endpoints allow you to retrieve comments and replies on videos.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/fetch_video_comments` | GET | Gets comments on a video | `aweme_id`, `cursor`, `count` |
| `/fetch_video_comment_replies` | GET | Gets replies to comments on a video | `item_id`, `comment_id`, `cursor`, `count` |

Sources: [app/api/endpoints/douyin_web.py:469-566](), [crawlers/douyin/web/web_crawler.py:225-246]()

## Security Token Endpoints

These endpoints generate various security tokens required for Douyin API authentication.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/generate_real_msToken` | GET | Generates an msToken | None |
| `/generate_ttwid` | GET | Generates a ttwid token | None |
| `/generate_verify_fp` | GET | Generates a verify_fp token | None |
| `/generate_s_v_web_id` | GET | Generates an s_v_web_id token | None |
| `/generate_x_bogus` | GET | Generates an X-Bogus parameter for a URL | `url`, `user_agent` |
| `/generate_a_bogus` | GET | Generates an A-Bogus parameter for a URL | `url`, `user_agent` |

Sources: [app/api/endpoints/douyin_web.py:570-776](), [crawlers/douyin/web/web_crawler.py:263-313]()

## URL Parsing Endpoints

These endpoints help extract various IDs from Douyin URLs.

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/get_sec_user_id` | GET | Extracts a user ID from a URL | `url` |
| `/get_all_sec_user_id` | POST | Extracts multiple user IDs from URLs | List of `url` in body |
| `/get_aweme_id` | GET | Extracts a video ID from a URL | `url` |
| `/get_all_aweme_id` | POST | Extracts multiple video IDs from URLs | List of `url` in body |
| `/get_webcast_id` | GET | Extracts a webcast ID from a URL | `url` |
| `/get_all_webcast_id` | POST | Extracts multiple webcast IDs from URLs | List of `url` in body |

Sources: [app/api/endpoints/douyin_web.py:780-1070](), [crawlers/douyin/web/web_crawler.py:317-349]()

## Request Flow

This diagram illustrates how a request flows through the system:

```mermaid
sequenceDiagram
    participant Client
    participant APIEndpoint as "API Endpoint (douyin_web.py)"
    participant DouyinWebCrawler as "DouyinWebCrawler"
    participant BogusManager as "BogusManager"
    participant DouyinAPI as "Douyin Web Platform API"
    
    Client->>APIEndpoint: Request (e.g., /api/douyin/web/fetch_one_video?aweme_id=123)
    APIEndpoint->>DouyinWebCrawler: fetch_one_video(aweme_id=123)
    DouyinWebCrawler->>DouyinWebCrawler: get_douyin_headers()
    DouyinWebCrawler->>BogusManager: ab_model_2_endpoint(params, user_agent)
    BogusManager->>DouyinWebCrawler: Return a_bogus parameter
    DouyinWebCrawler->>DouyinAPI: Request with a_bogus parameter
    DouyinAPI->>DouyinWebCrawler: JSON response
    DouyinWebCrawler->>APIEndpoint: Processed response
    APIEndpoint->>Client: JSON response
```

Sources: [app/api/endpoints/douyin_web.py:38-41](), [crawlers/douyin/web/web_crawler.py:89-110]()

## Authentication and Security

Authentication with Douyin's web API requires multiple security parameters:

```mermaid
graph TD
    Auth["Authentication & Security"] --> Tokens["Token Management"]
    Auth --> Parameters["Request Parameters"]
    Auth --> Cookies["Cookie Management"]
    
    Tokens --> T1["msToken (TokenManager)"]
    Tokens --> T2["ttwid (TokenManager)"]
    Tokens --> T3["verify_fp (VerifyFpManager)"]
    Tokens --> T4["s_v_web_id (VerifyFpManager)"]
    
    Parameters --> P1["X-Bogus (BogusManager)"]
    Parameters --> P2["A-Bogus (BogusManager)"]
    
    Cookies --> C1["Douyin Web Cookies (config.yaml)"]
```

Sources: [crawlers/douyin/web/web_crawler.py:73-84](), [crawlers/douyin/web/web_crawler.py:263-313]()

### Security Tokens

The following security tokens are required for Douyin API authentication:

| Token | Purpose | Generation Method |
|-------|---------|-------------------|
| `msToken` | Session token | `TokenManager.gen_real_msToken()` |
| `ttwid` | Cookie-based token | `TokenManager.gen_ttwid()` |
| `verify_fp` | Browser fingerprint | `VerifyFpManager.gen_verify_fp()` |
| `s_v_web_id` | Web session ID | `VerifyFpManager.gen_s_v_web_id()` |
| `X-Bogus` | Request parameter signature | `BogusManager.xb_model_2_endpoint()` |
| `A-Bogus` | Request parameter signature (newer) | `BogusManager.ab_model_2_endpoint()` |

Note: As of June 2024, the X-Bogus encryption has been deprecated and replaced with A-Bogus encryption.

Sources: [crawlers/douyin/web/web_crawler.py:98-107](), [crawlers/douyin/web/web_crawler.py:263-313]()

### Cookie Management

Douyin Web API requires cookies for authentication. These are configured in `config.yaml`:

```yaml
# Example of required cookies configuration
TokenManager:
  douyin:
    headers:
      Accept-Language: "zh-CN,zh;q=0.9"
      User-Agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ..."
      Referer: "https://www.douyin.com/"
      Cookie: "ttwid=xxx; s_v_web_id=xxx; ..."
```

Sources: [crawlers/douyin/web/web_crawler.py:65-67](), [crawlers/douyin/web/web_crawler.py:73-84]()

## Implementation Details

### DouyinWebCrawler

The `DouyinWebCrawler` class is the core component that communicates with Douyin's web APIs:

```mermaid
classDiagram
    class DouyinWebCrawler {
        +get_douyin_headers()
        +fetch_one_video(aweme_id)
        +fetch_user_post_videos(sec_user_id, max_cursor, count)
        +fetch_user_like_videos(sec_user_id, max_cursor, count)
        +fetch_user_collection_videos(cookie, cursor, count)
        +fetch_user_mix_videos(mix_id, cursor, count)
        +fetch_user_live_videos(webcast_id)
        +fetch_user_live_videos_by_room_id(room_id)
        +fetch_live_gift_ranking(room_id, rank_type)
        +handler_user_profile(sec_user_id)
        +fetch_video_comments(aweme_id, cursor, count)
        +fetch_video_comments_reply(item_id, comment_id, cursor, count)
        +gen_real_msToken()
        +gen_ttwid()
        +gen_verify_fp()
        +gen_s_v_web_id()
        +get_x_bogus(url, user_agent)
        +get_a_bogus(url, user_agent)
    }
```

Sources: [crawlers/douyin/web/web_crawler.py:70-514]()

### Utility Classes

The crawler relies on several utility classes:

- `BaseCrawler`: Handles HTTP requests
- `BogusManager`: Generates X-Bogus and A-Bogus parameters for request signing
- `TokenManager`: Generates security tokens (msToken, ttwid)
- `VerifyFpManager`: Generates verification tokens (verify_fp, s_v_web_id)
- `SecUserIdFetcher`: Extracts user IDs from URLs
- `AwemeIdFetcher`: Extracts video IDs from URLs
- `WebCastIdFetcher`: Extracts webcast IDs from URLs

Sources: [crawlers/douyin/web/web_crawler.py:43-60]()

## URL Support

The API supports various Douyin URL formats:

| URL Type | Example | Handling |
|----------|---------|----------|
| Standard video URL | `https://www.douyin.com/video/7298145681699622182` | Extracted using AwemeIdFetcher |
| Short video URL | `https://v.douyin.com/iRNBho6u/` | Followed and then extracted |
| User profile URL | `https://www.douyin.com/user/MS4wLjABAAAA...` | Extracted using SecUserIdFetcher |
| Live stream URL | `https://live.douyin.com/775841227732` | Extracted using WebCastIdFetcher |
| Share text with URL | `7.43 pda:/ 让你在几秒钟之内记住我 https://v.douyin.com/L5pbfdP/ 复制此链接...` | URL is extracted and processed |

Sources: [crawlers/douyin/web/web_crawler.py:317-349](), [README.en.md:242-292]()

## Additional Notes

1. **Cookie Requirements**: Due to Douyin's risk control mechanisms, you need to provide valid cookies in the `config.yaml` file for most endpoints to work properly.

2. **A-Bogus vs X-Bogus**: As of June 2024, Douyin has transitioned from X-Bogus to A-Bogus parameter encryption for API requests.

3. **Rate Limiting**: Be aware that excessive requests to Douyin's API may trigger rate limiting or IP blocking.

4. **Error Handling**: All endpoints follow a standard error response format:
   ```json
   {
     "code": 400,
     "router": "/api/douyin/web/endpoint",
     "params": {"parameter": "value"},
     "message": "Error message"
   }
   ```

Sources: [app/api/endpoints/douyin_web.py:42-48](), [crawlers/douyin/web/web_crawler.py:98-107]()

---

# Page: TikTok Web API

# TikTok Web API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.en.md](README.en.md)
- [app/api/endpoints/hybrid_parsing.py](app/api/endpoints/hybrid_parsing.py)
- [app/api/endpoints/ios_shortcut.py](app/api/endpoints/ios_shortcut.py)
- [app/api/endpoints/tiktok_web.py](app/api/endpoints/tiktok_web.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/tiktok/web/config.yaml](crawlers/tiktok/web/config.yaml)
- [crawlers/tiktok/web/models.py](crawlers/tiktok/web/models.py)
- [crawlers/tiktok/web/utils.py](crawlers/tiktok/web/utils.py)
- [crawlers/tiktok/web/web_crawler.py](crawlers/tiktok/web/web_crawler.py)

</details>



## Purpose and Scope

The TikTok Web API component provides programmatic access to TikTok's web platform through a set of RESTful endpoints. It allows users to retrieve video data, user profiles, posts, likes, comments, and other TikTok content without directly interacting with the TikTok web interface. This documentation covers the endpoints, data models, authentication mechanisms, and usage patterns for this specific API module.

For information about other API components in this system, see:
- [Douyin Web API](#3.2)
- [TikTok App API](#3.4)
- [Hybrid API](#3.1)

## Architecture Overview

The TikTok Web API is implemented through several interconnected components that handle authentication, request processing, data extraction, and response formatting.

```mermaid
graph TD
    Client["Client Application"] -->|"HTTP Requests"| API["FastAPI Endpoints"]
    API -->|"Method Calls"| Crawler["TikTokWebCrawler"]
    Crawler -->|"Creates"| BaseCrawler["BaseCrawler"]
    Crawler -->|"Uses"| Models["Request Models"]
    Crawler -->|"Uses"| Utils["Utility Classes"]
    Utils -->|"Includes"| TokenManager["TokenManager"]
    Utils -->|"Includes"| BogusManager["BogusManager"]
    Utils -->|"Includes"| SecUserIdFetcher["SecUserIdFetcher"]
    Utils -->|"Includes"| AwemeIdFetcher["AwemeIdFetcher"]
    BaseCrawler -->|"HTTP Requests"| TikTokAPI["TikTok Web API"]
    Config["Configuration"] -->|"Configures"| Crawler
    Config -->|"Configures"| TokenManager
```

Sources:
- [crawlers/tiktok/web/web_crawler.py]()
- [app/api/endpoints/tiktok_web.py]()
- [crawlers/tiktok/web/models.py]()
- [crawlers/tiktok/web/utils.py]()
- [crawlers/tiktok/web/config.yaml]()

## Core Components

### TikTokWebCrawler

The `TikTokWebCrawler` class serves as the primary interface for communicating with TikTok's web API. It provides methods for retrieving various types of data from TikTok.

```python
class TikTokWebCrawler:
    def __init__(self):
        self.proxy_pool = None
    
    async def get_tiktok_headers(self):
        # Retrieves headers for TikTok API requests
        
    # Data retrieval methods
    async def fetch_one_video(self, itemId: str):
        # Fetches data for a single video
        
    async def fetch_user_profile(self, secUid: str, uniqueId: str):
        # Retrieves user profile information
    
    # Additional methods for posts, likes, comments, etc.
```

Sources:
- [crawlers/tiktok/web/web_crawler.py:78-479]()

### Data Models

The API uses Pydantic models to structure requests to TikTok's web API. Each model contains the parameters required for specific requests.

| Model | Purpose | Key Parameters |
|-------|---------|----------------|
| `BaseRequestModel` | Base model with common parameters | WebIdLastTime, aid, app_language, etc. |
| `UserProfile` | User profile requests | secUid, uniqueId |
| `UserPost` | User posts requests | secUid, cursor, count, coverFormat |
| `UserLike` | User likes requests | secUid, cursor, count, coverFormat |
| `PostDetail` | Video detail requests | itemId |
| `PostComment` | Video comments requests | aweme_id, cursor, count |

Sources:
- [crawlers/tiktok/web/models.py:9-158]()

### Authentication System

The API requires several security parameters to authenticate requests to TikTok:

```mermaid
graph TD
    Auth["TikTok Authentication"] -->|"Requires"| Params["Security Parameters"]
    
    Params -->|"Session Token"| msToken["msToken"]
    Params -->|"Web Identification"| ttwid["ttwid"]
    Params -->|"URL Signature"| XBogus["X-Bogus"]
    Params -->|"User Cookie"| Cookie["TikTok Cookies"]
    
    msToken -->|"Generated by"| TokenManager["TokenManager class"]
    ttwid -->|"Generated by"| TokenManager
    XBogus -->|"Generated by"| BogusManager["BogusManager class"]
    Cookie -->|"Stored in"| Config["config.yaml"]
```

Sources:
- [crawlers/tiktok/web/utils.py:36-202]()
- [crawlers/tiktok/web/config.yaml:1-32]()

## API Endpoints

The TikTok Web API exposes endpoints through a FastAPI router located at `/api/tiktok/web`. 

```mermaid
graph LR
    Router["API Router<br>/api"] -->|"Include"| TikTokWebRouter["TikTok Web Router<br>/tiktok/web"]
    
    subgraph "Content Endpoints"
        TikTokWebRouter -->|"GET"| FetchVideo["/fetch_one_video"]
        TikTokWebRouter -->|"GET"| FetchUserProfile["/fetch_user_profile"]
        TikTokWebRouter -->|"GET"| FetchUserPost["/fetch_user_post"]
        TikTokWebRouter -->|"GET"| FetchUserLike["/fetch_user_like"]
        TikTokWebRouter -->|"GET"| FetchUserCollect["/fetch_user_collect"]
        TikTokWebRouter -->|"GET"| FetchUserPlayList["/fetch_user_play_list"]
        TikTokWebRouter -->|"GET"| FetchUserMix["/fetch_user_mix"]
        TikTokWebRouter -->|"GET"| FetchPostComment["/fetch_post_comment"]
        TikTokWebRouter -->|"GET"| FetchPostCommentReply["/fetch_post_comment_reply"]
        TikTokWebRouter -->|"GET"| FetchUserFans["/fetch_user_fans"]
        TikTokWebRouter -->|"GET"| FetchUserFollow["/fetch_user_follow"]
    end
    
    subgraph "Utility Endpoints"
        TikTokWebRouter -->|"GET"| GenerateMsToken["/generate_real_msToken"]
        TikTokWebRouter -->|"GET"| GenerateTtwid["/generate_ttwid"]
        TikTokWebRouter -->|"GET"| GenerateXBogus["/generate_xbogus"]
        TikTokWebRouter -->|"GET"| GetSecUserId["/get_sec_user_id"]
        TikTokWebRouter -->|"GET"| GetAwemeId["/get_aweme_id"]
    end
```

Sources:
- [app/api/endpoints/tiktok_web.py:13-576]()
- [app/api/router.py:13]()

### Content Endpoints

#### Video Data Endpoints

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/fetch_one_video` | GET | Retrieves data for a single video | itemId (required) |
| `/fetch_post_comment` | GET | Gets comments on a video | aweme_id (required), cursor, count |
| `/fetch_post_comment_reply` | GET | Retrieves replies to comments | item_id (required), comment_id (required), cursor, count |

#### User Data Endpoints

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/fetch_user_profile` | GET | Gets user profile information | uniqueId and/or secUid (at least one required) |
| `/fetch_user_post` | GET | Retrieves a user's posts | secUid (required), cursor, count |
| `/fetch_user_like` | GET | Gets videos a user has liked | secUid (required), cursor, count |
| `/fetch_user_collect` | GET | Retrieves a user's collections | cookie (required), secUid (required), cursor, count |
| `/fetch_user_play_list` | GET | Gets a user's playlists | secUid (required), cursor, count |
| `/fetch_user_mix` | GET | Retrieves a user's mix lists | mixId (required), cursor, count |
| `/fetch_user_fans` | GET | Gets a user's followers | secUid (required), count, maxCursor, minCursor |
| `/fetch_user_follow` | GET | Retrieves accounts a user follows | secUid (required), count, maxCursor, minCursor |

### Utility Endpoints

| Endpoint | Method | Description | Key Parameters |
|----------|--------|-------------|----------------|
| `/generate_real_msToken` | GET | Generates a real msToken | None |
| `/generate_ttwid` | GET | Generates a ttwid | cookie (required) |
| `/generate_xbogus` | GET | Generates X-Bogus parameter | url (required), user_agent (required) |
| `/get_sec_user_id` | GET | Extracts secUid from a URL | url (required) |
| `/get_aweme_id` | GET | Extracts aweme_id from a URL | url (required) |

Sources:
- [app/api/endpoints/tiktok_web.py:13-576]()

## API Request Flow

The following sequence diagram illustrates the data flow when fetching a TikTok video:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant API as "FastAPI Endpoint"
    participant Crawler as "TikTokWebCrawler"
    participant Models as "Request Models"
    participant BogusManager as "BogusManager"
    participant TikTokAPI as "TikTok Web API"

    Client->>API: GET /api/tiktok/web/fetch_one_video?itemId=123
    API->>Crawler: fetch_one_video(itemId)
    Crawler->>Crawler: get_tiktok_headers()
    Crawler->>Models: Create PostDetail model
    Crawler->>BogusManager: model_2_endpoint(TikTokAPIEndpoints.POST_DETAIL, params)
    BogusManager->>BogusManager: Generate X-Bogus parameter
    BogusManager-->>Crawler: Return formatted endpoint URL
    Crawler->>TikTokAPI: HTTP GET Request
    TikTokAPI-->>Crawler: JSON Response
    Crawler-->>API: Return video data
    API-->>Client: Return JSON response
```

Sources:
- [crawlers/tiktok/web/web_crawler.py:99-113]()
- [app/api/endpoints/tiktok_web.py:13-50]()

## Configuration

The TikTok Web API configuration is stored in `config.yaml`, which includes:

```yaml
TokenManager:
  tiktok:
    headers:
      User-Agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36"
      Referer: "https://www.tiktok.com/"
      Cookie: "tt_csrf_token=bwnaRGd9-B-0ce8ntqw9jtGzAdvzTRKNpBl0; ..."
    proxies:
      http: null
      https: null
    msToken:
      # Configuration for msToken generation
    ttwid:
      # Configuration for ttwid generation
    odin_tt:
      # Configuration for odin_tt generation
```

Important notes:
1. The Cookie parameter must be kept up-to-date to avoid authentication issues
2. Proxy configuration may be required for accessing TikTok from certain regions
3. Security token configurations should not be modified manually

Sources:
- [crawlers/tiktok/web/config.yaml:1-32]()

## Usage Examples

### Fetching a TikTok Video

```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.get(
        "http://localhost/api/tiktok/web/fetch_one_video",
        params={"itemId": "7339393672959757570"}
    )
    video_data = response.json()
    print(video_data)
```

### Getting a User Profile

```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.get(
        "http://localhost/api/tiktok/web/fetch_user_profile",
        params={
            "uniqueId": "tiktok"
        }
    )
    user_data = response.json()
    print(user_data)
```

### Retrieving User Posts

```python
import httpx

async with httpx.AsyncClient() as client:
    response = await client.get(
        "http://localhost/api/tiktok/web/fetch_user_post",
        params={
            "secUid": "MS4wLjABAAAAv7iSuuXDJGDvJkmH_vz1qkDZYo1apxgzaxdBSeIuPiM",
            "cursor": 0,
            "count": 35
        }
    )
    posts_data = response.json()
    print(posts_data)
```

## Error Handling

The API uses standard HTTP status codes to indicate success or failure:

| Status Code | Description |
|-------------|-------------|
| 200 | Request successful |
| 400 | Bad request (invalid parameters) |
| 403 | Authentication failed (invalid or expired tokens) |
| 404 | Resource not found |
| 500 | Server error |

Error responses follow this structure:

```json
{
  "code": 400,
  "router": "/api/tiktok/web/fetch_one_video",
  "params": {
    "itemId": "invalid-id"
  },
  "error": "Error message details"
}
```

## Security Considerations

1. **Authentication**: Keep the Cookie value in `config.yaml` updated to maintain access
2. **Rate Limiting**: Be aware that excessive requests may be rate-limited by TikTok
3. **Regional Restrictions**: Access to TikTok may be restricted in certain regions, requiring proper proxy configuration
4. **API Changes**: TikTok may change their API without notice, which could temporarily break functionality

Sources:
- [crawlers/tiktok/web/config.yaml:1-32]()
- [crawlers/tiktok/web/utils.py:36-202]()

---

# Page: TikTok App API

# TikTok App API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/tiktok_app.py](app/api/endpoints/tiktok_app.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/hybrid/hybrid_crawler.py](crawlers/hybrid/hybrid_crawler.py)
- [crawlers/tiktok/app/app_crawler.py](crawlers/tiktok/app/app_crawler.py)

</details>



The TikTok App API provides access to TikTok's native app data through a dedicated crawler that interfaces with TikTok's mobile API endpoints. This component handles the retrieval and processing of video data using the TikTok app data format, which differs from the web API format.

For information about the TikTok web version API, see [TikTok Web API](#3.3).

## 1. Overview

The TikTok App API acts as a crucial component within the Douyin_TikTok_Download_API system, providing the ability to extract detailed video information from TikTok using the mobile app API endpoints. As of September 2024, the system has transitioned to primarily using the TikTok App API for TikTok data retrieval in the Hybrid Crawler, replacing the previously used TikTok Web API for improved reliability and data completeness.

```mermaid
graph TD
    Client[Client Request] --> API["FastAPI Router (/api/tiktok/app)"]
    API --> Crawler["TikTokAPPCrawler"]
    Crawler --> TikTokAPI["TikTok Mobile API"]
    TikTokAPI --> Crawler
    Crawler --> API
    API --> Client

    HybridSystem["Hybrid Crawler System"] --> Crawler
```

Sources: [app/api/router.py:13-14](), [app/api/endpoints/tiktok_app.py:1-15](), [crawlers/tiktok/app/app_crawler.py:65-100]()

## 2. Architecture

The TikTok App API consists of two main components:

1. **TikTok App FastAPI Router**: Exposes the crawler functionality as REST API endpoints
2. **TikTokAPPCrawler**: Core class that handles the actual data retrieval from TikTok's mobile API

```mermaid
classDiagram
    class TikTokAppRouter {
        +fetch_one_video(aweme_id)
    }
    
    class TikTokAPPCrawler {
        +get_tiktok_headers()
        +fetch_one_video(aweme_id)
    }
    
    class BaseCrawler {
        +fetch_get_json(url)
    }
    
    class TikTokAPIEndpoints {
        +HOME_FEED
    }
    
    class HybridCrawler {
        +TikTokAPPCrawler
        +hybrid_parsing_single_video(url, minimal)
    }
    
    TikTokAppRouter --> TikTokAPPCrawler : uses
    TikTokAPPCrawler --> BaseCrawler : extends
    TikTokAPPCrawler --> TikTokAPIEndpoints : references
    HybridCrawler --> TikTokAPPCrawler : contains
```

Sources: [app/api/endpoints/tiktok_app.py:1-15](), [crawlers/tiktok/app/app_crawler.py:65-100](), [crawlers/hybrid/hybrid_crawler.py:37-101]()

### 2.1 Integration with Hybrid Crawler

The TikTok App API is integrated directly into the Hybrid Crawler system, which serves as a central dispatcher for processing video URLs from different platforms. When a TikTok URL is detected, the Hybrid Crawler uses the TikTokAPPCrawler to fetch video data.

```mermaid
sequenceDiagram
    participant Client
    participant HybridCrawler
    participant TikTokAPPCrawler
    participant TikTokAPI as "TikTok Mobile API"
    
    Client->>HybridCrawler: hybrid_parsing_single_video(url)
    HybridCrawler->>HybridCrawler: Identify platform (TikTok)
    HybridCrawler->>TikTokAPPCrawler: fetch_one_video(aweme_id)
    TikTokAPPCrawler->>TikTokAPPCrawler: get_tiktok_headers()
    TikTokAPPCrawler->>TikTokAPI: HTTP GET request
    TikTokAPI-->>TikTokAPPCrawler: Video data response
    TikTokAPPCrawler-->>HybridCrawler: Processed video data
    HybridCrawler->>HybridCrawler: Format into standardized response
    HybridCrawler-->>Client: Return standardized data
```

Sources: [crawlers/hybrid/hybrid_crawler.py:46-69](), [crawlers/tiktok/app/app_crawler.py:84-100]()

## 3. Configuration

The TikTok App API requires configuration for proper operation, particularly for authentication headers and proxies needed to interact with TikTok's servers. These configurations are stored in a YAML file.

### 3.1 Configuration File

The configuration file is located at `crawlers/tiktok/app/config.yaml`. Here's a description of the main configuration parameters:

| Configuration Key | Description |
|-------------------|-------------|
| TokenManager.tiktok.headers.User-Agent | User agent string for TikTok API requests |
| TokenManager.tiktok.headers.Referer | Referer header for TikTok API requests |
| TokenManager.tiktok.headers.Cookie | Cookie string for TikTok authentication |
| TokenManager.tiktok.proxies.http | HTTP proxy URL (if needed) |
| TokenManager.tiktok.proxies.https | HTTPS proxy URL (if needed) |

The `get_tiktok_headers()` method in the `TikTokAPPCrawler` loads these configurations and prepares them for use in API requests.

Sources: [crawlers/tiktok/app/app_crawler.py:58-80]()

## 4. API Endpoints

The TikTok App API currently provides the following endpoint:

### 4.1 Fetch One Video

Retrieves detailed information for a single TikTok video by its ID.

**Endpoint:** `/api/tiktok/app/fetch_one_video`

**HTTP Method:** GET

**Parameters:**

| Parameter | Type | Required | Description | Example |
|-----------|------|----------|-------------|---------|
| aweme_id | string | Yes | The TikTok video ID | 7350810998023949599 |

**Response Format:**

The endpoint returns a JSON object with the following structure:

```
{
  "code": 200,
  "router": "/api/tiktok/app/fetch_one_video",
  "data": {
    "aweme_id": "7350810998023949599",
    "desc": "Video description",
    "create_time": 1621234567,
    "author": { ... },
    "music": { ... },
    "statistics": { ... },
    "video": {
      "play_addr": { ... },
      "cover": { ... },
      "origin_cover": { ... },
      "dynamic_cover": { ... },
      "bit_rate": [ ... ]
    },
    // Other TikTok video metadata
  }
}
```

For error responses, the API returns:

```
{
  "code": 400,
  "router": "/api/tiktok/app/fetch_one_video",
  "params": {
    "aweme_id": "invalid_id"
  },
  "message": "Error message"
}
```

Sources: [app/api/endpoints/tiktok_app.py:10-48]()

## 5. Implementation Details

### 5.1 TikTokAPPCrawler

The core functionality is implemented in the `TikTokAPPCrawler` class, which handles the following:

1. **Authentication**: The crawler manages TikTok authentication headers and cookies
2. **Retry Logic**: Uses the `tenacity` library to implement retry mechanisms for handling transient failures
3. **Data Retrieval**: Fetches video data from TikTok's mobile API endpoints
4. **Data Processing**: Processes the raw API response into a usable format

The most important method is `fetch_one_video`, which performs the actual data retrieval:

```mermaid
flowchart TD
    A["fetch_one_video(aweme_id)"] --> B["get_tiktok_headers()"]
    B --> C["Create query parameters"]
    C --> D["Construct API URL"]
    D --> E["Create BaseCrawler instance"]
    E --> F["Send HTTP request"]
    F --> G["Process response"]
    G --> H["Validate aweme_id"]
    H --> I["Return processed data"]
```

Sources: [crawlers/tiktok/app/app_crawler.py:84-100]()

### 5.2 Integration with Hybrid Crawler

The TikTok App API was integrated into the Hybrid Crawler system in September 2024, replacing the previous TikTok Web API for fetching TikTok video data. The Hybrid Crawler now processes video URLs and dispatches TikTok URLs to the TikTok App Crawler:

```python
# Switch to TikTokAPPCrawler instead of TikTokWebCrawler
# data = await self.TikTokWebCrawler.fetch_one_video(aweme_id)
# data = data.get("itemInfo").get("itemStruct")

data = await self.TikTokAPPCrawler.fetch_one_video(aweme_id)
```

After receiving the data, the Hybrid Crawler processes it into a standardized format, extracting crucial information like:

1. Video URLs (with and without watermark)
2. Cover images
3. User information
4. Statistics
5. Music information

For image posts, it extracts both watermarked and non-watermarked image URLs.

Sources: [crawlers/hybrid/hybrid_crawler.py:61-66](), [crawlers/hybrid/hybrid_crawler.py:162-200]()

## 6. Usage Examples

### 6.1 Using the REST API Endpoint

```bash
curl -X GET "https://api.example.com/api/tiktok/app/fetch_one_video?aweme_id=7350810998023949599"
```

### 6.2 Integrating with the Hybrid Crawler

The TikTok App API is designed to work seamlessly with the Hybrid Crawler, which can handle URLs from multiple platforms including TikTok:

```python
from crawlers.hybrid.hybrid_crawler import HybridCrawler

# Initialize the hybrid crawler
crawler = HybridCrawler()

# Process a TikTok URL
url = "https://www.tiktok.com/@username/video/7350810998023949599"
result = await crawler.hybrid_parsing_single_video(url, minimal=True)

# The result contains processed video data
print(result["video_data"]["nwm_video_url"])  # No watermark video URL
```

Sources: [crawlers/hybrid/hybrid_crawler.py:204-213]()

## 7. Error Handling

The TikTok App API implements robust error handling mechanisms:

1. **Retry Logic**: Uses tenacity to automatically retry failed requests with exponential backoff
2. **Exception Handling**: The FastAPI endpoint captures exceptions and returns appropriate error responses
3. **Validation**: Validates that the returned video ID matches the requested ID

Common errors include:

- Invalid video IDs
- Network connectivity issues
- TikTok API changes or rate limiting
- Authentication failures

Sources: [crawlers/tiktok/app/app_crawler.py:86](), [app/api/endpoints/tiktok_app.py:42-48]()

## 8. Limitations and Considerations

When using the TikTok App API, consider the following:

1. **API Changes**: TikTok's mobile API may change without notice, requiring updates to the crawler
2. **Rate Limiting**: Excessive requests may trigger rate limiting from TikTok
3. **Authentication**: Valid cookies are required for some operations
4. **Proxy Requirements**: Some regions may require proxies to access TikTok's API
5. **Response Format**: The response format differs from the TikTok Web API and requires different parsing logic

Sources: [crawlers/tiktok/app/app_crawler.py:84-100](), [crawlers/hybrid/hybrid_crawler.py:162-200]()

---

# Page: Bilibili Web API

# Bilibili Web API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/bilibili_web.py](app/api/endpoints/bilibili_web.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/bilibili/web/config.yaml](crawlers/bilibili/web/config.yaml)
- [crawlers/bilibili/web/endpoints.py](crawlers/bilibili/web/endpoints.py)
- [crawlers/bilibili/web/models.py](crawlers/bilibili/web/models.py)
- [crawlers/bilibili/web/utils.py](crawlers/bilibili/web/utils.py)
- [crawlers/bilibili/web/web_crawler.py](crawlers/bilibili/web/web_crawler.py)
- [crawlers/bilibili/web/wrid.py](crawlers/bilibili/web/wrid.py)

</details>



The Bilibili Web API module in Douyin_TikTok_Download_API provides a comprehensive interface for retrieving data from Bilibili, one of China's most popular video-sharing platforms. This component integrates Bilibili functionality into the larger API system, allowing users to access video information, user profiles, comments, livestream data, and more without the need to interact directly with Bilibili's official API.

## System Architecture

### Bilibili Web API Architecture

```mermaid
graph TD
    Client["Client"] --> APIRouter["FastAPI Router"]
    APIRouter --> BilibiliEndpoints["Bilibili Web Endpoints"]
    BilibiliEndpoints --> BilibiliWebCrawler["BilibiliWebCrawler"]
    BilibiliWebCrawler --> BaseCrawler["BaseCrawler"]
    BilibiliWebCrawler --> EndpointGenerator["EndpointGenerator"]
    EndpointGenerator --> WridManager["WridManager"]
    WridManager --> WridToken["w_rid Security Token"]
    BaseCrawler --> BilibiliAPI["Bilibili API"]
    
    subgraph RequestFlow["Request Flow"]
        Client -->|"HTTP Request"| APIRouter
        APIRouter -->|"Handler Call"| BilibiliEndpoints
        BilibiliEndpoints -->|"Method Call"| BilibiliWebCrawler
        BilibiliWebCrawler -->|"URL Generation"| EndpointGenerator
        BilibiliWebCrawler -->|"HTTP Request"| BaseCrawler
        BaseCrawler -->|"Authenticated Request"| BilibiliAPI
        BilibiliAPI -->|"JSON Response"| BaseCrawler
        BaseCrawler -->|"Processed Data"| BilibiliWebCrawler
        BilibiliWebCrawler -->|"Result"| BilibiliEndpoints
        BilibiliEndpoints -->|"HTTP Response"| APIRouter
        APIRouter -->|"JSON Result"| Client
    end
```

Sources:
- [app/api/router.py:19-20]()
- [crawlers/bilibili/web/web_crawler.py:56-88]()
- [crawlers/bilibili/web/utils.py:7-74]()

The Bilibili Web API consists of several key components:

1. **FastAPI Router**: Routes incoming API requests to the appropriate handler functions
2. **Bilibili Web Endpoints**: Specific API handlers for the different Bilibili data types
3. **BilibiliWebCrawler**: Core class implementing methods to fetch data from Bilibili
4. **EndpointGenerator**: Utility for creating correct API endpoint URLs with security parameters
5. **WridManager**: Handles the generation of security tokens required by Bilibili
6. **BaseCrawler**: Manages HTTP communications with Bilibili's servers

## API Endpoints

The API provides multiple endpoints for accessing different types of Bilibili data. All endpoints are accessible under the `/api/bilibili/web` path.

### Video Data Endpoints

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/fetch_one_video` | Get detailed information about a video | `bv_id` |
| `/fetch_video_playurl` | Get video stream URL | `bv_id`, `cid` |
| `/fetch_video_comments` | Get comments on a video | `bv_id`, `pn` (page number) |
| `/fetch_comment_reply` | Get replies to a specific comment | `bv_id`, `pn`, `rpid` (reply ID) |
| `/fetch_video_danmaku` | Get real-time danmaku (bullet comments) | `cid` |
| `/fetch_video_parts` | Get information about multi-part videos | `bv_id` |
| `/bv_to_aid` | Convert BV ID to AV ID | `bv_id` |

Sources:
- [app/api/endpoints/bilibili_web.py:12-47]() - fetch_one_video
- [app/api/endpoints/bilibili_web.py:50-88]() - fetch_video_playurl
- [app/api/endpoints/bilibili_web.py:297-336]() - fetch_video_comments
- [app/api/endpoints/bilibili_web.py:340-383]() - fetch_comment_reply
- [app/api/endpoints/bilibili_web.py:431-465]() - fetch_video_danmaku
- [app/api/endpoints/bilibili_web.py:663-697]() - fetch_video_parts
- [app/api/endpoints/bilibili_web.py:625-659]() - bv_to_aid

### User Data Endpoints

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/fetch_user_profile` | Get user profile information | `uid` |
| `/fetch_user_post_videos` | Get videos posted by a user | `uid`, `pn` |
| `/fetch_user_dynamic` | Get user's dynamic feed | `uid`, `offset` |
| `/fetch_collect_folders` | Get user's collection folders | `uid` |
| `/fetch_user_collection_videos` | Get videos in a collection folder | `folder_id`, `pn` |

Sources:
- [app/api/endpoints/bilibili_web.py:219-254]() - fetch_user_profile
- [app/api/endpoints/bilibili_web.py:92-131]() - fetch_user_post_videos
- [app/api/endpoints/bilibili_web.py:387-427]() - fetch_user_dynamic
- [app/api/endpoints/bilibili_web.py:135-170]() - fetch_collect_folders
- [app/api/endpoints/bilibili_web.py:174-215]() - fetch_user_collection_videos

### Live Streaming Endpoints

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/fetch_live_room_detail` | Get details about a live room | `room_id` |
| `/fetch_live_videos` | Get live stream video URLs | `room_id` |
| `/fetch_live_streamers` | Get streamers in a specific category | `area_id`, `pn` |
| `/fetch_all_live_areas` | Get all live streaming categories | None |

Sources:
- [app/api/endpoints/bilibili_web.py:469-504]() - fetch_live_room_detail
- [app/api/endpoints/bilibili_web.py:508-543]() - fetch_live_videos
- [app/api/endpoints/bilibili_web.py:547-586]() - fetch_live_streamers
- [app/api/endpoints/bilibili_web.py:590-621]() - fetch_all_live_areas

### Discovery Endpoints

| Endpoint | Description | Key Parameters |
|----------|-------------|----------------|
| `/fetch_com_popular` | Get trending/popular videos | `pn` |

Sources:
- [app/api/endpoints/bilibili_web.py:258-293]() - fetch_com_popular

## Request Workflow

### API Request Sequence

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant APIEndpoint as "API Endpoint (bilibili_web.py)"
    participant WebCrawler as "BilibiliWebCrawler"
    participant Headers as "get_bilibili_headers()"
    participant EndpointGen as "EndpointGenerator"
    participant WridMgr as "WridManager"
    participant BaseCrawler as "BaseCrawler"
    participant BilibiliAPI as "Bilibili API"
    
    Client->>APIEndpoint: GET /api/bilibili/web/fetch_one_video?bv_id=BV1M1421t7hT
    APIEndpoint->>WebCrawler: fetch_one_video(bv_id)
    WebCrawler->>Headers: get_bilibili_headers()
    Headers->>WebCrawler: Return headers with cookies from config.yaml
    WebCrawler->>BaseCrawler: Create BaseCrawler instance with headers
    alt Endpoint Requires w_rid Token
        WebCrawler->>EndpointGen: Generate secure endpoint URL
        EndpointGen->>WridMgr: Generate w_rid security token
        WridMgr->>EndpointGen: Return token
        EndpointGen->>WebCrawler: Return complete secured URL
    end
    WebCrawler->>BaseCrawler: fetch_get_json(endpoint)
    BaseCrawler->>BilibiliAPI: HTTPS request
    BilibiliAPI->>BaseCrawler: JSON response
    BaseCrawler->>WebCrawler: Return processed data
    WebCrawler->>APIEndpoint: Return result
    APIEndpoint->>Client: JSON response with status code 200
```

Sources:
- [crawlers/bilibili/web/web_crawler.py:76-86]() - fetch_one_video
- [crawlers/bilibili/web/web_crawler.py:59-71]() - get_bilibili_headers
- [crawlers/bilibili/web/utils.py:52-74]() - WridManager

The request workflow follows these steps:

1. Client sends an HTTP request to one of the Bilibili Web API endpoints
2. The API router directs the request to the appropriate handler in `bilibili_web.py`
3. The handler calls the corresponding method in `BilibiliWebCrawler`
4. The crawler loads authentication headers from the configuration
5. For endpoints requiring security tokens, `EndpointGenerator` and `WridManager` create a secure URL
6. A `BaseCrawler` instance makes the authenticated HTTP request to Bilibili's API
7. The response is processed and returned through the handler to the client

## Security and Authentication

The Bilibili Web API employs two main security mechanisms:

1. **Cookie-based Authentication**: Uses cookies stored in the configuration file to authenticate requests
2. **w_rid Security Token**: A parameter calculated for each request based on timestamp and request parameters

### w_rid Token Generation

The `WridManager` class handles security token generation using the following process:

1. Add a timestamp (`wts`) to the request parameters
2. Sort parameters by key
3. Process the value string to remove certain characters (`!'()*`)
4. Generate a token using the MD5-based algorithm in `wrid.py`
5. Add the token to the request URL

Sources:
- [crawlers/bilibili/web/utils.py:52-74]() - WridManager.wrid_model_endpoint
- [crawlers/bilibili/web/wrid.py:1-186]() - Entire w_rid generation algorithm

## Configuration

The Bilibili Web API requires configuration in `config.yaml` to function properly:

```yaml
TokenManager:
  bilibili:
    headers:
      'accept-language': zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6
      'origin': https://www.bilibili.com
      'referer': https://space.bilibili.com/
      'cookie': [COOKIE_VALUE_HERE]
      'user-agent': Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...
    proxies:
      http:
      https:
```

The most critical configuration item is the `cookie` field, which must contain valid Bilibili authentication cookies. Without proper cookies, most API calls will fail or return limited information.

Sources:
- [crawlers/bilibili/web/config.yaml:1-13]()

## Usage Examples

### Example 1: Fetching Video Information

```python
import requests

# Get information about a Bilibili video
response = requests.get("https://api.example.com/api/bilibili/web/fetch_one_video?bv_id=BV1M1421t7hT")
video_data = response.json()

# Access video details
if video_data["code"] == 200:
    data = video_data["data"]["data"]
    print(f"Title: {data['title']}")
    print(f"Author: {data['owner']['name']}")
    print(f"View Count: {data['stat']['view']}")
```

### Example 2: Getting User Profile and Videos

```python
import requests

# Get user profile
user_id = "178360345"
profile_response = requests.get(f"https://api.example.com/api/bilibili/web/fetch_user_profile?uid={user_id}")
profile_data = profile_response.json()

# Get videos posted by user
videos_response = requests.get(f"https://api.example.com/api/bilibili/web/fetch_user_post_videos?uid={user_id}&pn=1")
videos_data = videos_response.json()

# Process and display user information
if profile_data["code"] == 200 and videos_data["code"] == 200:
    user = profile_data["data"]["data"]
    videos = videos_data["data"]["data"]["list"]["vlist"]
    
    print(f"User: {user['name']}")
    print(f"Followers: {user['follower']}")
    print("\nRecent Videos:")
    for video in videos:
        print(f"- {video['title']} (BV: {video['bvid']})")
```

## Troubleshooting Common Issues

1. **Authentication Errors (HTTP 401/412)**
   - Update the cookies in `config.yaml` with fresh ones from a browser session
   - Ensure the user-agent in configuration matches a real browser

2. **Rate Limiting (HTTP 429)**
   - Implement request throttling in your application
   - Add delays between consecutive API calls

3. **Missing Data in Responses**
   - Some data may require login cookies with sufficient permissions
   - Check if the content is region-restricted

4. **w_rid Token Errors**
   - Ensure system time is correctly synchronized
   - Check for any modifications to the request parameter format

Sources:
- [crawlers/bilibili/web/web_crawler.py:59-71]() - get_bilibili_headers
- [crawlers/bilibili/web/utils.py:52-74]() - WridManager

## Integration with Other Project Components

The Bilibili Web API integrates with the larger Douyin_TikTok_Download_API project structure through the main API router. It follows the same design patterns as the Douyin and TikTok API components, making it easy to use alongside those systems.

For more information on how this component fits into the overall project architecture, see [System Architecture](#1.1).

Sources:
- [app/api/router.py:1-30]()

---

# Page: Download API

# Download API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/download.py](app/api/endpoints/download.py)
- [app/api/router.py](app/api/router.py)

</details>



The Download API provides functionality for downloading videos and images from Douyin, TikTok, and Bilibili platforms. This component is designed to solve HTTP 403 errors that can occur when trying to directly access video streaming URLs returned from platform APIs. The Download API handles authentication, streaming, and file management to deliver watermarked or watermark-free content to the client.

For information about parsing video data before downloading, see [Hybrid API](#3.1).

## Overview

The Download API offers a single endpoint that handles both video and image downloads from multiple platforms. It can:

- Download single videos without watermarks
- Download single videos with watermarks
- Download image collections as ZIP files
- Stream large files efficiently
- Handle platform-specific authentication

```mermaid
graph TD
    subgraph "Download API Flow"
        Client[("Client")] -->|"Request with URL"| DownloadEndpoint["/api/download"]
        DownloadEndpoint -->|"Parse URL"| HybridCrawler["HybridCrawler.hybrid_parsing_single_video()"]
        HybridCrawler -->|"Identify Content Type"| TypeCheck{"Content Type?"}
        
        TypeCheck -->|"Video"| VideoProcess["Process Video Download"]
        TypeCheck -->|"Image"| ImageProcess["Process Image Collection"]
        
        VideoProcess -->|"Get Raw Video URL"| FetchVideo["fetch_data_stream()"]
        ImageProcess -->|"Get Image URLs"| FetchImages["fetch_data() for each image"]
        
        FetchVideo -->|"Stream to disk"| SaveVideo["Save Video File"]
        FetchImages -->|"Save individually"| CompressImages["Create ZIP Archive"]
        
        SaveVideo --> ReturnVideo["Return FileResponse"]
        CompressImages --> ReturnZip["Return ZIP FileResponse"]
    end

    HybridCrawler -->|"Platform: TikTok"| TikTokHeaders["TikTokWebCrawler.get_tiktok_headers()"]
    HybridCrawler -->|"Platform: Douyin"| DouyinHeaders["DouyinWebCrawler.get_douyin_headers()"]
    
    TikTokHeaders --> FetchVideo
    DouyinHeaders --> FetchVideo
```

Sources: [app/api/endpoints/download.py:51-183](), [app/api/router.py:28-29]()

## Configuration

The Download API is configurable through the project's main `config.yaml` file. Due to its potential for heavy resource usage, the download functionality can be enabled or disabled as needed.

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `API.Download_Switch` | Toggle to enable/disable the download endpoint | `false` |
| `API.Download_Path` | Directory where downloaded files are stored | Varies by deployment |
| `API.Download_File_Prefix` | Prefix added to downloaded files | Varies by configuration |

When disabled via `Download_Switch`, the API will return an error message indicating that the download endpoint is disabled.

Sources: [app/api/endpoints/download.py:16-19](), [app/api/endpoints/download.py:88-93]()

## API Endpoint

### GET /api/download

Downloads videos or images from Douyin, TikTok, or Bilibili based on the provided URL.

#### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `url` | string | Yes | URL of the video/image to download. Supports direct URLs or share links (e.g., https://v.douyin.com/e4J8Q7A/) |
| `prefix` | boolean | No | Whether to add the configured prefix to filenames (default: `true`) |
| `with_watermark` | boolean | No | Whether to download content with watermarks (default: `false`) |

#### Response

The endpoint returns different responses based on the content type:

- For videos: Returns a `video/mp4` file download
- For images: Returns a `application/zip` file containing all images in the collection

#### Error Responses

Errors are returned as JSON objects with the following structure:

```json
{
  "code": 400,
  "message": "Error message details",
  "router": "/api/download",
  "params": {
    "url": "https://example.com/video/123",
    "prefix": "true",
    "with_watermark": "false"
  }
}
```

Sources: [app/api/endpoints/download.py:51-87](), [app/api/endpoints/download.py:177-182]()

## Internal Processing

The Download API processes requests through several key steps:

```mermaid
sequenceDiagram
    participant Client
    participant DownloadAPI as "/api/download Endpoint"
    participant HybridCrawler
    participant DataFetcher as "fetch_data_stream()"
    participant FileSystem as "File Storage"
    
    Client->>DownloadAPI: GET /api/download?url=...
    DownloadAPI->>DownloadAPI: Check if download is enabled
    
    alt Download disabled
        DownloadAPI-->>Client: Error response (400)
    else Download enabled
        DownloadAPI->>HybridCrawler: hybrid_parsing_single_video(url)
        HybridCrawler-->>DownloadAPI: Content metadata
        
        alt Video content
            DownloadAPI->>DownloadAPI: Check if file already exists
            
            alt File exists
                DownloadAPI->>FileSystem: Get existing file
                FileSystem-->>DownloadAPI: File content
            else File does not exist
                DownloadAPI->>HybridCrawler: Get platform-specific headers
                HybridCrawler-->>DownloadAPI: Authentication headers
                DownloadAPI->>DataFetcher: Stream download with headers
                DataFetcher->>FileSystem: Save file stream
                FileSystem-->>DataFetcher: Confirm save
                DataFetcher-->>DownloadAPI: Download success
            end
            
            DownloadAPI-->>Client: FileResponse (video/mp4)
            
        else Image collection
            DownloadAPI->>DownloadAPI: Check if ZIP already exists
            
            alt ZIP exists
                DownloadAPI->>FileSystem: Get existing ZIP
                FileSystem-->>DownloadAPI: ZIP content
            else ZIP does not exist
                loop For each image URL
                    DownloadAPI->>DataFetcher: fetch_data(url)
                    DataFetcher-->>DownloadAPI: Image content
                    DownloadAPI->>FileSystem: Save image file
                end
                
                DownloadAPI->>FileSystem: Create ZIP archive
                FileSystem-->>DownloadAPI: ZIP ready
            end
            
            DownloadAPI-->>Client: FileResponse (application/zip)
        end
    end
```

Sources: [app/api/endpoints/download.py:95-182]()

### Video Processing

For video content, the endpoint:

1. Retrieves the video metadata using the HybridCrawler
2. Constructs the target file path based on configuration
3. Checks if the file already exists to avoid duplicate downloads
4. Obtains platform-specific authentication headers
5. Streams the video content to disk to handle large files efficiently
6. Returns the video file as a download response

### Image Collection Processing

For image collections, the endpoint:

1. Retrieves image URLs using the HybridCrawler
2. Downloads each image individually
3. Creates a ZIP archive containing all images
4. Returns the ZIP file as a download response

Sources: [app/api/endpoints/download.py:114-141](), [app/api/endpoints/download.py:143-176]()

## Integration with Other Components

The Download API integrates with several other components in the system:

```mermaid
graph LR
    subgraph "API Layer"
        DownloadAPI["/api/download"]
        HybridAPI["/api/hybrid/video_data"]
        iOSAPI["/api/ios"]
    end
    
    subgraph "Crawler System"
        HybridCrawler["HybridCrawler"]
        DouyinCrawler["DouyinWebCrawler"]
        TikTokCrawler["TikTokWebCrawler"]
        BilibiliCrawler["BilibiliWebCrawler"]
    end
    
    Client[("Client")] -->|"Download request"| DownloadAPI
    WebInterface[("Web Interface")] -->|"Forward request"| DownloadAPI
    iOSShortcut[("iOS Shortcut")] -->|"Download through"| iOSAPI
    
    DownloadAPI -->|"Parse URL"| HybridCrawler
    iOSAPI -->|"Forward to"| DownloadAPI
    
    HybridAPI -->|"Provides data for"| DownloadAPI
    
    HybridCrawler -->|"Delegates to"| DouyinCrawler
    HybridCrawler -->|"Delegates to"| TikTokCrawler
    HybridCrawler -->|"Delegates to"| BilibiliCrawler
    
    DouyinCrawler -->|"Provides headers"| DownloadAPI
    TikTokCrawler -->|"Provides headers"| DownloadAPI
```

Sources: [app/api/router.py:1-29](), [app/api/endpoints/download.py:21-28](), [app/api/endpoints/download.py:125-126]()

## Usage Examples

### Downloading a Video

To download a video without watermark:

```
GET /api/download?url=https://www.douyin.com/video/7372484719365098803&prefix=true&with_watermark=false
```

This returns a video file with the filename format: `{prefix}{platform}_{aweme_id}.mp4`

### Downloading an Image Collection

To download an image collection with watermarks:

```
GET /api/download?url=https://www.douyin.com/video/7372484719365098803&prefix=true&with_watermark=true
```

For image collections, this returns a ZIP file with the filename format: `{prefix}{platform}_{aweme_id}_images_watermark.zip`

Sources: [app/api/endpoints/download.py:59-87]()

## Performance Considerations

The Download API uses several techniques to optimize performance:

1. **Stream Processing**: Uses `fetch_data_stream()` to handle large files without loading them entirely into memory
2. **File Caching**: Checks if requested files already exist before downloading
3. **Connection Monitoring**: Detects client disconnections to avoid wasted processing
4. **Async/Await Pattern**: Leverages asynchronous processing for better concurrency

Since this API can be resource-intensive, it's disabled by default on the demo site. For production deployments, consider:

- Setting appropriate disk space limits
- Implementing rate limiting
- Adding cache expiration policies
- Monitoring server load

Sources: [app/api/endpoints/download.py:31-49](), [app/api/endpoints/download.py:120-123]()

---

# Page: iOS Shortcut API

# iOS Shortcut API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/router.py](app/api/router.py)

</details>



## Purpose and Scope

The iOS Shortcut API provides dedicated endpoints for integrating the Douyin_TikTok_Download_API with Apple's iOS Shortcuts application. This API allows iOS users to create shortcuts that can download videos and images from Douyin, TikTok, and other supported platforms directly on their iOS devices without watermarks. For general API information, see [API Reference](#3).

## System Integration Overview

The iOS Shortcut API serves as a bridge between Apple's iOS Shortcuts app and the core functionality of the Douyin_TikTok_Download_API. It provides streamlined endpoints optimized for use within the iOS Shortcuts environment.

```mermaid
graph TD
    iOSShortcutsApp["iOS Shortcuts App"] -->|"API Call"| APIiOS["/api/ios endpoints"]
    APIiOS -->|"Dispatches request"| HybridParsing["/api/hybrid/video_data"]
    HybridParsing -->|"Platform detection"| Crawlers["Platform-specific Crawlers"]
    Crawlers -->|"Fetches content"| VideoData["Video/Image Data"]
    VideoData -->|"Returns to"| APIiOS
    APIiOS -->|"Download links"| iOSShortcutsApp
    iOSShortcutsApp -->|"Saves content"| iOSStorage["iOS Device Storage"]
```

Sources: [app/api/router.py:26-26]()

## API Endpoints

The iOS Shortcut API is registered with the FastAPI router at the `/api/ios` base path. While the specific implementation details are not directly visible in the provided files, the API is designed to be easily callable from within iOS Shortcuts.

The endpoints likely include:

| Endpoint | Description | Common Parameters |
|----------|-------------|-------------------|
| `/api/ios/video_data` | Retrieves video information from a URL | `url`: The video share URL |
| `/api/ios/download` | Gets direct download links | `url`: Video URL, `with_watermark`: Boolean flag |

Sources: [app/api/router.py:26-26]()

## Workflow and Interaction

The typical workflow for using the iOS Shortcut API involves the following sequence of operations:

```mermaid
sequenceDiagram
    participant User
    participant iOSShortcut as "iOS Shortcut"
    participant APIiOS as "/api/ios endpoint"
    participant HybridAPI as "/api/hybrid/video_data"
    participant PlatformAPI as "External Platform API"
    
    User->>PlatformAPI: "Browse content"
    User->>User: "Copy video URL"
    User->>iOSShortcut: "Run shortcut"
    iOSShortcut->>iOSShortcut: "Get URL from clipboard"
    iOSShortcut->>APIiOS: "Send URL to API"
    APIiOS->>HybridAPI: "Forward to Hybrid API"
    HybridAPI->>PlatformAPI: "Fetch video data"
    PlatformAPI->>HybridAPI: "Return video data"
    HybridAPI->>APIiOS: "Process and return data"
    APIiOS->>iOSShortcut: "Return download links"
    iOSShortcut->>iOSShortcut: "Download content"
    iOSShortcut->>User: "Save to device"
```

Sources: [README.en.md:97-98](), [README.en.md:149-153]()

## iOS Shortcut Structure

The iOS shortcuts created to work with this API typically follow this logical structure:

```mermaid
graph TD
    Start["Start Shortcut"] --> GetURL["Get URL from Clipboard"]
    GetURL --> ValidateURL["Validate URL Format"]
    ValidateURL -->|"Valid"| CallAPI["Call /api/ios endpoint"]
    ValidateURL -->|"Invalid"| ShowError["Show Error Message"]
    CallAPI --> ProcessResponse["Process API Response"]
    ProcessResponse -->|"Success"| ExtractLinks["Extract Download Links"]
    ProcessResponse -->|"Error"| ShowAPIError["Show API Error"]
    ExtractLinks --> DownloadContent["Download Content"]
    DownloadContent --> SaveContent["Save to Photos/Files"]
    SaveContent --> Notification["Show Success Notification"]
    ShowError --> End["End Shortcut"]
    ShowAPIError --> End
    Notification --> End
```

Sources: [README.en.md:149-153]()

## Obtaining and Setting Up iOS Shortcuts

The iOS Shortcuts that interface with this API can be found in the GitHub repository's discussions section. Users need to:

1. Install the iOS Shortcuts app from the App Store
2. Download the pre-built shortcuts from the repository discussions
3. Configure the shortcuts with the appropriate API URL (either the public demo API or a self-hosted instance)
4. Grant necessary permissions to the shortcuts for accessing clipboard, network, and saving files

Shortcut releases are available at: `https://github.com/Evil0ctal/Douyin_TikTok_Download_API/discussions/104`

Sources: [README.en.md:97-98]()

## Supported URL Formats

The iOS Shortcut API supports the same URL formats as the main API, including:

- Douyin sharing passwords and short URLs
- Douyin normal web URLs
- TikTok short URLs and normal web URLs
- Bilibili URLs (supported through the Hybrid API)

See [Hybrid API](#3.1) for more details on URL processing capabilities.

Sources: [README.en.md:242-291]()

## Use Cases

Common use cases for the iOS Shortcut API include:

- In-app downloading of videos without watermarks
- Reading from clipboard and automatically processing recognized URLs
- Saving TikTok/Douyin content to local iOS storage
- Batch processing of multiple URLs

Sources: [README.en.md:149-153]()

## Troubleshooting

If you encounter issues with the iOS shortcuts:

1. Ensure your API instance is running and accessible
2. Verify that you're using supported URL formats
3. Check network connectivity between your iOS device and the API server
4. Confirm that your iOS device has sufficient storage for downloaded content
5. Ensure API cookies are up-to-date if you're using a self-hosted instance

Sources: [README.en.md:309-318]()

## Security Considerations

When using the iOS Shortcut API, be aware of the following security considerations:

1. iOS shortcuts run with user permissions on the device
2. API requests pass through your network and API server
3. Using public API instances for sensitive content is not recommended
4. Self-hosted instances should implement proper authentication if exposed publicly

Sources: [README.en.md:309-318]()

---

# Page: Crawler System

# Crawler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/tiktok_app.py](app/api/endpoints/tiktok_app.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/hybrid/hybrid_crawler.py](crawlers/hybrid/hybrid_crawler.py)
- [crawlers/tiktok/app/app_crawler.py](crawlers/tiktok/app/app_crawler.py)

</details>



The Crawler System is a core component of the Douyin_TikTok_Download_API project responsible for fetching and processing data from various social media platforms (Douyin, TikTok, and Bilibili). It provides a unified interface for retrieving video and image content while handling platform-specific authentication, security tokens, and API requirements.

For information about how to configure the crawler system, see [Configuration](#2.3). For details on the API endpoints that utilize the crawler system, see [API Reference](#3).

## Architecture Overview

The Crawler System implements a flexible architecture with a central HybridCrawler that dispatches requests to platform-specific crawler implementations.

```mermaid
graph TD
    subgraph "Crawler System"
        HybridCrawler["HybridCrawler"]
        DouyinWebCrawler["DouyinWebCrawler"]
        TikTokWebCrawler["TikTokWebCrawler"]
        TikTokAPPCrawler["TikTokAPPCrawler"]
        BilibiliWebCrawler["BilibiliWebCrawler"]
        
        HybridCrawler -->|"dispatch douyin URLs"| DouyinWebCrawler
        HybridCrawler -->|"dispatch tiktok URLs"| TikTokWebCrawler
        HybridCrawler -->|"dispatch tiktok URLs"| TikTokAPPCrawler
        HybridCrawler -->|"dispatch bilibili URLs"| BilibiliWebCrawler
    end
    
    subgraph "External Platform APIs"
        DouyinAPI["Douyin API"]
        TikTokAPI["TikTok API"]
        BilibiliAPI["Bilibili API"]
    end
    
    DouyinWebCrawler -->|"authenticated requests"| DouyinAPI
    TikTokWebCrawler -->|"authenticated requests"| TikTokAPI
    TikTokAPPCrawler -->|"authenticated requests"| TikTokAPI
    BilibiliWebCrawler -->|"authenticated requests"| BilibiliAPI
    
    subgraph "API Router"
        FastAPIRouter["FastAPI Router"]
        HybridEndpoint["hybrid_parsing_endpoint"]
        PlatformEndpoints["Platform-specific endpoints"]
        
        FastAPIRouter --> HybridEndpoint
        FastAPIRouter --> PlatformEndpoints
    end
    
    HybridEndpoint -->|"calls"| HybridCrawler
    PlatformEndpoints -->|"calls"| DouyinWebCrawler
    PlatformEndpoints -->|"calls"| TikTokWebCrawler
    PlatformEndpoints -->|"calls"| TikTokAPPCrawler
    PlatformEndpoints -->|"calls"| BilibiliWebCrawler
```

Sources: [crawlers/hybrid/hybrid_crawler.py:40-45](), [app/api/router.py:10-29]()

## Core Components

### HybridCrawler

The HybridCrawler is the central component that identifies the target platform from a URL and dispatches the request to the appropriate platform-specific crawler. It processes the responses into a standardized format, handling both video and image content types.

Key functionality:
- URL platform detection
- Request routing to platform-specific crawlers
- Standardized response formatting
- Support for minimal data mode

```mermaid
flowchart LR
    subgraph "hybrid_parsing_single_video method"
        A["Input URL"] --> B["Platform Detection"]
        B --> C{"Platform type?"}
        C -->|"douyin"| D["DouyinWebCrawler.fetch_one_video()"]
        C -->|"tiktok"| E["TikTokAPPCrawler.fetch_one_video()"]
        C -->|"bilibili"| F["BilibiliWebCrawler.fetch_one_video()"]
        
        D --> G["Process Response"]
        E --> G
        F --> G
        
        G --> H{"Content type?"}
        H -->|"video"| I["Format Video Data"]
        H -->|"image"| J["Format Image Data"]
        
        I --> K["Return Standardized Response"]
        J --> K
    end
```

Sources: [crawlers/hybrid/hybrid_crawler.py:47-203]()

### Platform-Specific Crawlers

Each platform has dedicated crawler implementations that handle the specific requirements of that platform's API:

1. **DouyinWebCrawler**: Handles Douyin web API requests
2. **TikTokWebCrawler**: Handles TikTok web API requests
3. **TikTokAPPCrawler**: Handles TikTok app API requests
4. **BilibiliWebCrawler**: Handles Bilibili web API requests

Each crawler is responsible for:
- Generating appropriate security tokens
- Constructing properly formatted API requests
- Processing platform-specific responses
- Handling platform-specific error cases

Sources: [crawlers/tiktok/app/app_crawler.py:65-100](), [crawlers/hybrid/hybrid_crawler.py:36-39]()

## Data Flow

The following sequence diagram illustrates the typical data flow through the crawler system when processing a video request:

```mermaid
sequenceDiagram
    participant Client
    participant APIRouter as "FastAPI Router"
    participant HybridCrawler
    participant PlatformCrawler as "Platform-Specific Crawler"
    participant ExternalAPI as "External Platform API"
    
    Client->>APIRouter: Request with video URL
    APIRouter->>HybridCrawler: hybrid_parsing_single_video(url)
    
    HybridCrawler->>HybridCrawler: Identify platform from URL
    
    alt Douyin URL
        HybridCrawler->>PlatformCrawler: DouyinWebCrawler.fetch_one_video()
    else TikTok URL
        HybridCrawler->>PlatformCrawler: TikTokAPPCrawler.fetch_one_video()
    end
    
    PlatformCrawler->>PlatformCrawler: Get authentication headers
    PlatformCrawler->>ExternalAPI: Make authenticated request
    ExternalAPI->>PlatformCrawler: Return platform-specific data
    
    PlatformCrawler->>HybridCrawler: Return processed data
    
    HybridCrawler->>HybridCrawler: Format response based on content type
    HybridCrawler->>APIRouter: Return standardized response
    APIRouter->>Client: Return JSON response
```

Sources: [crawlers/hybrid/hybrid_crawler.py:47-102](), [crawlers/tiktok/app/app_crawler.py:87-100](), [app/api/endpoints/tiktok_app.py:10-48]()

## Authentication and Security

The crawler system handles platform-specific security requirements, including:

- Cookies management
- Security tokens (msToken, ttwid, verifyFp, s_v_web_id)
- Request signing (X-Bogus, A-Bogus)
- Proxy configuration

Each platform crawler reads its configuration from a YAML file that specifies required headers, cookies, and other authentication parameters.

Example for TikTok APP crawler:

```mermaid
flowchart TD
    subgraph "TikTokAPPCrawler Authentication"
        A["get_tiktok_headers()"] --> B["Read config.yaml"]
        B --> C["Extract User-Agent"]
        B --> D["Extract Cookies"]
        B --> E["Extract Proxies"]
        
        C --> F["Construct headers dict"]
        D --> F
        E --> G["Construct proxies dict"]
        
        F --> H["Return authentication kwargs"]
        G --> H
    end
    
    H --> I["Used in fetch_one_video()"]
    I --> J["Make authenticated request to TikTok API"]
```

Sources: [crawlers/tiktok/app/app_crawler.py:68-80]()

## Error Handling and Retry Mechanisms

The Crawler System implements robust error handling and retry logic to manage temporary failures when interacting with external APIs:

1. **Tenacity Retry Decorator**: Platform-specific crawlers use the `@retry` decorator to automatically retry failed requests with configurable backoff strategies.

2. **Exception Handling**: Detailed exception handling in the API endpoints ensures that client applications receive meaningful error responses.

Example of retry configuration:

```python
@retry(stop=stop_after_attempt(10), wait=wait_fixed(1))
async def fetch_one_video(self, aweme_id: str):
    # Method implementation
```

Sources: [crawlers/tiktok/app/app_crawler.py:86-100]()

## Request Models and Endpoints

The crawler system uses structured request models to ensure proper parameter formatting when making API requests:

```mermaid
classDiagram
    class BaseRequestModel {
        +string device_id
        +string iid
        +string channel
        +string aid
        +string app_name
        +string version_code
        +string version_name
        +string device_platform
        +string os
        +string os_api
        +string device_type
    }
    
    class FeedVideoDetail {
        +string aweme_id
    }
    
    BaseRequestModel <|-- FeedVideoDetail
```

API endpoints provide a clean interface to access the crawler functionality:

| Endpoint | Description | Crawler Used |
|----------|-------------|--------------|
| `/api/hybrid/video_data` | Hybrid parsing (any platform) | HybridCrawler |
| `/api/tiktok/app/fetch_one_video` | Get TikTok video data | TikTokAPPCrawler |
| `/api/douyin/web/fetch_one_video` | Get Douyin video data | DouyinWebCrawler |
| `/api/tiktok/web/fetch_one_video` | Get TikTok web video data | TikTokWebCrawler |

Sources: [crawlers/tiktok/app/app_crawler.py:50-52](), [app/api/endpoints/tiktok_app.py:10-48](), [app/api/router.py:10-29]()

## Content Type Handling

The crawler system can process different types of content:

1. **Videos**: Extracts both watermarked and non-watermarked video URLs
2. **Image Albums**: Extracts lists of images with and without watermarks

The content type is determined by the `aweme_type` value in the platform response:

| aweme_type | Content Type | Platform |
|------------|--------------|----------|
| 0 | Video | Common |
| 2 | Image | Douyin |
| 4 | Video | Douyin |
| 68 | Image | Douyin |
| 51 | Video | TikTok |
| 55 | Video | TikTok |
| 58 | Video | TikTok |
| 61 | Video | TikTok |
| 150 | Image | TikTok |

Sources: [crawlers/hybrid/hybrid_crawler.py:76-92]()

## Response Structure

The crawler system returns standardized response structures regardless of the source platform:

For videos:
```
{
    'type': 'video',
    'platform': 'tiktok' or 'douyin',
    'aweme_id': '...',
    'desc': '...',
    'create_time': timestamp,
    'author': {...},
    'music': {...},
    'statistics': {...},
    'cover_data': {...},
    'hashtags': [...],
    'video_data': {
        'wm_video_url': '...',
        'wm_video_url_HQ': '...',
        'nwm_video_url': '...',
        'nwm_video_url_HQ': '...'
    }
}
```

For images:
```
{
    'type': 'image',
    'platform': 'tiktok' or 'douyin',
    'aweme_id': '...',
    'desc': '...',
    'create_time': timestamp,
    'author': {...},
    'music': {...},
    'statistics': {...},
    'cover_data': {...},
    'hashtags': [...],
    'image_data': {
        'no_watermark_image_list': [...],
        'watermark_image_list': [...]
    }
}
```

Sources: [crawlers/hybrid/hybrid_crawler.py:106-203]()

## Usage Example

Here's an example of how to use the HybridCrawler programmatically:

```python
import asyncio
from crawlers.hybrid.hybrid_crawler import HybridCrawler

async def parse_video(url):
    crawler = HybridCrawler()
    # Set minimal=True to get only essential data
    result = await crawler.hybrid_parsing_single_video(url, minimal=True)
    return result

# Example usage
url = "https://www.tiktok.com/@username/video/1234567890123456789"
video_data = asyncio.run(parse_video(url))
```

Sources: [crawlers/hybrid/hybrid_crawler.py:205-216]()

## Conclusion

The Crawler System is a powerful and flexible component that enables the Douyin_TikTok_Download_API to retrieve data from multiple platforms through a unified interface. Its modular design allows for platform-specific handling while providing consistent responses to client applications.

For more details about specific platform APIs, see [Douyin Web API](#3.2), [TikTok Web API](#3.3), [TikTok App API](#3.4), and [Bilibili Web API](#3.5).

---

# Page: Hybrid Crawler

# Hybrid Crawler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [app/api/endpoints/tiktok_app.py](app/api/endpoints/tiktok_app.py)
- [app/api/router.py](app/api/router.py)
- [crawlers/hybrid/hybrid_crawler.py](crawlers/hybrid/hybrid_crawler.py)
- [crawlers/tiktok/app/app_crawler.py](crawlers/tiktok/app/app_crawler.py)

</details>



The Hybrid Crawler is a core component of the Douyin_TikTok_Download_API system that serves as a unified entry point for processing URLs from multiple platforms. It identifies the source platform (Douyin, TikTok, or Bilibili), routes requests to the appropriate platform-specific crawler, and standardizes the response data into a consistent format regardless of the source.

For information about the individual platform-specific crawlers that the Hybrid Crawler orchestrates, see [Platform-Specific Crawlers](#4.2).

## Architecture

The Hybrid Crawler integrates multiple platform-specific crawlers to provide a consistent interface for data extraction across different social media platforms.

```mermaid
graph TD
    subgraph "Client"
        URL["URL Input\n(Douyin/TikTok)"]
    end

    subgraph "HybridCrawler"
        HC["hybrid_parsing_single_video()"]
        PD["Platform Detection"]
        MS["Minimal/Standard\nResponse Processing"]
    end

    subgraph "Platform-Specific Crawlers"
        DC["DouyinWebCrawler"]
        TC["TikTokWebCrawler"]
        TAC["TikTokAPPCrawler"]
    end

    subgraph "External APIs"
        DApi["Douyin API"]
        TApi["TikTok API"]
    end

    URL --> HC
    HC --> PD
    PD -->|"Douyin URL"| DC
    PD -->|"TikTok URL"| TAC

    DC -->|"fetch_one_video()"| DApi
    TC -->|"get_aweme_id()"| TApi
    TAC -->|"fetch_one_video()"| TApi

    DC --> MS
    TAC --> MS
    MS -->|"Standardized Response"| Client
```

Sources: [crawlers/hybrid/hybrid_crawler.py:41-53](), [crawlers/hybrid/hybrid_crawler.py:47-69]()

## Initialization and Components

The Hybrid Crawler initializes three platform-specific crawler instances:

```mermaid
classDiagram
    class HybridCrawler {
        +DouyinWebCrawler
        +TikTokWebCrawler
        +TikTokAPPCrawler
        +hybrid_parsing_single_video(url, minimal)
        +main()
    }

    class DouyinWebCrawler {
        +get_aweme_id(url)
        +fetch_one_video(aweme_id)
    }

    class TikTokWebCrawler {
        +get_aweme_id(url)
        +fetch_one_video(aweme_id)
    }

    class TikTokAPPCrawler {
        +fetch_one_video(aweme_id)
    }

    HybridCrawler --> DouyinWebCrawler
    HybridCrawler --> TikTokWebCrawler
    HybridCrawler --> TikTokAPPCrawler
```

Sources: [crawlers/hybrid/hybrid_crawler.py:41-46]()

## Request Processing Flow

The hybrid crawler processes video URLs through the following sequence:

```mermaid
sequenceDiagram
    participant C as Client
    participant HC as HybridCrawler
    participant PD as Platform Detector
    participant DC as DouyinWebCrawler
    participant TC as TikTokWebCrawler
    participant TAC as TikTokAPPCrawler
    participant DP as Data Processor

    C->>HC: hybrid_parsing_single_video(url, minimal)
    HC->>PD: Determine platform from URL
    
    alt URL contains "douyin"
        PD->>DC: get_aweme_id(url)
        DC-->>PD: aweme_id
        PD->>DC: fetch_one_video(aweme_id)
        DC-->>PD: Raw video data
    else URL contains "tiktok"
        PD->>TC: get_aweme_id(url)
        TC-->>PD: aweme_id
        PD->>TAC: fetch_one_video(aweme_id)
        TAC-->>PD: Raw video data
    end
    
    PD->>DP: Process based on platform & content type
    
    alt minimal=False
        DP-->>HC: Return full data
    else minimal=True
        DP->>DP: Format minimal response
        DP-->>HC: Return minimal data
    end
    
    HC-->>C: Standardized response
```

Sources: [crawlers/hybrid/hybrid_crawler.py:47-69](), [crawlers/hybrid/hybrid_crawler.py:71-202]()

## Platform Detection and Content Type Identification

The Hybrid Crawler analyzes the URL to determine which platform it belongs to:

- URLs containing "douyin" are processed by `DouyinWebCrawler`
- URLs containing "tiktok" are processed by the TikTok crawlers (primarily `TikTokAPPCrawler` for video data as of 2024)

After fetching the data, the system identifies the content type using the `aweme_type` code:

| aweme_type | Platform | Content Type |
|------------|----------|--------------|
| 0          | Common   | Video        |
| 2          | Douyin   | Image        |
| 4          | Douyin   | Video        |
| 68         | Douyin   | Image        |
| 51, 55, 58, 61 | TikTok | Video      |
| 150        | TikTok   | Image        |

Sources: [crawlers/hybrid/hybrid_crawler.py:48-69](), [crawlers/hybrid/hybrid_crawler.py:76-91]()

## Data Standardization

The Hybrid Crawler transforms platform-specific data into a standardized format. The response contains:

### Common Fields (for both minimal and full responses)

- `type`: Content type (video or image)
- `platform`: Source platform (douyin or tiktok)
- `aweme_id`: Unique content identifier
- `desc`: Content description
- `create_time`: Creation timestamp
- `author`: Author information
- `music`: Associated music information
- `statistics`: Engagement statistics
- `cover_data`: Various cover images
- `hashtags`: Associated hashtags

### Platform-Specific Media Data

#### For Videos

- `video_data`:
  - `wm_video_url`: Watermarked video URL
  - `wm_video_url_HQ`: High-quality watermarked video URL
  - `nwm_video_url`: Non-watermarked video URL
  - `nwm_video_url_HQ`: High-quality non-watermarked video URL

#### For Images

- `image_data`:
  - `no_watermark_image_list`: List of non-watermarked image URLs
  - `watermark_image_list`: List of watermarked image URLs

Sources: [crawlers/hybrid/hybrid_crawler.py:104-121](), [crawlers/hybrid/hybrid_crawler.py:126-201]()

## Platform-Specific Processing

### Douyin Processing

For Douyin videos, the crawler:
1. Extracts the video URI from the response
2. Constructs URLs for both watermarked and non-watermarked versions
3. Provides both standard and high-quality options

For Douyin image albums, the crawler:
1. Extracts image lists from the response
2. Creates separate lists for watermarked and non-watermarked images

Sources: [crawlers/hybrid/hybrid_crawler.py:128-144](), [crawlers/hybrid/hybrid_crawler.py:145-160]()

### TikTok Processing

For TikTok videos, the crawler:
1. Extracts download and play addresses from the response
2. Maps these to standardized watermarked and non-watermarked URLs
3. Includes high-quality versions when available

For TikTok image albums, the crawler:
1. Extracts image data from the `image_post_info` section
2. Creates separate lists for display images (non-watermarked) and owner watermark images

Sources: [crawlers/hybrid/hybrid_crawler.py:162-184](), [crawlers/hybrid/hybrid_crawler.py:185-200]()

## Integration with API Layer

The Hybrid Crawler is primarily used by the `/api/hybrid` endpoints in the FastAPI router. The primary endpoint that utilizes the Hybrid Crawler is:

- `/api/hybrid/video_data`: Processes a URL and returns the extracted data

```mermaid
graph TD
    subgraph "API Router"
        MainRouter["Main API Router (/api)"]
        MainRouter --> HybridAPI["/hybrid"]
        HybridAPI --> VideoData["/video_data"]
    end

    subgraph "Crawler System"
        VideoData --> HybridCrawler["HybridCrawler.hybrid_parsing_single_video()"]
        HybridCrawler --> Platform[Platform-specific Crawlers]
    end

    User([User/Client]) -->|"Request with URL"| VideoData
    VideoData -->|"Standardized Response"| User
```

Sources: [app/api/router.py:22-23]()

## Technical Implementation Notes

### Recent Updates

As of September 2024, the TikTok video data fetching logic was updated to use the TikTok App crawler instead of the web crawler:

```python
# 2024-09-14: Switch to TikTokAPPCrawler instead of TikTokWebCrawler
# data = await self.TikTokWebCrawler.fetch_one_video(aweme_id)
# data = data.get("itemInfo").get("itemStruct")

data = await self.TikTokAPPCrawler.fetch_one_video(aweme_id)
```

This change was made to improve reliability and adapt to TikTok's API changes.

Sources: [crawlers/hybrid/hybrid_crawler.py:61-67]()

### Response Structure Handling

The Hybrid Crawler uses defensive coding practices to handle potential missing fields in the API responses. For example, when extracting TikTok video URLs, it uses deep nested dictionary access with fallbacks:

```python
wm_video = (
    data.get('video', {})
    .get('download_addr', {})
    .get('url_list', [None])[0]
)
```

This ensures the system doesn't crash when API responses change or are incomplete.

Sources: [crawlers/hybrid/hybrid_crawler.py:168-172]()

## Example Usage

To use the Hybrid Crawler programmatically:

```python
import asyncio
from crawlers.hybrid.hybrid_crawler import HybridCrawler

async def process_url(url):
    crawler = HybridCrawler()
    result = await crawler.hybrid_parsing_single_video(url, minimal=True)
    return result

# Example URLs
douyin_url = "https://v.douyin.com/L4FJNR3/"
tiktok_url = "https://www.tiktok.com/@taylorswift/video/7359655005701311786"

# Process URLs
asyncio.run(process_url(douyin_url))
asyncio.run(process_url(tiktok_url))
```

Sources: [crawlers/hybrid/hybrid_crawler.py:205-213]()

---

# Page: Platform-Specific Crawlers

# Platform-Specific Crawlers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/endpoints/douyin_web.py](app/api/endpoints/douyin_web.py)
- [app/web/views/Document.py](app/web/views/Document.py)
- [crawlers/bilibili/web/models.py](crawlers/bilibili/web/models.py)
- [crawlers/bilibili/web/utils.py](crawlers/bilibili/web/utils.py)
- [crawlers/bilibili/web/web_crawler.py](crawlers/bilibili/web/web_crawler.py)
- [crawlers/bilibili/web/wrid.py](crawlers/bilibili/web/wrid.py)
- [crawlers/douyin/web/web_crawler.py](crawlers/douyin/web/web_crawler.py)
- [crawlers/tiktok/web/config.yaml](crawlers/tiktok/web/config.yaml)
- [crawlers/tiktok/web/models.py](crawlers/tiktok/web/models.py)
- [crawlers/tiktok/web/utils.py](crawlers/tiktok/web/utils.py)
- [crawlers/tiktok/web/web_crawler.py](crawlers/tiktok/web/web_crawler.py)

</details>



This page documents the platform-specific crawler components in the Douyin_TikTok_Download_API system. These crawlers are specialized classes designed to interact with the APIs of different social media platforms (TikTok, Douyin, and Bilibili). Each crawler handles the unique requirements of its target platform, including authentication, endpoint structures, and data parsing.

For information about the hybrid crawler that orchestrates these platform-specific crawlers, see [Hybrid Crawler](#4.1).

## System Architecture

The platform-specific crawlers form a critical layer in the system architecture, providing a standardized interface for accessing data while abstracting away platform-specific complexities.

```mermaid
graph TD
    subgraph "Platform-Specific Crawlers"
        TikTokWeb["TikTokWebCrawler"]
        DouyinWeb["DouyinWebCrawler"]
        BilibiliWeb["BilibiliWebCrawler"]
    end
    
    BaseCrawler["BaseCrawler"] --> TikTokWeb
    BaseCrawler --> DouyinWeb
    BaseCrawler --> BilibiliWeb
    
    TikTokWeb --> TikTokAPI[("TikTok API")]
    DouyinWeb --> DouyinAPI[("Douyin API")]
    BilibiliWeb --> BilibiliAPI[("Bilibili API")]
    
    HybridCrawler["HybridCrawler"] --> TikTokWeb
    HybridCrawler --> DouyinWeb
    HybridCrawler --> BilibiliWeb
    
    FastAPI["FastAPI Endpoints"] --> HybridCrawler
    FastAPI --> TikTokWeb
    FastAPI --> DouyinWeb
    FastAPI --> BilibiliWeb
```

Sources: [crawlers/tiktok/web/web_crawler.py:78-77](). [crawlers/douyin/web/web_crawler.py:70-84](). [crawlers/bilibili/web/web_crawler.py:56-71]().

## Common Architecture Pattern

All platform-specific crawlers share a similar architectural pattern:

```mermaid
classDiagram
    class BaseCrawler {
        +proxies: dict
        +crawler_headers: dict
        +fetch_get_json(endpoint)
        +fetch_post_json(endpoint)
        +fetch_response(endpoint)
    }
    
    class PlatformCrawler {
        +config: dict
        +get_platform_headers()
        +fetch_one_video()
        +fetch_user_profile()
        +fetch_user_posts()
    }
    
    BaseCrawler <-- PlatformCrawler
```

Key architectural characteristics:
1. **Configuration Management**: Each crawler loads platform-specific configuration from YAML files
2. **Headers and Proxies**: Every crawler manages its own headers and proxy settings  
3. **HTTP Operations**: All crawlers use the BaseCrawler for underlying HTTP requests
4. **Platform-Specific Models**: Each crawler uses tailored request models for its platform
5. **Authentication Handlers**: Specialized utilities manage platform-specific security parameters

Sources: [crawlers/tiktok/web/web_crawler.py:70-96](). [crawlers/douyin/web/web_crawler.py:71-84](). [crawlers/bilibili/web/web_crawler.py:57-71]().

## TikTok Web Crawler

The TikTok Web Crawler (`TikTokWebCrawler`) provides methods to interact with TikTok's web API.

```mermaid
classDiagram
    class TikTokWebCrawler {
        +get_tiktok_headers()
        +fetch_one_video(itemId)
        +fetch_user_profile(secUid, uniqueId)
        +fetch_user_post(secUid, cursor, count)
        +fetch_user_like(secUid, cursor, count)
        +fetch_user_collect(cookie, secUid, cursor, count)
        +fetch_user_play_list(secUid, cursor, count)
        +fetch_user_mix(mixId, cursor, count)
        +fetch_post_comment(aweme_id, cursor, count)
        +fetch_post_comment_reply(item_id, comment_id, cursor, count)
        +fetch_user_fans(secUid, count, maxCursor, minCursor) 
        +fetch_user_follow(secUid, count, maxCursor, minCursor)
        +fetch_real_msToken()
        +gen_ttwid(cookie)
        +gen_xbogus(url, user_agent)
        +get_sec_user_id(url)
        +get_aweme_id(url)
    }
```

### Key Features
- Video data retrieval (videos, comments, replies)
- User profile operations (profiles, posts, likes, collections)
- Social interaction data (comments, fans, follows)
- Security token generation (msToken, ttwid, X-Bogus)
- ID extraction from various URL formats

### Implementation Details
The TikTok Web Crawler:
1. Loads configuration from `config.yaml` including cookies and user agents
2. Creates a `BaseCrawler` instance for each request
3. Uses request models from `models.py` to structure API parameters
4. Encrypts request parameters using `BogusManager`
5. Extracts and processes response data

Sources: [crawlers/tiktok/web/web_crawler.py:78-341](). [crawlers/tiktok/web/models.py:9-158](). [crawlers/tiktok/web/utils.py:36-46]().

## Douyin Web Crawler

The Douyin Web Crawler (`DouyinWebCrawler`) provides methods to interact with Douyin's web API.

```mermaid
classDiagram
    class DouyinWebCrawler {
        +get_douyin_headers()
        +fetch_one_video(aweme_id)
        +fetch_user_post_videos(sec_user_id, max_cursor, count)
        +fetch_user_like_videos(sec_user_id, max_cursor, count)
        +fetch_user_collection_videos(cookie, cursor, count)
        +fetch_user_mix_videos(mix_id, cursor, count)
        +fetch_user_live_videos(webcast_id)
        +fetch_user_live_videos_by_room_id(room_id)
        +fetch_live_gift_ranking(room_id, rank_type)
        +handler_user_profile(sec_user_id)
        +fetch_video_comments(aweme_id, cursor, count)
        +fetch_video_comments_reply(item_id, comment_id, cursor, count)
        +fetch_hot_search_result()
        +gen_real_msToken()
        +gen_ttwid()
        +gen_verify_fp()
        +gen_s_v_web_id()
        +get_x_bogus(url, user_agent)
        +get_a_bogus(url, user_agent)
    }
```

### Key Features
- Video data retrieval (videos, comments, replies)
- User content (posts, likes, collections, mixes)
- Live streaming (live videos, gift rankings)
- Security token generation (msToken, ttwid, verify_fp, X-Bogus, A-Bogus)
- ID extraction from URLs

### Implementation Details
The Douyin Web Crawler:
1. Uses different encryption methods (both X-Bogus and A-Bogus)
2. Has specialized support for live streaming features
3. Implements trending content retrieval (hot search)
4. Handles both URL-based and ID-based queries
5. Supports multiple methods of authentication

Sources: [crawlers/douyin/web/web_crawler.py:70-513](). [app/api/endpoints/douyin_web.py:13-694]().

## Bilibili Web Crawler

The Bilibili Web Crawler (`BilibiliWebCrawler`) interfaces with Bilibili's API ecosystem.

```mermaid
classDiagram
    class BilibiliWebCrawler {
        +get_bilibili_headers()
        +fetch_one_video(bv_id)
        +fetch_video_playurl(bv_id, cid, qn)
        +fetch_user_post_videos(uid, pn)
        +fetch_collect_folders(uid)
        +fetch_folder_videos(folder_id, pn)
        +fetch_user_profile(uid)
        +fetch_com_popular(pn)
        +fetch_video_comments(bv_id, pn)
        +fetch_comment_reply(bv_id, pn, rpid)
        +fetch_user_dynamic(uid, offset)
        +fetch_video_danmaku(cid)
        +fetch_live_room_detail(room_id)
        +fetch_live_videos(room_id)
        +fetch_live_streamers(area_id, pn)
        +bv_to_aid(bv_id)
    }
```

### Key Features
- Video operations (details, playback URLs, parts)
- User content (posts, collections, dynamics)
- Live streaming (room details, streams, streamers)
- Social features (comments, replies, danmaku)
- ID conversion (BV to AV)

### Implementation Details
The Bilibili Web Crawler:
1. Uses a different authentication mechanism (`w_rid`)
2. Supports Bilibili-specific features like danmaku (bullet comments)
3. Handles multiple video parts (episodes)
4. Provides live streaming area listings
5. Includes utilities for ID conversion

Sources: [crawlers/bilibili/web/web_crawler.py:56-435](). [crawlers/bilibili/web/models.py:5-38](). [crawlers/bilibili/web/utils.py:7-104]().

## Authentication and Security

Each platform requires specific security parameters and authentication mechanisms.

```mermaid
graph TD
    subgraph "Platform Authentication Mechanisms"
        TT["TikTok Authentication"]
        DY["Douyin Authentication"]
        BL["Bilibili Authentication"]
    end
    
    TT --> TTParams["msToken, ttwid, X-Bogus"]
    DY --> DYParams["msToken, ttwid, verify_fp, s_v_web_id, X-Bogus, A-Bogus"]
    BL --> BLParams["w_rid"]
    
    TokenManager --> msToken["msToken Generation"]
    TokenManager --> ttwid["ttwid Generation"]
    
    VerifyFpManager --> verify_fp["verify_fp Generation"]
    VerifyFpManager --> s_v_web_id["s_v_web_id Generation"]
    
    BogusManager --> xbogus["X-Bogus Generation"]
    BogusManager --> abogus["A-Bogus Generation"]
    
    WridManager --> wrid["w_rid Generation"]
    
    TTParams --> TokenManager
    TTParams --> BogusManager
    
    DYParams --> TokenManager
    DYParams --> BogusManager
    DYParams --> VerifyFpManager
    
    BLParams --> WridManager
```

### Security Parameters

| Platform | Parameter | Purpose | Generation Method |
|----------|-----------|---------|------------------|
| TikTok/Douyin | `msToken` | Session token | `TokenManager.gen_real_msToken()` |
| TikTok/Douyin | `ttwid` | Web ID cookie | `TokenManager.gen_ttwid()` |
| TikTok/Douyin | `X-Bogus` | Request signature | `BogusManager.xb_model_2_endpoint()` |
| Douyin | `verify_fp` | Verification fingerprint | `VerifyFpManager.gen_verify_fp()` |
| Douyin | `s_v_web_id` | Web ID variant | `VerifyFpManager.gen_s_v_web_id()` |
| Douyin | `A-Bogus` | Newer request signature | `BogusManager.ab_model_2_endpoint()` |
| Bilibili | `w_rid` | Request ID | `WridManager.wrid_model_endpoint()` |

Sources: [crawlers/tiktok/web/utils.py:36-200](). [crawlers/douyin/web/web_crawler.py:261-313](). [crawlers/bilibili/web/wrid.py:1-187](). [crawlers/bilibili/web/utils.py:52-74]().

## Integration with API Layer

The platform-specific crawlers are exposed through FastAPI routes that map to crawler methods.

```mermaid
graph TD
    subgraph "FastAPI Endpoints"
        HybridAPI["/api/hybrid"]
        DouyinAPI["/api/douyin/web"]
        TikTokAPI["/api/tiktok/web"]
        BilibiliAPI["/api/bilibili/web"]
    end
    
    subgraph "Platform Crawlers"
        HybridCrawler["HybridCrawler"]
        DouyinWebCrawler["DouyinWebCrawler"]
        TikTokWebCrawler["TikTokWebCrawler"]
        BilibiliWebCrawler["BilibiliWebCrawler"]
    end
    
    HybridAPI --> HybridCrawler
    DouyinAPI --> DouyinWebCrawler
    TikTokAPI --> TikTokWebCrawler
    BilibiliAPI --> BilibiliWebCrawler
    
    HybridCrawler --> DouyinWebCrawler
    HybridCrawler --> TikTokWebCrawler
    HybridCrawler --> BilibiliWebCrawler
    
    Client["API Client"] --> HybridAPI
    Client --> DouyinAPI
    Client --> TikTokAPI
    Client --> BilibiliAPI
```

### Example API Flow

When a client sends a request to fetch a Douyin video:

1. Client calls `/api/douyin/web/fetch_one_video?aweme_id=7372484719365098803`
2. API router in `app/api/endpoints/douyin_web.py` handles the request
3. Router calls `DouyinWebCrawler.fetch_one_video(aweme_id)`
4. Crawler generates necessary security parameters and sends request to Douyin API
5. Response is processed and returned to client

Sources: [app/api/endpoints/douyin_web.py:13-694]().

## Error Handling and Resilience

Platform-specific crawlers implement several strategies for robust operation:

1. **Retry Logic**: Transport configurations enable automatic request retries
   ```python
   transport = httpx.HTTPTransport(retries=5)
   ```

2. **Proxy Support**: Configuration allows proxies to avoid rate limits
   ```python
   proxies = {"http://": proxies_conf.get("http"), "https://": proxies_conf.get("https")}
   ```

3. **Fallback Mechanisms**: Graceful degradation when token generation fails
   ```python
   except Exception as e:
       logger.error("生成TikTok msToken API错误：{0}".format(e))
       logger.info("当前网络无法正常访问TikTok服务器，已经使用虚假msToken以继续运行。")
       return cls.gen_false_msToken()
   ```

4. **Custom Exceptions**: Platform-specific error handling
   ```python
   except httpx.HTTPStatusError as e:
       if response.status_code == 401:
           raise APIUnauthorizedError("参数验证失败...")
       elif response.status_code == 404:
           raise APINotFoundError("{0} 无法找到API端点")
   ```

Sources: [crawlers/tiktok/web/utils.py:69-108](). [crawlers/douyin/web/web_crawler.py:89-112]().

## Summary

The platform-specific crawlers form the foundation of the Douyin_TikTok_Download_API system, enabling uniform access to different social media platforms. Each crawler handles the unique requirements of its target platform while presenting a standardized interface to the higher-level components.

This architecture allows for:
- Clean separation of platform-specific code
- Consistent error handling across platforms
- Centralized management of authentication mechanisms
- Extensibility to support additional platforms
- Unified API exposure through FastAPI endpoints

---

# Page: Authentication and Security

# Authentication and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.yaml](config.yaml)
- [crawlers/douyin/web/abogus.py](crawlers/douyin/web/abogus.py)
- [crawlers/douyin/web/config.yaml](crawlers/douyin/web/config.yaml)
- [crawlers/douyin/web/models.py](crawlers/douyin/web/models.py)
- [crawlers/douyin/web/utils.py](crawlers/douyin/web/utils.py)
- [crawlers/tiktok/web/config.yaml](crawlers/tiktok/web/config.yaml)
- [crawlers/tiktok/web/models.py](crawlers/tiktok/web/models.py)
- [crawlers/tiktok/web/utils.py](crawlers/tiktok/web/utils.py)
- [crawlers/tiktok/web/web_crawler.py](crawlers/tiktok/web/web_crawler.py)

</details>



This page documents the authentication and security mechanisms used by the Douyin_TikTok_Download_API to interact with platform APIs. The system implements sophisticated security token management and request signing to bypass anti-scraping protections on Douyin, TikTok, and Bilibili platforms.

## Overview of Security Requirements

Each platform (Douyin, TikTok, Bilibili) implements various security measures to prevent unauthorized scraping. The API must generate and include several security parameters to successfully make requests.

```mermaid
flowchart TD
    subgraph "Authentication Flow"
        Request["Client Request"]
        TokenGen["Token Generation"]
        BogusGen["Security Parameter\nGeneration"]
        Headers["Headers Assembly"]
        APIRequest["Platform API Request"]
        Response["Response Processing"]
        
        Request --> TokenGen
        TokenGen --> BogusGen
        BogusGen --> Headers
        Headers --> APIRequest
        APIRequest --> Response
    end
```

Sources: [crawlers/douyin/web/utils.py:78-192](), [crawlers/tiktok/web/utils.py:36-200]()

## Security Parameters by Platform

Each platform requires different security parameters. Below is a breakdown of the key security tokens required for each platform:

### Douyin Security Parameters

| Parameter | Description | Generation Method |
|-----------|-------------|------------------|
| msToken | Session token | Generated via API call or locally |
| ttwid | Authentication token | Generated via API call |
| verifyFp/s_v_web_id | Verification fingerprint | Generated locally |
| X-Bogus | Request signature | Generated for each request using `XBogus` |
| A-Bogus | Request signature (newer) | Generated for each request using `ABogus` |
| Cookie | Session cookies | Stored in config files |

### TikTok Security Parameters

| Parameter | Description | Generation Method |
|-----------|-------------|------------------|
| msToken | Session token | Generated via API call or locally |
| ttwid | Authentication token | Generated via API call |
| X-Bogus | Request signature | Generated for each request using `XBogus` |
| Cookie | Session cookies | Stored in config files |

### Bilibili Security Parameters

| Parameter | Description | Generation Method |
|-----------|-------------|------------------|
| wrid | Request ID | Generated for API calls |
| Cookie | Session cookies | Stored in config files |

Sources: [crawlers/douyin/web/utils.py:78-234](), [crawlers/tiktok/web/utils.py:36-162](), [crawlers/douyin/web/config.yaml:1-43](), [crawlers/tiktok/web/config.yaml:1-30]()

## Security Architecture

The following diagram illustrates the architecture of the authentication and security subsystem:

```mermaid
graph TD
    subgraph "Security & Authentication Subsystem"
        Config["Configuration Files\nconfig.yaml"]
        
        subgraph "Token Managers"
            DouyinTM["DouyinTokenManager"]
            TikTokTM["TikTokTokenManager"]
        end
        
        subgraph "Security Parameter Generators"
            XBogus["XBogusManager"]
            ABogus["ABogusManager"]
            VerifyFp["VerifyFpManager"]
        end
        
        subgraph "Cookie Management"
            DouyinCookies["Douyin Cookies"]
            TikTokCookies["TikTok Cookies"]
            BilibiliCookies["Bilibili Cookies"]
        end
        
        subgraph "API Clients"
            BaseCrawler["BaseCrawler"]
            DouyinCrawler["DouyinWebCrawler"]
            TikTokCrawler["TikTokWebCrawler"]
            BilibiliCrawler["BilibiliWebCrawler"]
        end
        
        Config --> DouyinCookies
        Config --> TikTokCookies
        Config --> BilibiliCookies
        
        DouyinTM --> DouyinCrawler
        TikTokTM --> TikTokCrawler
        
        XBogus --> DouyinCrawler
        XBogus --> TikTokCrawler
        ABogus --> DouyinCrawler
        VerifyFp --> DouyinCrawler
        
        DouyinCookies --> DouyinCrawler
        TikTokCookies --> TikTokCrawler
        BilibiliCookies --> BilibiliCrawler
        
        BaseCrawler --> DouyinCrawler
        BaseCrawler --> TikTokCrawler
        BaseCrawler --> BilibiliCrawler
    end
```

Sources: [crawlers/douyin/web/utils.py:78-234](), [crawlers/tiktok/web/utils.py:36-162](), [crawlers/douyin/web/config.yaml:1-43](), [crawlers/tiktok/web/config.yaml:1-30]()

## Token Generation Process

The system uses different methods to generate security tokens:

```mermaid
sequenceDiagram
    participant Crawler as "Platform Crawler"
    participant TokenManager as "TokenManager"
    participant BogusManager as "BogusManager"
    participant PlatformAPI as "Platform API"
    
    Crawler->>TokenManager: Request tokens (msToken, ttwid, etc.)
    
    alt Real Token Generation
        TokenManager->>PlatformAPI: Make token generation request
        PlatformAPI-->>TokenManager: Return real token
        TokenManager-->>Crawler: Return real token
    else Fallback Generation
        TokenManager->>TokenManager: Generate fake token locally
        TokenManager-->>Crawler: Return fake token
    end
    
    Crawler->>BogusManager: Generate X-Bogus/A-Bogus
    BogusManager-->>Crawler: Return Bogus parameter
    
    Crawler->>PlatformAPI: Make API request with tokens & Bogus
    PlatformAPI-->>Crawler: Return API response
```

Sources: [crawlers/douyin/web/utils.py:86-156](), [crawlers/tiktok/web/utils.py:47-109]()

## Cookie Management

The system stores and manages cookies in configuration files:

```mermaid
graph TD
    subgraph "Cookie Management Flow"
        ConfigFile["config.yaml files"]
        
        subgraph "Cookie Storage"
            DouyinConfig["Douyin Cookies in config.yaml"]
            TikTokConfig["TikTok Cookies in config.yaml"]
            BilibiliConfig["Bilibili Cookies in config.yaml"]
        end
        
        Crawler["Crawler Initialization"]
        Headers["Request Headers"]
        APIRequest["Platform API Request"]
        
        ConfigFile --> DouyinConfig
        ConfigFile --> TikTokConfig
        ConfigFile --> BilibiliConfig
        
        DouyinConfig --> Crawler
        TikTokConfig --> Crawler
        BilibiliConfig --> Crawler
        
        Crawler --> Headers
        Headers --> APIRequest
    end
```

Sources: [crawlers/douyin/web/config.yaml:1-43](), [crawlers/tiktok/web/config.yaml:1-30]()

### Douyin Cookie Configuration

The Douyin crawler requires a complex set of cookies stored in the configuration file. These cookies are used to authenticate with the Douyin API. Here's an example of the cookie configuration from [crawlers/douyin/web/config.yaml:11]():

```
Cookie: __ac_nonce=067d687ac00d70af16eab; __ac_signature=_02B4Z6wo00f018O6kmgA...
```

### TikTok Cookie Configuration

Similarly, the TikTok crawler uses cookies stored in its configuration file [crawlers/tiktok/web/config.yaml:8]():

```
Cookie: tt_csrf_token=bwnaRGd9-B-0ce8ntqw9jtGzAdvzTRKNpBl0; ak_bmsc=75A1956756DE...
```

## Security Parameter Generation

### X-Bogus Generation

The `BogusManager` class is responsible for generating X-Bogus parameters for API requests. X-Bogus is a crucial security parameter required by both Douyin and TikTok APIs.

```mermaid
graph TD
    subgraph "X-Bogus Generation Flow"
        URL["API Endpoint URL"]
        Params["Request Parameters"]
        UserAgent["User-Agent"]
        
        BogusManager["BogusManager"]
        XBogus["XBogus Algorithm"]
        
        FinalURL["Signed URL with X-Bogus"]
        
        URL --> BogusManager
        Params --> BogusManager
        UserAgent --> BogusManager
        
        BogusManager --> XBogus
        XBogus --> FinalURL
    end
```

Sources: [crawlers/douyin/web/utils.py:236-267](), [crawlers/tiktok/web/utils.py:203-240]()

### A-Bogus Generation

For newer Douyin API endpoints, A-Bogus is required. The system implements this in `ABogus` class:

```mermaid
graph TD
    subgraph "A-Bogus Generation Flow"
        Params["Request Parameters"]
        UserAgent["User-Agent"]
        
        ABogusManager["ABogusManager"]
        ABogus["ABogus Algorithm"]
        
        EncodedABogus["URL-encoded A-Bogus"]
        
        Params --> ABogusManager
        UserAgent --> ABogusManager
        
        ABogusManager --> ABogus
        ABogus --> EncodedABogus
    end
```

Sources: [crawlers/douyin/web/utils.py:292-304](), [crawlers/douyin/web/abogus.py:1-635]()

## Request Flow with Authentication

The complete request flow, including authentication and security parameters:

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "API Router"
    participant Crawler as "Platform Crawler"
    participant TokenMgr as "TokenManager"
    participant BogusMgr as "BogusManager"
    participant Platform as "Platform API"
    
    Client->>API: Request (e.g., /api/douyin/web/video_data)
    API->>Crawler: Forward request
    
    Crawler->>TokenMgr: Get msToken
    TokenMgr-->>Crawler: Return msToken
    
    Crawler->>TokenMgr: Get ttwid (if needed)
    TokenMgr-->>Crawler: Return ttwid
    
    Crawler->>BogusMgr: Generate X-Bogus or A-Bogus
    BogusMgr-->>Crawler: Return Bogus parameter
    
    Crawler->>Crawler: Assemble request with security tokens
    Crawler->>Platform: Make API request
    Platform-->>Crawler: Return API response
    Crawler-->>API: Process and format response
    API-->>Client: Return formatted response
```

Sources: [crawlers/tiktok/web/web_crawler.py:99-114](), [crawlers/douyin/web/utils.py:86-156](), [crawlers/tiktok/web/utils.py:47-109]()

## Implementation Details

### TokenManager Implementation

Both Douyin and TikTok modules have their own TokenManager classes that generate security tokens:

1. **Douyin TokenManager** [crawlers/douyin/web/utils.py:78-156]():
   - Generates `msToken` via API call or locally
   - Generates `ttwid` via API call
   - Handles proxy configuration

2. **TikTok TokenManager** [crawlers/tiktok/web/utils.py:36-162]():
   - Generates `msToken` via API call or locally
   - Generates `ttwid` via API call
   - Generates `odin_tt` via API call

### BogusManager Implementation

The BogusManager classes generate security signatures for API requests:

1. **Douyin BogusManager** [crawlers/douyin/web/utils.py:236-304]():
   - Generates `X-Bogus` parameters
   - Generates `A-Bogus` parameters

2. **TikTok BogusManager** [crawlers/tiktok/web/utils.py:203-240]():
   - Generates `X-Bogus` parameters for TikTok requests

### Request Model Examples

The system uses Pydantic models to structure API requests with security parameters:

1. **Douyin Request Models** [crawlers/douyin/web/models.py:7-43]():
```python
class BaseRequestModel(BaseModel):
    device_platform: str = "webapp"
    aid: str = "6383"
    # ... other parameters
    msToken: str = TokenManager.gen_real_msToken()
```

2. **TikTok Request Models** [crawlers/tiktok/web/models.py:10-45]():
```python
class BaseRequestModel(BaseModel):
    WebIdLastTime: str = str(get_timestamp("sec"))
    aid: str = "1988"
    # ... other parameters
    msToken: str = TokenManager.gen_real_msToken()
```

## Error Handling and Fallbacks

When token generation fails (e.g., due to network issues or API changes), the system provides fallback mechanisms:

1. **Fake Token Generation**:
   - If real `msToken` generation fails, the system generates a fake token [crawlers/douyin/web/utils.py:147-156]()
   - Similar fallback exists for TikTok [crawlers/tiktok/web/utils.py:102-114]()

2. **Error Handling**:
   - The code includes error handling for API connection issues
   - It can detect when authentication fails, allowing for recovery or reporting

## Configuration and Setup

To configure authentication and security:

1. **Update Cookie Values**:
   - Douyin cookies in [crawlers/douyin/web/config.yaml:11]()
   - TikTok cookies in [crawlers/tiktok/web/config.yaml:8]()

2. **Configure Proxies**:
   - Set up proxies in each platform's config file to avoid IP bans
   - Different regions may require different proxy configurations

## Security Considerations

1. **Cookie Freshness**:
   - Cookies may expire and need regular updating
   - Failed requests may indicate expired cookies

2. **Security Parameter Updates**:
   - Platforms regularly update their security algorithms
   - The `X-Bogus` and `A-Bogus` generation may need updates if platforms change their verification methods

3. **Regional Restrictions**:
   - Some APIs may be geographically restricted
   - Using appropriate proxies can bypass these restrictions

## Integration with Crawler System

For more information about how the authentication and security system integrates with the overall crawler architecture, see [Crawler System](#4) and [Platform-Specific Crawlers](#4.2).

---

# Page: Web Interface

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

# Page: Interface Features

# Interface Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Procfile](Procfile)
- [README.md](README.md)
- [Screenshots/api_image_result.png](Screenshots/api_image_result.png)
- [Screenshots/api_video_result.png](Screenshots/api_video_result.png)
- [Screenshots/home.png](Screenshots/home.png)
- [Screenshots/home_en.png](Screenshots/home_en.png)
- [Screenshots/multi_results.png](Screenshots/multi_results.png)
- [Screenshots/multi_results_en.png](Screenshots/multi_results_en.png)
- [Screenshots/single_result.png](Screenshots/single_result.png)
- [Screenshots/single_result_en.png](Screenshots/single_result_en.png)
- [Screenshots/tiktok_API.png](Screenshots/tiktok_API.png)
- [app/main.py](app/main.py)
- [app/web/app.py](app/web/app.py)
- [app/web/views/ParseVideo.py](app/web/views/ParseVideo.py)
- [crawlers/utils/logger.py](crawlers/utils/logger.py)

</details>



This page documents the web-based user interface features of the Douyin_TikTok_Download_API system, implemented using PyWebIO. This interface provides a user-friendly way to access the API functionality directly in a browser, without needing to make API calls programmatically. For information about the API endpoints themselves, see [API Reference](#3).

## Overview of the Web Interface

The Douyin_TikTok_Download_API provides a web interface that allows users to interact with the system's capabilities through a browser. Built using PyWebIO, the interface offers a straightforward way to parse and download content from platforms including Douyin, TikTok, and Bilibili without requiring technical knowledge of API usage.

```mermaid
flowchart TD
    subgraph "Web Interface Overview"
        User[["User"]] --> WebUI["PyWebIO Web Interface"]
        WebUI --> HybridParser["Hybrid Parser"]
        HybridParser --> DouyinCrawler["Douyin Crawler"]
        HybridParser --> TikTokCrawler["TikTok Crawler"]
        HybridParser --> BilibiliCrawler["Bilibili Crawler"]
        
        DouyinCrawler --> Results["Results Display"]
        TikTokCrawler --> Results
        BilibiliCrawler --> Results
        
        Results --> VideoPreview["Video/Image Preview"]
        Results --> Metadata["Metadata Table"]
        Results --> DownloadLinks["Download Links"]
        Results --> APILinks["API Links"]
    end
```

Sources: `app/main.py`, `app/web/views/ParseVideo.py`, `README.md`

## Key Interface Features

The web interface provides several core features accessible through a simple user interface:

1. **URL Parsing**: Process URLs from Douyin, TikTok, and Bilibili to extract video/image data
2. **Batch Processing**: Parse multiple URLs at once
3. **Mixed Platform Support**: Process URLs from different platforms in a single batch
4. **No-Watermark Downloads**: Access content without platform watermarks
5. **Metadata Display**: View detailed information about the content
6. **API Integration**: Direct links to API endpoints for the parsed content
7. **Bilingual Support**: Interface available in both Chinese and English

```mermaid
flowchart LR
    subgraph "Interface Features"
        direction TB
        Input["URL Input"] --> Parsing["URL Parsing"]
        Parsing --> Processing["Processing Engine"]
        Processing --> Results["Results Display"]
        
        Results --> VideoPreview["Video Preview"]
        Results --> ImageGallery["Image Gallery"]
        Results --> MetadataTable["Metadata Table"]
        Results --> DownloadOptions["Download Options"]
        Results --> APILinks["API Endpoint Links"]
        
        Statistics["Processing Statistics"] --- Results
    end
```

Sources: `app/web/views/ParseVideo.py`, `README.md`

## Input Handling

The interface supports a variety of input formats, making it flexible for users to paste content in different ways.

### Supported URL Formats

* Douyin share codes (from app)
* Douyin short URLs
* Douyin standard web URLs
* Douyin discovery page URLs
* TikTok short URLs
* TikTok standard web URLs
* Batch input of mixed URLs (no separator needed)

### URL Validation

The interface validates input URLs to ensure they can be processed correctly. When URLs are submitted, the system:

1. Extracts all valid URLs from the input text
2. Checks for the maximum allowed number of URLs to process
3. Provides feedback on validation issues

```mermaid
flowchart TD
    subgraph "URL Validation Process"
        Input["User Input"] --> Extract["Extract URLs"]
        Extract --> ValidCheck["valid_check()"]
        ValidCheck --> CountCheck["Check URL Count"]
        
        CountCheck -->|Valid| Process["Process URLs"]
        CountCheck -->|Too Many URLs| Warn["Display Warning"]
        ValidCheck -->|No URLs Found| Error["Display Error"]
    end
```

Sources: `app/web/views/ParseVideo.py:22-38`, `README.md:263-312`

## Content Processing Workflow

When a user submits URLs for processing, the interface follows this workflow:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "WebUI (ParseVideo)"
    participant Hybrid as "HybridCrawler"
    participant Platforms as "Platform Crawlers"
    participant Display as "Results Display"
    
    User->>WebUI: Submit URLs
    WebUI->>WebUI: Extract and validate URLs
    WebUI->>Hybrid: Process each URL
    
    loop For each URL
        Hybrid->>Platforms: Route to appropriate crawler
        Platforms->>Hybrid: Return processed data
        Hybrid->>WebUI: Return formatted data
        WebUI->>Display: Show result for current URL
    end
    
    WebUI->>Display: Show overall statistics
```

Sources: `app/web/views/ParseVideo.py:76-239`, `app/main.py:142-144`

## Results Display

The web interface presents processed content in a structured format that includes different elements depending on whether the content is a video or image collection.

### For Videos

* Video preview player (no watermark version)
* Video metadata (platform, ID, description, author)
* Direct links to watermarked version
* Direct links to no-watermark version
* Download links (with and without watermark)
* Links to API endpoints for the video

### For Images

* Image previews 
* Image collection metadata
* Direct links to each image
* Download links for image collection (ZIP format)
* Links to API endpoints for the images

```mermaid
flowchart TD
    subgraph "Results Display Components"
        direction LR
        Results["Results Container"]
        
        Results --> VideoResult["Video Result"]
        Results --> ImageResult["Image Collection Result"]
        
        VideoResult --> VideoPreview["Video Preview Player"]
        VideoResult --> VideoMetadata["Video Metadata Table"]
        VideoResult --> VideoLinks["Video URLs Table"]
        VideoResult --> VideoDownload["Download Links"]
        VideoResult --> VideoAPI["API Links"]
        
        ImageResult --> ImagePreviews["Image Previews"]
        ImageResult --> ImageMetadata["Image Metadata Table"]
        ImageResult --> ImageLinks["Direct Image URLs"]
        ImageResult --> ImageDownload["ZIP Download Links"]
        ImageResult --> ImageAPI["API Links"]
    end
```

Sources: `app/web/views/ParseVideo.py:123-188`, `Screenshots/single_result.png`, `Screenshots/multi_results.png`, `Screenshots/multi_results_en.png`

## Processing Statistics

After processing all submitted URLs, the interface displays comprehensive statistics:

* Success count
* Failure count
* Total URLs processed
* List of successful URLs
* List of failed URLs
* Complete list of input URLs
* Processing time (in seconds)

A "Back to top" button and a "Try again" link are provided for navigation convenience after viewing results.

Sources: `app/web/views/ParseVideo.py:202-238`

## Batch Processing Capabilities

One of the key features of the web interface is its ability to handle multiple URLs simultaneously. The batch processing functionality:

1. Processes each URL sequentially
2. Shows progress updates
3. Maintains individual result displays for each URL
4. Provides overall statistics upon completion

```mermaid
flowchart TD
    subgraph "Batch Processing Flow"
        Input["Batch URL Input"] --> Extraction["URL Extraction"]
        Extraction --> Validation["URL Validation"]
        Validation --> Processing["Sequential Processing"]
        
        Processing --> URL1["Process URL 1"]
        Processing --> URL2["Process URL 2"]
        Processing --> URLn["Process URL n"]
        
        URL1 --> Display1["Display Result 1"]
        URL2 --> Display2["Display Result 2"]
        URLn --> Displayn["Display Result n"]
        
        Display1 --> Stats["Summary Statistics"]
        Display2 --> Stats
        Displayn --> Stats
    end
```

Sources: `app/web/views/ParseVideo.py:106-201`, `README.md:303-312`

## Error Handling

The interface provides detailed error information when processing fails:

1. Error messages explaining the issue
2. The problematic URL
3. Possible reasons for the error
4. Suggestions for resolving common issues
5. Links to get further help

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        Error["Error Detection"] --> Display["Error Display"]
        Display --> Reason["Error Reason"]
        Display --> InputValue["Problematic URL"]
        Display --> PossibleCauses["Possible Causes List"]
        Display --> HelpResources["Help Resources"]
    end
```

Sources: `app/web/views/ParseVideo.py:41-73`

## Language Support

The interface supports both Chinese and English languages, using the `ViewsUtils.t()` function to provide translations for interface elements. This ensures accessibility for both Chinese and English-speaking users.

For each UI element, the function provides appropriate text based on the detected or selected language:

```
ViewsUtils.t('中文文本', 'English text')
```

Sources: `app/web/views/ParseVideo.py`, `Screenshots/home.png`, `Screenshots/multi_results_en.png`

## Technical Implementation

The web interface is implemented using PyWebIO and integrated with FastAPI in the main application.

### Integration with Main Application

The web interface is mounted at the root path ("/") in the main FastAPI application:

```mermaid
flowchart TD
    subgraph "Web UI Integration"
        Config["config.yaml"] -->|"Web:PyWebIO_Enable=true"| MainApp["FastAPI Main App"]
        MainApp -->|"app.mount('/', webapp)"| WebUI["PyWebIO Web App"]
        WebUI -->|"lambda: MainView().main_view()"| MainView["MainView Class"]
        MainView --> ParseVideo["ParseVideo Module"]
    end
```

The integration code in the main application:

```python
# PyWebIO APP
if config['Web']['PyWebIO_Enable']:
    webapp = asgi_app(lambda: MainView().main_view())
    app.mount("/", webapp)
```

Sources: `app/main.py:142-144`

### ParseVideo Implementation

The core of the video parsing interface is implemented in the `ParseVideo.py` file, which contains:

1. `valid_check()`: Validates user input
2. `error_do()`: Displays error information
3. `parse_video()`: Main function to process URLs and display results

This module uses the HybridCrawler to process URLs, which automatically determines the appropriate platform-specific crawler to use based on the URL format.

Sources: `app/web/views/ParseVideo.py`

## Visual Examples

The web interface presents a user-friendly way to interact with the API's functionality, as shown in these examples:

1. Home page with input field for URLs
2. Results page showing video playback and download options
3. Multiple results display for batch processing
4. Error messages for failed processing

The interface layout is clean and functional, focusing on presenting the processed content and relevant metadata in an organized manner.

Sources: `Screenshots/home.png`, `Screenshots/single_result.png`, `Screenshots/multi_results.png`, `Screenshots/multi_results_en.png`

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app/main.py](app/main.py)

</details>



This guide explains how to use the web interface component of the Douyin_TikTok_Download_API system. The web interface provides an accessible way to interact with the system's core functionality without requiring direct API calls. For API usage information, please refer to [API Reference](#3).

## Web Interface Overview

The Douyin_TikTok_Download_API provides a user-friendly web interface built with PyWebIO that allows you to quickly parse and download videos from Douyin, TikTok, and Bilibili platforms. The web interface acts as a frontend to the system's API endpoints.

```mermaid
flowchart TD
    User["User"]
    WebUI["PyWebIO Web Interface"]
    API["FastAPI Endpoints"]
    Hybrid["Hybrid Crawler"]
    
    User -->|"Accesses via browser"| WebUI
    WebUI -->|"Makes requests to"| API
    API -->|"Uses"| Hybrid
    Hybrid -->|"Fetches data from"| PlatformAPIs["Platform APIs\n(Douyin/TikTok/Bilibili)"]
    
    subgraph "Web Interface Component"
        WebUI
    end
    
    subgraph "Backend Services"
        API
        Hybrid
    end
```

Sources: [app/main.py:141-144](), [README.md:128-130]()

## Accessing the Web Interface

The web interface is mounted at the root path of the application. When you deploy the Douyin_TikTok_Download_API, you can access the web interface through your browser by navigating to the base URL where the application is hosted.

### Default Access URLs

| Deployment Method | Access URL |
|-------------------|------------|
| Local Deployment | `http://localhost:80/` |
| Remote Deployment | `http://your-server-address/` |
| Demo Site | `https://douyin.wtf/` |

Sources: [app/main.py:142-144](), [README.md:112]()

## Basic Usage

The web interface allows you to input URLs from Douyin, TikTok, or Bilibili and process them to obtain download links and other information.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "PyWebIO Web Interface"
    participant API as "FastAPI Endpoints"
    participant Crawler as "Hybrid Crawler"
    
    User->>WebUI: Enter video URL(s)
    WebUI->>API: Submit URL(s) for processing
    API->>Crawler: Process URLs through hybrid parsing
    Crawler-->>API: Return processed data
    API-->>WebUI: Return formatted results
    WebUI-->>User: Display parsing results
    User->>WebUI: Request download
    WebUI->>API: Forward download request
    API-->>WebUI: Return download link/content
    WebUI-->>User: Provide download option
```

Sources: [README.md:61-72]()

### Step 1: Input URLs

1. Navigate to the web interface using your browser
2. Paste the URL(s) you want to process into the input field
3. You can enter multiple URLs - the system supports batch processing

The interface accepts various URL formats from different platforms:

| Platform | Accepted URL Formats |
|----------|---------------------|
| Douyin | - Share commands (e.g., `7.43 pda:/ ...`)<br>- Short URLs (e.g., `https://v.douyin.com/L5pbfdP/`)<br>- Standard web URLs (e.g., `https://www.douyin.com/video/6914948781100338440`) |
| TikTok | - Short URLs (e.g., `https://www.tiktok.com/t/ZTR9nDNWq/`)<br>- Standard web URLs (e.g., `https://www.tiktok.com/@evil0ctal/video/7156033831819037994`) |
| Bilibili | - Video URLs (format varies) |

Sources: [README.md:263-312]()

### Step 2: Process URLs

After entering the URL(s), submit them for processing. The system will:

1. Detect the platform (Douyin, TikTok, or Bilibili)
2. Route the request to the appropriate crawler
3. Fetch data from the platform's API
4. Process and return the results

### Step 3: View Results

The web interface will display the processed results, which typically include:

- Video/image information
- Creator details
- Download links for the content without watermarks
- Additional metadata about the content

### Step 4: Download Content

From the results page, you can download the content by:

1. Using the provided download links
2. Right-clicking on videos/images and selecting "Save as..."

Note: The demo site has disabled the online download functionality to prevent server overload. On your own deployment, this feature will be available if enabled in the configuration.

Sources: [README.md:338]()

## Batch Processing

One of the key features of the web interface is the ability to process multiple URLs at once.

```mermaid
flowchart LR
    Input["URL Input"]
    Parser["URL Parser"]
    BatchProcessor["Batch Processor"]
    Results["Results Display"]
    
    Input -->|"Multiple URLs"| Parser
    Parser -->|"Identified URLs"| BatchProcessor
    BatchProcessor -->|"Processed Results"| Results
    
    subgraph "Processing Steps"
        direction TB
        p1["Platform Detection"]
        p2["API Request Generation"]
        p3["Data Extraction"]
        p4["Result Formatting"]
        
        p1 --> p2 --> p3 --> p4
    end
    
    BatchProcessor -.->|"For each URL"| Processing
```

To use the batch processing feature:

1. Enter multiple URLs in the input field, each on a new line or separated by spaces
2. Submit the URLs for processing
3. The system will process each URL and display all results on a single page

Sources: [README.md:303-312]()

## Language Support

The web interface supports both Chinese and English languages. You can switch between languages using the language selector on the interface.

Sources: [README.md:8](), [README.md:489-496]()

## Configuration

The web interface behavior can be configured through the `config.yaml` file. Important configuration options include:

- Enabling/disabling the PyWebIO interface
- Setting up host IP and port
- Language preferences

To modify the configuration:

1. Locate the main `config.yaml` file in the project root directory
2. Edit the relevant settings under the `Web` section
3. Restart the application for changes to take effect

Sources: [app/main.py:53-56](), [app/main.py:142-144]()

## Troubleshooting Common Issues

### URLs Not Being Processed

If your URLs are not being processed correctly:

1. Ensure you're using a supported URL format
2. Check if the platform's API is accessible from your deployment location
3. Verify that your configuration has valid cookies for the platform

### Download Links Not Working

If download links are not functional:

1. For TikTok videos, use the `/api/download` endpoint rather than direct links
2. Ensure your deployment has proper access to the platform
3. Check if cookies in the configuration file are up to date

### Cookie-Related Issues

The system requires valid cookies to access platform data:

1. You may need to manually obtain and update cookies in the configuration files
2. For Douyin, update cookies in `crawlers/douyin/web/config.yaml`
3. For TikTok, update cookies in `crawlers/tiktok/web/config.yaml`

Sources: [README.md:334-337]()

## Recommended Usage Patterns

For optimal experience with the web interface:

1. Process URLs in batches of reasonable size (10-20 URLs at once)
2. When using from regions with limited access to certain platforms, consider using a VPN
3. Regularly update platform cookies for reliable performance
4. Deploy the application in regions that have good connectivity to the target platforms (US servers work well for TikTok)

Sources: [README.md:345-346]()

---

# Page: Deployment Options

# Deployment Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [docker-compose.yml](docker-compose.yml)
- [start.py](start.py)
- [start.sh](start.sh)

</details>



This page documents the various methods to deploy the Douyin_TikTok_Download_API service to make it available for use. For information about system configuration after deployment, see [Configuration](#2.3). For API reference documentation, see [API Reference](#3).

## Overview of Deployment Methods

The Douyin_TikTok_Download_API system can be deployed in multiple ways, each with its own advantages for different use cases:

| Deployment Method | Advantages | Recommended For |
|-------------------|------------|-----------------|
| Linux Service     | Full system integration, automatic startup | Production environments, dedicated servers |
| Docker Container  | Environment isolation, easy setup | Development, testing, cross-platform deployment |
| Docker Compose    | Multiple container management, simplified configuration | Complex deployments with additional services |

```mermaid
flowchart TD
    subgraph "Deployment Options"
        Linux["Linux Service Deployment"]
        Docker["Docker Container Deployment"]
        DockerCompose["Docker Compose Deployment"]
    end
    
    User["User/Developer"] --> Linux
    User --> Docker
    User --> DockerCompose
    
    Linux --> LinuxSetup["Install dependencies, \n create service file, \n enable service"]
    Docker --> DockerSetup["Pull image, \n run container"]
    DockerCompose --> ComposeSetup["Configure docker-compose.yml, \n run docker-compose up"]
    
    LinuxSetup --> Service["System Service: \n Douyin_TikTok_Download_API.service"]
    DockerSetup --> Container["Docker Container: \n evil0ctal/douyin_tiktok_download_api"]
    ComposeSetup --> ComposeService["Compose Service: \n douyin_tiktok_download_api"]
    
    Service --> Application["Running Application"]
    Container --> Application
    ComposeService --> Application
    
    Application --> API["FastAPI Endpoints \n (/api/...)"]
    Application --> WebUI["PyWebIO Web Interface \n (/)"]
```

Sources: [bash/install.sh](), [Dockerfile](), [docker-compose.yml](), [daemon/Douyin_TikTok_Download_API.service]()

## Prerequisites for All Deployment Methods

Before deploying the system, ensure you have:

1. A server or machine with internet access
2. Proper network connectivity to access Douyin and TikTok services
   - Preferably deploy on servers located in regions with access to these services
   - Using US-based servers is recommended to avoid regional restrictions

Additionally, you'll need to prepare:

- **Cookies and authentication**: Required for accessing Douyin and TikTok APIs
  - You'll need to replace the default cookie values in configuration files after deployment
  - See [Configuration](#2.3) page for more details on cookie setup

Sources: [README.md:331-342]()

## Linux Service Deployment

This method uses a bash script to automate the installation process and set up the application as a system service.

### Step 1: Download and Run Installation Script

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh && sudo bash install.sh
```

The installation script performs the following operations:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "install.sh"
    participant System as "Linux System"
    participant Git as "Git Repository"
    participant Python as "Python Environment"
    participant SystemD as "Systemd Service"
    
    User->>Script: Execute script
    Script->>System: Update package lists
    Script->>System: Install dependencies<br>(git, python3, pip3, venv)
    Script->>System: Create directory structure<br>(/www/wwwroot)
    Script->>Git: Clone repository
    Script->>Python: Create virtual environment
    Script->>Python: Activate virtual environment
    Script->>Python: Install pip dependencies
    Script->>SystemD: Copy service file to<br>/etc/systemd/system/
    Script->>SystemD: Enable service
    Script->>SystemD: Start service
    Script-->>User: Display completion message
```

Sources: [bash/install.sh:1-62]()

### Step 2: Service Management

After installation, you can control the service using systemd commands:

| Operation | Command |
|-----------|---------|
| Start service | `sudo systemctl start Douyin_TikTok_Download_API.service` |
| Stop service | `sudo systemctl stop Douyin_TikTok_Download_API.service` |
| Enable at boot | `sudo systemctl enable Douyin_TikTok_Download_API.service` |
| Disable at boot | `sudo systemctl disable Douyin_TikTok_Download_API.service` |
| Check status | `sudo systemctl status Douyin_TikTok_Download_API.service` |
| Restart service | `sudo systemctl restart Douyin_TikTok_Download_API.service` |

### Step 3: Updating the Application

To update the application to the latest version:

```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```

The update script will:
1. Pull the latest changes from GitHub
2. Update dependencies if needed
3. Restart the service to apply changes

Sources: [bash/update.sh:1-32](), [README.md:365-380]()

## Docker Deployment

Docker deployment offers an isolated environment and simpler setup process.

### Step 1: Pull the Docker Image

```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

### Step 2: Run the Docker Container

```bash
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

Command options explained:
- `-d`: Run container in detached mode (background)
- `--name douyin_tiktok_api`: Name the container
- `-p 80:80`: Map host port 80 to container port 80

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        Pull["Pull Image: \n docker pull evil0ctal/douyin_tiktok_download_api"]
        Run["Run Container: \n docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api"]
        Verify["Verify Container: \n docker ps"]
    end
    
    Pull --> Run
    Run --> Verify
    
    subgraph "Docker Container Internals"
        Container["Container: douyin_tiktok_api"]
        Entrypoint["Entrypoint: start.sh"]
        App["Python Application: start.py"]
        Services["FastAPI + PyWebIO Services"]
    end
    
    Container --> Entrypoint
    Entrypoint --> App
    App --> Services
    
    Client["Web Client"] --> |"HTTP Port 80"| Services
```

Sources: [Dockerfile:1-27](), [start.sh:1-4](), [README.md:394-408]()

### Step 3: Container Management

Common Docker container management commands:

| Operation | Command |
|-----------|---------|
| Check running containers | `docker ps` |
| Stop container | `docker stop douyin_tiktok_api` |
| Start container | `docker start douyin_tiktok_api` |
| Remove container | `docker rm douyin_tiktok_api` |
| View container logs | `docker logs douyin_tiktok_api` |

### Step 4: Advanced Docker Configuration

For more advanced deployments, you can use volume mounts to persist configuration:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -v /path/to/douyin_config:/app/crawlers/douyin/web \
  -v /path/to/tiktok_web_config:/app/crawlers/tiktok/web \
  -v /path/to/tiktok_app_config:/app/crawlers/tiktok/app \
  evil0ctal/douyin_tiktok_download_api
```

This allows you to modify configuration files without rebuilding the container.

Sources: [README.md:430-443]()

## Docker Compose Deployment

Docker Compose provides a way to define and run multi-container Docker applications.

### Step 1: Create docker-compose.yml

Create a file named `docker-compose.yml` with the following content:

```yaml
version: "3.9"
services:
  douyin_tiktok_download_api:
    image: evil0ctal/douyin_tiktok_download_api
    network_mode: host
    container_name: douyin_tiktok_download_api
    restart: always
    volumes:
      - ./douyin_tiktok_download_api/douyin_web/config.yaml:/app/crawlers/douyin/web/config.yaml
      - ./douyin_tiktok_download_api/tiktok_web/config.yaml:/app/crawlers/tiktok/web/config.yaml
      - ./douyin_tiktok_download_api/tiktok_app/config.yaml:/app/crawlers/tiktok/app/config.yaml
    environment:
      TZ: Asia/Shanghai
      PUID: 1026
      PGID: 100
    privileged: true
```

### Step 2: Create Configuration Directories

Before starting, create the necessary directory structure for configuration files:

```bash
mkdir -p ./douyin_tiktok_download_api/douyin_web/
mkdir -p ./douyin_tiktok_download_api/tiktok_web/
mkdir -p ./douyin_tiktok_download_api/tiktok_app/
```

### Step 3: Run Docker Compose

```bash
docker-compose up -d
```

To stop the services:

```bash
docker-compose down
```

Sources: [docker-compose.yml:1-18]()

## Application Structure and Connections

Understanding how the application components connect is helpful for deployment troubleshooting:

```mermaid
graph TD
    subgraph "Douyin_TikTok_Download_API System"
        Main["start.py - Main Entry Point"]
        AppMain["app/main.py - FastAPI App"]
        APIRouter["app/api/router.py - API Routes"]
        PyWebIO["app/web/app.py - Web Interface"]
        Config["config.yaml - Main Configuration"]
        
        subgraph "Platform Configurations"
            DouyinConfig["crawlers/douyin/web/config.yaml"]
            TikTokWebConfig["crawlers/tiktok/web/config.yaml"]
            TikTokAppConfig["crawlers/tiktok/app/config.yaml"]
        end
    end
    
    Main --> AppMain
    AppMain --> APIRouter
    AppMain --> PyWebIO
    AppMain --> Config
    APIRouter --> DouyinConfig
    APIRouter --> TikTokWebConfig
    APIRouter --> TikTokAppConfig
    
    External["External Systems (Browser/Client)"] --> |"HTTP/PORT 80"| Main
```

Sources: [app/main.py:36-147](), [start.py:36-41]()

## Post-Deployment Steps

After successful deployment, regardless of the method chosen:

1. **Verify the installation**: Access the API documentation at `http://your-server-ip/docs`
2. **Configure cookies**: Update the cookie values in the platform configuration files
   - `/crawlers/douyin/web/config.yaml`
   - `/crawlers/tiktok/web/config.yaml`
   - `/crawlers/tiktok/app/config.yaml`
3. **Restart the service**: Apply changes by restarting the service or container

Sources: [README.md:331-342]()

## Deployment Recommendations

For production environments:
- Use Docker deployment for better isolation and easier updates
- Set up a reverse proxy (like Nginx) for SSL termination and additional security
- Deploy in a region with good access to TikTok and Douyin services (US-based servers recommended)
- Implement proper monitoring and logging for the service

For development environments:
- The Linux service deployment is simpler for debugging
- Use Docker with volume mounts for configuration files to test changes quickly

Sources: [README.md:346-348]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [app/main.py](app/main.py)
- [docker-compose.yml](docker-compose.yml)
- [start.py](start.py)

</details>



This document details how to deploy the Douyin_TikTok_Download_API using Docker containerization. Docker provides an isolated, consistent environment for running the API without managing system-specific dependencies or Python environments. For information about deploying as a Linux service instead, see [Linux Service Deployment](#6.2).

## Overview

Docker deployment offers significant advantages for the Douyin_TikTok_Download_API:

- Pre-configured environment with all dependencies
- Consistent operation across different operating systems
- Simple update process
- Isolation from host system resources

The Docker image contains all necessary components including FastAPI application, crawler system, and the PyWebIO web interface.

Sources: [Dockerfile:1-26](), [README.md:382-385]()

## Container Architecture

```mermaid
graph TD
    Client(["Client"]) --> |"HTTP Requests"| Container
    
    subgraph Container["Docker Container"]
        MainApp["app.main:app"] --> WebUI["PyWebIO Interface"]
        MainApp --> APIRouter["API Router (/api)"]
        
        APIRouter --> HybridAPI["/hybrid"]
        APIRouter --> DouyinWebAPI["/douyin/web"]
        APIRouter --> TikTokWebAPI["/tiktok/web"]
        APIRouter --> TikTokAppAPI["/tiktok/app"]
        APIRouter --> BilibiliAPI["/bilibili/web"]
        APIRouter --> DownloadAPI["/download"]
        
        HybridAPI --> HybridCrawler["crawlers.hybrid.crawler"]
        DouyinWebAPI --> DouyinWebCrawler["crawlers.douyin.web.crawler"]
        TikTokWebAPI --> TikTokWebCrawler["crawlers.tiktok.web.crawler"]
        TikTokAppAPI --> TikTokAppCrawler["crawlers.tiktok.app.crawler"]
        BilibiliAPI --> BilibiliWebCrawler["crawlers.bilibili.web.crawler"]
        
        ConfigFiles["Configuration Files"] --> Crawlers["Crawler System"]
    end
    
    HostVolumes["Host Configuration Files"] -.-> |"Volume Mount"| ConfigFiles
    
    Container --> ExternalAPIs["External Platform APIs"]
```

Sources: [app/main.py:35-147](), [Dockerfile:1-26](), [README.md:146-167]()

## Prerequisites

Before deploying with Docker, ensure you have:

1. Docker installed on your system ([Docker Desktop](https://www.docker.com/products/docker-desktop/) for Windows/Mac or Docker Engine for Linux)
2. Access to Douyin and TikTok websites (preferably from US-based servers)
3. Cookies from Douyin and TikTok web services for authentication

Sources: [README.md:387-389]()

## Configuration Files Structure

```mermaid
graph TD
    subgraph "Configuration Files Structure"
        MainConfig["config.yaml (Main)"]
        DouyinConfig["crawlers/douyin/web/config.yaml"]
        TikTokWebConfig["crawlers/tiktok/web/config.yaml"]
        TikTokAppConfig["crawlers/tiktok/app/config.yaml"]
        BilibiliConfig["crawlers/bilibili/web/config.yaml"]
    end
    
    MainConfig --> APISettings["API settings (host, port)"]
    MainConfig --> WebSettings["Web interface settings"]
    
    DouyinConfig --> DouyinCookies["Douyin cookies and security tokens"]
    TikTokWebConfig --> TikTokWebCookies["TikTok Web cookies"]
    TikTokAppConfig --> TikTokAppSettings["TikTok App parameters"]
    BilibiliConfig --> BilibiliSettings["Bilibili parameters"]
```

Sources: [README.md:445-451](), [crawlers/douyin/web/config.yaml](), [crawlers/tiktok/web/config.yaml]()

## Deployment Steps

### Step 1: Pull the Docker Image

First, pull the latest Docker image from Docker Hub:

```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

Sources: [README.md:391-397]()

### Step 2: Run the Docker Container

After pulling the image, run it as a container:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

Command parameters:
- `-d`: Runs the container in detached mode (background)
- `--name douyin_tiktok_api`: Assigns a name to the container
- `-p 80:80`: Maps host port 80 to container port 80

Sources: [README.md:399-414]()

### Step 3: Verify the Deployment

Verify the container is running:

```bash
docker ps
```

If successfully running, you can access:
- Web interface: `http://localhost` or `http://<server-ip>`
- API documentation: `http://localhost/docs` or `http://<server-ip>/docs`

Sources: [README.md:416-424]()

## Cookie Configuration (Required)

For proper functioning, you must update the cookies in configuration files. This is **critical** for the API to work correctly.

### Obtaining and Configuring Cookies

1. Log into Douyin and TikTok in your browser
2. Extract cookies using browser developer tools
3. Create local configuration files with these cookies
4. Mount these files to the container using volumes

Example of how to mount cookie configuration files:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -v /path/to/your/douyin_web_config.yaml:/app/crawlers/douyin/web/config.yaml \
  -v /path/to/your/tiktok_web_config.yaml:/app/crawlers/tiktok/web/config.yaml \
  evil0ctal/douyin_tiktok_download_api
```

Sources: [README.md:332-341](), [README.md:430-442]()

## Using Docker Compose (Recommended)

For a more maintainable setup, use Docker Compose:

1. Create a `docker-compose.yml` file:

```yaml
version: "3.9"
services:
  douyin_tiktok_download_api:
    image: evil0ctal/douyin_tiktok_download_api
    container_name: douyin_tiktok_download_api
    restart: always
    ports:
      - "80:80"
    volumes:
      - ./douyin_web/config.yaml:/app/crawlers/douyin/web/config.yaml
      - ./tiktok_web/config.yaml:/app/crawlers/tiktok/web/config.yaml
      - ./tiktok_app/config.yaml:/app/crawlers/tiktok/app/config.yaml
    environment:
      - TZ=Asia/Shanghai
```

2. Create the directories and configuration files:
```
mkdir -p douyin_web tiktok_web tiktok_app
# Copy and edit configuration files into these directories
```

3. Run with Docker Compose:
```bash
docker-compose up -d
```

Sources: [docker-compose.yml:1-17](), [README.md:429-443]()

## Deployment Workflow

```mermaid
sequenceDiagram
    participant User as "User"
    participant Docker as "Docker Engine"
    participant Image as "Docker Image"
    participant Container as "Container"
    participant Platforms as "External Platforms"
    
    User->>Docker: "Pull image"
    Docker->>Image: "Download image"
    
    User->>Docker: "Create container with config volumes"
    Docker->>Container: "Start container"
    Container->>Container: "Execute start.sh"
    
    Note over Container: "FastAPI starts on port 80"
    
    User->>Container: "HTTP Request"
    Container->>Platforms: "Fetch data"
    Platforms->>Container: "Return data"
    Container->>User: "Return processed results"
    
    User->>Docker: "container management commands"
    Docker->>Container: "Manage lifecycle"
```

Sources: [Dockerfile:23-26](), [start.py:37-41](), [app/main.py:128-147]()

## Container Management

### Basic Commands

| Operation | Command |
|-----------|---------|
| Stop container | `docker stop douyin_tiktok_api` |
| Start container | `docker start douyin_tiktok_api` |
| View logs | `docker logs douyin_tiktok_api` |
| Follow logs | `docker logs -f douyin_tiktok_api` |
| Remove container | `docker rm douyin_tiktok_api` |

### Updating the Container

To update to the latest version:

```bash
# Pull the latest image
docker pull evil0ctal/douyin_tiktok_download_api:latest

# Stop and remove the current container
docker stop douyin_tiktok_api
docker rm douyin_tiktok_api

# Run a new container
docker run -d --name douyin_tiktok_api -p 80:80 evil0ctal/douyin_tiktok_download_api
```

If using Docker Compose:

```bash
docker-compose pull
docker-compose up -d
```

Sources: [README.md:455-462]()

## Advanced Configuration

### Custom Environment Variables

You can pass environment variables to the container:

```bash
docker run -d --name douyin_tiktok_api -p 80:80 \
  -e TZ=Asia/Shanghai \
  evil0ctal/douyin_tiktok_download_api
```

### Network Configuration

For better performance, you can use host network mode:

```bash
docker run -d --name douyin_tiktok_api --network host \
  evil0ctal/douyin_tiktok_download_api
```

Note: Host network mode only works on Linux hosts.

Sources: [docker-compose.yml:6]()

## Troubleshooting

### Common Issues

1. **Authentication errors**
   - **Symptom**: API returns 401 errors
   - **Solution**: Update cookies in configuration files
   - **Reference**: [README.md:332-341]()

2. **Container exits unexpectedly**
   - **Symptom**: Container stops shortly after starting
   - **Solution**: Check logs with `docker logs douyin_tiktok_api`
   - **Reference**: Check for Python errors in the logs

3. **Access issues to platforms**
   - **Symptom**: Can't fetch data from Douyin/TikTok
   - **Solution**: Deploy on servers that can access these platforms
   - **Reference**: [README.md:346]()

4. **403 errors from TikTok**
   - **Symptom**: TikTok returns HTTP 403 when accessing videos
   - **Solution**: Use the API's `/api/download` endpoint instead of direct links
   - **Reference**: [README.md:340-341]()

Sources: [README.md:332-341]()

## References

- For general installation information, see [Installation Methods](#2.2)
- For detailed configuration options, see [Configuration](#2.3)
- For Linux service deployment, see [Linux Service Deployment](#6.2)

Sources: [README.md:382-462]()

---

# Page: Linux Service Deployment

# Linux Service Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Screenshots/BT_Linux_Panel_Deploy_1.png](Screenshots/BT_Linux_Panel_Deploy_1.png)
- [Screenshots/BT_Linux_Panel_Deploy_2.png](Screenshots/BT_Linux_Panel_Deploy_2.png)
- [app/main.py](app/main.py)
- [bash/install.sh](bash/install.sh)
- [bash/update.sh](bash/update.sh)
- [daemon/Douyin_TikTok_Download_API.service](daemon/Douyin_TikTok_Download_API.service)
- [start.sh](start.sh)

</details>



This document provides detailed instructions for deploying the Douyin_TikTok_Download_API as a systemd service on Linux systems. This deployment method enables the API to run as a background service with automatic startup on system boot and proper service management. For Docker-based deployment, see [Docker Deployment](#6.1).

## Prerequisites

Before deploying the API as a Linux service, ensure your system meets the following requirements:

- A Linux server with systemd (Ubuntu 18.04+ recommended)
- Root or sudo access
- Internet connection for downloading packages and the repository
- Ability to access the target sites (Douyin/TikTok) from your server (recommended to use US-based servers)

```mermaid
graph TD
    subgraph "System Requirements"
        A["Linux with systemd"] --> B["Root/sudo access"]
        B --> C["Internet connection"]
        C --> D["US-based server recommended"]
    end
```

Sources: [README.md:343-346]()

## One-Click Installation

The project provides a convenient one-click installation script that automates the entire setup process.

### Installation Flow

```mermaid
flowchart TD
    A["Download install.sh"] --> B["Run install.sh with sudo"]
    B --> C["Update package lists"]
    C --> D["Install dependencies\n(Git, Python3, pip3, python3-venv)"]
    D --> E["Create directory structure"]
    E --> F["Clone repository"]
    F --> G["Create virtual environment"]
    G --> H["Install Python dependencies"]
    H --> I["Set up systemd service"]
    I --> J["Enable & start service"]
    J --> K["Installation complete"]
    
    style A stroke-width:2px
    style K stroke-width:2px
```

### Installation Steps

1. Download the installation script:

```bash
wget -O install.sh https://raw.githubusercontent.com/Evil0ctal/Douyin_TikTok_Download_API/main/bash/install.sh
```

2. Execute the script with sudo permissions:

```bash
sudo bash install.sh
```

3. The script performs the following actions:
   - Updates package lists
   - Installs Git, Python3, PIP3, and python3-venv
   - Creates directory structure at `/www/wwwroot`
   - Clones the repository
   - Creates a Python virtual environment
   - Installs required Python dependencies
   - Sets up the system service
   - Enables and starts the service

4. Upon completion, the API will be running at `http://localhost:80`

Sources: [bash/install.sh:1-62](), [README.md:356-362]()

## Service Configuration

The installation script creates a systemd service configuration file at `/etc/systemd/system/Douyin_TikTok_Download_API.service`. This file defines how the service runs in the system.

### Service File Structure

```mermaid
graph TD
    subgraph "Service File Components"
        A["Unit Section"] --> A1["Description"]
        A --> A2["Dependencies (After=network.target)"]
        
        B["Service Section"] --> B1["Type=simple"]
        B --> B2["User=root"]
        B --> B3["WorkingDirectory"]
        B --> B4["ExecStart command"]
        B --> B5["Restart policy"]
        
        C["Install Section"] --> C1["WantedBy=multi-user.target"]
    end
```

### Service File Content

The service file contains the following configuration:

```ini
[Unit]
Description=Douyin_TikTok_Download_API daemon
After=network.target

[Service]
Type=simple
User=root
Group=root
WorkingDirectory=/www/wwwroot/Douyin_TikTok_Download_API
ExecStart=/www/wwwroot/Douyin_TikTok_Download_API/venv/bin/python3 start.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Key components:
- **Description**: Identifies the service
- **After**: Ensures the service starts after network is available
- **Type**: Defines the process startup type (simple)
- **User/Group**: The service runs as root
- **WorkingDirectory**: Sets the working directory
- **ExecStart**: Specifies the command to start the service
- **Restart**: Service will automatically restart if it crashes
- **WantedBy**: The service will start on multi-user boot

Sources: [daemon/Douyin_TikTok_Download_API.service:1-15](), [bash/install.sh:49-50]()

## Service Architecture

The following diagram illustrates how the API runs as a Linux service and its integration with other system components:

```mermaid
graph TD
    subgraph "Linux System"
        A["systemd"] -->|manages| B["Douyin_TikTok_Download_API.service"]
        B -->|executes| C["/venv/bin/python3 start.py"]
        C -->|loads| D["app/main.py"]
        
        D -->|starts| E["FastAPI App"]
        D -->|starts| F["PyWebIO App"]
        
        E -->|routes to| G["API Endpoints"]
        F -->|serves| H["Web Interface"]
        
        G -->|uses| I["Crawlers"]
        H -->|uses| I
        
        I -->|requests| J["External APIs\n(Douyin/TikTok/Bilibili)"]
    end
    
    K["Client Browsers"] -->|HTTP requests| E
    K -->|HTTP requests| F
```

Sources: [app/main.py:125-147](), [daemon/Douyin_TikTok_Download_API.service:6-11](), [README.md:126-166]()

## Managing the Service

After installation, you can control the service using standard systemd commands.

### Service Control Commands

| Action | Command |
|--------|---------|
| Start the service | `sudo systemctl start Douyin_TikTok_Download_API.service` |
| Stop the service | `sudo systemctl stop Douyin_TikTok_Download_API.service` |
| Restart the service | `sudo systemctl restart Douyin_TikTok_Download_API.service` |
| Check status | `sudo systemctl status Douyin_TikTok_Download_API.service` |
| Enable autostart | `sudo systemctl enable Douyin_TikTok_Download_API.service` |
| Disable autostart | `sudo systemctl disable Douyin_TikTok_Download_API.service` |

### Service Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Stopped
    Stopped --> Running: start
    Running --> Stopped: stop
    Running --> Running: restart
    
    state Running {
        [*] --> Active
        Active --> Restarting: service crash
        Restarting --> Active: automatic restart
    }
    
    state Stopped {
        [*] --> Disabled
        Disabled --> Enabled: enable
        Enabled --> Disabled: disable
    }
```

Sources: [README.md:366-376]()

## Updating the Service

The repository provides an update script to easily update your installation to the latest version.

### Update Process

```mermaid
sequenceDiagram
    participant A as "Administrator"
    participant S as "update.sh"
    participant G as "Git Repository"
    participant V as "Virtual Environment"
    participant Sys as "Systemd"
    
    A->>S: Execute update.sh
    S->>A: Prompt for confirmation
    A->>S: Confirm update
    S->>S: Navigate to project directory
    S->>G: git pull
    S->>V: Activate virtual environment
    S->>V: pip install -r requirements.txt
    S->>V: Deactivate virtual environment
    S->>Sys: Restart service
    S->>A: Update complete
```

### Update Steps

1. Navigate to the update script directory:
```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash
```

2. Execute the update script:
```bash
sudo bash update.sh
```

3. Confirm the update when prompted

4. The script will:
   - Pull the latest code from the repository
   - Update dependencies in the virtual environment
   - Restart the service to apply changes

Sources: [bash/update.sh:1-32](), [README.md:378-381]()

## Configuration After Deployment

After deployment, you may need to modify the configuration to make the API work properly.

### Cookie Configuration

To solve crawler access issues, you need to update the cookie configuration in the respective config files:

1. For Douyin:
   - Edit `/www/wwwroot/Douyin_TikTok_Download_API/crawlers/douyin/web/config.yaml`
   - Replace the cookie with your own from a logged-in browser session

2. For TikTok:
   - Edit `/www/wwwroot/Douyin_TikTok_Download_API/crawlers/tiktok/web/config.yaml`
   - Replace the cookie with your own from a logged-in browser session

Sources: [README.md:333-337]()

## Port Configuration

By default, the API runs on port 80. If you need to change this:

1. Edit the main configuration file:
```bash
nano /www/wwwroot/Douyin_TikTok_Download_API/config.yaml
```

2. Change the `Host_Port` value under the `API` section

3. Restart the service:
```bash
sudo systemctl restart Douyin_TikTok_Download_API.service
```

Sources: [app/main.py:53-61](), [README.md:59-60]()

## Troubleshooting

### Common Issues

1. **Service fails to start**
   - Check logs with `journalctl -u Douyin_TikTok_Download_API.service`
   - Verify Python dependencies are installed correctly
   - Check for proper permissions on the project directory

2. **API returns 403 errors when accessing TikTok content**
   - Update cookies in the config files
   - Verify your server can access TikTok (consider using a US-based server)

3. **Port conflicts**
   - Change the port in config.yaml if port 80 is already in use
   - Restart the service after changing the port

4. **High resource usage**
   - Consider limiting the download functionality in the configuration
   - Implement rate limiting on your server

Sources: [README.md:331-341]()

## Security Considerations

When deploying as a Linux service, consider the following security aspects:

1. The service runs as root by default, which may pose security risks
   - Consider modifying the service file to run as a less privileged user

2. The API exposes endpoints that could be abused
   - Consider implementing authentication for API access
   - Use a reverse proxy like Nginx with rate limiting

3. Cookie information is stored in plaintext
   - Ensure proper file permissions on config files containing cookies
   - Regularly rotate cookies for better security

Sources: [daemon/Douyin_TikTok_Download_API.service:6-8]()

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/bug_report_CN.md](.github/ISSUE_TEMPLATE/bug_report_CN.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/feature_request_CN.md](.github/ISSUE_TEMPLATE/feature_request_CN.md)
- [README.md](README.md)
- [Screenshots/benchmarks/Douyin_API.png](Screenshots/benchmarks/Douyin_API.png)
- [Screenshots/benchmarks/Douyin_API_Douyin_wtf.png](Screenshots/benchmarks/Douyin_API_Douyin_wtf.png)
- [Screenshots/benchmarks/TikTok_API.png](Screenshots/benchmarks/TikTok_API.png)
- [Screenshots/benchmarks/TikTok_API_Douyin_wtf.png](Screenshots/benchmarks/TikTok_API_Douyin_wtf.png)
- [app/main.py](app/main.py)

</details>



This page provides guidance for resolving common issues encountered when using the Douyin_TikTok_Download_API system and answers frequently asked questions. If you're looking for installation instructions, please see [Installation and Setup](#2) instead.

## Common Issues and Troubleshooting

### Diagnostic Flowchart

```mermaid
flowchart TD
    Start["Identify Issue"] --> Type{"Issue Type"}
    
    Type -->|Installation/Setup| SetupIssues["Setup Issues"]
    Type -->|Configuration| ConfigIssues["Configuration Issues"]
    Type -->|API Errors| APIIssues["API Issues"]
    Type -->|Web Interface| WebIssues["Web Interface Issues"]
    Type -->|iOS Shortcut| iOSIssues["iOS Shortcut Issues"]
    
    SetupIssues --> SE1["Python Environment"]
    SetupIssues --> SE2["Docker Issues"]
    SetupIssues --> SE3["Linux Service Issues"]
    
    ConfigIssues --> CF1["Cookie Problems"]
    ConfigIssues --> CF2["Config.yaml Settings"]
    ConfigIssues --> CF3["Network Access Issues"]
    
    APIIssues --> API1["Invalid URL Format"]
    APIIssues --> API2["Rate Limiting"]
    APIIssues --> API3["Token Generation Errors"]
    APIIssues --> API4["Access Denied Errors"]
    
    WebIssues --> WI1["Interface Unavailable"]
    WebIssues --> WI2["Batch Processing Failure"]
    WebIssues --> WI3["Download Errors"]
    
    iOSIssues --> iOS1["Shortcut Setup Problems"]
    iOSIssues --> iOS2["API Connection Issues"]
    
    CF1 --> Solution1["Update Cookies (see Cookie Issues)"]
    CF2 --> Solution2["Check Configuration (see Config Issues)"]
    API1 --> Solution3["Check URL Format (see URL Issues)"]
    API4 --> Solution4["Verify Cookie Configuration"]
```

Sources: 
- [README.md:331-342]()
- [.github/ISSUE_TEMPLATE/bug_report.md]()
- [.github/ISSUE_TEMPLATE/bug_report_CN.md]()

### System Components Prone to Issues

```mermaid
flowchart LR
    User([User]) --> WebUI["PyWebIO Interface"]
    User --> API["FastAPI Endpoints"]
    User --> iOS["iOS Shortcuts"]
    
    subgraph "Error-Prone Components"
        WebUI -->|Authentication Errors| Crawlers["Crawler System"]
        API -->|URL Format Errors| Crawlers
        iOS -->|Connection Errors| API
        
        Crawlers --> TokenManager["Token Management"]
        Crawlers --> CookieConfig["Cookie Configuration"]
        
        TokenManager -->|"X-Bogus/A-Bogus Errors"| ExternalAPI
        CookieConfig -->|"Authentication Errors"| ExternalAPI
        
        Crawlers --> DouyinCrawler["DouyinWebCrawler"]
        Crawlers --> TikTokWebCrawler["TikTokWebCrawler"]
        Crawlers --> TikTokAppCrawler["TikTokAppCrawler"]
        Crawlers --> BilibiliCrawler["BilibiliWebCrawler"]
    end
    
    DouyinCrawler -->|"403 Errors"| DouyinAPI["Douyin API"]
    TikTokWebCrawler -->|"403 Errors"| TikTokAPI["TikTok API"]
    TikTokAppCrawler -->|"Format Errors"| TikTokAPI
    BilibiliCrawler -->|"Access Errors"| BilibiliAPI["Bilibili API"]
```

Sources:
- [README.md:127-166]()
- [app/main.py:37-47]()

## Cookie Configuration Issues

The most common problems with the system are related to cookie configuration. Since the system relies on browser cookies to authenticate with Douyin and TikTok, these need to be properly configured.

### Douyin Cookie Issues

**Symptoms:**
- API returns 403 Forbidden responses
- "Authentication failed" errors
- Empty data responses from Douyin endpoints

**Solution:**
1. Obtain fresh cookies from the Douyin website by logging in through a web browser
2. Open browser developer tools (F12 or right-click > Inspect)
3. Go to the Network tab and look for cookies
4. Copy the cookie values and update them in `crawlers/douyin/web/config.yaml`
5. Pay special attention to the following cookies:
   - `msToken`
   - `ttwid`
   - `verifyFp`
   - `s_v_web_id`

### TikTok Cookie Issues

**Symptoms:**
- Unable to retrieve video information
- "Access denied" errors
- Broken download links

**Solution:**
1. Obtain fresh cookies from the TikTok website through a web browser
2. Update the cookie values in `crawlers/tiktok/web/config.yaml`
3. Ensure these critical cookies are updated:
   - `msToken`
   - `ttwid`
   - `X-Bogus`

### Cookie Refresh Frequency

Cookies typically need to be refreshed:
- When you see 403 errors or authentication failures
- Every 1-2 weeks for active deployments
- After platform updates to Douyin or TikTok

Sources:
- [README.md:331-337]()
- [README.md:74-77]()

## URL Format Issues

### Supported URL Formats

The system supports various URL formats, but they must be correctly formatted.

| Platform | Supported URL Formats | Example |
|----------|----------------------|---------|
| Douyin | Share commands | `7.43 pda:/ 让你在几秒钟之内记住我 https://v.douyin.com/L5pbfdP/ 复制此链接，打开Dou音搜索，直接观看视频！` |
| Douyin | Short URLs | `https://v.douyin.com/L4FJNR3/` |
| Douyin | Regular URLs | `https://www.douyin.com/video/6914948781100338440` |
| Douyin | Discovery page | `https://www.douyin.com/discover?modal_id=7069543727328398622` |
| TikTok | Short URLs | `https://www.tiktok.com/t/ZTR9nDNWq/` |
| TikTok | Regular URLs | `https://www.tiktok.com/@evil0ctal/video/7156033831819037994` |
| Bilibili | Various formats | Check the documentation for supported formats |

**Issue Resolution:**
- Ensure the URL contains the necessary identifiers
- For batch processing, no separators are needed between URLs
- If URL parsing fails, try using the regular URL format instead of shortened links

Sources:
- [README.md:262-312]()

## API Request Issues

### Common API Error Codes and Solutions

| Error Code | Likely Cause | Solution |
|------------|--------------|----------|
| 400 Bad Request | Invalid URL format | Check that your URL follows supported formats |
| 403 Forbidden | Cookie authentication issues | Update cookies in config files |
| 404 Not Found | Video removed or private | Verify video exists and is public |
| 429 Too Many Requests | Rate limiting | Reduce request frequency or implement backoff |
| 500 Internal Server Error | Server-side issues | Check logs, restart service, update code |

### Troubleshooting API Issues

1. **API Request Logging**
   - Enable request logging in the `config.yaml` file
   - Check logs for specific error messages

2. **Testing API Endpoints**
   - Use the API documentation interface (typically at `/docs`)
   - Test individual endpoints to narrow down issues

3. **Hybrid Parsing Fallback**
   - If platform-specific endpoints fail, try the hybrid parsing endpoint
   - Example: `https://[your-domain]/api/hybrid/video_data?url=[video-url]`

Sources:
- [README.md:314-330]()
- [app/main.py:93-124]()

## Web Interface Issues

### Interface Not Loading

**Symptoms:**
- Blank page
- 404 errors when accessing the web interface

**Solutions:**
1. Verify that `PyWebIO_Enable` is set to `true` in your `config.yaml`
2. Ensure the server is running and accessible
3. Check port configuration and firewall settings

### Download Issues

**Symptoms:**
- Download fails or returns empty files
- Large videos cause server crashes

**Solutions:**
1. For large videos, use the right-click save option from parsing results instead
2. If server crashes during downloads, consider disabling online download:
   ```yaml
   Download:
     Enable_Download: false
   ```
3. Use the API endpoints directly for more reliable downloads

Sources:
- [README.md:142-144]()
- [app/main.py:142-144]()
- [README.md:338-339]()

## Deployment Issues

### Docker Deployment Problems

**Symptoms:**
- Container exits immediately
- Service unavailable after deployment

**Solutions:**
1. Check logs with `docker logs douyin_tiktok_api`
2. Ensure proper port mapping with `-p 80:80`
3. Verify volume mounts if using custom configuration
4. Update container with latest image:
   ```bash
   docker pull evil0ctal/douyin_tiktok_download_api:latest
   ```

### Linux Service Issues

**Symptoms:**
- Service fails to start
- Errors in systemd logs

**Solutions:**
1. Check service status:
   ```bash
   sudo systemctl status Douyin_TikTok_Download_API.service
   ```
2. Verify Python environment and dependencies
3. Check permissions on project directories
4. Review logs for specific errors:
   ```bash
   journalctl -u Douyin_TikTok_Download_API.service
   ```

Sources:
- [README.md:343-381]()
- [README.md:382-442]()

## Frequently Asked Questions

### General Questions

**Q: Is this service free to use?**
A: Yes, the project is free and open source under the Apache-2.0 license. However, if you need more stable and feature-rich API services, paid options like TikHub API are available.

**Q: What platforms are supported?**
A: The API supports Douyin, TikTok, and Bilibili platforms.

**Q: Can I use this commercially?**
A: The project is licensed under Apache-2.0, which allows commercial use, but you must comply with all platform terms of service.

**Q: How fast is the API compared to official APIs?**
A: According to benchmarks, the API can be faster than official APIs in many cases, though performance may vary.

**Q: What data can I extract with this API?**
A: You can extract video data, user profiles, posts, comments, likes, and more depending on the platform.

### Technical Questions

**Q: Why do I need to update cookies?**
A: Platforms like Douyin and TikTok implement security measures to prevent scraping, so cookies need to be refreshed periodically to maintain access.

**Q: How can I handle rate limiting?**
A: Implement exponential backoff in your requests, use proxies if needed, and consider caching responses for frequently accessed content.

**Q: Can I deploy this on a non-US server?**
A: While possible, it's recommended to deploy on US-based servers to avoid region-specific blocks and ensure better connectivity to TikTok servers.

**Q: How do I update the project?**
A: Use the update script provided in the repository:
```bash
cd /www/wwwroot/Douyin_TikTok_Download_API/bash && sudo bash update.sh
```
Or for Docker:
```bash
docker pull evil0ctal/douyin_tiktok_download_api:latest
```

**Q: How can I monitor usage and errors?**
A: Configure logging in the `config.yaml` file, use system monitoring tools for resource usage, and check application logs.

Sources:
- [README.md:60-78]()
- [README.md:170-241]()
- [README.md:343-381]()
- [README.md:466-497]()

## Reporting Issues

If you encounter problems not covered in this guide, please report them on GitHub following these guidelines:

### Issue Reporting Process

1. Search existing issues to avoid duplicates
2. Use the appropriate issue template:
   - Bug report
   - Feature request
3. Include essential information:
   - Platform where the error occurred (Douyin/TikTok)
   - Specific endpoint with the error
   - Input values that caused the issue
   - Whether the issue persists after multiple attempts
   - Confirmation that you've reviewed documentation

### Required Information for Bug Reports

```mermaid
graph TD
    A["Issue Report"] --> B["Platform Information"]
    A --> C["API Endpoint"]
    A --> D["Input Values"]
    A --> E["Reproduction Steps"]
    A --> F["Error Messages"]
    
    B --> G["Douyin/TikTok/Bilibili"]
    C --> H["API-V1/API-V2/Web APP"]
    D --> I["URL or Input Data"]
    E --> J["Sequence of Actions"]
    F --> K["Console/Log Output"]
```

Sources:
- [.github/ISSUE_TEMPLATE/bug_report.md]()
- [.github/ISSUE_TEMPLATE/bug_report_CN.md]()
- [.github/ISSUE_TEMPLATE/feature_request.md]()
- [.github/ISSUE_TEMPLATE/feature_request_CN.md]()

## Performance Optimization

If you experience slow performance or high resource usage, consider these optimizations:

1. **Caching Responses**
   - Implement a caching layer for frequently requested videos
   - Store extracted video data to reduce API calls

2. **Resource Allocation**
   - For Docker: Allocate sufficient memory and CPU
   - For direct deployment: Ensure server has adequate resources

3. **Connection Pooling**
   - Configure appropriate connection limits
   - Optimize timeout settings in your HTTP client

4. **Batch Processing Optimization**
   - Process URLs in smaller batches
   - Implement parallel processing with rate limiting

Sources:
- [README.md:466-497]()

## Common Error Messages and Solutions

| Error Message | Potential Cause | Solution |
|---------------|----------------|----------|
| "Invalid URL format" | Unsupported URL structure | Check URL format against supported examples |
| "Failed to generate X-Bogus" | Security token generation issue | Update cookies, verify network access |
| "Cookie validation failed" | Expired or incorrect cookies | Refresh browser cookies in config files |
| "Rate limit exceeded" | Too many requests | Implement backoff, reduce request frequency |
| "Video is private or deleted" | Content accessibility | Verify the video is publicly available |
| "Network error connecting to API" | Connectivity issues | Check network, verify server can access external APIs |
| "Failed to download media" | Resource availability | Try direct API endpoint, check URL validity |

Sources:
- [README.md:331-342]()
- [README.md:262-312]()