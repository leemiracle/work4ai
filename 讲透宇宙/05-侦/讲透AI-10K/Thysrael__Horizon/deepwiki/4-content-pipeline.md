<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 4 Content Pipeline · fetched 2026-11-19 -->

# Content Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/models.py](src/models.py)
- [src/orchestrator.py](src/orchestrator.py)

</details>



This page describes the end-to-end pipeline that runs each time `horizon` is invoked: how raw content items are fetched, filtered, analyzed, and turned into Markdown summaries. The central coordinator is `HorizonOrchestrator` in [src/orchestrator.py:168]().

For details on the orchestrator's constructor, progress reporting, and storage interaction, see [Orchestrator](#4.1). For the AI processing stages (scoring, enrichment, summarization) specifically, see [AI Processing Pipeline](#6). For the data structures flowing between stages, see [Data Models](#4.2).

---

## Pipeline Overview

Every run of `horizon` passes all content through the same sequential stages. The orchestrator's `run()` method in [src/orchestrator.py:465-748]() directly sequences each stage, passing the output of one as the input to the next.

**Pipeline Stage Diagram**

```mermaid
flowchart LR
    A["Stage 1\nTime Window"] --> B["Stage 2\nFetch"]
    B --> C["Stage 3\nCross-Source\nDedup"]
    C --> D["Stage 4\nClassification"]
    D --> E["Stage 5\nAI Scoring"]
    E --> F["Stage 6\nThreshold\nFilter"]
    F --> G["Stage 7\nTopic Dedup"]
    G --> H["Stage 8\nEnrichment"]
    H --> I["Stage 9\nSummary +\nPersist"]
```

Sources: [src/orchestrator.py:465-748]()

---

## Stage 1: Time Window Determination

The orchestrator calls `_determine_time_window()` [src/orchestrator.py:843-855]() to compute the `since` timestamp. This is a `datetime` value representing the earliest acceptable publication time for any fetched item.

| Parameter | Source | Default |
|---|---|---|
| `force_hours` | CLI argument (`--hours N`) | `None` |
| `time_window_hours` | `FilteringConfig.time_window_hours` in `config.json` | `24` |

If `force_hours` is provided, it overrides the config value. All subsequent scraper calls receive this `since` value and skip items published before it [src/orchestrator.py:846-852]().

Sources: [src/orchestrator.py:843-855](), [src/models.py:466-470]()

---

## Stage 2: Fetch

`fetch_all_sources(since)` [src/orchestrator.py:857-945]() instantiates all enabled scrapers and runs them concurrently using `asyncio.gather`. A single shared `httpx.AsyncClient` (timeout 30 seconds) is passed to every scraper.

**Scraper instantiation and concurrent dispatch**

```mermaid
flowchart TD
    ORC["HorizonOrchestrator\n.fetch_all_sources()"]
    CL["httpx.AsyncClient\ntimeout=30.0"]
    
    ORC --> CL
    ORC --> T1["_fetch_with_progress\n('GitHub', GitHubScraper)"]
    ORC --> T2["_fetch_with_progress\n('Hacker News', HackerNewsScraper)"]
    ORC --> T3["_fetch_with_progress\n('RSS Feeds', RSSScraper)"]
    ORC --> T4["_fetch_with_progress\n('Reddit', RedditScraper)"]
    ORC --> T5["_fetch_with_progress\n('Twitter', TwitterScraper)"]

    AG["asyncio.gather(*tasks)"]
    T1 & T2 & T3 & T4 & T5 --> AG
    AG -->|"List[ContentItem]"| RES["Flattened result list"]
```

Each scraper is only instantiated if its source is enabled in `SourcesConfig` [src/orchestrator.py:875-927](). A scraper that raises an exception is caught by `asyncio.gather(return_exceptions=True)` and reported; the remaining results are still used [src/orchestrator.py:935-944]().

The helper `_fetch_with_progress` [src/orchestrator.py:947-975]() wraps each scraper call and prints a per-sub-source item count breakdown using `rich.console`.

Sources: [src/orchestrator.py:857-975](), [src/models.py:348-433]()

---

## Stage 3: Cross-Source Deduplication

`merge_cross_source_duplicates(items)` [src/orchestrator.py:53-79]() groups all fetched `ContentItem` [src/models.py:103]() objects by a normalized form of their URL, then merges groups with more than one member.

**URL normalization** via `_deduplication_url_key` [src/orchestrator.py:53-79]() strips `www.` prefixes, trailing slashes, and tracking parameters (like `utm_` or `fbclid`) to produce a stable identity key.

**Merge rules:**

