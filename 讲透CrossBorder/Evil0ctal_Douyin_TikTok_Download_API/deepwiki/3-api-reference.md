<!-- source: DeepWiki mcp.deepwiki.com · repo Evil0ctal/Douyin_TikTok_Download_API · page 3 API Reference · fetched 2026-11-17 -->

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

