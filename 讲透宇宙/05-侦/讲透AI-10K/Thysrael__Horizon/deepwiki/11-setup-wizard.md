<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 11 Setup Wizard · fetched 2026-11-19 -->

# Setup Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/presets.json](data/presets.json)
- [src/ai/utils.py](src/ai/utils.py)
- [src/setup/__init__.py](src/setup/__init__.py)
- [src/setup/ai_recommend.py](src/setup/ai_recommend.py)
- [src/setup/presets.py](src/setup/presets.py)
- [src/setup/tag_aliases.py](src/setup/tag_aliases.py)
- [src/setup/wizard.py](src/setup/wizard.py)
- [tests/test_main.py](tests/test_main.py)
- [tests/test_setup_wizard.py](tests/test_setup_wizard.py)

</details>



The `horizon-wizard` is an interactive command-line tool designed to bootstrap the system configuration. It guides users through selecting an AI provider, defining interests, and matching those interests against a curated library of information sources or AI-generated suggestions.

## Execution Flow

The wizard follows a linear progression to build a `Config` object, which is then persisted to the filesystem.

### Main Execution Path
The entry point in `src/setup/wizard.py` coordinates several distinct phases:
1.  **AI Configuration**: Invokes `configure_ai()` to establish the primary LLM provider and API keys [src/setup/wizard.py:61-128]().
2.  **Interest Gathering**: Collects free-form text from the user via `get_interests()` [src/setup/wizard.py:137-151]().
3.  **Source Discovery**: 
    *   Loads local and remote presets using `load_presets()` [src/setup/presets.py:101-134]().
    *   Performs keyword matching with `match_domains()` [src/setup/presets.py:137-178]().
    *   (Optional) Requests AI-driven recommendations via `get_ai_recommendations()` [src/setup/ai_recommend.py:12-61]().
4.  **Selection & Assembly**: Users toggle sources in a `rich.table.Table` via `select_sources()` [src/setup/wizard.py:154-213]().
5.  **Persistence**: The `build_config()` factory creates the `Config` model [src/setup/wizard.py:216-248](), which is merged into the existing `config.json` via `merge_configs()` [src/setup/wizard.py:251-285]().

### Setup Wizard Component Interaction
This diagram maps the logical wizard steps to the internal code entities and data flow.

"Setup Wizard Logic Flow"
```mermaid
graph TD
    subgraph "User Interaction Space"
        Input["User Interests (String)"]
        Selection["Source Selection (UI Table)"]
    end

    subgraph "Code Entity Space: src/setup/"
        Wizard["wizard.py: main()"]
        AI_Config["configure_ai()"]
        Presets["presets.py: load_presets()"]
        Matcher["presets.py: match_domains()"]
        AI_Rec["ai_recommend.py: get_ai_recommendations()"]
        Builder["wizard.py: build_config()"]
    end

    subgraph "External/Storage Space"
        API["Horizon API (Presets)"]
        LocalFile["data/presets.json"]
        FinalConfig["data/config.json"]
    end

    Wizard --> AI_Config
    AI_Config -.-> Wizard
    Wizard --> Input
    Input --> Matcher
    Presets --> API
    Presets --> LocalFile
    Presets --> Matcher
    Matcher --> Selection
    AI_Rec -- "origin='ai'" --> Selection
    Selection --> Builder
    Builder --> FinalConfig
```
Sources: `[src/setup/wizard.py:1-285]()`, `[src/setup/presets.py:1-178]()`, `[src/setup/ai_recommend.py:1-61]()`

## AI Configuration (`configure_ai`)

This function handles the setup of the `AIConfig` model. It supports multiple providers defined in the `AIProvider` enum [src/models.py:21]().

*   **Provider Selection**: Users choose from `openai`, `anthropic`, `gemini`, `deepseek`, and others [src/setup/wizard.py:72-80]().
*   **Environment Mapping**: It suggests standard environment variable names (e.g., `OPENAI_API_KEY`) based on `AI_PROVIDER_DEFAULTS` and checks if they are currently set in the environment or `.env` file [src/setup/wizard.py:82-111]().
*   **Ollama Support**: Special handling for local Ollama instances, allowing an empty API key and custom `base_url` [src/setup/wizard.py:87-92]().
*   **Multilingual Support**: Users specify a comma-separated list of output languages (defaulting to `zh,en`), which is stored in `AIConfig.languages` [src/setup/wizard.py:113-127]().

Sources: `[src/setup/wizard.py:61-128]()`, `[src/models.py:21-22]()`

## The Presets System

The presets system provides a curated library of domains (e.g., "AI/ML", "Systems") containing pre-configured scrapers.

