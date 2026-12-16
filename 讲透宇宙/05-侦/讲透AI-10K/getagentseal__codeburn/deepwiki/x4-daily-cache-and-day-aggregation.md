<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page Daily Cache and Day Aggregation · fetched 2026-11-19 -->

# Daily Cache and Day Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/upgrade-path.yml](.github/workflows/upgrade-path.yml)
- [scripts/upgrade-path/gen-corpus.mjs](scripts/upgrade-path/gen-corpus.mjs)
- [scripts/upgrade-path/run.mjs](scripts/upgrade-path/run.mjs)
- [src/daily-cache.ts](src/daily-cache.ts)
- [src/day-aggregator.ts](src/day-aggregator.ts)
- [tests/daily-cache-carry-forward.test.ts](tests/daily-cache-carry-forward.test.ts)
- [tests/daily-cache-degraded-completeness.test.ts](tests/daily-cache-degraded-completeness.test.ts)
- [tests/daily-cache-tz-dedup.test.ts](tests/daily-cache-tz-dedup.test.ts)
- [tests/daily-cache-version-rederivation.test.ts](tests/daily-cache-version-rederivation.test.ts)
- [tests/daily-cache.test.ts](tests/daily-cache.test.ts)
- [tests/day-aggregator.test.ts](tests/day-aggregator.test.ts)

</details>



## Purpose and Scope

This page documents the subsystem responsible for long-term persistence and calendar-day aggregation of AI coding assistant costs, token usage, and behavioral insights. It covers `src/day-aggregator.ts`, which transforms project session summaries into daily rollups, and `src/daily-cache.ts`, which manages durable storage, multi-version migration, completeness guarantees, timezone shifts, and carry-forward days.

Sources: [src/day-aggregator.ts:1-143](), [src/daily-cache.ts:1-109]()

---

## 1. Day Aggregation Pipeline

The day aggregator processes raw project session summaries into granular `DailyEntry` records [src/day-aggregator.ts:56-143](). Because transcription files are ephemeral (e.g., Claude Code pruning transcripts after ~30 days), this aggregation is critical for preserving permanent historical dashboards.

### Call-Derived vs. Turn-Level Bucketing

`aggregateProjectsIntoDays` applies two distinct bucketing strategies to handle turns that straddle midnight (addressing issue #852):
1. **Call-Derived Values** (cost, savings, API calls, token counts, model breakdowns, and provider slices) are bucketed under each individual call's own local date timestamp [src/day-aggregator.ts:97-115](). This ensures day-by-day stats reconcile exactly with time-range parser queries.
2. **Turn-Level Judgments** (category assignments, `editTurns`, and `oneShotTurns`) remain anchored to the turn's primary timestamp (the user message time or first surviving call) [src/day-aggregator.ts:97-115]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Project Sessions"] --> B["Session Parser"]
    end

    subgraph "Code Entity Space"
        B --> C["aggregateProjectsIntoDays()"]
        C --> D["dateKey()"]
        C --> E["dateKeyInTz()"]
        C --> F["isBehavioralTurn()"]
        D --> G["DailyEntry collection"]
        E --> G
        F --> G
    end
```
Sources: [src/day-aggregator.ts:56-143](), [tests/day-aggregator.test.ts:77-134]()

---

## 2. Daily Cache Structure and Version Lifecycle

The daily cache is stored on disk under the CodeBurn cache directory managed by `src/daily-cache.ts`. It tracks a strict schema version (`DAILY_CACHE_VERSION`) to detect when upstream accounting changes require historical re-derivation [src/daily-cache.ts:9-109]().

### Version Bumping and Invalidation

When breaking changes occur (e.g., corrected provider pricing models, token attribution fixes, or prompt-structure parsing adjustments), `DAILY_CACHE_VERSION` is incremented. 
* Caches older than `MIN_SUPPORTED_VERSION` cannot be safely adopted as finalized bases.
* Instead of discarding history, older versions are adopted as carried baselines, and a global re-derivation pass reconstructs all days from the warm session cache [src/daily-cache.ts:35-76]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Disk Cache File Load"] --> B["Version Check"]
    end

    subgraph "Code Entity Space"
        B --> C["loadDailyCache()"]
        C --> D["isMigratableCache()"]
        D -- "Supported" --> E["adoptOlderDailyCaches()"]
        D -- "Too Old / Outdated" --> F["ensureCacheHydrated()"]
        F --> G["Re-derive from Session Cache"]
        E --> H["Return Valid DailyCache"]
        G --> H
    end
```
Sources: [src/daily-cache.ts:1-1462](), [tests/daily-cache.test.ts:55-117]()

---

## 3. Durable Carry-Forward and Completeness Degradation

CodeBurn implements a "never-lose history" guarantee. If session transcripts have been deleted from disk, historical days surviving only in the daily cache must not be destroyed during partial re-parses or configuration changes.

### Merging and Partial Survival

When a new parse runs, `mergeDayEntries` combines newly derived days (primary) with older cached days (secondary) [tests/daily-cache-carry-forward.test.ts:69-162](). 
* **Provider-Level Slicing:** If a fresh parse successfully covers Codex but misses an older Claude session, the historical Claude provider slice is carried forward.
* **Completeness Degradation:** If a parse run encounters missing files or incomplete hydration, `complete` is set to `false`, and the watermark is prevented from advancing past unverified time ranges [tests/daily-cache-degraded-completeness.test.ts:91-123]().

Sources: [tests/daily-cache-carry-forward.test.ts:69-175](), [tests/daily-cache-degraded-completeness.test.ts:91-177]()

---

## 4. Timezone Deduplication and Re-derivation

Users frequently travel or update their local system timezones, which can shift timestamps across calendar date boundaries.

### Timezone Tracking (`tzKey`)

The daily cache records the IANA timezone key (`tzKey`) under which it was computed [tests/daily-cache-tz-dedup.test.ts:157-167](). If the current runtime timezone differs from the cached `tzKey`:
* `dateKeyInTz` re-evaluates timestamps under the historical timezone [src/day-aggregator.ts:37-46]().
* Straddling turns that migrated across midnight are identified and cleanly re-bucketed without dropping or double-counting costs [tests/daily-cache-tz-dedup.test.ts:139-150]().

Sources: [src/day-aggregator.ts:37-46](), [tests/daily-cache-tz-dedup.test.ts:1-194]()

---

## 5. Upgrade-Path Corpus Tests

To guarantee that users upgrading from older published releases (e.g., `0.9.20`) do not experience data corruption or schema failure, CodeBurn maintains an automated upgrade test runner.

### Test Execution Pipeline

`scripts/upgrade-path/run.mjs` executes an integration suite across operating systems:
1. Generates a deterministic multi-provider fixture corpus using `scripts/upgrade-path/gen-corpus.mjs`.
2. Installs the older published CLI (`codeburn@0.9.20`) into an isolated global prefix to write a legacy cache (`session-cache.v7` and `daily-cache.v17`) [scripts/upgrade-path/run.mjs:1-34]().
3. Installs the current workspace build against the identical user directory.
4. Asserts that migration succeeds, payloads match, worker determinism holds, and serve-mode socket smoke tests pass [scripts/upgrade-path/run.mjs:1-15]().

Sources: [scripts/upgrade-path/run.mjs:1-133](), [scripts/upgrade-path/gen-corpus.mjs:1-51](), [.github/workflows/upgrade-path.yml:1-53]()

---

