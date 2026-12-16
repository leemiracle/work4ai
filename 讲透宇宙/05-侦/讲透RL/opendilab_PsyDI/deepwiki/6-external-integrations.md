<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/PsyDI · page 6 External Integrations · fetched 2026-12-07 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/music_search/route.ts](app/api/music_search/route.ts)
- [app/baidu_translate.js](app/baidu_translate.js)
- [app/md5.js](app/md5.js)
- [lib/neteasecloud.ts](lib/neteasecloud.ts)

</details>



PsyDI leverages third-party services to enrich the psychological assessment experience through multimedia content and multi-language support. These integrations allow the system to map user musical preferences to psychological profiles and provide a localized interface for global users.

## Music Search and Metadata Enrichment

PsyDI integrates with Netease Cloud Music to facilitate the "Music Preference" phase of the assessment. This integration is handled by the `NeteaseCloud` class [lib/neteasecloud.ts:1-1](). The system uses this service not only for basic keyword searching but also to retrieve deep metadata—such as BPM, musical style, and genre tags—which are utilized by the underlying AI models to refine the user's personality portrait.

The integration is exposed to the frontend via a dedicated API route `GET /api/music_search` [app/api/music_search/route.ts:5-13](), which proxies requests through the `PsyDI` agent's music search capabilities.

### Music Integration Data Flow

The following diagram illustrates how the `NeteaseCloud` utility bridges the gap between raw user input and the structured metadata used by the assessment engine.

**Music Metadata Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Search String (e.g., 'Happy Song')"]
    end

    subgraph "Code Entity Space (lib/neteasecloud.ts)"
        NC_Class["NeteaseCloud Class"]
        searchMusic["searchMusic(keywords)"]
        getSongInfo["getSongInfo(songID)"]
    end

    subgraph "External Service"
        NeteaseAPI["Netease Cloud API"]
    end

    UserQuery --> searchMusic
    searchMusic -->|"POST /search"| NeteaseAPI
    NeteaseAPI -->|"songID, artistName"| getSongInfo
    getSongInfo -->|"POST /song/wiki/summary"| NeteaseAPI
    NeteaseAPI -->|"BPM, Style, Tags"| Result["Enriched Metadata Object"]
```

For details, see [NeteaseCloud Music Integration](#6.1).

**Sources:**
- [lib/neteasecloud.ts:1-128]()
- [app/api/music_search/route.ts:5-13]()

## Translation and Localization

To support a global audience, PsyDI implements a translation pipeline using the Baidu Translate API. This is primarily managed by the `baiduTranslate` function [app/baidu_translate.js:3-3](). The system performs real-time translation of generated content, ensuring that psychological insights and chat interactions are accessible in both Chinese and English.

The translation logic includes a custom `MD5` implementation [app/md5.js:1-1]() required for API request signing and a delay mechanism [app/baidu_translate.js:5-7]() to comply with external rate limits.

### Translation Architecture

The system distinguishes between UI-level localization and dynamic content translation. While static UI elements are handled via standard i18n configurations, dynamic AI responses are processed through the `baiduTranslate` utility.

**Translation Request Pipeline**
```mermaid
graph LR
    subgraph "Natural Language Space"
        SourceText["AI Generated Content (Markdown)"]
        TargetText["Translated Response"]
    end

    subgraph "Code Entity Space"
        baiduTranslate["baiduTranslate(text, from, to)"]
        singleTranslate["singleTranslate(item)"]
        MD5_Func["MD5(appid + text + salt + key)"]
    end

    subgraph "External Provider"
        BaiduAPI["Baidu Fanyi API"]
    end

    SourceText --> baiduTranslate
    baiduTranslate --> singleTranslate
    singleTranslate --> MD5_Func
    MD5_Func -->|"sign"| singleTranslate
    singleTranslate -->|"GET /api/trans/vip/translate"| BaiduAPI
    BaiduAPI --> TargetText
```

For details, see [Translation and Localization](#6.2).

**Sources:**
- [app/baidu_translate.js:3-53]()
- [app/md5.js:1-123]()

## Integration Summary Table

| Service | Purpose | Primary Code Entity | Environment Keys |
| :--- | :--- | :--- | :--- |
| **Netease Cloud Music** | Music search & psychological metadata (BPM, Style) | `NeteaseCloud` [lib/neteasecloud.ts:1-1]() | `NETEASE_SERVICE_URL`, `NETEASE_PHONE` |
| **Baidu Translate** | Real-time content localization | `baiduTranslate` [app/baidu_translate.js:3-3]() | `BAIDU_TRANSLATE_APPID`, `BAIDU_TRANSLATE_KEY` |
| **Vercel KV** | Caching music results & session state | `kv` (standard lib) | `KV_URL`, `KV_REST_API_TOKEN` |

**Sources:**
- [lib/neteasecloud.ts:5-14]()
- [app/baidu_translate.js:27-28]()

---