### Data Sourcing
The wizard uses `load_presets()` which implements a tiered loading strategy:
1.  **Remote API**: Attempts to fetch from `HORIZON_API_URL` (default: `https://horizon1123.top`) [src/setup/presets.py:18-31]().
2.  **Transformation**: The remote response is transformed from the site's format to the internal `domain` format via `_transform_api_response()` [src/setup/presets.py:50-98](). This includes converting enum IDs like `AI_ML` to kebab-case `ai-ml`.
3.  **Local Fallback**: If the API is unreachable or `HORIZON_OFFLINE` is set, it loads from `data/presets.json` [src/setup/presets.py:118-134]().

### Matching Algorithm (`match_domains`)
Matching is performed using a weighted keyword scoring system:
*   **Domain Keywords**: If a keyword from `domain["keywords"]` is found in the user's input, the score increases by `1.0` [src/setup/presets.py:164-166]().
*   **Source Tags**: If a tag from a specific source within a domain matches, the score increases by `0.3` [src/setup/presets.py:168-171]().
*   **Normalization**: The final score is normalized by the total number of keywords. Domains exceeding a `threshold` (default 0.1) are returned [src/setup/presets.py:173-175]().

### Multilingual Tag Aliases
To support cross-lingual matching (e.g., matching "人工智能" when the preset tag is "ai"), the wizard utilizes `src/setup/tag_aliases.py`. 
*   **`TAG_ALIASES`**: A dictionary mapping canonical tags to lists of variations and translations [src/setup/tag_aliases.py:7-101]().
*   **`_tag_matches_input`**: Checks both the tag and its aliases against user tokens using `get_tag_aliases()` [src/setup/presets.py:205-214]().

Sources: `[src/setup/presets.py:1-214]()`, `[src/setup/tag_aliases.py:1-121]()`, `[data/presets.json:1-164]()`

## AI-Driven Recommendations

If an AI provider is configured and an API key is available (or using Ollama), the wizard invokes the `ai_recommend` module [src/setup/wizard.py:131-134]().

*   **Context Injection**: The prompt includes the user's interests and the list of already selected preset sources to ensure variety and avoid redundancy [src/setup/ai_recommend.py:33-42]().
*   **Prompting**: Uses `RECOMMEND_SYSTEM` and `RECOMMEND_USER` templates to request a JSON response containing source types and configurations [src/setup/ai_recommend.py:44-48]().
*   **Parsing**: Uses `parse_json_response()` from `src/ai/utils.py` to robustly extract the JSON payload from the LLM's output [src/setup/ai_recommend.py:52-56]().

Sources: `[src/setup/ai_recommend.py:1-71]()`, `[src/ai/utils.py:8-60]()`, `[src/setup/wizard.py:131-134]()`

## Configuration Factory and Merging

Once the user confirms the selection, the system converts the raw dictionary data into structured Pydantic models.

### `build_config`
This function maps source types (e.g., `github_user`, `rss`, `reddit_subreddit`) to their respective configuration classes:
*   `GitHubSourceConfig` [src/setup/wizard.py:240-241]()
*   `RSSSourceConfig` [src/setup/wizard.py:242-243]()
*   `RedditSubredditConfig` / `RedditUserConfig` [src/setup/wizard.py:244-245]()
*   `TelegramChannelConfig` [src/setup/wizard.py:246-247]()

It returns a complete `Config` object containing the `AIConfig` and a `SourcesConfig` populated with the chosen items [src/setup/wizard.py:216-248]().

### `merge_configs`
To ensure the wizard is idempotent and does not overwrite existing manual configurations, `merge_configs()` is used:
*   **AI Merging**: Updates the `ai` block with the new configuration [src/setup/wizard.py:261-262]().
*   **Source Deduplication**: For list-based sources (RSS, GitHub, Reddit, Telegram), it appends new sources only if they don't already exist. It identifies duplicates by comparing URLs for RSS or usernames/repos for social sources [src/setup/wizard.py:266-282]().
*   **Preservation**: Non-conflicting settings in `collection`, `digest`, `email`, and `webhook` are preserved from the existing configuration [src/setup/wizard.py:263-264]().

### Configuration Assembly Data Flow
This diagram illustrates how disparate source data is unified into the final `Config` structure.

"Config Assembly and Merging"
```mermaid
graph LR
    subgraph "Input Sources"
        P_Src["Preset Sources (Dict)"]
        A_Src["AI Sources (Dict)"]
    end

    subgraph "Factory: build_config()"
        Map["Type Mapper"]
        GH["GitHubSourceConfig"]
        RSS["RSSSourceConfig"]
        RED["RedditConfig"]
    end

    subgraph "Persistence: merge_configs()"
        Existing["Existing config.json"]
        Merge["Deduplication Logic"]
        Save["StorageManager.save_config()"]
    end

    P_Src --> Map
    A_Src --> Map
    Map --> GH
    Map --> RSS
    Map --> RED
    GH --> Merge
    RSS --> Merge
    RED --> Merge
    Existing --> Merge
    Merge --> Save
```
Sources: `[src/setup/wizard.py:216-285]()`, `[tests/test_setup_wizard.py:111-180]()`

---

