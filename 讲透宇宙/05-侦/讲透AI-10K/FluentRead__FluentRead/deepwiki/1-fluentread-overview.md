<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 1 FluentRead Overview · fetched 2026-11-19 -->

# FluentRead Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/architecture.md](docs/architecture.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/index.md](docs/index.md)
- [entrypoints/background.ts](entrypoints/background.ts)
- [entrypoints/content.ts](entrypoints/content.ts)
- [misc/README_ZH.md](misc/README_ZH.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/testing/run-reddit-translation-test.cjs](scripts/testing/run-reddit-translation-test.cjs)
- [src/core/config/translationCache.ts](src/core/config/translationCache.ts)
- [tests/extensionManifestContract.test.ts](tests/extensionManifestContract.test.ts)
- [tests/fixtures/translation-pages/reddit-duplicates.html](tests/fixtures/translation-pages/reddit-duplicates.html)
- [tests/translationCachePolicy.test.ts](tests/translationCachePolicy.test.ts)
- [wxt.config.ts](wxt.config.ts)

</details>



FluentRead is an open-source browser extension designed to make foreign-language webpages feel native to read without breaking the reading flow [README.md:5-9](). It offers a non-intrusive bilingual reading experience by injecting translations directly into the original page structure, accompanied by specialized features for images, videos, and inputs [README.md:27-34]().

The application is built using **Vue 3**, **TypeScript**, and the **WXT** framework, targeting **Manifest V3** for Chromium and Firefox browsers [README.md:80](). It also supports an alternative **Userscript** build target for mobile browsers and script managers [README.md:60-60]().

### High-Level Architecture & Subsystems

FluentRead operates across multiple browser execution contexts. The background service worker acts as the central router (`entrypoints/background.ts`), while content scripts handle DOM manipulation and shadow-DOM isolated UI (`entrypoints/content.ts`). Heavy workloads such as OCR and audio synthesis are isolated in an offscreen document [tests/extensionManifestContract.test.ts:40-71]().

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["UserReadingWebpage"]
        Img["TextInImage"]
        Vid["YouTubeSubtitles"]
    end

    subgraph "CodeEntitySpaceContent"
        CS["entrypoints/content.ts"]
        FB["src/features/floating-ball/"]
        ST["src/features/selection-translation/"]
        AT["src/features/area-translation/"]
    end

    subgraph "CodeEntitySpaceBackground"
        BG["entrypoints/background.ts"]
        TC["src/core/translation/engine.ts"]
        CM["src/services/config/"]
    end

    subgraph "CodeEntitySpaceOffscreen"
        OD["entrypoints/offscreen/main.ts"]
        OCR["src/features/image-translation/"]
        TTS["EdgeTTSPolicy"]
    end

    User -- "Clicks" --> FB
    User -- "SelectsText" --> ST
    User -- "ShiftZDrag" --> AT
    AT -- "captureVisibleArea" --> BG
    BG -- "TesseractJS" --> OCR
    ST -- "requestAudio" --> BG
    BG -- "synthesis" --> TTS
    CS -- "handleTranslation" --> TC
    TC -- "resolveConfig" --> CM
```
**Sources:** [README.md:27-34](), [entrypoints/content.ts:1-13](), [tests/extensionManifestContract.test.ts:40-71]()

---

## 1.1 Getting Started

Getting started with FluentRead requires installing the extension from an official browser store (Chrome Web Store, Microsoft Edge Add-ons, Firefox Add-ons) or installing the userscript via Greasy Fork [README.md:53-61](). No account registration or login is required to begin translating pages [docs/guide/getting-started.md:3-3]().

For detailed instructions on installation, first translation walkthroughs, manual developer builds, pnpm scripts, and troubleshooting first-run issues, see [Getting Started](docs/guide/getting-started.md) [package.json:11-40]().

**Sources:** [README.md:53-61](), [docs/guide/getting-started.md:1-53](), [package.json:11-40]()

---

## 1.2 Feature Reference

FluentRead provides a rich catalog of user-facing reading features designed to integrate seamlessly into web workflows. Key capabilities include whole-page bilingual translation, hover and selection translation, a floating assistant ball, area and image OCR translation, video subtitle translation for platforms like YouTube, input-box translation, a local vocabulary book with spaced repetition, and an integrated reading assistant [README.md:27-34]().

For a complete breakdown and usage guide for all user-facing features, see [Feature Reference](#1.2).

**Sources:** [README.md:27-34](), [docs/index.md:7]()

---

## 1.3 Layered Code Architecture and Boundaries

The codebase inside `src/` follows a strict layered architecture pattern to separate concerns and enforce clean dependency directions [docs/architecture.md:34-146](). The layers comprise:
- **`src/app/`**: Application composition roots and entrypoint glue [docs/architecture.md:21-22]().
- **`src/core/`**: Pure domain logic, algorithms, and immutable rules with zero external dependencies [docs/architecture.md:23-24]().
- **`src/features/`**: Vertical slices encapsulating user-facing capabilities [docs/architecture.md:22-23]().
- **`src/platform/`**: Infrastructure wrappers for browser APIs, storage, and networking [docs/architecture.md:26-27]().
- **`src/providers/`**: Adapters for external translation services and AI models [docs/architecture.md:25-26]().
- **`src/services/`**: Cross-feature orchestration and use-cases [docs/architecture.md:24-25]().
- **`src/ui/`**: Shared Vue components, design tokens, and view models [docs/architecture.md:28-29]().

Architecture boundary tests enforce these rules during testing suites [package.json:22-22]().

**Diagram: Feature Execution Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpaceFeatures"
        WebRead["WebpageReading"]
        DocRead["DocumentTranslation"]
        VocabLearn["LearningCenter"]
    end

    subgraph "CodeEntitySpaceApplication"
        AppRoot["src/app/content/runtime.ts"]
        DocApp["src/app/document-translation/"]
        PopupApp["src/app/popup/"]
    end

    subgraph "CodeEntitySpaceFeaturesCore"
        FullPage["src/features/full-page-translation/"]
        DocFeature["src/features/document-translation/"]
        VocabFeature["src/features/vocabulary/"]
        TransService["src/services/translation/broker.ts"]
    end

    WebRead -- "triggers" --> AppRoot
    AppRoot -- "invokes" --> FullPage
    DocRead -- "uploads" --> DocApp
    DocApp -- "parses" --> DocFeature
    VocabLearn -- "stars" --> VocabFeature
    FullPage -- "brokers" --> TransService
    DocFeature -- "brokers" --> TransService
```
**Sources:** [docs/architecture.md:34-146](), [package.json:22-22]()

For deep details on layering constraints and architecture boundary tests, see [Layered Code Architecture and Boundaries](#1.3).

---

## 1.4 Privacy and Data Boundaries

FluentRead is built around a strict local-first privacy model: it operates without any first-party account system or proprietary translation server [README.md:33-33](). All user preferences, translation caches, and vocabularies reside in local browser storage (`chrome.storage` and IndexedDB). Outbound network requests are strictly limited to user-configured translation providers or local models like Ollama [README.md:70-73]().

For details on browser data collection declarations (such as Firefox data collection permissions) and privacy test scripts, see [Privacy and Data Boundaries](#1.4) [wxt.config.ts:41-59]().

**Sources:** [README.md:70-73](), [wxt.config.ts:41-59]()

---

