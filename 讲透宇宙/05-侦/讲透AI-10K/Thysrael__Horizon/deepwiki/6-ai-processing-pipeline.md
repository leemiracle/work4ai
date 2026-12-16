<!-- source: DeepWiki mcp.deepwiki.com · repo Thysrael/Horizon · page 6 AI Processing Pipeline · fetched 2026-11-19 -->

# AI Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [src/ai/analyzer.py](src/ai/analyzer.py)
- [src/ai/client.py](src/ai/client.py)
- [src/ai/enricher.py](src/ai/enricher.py)
- [src/ai/prompting/enrichment.py](src/ai/prompting/enrichment.py)
- [src/ai/summarizer.py](src/ai/summarizer.py)
- [tests/test_enricher.py](tests/test_enricher.py)
- [tests/test_minimax_client.py](tests/test_minimax_client.py)

</details>



This page describes the three sequential AI stages that transform scraped `ContentItem` objects into a high-quality daily digest: **Content Analysis**, **Content Enrichment**, and **Daily Summary Generation**. It also explains the `AIClient` abstraction that decouples these stages from provider-specific SDKs and the **Processing Profiles** that drive all AI behavior.

For the broader pipeline context (fetching, deduplication, threshold filtering) see the [Content Pipeline](#4) page. For detailed coverage of each stage, see the child pages: [Content Analyzer and Classifier](#6.1), [Content Enricher](#6.2), [Daily Summarizer](#6.3), [AI Client and Providers](#6.4), [Processing Profiles](#6.5), and [Content Extractors](#6.6).

---

## How the AI Stages Fit In

The AI stages operate on `ContentItem` objects that have already passed through scraping and deduplication. Each stage reads from and writes back to the `ContentItem.processing` field, which holds a `ProcessingResult` object. The orchestrator sequences these stages.

**AI Stage Sequence Diagram**

```mermaid
flowchart LR
    subgraph INPUT["Input (from HorizonOrchestrator)"]
        ITEMS["List[ContentItem]\n(deduplicated,\nunfiltered)"]
    end

    subgraph STAGE1["Stage 1 · src/ai/analyzer.py"]
        ANA["ContentAnalyzer\n.analyze_batch()"]
        ANA_OUT["Populates item.processing.analysis\n(score, reason, summary, tags)"]
    end

    subgraph FILTER["Threshold Filter (orchestrator)"]
        FILT["Keep items where\nscore >= profile.threshold"]
    end

    subgraph STAGE2["Stage 2 · src/ai/enricher.py"]
        ENR["ContentEnricher\n.enrich_batch()"]
        ENR_OUT["Populates item.processing.artifacts\n(localized titles and blocks)"]
    end

    subgraph STAGE3["Stage 3 · src/ai/summarizer.py"]
        SUM["DailySummarizer\n.generate_summary()"]
        SUM_OUT["Returns: str\n(Markdown document)"]
    end

    ITEMS --> ANA --> ANA_OUT --> FILTER --> ENR --> ENR_OUT --> SUM --> SUM_OUT
```

Sources: [src/ai/analyzer.py:57-93](), [src/ai/enricher.py:181-215](), [src/ai/summarizer.py:210-245]()

---

## AIClient Abstraction

All AI stages use a shared `AIClient` interface defined in `src/ai/client.py`. This decouples pipeline logic from provider-specific SDKs. The factory function `create_ai_client` selects the correct concrete implementation at startup based on `AIConfig.provider`.

**AIClient Class Hierarchy**

```mermaid
classDiagram
    class AIClient {
        <<abstract>>
        +complete(system, user, temperature, max_tokens) str
    }
    class AnthropicClient {
        -client: AsyncAnthropic
        +complete(...) str
    }
    class OpenAIClient {
        -client: AsyncOpenAI
        +complete(...) str
    }
    class GeminiClient {
        -client: genai.Client
        +complete(...) str
    }
    class AzureOpenAIClient {
        -client: AsyncAzureOpenAI
        +complete(...) str
    }
    class ChainedAIClient {
        -clients: List[AIClient]
        +complete(...) str
    }

    AIClient <|-- AnthropicClient
    AIClient <|-- OpenAIClient
    AIClient <|-- GeminiClient
    AIClient <|-- AzureOpenAIClient
    AIClient <|-- ChainedAIClient
```

| Concrete Class | Provider(s) | SDK Used |
|---|---|---|
| `AnthropicClient` | `ANTHROPIC` | `anthropic.AsyncAnthropic` [src/ai/client.py:117-134]() |
| `OpenAIClient` | `OPENAI`, `DOUBAO`, `DEEPSEEK`, `ALI`, `MINIMAX`, `OLLAMA` | `openai.AsyncOpenAI` [src/ai/client.py:177-214]() |
| `GeminiClient` | `GEMINI` | `google.genai` [src/ai/client.py:410-427]() |
| `AzureOpenAIClient` | `AZURE` | `openai.AsyncAzureOpenAI` [src/ai/client.py:361-383]() |

The `ChainedAIClient` provides high availability by falling back to secondary providers if the primary one fails. `OpenAIClient` handles multiple Chinese providers by mapping them to their respective base URLs and managing specific model requirements like `max_completion_tokens` [src/ai/client.py:194-196]().

For details, see [AI Client and Providers](#6.4).

Sources: [src/ai/client.py:92-427]()

---

## Stage 1: Content Analysis and Classification

**Class**: `ContentAnalyzer` in `src/ai/analyzer.py`  
**Entry point**: `analyze_batch(items)`

Every `ContentItem` collected from scrapers passes through this stage. The analyzer processes items concurrently using an `asyncio.Semaphore` based on `analysis_concurrency` [src/ai/analyzer.py:59-60]().

1. **Classification**: `ContentClassifier` resolves which `LoadedProfile` should handle the item [src/ai/analyzer.py:105]().
2. **Content Sampling**: The content is split into main and comment sections and sampled to fit within the profile's `analysis_max_chars` limit [src/ai/analyzer.py:109-114]().
3. **Scoring**: The AI evaluates the item against the profile's specific scoring rubric [src/ai/analyzer.py:155-158]().
4. **Populating**: Results are stored in `item.processing.analysis` [src/ai/analyzer.py:180-185]().

For details, see [Content Analyzer and Classifier](#6.1).

Sources: [src/ai/analyzer.py:23-93](), [src/ai/classifier.py:16-40]()

---

## Stage 2: Content Enrichment

**Class**: `ContentEnricher` in `src/ai/enricher.py`  
**Entry point**: `enrich_batch(items)`

Only items meeting the profile's threshold reach this stage. It follows a tool-augmented generation (TAG) pattern:

1. **Tool Planning**: AI determines if external info (e.g., via `WebSearchTool`) is needed for specific profile blocks [src/ai/enricher.py:236-241]().
2. **Tool Execution**: The `ToolRegistry` executes requested searches [src/ai/enricher.py:245-246]().
3. **Segmented Generation**: AI generates bilingual `ContentArtifact` objects containing `ContentBlock` segments (e.g., "Summary", "Background") [src/ai/enricher.py:255-263]().

The results are stored in `item.processing.artifacts` keyed by language code [src/ai/enricher.py:277-280]().

For details, see [Content Enricher](#6.2).

Sources: [src/ai/enricher.py:113-280](), [src/ai/prompting/enrichment.py:25-50]()

---

## Stage 3: Daily Summary Generation

**Class**: `DailySummarizer` in `src/ai/summarizer.py`  
**Entry point**: `generate_summary(items, ...)`

The summarizer is a programmatic renderer that converts processed items into localized Markdown.

- **Grouping**: Items are grouped by their resolved profile [src/ai/summarizer.py:150-152]().
- **Formatting**: It applies **Pangu spacing** (inserting spaces between CJK and Latin characters) for readability [src/ai/summarizer.py:43-47]().
- **Artifact Resolution**: It selects the correct localized `ContentArtifact` generated during enrichment [src/ai/summarizer.py:170-174]().
- **Output**: Produces a full Markdown report with TOC, anchor links, and collapsible reference sections [src/ai/summarizer.py:258-295]().

For details, see [Daily Summarizer](#6.3).

Sources: [src/ai/summarizer.py:118-245]()

---

## Processing Profiles

The entire AI behavior is governed by **Processing Profiles** stored in `profiles/`. Each profile consists of:
- `profile.json`: Metadata, threshold, and block definitions [src/processing/profiles.py:22-42]().
- `match.md`: Rules for the `ContentClassifier`.
- `analysis.md`: Scoring rubric and system instructions for the `ContentAnalyzer`.
- `enrichment.md`: Instructions for the `ContentEnricher`.

The `ProfileRegistry` manages these at runtime, ensuring every item is processed according to its specific domain (e.g., `tech-news` vs `finance-news`) [src/processing/profiles.py:90-110]().

For details, see [Processing Profiles](#6.5).

Sources: [src/processing/profiles.py:12-140]()

---

## End-to-End Data Flow Through ContentItem

The diagram below maps which code entities populate specific fields within the `ContentItem` model.

```mermaid
flowchart LR
    subgraph SCRAPER["Scrapers (src/scrapers/)"]
        RAW["ContentItem\n.id, .title, .url\n.content, .source_type"]
    end

    subgraph ANA["ContentAnalyzer\n(src/ai/analyzer.py)"]
        PR["item.processing: ProcessingResult"]
        A1["PR.analysis: ContentAnalysis\n(score, summary, tags)"]
        A2["PR.classification: ClassificationResult\n(profile, method)"]
    end

    subgraph ENR["ContentEnricher\n(src/ai/enricher.py)"]
        E1["PR.artifacts: Dict[str, ContentArtifact]\n(title, blocks)"]
    end

    subgraph SUM["DailySummarizer\n(src/ai/summarizer.py)"]
        S1["generate_summary()\n→ Markdown String"]
    end

    RAW --> ANA
    ANA --> ENR
    ENR --> SUM
```

Sources: [src/models.py:225-265](), [src/ai/analyzer.py:179-185](), [src/ai/enricher.py:277-280]()

---

