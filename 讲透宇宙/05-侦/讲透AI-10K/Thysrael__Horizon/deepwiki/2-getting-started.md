<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/config.example.json](data/config.example.json)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This page covers everything a new user needs to install Horizon, configure credentials, and execute their first run. It describes the setup process at a practical level — prerequisites, dependency installation, credential files, and the `config.json` bootstrap.

For a conceptual explanation of what Horizon does and how its components fit together, see [System Architecture](#3). For a complete field-by-field reference of every configuration option, see [Configuration Reference](#7).

---

## Prerequisites

| Requirement | Minimum Version | Notes |
|---|---|---|
| Python | 3.11 | Specified in [pyproject.toml:7]() |
| `uv` | any recent | Recommended package manager [README.md:12]() |
| An AI provider API key | — | At least one of Anthropic, OpenAI, Gemini, or DeepSeek |
| `git` | any | For cloning the repository |

You must supply at least one AI provider API key. The GitHub token is optional but strongly recommended to avoid rate limiting when using the GitHub scraper.

---

## Setup Flow

**Setup steps from clone to first run:**

```mermaid
flowchart TD
    A["git clone repository"] --> B["Install dependencies\nuv sync OR pip install -e ."]
    B --> C["Create .env\ncp .env.example .env"]
    C --> D["Add API keys to .env"]
    D --> E["Create data/config.json\ncp data/config.example.json data/config.json"]
    E --> F["Edit config.json\n(sources, AI provider)"]
    F --> G["Run: uv run horizon\nOR: horizon --hours 24"]
    G --> H["Output written to\ndata/summaries/horizon-DATE-LANG.md"]
```

Sources: [pyproject.toml:7](), [data/config.example.json:1-197]()

---

## Step 1: Clone and Install

```bash
git clone https://github.com/Thysrael/Horizon
cd Horizon
```

### Installing with `uv` (recommended)

```bash
uv sync
```

### Installing with `pip`

```bash
pip install -e .
```

Both methods install the `horizon` console script entry point defined in [pyproject.toml:40-44](), which maps to `src.main:main`.

### Key Dependencies

The following third-party libraries are installed automatically. Understanding them helps with troubleshooting:

| Package | Version | Role |
|---|---|---|
| `httpx` | ≥0.27.0 | Async HTTP client used by all scrapers |
| `feedparser` | ≥6.0.11 | RSS/Atom feed parsing |
| `anthropic` | ≥0.39.0 | Anthropic (Claude) API client |
| `openai` | ≥1.54.0 | OpenAI and OpenAI-compatible APIs (DeepSeek, etc.) |
| `google-genai` | ≥0.3.0 | Google Gemini API client |
| `pydantic` | ≥2.9.0 | Data model validation |
| `rich` | ≥13.9.0 | Terminal progress output |
| `tenacity` | ≥9.0.0 | Retry/backoff decorators |
| `python-dotenv` | ≥1.0.0 | `.env` file loading |
| `ddgs` | ≥7.0.0 | DuckDuckGo search (used by enricher) |
| `beautifulsoup4` | ≥4.12.0 | HTML parsing (Telegram scraper) |
| `mcp` | ≥1.0.0 | Model Context Protocol support |
| `trafilatura` | ≥2.1.0 | Content extraction from web pages |

Sources: [pyproject.toml:8-25]()

For detailed installation instructions, including Docker-based setup and optional extras (like `twitter` or `openbb`), see [Installation](#2.1).

---

## Step 2: Create `.env`

Copy the example and fill in your keys:

```bash
cp .env.example .env
```

### API Key Reference

| Variable | Required | Notes |
|---|---|---|
| `ANTHROPIC_API_KEY` | One of the AI keys is required | For Claude models |
| `OPENAI_API_KEY` | One of the AI keys is required | For GPT models; also used for DeepSeek/Ollama via `base_url` |
| `GOOGLE_API_KEY` | One of the AI keys is required | For Gemini models |
| `GITHUB_TOKEN` | Optional but recommended | Increases rate limits from 60 to 5000 req/hour |
| `APIFY_TOKEN` | Optional | Used by `TwitterScraper` if using Apify mode |

You only need to provide the key for the AI provider you intend to use in `config.json`.

---

## Step 3: Create `data/config.json`

```bash
cp data/config.example.json data/config.json
```

Then edit `data/config.json` to match your AI provider and desired sources.

### Minimal Working Configuration

The configuration uses a profile-based system to drive AI behavior. A minimal configuration looks like this:

```json
{
  "ai": {
    "provider": "openai",
    "model": "gpt-4",
    "api_key_env": "OPENAI_API_KEY"
  },
  "processing": {
    "profiles_dir": "profiles",
    "default_profile": "tech-news"
  },
  "sources": {
    "hackernews": {
      "enabled": true,
      "fetch_top_stories": 20,
      "min_score": 100,
      "profile": "tech-news"
    }
  }
}
```

### Configuration File Structure

**How config.json maps to system components:**

```mermaid
flowchart LR
    configjson["data/config.json"]

    configjson --> ai_block["ai block\n→ AIConfig"]
    configjson --> sources_block["sources block\n→ SourcesConfig"]
    configjson --> proc_block["processing block\n→ ProcessingConfig"]
    configjson --> digest_block["digest block\n→ DigestConfig"]

    ai_block --> provider["provider\n(anthropic / openai / gemini)"]
    
    sources_block --> github["github\n→ List[GitHubSourceConfig]"]
    sources_block --> rss["rss\n→ List[RSSSourceConfig]"]
    sources_block --> twitter["twitter\n→ TwitterConfig"]

    proc_block --> profiles["profiles_dir\n(points to YAML/MD prompts)"]
    proc_block --> settings["profile_settings\n(thresholds & dedup)"]
```

Sources: [data/config.example.json:1-197](), [pyproject.toml:40-44]()

For details on the `horizon-wizard` interactive setup tool, see [Initial Configuration](#2.2).

---

## Step 4: Run Horizon

Once both files are in place, run:

```bash
# Using uv (recommended)
uv run horizon

# Or if installed via pip
horizon

# Limit the lookback window to the past 24 hours
horizon --hours 24
```

The `--hours` flag controls how far back each scraper looks for new content. The entry point is defined in [pyproject.toml:41]() and resolves to the `main` function in `src/main.py`.

### What Happens on a Successful Run

```mermaid
sequenceDiagram
    participant "CLI (src/main.py)" as CLI
    participant "HorizonOrchestrator" as ORCH
    participant "Scrapers" as SCRAPERS
    participant "ContentAnalyzer" as ANA
    participant "ContentEnricher" as ENR
    participant "DailySummarizer" as SUM
    participant "StorageManager" as STORE

    CLI->>ORCH: "run()"
    ORCH->>SCRAPERS: "fetch(since)"
    SCRAPERS-->>ORCH: "List[ContentItem]"
    ORCH->>ANA: "analyze_batch(items)"
    ANA-->>ORCH: "items with ai_score & profile"
    ORCH->>ENR: "enrich high-scoring items"
    ENR-->>ORCH: "enriched ContentItems (artifacts)"
    ORCH->>SUM: "generate_summary(items)"
    SUM-->>ORCH: "Markdown string"
    ORCH->>STORE: "save_daily_summary()"
    STORE-->>CLI: "horizon-DATE-LANG.md"
```

Sources: [pyproject.toml:41](), [data/config.example.json:1-11]()

---

## Troubleshooting

| Symptom | Likely Cause | Fix |
|---|---|---|
| `FileNotFoundError: data/config.json` | Config file not created | Run `cp data/config.example.json data/config.json` |
| `AuthenticationError` from AI provider | API key missing or wrong in `.env` | Verify key in `.env` matches the provider set in `config.json` |
| GitHub scraper returns 403 | Missing or expired `GITHUB_TOKEN` | Add a valid token to `.env` |
| `horizon: command not found` | Package not installed globally | Use `uv run horizon` or `pip install -e .` |

Sources: [data/config.example.json:1-5](), [pyproject.toml:40-44]()

---

