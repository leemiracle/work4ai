<!-- source: DeepWiki mcp.deepwiki.com · repo buxuku/SmartSub · page 4 Translation System · fetched 2026-11-17 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main/helpers/providerManager.ts](main/helpers/providerManager.ts)
- [main/helpers/utils.ts](main/helpers/utils.ts)
- [main/translate/index.ts](main/translate/index.ts)
- [main/translate/services/ai.ts](main/translate/services/ai.ts)
- [main/translate/services/api.ts](main/translate/services/api.ts)
- [main/translate/services/translationProvider.ts](main/translate/services/translationProvider.ts)
- [main/translate/types/index.ts](main/translate/types/index.ts)
- [renderer/pages/[locale]/translateControl.tsx](renderer/pages/[locale]/translateControl.tsx)
- [renderer/public/locales/en/common.json](renderer/public/locales/en/common.json)
- [renderer/public/locales/en/translateControl.json](renderer/public/locales/en/translateControl.json)
- [renderer/public/locales/zh/common.json](renderer/public/locales/zh/common.json)
- [renderer/public/locales/zh/translateControl.json](renderer/public/locales/zh/translateControl.json)
- [types/provider.ts](types/provider.ts)

</details>



The Translation System handles the conversion of subtitle content between languages using diverse translation providers, ranging from traditional machine translation APIs to advanced large language models (LLMs). It manages batching, concurrency, formatting, glossary injection, alignment validation, and post-processing.

This is a parent page providing a high-level overview. For deep technical details, refer to the child pages:
- [Translation Providers](#4.1) — Covers provider metadata, configuration persistence, schema migration [main/helpers/providerManager.ts:1-68](), fallback chains [main/translate/services/translationProvider.ts:38-64](), rate limiting, and individual service implementations.
- [AI Batch Translation and Alignment](#4.2) — Covers echo anchoring, JSON schema structured output [types/provider.ts:43-55](), spot repair [main/translate/services/ai.ts:82-168](), untranslated detection [main/translate/services/ai.ts:32-34](), and thinking-mode controls.
- [Glossaries and Custom Prompts](#4.3) — Covers glossary storage, matching, conflict resolution [main/translate/services/translationProvider.ts:87-95](), prompt templates [types/provider.ts:210-241](), and custom request parameters.

Sources: [main/helpers/providerManager.ts:1-68](), [main/translate/services/translationProvider.ts:38-95](), [types/provider.ts:43-241]()

## 1. Subtitle Translation Pipeline and Architecture

The translation pipeline starts when `translate()` [main/translate/index.ts:40-49]() reads a raw subtitle file, parses entries via `parseSubtitleEntries()` [main/translate/index.ts:116-119](), and dispatches them through `translateWithProvider()` [main/translate/services/translationProvider.ts:66-81](). Depending on whether the selected provider is AI-powered (`provider.isAi`), execution routes to either `handleAIBatchTranslation()` [main/translate/services/ai.ts:170-211]() or `handleAPIBatchTranslation()` [main/translate/services/api.ts:27-34]().

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Translation Domain"]
        UserSubtitles["Raw Subtitle File (.srt/.vtt)"] --> Parser["Subtitle Parser"]
        Parser --> Dispatcher["Provider Dispatcher"]
        Dispatcher --> AIPath["AI Contextual Translation"]
        Dispatcher --> APIPath["Traditional MT API"]
        AIPath --> OutputWriter["Post-Processing & File Writer"]
        APIPath --> OutputWriter
    end

    subgraph CodeEntitySpace ["Code Entity Mapping"]
        Parser --> ParseFn["parseSubtitleEntries() [main/helpers/subtitleFormats.ts]"]
        Dispatcher --> TransProvider["translateWithProvider() [main/translate/services/translationProvider.ts:66]"]
        TransProvider --> AIBatch["handleAIBatchTranslation() [main/translate/services/ai.ts:170]"]
        TransProvider --> APIBatch["handleAPIBatchTranslation() [main/translate/services/api.ts:27]"]
        AIBatch --> RepairFn["repairSubtitleEntry() [main/translate/services/ai.ts:100]"]
        OutputWriter --> TranslateMain["translate() [main/translate/index.ts:40]"]
    end
```

Sources: [main/translate/index.ts:40-120](), [main/translate/services/translationProvider.ts:66-157](), [main/translate/services/ai.ts:100-211](), [main/translate/services/api.ts:27-34]()

## 2. Translation Provider Integration

Providers are cataloged in `TRANSLATOR_MAP` [main/translate/services/translationProvider.ts:41-64](), mapping identifiers like `openai`, `volc`, `baidu`, `deeplx`, and `autoFree` to their corresponding service functions. Providers support fallback chains [main/translate/services/translationProvider.ts:38-64]() and automatic retries in case of rate-limiting or service degradation.

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace ["Provider Dispatch & Fallback"]
        Config["Provider Config"] --> MapLook["TRANSLATOR_MAP Lookup"]
        MapLook --> Primary["Primary Provider Execution"]
        Primary -.-> |Failure / Quota Exceeded| Fallback["ProviderFallbackRunner"]
        Fallback --> Backup["Backup Service Instance"]
    end

    subgraph CodeEntitySpace ["Code Entity Mapping"]
        MapLook --> TransMap["TRANSLATOR_MAP [main/translate/services/translationProvider.ts:41]"]
        Primary --> AIOrAPI["handleAIBatchTranslation() / handleAPIBatchTranslation()"]
        Fallback --> FallbackRunner["ProviderFallbackRunner [main/translate/services/providerFallback.ts]"]
    end
```

For detailed information on individual service implementations, metadata, configuration forms, and fallback management, see [Translation Providers](#4.1).

Sources: [main/translate/services/translationProvider.ts:38-64](), [main/translate/services/ai.ts:170-211](), [main/translate/services/api.ts:27-34]()

## 3. AI Batch Processing, Alignment, and Refinement

AI-based translation groups subtitles into dynamic batches [main/translate/services/ai.ts:199-211]() and injects system prompts [types/provider.ts:210-241]() along with glossary context. To prevent model drift, merging, or line-skipping, the system enforces echo anchoring (`src`/`tr` keys) [types/provider.ts:205-241]() combined with strict JSON schema validation. When a translation fails validation or returns untranslated text [main/translate/services/ai.ts:32-34](), `repairSubtitleEntry()` [main/translate/services/ai.ts:100-168]() performs targeted spot repair.

For deep technical details on echo anchoring, JSON schema generation, and untranslated detection, see [AI Batch Translation and Alignment](#4.2).

Sources: [types/provider.ts:205-241](), [main/translate/services/ai.ts:32-211]()

## 4. Glossaries, Prompt Templates, and Custom Parameters

To maintain domain-specific consistency, active glossary entries are resolved via `getActiveGlossaryResolution()` [main/translate/services/translationProvider.ts:88-95]() and embedded into prompts. Users can override default system and user prompts or supply custom HTTP headers and body parameters via `CustomParameterConfig` [types/provider.ts:59-68]().

For detailed documentation on glossary storage, conflict resolution, and custom parameter editing, see [Glossaries and Custom Prompts](#4.3).

Sources: [main/translate/services/translationProvider.ts:87-95](), [types/provider.ts:59-68]()

---

