<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 7 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/config.example.json](data/config.example.json)
- [data/config.github.json](data/config.github.json)
- [docs/configuration.md](docs/configuration.md)
- [profiles/finance-news/enrichment.md](profiles/finance-news/enrichment.md)
- [profiles/finance-news/profile.json](profiles/finance-news/profile.json)
- [src/models.py](src/models.py)

</details>



This page is a comprehensive technical reference for Horizon's configuration system. It details every field in `data/config.json` (source, AI, and processing settings) and `.env` (API keys and secrets), including types, defaults, and implementation notes.

---

## Configuration File Overview

Horizon uses a hierarchical configuration structure defined by Pydantic models in `src/models.py`. The `StorageManager.load_config()` method handles loading, environment variable expansion, and validation.

**Configuration object model:**

```mermaid
graph TD
    Config["Config [src/models.py]"]
    Config --> version["version: str"]
    Config --> ai["ai: AIConfig"]
    Config --> display["display: DisplayConfig"]
    Config --> sources["sources: SourcesConfig"]
    Config --> processing["processing: ProcessingConfig"]
    Config --> collection["collection: CollectionConfig"]
    Config --> digest["digest: DigestConfig"]
    Config --> webhook["webhook: WebhookConfig"]
    Config --> email["email: EmailConfig"]
    Config --> extractors["extractors: ExtractorConfig"]

    ai --> p_chain["provider_chain: str"]
    ai --> throttle["throttle_sec: float"]
    ai --> con_a["analysis_concurrency: int"]
    ai --> con_e["enrichment_concurrency: int"]

    sources --> twitter["twitter: TwitterConfig"]
    sources --> gdelt["gdelt: GDELTConfig"]
    sources --> gnews["google_news: GoogleNewsConfig"]

    processing --> p_settings["profile_settings: Dict[str, ProfileSetting]"]
```

Sources: [src/models.py:187-203](), [src/models.py:417-434](), [src/storage.py:34-60]()

---

## Top-Level Fields

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `version` | `str` | No | `"1.0"` | Schema version identifier. |
| `ai` | object | **Yes** | — | AI provider settings. |
| `display` | object | No | — | Terminal UI settings. |
| `sources` | object | **Yes** | — | Scraper configurations. |
| `processing` | object | **Yes** | — | Profile discovery and settings. |
| `collection` | object | No | — | Global fetch windows. |
| `digest` | object | No | — | Summary formatting and ordering. |
| `extractors` | object | No | — | Content extraction engine settings. |

Sources: [src/models.py:417-434](), [data/config.example.json:1-43]()

---

## AI Block

Defined by `AIConfig` in `src/models.py`.

| Field | Type | Required | Default | Description |
|---|---|---|---|---|
| `provider` | `AIProvider` | **Yes** | — | Primary provider (e.g., `anthropic`, `openai`). |
| `provider_chain` | `str` | No | `None` | Chain of fallback providers (e.g., `"anthropic,openai"`). |
| `model` | `str` | **Yes** | — | Specific model name. |
| `api_key_env` | `str` | **Yes** | — | Env var name for the API key. |
| `throttle_sec` | `float` | No | `0.0` | Delay between requests. |
| `analysis_concurrency`| `int` | No | `1` | Concurrent scoring/analysis jobs. |
| `enrichment_concurrency`| `int` | No | `1` | Concurrent enrichment/tool-use jobs. |
| `languages` | `List[str]` | No | `["en"]` | Output languages for artifacts. |

**Implementation Detail:** `analysis_concurrency` and `enrichment_concurrency` are enforced via `asyncio.Semaphore` in the `ContentAnalyzer` and `ContentEnricher` classes to prevent rate-limit exhaustion [src/ai/analyzer.py:53-56](), [src/ai/enricher.py:100-105]().

Sources: [src/models.py:187-204](), [docs/configuration.md:106-135]()

---

## Processing Block

Controls the logic for [Processing Profiles](6.5.-Processing-Profiles).

