<!-- source: DeepWiki mcp.deepwiki.com · repo koala73/worldmonitor · page 7 Data Processing & Analysis · fetched 2026-11-19 -->

# Data Processing & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/BreakingNewsBanner.ts](src/components/BreakingNewsBanner.ts)
- [src/components/InsightsPanel.ts](src/components/InsightsPanel.ts)
- [src/components/IntelligenceGapBadge.ts](src/components/IntelligenceGapBadge.ts)
- [src/components/NewsPanel.ts](src/components/NewsPanel.ts)
- [src/components/SignalModal.ts](src/components/SignalModal.ts)
- [src/components/StoryModal.ts](src/components/StoryModal.ts)
- [src/components/StrategicRiskPanel.ts](src/components/StrategicRiskPanel.ts)
- [src/services/analysis-core.ts](src/services/analysis-core.ts)
- [src/services/cached-risk-scores.ts](src/services/cached-risk-scores.ts)
- [src/services/clustering.ts](src/services/clustering.ts)
- [src/services/correlation.ts](src/services/correlation.ts)
- [src/services/cross-module-integration.ts](src/services/cross-module-integration.ts)
- [src/services/data-freshness.ts](src/services/data-freshness.ts)
- [src/services/focal-point-detector.ts](src/services/focal-point-detector.ts)
- [src/services/rss.ts](src/services/rss.ts)
- [src/services/signal-aggregator.ts](src/services/signal-aggregator.ts)
- [src/services/story-data.ts](src/services/story-data.ts)
- [src/services/story-renderer.ts](src/services/story-renderer.ts)
- [src/services/temporal-baseline.ts](src/services/temporal-baseline.ts)
- [src/services/threat-classifier.ts](src/services/threat-classifier.ts)
- [src/services/trending-keywords.ts](src/services/trending-keywords.ts)
- [src/services/velocity.ts](src/services/velocity.ts)
- [src/utils/analysis-constants.ts](src/utils/analysis-constants.ts)
- [src/utils/index.ts](src/utils/index.ts)
- [src/utils/signal-quality.ts](src/utils/signal-quality.ts)
- [tests/cached-risk-scores.test.mts](tests/cached-risk-scores.test.mts)
- [tests/frontend-cii-source-of-truth.test.mts](tests/frontend-cii-source-of-truth.test.mts)
- [tests/intelligence-gap-badge-polling.test.mts](tests/intelligence-gap-badge-polling.test.mts)
- [tests/mcp-connect-modal-interval.test.mts](tests/mcp-connect-modal-interval.test.mts)
- [tests/signal-quality.test.mts](tests/signal-quality.test.mts)
- [tests/summary-cache-capacity.test.mts](tests/summary-cache-capacity.test.mts)

</details>



## Purpose and Scope

The Data Processing & Analysis layer transforms raw data from external sources into actionable intelligence through clustering, classification, military surge detection, and correlation analysis. This page provides an overview of the processing pipeline and its core operations.

