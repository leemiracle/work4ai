<!-- source: DeepWiki mcp.deepwiki.com · repo cporter202/API-mega-list · page 6 Social Media APIs · fetched 2026-11-17 -->

# Social Media APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [social-media-apis-3268/README.md](social-media-apis-3268/README.md)

</details>



## Purpose and Scope

The Social Media APIs category contains **3,268 APIs** designed for extracting data from social media platforms. These APIs automate the collection of posts, profiles, comments, media, and engagement metrics from major platforms including LinkedIn, Instagram, TikTok, Twitter/X, YouTube, Facebook, Reddit, and numerous others. This category represents 31% of the total API catalog and is the third-largest category in the repository.

For lead generation functionality that includes social media contact extraction, see [Lead Generation APIs](#5). For automation workflows that may include social media posting, see [Automation APIs](#4). For AI-powered content generation from social media data, see [AI APIs](#9.1).

**Sources:** [social-media-apis-3268/README.md:1-7]()

---

## Category Structure

The social media APIs are organized in a flat markdown table structure within the category README file. Each API entry includes a name (with link to Apify platform) and a description of its functionality.

```mermaid
graph TD
    subgraph "Category Directory"
        README["social-media-apis-3268/README.md<br/>3,268 API entries"]
    end
    
    subgraph "API Entry Structure"
        NAME["API Name + Apify Link"]
        DESC["Description Text"]
    end
    
    subgraph "Platform Categories (Logical)"
        LINKEDIN["LinkedIn APIs<br/>~400+ APIs"]
        INSTAGRAM["Instagram APIs<br/>~350+ APIs"]
        TIKTOK["TikTok APIs<br/>~300+ APIs"]
        TWITTER["Twitter/X APIs<br/>~250+ APIs"]
        YOUTUBE["YouTube APIs<br/>~200+ APIs"]
        FACEBOOK["Facebook APIs<br/>~500+ APIs"]
        REDDIT["Reddit APIs<br/>~100+ APIs"]
        OTHER["Other Platforms<br/>~900+ APIs"]
    end
    
    README --> NAME
    README --> DESC
    NAME --> LINKEDIN
    NAME --> INSTAGRAM
    NAME --> TIKTOK
    NAME --> TWITTER
    NAME --> YOUTUBE
    NAME --> FACEBOOK
    NAME --> REDDIT
    NAME --> OTHER
```

**Sources:** [social-media-apis-3268/README.md:1-3268]()

---

## Major Platform Categories

### LinkedIn Data Extraction

LinkedIn APIs focus on professional networking data including profiles, company information, jobs, and posts.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Profile Scrapers | `linkedin-profile-scraper`, `linkedin-profile-scraper-no-cookies` | Work history, education, skills, certifications, connections |
| Company Scrapers | `linkedin-company-scraper`, `linkedin-company-url-bulk-profile-finder` | Company details, employee counts, industry, website |
| Email/Contact | `linkedin-email-scraper-no-cookies`, `linkedin-phone-scraper-no-cookies` | Professional emails, phone numbers from 300M+ database |
| Posts/Content | `linkedin-posts-scraper`, `linkedin-search-posts-scraper` | Post content, engagement metrics, comments |
| Sales Navigator | `advanced-linkedin-sales-navigator-scraper-verified-leads` | Lead lists with verified contact information |

**Sources:** [social-media-apis-3268/README.md:11-119]()

---

### Instagram Data Extraction

Instagram APIs extract visual content, engagement data, and profile information.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Profile Scrapers | `instagram-profile-scraper`, `instagram-unlimited-followers-scraper` | Bio, follower counts, posts, engagement stats |
| Media Downloaders | `instagram-post-video-scraper-video-post-downloader`, `instagram-reels-downloader-apify` | HD videos, images, thumbnails, technical specs |
| Engagement | `instagram-comments-scraper`, `instagram-followers-scraper` | Comments, likes, follower lists, following lists |
| Stories | `advanced-instagram-stories-scraper` | Story media, timestamps, metadata |
| Automation | `instagram-close-friends-bot` | Close friends management, story engagement |

**Sources:** [social-media-apis-3268/README.md:13-117]()

---

### TikTok Data Extraction

TikTok APIs specialize in short-form video content, creator analytics, and engagement metrics.

```mermaid
graph LR
    subgraph "TikTok API Types"
        PROFILE["Profile Scrapers<br/>best-tiktok-profile-scraper<br/>tiktok-profile-scraper"]
        VIDEO["Video Scrapers<br/>best-tiktok-video-scraper<br/>tiktok-video-scraper"]
        HASHTAG["Hashtag Scrapers<br/>best-tiktok-hashtag-scraper<br/>tiktok-hashtag-scraper"]
        DOWNLOAD["Video Downloaders<br/>tiktok-video-audio-mp3-downloader<br/>tiktok-video-downloader"]
        TRANSCRIPT["Transcript Extractors<br/>tiktok-video-transcriber<br/>best-tiktok-ai-transcript-extractor"]
        FOLLOWERS["Follower/Following<br/>best-tiktok-followers-scraper<br/>best-tiktok-following-scraper"]
    end
    
    subgraph "Extracted Data"
        META["Video metadata<br/>likes, comments, shares"]
        AUDIO["Audio/Music info<br/>soundtracks, artists"]
        CREATOR["Creator details<br/>bio, follower counts"]
        CONTENT["Video files<br/>HD/watermark-free"]
        TEXT["Transcripts<br/>12+ languages"]
    end
    
    PROFILE --> CREATOR
    VIDEO --> META
    VIDEO --> AUDIO
    HASHTAG --> META
    DOWNLOAD --> CONTENT
    TRANSCRIPT --> TEXT
    FOLLOWERS --> CREATOR
```

**Sources:** [social-media-apis-3268/README.md:47-258]()

---

### Twitter/X Data Extraction

Twitter/X APIs extract tweets, profiles, engagement metrics, and media content.

| API Type | Example APIs | Data Extracted |
|----------|-------------|----------------|
| Tweet Scrapers | `tweet-scraper`, `x-twitter-video-downloader` | Tweet text, media, engagement metrics, timestamps |
| Profile Scrapers | `twitter-user-scraper`, `advanced-x-twitter-profile-scraper` | Bio, follower/following counts, verification status |
| Search/Monitor | `x-scraper`, `cheap-simple-twitter-api` | Search results, filtered tweets, date ranges |
| Thread Analysis | `twitter-thread-generator`, `extract-twitter-x-replies` | Full threads, replies (including hidden/spam) |
| Personality | `twitter-x-personality-analyzer` | Communication styles, interests, behavioral patterns |

**Sources:** [social-media-apis-3268/README.md:31-403]()

---

### YouTube Data Extraction

YouTube APIs handle video content, channel analytics, comments, and transcripts.

```mermaid
graph TD
    subgraph "YouTube Content Types"
        VIDEO["Video Data<br/>youtube-scraper<br/>youtube-video-scraper"]
        CHANNEL["Channel Data<br/>youtube-channel-scraper<br/>best-youtube-channels-scraper"]
        COMMENTS["Comments<br/>youtube-comments-scraper<br/>best-youtube-comments-scraper"]
        TRANSCRIPT["Transcripts<br/>youtube-transcript-downloader<br/>best-youtube-transcripts-scraper"]
        PLAYLIST["Playlists<br/>youtube-playlist-extractor<br/>youtube-playlist-scraper"]
    end
    
    subgraph "Media Operations"
        DOWNLOAD["Video Downloaders<br/>youtube-long-video-downloader<br/>4k-video-downloader"]
        AUDIO["Audio Extractors<br/>youtube-audio-mp3-downloader"]
    end
    
    subgraph "Analytics"
        SOCIALBLADE["SocialBlade Integration<br/>socialblade-youtube-api"]
        METADATA["Metadata Extraction<br/>youtube-transcript-metadata-extractor"]
    end
    
    VIDEO --> DOWNLOAD
    VIDEO --> AUDIO
    CHANNEL --> SOCIALBLADE
    TRANSCRIPT --> METADATA
```

**Sources:** [social-media-apis-3268/README.md:12-264]()

---

### Facebook Data Extraction

Facebook APIs form the largest sub-category with extensive coverage of pages, groups, marketplace, and advertising.

| API Type | Count | Example APIs | Data Extracted |
|----------|-------|-------------|----------------|
| Page Scrapers | 50+ | `facebook-pages-scraper`, `facebook-page-contact-info-scraper` | Page details, contact info, ratings, posts |
| Group Scrapers | 40+ | `facebook-groups-scraper`, `facebook-group-posts-scraper` | Group members, posts, comments, engagement |
| Post/Comment | 60+ | `facebook-posts-scraper`, `facebook-comments-scraper` | Post content, reactions, comments, shares |
| Marketplace | 20+ | `facebook-marketplace-scraper` | Listings, prices, seller info, locations |
| Ad Library | 30+ | `facebook-ads-library-scraper` | Ad creatives, targeting, spend, impressions |
| Video/Reels | 40+ | `facebook-reels-scraper`, `facebook-video-downloader` | Video URLs, captions, engagement, downloads |
| Events | 15+ | `facebook-events-scraper`, `facebook-event-search-scraper` | Event details, dates, attendees, organizers |

**Sources:** [social-media-apis-3268/README.md:15-720]()

---

## Data Extraction Patterns

### Profile Data Pattern

Most social media APIs follow a common profile extraction pattern:

```mermaid
sequenceDiagram
    participant API as "Profile Scraper API"
    participant Platform as "Social Media Platform"
    participant Storage as "Apify Dataset Storage"
    
    Note over API: Input: Profile URL/Username
    API->>Platform: HTTP Request with Headers
    Platform-->>API: HTML Response
    API->>API: Parse Profile Data<br/>(name, bio, stats)
    API->>Platform: Request Media URLs
    Platform-->>API: Media Metadata
    API->>API: Extract Engagement Metrics<br/>(followers, following, posts)
    API->>Storage: Store Structured JSON
    Note over Storage: Output: Profile JSON with<br/>metadata + engagement
```

**Example APIs:** `instagram-profile-scraper`, `tiktok-profile-scraper`, `twitter-user-scraper`, `linkedin-profile-scraper`

**Sources:** [social-media-apis-3268/README.md:100-679]()

---

### Content Scraping Pattern

Content extraction APIs (posts, videos, comments) typically follow this flow:

```mermaid
graph TD
    INPUT["Input<br/>Search Query/URL/Hashtag"]
    
    subgraph "Extraction Process"
        PAGINATE["Pagination Handler<br/>Auto-scroll/Load More"]
        PARSE["Content Parser<br/>Text, Media URLs, Metadata"]
        ENGAGE["Engagement Collector<br/>Likes, Comments, Shares"]
        MEDIA["Media Processor<br/>Thumbnails, Video URLs"]
    end
    
    subgraph "Data Enrichment"
        AUTHOR["Author Details"]
        TIMESTAMP["Date/Time Info"]
        HASHTAGS["Tags/Categories"]
    end
    
    OUTPUT["Output Dataset<br/>JSON/CSV/Excel"]
    
    INPUT --> PAGINATE
    PAGINATE --> PARSE
    PARSE --> ENGAGE
    PARSE --> MEDIA
    ENGAGE --> AUTHOR
    ENGAGE --> TIMESTAMP
    ENGAGE --> HASHTAGS
    AUTHOR --> OUTPUT
    TIMESTAMP --> OUTPUT
    HASHTAGS --> OUTPUT
    MEDIA --> OUTPUT
```

**Example APIs:** `facebook-posts-scraper`, `instagram-post-scraper`, `tiktok-video-scraper`, `youtube-comments-scraper`

**Sources:** [social-media-apis-3268/README.md:442-720]()

---

### Media Download Pattern

Video and image download APIs extract media files with quality options:

| Step | Process | Example Implementations |
|------|---------|------------------------|
| 1. URL Input | Accept post/video URL | `tiktok-video-audio-mp3-downloader`, `instagram-reels-downloader` |
| 2. Metadata Fetch | Retrieve video/image metadata | Title, duration, thumbnail, codec info |
| 3. Quality Selection | Multiple resolution options | 360p, 720p, 1080p, 4K, HD |
| 4. Audio Extraction | Separate audio tracks | MP3, M4A, WEBM formats |
| 5. Download Links | Generate direct URLs | CDN links with expiration |
| 6. Storage | Save to Apify Key-Value Store | Persistent or temporary storage |

**Sources:** [social-media-apis-3268/README.md:16-707]()

---

## Special Features and Capabilities

### No-Cookie/No-Login APIs

Many APIs operate without requiring authentication cookies or login:

```mermaid
graph LR
    subgraph "No-Cookie APIs"
        LI_PROFILE["linkedin-profile-scraper<br/>No cookies required"]
        LI_EMAIL["linkedin-email-scraper-no-cookies<br/>$300M database search"]
        IG_COMMENTS["instagram-comments-scraper<br/>Public data only"]
        FB_SEARCH["facebook-search-actor<br/>No cookies needed"]
    end
    
    subgraph "Benefits"
        SAFE["Account Safety<br/>No risk of bans"]
        SCALE["Scalability<br/>Unlimited concurrent runs"]
        SIMPLE["Simplicity<br/>No auth management"]
    end
    
    LI_PROFILE --> SAFE
    LI_EMAIL --> SCALE
    IG_COMMENTS --> SIMPLE
    FB_SEARCH --> SAFE
```

**Sources:** [social-media-apis-3268/README.md:17-679]()

---

### AI-Enhanced Extraction

Several APIs integrate AI capabilities for enhanced data processing:

| Feature | APIs | Capability |
|---------|------|------------|
| Transcription | `tiktok-video-transcriber`, `youtube-video-transcriber` | Speech-to-text in 156+ languages |
| Translation | `video-to-social-post`, `tiktok-live-transcriber` | Multi-language support, native-level fluency |
| Analysis | `ai-facebook-post-analyzer`, `twitter-x-personality-analyzer` | Sentiment analysis, personality insights |
| Content Generation | `twitter-thread-generator`, `video-to-social-post` | Auto-generate social media content |
| Summarization | `youtube-extractor-transcripts-metadata` | Text summarization with timestamps |

**Sources:** [social-media-apis-3268/README.md:28-164]()

---

### Bulk Operations

Many APIs support bulk processing for large-scale data extraction:

```mermaid
graph TD
    subgraph "Bulk Input Methods"
        URL_LIST["URL Lists<br/>Multiple profiles/posts"]
        KEYWORD["Keyword Search<br/>Auto-discovery"]
        CSV["CSV Import<br/>Structured input"]
    end
    
    subgraph "Processing Features"
        PARALLEL["Parallel Processing<br/>Concurrent requests"]
        PAGINATION["Auto-Pagination<br/>Scroll & load more"]
        FILTERING["Smart Filtering<br/>Date range, engagement"]
    end
    
    subgraph "Output Formats"
        JSON["JSON<br/>Structured data"]
        CSV_OUT["CSV<br/>Spreadsheet-ready"]
        EXCEL["Excel<br/>With formatting"]
    end
    
    URL_LIST --> PARALLEL
    KEYWORD --> PAGINATION
    CSV --> FILTERING
    
    PARALLEL --> JSON
    PAGINATION --> CSV_OUT
    FILTERING --> EXCEL
```

**Sources:** [social-media-apis-3268/README.md:105-679]()

---

## Pricing and Performance

### Cost Structure

Social media APIs use various pricing models:

| Pricing Model | Example | Cost Range |
|---------------|---------|------------|
| Per Result | `instagram-comments-scraper` | $0.50 per 1,000 comments |
| Per Profile | `linkedin-profile-scraper` | $2 per 1,000 profiles |
| Subscription | `linkedin-email-scraper-subscription` | $19.99/month unlimited |
| Flat Rate | `facebook-posts-scraper` | $4 per 1,000 results |
| Pay-per-event | `cheap-simple-twitter-api` | $0.40 per 1,000 tweets |

**Sources:** [social-media-apis-3268/README.md:17-627]()

---

### Performance Characteristics

APIs vary in speed and efficiency:

```mermaid
graph LR
    subgraph "High-Speed APIs (400-600/sec)"
        TT_SCRAPER["tiktok-scraper<br/>600 posts/sec"]
        TT_PROFILE["tiktok-profile-scraper<br/>425 posts/sec"]
    end
    
    subgraph "Medium-Speed APIs (30-100/sec)"
        TW_SCRAPER["tweet-scraper<br/>30-80 tweets/sec"]
        IG_PROFILE["instagram-profile-scraper<br/>1 profile/sec"]
    end
    
    subgraph "Batch Processing APIs"
        FB_BULK["facebook-marketplace-scraper<br/>Batch mode"]
        YT_CHANNEL["youtube-channel-scraper<br/>Paginated"]
    end
    
    subgraph "Success Rates"
        HIGH["98% Success Rate<br/>TikTok, Twitter APIs"]
        MEDIUM["95% Success Rate<br/>Instagram, Facebook"]
    end
    
    TT_SCRAPER --> HIGH
    TT_PROFILE --> HIGH
    TW_SCRAPER --> HIGH
    IG_PROFILE --> MEDIUM
    FB_BULK --> MEDIUM
```

**Sources:** [social-media-apis-3268/README.md:58-464]()

---

## Emerging and Niche Platforms

### Decentralized Platforms

APIs for newer decentralized social networks:

| Platform | APIs | Features |
|----------|------|----------|
| Bluesky | `bluesky-scraper`, `bluesky-posts-scraper`, `bluesky-profile-scraper` | AT Protocol support, post/profile extraction |
| Mastodon | `alt-network-bundle` (Bluesky & Mastodon) | Fediverse compatibility, decentralized monitoring |
| Discord | `discord-scraper-pro`, `discord-member-scraper` | Server/channel messages, member lists, bot token auth |
| Telegram | `telegram-scraper`, `telegram-downloader` | Group members, message history, media extraction |

**Sources:** [social-media-apis-3268/README.md:279-389]()

---

### International Platforms

APIs for region-specific social media:

```mermaid
graph TD
    subgraph "Chinese Platforms"
        DOUYIN["Douyin (Chinese TikTok)<br/>douyin-scraper<br/>douyin-video-downloader"]
        REDNOTE["RedNote/Xiaohongshu<br/>all-in-one-rednote-scraper<br/>easy-rednote-scraper"]
        BILIBILI["Bilibili<br/>bilibili-detail-scraper<br/>bilibili-video-downloader"]
    end
    
    subgraph "Other Regional"
        VKONTAKTE["VK (Russia)"]
        LINE["Line (Japan/SEA)"]
        WEIBO["Weibo (China)"]
    end
    
    subgraph "Capabilities"
        SEARCH["Keyword Search"]
        PROFILE["Profile Extraction"]
        VIDEO["Video Download"]
        COMMENT["Comment Scraping"]
    end
    
    DOUYIN --> SEARCH
    DOUYIN --> VIDEO
    REDNOTE --> SEARCH
    REDNOTE --> COMMENT
    BILIBILI --> VIDEO
    BILIBILI --> PROFILE
```

**Sources:** [social-media-apis-3268/README.md:30-402]()

---

### Professional and Creative Platforms

Specialized platforms for specific communities:

| Category | Platforms | APIs Available |
|----------|-----------|----------------|
| Design/Creative | Behance, Dribbble, DeviantArt, ArtStation | Profile scrapers, project extractors, email finders |
| Professional | AngelList, Crunchbase, Clutch.co | Company data, funding info, reviews |
| Music/Audio | Spotify, SoundCloud, Bandcamp, Audiomack | Track metadata, playlist extraction, artist info |
| Video/Content | Vimeo, Dailymotion, BitChute, Rumble | Video downloads, channel data, engagement metrics |

**Sources:** [social-media-apis-3268/README.md:168-406]()

---

## Integration and Usage Patterns

### Common Workflow

Typical integration pattern for social media data extraction:

```mermaid
sequenceDiagram
    participant User as "User/Application"
    participant Actor as "Apify Actor"
    participant Platform as "Social Platform"
    participant Dataset as "Apify Dataset"
    participant Webhook as "External System"
    
    User->>Actor: Run with Input Config<br/>(URLs, keywords, filters)
    Actor->>Actor: Validate Input Parameters
    Actor->>Platform: HTTP Requests<br/>(with proxies/headers)
    Platform-->>Actor: HTML/JSON Response
    Actor->>Actor: Parse & Transform Data
    Actor->>Dataset: Store Results<br/>(JSON/CSV format)
    Actor->>Webhook: Trigger Webhook<br/>(optional notification)
    Webhook-->>User: Notify Completion
    User->>Dataset: Download Results<br/>(API/Console/Export)
```

**Sources:** Based on standard Apify Actor patterns

---

### Scheduling and Automation

APIs support automated recurring runs:

| Schedule Type | Use Case | Example Configuration |
|---------------|----------|----------------------|
| Hourly | Real-time monitoring | Track trending hashtags, new posts |
| Daily | Regular updates | Profile stats, follower counts |
| Weekly | Periodic reports | Engagement summaries, competitor analysis |
| Event-driven | Webhook triggers | New post detection, comment alerts |

**Sources:** Standard Apify platform capabilities

---

## Contact Extraction and Lead Generation

### Email Scraping

Multiple APIs specialize in extracting email addresses from social profiles:

```mermaid
graph TD
    subgraph "Email Extraction Methods"
        PROFILE["Profile Bio Parsing<br/>Public email fields"]
        WEBSITE["Website Scraping<br/>Follow external links"]
        DATABASE["Database Lookup<br/>300M+ contact DB"]
        AI["AI-Enhanced<br/>Pattern recognition"]
    end
    
    subgraph "Platform-Specific"
        LI_EMAIL["linkedin-email-scraper<br/>$2/1K emails"]
        FB_EMAIL["facebook-email-scraper<br/>Keyword + domain filter"]
        IG_EMAIL["instagram-email-scraper<br/>Bio + website extraction"]
        ALL["all-in-one-social-media-email-scraper<br/>30+ platforms"]
    end
    
    subgraph "Verification"
        VERIFY["Email Validation"]
        B2B["B2B/B2C Classification"]
        DOMAIN["Domain Verification"]
    end
    
    PROFILE --> LI_EMAIL
    DATABASE --> LI_EMAIL
    PROFILE --> FB_EMAIL
    WEBSITE --> IG_EMAIL
    
    LI_EMAIL --> VERIFY
    FB_EMAIL --> B2B
    IG_EMAIL --> DOMAIN
    ALL --> VERIFY
```

**Sources:** [social-media-apis-3268/README.md:76-491]()

---

### Phone Number Extraction

Phone number scrapers extract contact information for outreach:

| API | Source | Database Size | Cost |
|-----|--------|---------------|------|
| `linkedin-phone-scraper-no-cookies` | LinkedIn profiles | 300M+ records | $2 per 1,000 |
| `facebook-phone-number-scraper` | Facebook profiles/pages | Public listings | Variable |
| `all-social-media-phone-number-scraper` | 40+ platforms | Multi-platform | $X per 1,000 |
| `google-maps-email-extractor` | Business listings | Google Maps data | $4 per 1,000 |

**Sources:** [social-media-apis-3268/README.md:78-641]()

---

## Advanced Features

### Video Processing

Comprehensive video extraction and processing capabilities:

```mermaid
graph LR
    subgraph "Video Operations"
        EXTRACT["Metadata Extraction<br/>Title, views, duration"]
        DOWNLOAD["Video Download<br/>Multiple qualities"]
        AUDIO["Audio Extraction<br/>MP3/M4A formats"]
        THUMBNAIL["Thumbnail URLs"]
        TRANSCRIPT["Transcript Generation<br/>AI-powered"]
    end
    
    subgraph "Quality Options"
        SD["SD (360p-480p)"]
        HD["HD (720p-1080p)"]
        UHD["4K/8K"]
        WATERMARK["Watermark-free"]
    end
    
    subgraph "Platforms Supported"
        TT["TikTok"]
        YT["YouTube"]
        FB["Facebook"]
        IG["Instagram"]
    end
    
    EXTRACT --> SD
    DOWNLOAD --> HD
    DOWNLOAD --> UHD
    DOWNLOAD --> WATERMARK
    AUDIO --> TRANSCRIPT
    
    TT --> EXTRACT
    YT --> DOWNLOAD
    FB --> AUDIO
    IG --> THUMBNAIL
```

**Sources:** [social-media-apis-3268/README.md:26-707]()

---

### Multi-Platform Aggregation

Several APIs combine data from multiple platforms:

| API | Platforms Covered | Unique Feature |
|-----|-------------------|----------------|
| `all-video-scraper` | 1000+ platforms | Universal video extraction, 99.9% success rate |
| `all-jobs-scraper` | LinkedIn, Indeed, Glassdoor, ZipRecruiter | Unified job data, 40+ fields, 70+ countries |
| `all-in-one-social-media-email-scraper` | 30+ social platforms | Cross-platform email discovery |
| `social-media-trend-scraper-6-in-1` | TikTok, Instagram, YouTube, Reddit, Twitter, Pinterest | AI analysis, viral hashtags, engagement insights |

**Sources:** [social-media-apis-3268/README.md:23-193]()

---

## API Documentation Format

### Standard Entry Structure

Each API in the social-media-apis-3268/README.md follows this format:

```
| [API Display Name](https://apify.com/username/actor-name?fpr=p2hrc6) | Description text with features and benefits |
```

**Components:**
- **Display Name**: Human-readable name with emojis/indicators
- **Apify URL**: Direct link to actor on Apify platform with referral parameter
- **Description**: Feature summary, pricing info, use cases

**Example:**
```
| [⚡️Instagram Post & Video Scraper, Video Post Downloader](https://apify.com/scrapearchitect/instagram-post-video-scraper-video-post-downloader?fpr=p2hrc6) | 📸 Download videos from any Instagram post! 🎬 Get HD videos + thumbnails 📥, extract engagement metrics 📊 (likes, comments), post metadata 🗂️ & advanced technical video specs 🔍 Perfect for... |
```

**Sources:** [social-media-apis-3268/README.md:9-3268]()

---

## Data Output Formats

### Structured Data Fields

Common data fields extracted across social media APIs:

```mermaid
graph TD
    subgraph "Profile Data"
        P_ID["User ID/Username"]
        P_NAME["Display Name"]
        P_BIO["Biography/Description"]
        P_STATS["Follower/Following Counts"]
        P_VERIFIED["Verification Status"]
        P_CONTACT["Contact Info (email/phone)"]
    end
    
    subgraph "Content Data"
        C_URL["Post/Video URL"]
        C_TEXT["Caption/Text Content"]
        C_MEDIA["Media URLs (images/videos)"]
        C_HASHTAGS["Hashtags/Tags"]
        C_TIMESTAMP["Creation Date/Time"]
    end
    
    subgraph "Engagement Data"
        E_LIKES["Likes/Hearts"]
        E_COMMENTS["Comment Count"]
        E_SHARES["Shares/Retweets"]
        E_VIEWS["View Count"]
        E_SAVES["Saves/Bookmarks"]
    end
    
    subgraph "Metadata"
        M_CODEC["Video Codec Info"]
        M_QUALITY["Resolution/Quality"]
        M_DURATION["Duration"]
        M_FILESIZE["File Size"]
    end
```

**Sources:** [social-media-apis-3268/README.md:16-720]()

---

### Export Options

All APIs support standard Apify export formats:

| Format | Use Case | Features |
|--------|----------|----------|
| **JSON** | API integration, programmatic access | Nested structures, full data fidelity |
| **CSV** | Spreadsheet analysis, data imports | Flattened structure, Excel-compatible |
| **Excel** | Business reports, presentations | Multiple sheets, formatting support |
| **RSS** | Content feeds, monitoring | XML-based, subscription support |
| **HTML** | Web display, reporting | Formatted tables, readable output |

**Sources:** Standard Apify platform capabilities

---

## Technical Considerations

### Rate Limiting and Proxies

APIs implement various anti-detection strategies:

```mermaid
graph TD
    subgraph "Anti-Detection Features"
        PROXY["Residential Proxies<br/>Rotate IPs"]
        HEADERS["User-Agent Rotation<br/>Browser simulation"]
        DELAY["Smart Delays<br/>Human-like timing"]
        COOKIES["Cookie Management<br/>Session persistence"]
    end
    
    subgraph "Scaling Strategies"
        CONCURRENT["Concurrent Requests<br/>Parallel processing"]
        RETRY["Retry Logic<br/>Error recovery"]
        QUEUE["Request Queue<br/>Throttling"]
    end
    
    subgraph "Platform Limits"
        RATE["Rate Limits<br/>Platform-specific"]
        CAPTCHA["CAPTCHA Handling<br/>Detection avoidance"]
        BLOCK["Block Detection<br/>Circuit breakers"]
    end
    
    PROXY --> CONCURRENT
    HEADERS --> RETRY
    DELAY --> QUEUE
    
    CONCURRENT --> RATE
    RETRY --> CAPTCHA
    QUEUE --> BLOCK
```

**Sources:** [social-media-apis-3268/README.md:117-679]()

---

### Authentication Methods

Different APIs use various authentication approaches:

| Method | APIs | Security Level |
|--------|------|---------------|
| **No Auth** | `instagram-comments-scraper`, `linkedin-profile-scraper-no-cookies` | Low risk, public data only |
| **Cookie-based** | `facebook-posts-scraper`, `twitter-scraper` | Medium risk, requires valid cookies |
| **Token-based** | `discord-scraper-pro`, `telegram-scraper` | High security, API tokens |
| **Database Lookup** | `linkedin-email-scraper`, `linkedin-phone-scraper` | No platform interaction |

**Sources:** [social-media-apis-3268/README.md:17-679]()

---

## Use Cases and Applications

### Market Research

Social media APIs enable comprehensive market analysis:

- **Competitor Monitoring**: Track competitor posts, engagement, and strategy changes
- **Trend Analysis**: Identify viral content, popular hashtags, emerging topics
- **Sentiment Analysis**: Analyze comment sentiment, brand perception
- **Influencer Discovery**: Find relevant creators by niche, engagement, audience

**Relevant APIs:** `social-media-trend-scraper-6-in-1`, `facebook-comments-scraper`, `instagram-profile-scraper`, `twitter-scraper`

**Sources:** [social-media-apis-3268/README.md:53-720]()

---

### Content Strategy

APIs support content planning and optimization:

```mermaid
graph LR
    subgraph "Content Research"
        VIRAL["Identify Viral Content<br/>High engagement posts"]
        TIMING["Post Timing Analysis<br/>Optimal schedules"]
        FORMAT["Content Format Trends<br/>Video vs. image vs. text"]
    end
    
    subgraph "Competitive Intelligence"
        COMP_POSTS["Competitor Posts<br/>Strategy tracking"]
        HASHTAGS["Hashtag Performance<br/>Reach analysis"]
        CREATIVES["Creative Analysis<br/>Ad library scraping"]
    end
    
    subgraph "Automation"
        SCHEDULE["Automated Posting<br/>facebook-page-poster"]
        REPURPOSE["Content Repurposing<br/>video-to-social-post"]
        GENERATE["AI Content Generation<br/>twitter-thread-generator"]
    end
    
    VIRAL --> REPURPOSE
    TIMING --> SCHEDULE
    COMP_POSTS --> GENERATE
    HASHTAGS --> SCHEDULE
```

**Sources:** [social-media-apis-3268/README.md:27-720]()

---

### Lead Generation

Social media APIs excel at B2B and B2C lead extraction:

| Lead Type | Data Points | APIs |
|-----------|-------------|------|
| **B2B LinkedIn** | Profiles, job titles, companies, emails, phones | `linkedin-profile-scraper`, `linkedin-email-scraper` |
| **Influencer** | Profiles, engagement rates, contact info, audience | `instagram-profile-scraper`, `tiktok-profile-scraper` |
| **Local Business** | Facebook pages, contact info, reviews, hours | `facebook-pages-scraper`, `facebook-page-contact-info-scraper` |
| **E-commerce** | Instagram shops, product posts, seller info | `instagram-profile-scraper`, `facebook-marketplace-scraper` |

**Sources:** [social-media-apis-3268/README.md:76-639]()

---

## Summary

The Social Media APIs category provides comprehensive data extraction capabilities across major and niche social platforms. With 3,268 APIs covering profile scraping, content extraction, media downloads, and contact discovery, this category serves researchers, marketers, analysts, and developers building social media intelligence tools.

Key strengths include:
- **Platform Coverage**: LinkedIn, Instagram, TikTok, Twitter/X, YouTube, Facebook, Reddit, and 30+ others
- **Data Types**: Profiles, posts, videos, comments, followers, engagement metrics
- **Special Features**: No-cookie operation, AI transcription, bulk processing, multi-platform aggregation
- **Pricing Flexibility**: Pay-per-result, subscriptions, flat-rate options starting at $0.40/1K results
- **Performance**: APIs achieving 400-600 items/second with 98%+ success rates

**Sources:** [social-media-apis-3268/README.md:1-3268]()

---