| Field | Type | Default | Description |
|---|---|---|---|
| `profiles_dir` | `str` | `"profiles"` | Directory to scan for profile subfolders. |
| `default_profile` | `str` | `"tech-news"` | Fallback profile if no match is found. |
| `profile_settings` | `dict` | `{}` | Map of profile IDs to `ProfileSetting` objects. |

**ProfileSetting fields:**
- `threshold`: `float` (0-10). Items below this score are filtered out.
- `topic_dedup`: `bool`. Enables/disables semantic deduplication for this profile.

Sources: [src/models.py:408-415](), [docs/configuration.md:71-99]()

---

## Sources Block Reference

### Twitter (`sources.twitter`)
Supports two modes: `apify` (requires API token) or `playwright` (headless browser).

| Field | Type | Default | Description |
|---|---|---|---|
| `mode` | `str` | `"apify"` | `"apify"` or `"playwright"`. |
| `users` | `List[str]` | `[]` | Handles to track. |
| `fetch_reply_text` | `bool` | `false` | Enable second-stage deep comment analysis. |
| `apify` | `object` | — | `api_token_env`, `actor_id` (`altimis/scweet`). |
| `playwright` | `object` | — | `cookie_dir`, `proxy` (server/username/password). |

Sources: [src/models.py:317-347](), [docs/configuration.md:253-300]()

### Google News (`sources.google_news`)
| Field | Type | Default | Description |
|---|---|---|---|
| `query` | `str` | — | Search keywords. |
| `hl` | `str` | `"en-US"` | Language/Host Language code. |
| `gl` | `str` | `"US"` | Geolocation/Country code. |
| `ceid` | `str` | `None` | Custom Search Engine ID. |

Sources: [src/models.py:397-406]()

### GDELT (`sources.gdelt`)
| Field | Type | Default | Description |
|---|---|---|---|
| `query` | `str` | — | GDELT 2.0 DOC API query string. |
| `mode` | `str` | `"ArtList"` | API output mode. |
| `sourcelang` | `str` | `None` | Filter by source language. |
| `sourcecountry`| `str` | `None` | Filter by source country. |

Sources: [src/models.py:385-395]()

---

## Digest and Display

### Display Block
- `icon_style`: `"emoji"`, `"nerd"`, or `"ascii"`. Controls terminal progress bars and logs [docs/configuration.md:48-70]().

### Digest Block
| Field | Type | Default | Description |
|---|---|---|---|
| `max_items` | `int` | `None` | Cap on total items in the final summary. |
| `profile_order` | `List[str]` | `[]` | Section priority in the Markdown output. |
| `category_groups` | `dict` | `{}` | Groups multiple categories under one heading. |

Sources: [src/models.py:270-278](), [data/config.example.json:201-211]()

---

## Notification Blocks

### Webhook
| Field | Type | Description |
|---|---|---|
| `delivery` | `str` | `"summary"` (one post) or `"summary_and_items"` (feed style). |
| `platform` | `str` | `"feishu"`, `"dingtalk"`, `"slack"`, `"discord"`, `"generic"`. |
| `request_body` | `dict` | Template with `#{key}` placeholders. |

**Placeholder Syntax:**
- `#{summary}`: The generated AI summary.
- `#{summary?limit=500}`: Truncated summary.
- `#{message_title}`: Localized date/title.

Sources: [src/notifiers/webhook.py:115-135](), [src/models.py:280-302]()

---

## Environment Variables and Secrets

Horizon resolves configuration dynamically via `StorageManager`.

1.  **Direct Mapping:** Fields like `api_key_env` point to an environment variable name (e.g., `"OPENAI_API_KEY"`) [src/models.py:194]().
2.  **Expansion:** String fields (notably RSS URLs) support `${VAR_NAME}` syntax, expanded at runtime using `os.path.expandvars` [src/storage.py:53-56]().

**Required `.env` variables:**
- `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, etc. (based on `ai.provider`).
- `HORIZON_WEBHOOK_URL` (if webhook is enabled).
- `GITHUB_TOKEN` (optional, for higher rate limits).

Sources: [src/storage.py:53-60](), [docs/configuration.md:110-135]()

---

