<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 4 Crawler System · fetched 2026-11-17 -->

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