For details on specific components:
- **News clustering & analysis** (Jaccard similarity, inverted index) is detailed in [News Clustering & Analysis](#7.1)
- **AI classification & threat detection** (Keyword and ML categorization) is explained in [AI Classification & Threat Detection](#7.2)
- **Military surge analysis** (Theater posture, vessel augmentation) is documented in [Military Surge Analysis](#7.3)
- **Correlation & signal detection** (Cross-module signal integration) is covered in [Correlation & Signal Detection](#7.4)
- **AI/ML worker infrastructure** (Transformers.js, T5, embeddings) is covered in [ML Worker & Browser-Side AI](#8.1)

---

## Processing Pipeline Architecture

The data processing layer sits between ingestion and presentation, transforming raw data streams into intelligence products. Processing occurs in multiple stages with progressive enrichment.

**Diagram: End-to-End Processing Flow**

```mermaid
graph TB
    subgraph "Input Sources"
        RSS["RSS Feeds<br/>(100+ sources)"]
        PROTESTS["Protest Data<br/>(ACLED/GDELT)"]
        MILITARY["Military Data<br/>(ADS-B/AIS)"]
        MARKETS["Market Data<br/>(stocks/crypto)"]
    end
    
    subgraph "Stage 1: Initial Processing"
        RSS --> CLASSIFY["Threat Classification<br/>classifyByKeyword()"]
        RSS --> GEO["Geo-location<br/>inferGeoHubsFromTitle()"]
        CLASSIFY --> ENRICH["Enriched NewsItem[]"]
        GEO --> ENRICH
    end
    
    subgraph "Stage 2: Clustering"
        ENRICH --> WORKER["analysisWorker<br/>clusterNewsCore()"]
        WORKER --> JACCARD["Jaccard Similarity<br/>SIMILARITY_THRESHOLD = 0.5"]
        JACCARD --> CLUSTERS["ClusteredEvent[]"]
    end
    
    subgraph "Stage 3: Quality & Velocity"
        CLUSTERS --> ISQ["Intelligence Signal Quality<br/>computeISQ()"]
        CLUSTERS --> TRENDING["Trending Detection<br/>ingestHeadlines()"]
        ISQ --> ENRICHED["Enriched Clusters<br/>w/ ISQ + velocity"]
        TRENDING --> ENRICHED
    end
    
    subgraph "Stage 4: Correlation Analysis"
        ENRICHED --> CORR["calculateStrategicRiskOverview()"]
        PROTESTS --> CORR
        MILITARY --> CORR
        CORR --> SIGNALS["UnifiedAlert[]<br/>(CII, Convergence, etc)"]
    end
    
    subgraph "Stage 5: AI Summarization"
        ENRICHED --> SELECT["InsightsPanel.updateInsights()"]
        SELECT --> GEN["generateSummary()<br/>fallback chain"]
        GEN --> BRIEF["World Brief"]
    end
    
    subgraph "Output Products"
        ENRICHED --> PANELS["NewsPanel / InsightsPanel"]
        SIGNALS --> MODAL["SignalModal / IntelligenceFindingsBadge"]
        BRIEF --> INSIGHTS["InsightsPanel Brief Display"]
    end
```

**Sources:** [src/services/rss.ts:4-12](), [src/services/summarization.ts:1-50](), [src/components/InsightsPanel.ts:151-180](), [src/services/cross-module-integration.ts:149-204](), [src/utils/signal-quality.ts:41-92]()

---

## Core Processing Operations

### Clustering Engine

The clustering engine groups similar news items using Jaccard similarity to deduplicate headlines and identify emerging stories.

- **Similarity Threshold**: `SIMILARITY_THRESHOLD = 0.5` is the default for grouping related headlines [src/utils/analysis-constants.ts:11-11]().
- **Tokenization**: Headlines are cleaned using `STOP_WORDS` to focus on significant entities and verbs [src/utils/analysis-constants.ts:13-23]().
- **Virtualization**: Large sets of clusters are rendered in the `NewsPanel` using `WindowedList` to maintain performance [src/components/NewsPanel.ts:85-100]().

**Sources:** [src/utils/analysis-constants.ts:10-23](), [src/components/NewsPanel.ts:1-43]()

---

### Intelligence Signal Quality (ISQ)

The system calculates an **Intelligence Signal Quality (ISQ)** score for news clusters to determine their importance and "signal-to-noise" ratio [src/utils/signal-quality.ts:41-92]().

- **Input Parameters**: The `computeISQ` function takes `SignalQualityInput` including confidence, intensity, timeliness, and expectation gap [src/utils/signal-quality.ts:41-41]().
- **Expectation Gap**: Measures how "novel" a story is. If a country is already a focal point, the gap is lower; if a country is absent from focal data but has news, the gap is higher [src/utils/signal-quality.ts:67-76]().
- **Severity Scoring**: Breaking news triggers a threat level classification (`critical`, `high`, `medium`, `low`) which heavily weights the ISQ [src/services/threat-classifier.ts:29-35]().

**Sources:** [src/utils/signal-quality.ts:1-92](), [src/components/InsightsPanel.ts:151-160](), [src/services/threat-classifier.ts:29-35]()

---

### Military Surge Analysis

The system analyzes real-time military data to detect concentrations and posture changes.

- **Theater Posture**: `getCachedPosture` provides the current calculated state of military theaters based on flight and vessel movements [src/services/cached-theater-posture.ts:1-20]().
- **Context Injection**: Posture data is injected into the AI summarization pipeline via `getTheaterPostureContext` to ground LLM deductions in physical military movements [src/components/InsightsPanel.ts:89-114]().
- **Alert Generation**: Significant surges trigger `UnifiedAlert` objects with `priority` levels based on the intensity of the movement [src/services/cross-module-integration.ts:12-31]().

**Sources:** [src/components/InsightsPanel.ts:89-114](), [src/services/cross-module-integration.ts:10-50]()

---

### Correlation & Signal Detection

The correlation system identifies relationships between disparate data streams to generate alerts.

- **Strategic Risk Overview**: `calculateStrategicRiskOverview` aggregates convergence alerts, CII deviations, and military posture into a composite score [src/services/cross-module-integration.ts:89-101]().
- **Geographic Convergence**: `detectConvergence` identifies areas where multiple types of events (protests, conflict, news) overlap geographically [src/services/geo-convergence.ts:1-50]().
- **Deduplication**: `addAndMergeAlert` ensures that similar alerts within a time/distance window are combined to prevent alert fatigue [src/services/cross-module-integration.ts:203-204]().

**Sources:** [src/services/cross-module-integration.ts:89-204](), [src/components/StrategicRiskPanel.ts:98-176]()

---

## AI Summarization & World Briefing

The `generateSummary` service uses a multi-tier fallback chain to ensure high-availability summarization [src/services/summarization.ts:1-10]().

**Diagram: Summarization & Context Space**

```mermaid
graph LR
    subgraph "Code Entity Space"
        IP["InsightsPanel.ts"]
        GEN["generateSummary()"]
        RPC["IntelligenceServiceClient"]
        MLW["mlWorker.ts"]
    end

    subgraph "Natural Language Space"
        BRIEF["World Brief"]
        CONTEXT["Theater Posture Context"]
        LANG["i18n (12 languages)"]
    end

    IP -->|collects| CONTEXT
    IP -->|calls| GEN
    GEN -->|Tier 1-3| RPC
    GEN -->|Tier 4 Fallback| MLW
    RPC -->|produces| BRIEF
    MLW -->|produces| BRIEF
    BRIEF -->|translated via| LANG
```

**Key Features:**
- **Persistent Caching**: The "World Brief" is cached in IndexedDB via `setPersistentCache` to allow "early paint" on application load [src/components/InsightsPanel.ts:117-149]().
- **Contextual Grounding**: Summaries are grounded using RSS descriptions (`currentBodies`) to prevent LLM hallucinations [src/components/NewsPanel.ts:59-65]().
- **Framework Support**: Analysis can be filtered through different intelligence frameworks (e.g., DIME, PMESII) via `FrameworkSelector` [src/components/InsightsPanel.ts:70-75]().

**Sources:** [src/services/summarization.ts:1-20](), [src/components/InsightsPanel.ts:117-149](), [src/components/NewsPanel.ts:59-65]()

---

## Trending & Entity Extraction

The system monitors keyword trends to identify emerging signals.

- **Keyword Classification**: `classifyByKeyword` maps headlines to categories like `military`, `conflict`, or `cyber` based on extensive dictionaries [src/services/threat-classifier.ts:53-230]().
- **Suppression**: A comprehensive set of `SUPPRESSED_TRENDING_TERMS` (e.g., "reuters", "exclusive", "update") filters out noise from the trending engine [src/utils/analysis-constants.ts:45-146]().
- **Entity Extraction**: `extractEntitiesFromTitle` identifies countries and organizations to facilitate geographic indexing [src/components/InsightsPanel.ts:26-27]().

**Sources:** [src/services/threat-classifier.ts:53-230](), [src/utils/analysis-constants.ts:45-146]()

---