| Aspect | Behavior |
|---|---|
| Primary item | The item with the longest `content` string in the group [src/orchestrator.py:1016]() |
| Metadata | Fields from secondary items are merged into primary metadata [src/orchestrator.py:1026]() |
| Content | Secondary item content is appended to primary content with a `--- From {source_type} ---` separator [src/orchestrator.py:1029-1031]() |
| `merged_sources` | A list of all contributing `source_type` values is added to `primary.metadata` [src/orchestrator.py:1034]() |

Sources: [src/orchestrator.py:53-79](), [src/orchestrator.py:986-1038]()

---

## Stage 4: Classification

`_classify_content(items)` [src/orchestrator.py:1134-1148]() assigns a processing profile to each item. It uses the `ContentClassifier` to resolve profiles based on:
1. **Source Overrides**: If a source config defines a `profile` field [src/models.py:225]().
2. **AI Match**: If no override exists, an AI model selects the best matching profile from the `ProfileRegistry` [src/processing/__init__.py:126]().

Sources: [src/orchestrator.py:1134-1148](), [src/ai/classifier.py:15]()

---

## Stage 5: AI Scoring

`_analyze_content(items)` [src/orchestrator.py:1150-1164]() calls `ContentAnalyzer.analyze_batch(items)`. The analyzer uses the profile-specific `analysis.md` prompt to write back a `ContentAnalysis` object [src/models.py:58]() to the item's `processing` field:

- `score` — float 0–10
- `reason` — brief explanation
- `summary` — short summary
- `tags` — list of topic tags

For details on prompt templates and batch mechanics, see [Content Analyzer and Classifier](#6.1).

Sources: [src/orchestrator.py:1150-1164](), [src/models.py:95-101]()

---

## Stage 6: Threshold Filtering

After scoring, the orchestrator applies a filter in the `run()` method [src/orchestrator.py:549-565](). It checks the `threshold` defined in `profile_settings` for the item's assigned profile.

```python
settings = self.config.processing.profile_settings.get(profile_id)
threshold = settings.threshold if settings else 7.0
if item.processing.analysis.score >= threshold:
    important_items.append(item)
```

Items are then sorted descending by `score` [src/orchestrator.py:575]().

Sources: [src/orchestrator.py:549-575](), [src/models.py:521-525]()

---

## Stage 7: Topic Deduplication

`merge_topic_duplicates(items)` [src/orchestrator.py:1079-1114]() removes semantically redundant items. It iterates over the score-sorted list and compares each candidate against already-accepted items.

**Duplicate detection criteria:**
- **Jaccard similarity** of title tokens ≥ `topic_dedup` threshold (default 0.33) [src/orchestrator.py:1099]().
- **Tag overlap**: ≥ 2 shared `tags` AND title Jaccard ≥ 0.15 [src/orchestrator.py:1102-1104]().

When a duplicate is detected, `_merge_item_content` [src/orchestrator.py:1069-1077]() appends the lower-scored item's content into the higher-scored item to preserve context.

Sources: [src/orchestrator.py:1039-1114]()

---

## Stage 8: Enrichment

`_enrich_important_items(items)` [src/orchestrator.py:1116-1132]() runs a deep analysis pass on items that survived filtering.

This stage creates a `ContentEnricher` [src/ai/enricher.py:116]() and calls `enrich_batch(items)`. Per item, enrichment performs:
1. **Tool Planning**: AI identifies what information is missing.
2. **Execution**: `WebSearchTool` fetches context from DuckDuckGo [src/ai/enricher.py:37]().
3. **Generation**: AI generates localized `ContentArtifact` blocks (e.g., "Background", "Technical Analysis") [src/models.py:86]().

For full details, see [Content Enricher](#6.2).

Sources: [src/orchestrator.py:1116-1132](), [src/ai/enricher.py:116-248]()

---

## Stage 9: Summary Generation and Persistence

For each language in `config.ai.languages`, the orchestrator:

1. Calls `DailySummarizer.generate_summary()` [src/orchestrator.py:614](), returning a Markdown string.
2. Calls `StorageManager.save_daily_summary()` to write to `data/summaries/` [src/orchestrator.py:618]().
3. Writes to `docs/_posts/{date}-summary-{lang}.md` with Jekyll front matter [src/orchestrator.py:625-650]().

**Output flow per language**

```mermaid
flowchart LR
    SUM["DailySummarizer\n.generate_summary()"]
    SUMMD["Markdown string"]
    SM["StorageManager\n.save_daily_summary()"]
    DS["data/summaries/\nhorizon-DATE-LANG.md"]
    JEKYLL["docs/_posts/\nDATE-summary-LANG.md"]
    FM["Jekyll front matter\n(layout, title, date, lang)"]

    SUM --> SUMMD
    SUMMD --> SM --> DS
    SUMMD --> FM --> JEKYLL
```

Sources: [src/orchestrator.py:611-650](), [src/storage/manager.py:84-106]()

---

