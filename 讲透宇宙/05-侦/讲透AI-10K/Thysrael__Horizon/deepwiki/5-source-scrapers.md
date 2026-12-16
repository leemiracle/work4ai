<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 5 Source Scrapers · fetched 2026-11-19 -->

# Source Scrapers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/configuration.md](docs/configuration.md)
- [src/scrapers/__init__.py](src/scrapers/__init__.py)
- [src/scrapers/base.py](src/scrapers/base.py)

</details>



This page documents the scraper subsystem: the `BaseScraper` abstract interface, the concrete scraper implementations for each supported source, how scrapers are concurrently invoked by the orchestrator, and the configuration fields each scraper reads.

For how scraped `ContentItem` objects flow through AI scoring and deduplication after this stage, see the Content Pipeline ([Content Pipeline](#4)). For the `ContentItem` data model itself, see Data Models ([Data Models](#4.2)).

---

## Overview

All scrapers live in `src/scrapers/` and share a common interface: each scraper implements an async `fetch(since)` method that accepts a `datetime` cutoff and returns a `List[ContentItem]`. The `HorizonOrchestrator` instantiates all enabled scrapers, invokes them concurrently using `asyncio.gather`, and collects their results for downstream processing.

Sources: [src/scrapers/base.py:11-34](), [src/scrapers/github.py:15-28](), [src/scrapers/rss.py:19-30](), [src/scrapers/reddit.py:20-26](), [src/scrapers/telegram.py:21-27](), [docs/configuration.md:106-112]()

---

## Class Hierarchy

**Scraper class hierarchy and shared interface**

```mermaid
classDiagram
    class BaseScraper {
        <<abstract>>
        +config: dict
        +client: AsyncClient
        +fetch(since: datetime) "List[ContentItem]"
        +_generate_id(source, subtype, id) str
    }
    class GitHubScraper {
        +token: str
        +_fetch_user_events(username, since)
        +_fetch_repo_releases(owner, repo, since)
    }
    class HackerNewsScraper {
        +_fetch_story(story_id)
        +_fetch_comments(comment_ids)
    }
    class RSSScraper {
        +_fetch_feed(source, since)
        +_extract_content(entry) str
    }
    class RedditScraper {
        +_fetch_subreddit(cfg, since)
        +_fetch_user(cfg, since)
    }
    class TelegramScraper {
        +_fetch_channel(cfg, since)
        +_parse_channel_html(html, cfg, since)
    }
    class TwitterScraper {
        +apify_token: str
        +_run_apify_actor(actor_id, input_data)
    }
    class TwitterPlaywrightScraper {
        +cookie_manager: CookieManager
        +_fetch_tweets_with_retry(account, query, since)
    }
    class GDELTScraper {
        +_fetch_gdelt(query, since)
    }
    class GoogleNewsScraper {
        +_fetch_google_news(query, since)
    }

    BaseScraper <|-- GitHubScraper
    BaseScraper <|-- HackerNewsScraper
    BaseScraper <|-- RSSScraper
    BaseScraper <|-- RedditScraper
    BaseScraper <|-- TelegramScraper
    BaseScraper <|-- TwitterScraper
    BaseScraper <|-- TwitterPlaywrightScraper
    BaseScraper <|-- GDELTScraper
    BaseScraper <|-- GoogleNewsScraper
```

Sources: [src/scrapers/base.py:11-47](), [src/scrapers/github.py:15-28](), [src/scrapers/rss.py:19-30](), [src/scrapers/reddit.py:20-26](), [src/scrapers/telegram.py:21-27]()

---

## BaseScraper

`BaseScraper` is defined in `src/scrapers/base.py`. All scrapers inherit from it. It provides:

- `self.config` — the scraper's configuration dict (passed by the subclass constructor) [src/scrapers/base.py:21-21]()
- `self.client` — a shared `httpx.AsyncClient` instance injected at construction time [src/scrapers/base.py:22-22]()
- `_generate_id(source, subtype, id)` — generates a deterministic `ContentItem.id` string of the form `{source}:{subtype}:{id}` [src/scrapers/base.py:36-47]()
- Abstract method `fetch(since: datetime) -> List[ContentItem]` [src/scrapers/base.py:24-34]()

The shared `httpx.AsyncClient` is created once by the orchestrator and passed to every scraper, avoiding per-request connection overhead.

---

## Concurrent Invocation by the Orchestrator

**Orchestrator concurrent scraper dispatch**

```mermaid
flowchart TD
    ORCH["HorizonOrchestrator.run()"]
    GATHER["asyncio.gather(*scraper_tasks)"]
    GH["GitHubScraper.fetch(since)"]
    HN["HackerNewsScraper.fetch(since)"]
    RSS["RSSScraper.fetch(since)"]
    RD["RedditScraper.fetch(since)"]
    TG["TelegramScraper.fetch(since)"]
    GNEWS["GoogleNewsScraper.fetch(since)"]
    GDELT["GDELTScraper.fetch(since)"]
    MERGE["Merge List[ContentItem] results"]

    ORCH --> GATHER
    GATHER --> GH
    GATHER --> HN
    GATHER --> RSS
    GATHER --> RD
    GATHER --> TG
    GATHER --> GNEWS
    GATHER --> GDELT
    GH --> MERGE
    HN --> MERGE
    RSS --> MERGE
    RD --> MERGE
    TG --> MERGE
    GNEWS --> MERGE
    GDELT --> MERGE
```

Sources: [src/scrapers/base.py:25-25](), [docs/configuration.md:71-104]()

The `since` timestamp is computed from the CLI `--hours` flag. Each scraper independently filters items older than this cutoff during parsing.

---

## Scrapers at a Glance

| Scraper | Config Model | External API | Auth Requirement |
|---|---|---|---|
| `GitHubScraper` | `GitHubSourceConfig` | GitHub REST API | `GITHUB_TOKEN` (optional) |
| `HackerNewsScraper` | `HackerNewsSourceConfig` | Firebase HN API | None |
| `RSSScraper` | `RSSSourceConfig` | Any RSS/Atom feed | Per-feed (env var support) |
| `RedditScraper` | `RedditConfig` | Reddit public JSON API | None (User-Agent required) |
| `TelegramScraper` | `TelegramConfig` | `t.me/s/{channel}` HTML | None |
| `TwitterScraper` | `TwitterSourceConfig` | Apify (altimis/scweet) | `APIFY_TOKEN` |
| `TwitterPlaywrightScraper` | `TwitterConfig` | Twitter Web (Playwright) | Account Cookies |
| `GDELTScraper` | `GDELTConfig` | GDELT 2.0 DOC API | None |
| `GoogleNewsScraper` | `GoogleNewsConfig` | Google News RSS | None |

---

## GitHub Scraper
For details, see [GitHub Scraper](#5.1).

`GitHubScraper` supports two source subtypes: **`user_events`** (tracking push, release, watch, etc.) and **`repo_releases`** (tracking specific repo tags). It uses the GitHub REST API and supports `GITHUB_TOKEN` for higher rate limits.

---

## HackerNews Scraper
For details, see [HackerNews Scraper](#5.2).

Uses the Firebase HN API to retrieve top story IDs and their details. It fetches the top 5 comments per story to provide context for AI scoring.

---

## RSS Scraper
For details, see [RSS Scraper](#5.3).

Fetches Atom/RSS feeds using `feedparser`. It supports environment variable substitution in URLs and integrates with the **Extractors** subsystem via the `content_extractor` field for full-text retrieval.

---

## Reddit Scraper
For details, see [Reddit Scraper](#5.4).

Uses the public JSON API to fetch posts from subreddits or specific users. It includes engagement metrics like upvote ratio and handles rate limiting with `Retry-After` headers.

---

## Telegram Scraper
For details, see [Telegram Scraper](#5.5).

Scrapes public channel web previews (`t.me/s/{channel}`). It parses HTML with BeautifulSoup to extract messages and prefers external links found in message text over the Telegram permalink.

---

## Additional Scrapers
For details, see [Twitter, OpenBB, OSSInsight, GDELT, and Google News Scrapers](#5.6).

- **Twitter**: Supports two modes: `apify` (cloud-based) and `playwright` (local browser with cookie rotation).
- **GDELT**: Accesses the GDELT 2.0 DOC API for global news monitoring without API keys.
- **Google News**: Uses RSS search queries with localized parameters (`hl`, `gl`, `ceid`).
- **OpenBB**: Optional integration for financial data and SEC filings.
- **OSSInsight**: Fetches trending GitHub repositories based on language and keyword filters.

---

## ContentItem ID Generation

All scrapers use `BaseScraper._generate_id()` to produce the `ContentItem.id` field. The pattern used by each scraper is:

| Scraper | Call pattern |
|---|---|
| `GitHubScraper` (event) | `_generate_id("github", "event", event_id)` |
| `GitHubScraper` (release) | `_generate_id("github", "release", str(release["id"]))` |
| `RSSScraper` | `_generate_id("rss", feed_id, str(hash(entry_id)))` |
| `RedditScraper` | `_generate_id("reddit", subtype, post_id)` |
| `TelegramScraper` | `_generate_id("telegram", channel, msg_id)` |
| `TwitterScraper` | `_generate_id("twitter", "tweet", tweet_id)` |

Sources: [src/scrapers/base.py:36-47]()

---

## Data Flow: External APIs to ContentItem

**Per-scraper external endpoints and ContentItem field mapping**

```mermaid
flowchart LR
    subgraph "External Sources"
        GH["GitHub API"]
        HN["HN Firebase"]
        RSS["RSS/Atom Feeds"]
        RD["Reddit JSON"]
        TG["Telegram Web"]
        GNEWS["Google News RSS"]
        GDELT["GDELT DOC API"]
    end
    
    subgraph "ContentItem fields"
        CI["id\nsource_type\ntitle\nurl\ncontent\nauthor\npublished_at\nmetadata"]
    end

    GH --> CI
    HN --> CI
    RSS --> CI
    RD --> CI
    TG --> CI
    GNEWS --> CI
    GDELT --> CI
```

Sources: [src/scrapers/base.py:8-8](), [docs/configuration.md:106-112]()

---

