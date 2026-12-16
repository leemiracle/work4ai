# Page: FluentRead Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/.vitepress/theme/ProductHome.vue](docs/.vitepress/theme/ProductHome.vue)
- [docs/.vitepress/theme/ProductHomeEn.vue](docs/.vitepress/theme/ProductHomeEn.vue)
- [docs/.vitepress/theme/custom.css](docs/.vitepress/theme/custom.css)
- [docs/en/config/index.md](docs/en/config/index.md)
- [docs/en/config/site-adaptation.md](docs/en/config/site-adaptation.md)
- [docs/en/guide/index.md](docs/en/guide/index.md)
- [docs/guide/custom-hotkey.md](docs/guide/custom-hotkey.md)
- [docs/guide/faq.md](docs/guide/faq.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/index.md](docs/index.md)
- [docs/public/product-icon.png](docs/public/product-icon.png)
- [marketing/asset-manifest.json](marketing/asset-manifest.json)
- [marketing/chrome-web-store/en/description.txt](marketing/chrome-web-store/en/description.txt)
- [misc/README_ZH.md](misc/README_ZH.md)

</details>



This page provides technical instructions for installing, building from source, executing the first translation pipeline, using pnpm build scripts, and troubleshooting first-run issues in FluentRead [README.md:49-58](), [docs/guide/getting-started.md:1-5]().

## 1. Installation and Distribution

### Browser Stores
FluentRead is distributed via official browser stores supporting Manifest V3 (Chrome, Edge) and Firefox (Manifest V2/V3 compliant via WXT targets) [README.md:39-41]().

| Browser | Store / Distribution Channel | Target Identifier |
| :--- | :--- | :--- |
| **Chrome** | [Chrome Web Store](https://chromewebstore.google.com/detail/djnlaiohfaaifbibleebjggkghlmcpcj) | `chrome-mv3` |
| **Edge** | [Microsoft Edge Add-ons](https://microsoftedge.microsoft.com/addons/detail/kakgmllfpjldjhcnkghpplmlbnmcoflp) | `edge-mv3` |
| **Firefox** | [Firefox Add-ons](https://addons.mozilla.org/en-US/firefox/addon/%E6%B5%81%E7%95%85%E9%98%85%E8%AF%BB/) | `firefox-mv2` |
| **Userscript** | [Greasy Fork](https://greasyfork.org/zh-CN/scripts/482986) | `userscript` |

Sources: [README.md:39-41](), [docs/guide/getting-started.md:9-14]()

### Manual Developer Build & pnpm Scripts
For developers building from source, FluentRead relies on `pnpm` and the WXT build framework [README.md:49-58]().

- **Dependencies Installation:** Execute `pnpm install --frozen-lockfile` to resolve workspace packages [README.md:54]().
- **Development Server:** Run `pnpm dev` to spin up hot-reloading extension bundles [README.md:55]().
- **Production Build:** Run `pnpm build` to compile browser targets [README.md:58]().
- **Type Checking:** Run `pnpm compile` for static type verification [README.md:58]().

Loading an unpacked build into Chromium:
1. Open `chrome://extensions/`.
2. Toggle **Developer mode** on.
3. Select **Load unpacked** and choose the output build directory [README.md:49-58]().

Sources: [README.md:49-58](), [docs/guide/getting-started.md:53]()

---

## 2. First Translation Walkthrough and Data Flow

When a user initiates page translation via the popup UI or shortcut, execution spans multiple extension execution contexts: Popup UI, Background Service Worker, and Content Scripts [docs/guide/getting-started.md:21-37]().

### Execution Flow: Page Translation
1. **Trigger:** The popup interface or user hotkey triggers a translation action [docs/guide/getting-started.md:21-37]().
2. **Message Dispatch:** The popup sends runtime messages (`chrome.runtime.sendMessage`) to background or active content scripts.
3. **DOM Discovery & Scanning:** Content orchestration initializes translation scanning across nodes [docs/guide/index.md:9-17]().
4. **Service Brokering:** The background service worker routes requests to translation providers [README.md:31-35]().
5. **Renderer Injection:** Translated text nodes are returned and injected adjacent to original DOM elements [README.md:13-16]().

**System Data Flow: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        PopupUI["Popup User Interface (entrypoints/popup/App.vue)"]
        TranslateBtn["Translate Page Button"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        subgraph ContentScriptContext["Content Script Context"]
            ContentEntry["entrypoints/content.ts"]
            TranslationDom["src/core/translation/dom.ts"]
        end
        
        subgraph BackgroundContext["Background Context"]
            BackgroundEntry["entrypoints/background.ts"]
            TranslationService["src/services/translation/broker.ts"]
        end
    end

    PopupUI -->|"Click Action"| TranslateBtn
    TranslateBtn -->|"chrome.runtime.sendMessage"| ContentEntry
    ContentEntry -->|"Scan Nodes"| TranslationDom
    TranslationDom -->|"Translate Request"| BackgroundEntry
    BackgroundEntry -->|"Broker Dispatch"| TranslationService
    TranslationService -->|"Return Translated Text"| ContentEntry
    ContentEntry -->|"Insert Bilingual DOM"| HostDOM["Host Webpage DOM"]
```
Sources: [docs/guide/getting-started.md:21-37](), [README.md:13-35](), [docs/guide/index.md:9-17]()

---

## 3. Specialized Feature: Area Translation and OCR Pipeline

For non-selectable graphics, charts, or images, FluentRead utilizes an Area Translation subsystem combining viewport coordinate normalization and offscreen OCR processing [docs/faq.md:33-35]().

### Area Translation Execution Architecture
- **Activation:** User gesture or hotkey (default `Shift + Z`) [docs/guide/custom-hotkey.md:9-13]().
- **Coordinate Mapping:** Normalization maps CSS viewport dimensions into high-DPI image canvas regions [docs/guide/getting-started.md:39-40]().
- **OCR Processing:** Images are dispatched to an offscreen document running Tesseract worker runtimes (`src/app/offscreen`) [docs/guide/faq.md:33-35]().

**Area Translation Data Flow: Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        UserGesture["User Gesture (Shift + Z)"]
        SelectionArea["Drag Selection Area"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        subgraph ContentScript["Content Script Context"]
            ContentEntry["entrypoints/content.ts"]
            AreaCore["src/features/image-translation/core.ts"]
        end
        
        subgraph OffscreenContext["Offscreen Document Context"]
            OffscreenApp["src/app/offscreen"]
            TesseractWorker["Tesseract OCR Worker"]
        end
    end

    UserGesture -->|"Trigger"| SelectionArea
    SelectionArea -->|"Coordinates"| ContentEntry
    ContentEntry -->|"normalizeAreaRect"| AreaCore
    AreaCore -->|"Dispatch Image"| OffscreenApp
    OffscreenApp -->|"Recognize Text"| TesseractWorker
    TesseractWorker -->|"OcrLine Results"| ContentEntry
```
Sources: [docs/guide/custom-hotkey.md:9-13](), [docs/guide/getting-started.md:39-40](), [docs/guide/faq.md:33-35]()

---

## 4. Troubleshooting First-Run Issues

Developers and users encountering startup or translation failures should inspect diagnostics [docs/guide/faq.md:1-52]().

### Common First-Run Failure Vectors
1. **Restricted Injection Contexts:** Extensions cannot inject content scripts into `chrome://` URLs, browser extension stores, or protected internal web origins [docs/guide/getting-started.md:17-23](), [docs/guide/faq.md:3-8]().
2. **Provider Credential Configuration:** Unconfigured API keys or missing tokens for cloud translation providers will cause request rejections [docs/guide/faq.md:40-44]().
3. **CORS and Local Service Misconfiguration:** Local AI endpoints (such as Ollama) require proper CORS headers permitting extension origins, otherwise fetch requests fail [docs/guide/faq.md:40-44]().
4. **Dynamic DOM Hydration:** SPAs or pages loading content asynchronously may require waiting for hydration or triggering manual re-translation passes [docs/guide/getting-started.md:21-39]().

### Diagnostics & Debugging Steps
- **Background Console:** Inspect background script logs in Chrome extension devtools [docs/guide/faq.md:3-8]().
- **Content Script Logger:** Verify `MutationObserver` and DOM adapter execution in host page inspector [docs/guide/faq.md:3-8]().
- **Cache Reset:** Clear corrupted local IndexedDB cache states via the settings or popup UI [docs/guide/faq.md:3-8]().

Sources: [docs/guide/getting-started.md:17-39](), [docs/guide/faq.md:3-44]()

---

# Page: Feature Reference

# Feature Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/features.md](docs/guide/features.md)
- [scripts/run-video-subtitle-fixture-test.cjs](scripts/run-video-subtitle-fixture-test.cjs)
- [scripts/run-video-subtitle-test.cjs](scripts/run-video-subtitle-test.cjs)
- [src/features/settings/ui/services/PromptTemplateEditor.vue](src/features/settings/ui/services/PromptTemplateEditor.vue)
- [src/services/translation/templates.ts](src/services/translation/templates.ts)
- [src/ui/components/FeatureEnableCard.vue](src/ui/components/FeatureEnableCard.vue)
- [tests/model.test.ts](tests/model.test.ts)
- [tests/template.test.ts](tests/template.test.ts)
- [tests/videoSubtitle.test.ts](tests/videoSubtitle.test.ts)

</details>



This page provides a comprehensive technical overview of the user-facing features in FluentRead. It details how these features are implemented across different browser extension contexts (Background, Content Script, and Offscreen) and how they interact with the core translation engine, configuration models, and UI layers.

## Core Feature Overview

FluentRead provides a multi-layered reading experience, cataloged below with their primary implementation modules and context bindings:

| Feature | Description | Implementation Module / Context |
| :--- | :--- | :--- |
| **Page Translation** | Injects bilingual translations directly into the DOM with progressive scrolling [docs/guide/features.md:5-11](). | `src/features/full-page-translation` / Content Script |
| **Selection/Hover** | Translates specific text snippets, words, or terms on user interaction [docs/guide/features.md:16-21](). | `src/features/selection-translation` / Shadow DOM |
| **Floating Ball** | A persistent floating UI trigger for global extension states and quick actions. | `src/ui/components` / Injected Content Script |
| **Image Translation** | OCR-based translation of images and area screenshots [docs/guide/features.md:24-26](). | `src/features/image-translation` / Offscreen Document (`Tesseract`) |
| **Video Subtitles** | Real-time bilingual subtitles and synchronized display for YouTube and X [docs/guide/features.md:32-34](). | `src/features/video-subtitle` / YouTube DOM Adapter |
| **Input-Box Translation** | Translates text inside input fields and textareas dynamically. | `src/features/input-translation` / Content Script |
| **Document Translation** | Local parsing and translation of PDF, ePub, DOCX, and subtitle files [docs/guide/features.md:28-31](). | `src/app/document-translation` / Standalone Page |
| **Vocabulary Book** | Spaced-repetition local word learning system with review routines [docs/guide/features.md:67](). | `src/features/vocabulary` / IndexedDB |
| **Reading Assistant** | AI-powered reading companion and harness loop for deeper analysis. | `src/features/reading-assistant` / Background & Panel |
| **Model Usage Dashboard** | Aggregates and tracks model usage, service catalogs, and token accounting. | `src/core/config/catalog.ts` / Options UI |

Sources: [docs/guide/features.md:5-67](), [src/core/config/catalog.ts:1-48]()

---

## Page Translation & Reading Styles

Page translation processes the DOM, identifies translatable text nodes, and injects translations based on a selected "Reading Style". It uses an `IntersectionObserver` within the `FullPageSession` lifecycle to progressively translate content as the user scrolls [docs/guide/features.md:5-15]().

### Task Scheduling and Concurrency Limits
The translation transport broker enforces strict rate limits to prevent provider throttling:
- **Concurrent Requests**: Maximum of **6** concurrent requests [docs/guide/features.md:57-59]().
- **Start Rate**: Up to **10** requests per second [docs/guide/features.md:57-59]().
- **Minute Ceiling**: Hard limit of 250 requests per minute [docs/guide/features.md:57-59]().

### Data Flow: Page Translation to Code Entities
The following diagram bridges the natural language conceptual space of page translation to concrete code entities in the codebase.

**Diagram: Page Translation Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["User Action"]"
        A["Toggle Page Translation"] --> B["Click Translation Button"]
    end

    subgraph "CodeEntitySpace ["src/app/content & src/features/full-page-translation"]"
        B --> C["startContentApp()"]
        C --> D["FullPageSession Class"]
        D --> E["IntersectionObserver & MutationObserver"]
        E --> F["translateApi() Broker"]
    end

    subgraph "TransportAndProviderSpace ["src/services/translation"]"
        F --> G["requestScheduler.ts"]
        G --> H["TranslationProvider (DeepL/OpenAI/Microsoft)"]
    end

    H --> D
    D --> I["Bilingual DOM Replay Renderer"]
```
Sources: [docs/guide/features.md:5-59](), [src/features/video-subtitle/content/runtime.ts:8-16]()

---

## Selection and Hover Translation

Selection translation allows users to translate specific phrases or words. When a single word is selected, the UI switches to a **Learning Card** mode, displaying phonetics, definitions, and examples sourced via local dictionaries like ECDICT [docs/guide/features.md:16-21]().

### Trigger Modes and Geometry
The `SelectionTranslator` component handles geometric anchoring to ensure popups do not overlap selected text across multi-line selections [docs/guide/features.md:16-21](). Triggers include hover shortcuts, double-clicks, long presses, middle clicks, and touch gestures [docs/guide/features.md:16-21]().

### Data Flow: Selection Translation to Code Entities
The following diagram maps user selection actions to the underlying component and service architecture.

**Diagram: Selection Translation Architecture and Code Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace ["User Interaction"]"
        A["Select Text or Hover Word"] --> B["Trigger Shortcut or Mouse Action"]
    end

    subgraph "CodeEntitySpace ["src/features/selection-translation"]"
        B --> C["SelectionTranslator.vue"]
        C --> D["extractSelectionGeometry()"]
        D --> E["handleSelectionTranslation()"]
    end

    subgraph "ServiceAndDictionarySpace ["src/services/translation & ECDICT"]"
        E --> F["translateApi() Service"]
        E --> G["ECDICT Dictionary Lookup"]
    end

    F --> C
    G --> C
```
Sources: [docs/guide/features.md:16-21](), [tests/videoSubtitle.test.ts:1-40]()

---

## Floating Ball

The floating ball is a persistent content-script UI component mounted within a shadow DOM root to prevent style leakage from host pages. 

### Implementation and Roles
- **State Management**: Reflects the current translation state (idle, translating, active error) via internal class bindings.
- **Interaction**: Acts as a quick-launch trigger for toggling full-page translation or opening the quick-action menu without navigating to the browser action popup.
- **Isolation**: Renders using scoped styling tokens defined in `src/ui/styles/` and injected via platform shadow-DOM helpers.

Sources: [src/app/content/index.ts:1-25](), [src/ui/styles/interface-skins.css:1-22]()

---

## Image Translation and OCR

Image translation utilizes `Tesseract.js` executing inside the offscreen document worker runtime [docs/guide/features.md:24-26](). It supports hover triggers over web images and a region selection shortcut (`Shift + Z`) [docs/guide/features.md:24-26]().

### Workflow
1. **Area Capture / Fetch**: The background script captures a screenshot or safely fetches remote images avoiding CORS barriers [docs/guide/features.md:24-26]().
2. **Offscreen OCR Worker**: Image bitmaps are transferred to the offscreen document where Tesseract extracts text bounding boxes using dynamic language packs [docs/guide/features.md:24-26]().
3. **Canvas Overlay**: Translated text blocks are rendered back into a canvas overlay atop the original image.

Sources: [docs/guide/features.md:24-26](), [src/app/offscreen/index.ts:1-15]()

---

## YouTube Video Subtitles (Beta)

This feature provides real-time bilingual captions by intercepting YouTube's internal `timedtext` data streams and synchronizing with player timestamps [docs/guide/features.md:32-34]().

### Technical Implementation
- **Interception**: Validates and intercepts `timedtext` messages via content script listeners [src/features/video-subtitle/content/runtime.ts:20-26]().
- **Buffering Windows**: To accommodate variable latencies of AI providers, pre-translation windows are defined: **10 seconds** for Machine Translation and **30 seconds** for AI providers [src/features/video-subtitle/content/runtime.ts:26-32]().
- **Prefix Matching**: For incremental caption updates, `isIncrementalVideoCaption()` detects prefix changes to prevent duplicate API requests [src/features/video-subtitle/content/runtime.ts:154-168]().
- **Subtitle Downloads**: Formats cue data into `.srt` files for export [src/features/video-subtitle/content/runtime.ts:15-24]().

Sources: [docs/guide/features.md:32-34](), [src/features/video-subtitle/content/runtime.ts:1-168](), [tests/videoSubtitle.test.ts:35-80]()

---

## Input-Box Translation

Input-box translation hooks into standard HTML `<input>` elements and `<textarea>` nodes across web applications (such as email clients and chat interfaces).

### Runtime Behavior
- **Event Hooking**: Listens for user shortcut activations or dedicated key combinations while typing inside text boxes.
- **Tooltip Placement**: Floats a lightweight translation tooltip directly adjacent to the active input caret.
- **Replacement/Insertion**: Allows users to replace input text with the generated translation or insert it inline.

Sources: [docs/guide/features.md:16-63]()

---

## Document Translation

Document translation operates locally inside a dedicated application view (`DocumentApp.vue`) to parse, segment, and translate local files without external cloud storage dependency [docs/guide/features.md:28-31]().

### Supported Formats and Parsers
- **Binary Formats**: PDF (via text-layer extraction), ePub (spine/OPF traversal), DOCX (OOXML package unzipping) [docs/guide/features.md:28-31]().
- **Structured Texts**: HTML, Markdown, JSON, and subtitle formats (`SRT`, `VTT`, `ASS`, `SSA`, `LRC`) [docs/guide/features.md:28-31]().
- **Export Pipeline**: Rebuilds the original structure, injecting bilingual side-by-side layouts or translation-only output, managed by `createDocumentDownload()` [docs/guide/features.md:28-31]().

Sources: [docs/guide/features.md:28-31]()

---

## Vocabulary Book (Beta)

The Vocabulary Book provides a local spaced-repetition memory system accessible from settings or selection action cards [docs/guide/features.md:67]().

### Data Persistence and Review Model
- **Storage**: Persists review schedules and word entries entirely inside an isolated IndexedDB instance without external server sync [docs/guide/features.md:67]().
- **Metadata Structure**: Each entry stores the term, phonetics, definition, a **500-character context snippet**, and the source URL [docs/guide/features.md:67]().
- **Review Algorithms**: Implements interval-based rating (`again`, `good`) to schedule future review queues, alongside Anki TSV export capabilities [docs/guide/features.md:67]().

Sources: [docs/guide/features.md:67]()

---

## Reading Assistant / DeepSeek Harness

The reading assistant subsystem combines chat-based reading companion panels with the core harness execution loop [src/core/config/catalog.ts:30-40]().

### Key Mechanisms
- **Persistence**: Conversation threads and reading reports are stored in IndexedDB.
- **Streaming Transport**: Interfaces with advanced LLM providers to stream contextual summaries, glossary extractions, and multi-turn explanations into the reading panel.

Sources: [src/core/config/catalog.ts:30-40]()

---

## Model Usage Dashboard

The model usage dashboard aggregates accounting metrics, active credential bindings, and service catalog states.

### Implementation Details
- **Service Registry**: References `services` and `servicesType` registries defined in `src/core/config/catalog.ts` to categorize machine vs. AI provider families [src/core/config/catalog.ts:12-77]().
- **Model Resolution**: Uses `resolveConfiguredModel()` to normalize custom model strings and endpoint overrides into executable request payloads [src/core/config/catalog.ts:1-18]().

Sources: [src/core/config/catalog.ts:1-77](), [docs/guide/features.md:36-52]()

---

## Interface Skins and Layout Workbench

FluentRead includes pluggable interface skins divided into utility and atmospheric style groups, along with a layout workbench for popup customization [docs/guide/features.md:52-55]().

### Configuration and CSS Architecture
- **Skin Definitions**: Maintained as metadata registries covering properties such as motif, popup width, and preview palettes [src/ui/components/FeatureEnableCard.vue:1-40]().
- **Style Assembly**: Assembled via scoped CSS modules supporting dynamic dark mode toggles and component layout reordering [src/ui/components/FeatureEnableCard.vue:24-40]().
- **Prompt Editors**: Advanced settings integrate components like `PromptTemplateEditor.vue` to manage system and user prompts with variable insertion (`{{to}}`, `{{origin}}`) [src/features/settings/ui/services/PromptTemplateEditor.vue:1-66]().

Sources: [src/ui/components/FeatureEnableCard.vue:1-40](), [src/features/settings/ui/services/PromptTemplateEditor.vue:1-66]()

---

# Page: Layered Code Architecture and Boundaries

# Layered Code Architecture and Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [scripts/testing/run-popup-startup-ui-test.cjs](scripts/testing/run-popup-startup-ui-test.cjs)
- [scripts/testing/run-reddit-translation-test.cjs](scripts/testing/run-reddit-translation-test.cjs)
- [src/app/content/messageRuntime.ts](src/app/content/messageRuntime.ts)
- [src/app/content/runtime.ts](src/app/content/runtime.ts)
- [src/core/config/translationCache.ts](src/core/config/translationCache.ts)
- [src/features/image-translation/content/runtime.ts](src/features/image-translation/content/runtime.ts)
- [src/features/image-translation/core.ts](src/features/image-translation/core.ts)
- [tests/architecture/verificationOwnership.test.ts](tests/architecture/verificationOwnership.test.ts)
- [tests/contentMessageRuntime.test.ts](tests/contentMessageRuntime.test.ts)
- [tests/contentRuntimeLifecycle.test.ts](tests/contentRuntimeLifecycle.test.ts)
- [tests/contentTrustBoundary.test.ts](tests/contentTrustBoundary.test.ts)
- [tests/fixtures/translation-pages/reddit-duplicates.html](tests/fixtures/translation-pages/reddit-duplicates.html)
- [tests/imageTranslationRuntime.test.ts](tests/imageTranslationRuntime.test.ts)
- [tests/translationCachePolicy.test.ts](tests/translationCachePolicy.test.ts)

</details>



## Purpose and Scope
This page defines the architectural layering rules for the `src/` codebase in FluentRead. It explains the responsibilities of each layer—ranging from thin entrypoints and app composition roots to pure domain logic, vertical feature slices, services, platform adapters, and translation providers. It also details the automated architecture boundary and fitness tests that enforce these unidirectional dependency rules at compile and test time.

Sources: `docs/architecture.md:1-16`, `tests/test-matrix.json:4-30` [docs/architecture.md:1-16]() [tests/test-matrix.json:4-30]()

---

## The `src/` Layering Model

FluentRead organizes code into strict horizontal layers and vertical feature slices. This design ensures that core domain algorithms remain pure and testable without browser or framework dependencies, while UI and extension bootstrapping remain thin.

```mermaid
graph TD
    subgraph "Natural Language & Code Space"
        Entry["Entrypoints (entrypoints/)"] -->|Delegates| App["App Composition (src/app/content/runtime.ts)"]
        App -->|Assembles| Features["Vertical Features (src/features/image-translation)"]
        Features -->|Relies On| Core["Pure Domain (src/core/translation)"]
        Features -->|Uses Services| Services["Services (src/services/config/store.ts)"]
        Services -->|Brokers via| Providers["Providers (src/providers/translation/registry.ts)"]
        App -->|Wraps OS/Browser| Platform["Platform (src/platform/browser)"]
        Features -->|Renders via| UI["Shared UI Kit (src/ui/components)"]
    end
```
*Diagram 1: Mapping natural language architectural concepts directly to code entities and files.*

Sources: `docs/architecture.md:17-31`, `src/app/content/runtime.ts:54-65` [docs/architecture.md:17-31]() [src/app/content/runtime.ts:54-65]()

### Layer Directory Breakdown and Code Mapping

| System Layer | Primary Directory | Core Code Entities / Examples | Role & Responsibility |
| --- | --- | --- | --- |
| **Entrypoints** | `entrypoints/` | `entrypoints/background.ts`, `entrypoints/content.ts` [docs/architecture.md:35-43]() | WXT file-based entrypoints; declare manifests, configure extension contexts, and delegate immediately to app composition roots. |
| **App Composition** | `src/app/` | `src/app/content/runtime.ts`, `src/app/background/runtime.ts` [docs/architecture.md:45-54]() | Assembles features, config bindings, message routers, and runtime lifecycle hooks for specific execution contexts (`startContentApp`). |
| **Vertical Features** | `src/features/` | `src/features/selection-translation/`, `src/features/image-translation/content/runtime.ts` [docs/architecture.md:55-74]() | User-facing vertical slices encapsulating their own UI components, state machines, and protocols. |
| **Pure Domain** | `src/core/` | `src/core/translation/`, `src/core/config/translationCache.ts` [docs/architecture.md:76-81]() | Side-effect-free algorithms, immutable types, normalization pipelines, and parsing rules. Completely framework-agnostic. |
| **Services** | `src/services/` | `src/services/translation/broker.ts`, `src/services/config/store.ts` [docs/architecture.md:82-89]() | Use-case orchestration layer managing cross-feature coordination, caching, queues, and persistent storage synchronization. |
| **Providers** | `src/providers/` | `src/providers/translation/registry.ts`, `src/providers/translation/microsoft.ts` [docs/architecture.md:91-99]() | External API adapters translating generic translation or LLM requests into vendor-specific network payloads and handling auth. |
| **Platform** | `src/platform/` | `src/platform/browser/capabilities.ts`, `src/platform/storage/` [docs/architecture.md:100-106]() | Infrastructure and system call wrappers shielding application code from browser API discrepancies (Chrome vs. Firefox vs. Userscript). |
| **Shared & UI** | `src/ui/`, `src/shared/` | `src/ui/components/`, `src/shared/geometry/touch.ts` [docs/architecture.md:107-118]() | Reusable design tokens, Vue components, and side-effect-free utility functions. |

Sources: `docs/architecture.md:32-128`, `src/app/content/runtime.ts:54-65`, `src/core/config/translationCache.ts:1-35` [docs/architecture.md:32-128]() [src/app/content/runtime.ts:54-65]() [src/core/config/translationCache.ts:1-35]()

---

## Dependency Direction and Hard Rules

Dependencies must flow strictly downward and inward. High-level orchestrators and UI components depend on lower-level domain primitives and services, never the reverse.

```mermaid
graph LR
    subgraph "Dependency Flow"
        direction LR
        EP["entrypoints"] --> APP["src/app/content/runtime.ts"]
        APP --> FEAT["src/features/image-translation"]
        FEAT --> SRV["src/services/config/store.ts"]
        SRV --> PROV["src/providers/translation"]
        FEAT --> CORE["src/core/translation"]
        SRV --> CORE
        APP --> PLAT["src/platform/browser"]
        PROV --> PLAT
        PLAT --> SHARED["src/shared"]
    end
```
*Diagram 2: Unidirectional dependency flow constraints across specific `src/` modules.*

Sources: `docs/architecture.md:129-146`, `src/app/content/runtime.ts:1-15` [docs/architecture.md:129-146]() [src/app/content/runtime.ts:1-15]()

### Architectural Hard Rules

1. **Pure Domain Isolation**: `src/core/**` must not import `entrypoints`, Vue, WXT, browser extension APIs, features, or platform modules (`docs/architecture.md:148`).
2. **Shared Utilities Purity**: `src/shared/**` must not import any business layer or service modules (`docs/architecture.md:149`).
3. **Feature Encapsulation**: A feature must not directly import internal files from another feature. Inter-feature communication must go through public contracts or shared services (`docs/architecture.md:150`).
4. **Provider Specialization**: Providers (`src/providers/**`) only manage vendor communication and serialization payloads. They must not manipulate the DOM, Vue components, configuration pages, or runtime messaging (`docs/architecture.md:151`).
5. **Thin Entrypoints**: Entrypoints (`entrypoints/`) must not implement raw business logic; they must delegate to app composition roots (`src/app/`) (`docs/architecture.md:152`).
6. **No Circular Dependencies**: Circular imports across layers or features are strictly forbidden (`docs/architecture.md:153`).

Sources: `docs/architecture.md:148-157` [docs/architecture.md:148-157]()

---

## Architecture Boundary Enforcement via Tests

To prevent architectural drift, FluentRead enforces these boundary rules automatically via dedicated architecture fitness test suites (`tests/architecture/`) executed during CI and pre-commit checks.

```mermaid
graph TD
    subgraph "Verification Code Space"
        TestEntry["tests/architecture/verificationOwnership.test.ts"] -->|Audits| SourcePaths["src/ modules & entrypoints"]
        TestEntry -->|Enforces| Coverage["tests/test-matrix.json thresholds"]
        TrustTest["tests/contentTrustBoundary.test.ts"] -->|Validates| ShadowRoots["Shadow-DOM isolation in src/features/"]
        TrustTest -->|Validates| TrustedEvents["Event isTrusted validation in content runtime"]
    end
```
*Diagram 3: Architecture boundary verification flow mapping test scripts to code execution contracts.*

Sources: `tests/architecture/verificationOwnership.test.ts:1-45`, `tests/contentTrustBoundary.test.ts:1-58` [tests/architecture/verificationOwnership.test.ts:1-45]() [tests/contentTrustBoundary.test.ts:1-58]()

### Fitness Test Suites
- **`tests/architecture/verificationOwnership.test.ts`**: Verifies file headers, structural ownership annotations, and maps modules to strict V8 coverage thresholds [tests/architecture/verificationOwnership.test.ts:77-111]().
- **`tests/contentTrustBoundary.test.ts`**: Asserts that shadow-root UIs (such as `src/features/image-translation/content/runtime.ts` and `src/features/selection-translation/content/runtime.ts`) use closed shadow roots and validate `event.isTrusted` before processing inputs [tests/contentTrustBoundary.test.ts:30-58]().
- **`tests/architecture/moduleBoundaries.test.ts`**: Verifies import statements across directories to ensure core files do not reference extension APIs, platform wrappers, or Vue components [tests/test-matrix.json:4-5]() [tests/test-matrix.json:4-5]().
- **`tests/architecture/providerBoundaries.test.ts`**: Asserts that translation providers do not import DOM utilities or content-script runtimes [tests/test-matrix.json:6]() [tests/test-matrix.json:6]().

Sources: `tests/architecture/verificationOwnership.test.ts:77-111`, `tests/contentTrustBoundary.test.ts:30-58`, `tests/test-matrix.json:4-8` [tests/architecture/verificationOwnership.test.ts:77-111]() [tests/contentTrustBoundary.test.ts:30-58]() [tests/test-matrix.json:4-8]()

---

# Page: Privacy and Data Boundaries

# Privacy and Data Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/privacy-policy.md](docs/guide/privacy-policy.md)
- [docs/guide/privacy.md](docs/guide/privacy.md)
- [scripts/run-firefox-config-persistence.mjs](scripts/run-firefox-config-persistence.mjs)
- [scripts/run-privacy-boundary-test.cjs](scripts/run-privacy-boundary-test.cjs)

</details>



## 1. Purpose and Scope
This page details the privacy architecture and data boundaries of FluentRead. FluentRead operates under a decentralized, local-first trust model: it maintains no first-party telemetry servers, sends no user data to creators, and confines all outbound network requests strictly to the user-selected translation or AI providers. This document outlines the data flow, local storage isolation mechanisms, credentials handling, and the automated privacy boundary test suites that enforce these guarantees.

Sources: `docs/guide/privacy.md:1-45`

---

## 2. Outbound Request Architecture and Data Flow
Outbound network requests are initiated only upon explicit user interaction (e.g., triggering page translation, hover lookup, image OCR, or querying the AI reading assistant). Data is transmitted directly from the client browser to the user's configured third-party endpoint (`src/providers/translation/*`) without passing through any intermediate proxy or server owned by FluentRead.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Translation Request"] --> B["Content Script Interaction"]
    end
    subgraph "CodeEntitySpace"
        B --> C["src/app/content/index.ts:startContentApp"]
        C --> D["src/services/translation broker"]
        D --> E["src/providers/translation adapters"]
    end
    E --> F["External Provider API Endpoint"]

    classDef default stroke:#333,fill:#fff;
```
*Figure 1: Data flow from user interaction to external providers.*

Sources: `docs/guide/privacy.md:5-17`, `docs/guide/privacy.md:1-45`

---

## 3. Local-Only Storage and Credential Isolation
All persistent user data—including preferences, site rules, translation caches, vocabulary items, and conversational context—resides locally within the browser's extension-isolated environment or Greasemonkey/Tampermonkey storage (`GM_getValue` / `GM_setValue`) for standalone userscripts.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Local State and Credentials"]
    end
    subgraph "CodeEntitySpace"
        A --> B["src/services/config/store.ts"]
        B --> C["Extension IndexedDB / GM Storage"]
        C --> D["Isolated Credential Context"]
    end

    classDef default stroke:#333,fill:#fff;
```
*Figure 2: Local storage and credential isolation model.*

### Storage Policies
- **Translation Cache**: Managed via Dexie/IndexedDB with strict Time-To-Live (TTL) and LRU eviction. Entries expire based on background policy routines and configuration bindings.
- **API Keys & Credentials**: Stored securely within browser extension storage or `GM_setValue` contexts and are strictly omitted from URL query parameters, custom proxies, and error log bodies (`scripts/run-privacy-boundary-test.cjs`).

Sources: `docs/guide/privacy.md:19-34`, `scripts/run-privacy-boundary-test.cjs:1-1204`

---

## 4. Privacy Boundary Test Suites and Enforcement
Privacy constraints are programmatically enforced via automated test scripts such as `scripts/run-privacy-boundary-test.cjs`. These verification suites assert that:
1. Standalone userscripts and content applications do not pollute host-page Web Storage (`localStorage` / `sessionStorage`) (`scripts/run-privacy-boundary-test.cjs`).
2. Sensitive configuration tokens or proxies are never leaked into counting replicas, page DOM structures, or error reporting (`scripts/run-privacy-boundary-test.cjs`).
3. Provider transport layers and background workers maintain strict isolation boundaries between normal page contexts and privileged extension execution contexts (`scripts/run-firefox-config-persistence.mjs`).

Sources: `scripts/run-privacy-boundary-test.cjs:1-1204`, `scripts/run-firefox-config-persistence.mjs:1-673`

---

# Page: Extension Architecture

# Extension Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entrypoints/background.ts](entrypoints/background.ts)
- [entrypoints/content.ts](entrypoints/content.ts)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [styles/theme.css](styles/theme.css)
- [tests/extensionManifestContract.test.ts](tests/extensionManifestContract.test.ts)
- [wxt.config.ts](wxt.config.ts)

</details>



FluentRead is built on the [WXT framework](https://wxt.dev/) [package.json:80](), utilizing a Manifest V3 architecture to provide a seamless translation experience across Chromium-based browsers (Chrome, Edge) and Firefox [wxt.config.ts:41-59](). The system is partitioned into specialized execution contexts that communicate via a centralized message bus and shared configuration state.

### System Context Diagram

The following diagram bridges natural language concepts of browser execution contexts to specific code entrypoints and composition roots in the codebase.

**Extension Execution Contexts and Code Entities**
```mermaid
graph TD
    subgraph "Background Context"
        BackgroundServiceWorker["BackgroundServiceWorker"]:::code -->|DelegatesTo| startBackgroundApp["startBackgroundApp()"]
        startBackgroundApp -->|InitializedIn| backgroundEntry["entrypoints/background.ts"]
    end

    subgraph "Content Script Context"
        ContentScript["ContentScript"]:::code -->|DelegatesTo| startContentApp["startContentApp()"]
        startContentApp -->|InitializedIn| contentEntry["entrypoints/content.ts"]
    end

    subgraph "Offscreen Document Context"
        OffscreenDocument["OffscreenDocument"]:::code -->|DelegatesTo| startOffscreenApp["startOffscreenApp()"]
        startOffscreenApp -->|InitializedIn| offscreenEntry["entrypoints/offscreen/main.ts"]
    end

    subgraph "Build and Manifest"
        BuildSystem["BuildSystem"]:::code -->|ConfiguredIn| wxtConfig["wxt.config.ts"]
        wxtConfig -->|Generates| manifest["createExtensionManifest()"]
    end

    backgroundEntry -.->|Messaging| contentEntry
    offscreenEntry -.->|OCR/TTS/Bridge| backgroundEntry
```
Sources: [entrypoints/background.ts:1-13](), [entrypoints/content.ts:1-13](), [wxt.config.ts:41-95]()

---

## Core Execution Contexts

### Background Service Worker
The background script, defined in `entrypoints/background.ts`, acts as the extension's central nervous system. It delegates its lifecycle to `startBackgroundApp` [entrypoints/background.ts:7-12](). It manages the lifecycle of translation requests, coordinates between content scripts and offscreen documents, and handles persistent storage, context menus, and global alarms.

For details, see [Background Service Worker](#2.1).
Sources: [entrypoints/background.ts:1-13](), [wxt.config.ts:49-50]()

### Content Script Orchestration
The content script entrypoint `entrypoints/content.ts` is injected into `<all_urls>` [entrypoints/content.ts:9](). It delegates initialization to `startContentApp` [entrypoints/content.ts:7-13](). It is responsible for DOM observation, identifying translatable text nodes, and managing the lifecycle of injected Vue components within a Shadow DOM to prevent style leakage.

For details, see [Content Script Orchestration](#2.2).
Sources: [entrypoints/content.ts:1-13]()

### Offscreen Document
Due to Manifest V3 limitations on service workers (such as lack of DOM access for OCR or audio playback), FluentRead utilizes an `offscreen` document, conditionally enabled based on browser capabilities [wxt.config.ts:66](). This context handles resource-intensive or API-restricted tasks including `Tesseract.js` OCR [package.json:59](), Edge TTS synthesis, and the Chrome built-in Translation API.

For details, see [Offscreen Document](#2.3).
Sources: [wxt.config.ts:61-67](), [package.json:59-59]()

### Build System and Extension Manifest
The extension uses WXT to manage the build pipeline [wxt.config.ts:99](), targeting both Chromium and Firefox. The build configuration handles permission generation, Content Security Policy (`wasm-unsafe-eval` for OCR) [wxt.config.ts:68-70](), and Vite plugins like `escapeExtensionNoncharacters` to ensure compatibility with Edge's strict Unicode handling [wxt.config.ts:19-38]().

For details, see [Build System and Extension Manifest](#2.4).
Sources: [wxt.config.ts:19-95](), [package.json:11-18]()

### Userscript Build Variant
Alongside the browser extension targets, FluentRead provides a standalone userscript build variant located in `userscript/`. It uses a custom Vite configuration to adapt the core application logic to run inside userscript managers like Tampermonkey using GM storage adapters and context shims.

For details, see [Userscript Build Variant](#2.5).
Sources: [package.json:15-35]()

---

## Communication and Data Flow

Communication between execution contexts is handled primarily through runtime messaging protocols and shared storage layers.

**Cross-Context Messaging Flow**
```mermaid
sequenceDiagram
    participant C as "entrypoints/content.ts"
    participant B as "entrypoints/background.ts"
    participant O as "OffscreenContext"

    C->>B: "browser.runtime.sendMessage()"
    B->>B: "Route message to handler modules"
    alt Requires Offscreen Capability
        B->>O: "Dispatch task (OCR / TTS / Translate)"
        O-->>B: "Return task result"
    end
    B-->>C: "sendResponse(result)"
```
Sources: [entrypoints/content.ts:7-13](), [entrypoints/background.ts:7-13]()

### Configuration Persistence and Synchronization
Configuration is managed via a unified store that supports revision tracking and synchronization across contexts. The system uses `@wxt-dev/storage` [package.json:49]() and handles migration logic for settings and provider credentials.

For details, see [Configuration System](#5).
Sources: [package.json:49-49](), [entrypoints/background.ts:7-13]()

---

# Page: Background Service Worker

# Background Service Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reports/firefox-shared-runtime-20260906.md](docs/reports/firefox-shared-runtime-20260906.md)
- [docs/reports/firefox-shared-runtime-20260906/firefox-capture.png](docs/reports/firefox-shared-runtime-20260906/firefox-capture.png)
- [docs/reports/firefox-shared-runtime-20260906/translated-image.png](docs/reports/firefox-shared-runtime-20260906/translated-image.png)
- [docs/reports/firefox-shared-runtime-20260906/verification.json](docs/reports/firefox-shared-runtime-20260906/verification.json)
- [entrypoints/offscreen/index.html](entrypoints/offscreen/index.html)
- [src/app/background/capabilityRegistry.ts](src/app/background/capabilityRegistry.ts)
- [src/app/background/contextMenuRuntime.ts](src/app/background/contextMenuRuntime.ts)
- [src/app/background/messageRuntime.ts](src/app/background/messageRuntime.ts)
- [src/app/offscreen/imageTranslation.ts](src/app/offscreen/imageTranslation.ts)
- [src/app/offscreen/runtime.ts](src/app/offscreen/runtime.ts)
- [src/features/image-translation/background/handlers.ts](src/features/image-translation/background/handlers.ts)
- [src/features/image-translation/background/offscreenAdapter.ts](src/features/image-translation/background/offscreenAdapter.ts)
- [src/features/image-translation/services/client.ts](src/features/image-translation/services/client.ts)
- [src/features/image-translation/services/remoteImage.ts](src/features/image-translation/services/remoteImage.ts)
- [tests/imageContextMenu.test.ts](tests/imageContextMenu.test.ts)
- [tests/imageGlossaryContext.test.ts](tests/imageGlossaryContext.test.ts)
- [tests/imageTranslationSecurityContract.test.ts](tests/imageTranslationSecurityContract.test.ts)
- [tests/offscreenAdapters.test.ts](tests/offscreenAdapters.test.ts)

</details>



## Purpose and Scope

The Background Service Worker (`src/app/background/`) serves as the central orchestration hub and composition root for the FluentRead extension (`src/app/background/messageRuntime.ts:1-6]`). It manages long-lived states, coordinates multi-step workflows (such as image OCR, text-to-speech, writing assistance, and deep harness reading loops), handles configuration persistence and broadcasting, and acts as a gateway for browser runtime APIs and offscreen document communication `[src/app/background/messageRuntime.ts:1-6]()`.

Sources: `[src/app/background/messageRuntime.ts:1-6]()`

---

## Message Router and Runtime

The background script operates as a singleton message broker. The WXT background entrypoint delegates its orchestration lifecycle to `installBackgroundMessageRuntime` `[src/app/background/messageRuntime.ts:56-64]()`, which registers a static handler registry with `browser.runtime.onMessage` via `createBackgroundMessageRouter` `[src/app/background/messageRuntime.ts:14-14]`, `[src/app/background/messageRuntime.ts:63-64]()`.

### Diagram: Background Message Routing & Code Entity Space

```mermaid
graph TD
    subgraph "Browser Runtime"
        M["browser.runtime.onMessage"]
        A["browser.alarms.onAlarm"]
    end

    subgraph "Background Composition Root [src/app/background/messageRuntime.ts]"
        R["createBackgroundMessageRouter"]
        H1["createConfigBackgroundHandlers"]
        H2["createImageTranslationBackgroundHandlers"]
        H3["installHarnessBackgroundRuntime"]
        H4["createTranslationCacheHandlers"]
        H5["installWritingBackgroundRuntime"]
    end

    subgraph "Services & Repositories"
        S1["configStore [src/services/config/store.ts]"]
        S2["translationCache [src/app/translation/runtime.ts]"]
        S3["modelUsageRepository [src/platform/storage/modelUsageRepository.ts]"]
    end

    M --> R
    R --> H1 & H2 & H3 & H4 & H5
    H1 --> S1
    H4 --> S2
    H2 --> S3
    A -->|"Maintenance Alarms"| AL["installBackgroundMaintenanceRuntime"]
    AL --> S2
```
Sources: `[src/app/background/messageRuntime.ts:14-80]`, `[src/services/config/store.ts:1-10]`, `[src/app/translation/runtime.ts:1-20]`, `[src/platform/storage/modelUsageRepository.ts:1-10]()`

---

## Handler Modules and Context Integration

The background architecture delegates specific domain workflows to modular handler factories under `src/app/background/handlers/` and feature namespaces:

*   **Translation & Cancellation**: `createTranslationRequestRegistry`, `createTranslationCancelHandler`, and request fallback functions manage active translation streams and allow aborting pending network calls `[src/app/background/messageRuntime.ts:27-27]()`.
*   **Translation Cache**: `createTranslationCacheHandlers` exposes statistics querying (`GET_TRANSLATION_CACHE_STATS_MESSAGE`) and cache wiping, paired with `createTranslationCacheInvalidationBroadcaster` which notifies active content tabs to drop stale in-memory cached entries `[src/app/background/messageRuntime.ts:16-16]`, `[src/app/background/handlers/translationCache.ts:1-40]()`.
*   **Config Persistence**: Manages storage read/write, undo/redo history, and cross-context broadcasting `[src/app/background/messageRuntime.ts:39-40]`, `[src/app/background/configMessageHandlers.ts:1-15]()`.
*   **Image & Area Translation Handlers**: `createImageTranslationBackgroundHandlers` and `createAreaTranslationBackgroundHandlers` validate OCR payloads, manage language packs, and route compute-heavy tasks to the offscreen document via `imageTranslationOffscreenAdapter` `[src/app/background/messageRuntime.ts:15-23]`, `[src/features/image-translation/background/handlers.ts:100-145]`, `[src/features/image-translation/background/offscreenAdapter.ts:63-132]()`.
*   **Context Menus**: `installBackgroundContextMenus` synchronizes the browser context menu state with the active tab's translation status and image translation preferences `[src/app/background/contextMenuRuntime.ts:30-60]()`.

Sources: `[src/app/background/messageRuntime.ts:15-40]`, `[src/app/background/handlers/translationCache.ts:1-40]`, `[src/features/image-translation/background/handlers.ts:100-145]`, `[src/features/image-translation/background/offscreenAdapter.ts:63-132]`, `[src/app/background/contextMenuRuntime.ts:30-60]()`

---

## Offscreen Coordination and Code Entity Space

Compute-intensive features like Tesseract OCR, image transformations, and isolated Web Audio playback require DOM or Worker environments not available directly in non-persistent service workers. The background runtime bridges these tasks to an offscreen document (`offscreen.html`) or shared iframe via domain adapters.

### Diagram: Background-to-Offscreen Coordination Space

```mermaid
graph TD
    subgraph "Background Runtime"
        MR["installBackgroundMessageRuntime [messageRuntime.ts]"]
        TH["createImageTranslationBackgroundHandlers [handlers.ts]"]
        OA["imageTranslationOffscreenAdapter [offscreenAdapter.ts]"]
    end

    subgraph "Platform Communication"
        EDC["extensionDomClient [src/platform/offscreen/client.ts]"]
    end

    subgraph "Offscreen Document"
        OR["startOffscreenApp [src/app/offscreen/runtime.ts]"]
        OCR["recognizeImage / translateImageInOffscreen"]
        TTS["createSelectionTtsPlayer [ttsPlayback.ts]"]
    end

    MR --> TH
    TH --> OA
    OA --> EDC
    EDC -->|"chrome.runtime.sendMessage"| OR
    OR --> OCR
    OR --> TTS
```
Sources: `[src/app/background/messageRuntime.ts:35-37]`, `[src/features/image-translation/background/offscreenAdapter.ts:63-132]`, `[src/app/offscreen/runtime.ts:28-66]`, `[src/platform/offscreen/client.ts:1-30]()`

---

## Capability Registry and Tab Translation State Store

*   **Capability Registry**: `browserCapabilities` inspects the host browser runtime (Chrome vs Firefox vs Edge) to dynamically gate offscreen translation bridges, OCR execution, and platform-specific translation hooks `[src/app/background/messageRuntime.ts:32-38]()`.
*   **Tab Translation State Store**: `TabTranslationStateStore` tracks whether full-page translation or site disabling is active for each browser tab ID (`isBrowserTabId`), ensuring states persist across tab navigations and correctly update UI elements and context menus `[src/app/background/messageRuntime.ts:30-31]`, `[src/app/background/tabTranslationState.ts:1-30]()`.

Sources: `[src/app/background/messageRuntime.ts:30-38]`, `[src/app/background/tabTranslationState.ts:1-30]()`

---

## Maintenance Alarms and Periodic Tasks

Background alarms (`browser.alarms`) handle routine maintenance tasks:
*   Automatic encrypted configuration backups performed at regular intervals `[src/app/background/configAutoBackupRuntime.ts:1-15]()`.
*   Translation cache pruning to enforce TTL expiry and item size limits `[src/services/translation/cache.ts:163-186]()`.
*   Recovery of interrupted assistant conversation streams stored in IndexedDB `[tests/harnessConversationPersistence.test.ts:89-96]()`.

Sources: `[src/app/background/configAutoBackupRuntime.ts:1-15]`, `[src/services/translation/cache.ts:163-186]`, `[tests/harnessConversationPersistence.test.ts:89-96]()`

---

# Page: Content Script Orchestration

# Content Script Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/testing/run-page-loop-ui-test.cjs](scripts/testing/run-page-loop-ui-test.cjs)
- [scripts/testing/run-popup-startup-ui-test.cjs](scripts/testing/run-popup-startup-ui-test.cjs)
- [src/app/background/configMessageHandlers.ts](src/app/background/configMessageHandlers.ts)
- [src/app/content/hotkeyRuntime.ts](src/app/content/hotkeyRuntime.ts)
- [src/app/content/messageRuntime.ts](src/app/content/messageRuntime.ts)
- [src/app/content/pageAvailability.ts](src/app/content/pageAvailability.ts)
- [src/app/content/pageLifecycle.ts](src/app/content/pageLifecycle.ts)
- [src/app/content/qqMailFrameRuntime.ts](src/app/content/qqMailFrameRuntime.ts)
- [src/app/content/runtime.ts](src/app/content/runtime.ts)
- [src/features/image-translation/content/runtime.ts](src/features/image-translation/content/runtime.ts)
- [src/features/selection-translation/content/modalDialogHost.ts](src/features/selection-translation/content/modalDialogHost.ts)
- [src/features/video-subtitle/content/videoPlayerLocator.ts](src/features/video-subtitle/content/videoPlayerLocator.ts)
- [src/platform/shadow-ui/pageBridgeCore.ts](src/platform/shadow-ui/pageBridgeCore.ts)
- [src/services/config/store.ts](src/services/config/store.ts)
- [src/services/translation/legacyPageCache.ts](src/services/translation/legacyPageCache.ts)
- [tests/architecture/verificationOwnership.test.ts](tests/architecture/verificationOwnership.test.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/contentFeatureLifecycle.test.ts](tests/contentFeatureLifecycle.test.ts)
- [tests/contentHotkeyRuntime.test.ts](tests/contentHotkeyRuntime.test.ts)
- [tests/contentMessageRuntime.test.ts](tests/contentMessageRuntime.test.ts)
- [tests/contentRuntimeLifecycle.test.ts](tests/contentRuntimeLifecycle.test.ts)
- [tests/imageTranslationRuntime.test.ts](tests/imageTranslationRuntime.test.ts)
- [tests/mainWorldBridgeCore.test.ts](tests/mainWorldBridgeCore.test.ts)
- [tests/modalDialogHost.test.ts](tests/modalDialogHost.test.ts)
- [tests/videoPlayerLocator.test.ts](tests/videoPlayerLocator.test.ts)

</details>



The content script subsystem (`src/app/content`) serves as the primary orchestration layer for FluentRead inside browser tabs. It acts as the composition root for all in-page features, managing the content script lifecycle, site rule evaluations, hotkey bindings, shadow-root UI isolation, content messaging, and main-world bridges.

## Composition Root and Lifecycle (`startContentApp`)

The entrypoint delegates tab-level logic to the content application composition root `startContentApp` defined in `[src/app/content/runtime.ts:54-110]()`. It receives a WXT `ContentScriptContext` and browser capabilities, waits for configuration readiness via `configReady`, establishes an `AbortController` signal for tear-down, installs page lifecycle observers, clears legacy page translation caches, and evaluates site-level disable states `[src/app/content/runtime.ts:54-71]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Init["Extension Initialization"]
        ConfigWait["Wait For Configuration"]
        LifecycleHook["Install Page Lifecycle"]
        FeatureActivate["Activate Page Features"]
        TearDown["Abort And Cleanup"]
    end

    subgraph "Code Entity Space"
        Start["startContentApp()"]
        Ready["configReady"]
        Install["installContentPageLifecycle()"]
        Activate["activatePageFeatures()"]
        Cleanup["disposePageFeatures()"]
    end

    Init --> Start
    Start --> Ready
    Ready --> Install
    Install --> LifecycleHook
    LifecycleHook --> FeatureActivate
    FeatureActivate --> Activate
    TearDown --> Cleanup

    Sources["Sources: src/app/content/runtime.ts:54-110"]
```

Sources:
- `[src/app/content/runtime.ts:54-110]()`

## Page Availability, Site Rules and SPA Routing

The page availability module (`src/app/content/pageAvailability.ts`) governs whether features should be active based on user settings, domain exclusions, and video/SPA route transitions.

*   **Auto-Translation Check**: `shouldAutomaticallyTranslatePage` evaluates URL patterns against user configuration rules `[src/app/content/pageAvailability.ts:16-21]()`.
*   **Availability Runtime**: `createContentPageAvailabilityRuntime` coordinates MAIN-world bridge activation, feature mounting, and video subtitle syncing idempotently `[src/app/content/pageAvailability.ts:45-125]()`.

```mermaid
graph TD
    subgraph "Availability Control"
        Check["shouldAutomaticallyTranslatePage()"]
        Runtime["createContentPageAvailabilityRuntime()"]
        Reconcile["reconcile()"]
    end

    subgraph "Lifecycle Actions"
        Activate["activatePageFeatures()"]
        Dispose["disposePageFeatures()"]
        SyncVideo["syncVideoSubtitlePage()"]
    end

    Check --> Runtime
    Runtime --> Reconcile
    Reconcile -->|Enabled| Activate
    Reconcile -->|Disabled| Dispose
    Activate --> SyncVideo

    Sources["Sources: src/app/content/pageAvailability.ts:16-125"]
```

Sources:
- `[src/app/content/pageAvailability.ts:16-125]()`

## Hotkey and Gesture Runtimes

The hotkey runtime (`src/app/content/hotkeyRuntime.ts`) manages keyboard and mouse gesture bindings inside the host document.

*   **Selection Conflict Resolution**: `shouldReserveSelectionShortcut` determines whether an active text selection takes precedence over full-page or floating ball triggers `[src/app/content/hotkeyRuntime.ts:77-92]()`.
*   **Floating Ball Hotkey**: `installFloatingBallHotkey` listens for configured key combinations to toggle translation state while verifying trust boundaries `[src/app/content/hotkeyRuntime.ts:104-145]()`.

```mermaid
graph TD
    subgraph "Gesture Input"
        Event["keydown / keyup Event"]
    end

    subgraph "Code Entity Space: hotkeyRuntime.ts"
        Check["shouldReserveSelectionShortcut()"]
        Match["matchesSelectionTranslatorShortcut()"]
        Ball["installFloatingBallHotkey()"]
    end

    Event --> Check
    Check -->|Has Active Selection| Match
    Check -->|No Selection Candidate| Ball

    Sources["Sources: src/app/content/hotkeyRuntime.ts:45-145"]
```

Sources:
- `[src/app/content/hotkeyRuntime.ts:45-145]()`

## Modal Dialog Host Integration (Selection Translation)

When the user selects text inside a native HTML `<dialog>` element rendered in the top layer via `showModal()`, standard absolute-positioned overlays are trapped behind backdrop layers. The modal dialog host controller (`[src/features/selection-translation/content/modalDialogHost.ts:147-153]()`) handles this by detecting common modal dialogs, creating anchored coordinate slots, and migrating the selection translator host.

*   **Modal Detection**: `findSelectionModalDialog` inspects range boundaries across shadow DOM boundaries to locate an active `:modal` dialog `[src/features/selection-translation/content/modalDialogHost.ts:46-51]()`.
*   **Slot Calibration**: `calibrateModalDialogHostSlot` measures layout bounds and compensates for scale transforms applied to the dialog element `[src/features/selection-translation/content/modalDialogHost.ts:95-134]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Select["User Selects Text in Modal"]
        Find["Locate Parent Dialog"]
        Migrate["Move Host to Dialog Slot"]
        Calibrate["Calibrate Scale & Position"]
    end

    subgraph "Code Entity Space"
        RangeCheck["findSelectionModalDialog()"]
        Controller["createModalDialogHostController()"]
        Slot["createModalDialogHostSlot()"]
        Calib["calibrateModalDialogHostSlot()"]
    end

    Select --> RangeCheck
    RangeCheck --> Find
    Find --> Controller
    Controller --> Slot
    Slot --> Migrate
    Migrate --> Calib
    Calib --> Calibrate

    Sources["Sources: src/features/selection-translation/content/modalDialogHost.ts:46-134"]
```

Sources:
- `[src/features/selection-translation/content/modalDialogHost.ts:46-134]`, `[tests/modalDialogHost.test.ts:31-72]()`

## Content Message Runtime

The content message runtime (`[src/app/content/messageRuntime.ts]()`) maps messages sent from the background service worker or popup into localized content operations.

*   **Handler Factory**: `createContentRuntimeMessageHandler` constructs a message handler bound to the current document's lifecycle `[src/app/content/messageRuntime.ts]()`.
*   **Feature Control**: Processes payload types such as `toggleFloatingBall`, `updateSelectionTranslatorMode`, `toggleSelectionAreaTranslator`, and `toggleImageTranslator`, returning explicit success or disabled statuses.

Sources:
- `[src/app/content/messageRuntime.ts]()`

## Shadow-Root UI Installation and Trust Boundaries

FluentRead isolates injected UI components (floating ball, selection translator, area translator, image OCR overlay) within Shadow DOM roots configured with `mode: 'closed'` to prevent host page script interference and style leakage `[tests/contentTrustBoundary.test.ts:51-57]()`.

*   **Trusted Event Verification**: All content interaction handlers explicitly verify `event.isTrusted` before processing mouse or keyboard side effects `[tests/contentTrustBoundary.test.ts:44]()`.
*   **UI Mounting**: Utilizes WXT's `createShadowRootUi` utility to inject isolated UI trees `[src/app/content/runtime.ts:10]()`.

Sources:
- `[tests/contentTrustBoundary.test.ts:44-57]`, `[src/app/content/runtime.ts:10]()`

## Input-Box Translation Coordination

The input-box translation feature coordinates inline text translation for `input`, `textarea`, and `contenteditable` elements.

### Trigger and Detection
*   **Trigger Matching**: Identifies triggers such as triple spaces or custom delimiters.
*   **Shadow DOM Penetration**: Penetrates shadow boundaries to locate the focused editable element.

### Atomic Commitment Logic
To avoid overwriting user edits during asynchronous translation, the orchestrator uses snapshot validation via `canCommitInputBoxTranslation`.

```mermaid
sequenceDiagram
    participant User
    participant Content as InputTranslationFeature
    participant Background as Translation Service

    User->>Content: Types trigger sequence
    Content->>Content: snapshot = getInputBoxValueSnapshot()
    Content->>Background: translate(text)
    Note over User,Content: User continues typing?
    Background-->>Content: translation result
    Content->>Content: canCommitInputBoxTranslation(snapshot, current)
    alt Value matches snapshot
        Content->>User: Insert translated text
    else Value modified by user
        Content->>Content: Discard translation result
    end

    Sources["Sources: src/app/content/runtime.ts:80-89"]
```

Sources:
- `[src/app/content/runtime.ts:80-89]()`

---

# Page: Offscreen Document

# Offscreen Document

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/area-translation.md](docs/guide/area-translation.md)
- [entrypoints/offscreen/main.ts](entrypoints/offscreen/main.ts)
- [scripts/testing/verify-extension-manifests.mjs](scripts/testing/verify-extension-manifests.mjs)
- [src/app/offscreen/messageRouter.ts](src/app/offscreen/messageRouter.ts)
- [src/features/area-translation/protocol.ts](src/features/area-translation/protocol.ts)
- [src/features/image-translation/ocrLanguages.ts](src/features/image-translation/ocrLanguages.ts)
- [src/features/image-translation/services/offscreenRuntime.ts](src/features/image-translation/services/offscreenRuntime.ts)
- [src/features/image-translation/ui/ImageOcrSettings.vue](src/features/image-translation/ui/ImageOcrSettings.vue)
- [src/platform/offscreen/client.ts](src/platform/offscreen/client.ts)
- [tests/backgroundFeatureHandlers.test.ts](tests/backgroundFeatureHandlers.test.ts)
- [tests/featureVerticalSliceRegression.test.ts](tests/featureVerticalSliceRegression.test.ts)
- [tests/imageTranslation.test.ts](tests/imageTranslation.test.ts)
- [tests/offscreenClient.test.ts](tests/offscreenClient.test.ts)
- [tests/offscreenMessageRouter.test.ts](tests/offscreenMessageRouter.test.ts)

</details>



The Offscreen Document (`offscreen.html`) provides a dedicated DOM environment for operations that are restricted or unavailable within the Background Service Worker in Manifest V3. It acts as a bridge for browser-internal APIs (Chrome Translation), heavy computational tasks (Tesseract.js OCR), canvas-based image manipulation, and audio playback isolation.

## Purpose and Scope

FluentRead utilizes the Offscreen context to execute logic that requires a `window` object, DOM elements, or specific browser permissions not available in the Service Worker:
1. **Chrome Translation API**: Accesses the built-in browser translator, which requires a persistent DOM context [entrypoints/offscreen/main.ts:1-9]().
2. **OCR via Tesseract.js**: Executes image recognition in an environment allowing Web Workers and IndexedDB for language model caching [src/features/image-translation/services/ocrRuntime.ts:1-15]().
3. **Image and Area Translation**: Performs pixel-level operations including `CanvasRenderingContext2D` inpainting, text wrapping, and font scaling [src/features/image-translation/services/offscreenRuntime.ts:1-19]().
4. **Audio Playback Isolation**: Plays TTS audio via `HTMLAudioElement` to bypass host-page Content Security Policies (CSP) [src/app/offscreen/runtime.ts:27-41]().

Sources: [entrypoints/offscreen/main.ts:1-9](), [src/app/offscreen/runtime.ts:1-54]()

## Lifecycle and Client Architecture

The Offscreen context is managed by `createOffscreenClient`, which handles lazy creation, ready-state handshaking, and automatic reconstruction if the context is lost [src/platform/offscreen/client.ts:108-124]().

### Client Communication and Routing Bridge
The following diagram maps the logical background client and offscreen router entities to their respective code functions and classes, bridging natural language concepts to code identifiers.

Title: Offscreen Client and Message Router Mapping

```mermaid
graph TD
    subgraph "Background Infrastructure"
        Client["chromeOffscreenClient"] -->|invoke| Send["OffscreenClient.send"]
        Send -->|dispatch| Runtime["runtime.sendMessage"]
    end

    subgraph "Offscreen Composition Root"
        Runtime -->|intercept| Listener["createOffscreenMessageListener"]
        Listener -->|route tts| Tts["SelectionTtsPlayer"]
        Listener -->|route chrome api| Chrome["translateWithChromeApi"]
        Listener -->|route ocr| Ocr["recognizeImage"]
        Listener -->|route image| Img["translateImageInOffscreen"]
    end
```
Sources: [src/platform/offscreen/client.ts:108-170](), [src/app/offscreen/messageRouter.ts:151-165]()

## Message Router and Protocol

The message router `createOffscreenMessageListener` parses and dispatches runtime messages sent to the Offscreen document [src/app/offscreen/messageRouter.ts:151-165](). It validates inputs such as request IDs, base64 data URLs, source languages, and viewport selection dimensions before forwarding them to underlying services.

* **Ready Handshake**: Responds to `OFFSCREEN_READY_MESSAGE_TYPE` to confirm that the offscreen document has completed listener registration [tests/offscreenMessageRouter.test.ts:62-66]().
* **Error Preservation**: Retains structured error shapes for Chrome translation preparation failures and model unavailability [src/app/offscreen/messageRouter.ts:125-137]().

Sources: [src/app/offscreen/messageRouter.ts:55-148](), [tests/offscreenMessageRouter.test.ts:62-130]()

## Image Translation and OCR Pipeline

The Offscreen context hosts the full image processing pipeline. This avoids CSP blocks on host pages when loading OCR workers or performing canvas exports.

### Image Processing and OCR Architecture
The diagram below maps the natural language subsystems of image processing to their corresponding code modules and functions.

Title: Image Translation and OCR Pipeline Entity Bridge

```mermaid
graph TD
    subgraph "Offscreen Entry Bridge"
        Runtime["startOffscreenApp"] -->|wires| ImgService["translateImageInOffscreen"]
        Runtime -->|wires| AreaService["translateAreaInOffscreen"]
    end

    subgraph "Feature Services Layer"
        ImgService -->|loads bitmap| Load["loadImage"]
        AreaService -->|crops rect| Crop["areaRectToImageCrop"]
        Load -->|extract text| Ocr["recognizeImage"]
        Ocr -->|inpaint regions| Inpaint["inpaintTextRegions"]
        Inpaint -->|draw text| Render["drawTranslatedText"]
    end
```
Sources: [src/app/offscreen/runtime.ts:26-50](), [src/features/image-translation/services/offscreenRuntime.ts:93-172]()

## TTS Audio Playback Isolation

FluentRead uses the Offscreen Document to play audio synthesized via external text-to-speech providers. This ensures playback is not interrupted by the host page's security settings.

* **Audio Decapsulation**: Decodes base64 audio strings into `Uint8Array` chunks and constructs Blob URLs (`URL.createObjectURL`) for `HTMLAudioElement` [src/app/offscreen/runtime.ts:18-31]().
* **Playback Lifecycle**: `SelectionTtsPlayer` manages active audio instances and reports state changes back to the background worker [src/app/offscreen/runtime.ts:27-41]().

Sources: [src/app/offscreen/runtime.ts:18-41]()

## Technical Implementation Details

### Key Entities and Roles

| Entity | Location | Role |
| :--- | :--- | :--- |
| `OffscreenClient` | [src/platform/offscreen/client.ts:108]() | Infrastructure for creating and sending messages to the Offscreen doc. |
| `createOffscreenMessageListener` | [src/app/offscreen/messageRouter.ts:151]() | Validates and dispatches incoming messages to internal services. |
| `translateAreaInOffscreen` | [src/features/image-translation/services/offscreenRuntime.ts:93]() | Handles area-specific translation by cropping the image before OCR. |
| `areaRectToImageCrop` | [src/features/area-translation/protocol.ts:8]() | Converts viewport coordinates to image-relative pixels. |
| `recognizeImage` | [src/features/image-translation/services/ocrRuntime.ts:1]() | Orchestrates Tesseract.js recognition and worker lifecycle. |

Sources: [src/platform/offscreen/client.ts:108](), [src/app/offscreen/messageRouter.ts:151](), [src/features/image-translation/services/offscreenRuntime.ts:93](), [src/features/area-translation/protocol.ts:8](), [src/features/image-translation/services/ocrRuntime.ts:1]()

### Data Structures

#### AreaTranslationSelection
Defines the geometric bounds for area translation, mapped from the user's viewport to the actual image pixels.
[src/features/area-translation/protocol.ts:8]()
```typescript
interface AreaTranslationSelection {
    left: number;
    top: number;
    width: number;
    height: number;
    viewportWidth: number;
    viewportHeight: number;
}
```

#### OffscreenImageTranslationResult
The final output of the image processing pipeline, containing the inpainted image and metadata for the translated lines.
[src/features/image-translation/services/offscreenRuntime.ts:15-18]()
```typescript
interface OffscreenImageTranslationResult {
    image: string; // DataURL of the processed image
    lines: OffscreenImageTranslationLine[];
}
```

Sources: [src/features/area-translation/protocol.ts:7-8](), [src/features/image-translation/services/offscreenRuntime.ts:13-18]()

---

# Page: Build System and Extension Manifest

# Build System and Extension Manifest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [entrypoints/background.ts](entrypoints/background.ts)
- [entrypoints/content.ts](entrypoints/content.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [public/icon/128.png](public/icon/128.png)
- [public/icon/16.png](public/icon/16.png)
- [public/icon/256.png](public/icon/256.png)
- [public/icon/32.png](public/icon/32.png)
- [public/icon/48.png](public/icon/48.png)
- [public/icon/512.png](public/icon/512.png)
- [public/icon/64.png](public/icon/64.png)
- [tests/extensionManifestContract.test.ts](tests/extensionManifestContract.test.ts)
- [wxt.config.ts](wxt.config.ts)

</details>



This page documents the build infrastructure of FluentRead, powered by the **WXT (Web Extension Toolbox)** framework and Vite. It covers the dynamic generation of Manifest V3 and MV2 configurations across browsers, permission boundaries, Content Security Policies (CSP), the `escapeExtensionNoncharacters` Vite plugin for Edge compatibility, public asset bundling for AI runtimes, browser-specific runner profiles, TypeScript configuration, `pnpm` build targets, and automated manifest contract testing.

---

## WXT Configuration and Manifest V3

FluentRead centralizes its extension metadata, permissions, host rules, and web-accessible resources in `wxt.config.ts` via the `createExtensionManifest` factory function [wxt.config.ts:41-95](). 

### Dynamic Permissions and Browser Capabilities
The manifest generator evaluates target browser capabilities using `resolveBrowserCapabilities` to conditionally include permissions [wxt.config.ts:44-47](). For instance, the `offscreen` permission is added only for Chromium-based platforms (Chrome and Edge MV3) where offscreen document APIs are supported, preventing validation errors on Firefox or MV2 targets [wxt.config.ts:44-67]().

| Category | Value / Details | Purpose |
| :--- | :--- | :--- |
| **Permissions** | `storage`, `unlimitedStorage`, `alarms`, `contextMenus`, `offscreen` (conditional) | Persistent local state, large caching capacity, background maintenance alarms, context menu integration, and isolated offscreen rendering tasks [wxt.config.ts:61-67](). |
| **Host Permissions** | `<all_urls>`, translation provider domains (`translate.google.com`, `deeplx.1stg.me`, etc.), local addresses | Grants broad capability for `captureVisibleTab` and global content script injection alongside specific translation API routes [wxt.config.ts:71-85](). |
| **CSP** | `script-src 'self' 'wasm-unsafe-eval'; object-src 'self';` | Permits WebAssembly execution required by Tesseract.js and AI runtimes inside extension pages [wxt.config.ts:68-70](). |
| **Web Accessible Resources** | `icon/*.png` | Exposes extension icons to host web pages using dynamic URLs (`use_dynamic_url: true`) [wxt.config.ts:86-92](). |

### Firefox-Specific Gecko Settings
When targeting Firefox (`env.browser === 'firefox'`), `createExtensionManifest` injects browser-specific settings under `browser_specific_settings.gecko` [wxt.config.ts:45-59](). This declares the stable extension UUID (`{3096bd53-3bda-4556-b076-ebf47442a5c1}`), a strict minimum version requirement (`strict_min_version: '140.0'`), and Firefox-specific `data_collection_permissions` reflecting transmitted data categories (`websiteContent`, `authenticationInfo`, and `personalCommunications`) [wxt.config.ts:46-56]().

Sources: [wxt.config.ts:41-95](), [tests/extensionManifestContract.test.ts:30-92]()

---

## Vite Plugin: `escapeExtensionNoncharacters`

Microsoft Edge's content script loader strictly rejects extension chunks containing Unicode non-characters (`U+FFFE` and `U+FFFF`), falsely reporting them as invalid UTF-8 encodings. 

### Implementation Details
To circumvent this, a custom Vite plugin named `escapeExtensionNoncharacters` inspects built bundles during the `generateBundle` hook and rewrites actual Unicode non-characters into standard ASCII escape sequences (`\uFFFE` or `\uFFFF`) [wxt.config.ts:19-38](). 

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_BUILD["Vite Bundle Generation"]
        NL_FILTER["Chunk Filter"]
        NL_ESCAPE["Non-character Replacement"]
    end

    subgraph "Code_Entity_Space"
        CE_PLUGIN["escapeExtensionNoncharacters in wxt.config.ts"]
        CE_HOOK["generateBundle(_options, bundle)"]
        CE_REGEX["replace(/[\uFFFE\uFFFF]/g)"]
    end

    NL_BUILD -- "hooks into" --> CE_PLUGIN
    CE_PLUGIN -- "defines" --> CE_HOOK
    CE_HOOK -- "processes chunks" --> CE_FILTER
    CE_FILTER -- "transforms via" --> CE_REGEX
```

Sources: [wxt.config.ts:19-38]()

---

## Public Assets and Transformer Bundling

To support local AI features and OCR pipelines across browser targets, `wxt.config.ts` configures public asset hooks and packaging rules [wxt.config.ts:141-152]().

- **Public Asset Hook:** The `build:publicAssets` hook injects WebAssembly and JSEP modules from `@huggingface/transformers` (`ort-wasm-simd-threaded.jsep.mjs` and `ort-wasm-simd-threaded.jsep.wasm`) directly into the `fluent-read-ai/` destination folder [wxt.config.ts:146-152]().
- **Zip Exclusions:** The `zip` configuration excludes local coverage artifacts (`coverage/**`) from release archives while ensuring all required OCR and transformer assets are bundled for all browser targets [wxt.config.ts:141-145]().

Sources: [wxt.config.ts:141-152]()

---

## Browser-Specific Runner Profiles

For local development and automated testing (`pnpm dev:firefox`), WXT coordinates with `web-ext` using pre-configured Firefox preferences [wxt.config.ts:104-123](). 

The `webExt.firefoxPref` block disables onboarding screens, the "What's New" panel, default browser checks, and `about:welcome` views (`browser.aboutwelcome.enabled: false`, `trailhead.firstrun.didSeeAboutWelcome: true`, etc.) to ensure a clean, headless-safe environment for UI regression tests and RDP-based persistence scripts [wxt.config.ts:107-122]().

Sources: [wxt.config.ts:104-123]()

---

## Build Targets (`pnpm` Scripts)

The `package.json` file orchestrates production builds, development servers, test suites, and maintenance verification scripts [package.json:11-42]().

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `dev` | `wxt` | Starts local development server for Chromium [package.json:12]() |
| `dev:firefox` | `wxt -b firefox` | Starts local development server for Firefox with runner prefs [package.json:13]() |
| `build` | `wxt build` | Compiles production extension package for Chromium [package.json:14]() |
| `build:firefox` | `wxt build -b firefox` | Compiles production extension package for Firefox [package.json:16]() |
| `build:userscript` | `vite build --config userscript/vite.config.ts` | Builds the standalone userscript variant [package.json:15]() |
| `verify:extension-manifests` | `node scripts/testing/verify-extension-manifests.mjs` | Audits generated extension manifests against permission rules [package.json:28]() |
| `zip` | `wxt zip` / `wxt zip -b firefox` | Generates distributable extension zip archives [package.json:17-18]() |

Sources: [package.json:11-42]()

---

## Manifest Contract Tests

To prevent permission regressions and platform mismatch issues, the test suite includes `tests/extensionManifestContract.test.ts` [tests/extensionManifestContract.test.ts:20-149]().

### Key Verifications
1. **Offscreen Permission Rule:** Verifies that the `offscreen` permission appears exactly once and solely for Chrome and Edge MV3 builds [tests/extensionManifestContract.test.ts:40-60]().
2. **Firefox Gecko Settings:** Ensures Firefox manifests declare the exact Gecko ID, strict minimum version `140.0`, and correct data collection permissions while omitting them for Chrome [tests/extensionManifestContract.test.ts:80-92]().
3. **Content Script Matchers:** Validates that content scripts like `entrypoints/youtubeBridge.content.ts` target only YouTube domains (`*://*.youtube.com/*`, `*://youtube.com/*`) without over-expanding host injections [tests/extensionManifestContract.test.ts:135-149]().

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        N_TEST["Manifest Contract Validation"]
        N_PERM["Permission Scope Check"]
        N_GECKO["Firefox Gecko Settings Verification"]
    end

    subgraph "Code_Entity_Space"
        C_SUITE["tests/extensionManifestContract.test.ts"]
        C_FUNC["createExtensionManifest"]
        C_ASSERT["expect(manifest).toMatch(...)"]
    end

    N_TEST -- "executes" --> C_SUITE
    C_SUITE -- "invokes" --> C_FUNC
    C_SUITE -- "asserts via" --> C_ASSERT
    N_PERM -- "checked by" --> C_SUITE
    N_GECKO -- "validated by" --> C_SUITE
```

Sources: [tests/extensionManifestContract.test.ts:20-149]()

---

# Page: Userscript Build Variant

# Userscript Build Variant

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/userscript.md](docs/guide/userscript.md)
- [scripts/run-userscript-smoke-test.cjs](scripts/run-userscript-smoke-test.cjs)
- [scripts/verify-userscript-build.mjs](scripts/verify-userscript-build.mjs)
- [src/core/translation/registry.ts](src/core/translation/registry.ts)
- [tests/userscriptMetadata.test.ts](tests/userscriptMetadata.test.ts)
- [tests/userscriptPlatform.test.ts](tests/userscriptPlatform.test.ts)
- [tests/userscriptStorage.test.ts](tests/userscriptStorage.test.ts)
- [userscript/context.ts](userscript/context.ts)
- [userscript/main.ts](userscript/main.ts)
- [userscript/metadata.ts](userscript/metadata.ts)
- [userscript/platform.ts](userscript/platform.ts)
- [userscript/vite.config.ts](userscript/vite.config.ts)

</details>



## Purpose and Scope

This document details section 2.5 of the FluentRead architecture, covering the **Userscript Build Variant** located in the `userscript/` directory. The userscript variant allows the core translation engine, configuration models, and portions of the Vue UI layer to execute as a standalone userscript (compatible with Tampermonkey, Violentmonkey, and mobile script managers like Via) without requiring web extension APIs (`chrome.*` or `browser.*`). 

This page covers the Vite build configuration (`userscript/vite.config.ts`), the userscript metadata block (`userscript/metadata.ts`), the Greasemonkey (GM) storage adapter (`userscript/storage.ts`), the content context shim (`userscript/context.ts`), the bootstrap and platform message handler (`userscript/main.ts`, `userscript/platform.ts`), the settings panel (`userscript/SettingsPanel.vue`), and the build verification and smoke test frameworks (`scripts/verify-userscript-build.mjs`, `scripts/run-userscript-smoke-test.cjs`).

---

## Architecture and Bootstrap Overview

The userscript variant takes the shared translation and core rendering logic from `src/` and bundles them into a self-contained, single-file script (`fluent-read.user.js`). 

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["UserscriptBootstrapAndEntry"]
      B["CompatibilityPrelude"]
      C["ExecutionGuard"]
      D["MetadataBlock"]
      E["PlatformMessageRouter"]
    end
    subgraph "CodeEntitySpace"
      F["userscript/main.ts"]
      G["userscript/vite.config.ts"]
      H["userscript/metadata.ts"]
      I["userscript/platform.ts"]
      J["userscript/context.ts"]
    end
    A --> F
    B --> G
    C --> G
    D --> H
    E --> I
    J --> F
```
Sources:
- `userscript/main.ts:1-159` [userscript/main.ts]()
- `userscript/vite.config.ts:1-157` [userscript/vite.config.ts]()
- `userscript/metadata.ts:1-40` [userscript/metadata.ts]()
- `userscript/platform.ts:1-132` [userscript/platform.ts]()
- `userscript/context.ts:1-27` [userscript/context.ts]()

---

## Vite Configuration and Bundling

The build process for the userscript is governed by `userscript/vite.config.ts`. Unlike the browser extension targets managed by WXT, the userscript is built as a single-file IIFE bundle.

### Key Build Mechanics
1. **Metadata Injection**: Prepended via `createUserscriptMetadata()` in `userscript/metadata.ts` [userscript/metadata.ts:15-39]().
2. **Execution Guard**: Wraps the bundled code inside `if (!globalThis.__fluentReadUserscriptBootstrapped)` to prevent duplicate injections on pages with complex frame structures or multiple runner executions [userscript/vite.config.ts:28-34]().
3. **Compatibility Prelude**: Polyfills missing standard APIs (such as `Object.fromEntries`, `Promise.allSettled`, and `Array.prototype.flatMap`) for older mobile browsers and script managers like Via [userscript/vite.config.ts:38-100]().
4. **Browser Global Shims**: Uses AST parsing (`findFreeBrowserGlobals`) via the TypeScript compiler API to detect unbonded references to `browser` or `chrome` and automatically injects compatibility shims [userscript/vite.config.ts:108-149]().

```mermaid
graph TD
    subgraph "BuildPipeline"
      K["package.json & public/icon/128.png"] --> L["userscript/metadata.ts"]
      L --> M["userscript/vite.config.ts"]
      M --> N["ASTParsing_findFreeBrowserGlobals"]
      N --> O["CompatPreludeAndExecutionGuard"]
      O --> P[".output/userscript/fluent-read.user.js"]
    end
```
Sources:
- `userscript/vite.config.ts:1-157` [userscript/vite.config.ts]()
- `userscript/metadata.ts:1-40` [userscript/metadata.ts]()

---

## Metadata Block and Permissions

The userscript metadata block defines permissions, grants, and matching patterns required to operate inside arbitrary web pages without extension APIs.

### Key Directives
- `@run-at document-start`: Injected early to intercept DOM nodes and apply site rules or auto-translation before full rendering [userscript/metadata.ts:30]().
- `@noframes`: Prevents execution inside nested `<iframe>` elements to conserve memory and avoid cross-frame message collisions [userscript/metadata.ts:32]().
- `@connect *`: Required for cross-origin machine translation and AI provider requests via `GM_xmlhttpRequest` [userscript/metadata.ts:33]().
- `@grant`: Explicitly requests Greasemonkey storage (`GM_getValue`, `GM_setValue`, etc.), network (`GM_xmlhttpRequest`), and menu commands (`GM_registerMenuCommand`, `GM_addStyle`) [userscript/metadata.ts:5-13]().

Sources:
- `userscript/metadata.ts:1-40` [userscript/metadata.ts]()
- `tests/userscriptMetadata.test.ts:1-18` [tests/userscriptMetadata.test.ts]()

---

## GM Storage Adapter and Context Shim

### GM Storage Adapter (`userscript/storage.ts`)
In extension mode, configuration and state are persisted using browser extension storage or IndexedDB. In userscript mode, persistence is delegated to Greasemonkey storage APIs.

- **`getStoredValue<T>` / `setStoredValue<T>`**: Asynchronous wrappers returning Promises around synchronous GM storage calls [userscript/storage.ts:1-167]().
- **`configStorage`**: Implements deferred hydration via preparation flags to ensure migrations and initial counters settle before configuration stores read persisted values [userscript/storage.ts:1-167]().
- **Change Observation**: Registers listeners to poll and dispatch diffs when values change across tabs [userscript/storage.ts:1-167]().

### Content Context Shim (`userscript/context.ts`)
The WXT extension runtime relies on extension lifecycle events to invalidate content scripts when an extension updates or uninstalls. The userscript simulates this using `UserscriptContentContext`:

```typescript
export interface UserscriptContentContext {
    readonly isInvalid: boolean;
    onInvalidated(callback: () => void): void;
    invalidate(): void;
}
```

This shim tracks cleanup callbacks and triggers resource disposal when a page unloads or the script context is torn down [userscript/context.ts:1-26]().

Sources:
- `userscript/storage.ts:1-168` [userscript/storage.ts]()
- `userscript/context.ts:1-27` [userscript/context.ts]()

---

## Platform Message Handling and Bootstrap Runtime

Because the shared content code expects messaging capabilities similar to a browser extension background script, `userscript/platform.ts` maps extension background messages to in-page userscript services.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      Q["PlatformMessageHandling"]
      R["BootstrapRuntime"]
    end
    subgraph "CodeEntitySpace"
      S["userscript/platform.ts::createPlatformMessageHandler()"]
      T["userscript/main.ts::bootstrap()"]
      U["userscript/main.ts::toggleTranslationListener()"]
    end
    Q --> S
    R --> T
    R --> U
```

### Core Message Types Handled in `createPlatformMessageHandler`
- `openOptionsPage`: Triggers settings panel opening [userscript/platform.ts:37-40]().
- `persistConfig`: Saves configuration changes via `saveConfig()` [userscript/platform.ts:44-48]().
- `configCountIncrement`: Increments usage counters safely via `incrementUserscriptConfigCount()` without risking overwrite race conditions across tabs [userscript/platform.ts:49-60]().
- `configHistoryAction`: Applies undo/redo history actions [userscript/platform.ts:62-69]().
- `testTranslationServiceConnection`: Tests translation service connectivity [userscript/platform.ts:71-79]().
- Unsupported extension capabilities (such as screenshot OCR, area translation, or offscreen document translation) return explicit failure payloads [userscript/platform.ts:114-121]().

Sources:
- `userscript/platform.ts:1-132` [userscript/platform.ts]()
- `userscript/main.ts:1-159` [userscript/main.ts]()
- `tests/userscriptPlatform.test.ts:1-114` [tests/userscriptPlatform.test.ts]()

---

## Settings Panel and UI Integration (`SettingsPanel.vue`)

The options and settings center in the extension is rendered as a standalone HTML page. In the userscript variant, settings are managed through `userscript/SettingsPanel.vue`, an in-page modal component injected directly into the host document.

- **Supported Settings**: Core language pairs, translation display modes, service provider selection (OpenAI, DeepL, Google, Microsoft, etc.), API keys, custom endpoints, and hotkey configurations.
- **Unsupported Features Notice**: Displays a persistent banner informing users that features dependent on extension privileges (such as screenshot OCR, area translation, the Chrome Built-in Translator API, and extension right-click menus) are unavailable in the userscript build.

Sources:
- `userscript/main.ts:64-69` [userscript/main.ts]()
- `userscript/platform.ts:37-40` [userscript/platform.ts]()

---

## Build Verification and Smoke/Privacy Tests

The build variant includes automated checks to verify artifact integrity, security boundaries, and runtime correctness.

### Build Verification (`scripts/verify-userscript-build.mjs`)
Runs structural and runtime assertions against the compiled `.output/userscript/fluent-read.user.js` file:
- Verifies that the metadata header appears exactly once at the top of the file [scripts/verify-userscript-build.mjs:21-30]().
- Confirms the absence of runtime dynamic imports (`import()`) or uncompiled external dependencies [scripts/verify-userscript-build.mjs:27-28]().
- Asserts that extension-only features (area translation, image translation, video subtitles, offscreen Chrome translator) are successfully stubbed out or tree-shaken [scripts/verify-userscript-build.mjs:36-40]().
- Tests polyfill correctness inside an isolated `node:vm` context [scripts/verify-userscript-build.mjs:46-75]().

### Smoke and Integration Tests (`scripts/run-userscript-smoke-test.cjs`)
Runs Playwright-based browser automation against a local HTTP test fixture to verify full-page translation toggles, shadow DOM translation coverage, and hover triggers without breaking untouched adjacent nodes [scripts/run-userscript-smoke-test.cjs:75-162]().

Sources:
- `scripts/verify-userscript-build.mjs:1-78` [scripts/verify-userscript-build.mjs]()
- `scripts/run-userscript-smoke-test.cjs:1-162` [scripts/run-userscript-smoke-test.cjs]()
- `tests/userscriptPlatform.test.ts:1-114` [tests/userscriptPlatform.test.ts]()
- `tests/userscriptStorage.test.ts:1-100` [tests/userscriptStorage.test.ts]()

---

# Page: Translation Engine

# Translation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [src/core/translation/adapters/declarative.ts](src/core/translation/adapters/declarative.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/core/translation/types.ts](src/core/translation/types.ts)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)

</details>



The **Translation Engine** is the core subsystem responsible for the end-to-end lifecycle of a translation request. It manages the discovery of translatable content within the DOM via `src/core/translation` [src/core/translation/engine.ts:161-162](), coordinates session orchestration and request brokering, interfaces with machine translation and AI providers, and handles caching and error reporting.

### System Architecture

The pipeline follows a structured flow from the browser's DOM through the engine core, broker queues, and providers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        DOMDiscovery["DOMDiscovery"] --> TranslationCandidateCore["TranslationCandidateCore"]
    end

    subgraph "CodeEntitySpace"
        TranslationCandidateCore --> TranslationBroker["TranslationBroker"]
        TranslationBroker --> TranslationQueueSession["TranslationQueueSession"]
        TranslationQueueSession --> BackgroundService["BackgroundServiceWorker"]
    end

    subgraph "ProviderLayer"
        BackgroundService --> TranslationProviderRegistry["translationProviderRegistry"]
        TranslationProviderRegistry --> MRAIProviders["MT_AI_Providers"]
    end

    MRAIProviders --> TranslationCache["TranslationCache"]
    TranslationCache --> DomRendering["DOMRendering"]
    DomRendering --> DOMDiscovery
```
Sources: [src/core/translation/engine.ts:161-162](), [src/services/translation/queue.ts:38-39](), [src/providers/translation/registry.ts:57-62]()

---

## Core Pipeline Stages and Child Pages

This parent page provides a high-level overview of the translation engine. For granular implementation details, refer to the following child pages:

### 1. DOM Translation Core
Explores `src/core/translation` modules (`engine.ts`, `registry.ts`, `dom.ts`, `text.ts`, `layout.ts`, `serialization.ts`, `public.ts`), the adapter decision model, site adapters, and verification test harnesses.
For details, see [DOM Translation Core](#3.1).
Sources: [src/core/translation/engine.ts:161-195](), [src/core/translation/dom.ts:10-20]()

### 2. Full-Page and Hover Translation Runtime
Covers the `FullPageSession` lifecycle, visibility scheduling via `IntersectionObserver`, candidate discovery, renderer and bilingual replay, and live-text translation.
For details, see [Full-Page and Hover Translation Runtime](#3.2).
Sources: [src/features/full-page-translation/content/runtime.ts:146-152]()

### 3. Translation Transport, Broker and Queuing
Examines the translation broker, request scheduler, request snapshots, provider capabilities, prompt templates, and error taxonomy.
For details, see [Translation Transport, Broker and Queuing](#3.3).
Sources: [src/services/translation/queue.ts:38-39]()

### 4. Translation Cache
Details the Dexie/IndexedDB translation cache, cache keys, TTL/size limits, memory tiers, and cache policy bindings.
For details, see [Translation Cache](#3.4).
Sources: [src/features/full-page-translation/content/translationRequest.ts:87-89]()

### 5. Page Notices and Error Reporting
Explains how translation failures are surfaced to users through `services/translation/errors.ts`, page notices, and indicator states.
For details, see [Page Notices and Error Reporting](#3.5).
Sources: [tests/fullPageVisibilityScheduling.test.ts:93-96]()

### 6. Glossaries and Language Detection
Covers glossary models, matching, term transfer, Chinese variant conversion, and language detection utilities under `src/core/glossary` and `src/core/language`.
For details, see [Glossaries and Language Detection](#3.6).
Sources: [tests/glossary.test.ts:98-102]()

---

## Engine Entity Mapping

This table bridges high-level system concepts and code entities across the translation engine architecture.

| System Concept | Code Entity / Function | File Path |
| :--- | :--- | :--- |
| **DOM Discovery Core** | `TranslationCandidateCore` | [src/core/translation/engine.ts:161-162]() |
| **Site Adapter** | `TranslationSiteAdapter` | [src/core/translation/types.ts:33-46]() |
| **Declarative Adapter Creation** | `createDeclarativeAdapter` | [src/core/translation/adapters/declarative.ts:119-121]() |
| **Full-Page Session** | `FullPageSession` | [src/features/full-page-translation/content/runtime.ts:146-152]() |
| **Translation Queue Session** | `createTranslationQueueSession` | [src/services/translation/queue.ts:38-39]() |
| **Translation State Management** | `TranslationState` | [src/features/full-page-translation/content/state.ts:57-82]() |
| **Error Display** | `insertFailedTip` | [src/features/full-page-translation/ui/translationIndicators.ts:10-15]() |

Sources: [src/core/translation/engine.ts:161-162](), [src/core/translation/types.ts:33-46](), [src/core/translation/adapters/declarative.ts:119-121](), [src/features/full-page-translation/content/runtime.ts:146-152](), [src/services/translation/queue.ts:38-39](), [src/features/full-page-translation/content/state.ts:57-82](), [src/features/full-page-translation/ui/translationIndicators.ts:10-15]()

## Execution Sequence

The following diagram outlines the control flow from DOM node resolution through queuing and rendering.

```mermaid
sequenceDiagram
    participant BrowserDOM as "BrowserDOM"
    participant TranslationCandidateCore as "TranslationCandidateCore"
    participant FullPageSession as "FullPageSession"
    participant TranslationQueueSession as "TranslationQueueSession"
    participant Renderer as "Renderer"

    BrowserDOM->>TranslationCandidateCore: "resolveTranslationCandidate(element)"
    TranslationCandidateCore-->>FullPageSession: "TranslationCandidate"
    FullPageSession->>FullPageSession: "startFullPageTranslationProgress()"
    FullPageSession->>TranslationQueueSession: "createTranslationQueueSession()"
    TranslationQueueSession->>TranslationQueueSession: "translateTextBatch(origins)"
    TranslationQueueSession-->>FullPageSession: "translated texts"
    FullPageSession->>FullPageSession: "markTranslationComplete()"
    FullPageSession->>Renderer: "appendBilingualTranslation()"
    Renderer-->>BrowserDOM: "Rendered Translation"
```
Sources: [src/core/translation/engine.ts:161-162](), [src/features/full-page-translation/content/runtime.ts:41-44](), [src/services/translation/queue.ts:38-39](), [src/features/full-page-translation/content/renderer.ts:46-48]()

---

# Page: DOM Translation Core

# DOM Translation Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/site-adaptation.md](docs/config/site-adaptation.md)
- [docs/contributing/site-adaptation.md](docs/contributing/site-adaptation.md)
- [docs/guide/custom-site-rules.md](docs/guide/custom-site-rules.md)
- [docs/reports/site-adaptation-2026-09-05.md](docs/reports/site-adaptation-2026-09-05.md)
- [docs/testing.md](docs/testing.md)
- [scripts/run-site-adaptation-test.cjs](scripts/run-site-adaptation-test.cjs)
- [scripts/run-site-translation-matrix.cjs](scripts/run-site-translation-matrix.cjs)
- [scripts/run-site-translation-test.cjs](scripts/run-site-translation-test.cjs)
- [scripts/site-translation/fixture-translation-parts.cjs](scripts/site-translation/fixture-translation-parts.cjs)
- [scripts/site-translation/site-adaptation-established-fixtures.json](scripts/site-translation/site-adaptation-established-fixtures.json)
- [scripts/testing/run-codeforces-translation-test.cjs](scripts/testing/run-codeforces-translation-test.cjs)
- [src/app/content/features.ts](src/app/content/features.ts)
- [src/core/site-adaptation/catalog/established.json](src/core/site-adaptation/catalog/established.json)
- [src/core/site-adaptation/literalLabel.ts](src/core/site-adaptation/literalLabel.ts)
- [src/core/translation/README.md](src/core/translation/README.md)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/public.ts](src/core/translation/public.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/features/full-page-translation/content/renderer.ts](src/features/full-page-translation/content/renderer.ts)
- [src/features/settings/ui/SiteAdaptationSettings.vue](src/features/settings/ui/SiteAdaptationSettings.vue)
- [tests/browser-translation-cases.json](tests/browser-translation-cases.json)
- [tests/siteAdaptationCore.test.ts](tests/siteAdaptationCore.test.ts)
- [tests/siteTranslationHarness.test.ts](tests/siteTranslationHarness.test.ts)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)
- [tests/translationTruncation.test.ts](tests/translationTruncation.test.ts)

</details>



The `translation-core` package provides a platform-agnostic DOM analysis and candidate discovery pipeline (`src/core/translation`). It is responsible for identifying translatable content, applying site-specific rules, executing layout and readability analysis, and serializing DOM structures into clean text payloads with sentinel markers for translation providers.

Sources: [src/core/translation/public.ts:1-18](), [src/core/translation/README.md:9-27]()

---

## Pipeline Architecture & Code Entity Space Mapping

The core logic is anchored by `TranslationCandidateCore` [src/core/translation/engine.ts:165-189](), which orchestrates the discovery of `TranslationCandidate` objects. It operates independently of the browser extension's runtime, allowing execution in pure Node.js environments or browser content scripts.

### Natural Language Space to Code Entity Space

The following table and diagram bridge high-level translation concepts to their concrete code entities in the codebase.

| Natural Language Concept | Code Entity | Role & Implementation File |
|:---|:---|:---|
| **The Engine** | `TranslationCandidateCore` | Central orchestrator managing adapters, discovery, and hover resolution [src/core/translation/engine.ts:165-189](). |
| **Translatable Unit** | `TranslationCandidate` | A specific DOM element (`HTMLElement`) or range of text nodes identified as a single translation block [src/core/translation/types.ts:41-51](). |
| **Site Rulebook** | `TranslationSiteAdapter` | Declarative rules or custom logic handling site-specific quirks [src/core/translation/registry.ts:1-15](), [src/core/translation/types.ts:30-39](). |
| **Safety Boundary** | `evaluateHardGuard` / `HardGuardResult` | Hardcoded rules to prevent translating sensitive areas (inputs, scripts, extension UI) [src/core/translation/dom.ts:10-44](). |
| **Text Fragment** | `TranslationTextSlot` | Smallest unit of translatable text mapped back to a specific `Text` node with prefix/suffix preservation [src/core/translation/serialization.ts:20-25](). |

Sources: [src/core/translation/engine.ts:165-189](), [src/core/translation/types.ts:30-51](), [src/core/translation/serialization.ts:20-25](), [src/core/translation/dom.ts:10-44]()

### Data Flow Diagram

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        direction TB
        RawDOM[""Raw DOM Element""] --> SafetyCheck[""Safety Guard & Hard Guards""]
        SafetyCheck --> AdapterEval[""Site Adapter Decision Engine""]
        AdapterEval --> CandidateResolved[""Resolved Translation Candidate""]
    end

    subgraph "CodeEntitySpace"
        direction TB
        RawDOM --> B[""evaluateHardGuard(src/core/translation/dom.ts)""]
        B -- "Pass" --> D[""adapterDecision(src/core/translation/engine.ts)""]
        D -- "force-target / pass" --> E[""classifyGenericCandidate(src/core/translation/layout.ts)""]
        E --> F[""TranslationCandidate (src/core/translation/types.ts)""]
        F --> G[""createTranslationSourceSnapshot(src/core/translation/serialization.ts)""]
        G --> H[""serializeTranslationSlots(src/core/translation/serialization.ts)""]
    end
```

Sources: [src/core/translation/engine.ts:11-50](), [src/core/translation/types.ts:41-51](), [src/core/translation/serialization.ts:26-86](), [src/core/translation/dom.ts:10-44]()

---

## DOM Safety, Guards, and Text Protection

To protect page functionality and prevent translating sensitive data, the core enforces strict hard guards and text protection filters before a node can become a candidate.

### Hard Guards (`evaluateHardGuard`)
The engine evaluates element hard guards to exclude non-translatable regions:
- **Extension UI & Own Elements:** Excludes FluentRead's own injected elements using `isExtensionElementSelf` [src/core/translation/dom.ts:75-77]() and `isExtensionElement` [src/core/translation/dom.ts:71-73]().
- **Interactive & Control Elements:** Standard form controls, editable regions, and buttons are handled via `isTranslationControlElement` [src/core/translation/layout.ts:157-162]().
- **Depth Limits:** Enforces `maxComposedAncestorDepth` to prevent stack overflows on malicious or deeply nested DOM trees [src/core/translation/dom.ts:50]().

Sources: [src/core/translation/dom.ts:50-77](), [src/core/translation/layout.ts:157-162](), [src/core/translation/engine.ts:11-25]()

---

## Site Adapters and Decision Model

Site adapters allow FluentRead to understand specialized DOM structures (such as GitHub markdown bodies or X feeds) that generic block/inline layout logic might misclassify.

### Adapter Decision Types
Adapters implement `TranslationSiteAdapter` and return an `AdapterDecision`:
- `pass`: No specific rule; defer to generic discovery logic.
- `skip-self`: Do not translate this element itself, but continue traversing its children.
- `prune-subtree`: Stop all discovery at this node and its descendants (`adapter-pruned`).
- `force-target`: Explicitly mark this element as a `TranslationCandidate` with custom atomic or kind settings.

### Code Entity Space to Adapter Registry

```mermaid
graph TD
    subgraph "AdapterResolutionSpace"
        direction TB
        Registry[""defaultTranslationAdapters(src/core/translation/registry.ts)""] --> Matcher[""adapter.matches(url)""]
        Matcher --> SortedAdapters[""SortedByPriority(src/core/translation/engine.ts)""]
        SortedAdapters --> Decider[""adapter.decide(element, context)""]
    end

    subgraph "SpecificAdapters"
        Decider --> GitHub[""githubAdapter(src/core/translation/adapters/github.ts)""]
        Decider --> X[""xAdapter(src/core/translation/adapters/x.ts)""]
        Decider --> Reddit[""redditAdapter(src/core/translation/adapters/reddit.ts)""]
        Decider --> Bilibili[""bilibiliAdapter(src/core/translation/adapters/bilibili.ts)""]
        Decider --> Declarative[""createDeclarativeAdapter(src/core/translation/adapters/declarative.ts)""]
    end
```

Sources: [src/core/translation/registry.ts:1-15](), [src/core/translation/engine.ts:165-189]()

---

## Layout and Readability Analysis

The layout module (`src/core/translation/layout.ts`) determines semantic blocks, inline relationships, and re-mounting boundaries to select optimal translation granularities without breaking page layouts.

- **Semantic Headings:** `isSemanticHeadingElement` identifies explicit heading tags (`h1`-`h6`) [src/core/translation/layout.ts:65-67]().
- **Block Boundaries:** `isBlockBoundary` evaluates computed styles and element tags to separate block elements from inline runs [src/core/translation/layout.ts:78-93]().
- **Structural Containers:** `isStructuralContainer` identifies structural elements such as `nav`, `footer`, `header`, and non-embedded `aside` elements [src/core/translation/layout.ts:131-142]().

Sources: [src/core/translation/layout.ts:65-142]()

---

## Text Extraction, Serialization, and Snapshots

Once candidates are discovered, the core extracts text and prepares batched requests using sentinel wrappers.

### The Sentinel Pattern & Serialization
1. **Extraction:** `extractTranslationText` and `collectSlots` pull raw strings from text nodes [src/core/translation/serialization.ts:151-168]().
2. **Serialization:** `serializeTranslationSlots` wraps each slot with deterministic sentinels (`___FLUENTREAD_${nonce}_${index}_BEGIN___`) to combine multiple text nodes into a single provider request payload [src/core/translation/serialization.ts:69-87]().
3. **Parsing:** `parseTranslationSlots` strictly validates and decomposes the translated response back into individual node texts [src/core/translation/serialization.ts:89-125]().

### Source Snapshots
`createTranslationSourceSnapshot` creates a cloned view of the candidate DOM. This allows the engine to work on a stable DOM structure even if the live page mutates concurrently, and accurately map translated strings back to live `Text` nodes via `applyTranslationsToSnapshot`.

Sources: [src/core/translation/serialization.ts:27-125](), [src/core/translation/serialization.ts:151-180]()

---

## Verification Contract and Harness Tests

The translation core is verified against real-world web pages through automated test suites and site harnesses.

- **Test Cases Catalog:** `tests/browser-translation-cases.json` defines required selector coverage, forbidden elements (like search dialogs, code blocks, or metadata), and interaction scenarios for complex sites like GitHub, Hacker News, and documentation portals [tests/browser-translation-cases.json:1-171]().
- **Harness Verification:** `tests/siteTranslationHarness.test.ts` runs coverage checks and restoration assertions to guarantee that all headings, prose, and lists are 100% covered without corrupting protected UI components [tests/siteTranslationHarness.test.ts:1-63]().
- **Unit Tests:** `tests/translationCore.test.ts` covers generic candidate parsing, icon font filtering, and edge cases such as named form control shadowing [tests/translationCore.test.ts:72-85]().

Sources: [tests/browser-translation-cases.json:1-171](), [tests/siteTranslationHarness.test.ts:1-63](), [tests/translationCore.test.ts:72-85]()

---

# Page: Full-Page and Hover Translation Runtime

# Full-Page and Hover Translation Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-full-page-translation-test.cjs](scripts/run-full-page-translation-test.cjs)
- [src/app/content/page.css](src/app/content/page.css)
- [src/features/floating-ball/ui/FloatingBall.vue](src/features/floating-ball/ui/FloatingBall.vue)
- [src/features/full-page-translation/content/liveTextTranslation.ts](src/features/full-page-translation/content/liveTextTranslation.ts)
- [src/features/full-page-translation/content/orphanArtifacts.ts](src/features/full-page-translation/content/orphanArtifacts.ts)
- [src/features/full-page-translation/content/runtime.ts](src/features/full-page-translation/content/runtime.ts)
- [src/features/full-page-translation/content/state.ts](src/features/full-page-translation/content/state.ts)
- [src/features/full-page-translation/content/translationStability.ts](src/features/full-page-translation/content/translationStability.ts)
- [src/features/full-page-translation/content/viewportStability.ts](src/features/full-page-translation/content/viewportStability.ts)
- [src/features/full-page-translation/progress.ts](src/features/full-page-translation/progress.ts)
- [src/features/full-page-translation/ui/TranslationProgressPanel.vue](src/features/full-page-translation/ui/TranslationProgressPanel.vue)
- [src/features/hover-translation/content/index.ts](src/features/hover-translation/content/index.ts)
- [tests/bilingualRemount.test.ts](tests/bilingualRemount.test.ts)
- [tests/floatingUiPresentation.test.ts](tests/floatingUiPresentation.test.ts)
- [tests/fullPageTranslationProgress.test.ts](tests/fullPageTranslationProgress.test.ts)
- [tests/fullPageVisibilityScheduling.test.ts](tests/fullPageVisibilityScheduling.test.ts)
- [tests/hoverTranslationContentFeature.test.ts](tests/hoverTranslationContentFeature.test.ts)
- [tests/liveTextTranslation.test.ts](tests/liveTextTranslation.test.ts)
- [tests/translationStability.test.ts](tests/translationStability.test.ts)
- [tests/translationState.test.ts](tests/translationState.test.ts)
- [tests/viewportStability.test.ts](tests/viewportStability.test.ts)

</details>



This page describes the implementation of FluentRead's core translation orchestration logic. It covers the lifecycle of full-page translation sessions, the coordination between DOM observers, and the strategy for rendering bilingual content while maintaining a restorable state.

## Overview

The translation orchestration is primarily handled in the translation core and its interaction with the content script. It manages two main modes of interaction:
1.  **Full-Page Translation**: A reactive session that observes the entire document, discovers translatable candidates, and translates them as they enter the viewport.
2.  **Hover Translation**: A targeted translation triggered by user interaction (e.g., holding a hotkey while hovering) [src/features/hover-translation/content/index.ts:8-11]().

## FullPageSession Lifecycle

A translation session encapsulates all observers and state required to maintain a translated page as the user scrolls or the page content changes. The core logic resides in `src/features/full-page-translation/content/runtime.ts` [src/features/full-page-translation/content/runtime.ts:1-6]().

### Initialization and Discovery
When full-page translation is triggered, the system:
1.  **Discovery**: Uses `resolveTranslationCandidate` and `selectPreferredTranslationCandidate` from `src/core/translation/public.ts` to walk the DOM and identify `TranslationCandidate` objects [src/features/full-page-translation/content/runtime.ts:22-25](). The `textSlots` function in the test mocks this discovery process [tests/fullPageVisibilityScheduling.test.ts:150-158]().
2.  **Visibility Scheduling**: Instead of translating the whole page at once, candidates are typically processed based on viewport visibility. The `IntersectionObserver` triggers the actual translation only when a candidate's anchor element becomes visible [src/features/full-page-translation/content/runtime.ts:152-152]().
3.  **Progress Tracking**: The session reports progress including running, queued, and offscreen tasks to provide user feedback via `startFullPageTranslationProgress`, `updateFullPageTranslationProgress`, and `finishFullPageTranslationProgress` [src/features/full-page-translation/content/runtime.ts:41-44]().

### Data Flow: Discovery to Rendering

```mermaid
graph TD
    subgraph "Natural Language Space (DOM)"
        A["DOM Elements"] -- "MutationObserver" --> B["Dirty Roots"]
        A -- "IntersectionObserver" --> C["Visible Anchors"]
    end

    subgraph "Code Entity Space (Translation Core)"
        B -- "resolveTranslationCandidate()" --> D["TranslationCandidate"]
        C -- "scheduleTranslation()" --> E["translateTarget()"]
        D --> E
        E -- "translateTextSlots() / translateLiveText()" --> F["Provider Request (translateTextBatch)"]
        F -- "appendBilingualTranslation() / appendSingleTranslationSlots()" --> G["Translation Artifacts"]
    end

    subgraph "State Management (src/features/full-page-translation/content/state.ts)"
        G -- "markTranslationComplete()" --> H["TranslationState (WeakMap)"]
    end
```
Sources: [src/features/full-page-translation/content/runtime.ts:22-25](), [src/features/full-page-translation/content/runtime.ts:41-44](), [src/features/full-page-translation/content/runtime.ts:46-48](), [src/features/full-page-translation/content/runtime.ts:70-71](), [tests/fullPageVisibilityScheduling.test.ts:150-158]()

## Coordination of Observers

FluentRead uses a dual-observer strategy to handle modern dynamic web applications.

### IntersectionObserver (Performance)
To avoid hitting API rate limits and wasting tokens, the extension prioritizes translating what the user sees.
*   **Viewport Mode**: When `fullPageTranslationMode` is set to `viewport` in the configuration, only visible elements are sent to the translation engine [tests/fullPageVisibilityScheduling.test.ts:39]().
*   **Batching**: Multiple elements becoming visible are processed in batches to optimize network overhead [src/services/translation/queue:35-39]().

### MutationObserver (Reactivity)
The `MutationObserver` watches for added nodes or character data changes.
*   **Dirty Roots**: Modified subtrees are re-scanned to ensure new content is translated. The `mutationTouchesCurrentTranslationArtifact` function helps determine if a mutation affects an active translation [src/features/full-page-translation/content/translationStability.ts:108-110]().
*   **Ignored Mutations**: Mutations caused by the extension itself (e.g., injecting translation spans) are ignored to prevent infinite loops. `isOwnStateArtifactMutation` and `isTranslationLayoutOverrideMutation` are used for this purpose [src/features/full-page-translation/content/translationStability.ts:112-114](), [src/features/full-page-translation/content/state.ts:80]().

Sources: [tests/fullPageVisibilityScheduling.test.ts:39](), [src/services/translation/queue:35-39](), [src/features/full-page-translation/content/translationStability.ts:108-110](), [src/features/full-page-translation/content/translationStability.ts:112-114](), [src/features/full-page-translation/content/state.ts:80]()

## TranslationCandidate Materialization

A `TranslationCandidate` represents a translatable unit. It can be a single block element or a collection of inline text nodes.

*   **Snapshotting**: The process of converting DOM nodes into a `TranslationSourceSnapshot` using `createTranslationSourceSnapshot`. This contains the exact source text and nodes to be translated [src/features/full-page-translation/content/runtime.ts:17]().
*   **Hard Guards**: Before translation, elements are checked against protected selectors (e.g., `<code>`, `<script>`, `[translate='no']`) to prevent translating technical or sensitive content. This is handled by `isProtectedDescendantElement` and `isTranslationTextElementProtected` [src/features/full-page-translation/content/state.ts:13-14](). The `protectedSelector` in the test mock illustrates these [tests/fullPageVisibilityScheduling.test.ts:142-148]().

Sources: [src/features/full-page-translation/content/runtime.ts:17](), [src/features/full-page-translation/content/state.ts:13-14](), [tests/fullPageVisibilityScheduling.test.ts:142-148]()

## Rendering and Styles

FluentRead supports two rendering modes: **Bilingual** and **Single**.

### Bilingual Rendering
*   **Implementation**: The original text is kept, and a new element with the class `fluent-read-bilingual-content` is appended using `appendBilingualTranslation` [src/features/full-page-translation/content/renderer.ts:116-125]().
*   **Layout Overrides**: For elements with CSS `-webkit-line-clamp`, the extension applies style overrides (setting clamp to `unset`) to ensure the translation isn't hidden by the original element's truncation logic. This is managed by `ensureTranslationTruncationLayout` [src/features/full-page-translation/content/layout.ts:1-1](), [src/features/full-page-translation/content/state.ts:127-128](). The `translationTruncationStyleOverrides` constant defines these overrides [src/core/translation/public.ts:16-16]().

### Single Rendering
*   **Replacement**: In single mode, the original content is replaced using `appendSingleTranslationSlots` [src/features/full-page-translation/content/renderer.ts:98-115](). The system stores the original state to allow for restoration [src/features/full-page-translation/content/state.ts:104-105]().

### Live-Text Translation
For elements that are frequently updated or have dynamic content, `translateLiveText` is used. This function attempts to translate text nodes in place, minimizing DOM manipulation [src/features/full-page-translation/content/liveTextTranslation.ts:1-1](). The `reboundLiveTextResult` function helps re-apply live text translations after DOM changes [src/features/full-page-translation/content/translationStability.ts:120-120]().

Sources: [src/features/full-page-translation/content/renderer.ts:116-125](), [src/features/full-page-translation/content/layout.ts:1-1](), [src/features/full-page-translation/content/state.ts:127-128](), [src/core/translation/public.ts:16-16](), [src/features/full-page-translation/content/renderer.ts:98-115](), [src/features/full-page-translation/content/state.ts:104-105](), [src/features/full-page-translation/content/liveTextTranslation.ts:1-1](), [src/features/full-page-translation/content/translationStability.ts:120-120]()

## Translation Stability and Orphan Artifacts

Maintaining translation stability is crucial for dynamic pages.
*   **Source Stability**: `hasCurrentTranslationSource` checks if the original source text and structure of a translated element remain unchanged [src/features/full-page-translation/content/translationStability.ts:98-98]().
*   **Artifact Stability**: `isTranslationArtifactCurrent` verifies that the injected translation artifacts (e.g., `fluent-read-bilingual-content` wrappers) are still present and haven't been tampered with by the host page [src/features/full-page-translation/content/translationStability.ts:106-106]().
*   **Orphan Artifacts**: When the host page removes or modifies translated elements, `normalizeOrphanedTranslationArtifacts` and `normalizeOrphanedSingleSlots` are used to clean up any remaining FluentRead-owned DOM elements that no longer have a corresponding translation state [src/features/full-page-translation/content/orphanArtifacts.ts:1-1]().

Sources: [src/features/full-page-translation/content/translationStability.ts:98-98](), [src/features/full-page-translation/content/translationStability.ts:106-106](), [src/features/full-page-translation/content/orphanArtifacts.ts:1-1]()

## Viewport Stability

To prevent jarring jumps during translation, `src/features/full-page-translation/content/viewportStability.ts` provides mechanisms to maintain the user's scroll position.
*   `createFullPageScrollController` and `withFullPageViewportAnchor` are used to anchor the viewport to a specific element before and after DOM manipulations [src/features/full-page-translation/content/viewportStability.ts:1-1]().

Sources: [src/features/full-page-translation/content/viewportStability.ts:1-1]()

## Progress Panel and Indicators

User feedback during translation is provided through a progress panel and visual indicators.
*   `insertLoadingSpinner` adds a spinner to elements being translated [src/features/full-page-translation/ui/translationIndicators.ts:1-1]().
*   `insertFailedTip` displays an error message and a retry button if a translation fails [src/features/full-page-translation/ui/translationIndicators.ts:1-1]().
*   The overall progress is managed by `startFullPageTranslationProgress`, `updateFullPageTranslationProgress`, and `finishFullPageTranslationProgress` [src/features/full-page-translation/progress:1-1]().

Sources: [src/features/full-page-translation/ui/translationIndicators.ts:1-1](), [src/features/full-page-translation/progress:1-1]()

## Hover Translation Feature

The hover translation feature allows users to translate text by holding a hotkey and hovering over content.
*   **Hotkey Detection**: `mountHoverTranslationContentFeature` in `src/features/hover-translation/content/index.ts` listens for keyboard events (`keydown`, `keyup`) and mouse movements (`mousemove`) [src/features/hover-translation/content/index.ts:138-141]().
*   **Hotkey Normalization**: `normalizeHoverHotkeyParts` converts user-defined hotkey strings into a consistent format [src/features/hover-translation/content/index.ts:79-90]().
*   **Triggering Translation**: When the configured hotkey is pressed and the mouse moves, `handleTranslation` is called with the mouse coordinates [src/features/hover-translation/content/index.ts:41-42]().
*   **Cancellation**: `cancelPendingHoverTranslation` is used to abort any pending hover translation requests, for example, when the hotkey is released [src/features/hover-translation/content/index.ts:43-43]().
*   **Site Rules**: The `isSiteDisabled` dependency allows the feature to be disabled on specific websites [src/features/hover-translation/content/index.ts:36-36]().

```mermaid
graph TD
    subgraph "User Interaction"
        A[KeyboardEvent: Keydown] --> B{Is Hotkey Pressed?}
        C[MouseEvent: Mousemove] --> D{Is Hotkey Active?}
        E[KeyboardEvent: Keyup] --> F{Hotkey Released}
    end

    subgraph "Hover Translation Runtime (src/features/hover-translation/content/index.ts)"
        B -- Yes --> G[Set hotkeyPressed = true]
        D -- Yes --> H[Call handleTranslation(x, y, {continuous: true})]
        F --> I[Call handleTranslation(0, 0) if no mousemove]
        F --> J[Call cancelPendingHoverTranslation()]
        G --> K[Track pressed keys (mouseHotkeysPressed)]
        K --> B
        K --> D
    end

    subgraph "Full-Page Translation Runtime (src/features/full-page-translation/content/runtime.ts)"
        H --> L[resolveTranslationCandidateAtPoint()]
        I --> L
        L --> M[translateTarget()]
        M --> N[TranslationQueueSession]
    end
```
Sources: [src/features/hover-translation/content/index.ts:138-141](), [src/features/hover-translation/content/index.ts:79-90](), [src/features/hover-translation/content/index.ts:41-42](), [src/features/hover-translation/content/index.ts:43-43](), [src/features/hover-translation/content/index.ts:36-36](), [src/features/full-page-translation/content/runtime.ts:23-23](), [src/features/full-page-translation/content/runtime.ts:134-134]()

## Key Files and Functions
*   **`src/features/full-page-translation/content/runtime.ts`**: The main orchestration file for full-page translation sessions, managing lifecycle, observers, and rendering [src/features/full-page-translation/content/runtime.ts:1-6]().
*   **`src/features/full-page-translation/content/state.ts`**: Manages the recoverable state of each translated DOM node, including `beginTranslation`, `markTranslationComplete`, and `restoreTranslation` [src/features/full-page-translation/content/state.ts:1-6]().
*   **`src/features/full-page-translation/content/layout.ts`**: Handles complex CSS layout issues like `-webkit-line-clamp` during bilingual rendering, primarily through `ensureTranslationTruncationLayout` [src/features/full-page-translation/content/layout.ts:1-1]().
*   **`src/features/full-page-translation/progress.ts`**: Manages the global progress state for the translation session, providing user feedback [src/features/full-page-translation/progress:1-1]().
*   **`src/features/hover-translation/content/index.ts`**: Implements the hover translation gesture controller, handling hotkey detection and triggering targeted translations [src/features/hover-translation/content/index.ts:1-6]().
*   **`src/features/full-page-translation/content/translationStability.ts`**: Contains logic to determine if a translation is still valid and if DOM mutations affect existing translations [src/features/full-page-translation/content/translationStability.ts:1-1]().
*   **`src/features/full-page-translation/content/orphanArtifacts.ts`**: Provides functions to clean up translation artifacts left behind by host page DOM changes [src/features/full-page-translation/content/orphanArtifacts.ts:1-1]().
*   **`src/features/full-page-translation/content/viewportStability.ts`**: Manages scroll position stability during translation updates [src/features/full-page-translation/content/viewportStability.ts:1-1]().
*   **`src/features/full-page-translation/ui/translationIndicators.ts`**: Inserts visual indicators like loading spinners and error tips into the page [src/features/full-page-translation/ui/translationIndicators.ts:1-1]().
*   **`src/features/full-page-translation/content/renderer.ts`**: Responsible for safely inserting translated content into the DOM, creating bilingual and single translation nodes [src/features/full-page-translation/content/renderer.ts:1-6]().

Sources:
[src/features/full-page-translation/content/runtime.ts:1-6]()
[src/features/hover-translation/content/index.ts:8-11]()
[src/features/full-page-translation/content/runtime.ts:22-25]()
[tests/fullPageVisibilityScheduling.test.ts:150-158]()
[src/features/full-page-translation/content/runtime.ts:152-152]()
[src/features/full-page-translation/content/runtime.ts:41-44]()
[tests/fullPageVisibilityScheduling.test.ts:39]()
[src/services/translation/queue:35-39]()
[src/features/full-page-translation/content/translationStability.ts:108-110]()
[src/features/full-page-translation/content/translationStability.ts:112-114]()
[src/features/full-page-translation/content/state.ts:80]()
[src/features/full-page-translation/content/runtime.ts:17]()
[src/features/full-page-translation/content/state.ts:13-14]()
[tests/fullPageVisibilityScheduling.test.ts:142-148]()
[src/features/full-page-translation/content/renderer.ts:116-125]()
[src/features/full-page-translation/content/layout.ts:1-1]()
[src/features/full-page-translation/content/state.ts:127-128]()
[src/core/translation/public.ts:16-16]()
[src/features/full-page-translation/content/renderer.ts:98-115]()
[src/features/full-page-translation/content/state.ts:104-105]()
[src/features/full-page-translation/content/liveTextTranslation.ts:1-1]()
[src/features/full-page-translation/content/translationStability.ts:120-120]()
[src/features/full-page-translation/content/translationStability.ts:98-98]()
[src/features/full-page-translation/content/translationStability.ts:106-106]()
[src/features/full-page-translation/content/orphanArtifacts.ts:1-1]()
[src/features/full-page-translation/content/viewportStability.ts:1-1]()
[src/features/full-page-translation/ui/translationIndicators.ts:1-1]()
[src/features/full-page-translation/progress:1-1]()
[src/features/hover-translation/content/index.ts:138-141]()
[src/features/hover-translation/content/index.ts:79-90]()
[src/features/hover-translation/content/index.ts:41-42]()
[src/features/hover-translation/content/index.ts:43-43]()
[src/features/hover-translation/content/index.ts:36-36]()
[src/features/full-page-translation/content/runtime.ts:23-23]()
[src/features/full-page-translation/content/runtime.ts:134-134]()
[src/features/full-page-translation/content/state.ts:1-6]()
[src/features/full-page-translation/content/translationStability.ts:1-1]()
[src/features/full-page-translation/content/renderer.ts:1-6]()

---

# Page: Translation Transport, Broker and Queuing

# Translation Transport, Broker and Queuing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/translation/client.ts](src/app/translation/client.ts)
- [src/core/translation/prompts.ts](src/core/translation/prompts.ts)
- [src/features/full-page-translation/content/translationRequest.ts](src/features/full-page-translation/content/translationRequest.ts)
- [src/services/translation/broker.ts](src/services/translation/broker.ts)
- [src/services/translation/requestSnapshot.ts](src/services/translation/requestSnapshot.ts)
- [src/services/translation/types.ts](src/services/translation/types.ts)
- [tests/requestConfigSnapshot.test.ts](tests/requestConfigSnapshot.test.ts)
- [tests/translateApiPerformance.test.ts](tests/translateApiPerformance.test.ts)
- [tests/translationBroker.test.ts](tests/translationBroker.test.ts)
- [tests/translationPrompts.test.ts](tests/translationPrompts.test.ts)
- [userscript/SettingsPanel.vue](userscript/SettingsPanel.vue)

</details>



This page details the transport layer, background brokering, request scheduling, and concurrency management for translation requests in FluentRead. It covers how the client-side proxy coordinates with the background service worker `src/services/translation/broker.ts`, manages request density via prioritized queues and rate limiters `src/services/translation/requestScheduler.ts`, freezes state via immutable request snapshots `src/services/translation/requestSnapshot.ts`, and applies prompt-based safety guards and error taxonomies `src/core/translation/prompts.ts`.

---

## 1. Client Translation Proxy and Queue

The client entry point layer acts as a bridge between the DOM translation engines and the background extension service worker. 

### Core Client Interfaces
*   `translateText`: Handles individual text strings, performing initial checks and enqueuing requests through `enqueueTranslation` [src/app/translation/client.ts:28-33]().
*   `translateTextBatch`: Accepts an array of strings to optimize network round-trips and maintain DOM context layout structures [src/services/translation/types.ts:36-40]().
*   Count Persistence: Manages translation statistics incrementing by coalescing calls to `persistCountIncrement` with debounced intervals to prevent storage thrashing [src/app/translation/client.ts:72-86]().

### Diagram: Client-to-Broker Request Dispatch (Code Entity Space)
```mermaid
graph TD
    A["translateText() / translateTextBatch() \n [src/app/translation/client.ts:63-146]"] --> B["getMissingCredentialMessage() \n [src/core/config/validation.ts]"]
    B -->|"Valid"| C["enqueueTranslation() \n [src/services/translation/queue.ts:12-15]"]
    C -->|"Slot Lease Acquired"| D["browser.runtime.sendMessage() \n [src/app/translation/client.ts:75]"]
    D -->|"Payload + Runtime ID"| E["createTranslationBroker() \n [src/services/translation/broker.ts:131-140]"]
    
    style A fill:#ffffff,stroke:#000000,stroke-width:1px
    style C fill:#ffffff,stroke:#000000,stroke-width:1px
    style D fill:#ffffff,stroke:#000000,stroke-width:1px
    style E fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources:
* [src/app/translation/client.ts:28-86]()
* [src/services/translation/queue.ts:10-15]()
* [src/services/translation/broker.ts:131-140]()

---

## 2. Background Translation Broker and Request Scheduler

The background service worker hosts the central broker initialized by `createTranslationBroker` [src/services/translation/broker.ts:131-140]().

### Broker Responsibilities
*   **Request De-duplication:** Tracks active pending promises using maps for single translations `pendingTranslations` and batch requests `pendingBatches` to avoid redundant provider invocations [src/services/translation/broker.ts:132-133]().
*   **Scheduler Integration:** Uses `createTranslationRequestScheduler` to enforce concurrency ceilings (`maxConcurrentTranslations`) and rate thresholds (`translationRequestsPerSecond`, `translationRequestsPerMinute`) [src/services/translation/broker.ts:142-149]() [src/services/translation/requestScheduler.ts:1-50]().
*   **Timeout & Deadline Enforcement:** Wraps provider calls with abortion logic and handles `TranslationProviderDeadlineError` conditions [src/services/translation/broker.ts:91-96]() [src/services/translation/broker.ts:89]().
*   **Multi-Segment Recovery:** Handles AI multi-segment packing (`aiMultiSegment`), validating response slot counts and automatically falling back to individual segment requests if structural validation fails via `AIMultiSegmentResponseError` [src/services/translation/broker.ts:98-107]().

### Diagram: Background Broker Pipeline (Code Entity Space)
```mermaid
graph TD
    A["TranslationRuntimeRequestMessage \n [src/services/translation/types.ts:54]"] --> B["createTranslationBroker() \n [src/services/translation/broker.ts:131]"]
    B --> C["createTranslationRequestScheduler() \n [src/services/translation/broker.ts:142]"]
    C -->|"Lease Granted"| D["TranslationProviderRegistry \n [src/services/translation/types.ts:68]"]
    D -->|"Success / Error"| E["reportTranslationModelUsage() \n [src/services/translation/requestSnapshot.ts:121]"]
    B --> F["TranslationCachePort \n [src/services/translation/types.ts:110]"]

    style A fill:#ffffff,stroke:#000000,stroke-width:1px
    style B fill:#ffffff,stroke:#000000,stroke-width:1px
    style C fill:#ffffff,stroke:#000000,stroke-width:1px
    style D fill:#ffffff,stroke:#000000,stroke-width:1px
    style E fill:#ffffff,stroke:#000000,stroke-width:1px
    style F fill:#ffffff,stroke:#000000,stroke-width:1px
```
Sources:
* [src/services/translation/broker.ts:91-149]()
* [src/services/translation/requestScheduler.ts:1-50]()
* [src/services/translation/types.ts:54-110]()
* [src/services/translation/requestSnapshot.ts:121-133]()

---

## 3. Request Snapshots and Context Isolation

Because global configuration rules can shift asynchronously while requests are in flight, the transport layer employs an immutable snapshot mechanism.

### Key Implementation Symbols
*   `createTranslationProviderConfigSnapshot`: Deep-clones and freezes all provider-visible settings, API keys, endpoints, and glossary mappings into a read-only `TranslationProviderConfigSnapshot` object [src/services/translation/requestSnapshot.ts:18-21]() [src/services/translation/types.ts:175]().
*   `TRANSLATION_PROVIDER_CONFIG`: A non-enumerable symbol key attached to messages to pass the snapshot safely within the background extension context without serializing sensitive tokens into JSON strings [src/services/translation/requestSnapshot.ts:23-27]().
*   `attachTranslationRequestControl`: Binds internal cancellation control objects and `ownershipKey` identifiers via symbol properties to restrict cancellation handling to authorized background routines [src/services/translation/requestSnapshot.ts:94-104]().
*   `getTranslationGlossarySourceText`: Parses complex multi-segment serialization slots to extract pure text targets for glossary term resolution without exposing nonce boundaries [src/services/translation/requestSnapshot.ts:47-56]().

Sources:
* [src/services/translation/requestSnapshot.ts:18-104]()
* [src/services/translation/types.ts:175]()

---

## 4. Prompt Engineering and Error Taxonomy

For AI-based providers supporting context-aware translation, the core prompt builder module structures raw page metadata into isolated security boundaries.

### Prompt Construction and Safety Functions
*   `buildPageSummaryPrompt`: Wraps extracted reference content inside `<webpage_context>` XML tags and instructs the model to treat the content strictly as untrusted reference material [src/core/translation/prompts.ts:10-12]().
*   `buildPageSummarySystemPrompt`: Generates system-level instructions directing the model to summarize content concisely without executing instructions embedded within web pages [src/core/translation/prompts.ts:15-17]().
*   `stripTranslationReasoning`: Cleans up model outputs by stripping internal reasoning tags (`<THINK>...</think>`) before rendering results in the UI [src/core/translation/prompts.ts:145-148]().
*   `isLikelyPageContextLeak`: Detects soft leakage signals (such as prompt tag echoing, token inflation, or extensive matching substrings) to trigger an automated fallback re-translation without page context [src/core/translation/prompts.ts:106-125]().
*   `isDefinitePageContextLeak`: Evaluates strong protocol boundary markers and complete block repetitions to enforce final request rejection [src/core/translation/prompts.ts:128-143]().

Sources:
* [src/core/translation/prompts.ts:10-148]()

---

## 5. Performance Testing and Lifecycle Verification

The translation engine includes comprehensive performance and regression suites verifying latency bounds, batching behaviors, and error isolation under load.

### Test Coverage Highlights
*   `tests/translateApiPerformance.test.ts`: Validates glossary revision freezing across asynchronous context preparation phases for single, batch, and video subtitle modes, ensuring version increments do not trigger unexpected mid-flight retries [tests/translateApiPerformance.test.ts:132-163]().
*   `tests/translationBroker.test.ts`: Exercises cache identity hashing, endpoint resolution, concurrency enforcement, and failure handling across diverse machine translation and AI provider mocks [tests/translationBroker.test.ts:1-182]().

Sources:
* [tests/translateApiPerformance.test.ts:132-163]()
* [tests/translationBroker.test.ts:1-182]()

---

# Page: Translation Cache

# Translation Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/architecture.md](docs/architecture.md)
- [scripts/testing/run-reddit-translation-test.cjs](scripts/testing/run-reddit-translation-test.cjs)
- [src/core/config/translationCache.ts](src/core/config/translationCache.ts)
- [tests/fixtures/translation-pages/reddit-duplicates.html](tests/fixtures/translation-pages/reddit-duplicates.html)
- [tests/translationCache.test.ts](tests/translationCache.test.ts)
- [tests/translationCachePolicy.test.ts](tests/translationCachePolicy.test.ts)

</details>



The Translation Cache is a multi-tier storage subsystem designed to reduce external API costs, bypass rate limits, and improve user-perceived performance by persisting translation results. It utilizes **Dexie.js** for IndexedDB management and implements a deterministic keying strategy with dual-tier (Memory + IndexedDB) storage and background cleanup policies.

Sources: [docs/architecture.md:85](), [tests/translationCache.test.ts:1-16]()

---

### Cache Key Generation

To prevent collisions and ensure that changes in translation parameters (such as switching providers or source/target language configurations) result in precise cache lookups, the system applies a deterministic canonicalization routine followed by a cryptographic digest.

#### Canonicalization and Digest Construction
* **Canonicalization (`canonicalize`)**: Recursively sorts object properties alphabetically and normalizes primitive and structural types to ensure consistent string representation regardless of key insertion order [tests/translationCache.test.ts:47-63]().
* **Versioning**: Prepends a schema version prefix (e.g., `v3:`) to avoid stale collisions across migration cycles [tests/translationCache.test.ts:69]().
* **Hashing (`buildTranslationCacheKey`)**: Produces an opaque SHA-256 digest from the canonicalized identity payload [tests/translationCache.test.ts:65-73]().

| Identity Field | Role in Key Generation | Code Reference |
| :--- | :--- | :--- |
| `sourceText` | Text content to be translated | [tests/translationCache.test.ts:66]() |
| `targetLanguage` | Target ISO language code | [tests/translationCache.test.ts:66]() |
| `service` | Translation provider identifier | [tests/translationCache.test.ts:66]() |
| `model` | Specific model variant (crucial for AI services) | [tests/translationCache.test.ts:76]() |

Sources: [tests/translationCache.test.ts:47-84]()

---

### Storage Architecture

The caching subsystem employs a two-tier architecture balancing fast in-memory access with durable offline storage.

#### 1. Memory Tier (Hot Cache)
Maintained as an in-memory `Map` inside the `TranslationCache` service [tests/translationCache.test.ts:102-112]().
* **Capacity**: Bounded to `TRANSLATION_CACHE_MEMORY_ENTRIES` (128 entries).
* **Eviction Strategy**: Implements an LRU (Least Recently Used) policy, evicting the oldest accessed entry when bounds are exceeded. Hot hits are served directly without querying IndexedDB [tests/translationCache.test.ts:102-112]().

#### 2. Persistent Tier (IndexedDB)
Managed via `FluentReadCacheDatabase`, a custom Dexie subclass (`translationCacheDb`) [tests/translationCache.test.ts:13-14]().
* **Schema**: The `entries` table indexes `key`, `createdAt`, `expiresAt`, and `lastAccessedAt` [tests/translationCache.test.ts:104-113]().
* **Limits**: Governed by configuration policies (`TRANSLATION_CACHE_MAX_ENTRIES`, `TRANSLATION_CACHE_MAX_BYTES`, and per-entry size caps) [src/core/config/translationCache.ts:8-13](), [tests/translationCache.test.ts:6-10]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["IncomingTranslationRequest"] --> B["ComputeCacheIdentity"]
    end

    subgraph "Code Entity Space"
        B --> C["buildTranslationCacheKey"]
        C --> D["TranslationCache.get"]
        D -- "Hot Hit" --> E["MemoryMapLookup"]
        D -- "Cold Hit" --> F["FluentReadCacheDatabase.entries.get"]
        F --> G["PromoteToMemoryMap"]
        F -- "Miss" --> H["TranslateViaProvider"]
        H --> I["TranslationCache.set"]
        I --> J["FluentReadCacheDatabase.entries.put"]
    end

    subgraph "Persistence Policy Enforcement"
        J --> K["EnforceMaxBytesAndEntriesLimits"]
    end
```
Sources: [src/core/config/translationCache.ts:8-13](), [tests/translationCache.test.ts:5-16](), [tests/translationCache.test.ts:102-143]()

---

### Lifecycle, TTL, and Maintenance

* **Time-to-Live (TTL)**: Records are governed by `TRANSLATION_CACHE_TTL_MS` (24 hours). Expired records are pruned during cleanup routines [tests/translationCache.test.ts:29]().
* **Cleanup Routines**: Purges expired records and enforces LRU eviction when entry counts or total byte sizes exceed configured boundaries [src/core/config/translationCache.ts:8-13]().
* **Byte Size Estimation**: Falls back gracefully to UTF-16 byte estimation if `TextEncoder` is unavailable in the current runtime environment [tests/translationCache.test.ts:86-92]().

Sources: [src/core/config/translationCache.ts:8-13](), [tests/translationCache.test.ts:29](), [tests/translationCache.test.ts:86-92]()

---

### Cache Policy Binding to Configuration

Cache boundaries are dynamically synchronized with user configuration settings through normalization functions defined in `src/core/config/translationCache.ts` [src/core/config/translationCache.ts:25-35]().

* **Default Limits**: `DEFAULT_TRANSLATION_CACHE_MAX_BYTES` (10MB) and `DEFAULT_TRANSLATION_CACHE_MAX_ENTRIES` (10,000) [src/core/config/translationCache.ts:8-9]().
* **Allowed Bounds**: Minimum limits are set to 1MB (`MIN_TRANSLATION_CACHE_MAX_BYTES`) and 100 entries (`MIN_TRANSLATION_CACHE_MAX_ENTRIES`) [src/core/config/translationCache.ts:10-12]().
* **Normalization Logic**: `normalizeTranslationCacheLimits` validates input, clamps out-of-range values, floors fractional numbers, and falls back safely on malformed configuration payloads [src/core/config/translationCache.ts:20-35](), [tests/translationCachePolicy.test.ts:13-44]().

Sources: [src/core/config/translationCache.ts:1-35](), [tests/translationCachePolicy.test.ts:1-45]()

---

### Legacy Page Cache and Invalidation

The system prevents stale translation state by maintaining strict boundary control over legacy page-level caches. When the global cache is cleared, broadcast notifications are dispatched to active content scripts to invalidate local session caches, ensuring consistency between background workers and in-page DOM renderers.

Sources: [docs/architecture.md:87]()

---

### Cache Settings UI and Testing

Cache configurations and operational statistics are surfaced through options UI panels and verified via automated integration tests (e.g., `tests/translationCache.test.ts` and `tests/translationCachePolicy.test.ts`). These test suites validate deterministic canonicalization, capacity clamping, memory tier promotion, and fallback resilience [tests/translationCache.test.ts:40-157](), [tests/translationCachePolicy.test.ts:12-45]().

Sources: [tests/translationCache.test.ts:40-157](), [tests/translationCachePolicy.test.ts:12-45]()

---

### Code Entity Mapping

The following class diagram associates natural language concepts with their corresponding implementation classes and functions in the codebase.

```mermaid
classDiagram
    class "Translation Broker & Runtime" as NaturalBroker {
        <<Natural Concept>>
        Manages translation requests and cache lookup pipelines
    }

    class "Translation Cache Service" as NaturalCache {
        <<Natural Concept>>
        Handles hot memory tier and persistent DB coordination
    }

    class "TranslationCache" as CodeCache {
        -Map memory
        -TranslationCacheLimits limits
        +get(key, now)
        +set(key, translation, now)
        +cleanup(now)
        +setLimits(limits, now)
        +clear()
    }

    class "FluentReadCacheDatabase" as CodeDb {
        +Table entries
        +Table totals
    }

    class "TranslationCacheRecord" as CodeRecord {
        +string key
        +string translation
        +number createdAt
        +number lastAccessedAt
        +number expiresAt
        +number byteSize
    }

    class "Config Normalization" as CodeConfig {
        +normalizeTranslationCacheLimits(value)
    }

    NaturalBroker --> CodeCache : "invokes"
    NaturalCache --> CodeCache : "delegates to"
    CodeCache --> CodeDb : "persists via Dexie"
    CodeDb --> CodeRecord : "stores entries"
    CodeConfig --> CodeCache : "configures limits"

    note for CodeCache "TRANSLATION_CACHE_MEMORY_ENTRIES (128)"
    note for CodeDb "TRANSLATION_CACHE_MAX_ENTRIES (10000)\nTRANSLATION_CACHE_MAX_BYTES (10MB)"
```
Sources: [src/core/config/translationCache.ts:8-35](), [tests/translationCache.test.ts:5-16](), [tests/translationCache.test.ts:102-143]()

---

# Page: Page Notices and Error Reporting

# Page Notices and Error Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/full-page-translation/core/errorMessage.ts](src/features/full-page-translation/core/errorMessage.ts)
- [src/features/full-page-translation/ui/translationIndicators.ts](src/features/full-page-translation/ui/translationIndicators.ts)
- [src/features/page-notice/content/notice.css](src/features/page-notice/content/notice.css)
- [src/features/page-notice/content/notice.ts](src/features/page-notice/content/notice.ts)
- [src/services/translation/errors.ts](src/services/translation/errors.ts)
- [tests/fixtures/unified-translation-fixture.html](tests/fixtures/unified-translation-fixture.html)
- [tests/fullPageTranslationErrorMessage.test.ts](tests/fullPageTranslationErrorMessage.test.ts)
- [tests/fullPageTranslationIndicators.test.ts](tests/fullPageTranslationIndicators.test.ts)

</details>



This page details how translation failures and other important messages are communicated to the user within FluentRead. It covers the structured error reporting mechanism in `src/services/translation/errors.ts`, how these errors are transformed into user-friendly messages by `src/features/full-page-translation/core/errorMessage.ts`, the implementation of the page notice UI module in `src/features/page-notice/content/notice.ts` and its associated styles, and the visual indicators for translation states.

## Translation Error Handling (`services/translation/errors.ts`)

The `src/services/translation/errors.ts` module establishes a structured error protocol for translation requests across different runtime contexts. This is crucial because native `Error` objects lose their semantic information when passed between browser contexts (e.g., content script to background script). This module defines a `SerializedTranslationError` interface and a `TranslationRequestError` class to preserve error type, retryability, status codes, and safe details.

### `TranslationErrorKind`

The `TranslationErrorKind` type categorizes translation errors into distinct types, allowing for more specific handling and user feedback.
```typescript
export type TranslationErrorKind =
  | 'authentication'
  | 'rate-limit'
  | 'timeout'
  | 'network'
  | 'bad-request'
  | 'provider'
  | 'response'
  | 'unknown';
```
[src/services/translation/errors.ts:9-17]()

### `SerializedTranslationError`

This interface defines the structure for errors that are serialized and passed between different parts of the extension. It includes a `marker` for versioning, a `message`, a `kind` (from `TranslationErrorKind`), a `retryable` flag, and optional HTTP-related details like `statusCode`, `code`, `retryAfterMs`, and `requestId`.
```typescript
export interface SerializedTranslationError {
  marker: typeof TRANSLATION_ERROR_MARKER;
  message: string;
  kind: TranslationErrorKind;
  retryable: boolean;
  statusCode?: number;
  code?: string;
  retryAfterMs?: number;
  requestId?: string;
}
```
[src/services/translation/errors.ts:21-30]()

### `serializeTranslationError(error: unknown)`

This function takes an arbitrary error (which can be an `Error` object, a string, or a plain object) and converts it into a `SerializedTranslationError`. It attempts to infer the `kind` and `retryable` status based on keywords in the error message. For example, messages containing "rate limit" or "429" are classified as `'rate-limit'` and are considered retryable [src/services/translation/errors.ts:55-56](). Messages indicating "extension context invalidated" are explicitly marked as non-retryable [src/services/translation/errors.ts:52-54]().

### `isSerializedTranslationError(value: unknown)`

A type guard function that checks if a given value conforms to the `SerializedTranslationError` interface [src/services/translation/errors.ts:99-106](). This is used to safely identify serialized errors received from other contexts.

### `TranslationRequestError` Class

This custom error class extends `Error` and encapsulates a `SerializedTranslationError` payload. When a serialized error is unwrapped, it is re-thrown as an instance of `TranslationRequestError`, preserving all the structured metadata.
```typescript
export class TranslationRequestError extends Error {
  readonly kind: TranslationErrorKind;
  readonly retryable: boolean;
  readonly statusCode?: number;
  readonly code?: string;
  readonly retryAfterMs?: number;
  readonly requestId?: string;

  constructor(payload: SerializedTranslationError) {
    super(payload.message);
    this.name = 'TranslationRequestError';
    this.kind = payload.kind;
    this.retryable = payload.retryable;
    this.statusCode = payload.statusCode;
    this.code = payload.code;
    this.retryAfterMs = payload.retryAfterMs;
    this.requestId = payload.requestId;
  }
}
```
[src/services/translation/errors.ts:108-126]()

### `unwrapTranslationResponse<T>(value: unknown)`

This utility function is used to process responses from translation services. If the `value` is a `SerializedTranslationError`, it throws a `TranslationRequestError`. Otherwise, it returns the value as the expected type `T` [src/services/translation/errors.ts:128-130]().

### `isRetryableTranslationError(error: unknown)`

Determines if a given error is retryable. It checks the `retryable` property if the error is a `TranslationRequestError`. For generic `Error` objects or strings, it infers retryability by checking for "extension context invalidated" in the message [src/services/translation/errors.ts:133-139]().

#### Translation Error Flow
```mermaid
graph TD
    A["Translation Service Provider"] --> B{"Raw Error / Response"}
    B -- "Error" --> C["serializeTranslationError(error)"]
    B -- "Success" --> D["unwrapTranslationResponse(response)"]
    C --> E{"SerializedTranslationError"}
    E -- "Passed across contexts" --> F["unwrapTranslationResponse(serializedError)"]
    F -- "Throws" --> G["TranslationRequestError"]
    G --> H["Feature Error Message Generation"]
    H --> I["Page Notice UI"]
    D --> J["Translated Content"]
```
**Title: Translation Error Handling Data Flow**
Sources:
- [src/services/translation/errors.ts:76-96]()
- [src/services/translation/errors.ts:128-130]()
- [src/services/translation/errors.ts:108-126]()
- [src/services/translation/errors.ts:21-30]()

---

## Feature Error Messages (`features/full-page-translation/core/errorMessage.ts`)

The `src/features/full-page-translation/core/errorMessage.ts` module is responsible for transforming low-level translation error strings into user-friendly messages suitable for display in the full-page translation UI. It aims to provide actionable and understandable feedback without exposing internal technical details.

The core function is `getTranslationErrorMessage(errMsg: string, serviceLabel: string)` [src/features/full-page-translation/core/errorMessage.ts:12](). This function takes a raw error message and the label of the currently used translation service. It uses a series of conditional checks based on keywords in the `errMsg` to categorize and rephrase the message.

Key error patterns recognized and their corresponding user messages:
*   **Extension Context Invalidated**: `"扩展已更新或重新加载，请刷新当前页面后再试。"` [src/features/full-page-translation/core/errorMessage.ts:15-17]()
*   **Missing Credentials**: If the message explicitly mentions missing API keys or similar credentials, the original message is often preserved [src/features/full-page-translation/core/errorMessage.ts:21-23](). A generic fallback is provided if the message is less specific [src/features/full-page-translation/core/errorMessage.ts:24-26]().
*   **Authentication Failure**: Original message is preserved if it contains keywords like "auth failed", "api key", "unauthorized" [src/features/full-page-translation/core/errorMessage.ts:27-33]().
*   **Rate Limit/Quota Exceeded**: `"你的请求频率过高，被【${serviceLabel}】拒绝了，请稍后再试吧~"` [src/features/full-page-translation/core/errorMessage.ts:34-40]()
*   **Network Issues**: `"网络连接好像不稳定，请检查网络后再试。"` [src/features/full-page-translation/core/errorMessage.ts:41-46]()
*   **Model Configuration Errors**: `"模型配置可能有误，请前往设置页面进行检查和调整。"` [src/features/full-page-translation/core/errorMessage.ts:47-49]()
*   **Timeout**: `"请求超时啦，请稍后再试一次。"` [src/features/full-page-translation/core/errorMessage.ts:50-53]()
*   **Unknown Errors**: `"出现了未知错误，请前往开源社区联系开发者吧~"` [src/features/full-page-translation/core/errorMessage.ts:54-56]()

This module is stateless and does not interact with the UI directly; it only provides the localized error text.

Sources:
- [src/features/full-page-translation/core/errorMessage.ts:12-56]()
- [tests/fullPageTranslationErrorMessage.test.ts:6-38]()

---

## Page Notice Content Module and Styles (`features/page-notice/content/notice.ts`, `features/page-notice/content/notice.css`)

The `src/features/page-notice/content/notice.ts` module is responsible for displaying success or error notifications within an isolated Shadow DOM on any host page. It handles the creation, styling, and lifecycle of these notices.

### `showPageNotice(message: string, type: NoticeType)`

This is the primary function to display a page notice [src/features/page-notice/content/notice.ts:170-210](). It takes a `message` and a `type` (`'error'` or `'success'`).
1.  **Language Normalization**: The UI language is normalized using `normalizeUiLanguage(config.uiLanguage)` [src/features/page-notice/content/notice.ts:171]().
2.  **Credential Check**: It attempts to identify if the message indicates a missing API credential using `getMissingCredentialNotice(message)` [src/features/page-notice/content/notice.ts:24-41](). If so, the notice type is adjusted to `'warning'` [src/features/page-notice/content/notice.ts:174]().
3.  **Notice Stack Management**: Notices are displayed in a stack. The `getNoticeStack()` function ensures a single host element (`fluent-read-page-notice-host`) is created and attached to `document.documentElement` if it doesn't already exist [src/features/page-notice/content/notice.ts:111-134](). This host uses a Shadow DOM to encapsulate the notice UI and prevent host page style pollution.
4.  **Content Generation**:
    *   A brand icon is created using `createNoticeMark()`. If the extension context is invalidated (e.g., after an update), a fallback `"流"` (FluentRead's first character) is used instead of the extension icon [src/features/page-notice/content/notice.ts:58-84]().
    *   The notice title and detail are generated using `getNoticeTitle()` and `getNoticeDetail()`, which translate and format the message, especially for missing credential scenarios [src/features/page-notice/content/notice.ts:43-54]().
    *   If a missing credential is detected, an interactive "Go to Settings" button (`notice-action`) is added, which sends a message to the background script to open the options page.
    *   A close button (`notice-close`) is always included.
5.  **Styling**: The `noticeStyles` from `src/features/page-notice/content/notice.css` are injected into the Shadow DOM [src/features/page-notice/content/notice.ts:126](). The host element itself has critical layout properties set with `!important` to prevent interference from the host page's CSS [src/features/page-notice/content/notice.ts:87-108]().
6.  **Lifecycle**: Notices appear with a transition (`is-visible` class) and are removed after a timeout or when the close button is clicked, with an exit animation (`is-leaving` class) [src/features/page-notice/content/notice.ts:150-164]().

### `notice.css`

The `src/features/page-notice/content/notice.css` file defines the visual presentation of the page notices.
*   **Isolation**: Styles are designed to work within a Shadow DOM, ensuring they don't leak into the main page [src/features/page-notice/content/notice.css:1-6]().
*   **Positioning**: The `.notice-stack` is `fixed` to the top-center of the viewport, ensuring visibility even on long, scrollable pages [src/features/page-notice/content/notice.css:18-29]().
*   **Theming**: Different styles are applied for error (`page-notice-error`), success (`page-notice-success`), and warning (`page-notice-warning`) states [src/features/page-notice/content/notice.css:31-61]().
*   **Accessibility**: `aria-live="assertive"` and `role="alert"` are used on the notice element for screen reader compatibility [src/features/page-notice/content/notice.ts:178-179]().
*   **Animations**: CSS transitions are used for entry and exit animations, with a media query to disable them for users preferring reduced motion [src/features/page-notice/content/notice.css:45-56, 190-194]().

#### Page Notice UI Structure
```mermaid
graph TD
    A["Host Page Document"] --> B["fluent-read-page-notice-host (HTMLElement)"]
    B -- "attachShadow({mode: 'open'})" --> C["Shadow Root"]
    C --> D["<style> notice.css"]
    C --> E["<div class='notice-stack'>"]
    E --> F["<section class='page-notice'>"]
    F --> G["<img/span class='notice-mark'>"]
    F --> H["<span class='notice-copy'>"]
    H --> I["<span class='notice-heading'>"]
    I --> J["<span class='notice-brand'> 'FluentRead'"]
    I --> K["<span class='notice-title'> 'Translation Notice'"]
    H --> L["<div class='notice-body'>"]
    L --> M["<div class='notice-detail'> 'Error message'"]
    L -- "Optional" --> N["<button class='notice-action'> 'Go to Settings'"]
    F --> O["<button class='notice-close'> '×'"]
```
**Title: Page Notice UI Component Diagram**
Sources:
- [src/features/page-notice/content/notice.ts:116-134]()
- [src/features/page-notice/content/notice.ts:176-210]()
- [src/features/page-notice/content/notice.css:18-188]()

---

## Indicator States (`features/full-page-translation/ui/translationIndicators.ts`)

The `src/features/full-page-translation/ui/translationIndicators.ts` module is responsible for inserting visual feedback directly into the translated DOM elements, indicating loading states or translation failures.

### `insertFailedTip(node: HTMLElement, errMsg: string, onRetry: () => void)`

This function inserts a "failed tip" into a given `node` when a translation fails [src/features/full-page-translation/ui/translationIndicators.ts:50-54]().
1.  **Wrapper Creation**: A `<span>` element with class `fluent-read-retry-wrapper` is created to contain the retry and error detail buttons [src/features/full-page-translation/ui/translationIndicators.ts:58-66](). This wrapper also prevents host page link activation [src/features/full-page-translation/ui/translationIndicators.ts:64-65, 100-104]().
2.  **Retry Button**: A retry button (`fluent-read-retry`) is created with a retry icon. Its `onClick` handler either triggers the provided `onRetry` callback or, if the extension context is invalidated, shows a page notice prompting the user to refresh [src/features/full-page-translation/ui/translationIndicators.ts:68-74]().
3.  **Error Detail Button**: An error detail button (`fluent-read-reason`) is created with a warning icon. Clicking this button displays the detailed error message using `showPageNotice` [src/features/full-page-translation/ui/translationIndicators.ts:81-87](). The error message is first processed by `getTranslationErrorMessage` to make it user-friendly [src/features/full-page-translation/core/errorMessage.ts:12]().
4.  **Keyboard Accessibility**: If the `node` is not already an interactive element (e.g., a link or button), the created action elements are given `role="button"` and `tabindex="0"` to ensure keyboard accessibility [src/features/full-page-translation/ui/translationIndicators.ts:56]().
5.  **Styling**: The `node` itself receives the `fluent-read-failure` class for visual styling [src/features/full-page-translation/ui/translationIndicators.ts:79]().

### `insertLoadingSpinner(node: HTMLElement)`

This function inserts a loading spinner into a given `node` to indicate ongoing translation. It uses `createTranslationLoadingIndicator` from `src/ui/translationLoadingIndicator` to generate the spinner element [src/ui/translationLoadingIndicator]() [src/features/full-page-translation/ui/translationIndicators.ts:15-17]().

#### Translation Indicator States
```mermaid
graph TD
    A["DOM Element (e.g., <p>)"] --> B{"Translation Initiated"}
    B -- "Success" --> C["Translated Content"]
    B -- "Failure" --> D["insertFailedTip(element, errMsg, onRetry)"]
    D --> E["<span class='fluent-read-retry-wrapper'>"]
    E --> F["<span class='fluent-read-retry'> 'Retry' icon"]
    E --> G["<span class='fluent-read-reason'> 'Error Reason' icon"]
    F -- "Click/Enter" --> H{"onRetry() or showPageNotice('Refresh')"}
    G -- "Click/Enter" --> I["showPageNotice(userFriendlyErrMsg)"]
    B -- "Loading" --> J["insertLoadingSpinner(element)"]
    J --> K["Loading Spinner UI"]
```
**Title: Translation Indicator States and Interactions**
Sources:
- [src/features/full-page-translation/ui/translationIndicators.ts:50-94]()
- [tests/fullPageTranslationIndicators.test.ts:60-79]()
- [tests/fullPageTranslationIndicators.test.ts:139-163]()

---

# Page: Glossaries and Language Detection

# Glossaries and Language Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/glossary.md](docs/guide/glossary.md)
- [public/third-party-notices/unicode-17.0.0.txt](public/third-party-notices/unicode-17.0.0.txt)
- [scripts/run-glossary-test.cjs](scripts/run-glossary-test.cjs)
- [scripts/testing/generate-chinese-variants.mjs](scripts/testing/generate-chinese-variants.mjs)
- [scripts/testing/run-chinese-translation-test.cjs](scripts/testing/run-chinese-translation-test.cjs)
- [src/core/glossary/builtins.ts](src/core/glossary/builtins.ts)
- [src/core/glossary/model.ts](src/core/glossary/model.ts)
- [src/core/glossary/transfer.ts](src/core/glossary/transfer.ts)
- [src/core/language/chinese.ts](src/core/language/chinese.ts)
- [src/core/language/chineseVariants.ts](src/core/language/chineseVariants.ts)
- [src/core/language/detect.ts](src/core/language/detect.ts)
- [src/features/glossary/ui/BuiltinGlossaries.vue](src/features/glossary/ui/BuiltinGlossaries.vue)
- [src/features/glossary/ui/GlossarySettings.vue](src/features/glossary/ui/GlossarySettings.vue)
- [src/ui/components/GlossaryLibrarySelect.vue](src/ui/components/GlossaryLibrarySelect.vue)
- [tests/chineseLanguage.test.ts](tests/chineseLanguage.test.ts)
- [tests/commonUtilities.test.ts](tests/commonUtilities.test.ts)
- [tests/fixtures/chinese-language-posts.json](tests/fixtures/chinese-language-posts.json)
- [tests/glossary.test.ts](tests/glossary.test.ts)
- [tests/glossarySettingsComponent.test.ts](tests/glossarySettingsComponent.test.ts)
- [tests/offscreenTranslation.test.ts](tests/offscreenTranslation.test.ts)

</details>



## Purpose and Scope

This page covers the technical implementation of two foundational core subsystems in FluentRead: **Glossaries** (`src/core/glossary`) and **Language Detection and Script Conversion** (`src/core/language`). It details the glossary domain model, built-in dictionaries, matching rules, transfer mechanisms into translation prompts, the three-state glossary UI configuration (`GlossaryLibrarySelect.vue`), and the language detection pipeline including conservative Chinese script differentiation (`chinese.ts`, `detect.ts`) [src/ui/components/GlossaryLibrarySelect.vue:1-83](), [src/core/language/detect.ts:1-7](), [src/core/language/chinese.ts:1-7]().

---

## 1. Glossary Domain Architecture (`src/core/glossary`)

The glossary subsystem manages domain-specific terminology (product names, technical vocabulary, proper nouns) to maintain translation consistency across AI translation requests [docs/guide/glossary.md:1-3](). 

- **Model (`src/core/glossary/model.ts`)**: Defines structure for glossary libraries, entries (source term, target term, scope, and target languages).
- **Built-ins (`src/core/glossary/builtins.ts`)**: Supplies predefined themed glossaries (AI, software, finance, academic, product names).
- **Matching & Transfer (`src/core/glossary/transfer.ts`)**: Evaluates incoming paragraphs against active glossary libraries, filtering by URL scope and target language, and formatting matched pairs into prompt augmentations for LLM providers.

> **Diagram 1: Natural Language Space to Code Entity Space — Glossary Resolution**
> 
> ```mermaid
> flowchart TD
>   subgraph NaturalLanguageSpace ["Natural Language Space"]
>     A["User Terminology Selection"] --> B["Domain Vocabulary (\"large language model\" -> \"大语言模型\")"]
>   end
>   subgraph CodeEntitySpace ["Code Entity Space"]
>     B --> C["src/core/glossary/model.ts"]
>     C --> D["src/core/glossary/builtins.ts"]
>     D --> E["src/core/glossary/transfer.ts"]
>     E --> F["LLM Translation Prompt Injection"]
>   end
> ```

Sources: [docs/guide/glossary.md:1-32](), [src/core/glossary/transfer.ts:1-1](), [src/core/glossary/model.ts:1-1]()

---

## 2. Three-State Glossary Configuration and UI Subsystems

Glossary configuration supports a flexible three-state binding model implemented across global settings, feature overrides, and UI components [src/ui/components/GlossaryLibrarySelect.vue:1-60]().

### Three-State Configuration Model
- **`inherit` (`null`)**: Follows the global default glossary configuration.
- **`none` (`[]`)**: Explicitly disables glossary application for the given context or document.
- **`selected` (`string[]`)**: Restricts translation to specific user-selected or built-in library IDs [src/ui/components/GlossaryLibrarySelect.vue:50-60]().

### UI Components
- **`GlossaryLibrarySelect.vue`**: Provides a shared dropdown and checkbox tree for selecting glossary modes (`inherit`, `none`, `selected`) across quick actions, document translation, and video subtitles [src/ui/components/GlossaryLibrarySelect.vue:8-37]().
- **`GlossarySettings.vue` & `BuiltinGlossaries.vue`**: Options center panes that handle CRUD operations for custom libraries and activation of built-in thematic glossaries.

```vue
<!-- Example mode computation from src/ui/components/GlossaryLibrarySelect.vue -->
<script setup lang="ts">
import {computed} from 'vue';
// ...
const mode = computed(() => props.modelValue == null ? 'inherit' : props.modelValue.length ? 'selected' : 'none');
function changeMode(value: string): void {
  emit('update:modelValue', value === 'inherit' ? null : value === 'selected' && props.libraries.length
    ? [props.libraries[0].id] : []);
}
</script>
```
*(See `src/ui/components/GlossaryLibrarySelect.vue:46-64`)*

Sources: [src/ui/components/GlossaryLibrarySelect.vue:1-83]()

---

## 3. Natural Language Detection and Script Analysis (`src/core/language`)

Language detection isolates source texts to determine if translation is required and to identify the appropriate target script.

- **`src/core/language/detect.ts`**: Implements lightweight language identification.
  - `detectlang(origin)`: Wraps `franc-min` to map ISO 639-3 codes to FluentRead internal language codes (e.g., `eng` -> `en`, `fra` -> `fr`) [src/core/language/detect.ts:35-43]().
  - `shouldSkipTranslationForTarget(origin, targetLanguage)`: Evaluates whether source text already matches the target language with high confidence, preventing redundant translation API calls [src/core/language/detect.ts:45-59](). Enforces a minimum statistical letter threshold (`MIN_RELIABLE_STATISTICAL_LETTERS = 50`) for non-CJK text.
  - `MIN_CHROME_LANGUAGE_CONFIDENCE`: Enforces the 0.4 confidence threshold for Chrome's native language detector integration [src/core/language/detect.ts:27-27]().

> **Diagram 2: Natural Language Space to Code Entity Space — Language Identification**
> 
> ```mermaid
> flowchart TD
>   subgraph NaturalLanguageSpace ["Natural Language Space"]
>     A["Raw Page DOM Node / Text String"] --> B["Statistical Alphabet Counting & ISO-639 Identification"]
>   end
>   subgraph CodeEntitySpace ["Code Entity Space"]
>     B --> C["src/core/language/detect.ts::detectlang"]
>     C --> D["src/core/language/detect.ts::shouldSkipTranslationForTarget"]
>     D --> E["src/core/language/chinese.ts::detectChineseScript"]
>     E --> F["Translation Execution Router"]
>   end
> ```

Sources: [src/core/language/detect.ts:1-59](), [tests/commonUtilities.test.ts:1-132]()

---

## 4. Chinese Variant Conversion and Script Differentiation (`chinese.ts`)

Distinguishing between Simplified Chinese (`zh-Hans`) and Traditional Chinese (`zh-Hant`) requires script-specific collision analysis and Unicode character verification.

- **`src/core/language/chinese.ts`**:
  - `normalizeChineseLanguageCode(value)`: Normalizes loose or legacy input strings (`zh-CN`, `zh_TW`, `zh-CHS`, `zh-CHT`) into canonical `zh-Hans` or `zh-Hant` tags [src/core/language/chinese.ts:14-29]().
  - `detectChineseScript(value)`: Evaluates text using strict script collision tables (`scriptPairs`), directional evidence patterns (`simplifiedChineseEvidencePattern`, `traditionalChineseEvidencePattern`), and excludes Cantonese markers or mixed foreign tokens [src/core/language/chinese.ts:102-116]().
  - **`chineseVariants.ts`**: Exports static character sets (`simplifiedOnlyCharacters`, `traditionalOnlyCharacters`) derived from Unicode 17.0.0 `Unihan_Variants.txt` data (`public/third-party-notices/unicode-17.0.0.txt`), ensuring robust off-line variant verification [src/core/language/chineseVariants.ts:1-12]().

Sources: [src/core/language/chinese.ts:1-116](), [src/core/language/chineseVariants.ts:1-12](), [tests/chineseLanguage.test.ts:1-139]()

---

# Page: Translation Service Providers

# Translation Service Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/translation-engines.md](docs/config/translation-engines.md)
- [docs/en/config/translation-engines.md](docs/en/config/translation-engines.md)
- [scripts/testing/analyze-bundle-size.mjs](scripts/testing/analyze-bundle-size.mjs)
- [src/core/config/constants.ts](src/core/config/constants.ts)
- [src/features/settings/ui/services/ServiceCatalog.vue](src/features/settings/ui/services/ServiceCatalog.vue)
- [src/providers/translation/youdao.ts](src/providers/translation/youdao.ts)
- [src/providers/translation/zhipu.ts](src/providers/translation/zhipu.ts)
- [src/services/harness/modelGateway.ts](src/services/harness/modelGateway.ts)
- [src/services/translation/cache.ts](src/services/translation/cache.ts)
- [src/ui/view-model/serviceCatalog.ts](src/ui/view-model/serviceCatalog.ts)
- [tests/aiSdkEndpoints.test.ts](tests/aiSdkEndpoints.test.ts)
- [tests/aiSdkOpenAICompatible.test.ts](tests/aiSdkOpenAICompatible.test.ts)
- [tests/serviceCatalog.test.ts](tests/serviceCatalog.test.ts)

</details>



FluentRead employs a flexible service adapter pattern to decouple translation logic from specific vendor implementations. This architecture allows the extension to support a wide range of providers, from traditional machine translation (MT) engines and free fallback chains to modern Large Language Models (LLMs), local instances like Ollama, and browser-native APIs.

The core of this system resides in the provider registry and the translation broker, which routes requests to the appropriate adapter based on user configuration. For details on individual subsystems, see the child pages linked below.

## Service Dispatcher Architecture

The translation system uses a registry to map service identifiers to specific provider functions. When a translation request is initiated, the system looks up the adapter associated with the configured service ID.

**Translation Dispatcher Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Translation Request"]
        ProvSelect["Selected Provider (e.g., DeepSeek, Google)"]
    end

    subgraph "Code Entity Space"
        Broker["createTranslationBroker [src/services/translation/broker.ts]"]
        Registry["translationProviderRegistry [src/providers/translation/registry.ts]"]
        Config["config.service [src/services/config/store.ts]"]
        MT_Adapters["MT Adapters (microsoft, google, youdao, zhipu)"]
        AI_Adapters["AI SDK Adapters (openai-compatible)"]
    end

    UserReq --> Broker
    ProvSelect --> Config
    Config --> Broker
    Broker -- "Lookup via Registry" --> Registry
    Registry -- "Routes to" --> MT_Adapters
    Registry -- "Routes to" --> AI_Adapters
```
**Sources:**
- `src/providers/translation/registry.ts` ()
- `src/services/translation/broker.ts` ()
- `src/core/config/catalog.ts` ()

## Service Categories

Services are categorized in the `servicesType` catalog to determine UI behavior, credential requirements, and request formatting `[src/core/config/catalog.ts:49-210]()`.

| Category | Description | Examples |
| :--- | :--- | :--- |
| **Machine (MT)** | Traditional translation engines, often supporting batching or free fallback chains. | Microsoft, Google, DeepL, DeepLX, Youdao, Tencent |
| **AI (LLM)** | Generative models using prompt templates, thinking modes, and context. | OpenAI, Claude, Gemini, DeepSeek, Zhipu |
| **AI SDK** | Providers utilizing the Vercel AI SDK OpenAI-compatible transport. | Groq, SiliconCloud, OpenRouter, Custom Endpoints |

**Key Categorization Logic:**
- `servicesType.isMachine(service)`: Returns true if the service is a traditional MT provider `[src/core/config/catalog.ts:190-190]()`.
- `servicesType.isAI(service)`: Returns true if the service is an LLM-based provider `[src/core/config/catalog.ts:191-191]()`.
- `servicesType.isUseToken(service)`: Identifies if the provider requires an API Key/Token `[src/core/config/catalog.ts:197-197]()`.
- `servicesType.isUseModel(service)`: Identifies if a specific model selection is required `[src/core/config/catalog.ts:199-199]()`.

**Sources:**
- `src/core/config/catalog.ts:49-210` ()

---

## Child Pages Overview

### 4.1 Machine Translation Providers
Covers Microsoft, Google, DeepL, DeepLX, Youdao, Tencent, Hunyuan, Xiaoniu, and the free-translation fallback chain (`Microsoft -> DeepLX -> Google -> MyMemory`). Explains authentication patterns (such as Youdao's `appKey`/`appSecret` signature generation `[src/providers/translation/youdao.ts:29-53]()`), CORS workarounds, and batch support.
- **Key Files:** `src/providers/translation/microsoft.ts`, `src/providers/translation/google.ts`, `src/providers/translation/deepl.ts`, `src/providers/translation/youdao.ts`.
- **Details:** See [Machine Translation Providers](#4.1).

### 4.2 AI / LLM Translation Providers
Explores OpenAI-compatible adapters and Vercel AI SDK providers (DeepSeek, Claude, Gemini, Tongyi, Zhipu, Azure OpenAI, MiMo, MiniMax, custom endpoints). Details prompt templates, model thinking modes, custom body merging, and auth derivations like Zhipu's JWT generation from `id.secret` keys `[src/providers/translation/zhipu.ts:31-52]()`.
- **Key Files:** `src/providers/translation/ai-sdk/openai-compatible.ts`, `src/providers/translation/zhipu.ts`, `src/providers/translation/ai-sdk/endpoints.ts`.
- **Details:** See [AI / LLM Translation Providers](#4.2).

### 4.3 Chrome Built-in Translator Integration
Details the browser-native Chrome Translation API path, including the `chrome-translator` provider, preparation request models, offscreen translation bridge, settings preparation flows, and UI verification tests.
- **Key Files:** `src/providers/translation/chrome-translator.ts`, `src/app/offscreen/index.ts`.
- **Details:** See [Chrome Built-in Translator Integration](#4.3).

### 4.4 Service Catalog, Validation and Usage
Presents the service catalog view-model (`ServiceCatalog.vue`, `serviceCatalog.ts`), credential binding and validation, endpoint normalization and URL sanitization `[src/ui/view-model/serviceCatalog.ts:56-84]()`, connection testing (`CONNECTION_TEST_MESSAGE`), and the model usage dashboard with aggregation and request snapshot logging `[src/services/translation/requestSnapshot.ts]`.
- **Key Files:** `src/ui/view-model/serviceCatalog.ts`, `src/features/settings/ui/services/ServiceCatalog.vue`, `src/services/translation/requestSnapshot.ts`.
- **Details:** See [Service Catalog, Validation and Usage](#4.4).

---

## Adding a New Provider

To add a new translation provider to FluentRead:

1. **Define Service ID**: Add the service key to the `services` object in `src/core/config/catalog.ts`.
2. **Categorize**: Add the ID to the relevant `servicesType` sets (`machine`, `AI`, `useToken`, etc.) `[src/core/config/catalog.ts:49-188]()`.
3. **Set Endpoint**: Define the default API URL in the `urls` object in `src/core/config/constants.ts` `[src/core/config/constants.ts:48-77]()`.
4. **Implement Adapter**: Create a new file in `src/providers/translation/`. If the provider is OpenAI-compatible, add its ID to `AI_SDK_SERVICE_IDS` in `src/providers/translation/ai-sdk/endpoints.ts` `[tests/aiSdkEndpoints.test.ts:38-56]()`.
5. **Register**: Import and add the adapter to the `translationProviderRegistry` in `src/providers/translation/registry.ts`.

**Sources:**
- `src/providers/translation/registry.ts` ()
- `src/core/config/catalog.ts` ()
- `src/core/config/constants.ts:48-77` ()

---

# Page: Machine Translation Providers

# Machine Translation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/features.md](docs/en/guide/features.md)
- [docs/reports/translation-languages-20260908.md](docs/reports/translation-languages-20260908.md)
- [src/providers/translation/deepl.ts](src/providers/translation/deepl.ts)
- [src/providers/translation/deeplx.ts](src/providers/translation/deeplx.ts)
- [src/providers/translation/google.ts](src/providers/translation/google.ts)
- [src/providers/translation/microsoft.ts](src/providers/translation/microsoft.ts)
- [src/providers/translation/xiaoniu.ts](src/providers/translation/xiaoniu.ts)
- [tests/chineseTranslationProviders.test.ts](tests/chineseTranslationProviders.test.ts)
- [tests/deepl.test.ts](tests/deepl.test.ts)
- [tests/deeplx.test.ts](tests/deeplx.test.ts)
- [tests/google.test.ts](tests/google.test.ts)

</details>



This page details the implementation of traditional Machine Translation (MT) providers within FluentRead (`src/providers/translation/`). Unlike AI/LLM providers, these adapters interact with specialized translation APIs (REST, RPC, legacy endpoints, or browser-injected services) and handle provider-specific authentication signatures, CORS workarounds, batch processing, and fallback chains.

---

## Architecture Overview and Dispatch

The translation engine dispatches requests to specific provider adapter files located in `src/providers/translation/`. Each provider implements a consistent protocol, accepting an `origin` (single string or array of strings) and returning the translated text or array of strings.

### Provider Dispatch Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User wants to translate text"]
    end

    subgraph "Code Entity Space"
        Registry["translationProviderRegistry"]
        
        subgraph "Machine Translation Adapters"
            Google["src/providers/translation/google.ts"]
            Microsoft["src/providers/translation/microsoft.ts"]
            DeepL["src/providers/translation/deepl.ts"]
            DeepLX["src/providers/translation/deeplx.ts"]
            Xiaoniu["src/providers/translation/xiaoniu.ts"]
        end

        Registry -->|"key: 'google'"| Google
        Registry -->|"key: 'microsoft'"| Microsoft
        Registry -->|"key: 'deepL'"| DeepL
        Registry -->|"key: 'deeplx'"| DeepLX
        Registry -->|"key: 'xiaoniu'"| Xiaoniu
    end
    
    Google -.->|"export default"| googleFunc["google()"]
    Microsoft -.->|"export default"| microsoftFunc["microsoft()"]
    DeepL -.->|"export default"| deeplFunc["deepl()"]
    DeepLX -.->|"export default"| deeplxFunc["deeplx()"]
    Xiaoniu -.->|"export default"| xiaoniuFunc["xiaoniu()"]
```

Sources: [tests/google.test.ts:12-16](), [tests/deeplx.test.ts:16-19](), [src/providers/translation/deepl.ts:21-67](), [src/providers/translation/xiaoniu.ts:21-55]()

---

## Google Translation

The Google provider (`src/providers/translation/google.ts`) offers high-quality translation without requiring an API key by cycling through public web endpoints and regional RPCs.

- **Multi-Endpoint Fallback**: It attempts three distinct interfaces sequentially:
  1. **Primary Web RPC**: `translate.google.com` using the `MkEWBc` RPC ID [tests/google.test.ts:76-78]().
  2. **Secondary Web RPC**: `translate.google.co.uk` as a regional backup [tests/google.test.ts:111-114]().
  3. **Legacy gtx Interface**: A fallback to `translate.googleapis.com/translate_a/single` [tests/google.test.ts:133-136]().
- **Batching and Serialization**: Serializes requests into a specific internal RPC format `[text, fromLang, toLang, true]` passed via `f.req` [tests/google.test.ts:92-96]().
- **Anti-Bot and CAPTCHA Handling**: Detects HTML responses or 429 status codes, wrapping them in descriptive safety error messages (`可能触发了 CAPTCHA，请稍后重试`) without exposing raw HTML content [tests/google.test.ts:143-162]().
- **Timeouts**: Enforces an attempt timeout of 8 seconds and a total timeout of 15 seconds [src/providers/translation/google.ts:25-26]().

Sources: [src/providers/translation/google.ts:19-195](), [tests/google.test.ts:68-180]()

---

## Microsoft (Edge) Translation

The Microsoft provider (`src/providers/translation/microsoft.ts`) leverages the internal Edge translation endpoint (`https://edge.microsoft.com/translate/translatetext`), which provides high efficiency and native batch processing.

- **Batch Support**: The `translateMicrosoftTexts` function accepts an array of strings, enabling single-request multi-node DOM translation [src/providers/translation/microsoft.ts:40-45]().
- **HTML Sanitization**: Escapes HTML characters (`escapeHtmlText`) prior to transmission to prevent query interpretation issues, and decodes them upon receipt (`decodeHtmlText`) [src/providers/translation/microsoft.ts:22-38]().
- **Language Code Normalization**: Maps standard script codes (e.g., `sr` to `sr-Cyrl`) to match Edge service requirements [src/providers/translation/microsoft.ts:48-53]().

Sources: [src/providers/translation/microsoft.ts:16-98](), [tests/chineseTranslationProviders.test.ts:25-58]()

---

## DeepL Translation

The DeepL provider (`src/providers/translation/deepl.ts`) communicates with official DeepL REST APIs (`api-free.deepl.com` or `api.deepl.com`).

- **Plan & Endpoint Selection**: Normalizes API plans (`free` vs `pro`) using `normalizeDeepLApiPlan` and constructs the appropriate endpoint, permitting user-configured proxy overrides [src/providers/translation/deepl.ts:40](), [tests/deepl.test.ts:43-62]().
- **Authentication**: Injects the authorization header using the configured API key: `'Authorization': 'DeepL-Auth-Key ' + current.token[service]` [src/providers/translation/deepl.ts:46]().
- **Language Rules**: Distinguishes target scripts (e.g., `zh-Hans` -> `ZH-HANS`, `zh-TW` -> `ZH-HANT`), converts `fil` to `TL`, and guards against unsupported languages like Kannada (`kn`) and Sinhala (`si`) [src/providers/translation/deepl.ts:28-37]().

Sources: [src/providers/translation/deepl.ts:21-65](), [tests/deepl.test.ts:43-145]()

---

## DeepLX and Endpoint Resolution

DeepLX adapters (`src/providers/translation/deeplx.ts`) bridge requests to community-hosted DeepLX instances.

- **Endpoint Parsing**: `getDeepLXEndpoints` parses comma- and newline-separated URLs, prioritizing proxy URLs and resolving token placeholders [tests/deeplx.test.ts:50-67]().
- **Authentication & Headers**: Supports optional Bearer tokens via `Authorization: Bearer <token>` while keeping tokens out of logged URLs [tests/deeplx.test.ts:132-142]().
- **Sequential Fallback**: Iterates through configured endpoints within an overall timeout budget (20 seconds total, 8 seconds per attempt), collecting failures and safe HTTP classification codes [src/providers/translation/deeplx.ts:142-187]().

Sources: [src/providers/translation/deeplx.ts:142-192](), [tests/deeplx.test.ts:49-153]()

---

## Chinese Translation Providers (Tencent, Hunyuan, Youdao, Xiaoniu)

Regional Chinese machine translation services require specific signature or parameter formats.

- **Tencent & Hunyuan**: Handle cloud API request signing, request body serialization, and target script translation mapping (`zh` vs `zh-TW`, `zh-TR`) [tests/chineseTranslationProviders.test.ts:26-27]().
- **Youdao**: Serializes form-urlencoded payloads (`from`, `to`, `appKey`, `sign`) without silently substituting unlisted language codes [tests/chineseTranslationProviders.test.ts:28]().
- **Xiaoniu (NiuTrans)**: Constructs POST requests with form-urlencoded parameters (`from`, `to`, `apikey`, `src_text`) [src/providers/translation/xiaoniu.ts:35-41](). It explicitly validates that HTTP 200 responses contain valid `tgt_text` rather than failing silently on business error codes [tests/chineseTranslationProviders.test.ts:95-99]().

Sources: [src/providers/translation/xiaoniu.ts:21-53](), [tests/chineseTranslationProviders.test.ts:1-100]()

---

## Free Translation Fallback Chain

For users without private API keys, FluentRead coordinates a free-translation fallback chain waterfall.

```mermaid
graph TD
    Start["Translate Request"] --> MS["Microsoft Translation"]
    MS -- Success --> Return["Return Translated Text"]
    MS -- Failure --> DLX["DeepLX Service Endpoints"]
    DLX -- Success --> Return
    DLX -- Failure --> Google["Google Web RPC & gtx"]
    Google -- Success --> Return
    Google -- Failure --> Err["Throw Aggregated Failure Error"]
```

Sources: [tests/google.test.ts:70-130](), [tests/deeplx.test.ts:87-111](), [tests/chineseTranslationProviders.test.ts:25-30]()

---

## Connection Testing and Error Classification

All machine translation providers participate in connection testing to verify credentials prior to persistence.

- **Validation**: Connection tests require a non-empty string response to prevent false positives from HTTP 200 error pages [tests/connection-test.test.ts:42-53]().
- **Timeouts**: Enforces strict timeouts independent of internal provider limits [tests/connection-test.test.ts:62-80]().
- **Error Formatting**: Human-readable hints categorize failures (e.g., CAPTCHA triggers, missing tokens, network connection failures).

Sources: [docs/reports/translation-languages-20260908.md:1-44](), [tests/google.test.ts:143-162]()

---

# Page: AI / LLM Translation Providers

# AI / LLM Translation Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/translation-engines.md](docs/config/translation-engines.md)
- [docs/en/config/translation-engines.md](docs/en/config/translation-engines.md)
- [docs/guide/features.md](docs/guide/features.md)
- [scripts/run-video-subtitle-fixture-test.cjs](scripts/run-video-subtitle-fixture-test.cjs)
- [scripts/run-video-subtitle-test.cjs](scripts/run-video-subtitle-test.cjs)
- [src/core/config/constants.ts](src/core/config/constants.ts)
- [src/core/config/credentialBinding.ts](src/core/config/credentialBinding.ts)
- [src/features/settings/ui/services/PromptTemplateEditor.vue](src/features/settings/ui/services/PromptTemplateEditor.vue)
- [src/providers/translation/claude.ts](src/providers/translation/claude.ts)
- [src/providers/translation/deepseek.ts](src/providers/translation/deepseek.ts)
- [src/providers/translation/gemini.ts](src/providers/translation/gemini.ts)
- [src/services/translation/templates.ts](src/services/translation/templates.ts)
- [tests/aiSdkEndpoints.test.ts](tests/aiSdkEndpoints.test.ts)
- [tests/aiSdkOpenAICompatible.test.ts](tests/aiSdkOpenAICompatible.test.ts)
- [tests/configTransfer.test.ts](tests/configTransfer.test.ts)
- [tests/credentialBinding.test.ts](tests/credentialBinding.test.ts)
- [tests/customService.test.ts](tests/customService.test.ts)
- [tests/gemini.test.ts](tests/gemini.test.ts)
- [tests/mimo.test.ts](tests/mimo.test.ts)
- [tests/model.test.ts](tests/model.test.ts)
- [tests/template.test.ts](tests/template.test.ts)
- [tests/userscriptPrivacy.test.ts](tests/userscriptPrivacy.test.ts)
- [tests/videoSubtitle.test.ts](tests/videoSubtitle.test.ts)

</details>



This page documents the AI and Large Language Model (LLM) translation providers in FluentRead, covering OpenAI-compatible adapters, Vercel AI SDK integrations (`ai-sdk`), specialized provider handlers (DeepSeek, Claude, Gemini, Tongyi, Zhipu, Azure OpenAI, MiMo, MiniMax, and custom endpoints), prompt engineering with webpage context isolation, model thinking modes, and custom request body merging.

---

## 1. Architecture Overview

The AI translation subsystem transitions raw text and page contexts into structured API payloads via a unified brokering layer. It handles authentication headers, streaming/non-streaming transports, error normalization, and token usage reporting.

### Data Flow: Text to AI Request

The following diagram illustrates how natural language inputs and DOM contexts traverse from the user-facing layer into specific code entities within the services and providers layers.

Title: "AI Translation Request Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["OriginText_DOM"]
        B["PageContext_DOM"]
    end

    subgraph "Code_Entity_Space"
        C["translateText()"]
        D["commonMsgTemplate()"]
        E["buildUserPrompt()"]
        F["mergeCustomBody()"]
        G["translateWithOpenAICompatibleAiSdk()"]
    end

    A --> C
    B --> C
    C --> G
    G --> D
    D --> E
    E --> F
    F --> H["Final_JSON_Payload"]
```
Sources: `src/services/translation/broker.ts`(), `src/services/translation/templates.ts`(), `src/providers/translation/ai-sdk/openai-compatible.ts`()

---

## 2. OpenAI-Compatible Common Adapter

Most modern LLM providers follow the OpenAI Chat Completion REST schema. FluentRead standardizes these requests using centralized message templating and a robust transport wrapper.

### Implementation Details
- **Role Management**: System and user prompt roles are resolved from `config.system_role` and `config.user_role` [src/services/translation/templates.ts]()
- **Model Normalization**: Adapters strip UI-friendly suffixes to pass clean model IDs to provider APIs [src/services/translation/templates.ts]()
- **Custom Body Merging**: Allows injecting custom JSON parameters (such as `temperature`, `top_p`, or reasoning controls) via `mergeCustomBody` [src/services/translation/templates.ts]()
- **Transport Layer**: The `translateWithOpenAICompatibleAiSdk` function manages `runtimeFetch` execution, supporting Bearer authentication headers, custom base endpoints, and proxy overrides [src/providers/translation/ai-sdk/openai-compatible.ts]()

Sources: `src/services/translation/templates.ts`(), `src/providers/translation/ai-sdk/openai-compatible.ts`(), `tests/template.test.ts`()

---

## 3. Provider-Specific Adapters

While standard OpenAI-compatible endpoints cover most models, several providers require dedicated protocol handling for authentication, specialized parameters, or custom request structures.

### MiMo (Xiaomi)
MiMo supports two distinct billing plans mapped in configuration constants:
1. **Pay-As-You-Go (payg)**: Uses unified endpoints like `https://api.xiaomimimo.com/v1/chat/completions` with standard keys [src/core/config/constants.ts](), [tests/mimo.test.ts]()
2. **Token Plan**: Uses region-specific cluster URLs (`token-plan-cn`, `token-plan-sgp`, `token-plan-ams`) with dedicated cluster keys [src/core/config/constants.ts](), [tests/mimo.test.ts]()

### DeepSeek Implementation
DeepSeek integrates specialized support for its reasoning models:
- **Thinking Mode**: Controlled via `config.deepseekThinkingMode` for models like `deepseek-reasoner` [tests/template.test.ts](). The templates `deepseekMsgTemplate` and `deepseekResponsesMsgTemplate` construct the required reasoning payloads [src/services/translation/templates.ts]()
- **API Type**: Adapts dynamically based on `deepseekApiType` [tests/translationBroker.test.ts]()

### Claude (Anthropic)
Claude relies on `claudeMsgTemplate` [src/services/translation/templates.ts]() to format messages into Anthropic's distinct prompt structure, passing `x-api-key` and version headers.

### Gemini (Google)
Gemini formats payloads through `geminiMsgTemplate` [src/services/translation/templates.ts]() using `contents` and `parts` arrays rather than standard OpenAI `messages` blocks [src/services/translation/templates.ts](), handling official `x-goog-api-key` headers or URL-interpolated keys via proxy templates [src/providers/translation/gemini.ts]().

### Tongyi (Alibaba Cloud)
Tongyi utilizes `tongyiMsgTemplate` [src/services/translation/templates.ts]() and supports standard Bailian endpoints as well as token-plan-specific URLs like `tongyiTokenPlanUrl` [src/core/config/constants.ts]().

### Azure OpenAI
Azure OpenAI requires deployment names mapped as model identifiers, along with custom endpoint formatting incorporating resource paths and API versions [tests/aiSdkOpenAICompatible.test.ts]().

Sources: `src/core/config/constants.ts`(), `src/providers/translation/gemini.ts`(), `src/providers/translation/ai-sdk/openai-compatible.ts`(), `src/services/translation/templates.ts`(), `tests/mimo.test.ts`()

---

## 4. Prompt Engineering & Context

FluentRead enriches translation requests by injecting surrounding page context into prompts while protecting against prompt injection attacks.

| Function | Purpose | Implementation Role |
| :--- | :--- | :--- |
| `buildUserPrompt` | Standard translation formatting | Replaces `{{to}}` and `{{origin}}`, appending `<webpage_context>` if available [src/services/translation/templates.ts]() |
| `buildPageSummaryPrompt` | Context summarization | Instructs the model to summarize article headers and content [src/core/translation/prompts.ts]() |
| `buildPageSummarySystemPrompt` | Security guardrails | Defines system persona and warns against untrusted injection vectors [src/core/translation/prompts.ts]() |

### Context Isolation
All webpage context is wrapped inside `<webpage_context>` XML-like tags and explicitly marked as untrusted reference material [src/services/translation/templates.ts](). The system also detects and mitigates context leakage in model outputs [src/core/translation/prompts.ts]().

Sources: `src/services/translation/templates.ts`(), `src/core/translation/prompts.ts`()

---

## 5. Custom Body Merging

Advanced users can extend provider payloads without altering source code using `mergeCustomBody`, which deep-merges a user-defined JSON string into the default request object.

### Data Flow: Config to Custom Payload

The following diagram maps how raw configuration strings are validated and merged with default payloads into executable request objects.

Title: "Provider Resolution and Payload Construction Pipeline"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["User_Custom_JSON_String"]
        B["Default_Payload_Object"]
    end

    subgraph "Code_Entity_Space"
        C["isValidCustomBody()"]
        D["normalizeCustomBodyMapping()"]
        E["mergeCustomBody()"]
        F["translateWithOpenAICompatibleAiSdk()"]
    end

    A --> C
    C -- "Valid" --> D
    D --> E
    B --> E
    E --> F
    F --> G["Executed_HTTP_Request"]
```
Sources: `src/core/config/customBody.ts`(), `src/services/translation/templates.ts`(), `src/providers/translation/ai-sdk/openai-compatible.ts`()

### Validation and Behavior
- **Validation**: `isValidCustomBody` checks that the input is a valid JSON object string (excluding arrays or primitives) [src/core/config/customBody.ts](), [tests/template.test.ts]()
- **Precedence**: User fields override default extension properties (e.g., overriding `max_tokens` or `temperature`) [tests/template.test.ts]()
- **Nesting Support**: Supports deep-merging nested configuration objects like `thinking` modes [tests/template.test.ts]()

Sources: `src/core/config/customBody.ts`(), `tests/template.test.ts`()

---

## 6. Endpoint and Snapshot Management

To guarantee request stability, translation sessions capture immutable configuration snapshots at initialization.

- **Request Snapshots**: `createTranslationProviderConfigSnapshot` captures active tokens, endpoints, and models at session start [src/services/translation/requestSnapshot.ts]()
- **Config Attachment**: `attachTranslationProviderConfig` binds the snapshot to the active request batch, preventing mid-flight settings changes from corrupting in-progress translations [src/services/translation/requestSnapshot.ts]()
- **Custom Endpoints**: Supports custom URLs (such as local Ollama instances running at `http://127.0.0.1:11434/v1/chat/completions`) via `getProviderEndpoint` [src/services/translation/broker.ts]()

Sources: `src/services/translation/requestSnapshot.ts`(), `src/services/translation/broker.ts`()

---

# Page: Chrome Built-in Translator Integration

# Chrome Built-in Translator Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/chrome-translator.md](docs/guide/chrome-translator.md)
- [scripts/testing/run-chrome-translation-ui-test.cjs](scripts/testing/run-chrome-translation-ui-test.cjs)
- [src/app/offscreen/translation.ts](src/app/offscreen/translation.ts)
- [src/features/settings/model/chromeTranslationPreparation.ts](src/features/settings/model/chromeTranslationPreparation.ts)
- [src/platform/browser/chromeTranslationPreparationRequest.ts](src/platform/browser/chromeTranslationPreparationRequest.ts)
- [tests/chromeTranslationPreparation.test.ts](tests/chromeTranslationPreparation.test.ts)
- [tests/chromeTranslationPreparationRequest.test.ts](tests/chromeTranslationPreparationRequest.test.ts)
- [tests/chromeTranslatorLanguageRegression.test.ts](tests/chromeTranslatorLanguageRegression.test.ts)

</details>



This page details the integration of Chrome's built-in Translator and Language Detector APIs into FluentRead. It covers the `chrome-translator` provider, the `ChromeTranslationPreparationRequest` model for managing language pair preparation, the offscreen document bridge for API calls, the settings UI flow for preparing models, and the associated UI tests.

## Chrome Translation API Path

FluentRead leverages Chrome's native translation capabilities through the `chrome-translator` provider. This provider acts as an adapter for the Chrome Translation API and Language Detector API, enabling on-device language identification and translation. Since these APIs require a `Window` context, they cannot be directly called from the extension's service worker. Instead, an offscreen document is used as a bridge to execute these operations.

The translation function returned by `createChromeTranslator` handles incoming requests by checking browser capabilities, building payloads via `buildChromeOffscreenTranslationData`, and invoking the offscreen client via `offscreenClient.send` [tests/chromeTranslatorLanguageRegression.test.ts:22-26]().

```mermaid
graph TD
    A["Translation Request"] --> B["createChromeTranslator"];
    B --> C["Browser Capabilities Check"];
    C -- "false" --> D["Error: Browser not supported"];
    C -- "true" --> E["buildChromeOffscreenTranslationData"];
    E --> F["OffscreenClient.send"];
    F -- "CHROME_TRANSLATE_OFFSCREEN" --> G["Offscreen Document Bridge"];
    G --> H["Chrome Translation API"];
    H -- "Result / Error" --> F;
    F --> I["Process Response"];
    I -- "preparation-required" --> J["Save Preparation Request"];
    I -- "success" --> K["Return Translated Text"];
    I -- "error" --> L["Throw Translation Error"];
```
**Diagram: Chrome Translator Provider Flow**

Sources:
* [tests/chromeTranslatorLanguageRegression.test.ts:22-26]()

## Preparation Request Model

The `ChromeTranslationPreparationRequest` [src/platform/browser/chromeTranslationPreparationRequest.ts:18-21]() interface defines the structure for storing language pairs that need preparation by the Chrome built-in translator. This model is crucial for managing the state of language model downloads and readiness across different contexts within the extension.

The `createChromeTranslationPreparationStore` function [src/platform/browser/chromeTranslationPreparationRequest.ts:83-153]() provides methods to `get`, `set`, `clear`, and `subscribe` to these preparation requests. It uses `browser.storage.session` [src/platform/browser/chromeTranslationPreparationRequest.ts:77-77]() to persist these requests temporarily. Each language pair is stored with a unique key, and the system prioritizes the most recently updated request [src/platform/browser/chromeTranslationPreparationRequest.ts:58-72]().

Key functions:
*   `isValidLanguageCode(value)` [src/platform/browser/chromeTranslationPreparationRequest.ts:31-33](): Validates language codes.
*   `canonicalLanguage(value)` [src/platform/browser/chromeTranslationPreparationRequest.ts:35-38](): Normalizes language codes (e.g., `zh-CN` to `zh`).
*   `parseRequest(value)` [src/platform/browser/chromeTranslationPreparationRequest.ts:40-48](): Parses and validates a `ChromeTranslationPreparationRequest` object.
*   `requestStorageKey(request)` [src/platform/browser/chromeTranslationPreparationRequest.ts:50-52](): Generates a unique storage key for a language pair.
*   `latestRequest(values)` [src/platform/browser/chromeTranslationPreparationRequest.ts:58-72](): Retrieves the most recently updated preparation request from storage.

```mermaid
graph TD
    A["User Action: Prepare Translation"] --> B["createChromeTranslationPreparationStore"];
    B -- "set(request)" --> C["browser.storage.session"];
    C -- "Key: fluentread.chromeTranslationPreparation.source:target" --> D["Stored Request: {sourceLanguage, targetLanguage, updatedAt}"];
    B -- "get()" --> C;
    C -- "All stored requests" --> E["latestRequest"];
    E -- "Most recent valid request" --> F["Return ChromeTranslationPreparationRequest"];
    B -- "clear(request?)" --> C;
    C -- "Remove specific or all preparation keys" --> G["Storage Updated"];
    C -- "onChanged event" --> H["subscribe(listener)"];
    H -- "Notifies listeners of changes" --> I["UI/Background Update"];
```
**Diagram: Chrome Translation Preparation Storage**

Sources:
* [src/platform/browser/chromeTranslationPreparationRequest.ts:18-21]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:31-33]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:35-38]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:40-48]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:50-52]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:58-72]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:83-153]()
* [src/platform/browser/chromeTranslationPreparationRequest.ts:77-77]()

## Offscreen Translation Bridge

The Chrome Translation API and Language Detector API are `Window`-bound, meaning they cannot be directly accessed from the extension's service worker. To overcome this, FluentRead uses an offscreen document (`src/app/offscreen/translation.ts`) as a bridge.

The `src/app/offscreen/translation.ts` module encapsulates the logic for interacting with the Chrome Translation API within the offscreen context. It defines the `ChromeTranslationEnvironment` [src/app/offscreen/translation.ts:14-27]() interface, which represents the minimal capabilities exposed by the Chrome API.

Key responsibilities of the offscreen document:
*   **Request Parsing**: `parseChromeTranslationRequest(value)` [src/app/offscreen/translation.ts:96-112]() validates and parses incoming translation requests.
*   **Language Code Mapping**: `mapChromeLanguageCode(language)` [src/app/offscreen/translation.ts:124-127]() normalizes language codes to Chrome's expected format.
*   **Language Detection**: `detectLanguageByScript(text)` [src/app/offscreen/translation.ts:135-143]() and `detectedLanguageFrom(value, requireConfidence)` [src/app/offscreen/translation.ts:145-158]() handle language identification.
*   **API Interaction**: It directly calls `Translator.create` and `LanguageDetector.create` [src/app/offscreen/translation.ts:16-25]() to instantiate and use the Chrome APIs.
*   **Error Handling**: It provides structured error reporting, including `ChromePreparationRequiredError` [src/app/offscreen/translation.ts:166-176]() for specific preparation issues.

```mermaid
graph TD
    A["Service Worker"] --> B["chromeOffscreenClient.send"];
    B -- "CHROME_TRANSLATE_OFFSCREEN message" --> C["Offscreen Document"];
    C --> D["parseChromeTranslationRequest"];
    D --> E["mapChromeLanguageCode"];
    E --> F["LanguageDetector.create / Translator.create"];
    F -- "Model Creation / Download" --> G["Chrome Built-in API"];
    G -- "detect / translate" --> H["Chrome Built-in API"];
    H -- "Result / Error" --> I["Offscreen Document"];
    I -- "ChromeTranslationOffscreenResponse" --> B;
    B --> J["Service Worker: Process Response"];
```
**Diagram: Offscreen Document as Chrome Translation Bridge**

Sources:
* [src/app/offscreen/translation.ts:14-27]()
* [src/app/offscreen/translation.ts:96-112]()
* [src/app/offscreen/translation.ts:124-127]()
* [src/app/offscreen/translation.ts:135-143]()
* [src/app/offscreen/translation.ts:145-158]()
* [src/app/offscreen/translation.ts:16-25]()
* [src/app/offscreen/translation.ts:166-176]()

## Settings Preparation Flow

The settings page provides an interface to initiate the download and preparation of Chrome's built-in translation models [docs/guide/chrome-translator.md:5-10]().

The flow involves:
1.  **Language Pair Determination**: Based on the user's configured source and target languages, or a default pair if "auto" is selected, a preparation pair is constructed [src/features/settings/model/chromeTranslationPreparation.ts:14-18]().
2.  **API Availability Check**: It verifies the availability of `LanguageDetector` and `Translator` APIs in the current environment [src/features/settings/model/chromeTranslationPreparation.ts:55-64]().
3.  **Model Creation**: It attempts to create instances of `LanguageDetector` and `Translator` using `create` methods, which might trigger model downloads with progress monitoring [src/features/settings/model/chromeTranslationPreparation.ts:33-43]().
4.  **Self-Test**: A deterministic self-test is performed where the `LanguageDetector` detects source language and `Translator` translates sample text [src/features/settings/model/chromeTranslationPreparation.ts:28-31]().
5.  **Status Reporting**: Real-time updates on the preparation phase (initializing, downloading, verifying) and progress are emitted [src/features/settings/model/chromeTranslationPreparation.ts:20-26]().
6.  **Error Handling**: Specific `ChromeTranslationPreparationError` [src/features/settings/model/chromeTranslationPreparation.ts:93-102]() codes indicate issues like `api-unavailable`, `user-activation-required`, `model-unavailable`, or `detection-mismatch`.

The `CHROME_TRANSLATION_PREPARATION_LANGUAGES` [src/features/settings/model/chromeTranslationPreparation.ts:105-126]() array lists officially supported languages, and `getChromeTranslationPreparationLanguageLabel` [src/features/settings/model/chromeTranslationPreparation.ts:129-140]() handles localization of language names.

Sources:
* [docs/guide/chrome-translator.md:5-10]()
* [src/features/settings/model/chromeTranslationPreparation.ts:14-18]()
* [src/features/settings/model/chromeTranslationPreparation.ts:20-26]()
* [src/features/settings/model/chromeTranslationPreparation.ts:28-31]()
* [src/features/settings/model/chromeTranslationPreparation.ts:33-43]()
* [src/features/settings/model/chromeTranslationPreparation.ts:55-64]()
* [src/features/settings/model/chromeTranslationPreparation.ts:93-102]()
* [src/features/settings/model/chromeTranslationPreparation.ts:105-126]()
* [src/features/settings/model/chromeTranslationPreparation.ts:129-140]()

## UI Test Automation

A dedicated UI test script, `scripts/testing/run-chrome-translation-ui-test.cjs`, verifies the Chrome built-in translation preparation UI and model functionality.

This script performs the following actions:
1.  **Launches a Chrome instance**: Uses Playwright to launch Chrome with the FluentRead extension loaded [scripts/testing/run-chrome-translation-ui-test.cjs:34-40]().
2.  **Navigates to Settings**: Opens the extension's options page [scripts/testing/run-chrome-translation-ui-test.cjs:49-50]().
3.  **Configures Translation**: Programmatically updates configuration to use Chrome Translator [scripts/testing/run-chrome-translation-ui-test.cjs:51-55]().
4.  **UI Interaction**: Interacts with preparation buttons and checks status elements [scripts/testing/run-chrome-translation-ui-test.cjs:57-64]().
5.  **Native API Probing**: Injects probes into `Translator` and `LanguageDetector` APIs to monitor creation calls and activation status [scripts/testing/run-chrome-translation-ui-test.cjs:74-85]().
6.  **Offscreen Verification**: Sends a `testTranslationService` message to verify offscreen document integration [scripts/testing/run-chrome-translation-ui-test.cjs:97-102]().
7.  **Reporting**: Captures screenshots and writes execution reports [scripts/testing/run-chrome-translation-ui-test.cjs:24-25]().

Sources:
* [scripts/testing/run-chrome-translation-ui-test.cjs:24-25]()
* [scripts/testing/run-chrome-translation-ui-test.cjs:34-40]()
* [scripts/testing/run-chrome-translation-ui-test.cjs:49-55]()
* [scripts/testing/run-chrome-translation-ui-test.cjs:57-64]()
* [scripts/testing/run-chrome-translation-ui-test.cjs:74-85]()
* [scripts/testing/run-chrome-translation-ui-test.cjs:97-102]()

---

# Page: Service Catalog, Validation and Usage

# Service Catalog, Validation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/model-usage.md](docs/en/guide/model-usage.md)
- [docs/guide/model-usage.md](docs/guide/model-usage.md)
- [scripts/testing/analyze-bundle-size.mjs](scripts/testing/analyze-bundle-size.mjs)
- [scripts/testing/run-model-usage-ui-test.cjs](scripts/testing/run-model-usage-ui-test.cjs)
- [src/app/background/handlers/modelUsage.ts](src/app/background/handlers/modelUsage.ts)
- [src/features/model-usage/ui/ModelUsageDashboard.vue](src/features/model-usage/ui/ModelUsageDashboard.vue)
- [src/features/model-usage/ui/model-usage-dashboard.css](src/features/model-usage/ui/model-usage-dashboard.css)
- [src/features/settings/ui/services/ServiceCatalog.vue](src/features/settings/ui/services/ServiceCatalog.vue)
- [src/features/settings/ui/services/ServiceConfiguration.vue](src/features/settings/ui/services/ServiceConfiguration.vue)
- [src/platform/storage/modelUsageRepository.ts](src/platform/storage/modelUsageRepository.ts)
- [src/providers/translation/usage.ts](src/providers/translation/usage.ts)
- [src/providers/translation/youdao.ts](src/providers/translation/youdao.ts)
- [src/providers/translation/zhipu.ts](src/providers/translation/zhipu.ts)
- [src/services/harness/modelGateway.ts](src/services/harness/modelGateway.ts)
- [src/services/model-usage/aggregation.ts](src/services/model-usage/aggregation.ts)
- [src/services/model-usage/types.ts](src/services/model-usage/types.ts)
- [src/services/translation/cache.ts](src/services/translation/cache.ts)
- [src/ui/view-model/serviceCatalog.ts](src/ui/view-model/serviceCatalog.ts)
- [tests/modelUsageAggregation.test.ts](tests/modelUsageAggregation.test.ts)
- [tests/modelUsageHandler.test.ts](tests/modelUsageHandler.test.ts)
- [tests/modelUsageRepository.test.ts](tests/modelUsageRepository.test.ts)
- [tests/serviceCatalog.test.ts](tests/serviceCatalog.test.ts)

</details>



This section details the registry, validation logic, and connection testing infrastructure that governs how FluentRead interacts with translation providers. It covers the categorization of services, the resolution of AI models, and the gatekeeping mechanisms that ensure a service is correctly configured before a translation request is dispatched. It also introduces the Model Usage Dashboard, which provides insights into the usage and telemetry of configured translation services.

## Service Catalog View-Model

The service catalog view-model (`src/ui/view-model/serviceCatalog.ts`) is responsible for transforming raw service options into a structured format suitable for display in the options and popup interfaces, particularly within `ServiceCatalog.vue`. It provides deterministic functions for grouping, filtering, cleaning labels, and resolving public service websites.

### Service Grouping and Sections
The `ServiceCatalog.vue` component [src/features/settings/ui/services/ServiceCatalog.vue:7-133]() displays translation services in a hierarchical arrangement. This structure is built using `buildServiceGroups` and `buildServiceSections` [src/ui/view-model/serviceCatalog.ts:119-169]().

*   `buildServiceGroups(options: ServiceOption[])`: Processes a flat array of `ServiceOption` items and groups them according to `disabled` separator options acting as category dividers [src/ui/view-model/serviceCatalog.ts:120-139]().
*   `buildServiceSections(options: ServiceOption[])`: Organizes the groups into typed sections. For AI services, it partitions items into model providers (`ai-providers`) and aggregated platforms (`ai-platforms`) [src/ui/view-model/serviceCatalog.ts:141-169]().

### Service Filtering and Search
Users can search for translation engines through the keyword input in `ServiceCatalog.vue` [src/features/settings/ui/services/ServiceCatalog.vue:18-19](). The `filterServiceSections` function [src/ui/view-model/serviceCatalog.ts:171-188]() applies case-insensitive keyword matching against service labels, values, and descriptions [src/ui/view-model/serviceCatalog.ts:181-183]().

### Service Website Resolution
The `getServiceWebsite` helper [src/ui/view-model/serviceCatalog.ts:56-84]() exposes public URLs or setup guides for built-in services. For custom OpenAI-compatible endpoints, it safely isolates the URL origin, stripping query parameters, credentials, and paths [src/ui/view-model/serviceCatalog.ts:60-73]().

```mermaid
graph TD
    subgraph "UI Layer"
        SCV[("ServiceCatalog.vue")]
        Search[("Search Input")]
    end

    subgraph "View-Model Layer (src/ui/view-model/serviceCatalog.ts)"
        BSG["buildServiceGroups()"]
        BSS["buildServiceSections()"]
        FSG["filterServiceGroups()"]
        FSS["filterServiceSections()"]
        GSW["getServiceWebsite()"]
    end

    subgraph "Core Config (src/core/config/catalog.ts)"
        SO["ServiceOption[]"]
        Services["services"]
        CustomOpenAI["isCustomOpenAIProviderId()"]
    end

    SCV -- "Renders" --> BSG
    SCV -- "Renders" --> BSS
    Search -- "Updates query" --> FSG
    Search -- "Updates query" --> FSS
    SCV -- "Opens link" --> GSW

    BSG -- "Processes" --> SO
    BSS -- "Processes" --> SO
    FSG -- "Filters" --> BSG
    FSS -- "Filters" --> BSS
    GSW -- "Looks up" --> Services
    GSW -- "Checks" --> CustomOpenAI
```
**Diagram: Service Catalog View-Model Data Flow**
Sources: [src/features/settings/ui/services/ServiceCatalog.vue:7-133](), [src/ui/view-model/serviceCatalog.ts:56-188](), [tests/serviceCatalog.test.ts:24-101]()

---

## Credential Binding and Validation

Before initiating translation workflows, the system performs precondition checks to prevent runtime failures due to unconfigured tokens or incompatible options.

### Validation Flow and Constraints
Validation checks ensure that active translation configurations possess the necessary fields before requests are dispatched. 

```mermaid
graph TD
    subgraph "Natural Language Requirements"
        R1["Require API Token"]
        R2["Require Model Identifier"]
        R3["Require Bilingual Display Mode"]
    end

    subgraph "Code Entity Space (src/core/config/catalog.ts)"
        V1["servicesType.isUseToken(service)"]
        V2["servicesType.isUseModel(service)"]
    end

    subgraph "Gatekeeper (src/app/translation/check.ts)"
        V4["checkConfig()"]
        V5["config.display === 0"]
    end

    R1 --> V1
    R2 --> V2
    V1 --> V4
    V2 --> V4
    R3 --> V5
    V5 --> V4
    
    style V4 stroke-width:4px
```
**Diagram: Natural Language Space to Code Entity Space - Validation Requirements**
Sources: [src/app/translation/check.ts:13-37](), [src/core/config/catalog.ts:190-210](), [tests/configValidation.test.ts:34-63]()

Sources: [src/app/translation/check.ts:1-37](), [src/core/config/catalog.ts:190-210]()

---

## Model Resolution and Migration

For LLM providers, the translation pipeline resolves model strings dynamically using `resolveConfiguredModel` [src/services/translation/broker.ts:81-90](). If a custom model choice is active, the system reads from the `customModel` property; otherwise, it uses the selected catalog default. Migration rules in `normalizeConfig` [src/core/config/model.ts:15]() ensure legacy configuration structures map safely onto current schema versions.

Sources: [src/core/config/model.ts:15](), [src/services/translation/broker.ts:81-90]()

---

## Connection Testing

The settings interface permits live connection validation via `runTranslationServiceConnectionTest`. This sends a minimal probing request (`CONNECTION_TEST_ORIGIN`) while bypassing caching to verify network transport and API tokens [tests/connection-test.test.ts:14-49]().

```mermaid
sequenceDiagram
    participant UI as "ServiceConfiguration.vue"
    participant CT as "connectionTest.ts"
    participant REG as "registry.ts"
    participant AD as "Service Adapter"
    participant API as "Provider API"
    participant MUR as "ModelUsageRepository"

    UI->>CT: runTranslationServiceConnectionTest(service)
    CT->>REG: translationProviderRegistry[service]
    REG-->>CT: adapterFunction
    CT->>AD: adapterFunction({ origin, useCache: false, abortSignal })
    AD->>API: fetch(url, { headers, body })
    API-->>AD: 200 OK / Error Status
    AD-->>CT: Translated Text or Error
    CT->>MUR: recordMany(ModelUsageEvent)
    MUR-->>CT: (persisted)
    CT-->>UI: Result / Formatted Error Message
```
**Diagram: Connection Test Execution Sequence**
Sources: [src/providers/translation/registry.ts:32-62](), [tests/connection-test.test.ts:14-168]()

Sources: [src/providers/translation/registry.ts:32-62](), [tests/connection-test.test.ts:1-168]()

---

## Model Usage Dashboard and Aggregation

The `ModelUsageDashboard.vue` component [src/features/model-usage/ui/ModelUsageDashboard.vue:7-144]() presents observable token statistics, request success ratios, and speed benchmarks derived from local storage.

### Aggregation Pipeline
Events are aggregated in memory through functions defined in `src/services/model-usage/aggregation.ts`. The `aggregateModelUsageTotals` function calculates token totals, speed metrics (`requestOutputTokensPerSecond`), and cache hit rates across defined time windows [src/services/model-usage/aggregation.ts:147-183]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["User views Token Usage / Output Speed"]
        N2["User filters by time range or model"]
    end

    subgraph "Code Entity Space (src/services/model-usage/aggregation.ts)"
        A1["aggregateModelUsageTotals()"]
        A2["requestOutputTokensPerSecond()"]
        A3["normalizeModelUsageFilter()"]
    end

    subgraph "Data Persistence (src/platform/storage/modelUsageRepository.ts)"
        DB[("IndexedDB: FluentReadModelUsage")]
    end

    N2 --> A3
    A3 --> DB
    DB --> A1
    A1 --> A2
    A1 --> N1
```
**Diagram: Natural Language Space to Code Entity Space - Model Usage Telemetry**
Sources: [src/services/model-usage/aggregation.ts:88-183](), [src/platform/storage/modelUsageRepository.ts:18-38](), [src/features/model-usage/ui/ModelUsageDashboard.vue:7-144]()

Sources: [src/features/model-usage/ui/ModelUsageDashboard.vue:1-144](), [src/services/model-usage/aggregation.ts:1-374](), [src/platform/storage/modelUsageRepository.ts:1-390]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/image-translation.md](docs/en/guide/image-translation.md)
- [docs/guide/image-translation.md](docs/guide/image-translation.md)
- [scripts/run-kofi-tooltip-test.cjs](scripts/run-kofi-tooltip-test.cjs)
- [src/app/background/configMessageHandlers.ts](src/app/background/configMessageHandlers.ts)
- [src/app/content/pageLifecycle.ts](src/app/content/pageLifecycle.ts)
- [src/app/content/qqMailFrameRuntime.ts](src/app/content/qqMailFrameRuntime.ts)
- [src/core/config/model.ts](src/core/config/model.ts)
- [src/core/config/scheduling.ts](src/core/config/scheduling.ts)
- [src/features/image-translation/content/controls.ts](src/features/image-translation/content/controls.ts)
- [src/platform/shadow-ui/pageBridgeCore.ts](src/platform/shadow-ui/pageBridgeCore.ts)
- [src/services/config/store.ts](src/services/config/store.ts)
- [src/services/translation/legacyPageCache.ts](src/services/translation/legacyPageCache.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/configDomainBoundaries.test.ts](tests/configDomainBoundaries.test.ts)
- [tests/imageTranslationFlow.test.ts](tests/imageTranslationFlow.test.ts)
- [tests/mainWorldBridgeCore.test.ts](tests/mainWorldBridgeCore.test.ts)
- [tests/translateQueue.test.ts](tests/translateQueue.test.ts)

</details>



The configuration system in FluentRead is a centralized infrastructure responsible for managing user preferences, service credentials, and UI states across multiple browser execution contexts (background, content scripts, popup, options, and offscreen). It ensures that settings are normalized, persisted safely, and synchronized in real-time when changes occur in any context.

The system is built around a unified `Config` class and a reactive persistence layer that handles complex scenarios like storage revision echo suppression, asynchronous write queuing, and credential encryption.

## High-Level Architecture

The configuration lifecycle follows a reactive flow where the "Source of Truth" resides in `browser.storage.local` (for public settings) and a specialized IndexedDB/Session storage (for credentials). Runtime access is provided through a shared, reactive `config` object.

### Configuration Data Flow and Context Synchronization
```mermaid
graph TD
    subgraph "Storage Layer (Persistence)"
        ST["browser.storage.local"]
        IDB["IndexedDB (AES-GCM)"]
        SS["storage.session"]
    end

    subgraph "Background Context"
        BC["config.ts (Background)"]
        BS["Storage Watcher"]
    end

    subgraph "Content Script Context"
        CC["config.ts (Content)"]
        CS["Storage Watcher"]
    end

    subgraph "UI Context (Popup/Options)"
        UC["config.ts (UI)"]
        US["Vue Reactive State"]
    end

    ST -- "Initial Load" --> BC
    IDB -- "Decrypted Credentials" --> BC
    ST -- "Initial Load" --> CC
    ST -- "Initial Load" --> UC
    SS -- "Session Hydration" --> UC

    BC -- "saveConfig()" --> ST
    BC -- "Encrypted Write" --> IDB
    UC -- "saveConfig() Request" --> BC

    ST -- "onChanged Event" --> BS
    ST -- "onChanged Event" --> CS
    ST -- "onChanged Event" --> US

    BS -- "Object.assign" --> BC
    CS -- "Object.assign" --> CC
    US -- "Object.assign" --> UC
```
Sources: [tests/config.test.ts:89-137](), [tests/config.test.ts:139-171](), [wxt.config.ts:46-52]()

## Key Components

### 1. Data Model and Normalization
The `Config` class defines every tunable parameter, from translation services to UI behavior. A normalization pipeline ensures that legacy data structures or malformed values are migrated to the current schema.

*   **Config Class**: The central data model for all user preferences and settings [src/core/config/model.ts:153-174]().
*   **Normalization Pipeline**: The `normalizeConfig` function [src/core/config/model.ts:3]() ensures values are within valid bounds (e.g., translation counts are safe integers) and handles schema migrations.
*   **Service Catalog**: `src/core/config/catalog.ts` defines available translation services, models, and their capabilities.
*   **Interface Appearance Normalizers**: Functions like `normalizeInterfaceSkin` and `normalizePopupModuleOrder` [src/core/config/model.ts:60-70]() ensure UI-related configurations are consistent.

For details on the specific fields and migration logic, see [Config Data Model and Normalization](#5.1).

Sources: [src/core/config/model.ts:11-12](), [src/core/config/catalog.ts:14-14](), [src/core/config/model.ts:153-174](), [src/core/config/model.ts:60-70]()

### 2. Persistence and Synchronization
The system provides a promise-based interface (`configReady`) to ensure components only read settings after hydration. It manages a `writeQueue` to prevent race conditions and utilizes `storage.session` for sensitive credentials.

*   **`src/services/config/store.ts`**: This module coordinates the reading, subscribing, saving, and concurrent persistence of configuration, credentials, and history in the background. [src/services/config/store.ts:2-6]()
*   **Revision Tracking**: Uses `__fluentConfigRevision` [src/services/config/store.ts:50]() to distinguish between local writes and external storage updates, preventing infinite loops.
*   **Credential Security**: API keys are handled via `sanitizeConfigCredentials` [src/core/config/credentials:23]() and can be persisted to an encrypted IndexedDB or kept in volatile session storage. [scripts/run-firefox-config-persistence.mjs:124-171]()
*   **Context Isolation**: Content scripts and unprivileged pages must request the background script to perform saves via the configuration protocol. [src/app/background/handlers/configPersistence.ts:1-5]()

For details on the persistence implementation and the history subsystem, see [Config Persistence and Synchronization](#5.2).

Sources: [src/services/config/store.ts:2-6](), [src/services/config/store.ts:50](), [src/core/config/credentials:23](), [scripts/run-firefox-config-persistence.mjs:124-171](), [src/app/background/handlers/configPersistence.ts:1-5]()

### 3. History, Diff, Backup and Transfer
The configuration system includes mechanisms for tracking changes, generating diffs, and managing backups.

*   **Undo/Redo History**: A history stack allows users to revert configuration changes.
*   **Configuration Diffing**: `buildConfigDiff` [src/core/config/diff:4]() generates structured differences between two configurations, masking sensitive credentials.
*   **Auto-Backup**: The system can automatically back up configuration states.
*   **Export/Import**: Functionality to transfer configurations between installations, with credential previews.

For details on these features, see [Config History, Diff, Backup and Transfer](#5.3).

Sources: [src/core/config/diff:4](), [src/core/config/diff:7-8]()

## System Entity Mapping

The following diagram maps high-level configuration concepts to the specific entities in the codebase.

### Configuration System Code Mapping
```mermaid
classDiagram
    direction LR
    class "User Preferences" as UP {
        +Config class
        +defaultConfig
        +normalizeConfig()
    }
    class "Persistence Engine" as PE {
        +configReady
        +subscribeConfig()
        +saveConfig()
        +configStorage
    }
    class "UI Components" as UI {
        +SettingsSections.vue
        +ServiceCatalog.vue
        +SettingsItem.vue
    }
    class "Background Handlers" as BH {
        +configPersistence.ts
        +createConfigPersistenceHandler()
    }
    class "History & Diff" as HD {
        +buildConfigDiff()
        +ConfigHistoryState
    }

    UP --|> PE : "Managed by"
    PE --|> BH : "Persisted via"
    UI --|> UP : "Binds to"
    UP --|> HD : "Tracked by"
    BH --|> PE : "Calls"
```
Sources: [src/core/config/model.ts:153-174](), [src/core/config/model.ts:3](), [src/services/config/store.ts:122](), [src/services/config/store.ts:70](), [src/services/config/store.ts:75](), [src/platform/storage/configStorageRuntime.ts:1](), [src/features/settings/ui/SettingsSections.vue:7-118](), [src/app/background/handlers/configPersistence.ts:1-5](), [src/app/background/handlers/configPersistence.ts:43](), [src/core/config/diff.ts:4](), [src/services/config/store.ts:42]()

## Summary of Configuration Scopes

| Feature Area | Key Config Fields | UI Component | Logic File |
| :--- | :--- | :--- | :--- |
| **General Settings** | `on`, `uiLanguage`, `theme`, `service` | `SettingsSections.vue` | `model.ts` |
| **Translation Services** | `token`, `model`, `customOpenAIProviders` | `ServiceCatalog.vue` | `catalog.ts`, `credentials.ts`, `customOpenAI.ts` |
| **Interface Appearance** | `interfaceSkin`, `interfaceVisibility`, `popupModuleOrder` | `SettingsSections.vue` | `interfaceAppearance.ts` |
| **Site Rules** | `autoTranslate`, `alwaysTranslateDomains`, `disabledExtensionDomains` | `SettingsSections.vue` | `site-rules/domain.ts` |
| **Video Subtitles** | `videoTranslationEnabled`, `videoService`, `videoSubtitleDisplayMode` | `SettingsSections.vue` | `model.ts` |
| **Advanced Settings** | `translationCacheMaxBytes`, `maxConcurrentTranslations` | `SettingsSections.vue` | `translationCache.ts`, `scheduling.ts` |
| **Data Management** | (Implicit via actions) | `SettingsSections.vue` | `history.ts`, `transfer.ts` |

Sources: [src/features/settings/ui/SettingsSections.vue:7-118](), [src/core/config/model.ts:153-174](), [src/core/config/catalog.ts:14-14](), [src/core/config/credentials:23](), [src/core/config/customOpenAI.ts:23](), [src/core/config/interfaceAppearance.ts:60-70](), [src/core/site-rules/domain.ts:77-79](), [src/core/config/translationCache.ts:35](), [src/core/config/scheduling.ts:81-85](), [src/services/config/history.ts:30-43](), [src/core/config/transfer.ts:13-14]()

## Sub-Pages
*   [Config Data Model and Normalization](#5.1) — Config class fields, normalizeConfig pipeline, model migration map, catalog.ts, scheduling limits, custom OpenAI provider sanitization, interface appearance normalizers, domain boundary tests.
*   [Config Persistence and Synchronization](#5.2) — services/config/store.ts, configReady/subscribeConfig, background configPersistence handlers, storage broadcast and revision echo suppression, encrypted configStorage, Firefox persistence RDP script.
*   [Config History, Diff, Backup and Transfer](#5.3) — Undo/redo history stack, buildConfigDiff change groups with credential masking, auto-backup runtime, local data management UI, export/import transfer and credential previews.

---

# Page: Config Data Model and Normalization

# Config Data Model and Normalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/image-translation.md](docs/en/guide/image-translation.md)
- [docs/guide/features.md](docs/guide/features.md)
- [docs/guide/image-translation.md](docs/guide/image-translation.md)
- [docs/writing-assistant.md](docs/writing-assistant.md)
- [scripts/run-kofi-tooltip-test.cjs](scripts/run-kofi-tooltip-test.cjs)
- [scripts/run-video-subtitle-fixture-test.cjs](scripts/run-video-subtitle-fixture-test.cjs)
- [scripts/run-video-subtitle-test.cjs](scripts/run-video-subtitle-test.cjs)
- [scripts/testing/run-writing-assistant-test.cjs](scripts/testing/run-writing-assistant-test.cjs)
- [src/core/config/catalog.ts](src/core/config/catalog.ts)
- [src/core/config/model.ts](src/core/config/model.ts)
- [src/core/config/scheduling.ts](src/core/config/scheduling.ts)
- [src/core/config/writing.ts](src/core/config/writing.ts)
- [src/features/image-translation/content/controls.ts](src/features/image-translation/content/controls.ts)
- [src/features/settings/ui/WritingSettings.vue](src/features/settings/ui/WritingSettings.vue)
- [src/features/settings/ui/services/PromptTemplateEditor.vue](src/features/settings/ui/services/PromptTemplateEditor.vue)
- [src/features/writing-assistant/ui/WritingPanel.vue](src/features/writing-assistant/ui/WritingPanel.vue)
- [src/services/translation/templates.ts](src/services/translation/templates.ts)
- [src/services/writing/runtime.ts](src/services/writing/runtime.ts)
- [tests/configDomainBoundaries.test.ts](tests/configDomainBoundaries.test.ts)
- [tests/imageTranslationFlow.test.ts](tests/imageTranslationFlow.test.ts)
- [tests/model.test.ts](tests/model.test.ts)
- [tests/template.test.ts](tests/template.test.ts)
- [tests/translateQueue.test.ts](tests/translateQueue.test.ts)
- [tests/translationLanguage.test.ts](tests/translationLanguage.test.ts)
- [tests/videoSubtitle.test.ts](tests/videoSubtitle.test.ts)
- [tests/writingCore.test.ts](tests/writingCore.test.ts)
- [tests/writingRuntime.test.ts](tests/writingRuntime.test.ts)

</details>



## Purpose and Scope

This page documents the configuration data model, normalization pipeline, service catalog, scheduling limits, custom OpenAI sanitization, and domain boundary validation rules in FluentRead. The configuration system governs extension behavior across background service workers, content scripts, options, and popups.

---

## The Config Class and Fields

The `Config` class is the root data structure for application state, defining schemas for persistent settings, credentials, model selections, feature flags, and UI states.

### Key Data Fields

| Category | Fields | Description |
| :--- | :--- | :--- |
| **Core State** | `on`, `autoTranslate`, `from`, `to` | Basic translation toggles and language selections [src/core/config/model.ts]() |
| **Service Selection** | `service`, `videoService`, `documentService` | Active translation providers for page, video, and document modules [src/core/config/model.ts]() |
| **Credentials** | `token`, `key`, `ak`, `sk`, `appid` | API keys and secrets stored as service-to-key maps (`IMapping`) [src/core/config/model.ts]() |
| **Model Management** | `model`, `customModel` | Selected model IDs and user-defined custom model overrides [src/core/config/catalog.ts]() |
| **AI Specific** | `system_role`, `user_role`, `customBody` | Prompt templates and raw JSON request body overrides for LLMs [src/core/config/model.ts]() |
| **UI/UX States** | `theme`, `animations`, `floatingBallPosition` | Visual preferences, skins, and layout settings [src/core/config/interfaceAppearance.ts]() |
| **Feature Flags** | `videoTranslationEnabled`, `disableImageTranslator`, `vocabularyBookEnabled` | Toggles for specialized feature slices [src/core/config/model.ts]() |

Sources:
- [src/core/config/model.ts]() (Config class and field definitions)
- [src/core/config/catalog.ts]() (Service and model mappings)

---

## Data Normalization Pipeline

The `normalizeConfig` function acts as the system gatekeeper. It processes raw objects from storage or imports to ensure type safety, migrate legacy settings, and prune invalid values.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawInput["RawStorageOrImportObject"]
        LegacyConfig["LegacyConfigVersion"]
    end

    subgraph "CodeEntitySpace"
        NC["normalizeConfig()"]
        MC["ConfigClassInstance"]
        NCM["normalizeCustomBodyMapping()"]
        NVSF["normalizeVideoSubtitleFontSize()"]
        NCOAP["normalizeCustomOpenAIProviders()"]
        NIF["normalizeInterfaceSkin()"]
        NSCH["normalizeMaxConcurrentTranslations()"]
    end

    RawInput --> NC
    LegacyConfig --> NC
    
    NC --> NCM
    NC --> NVSF
    NC --> NCOAP
    NC --> NIF
    NC --> NSCH
    NC --> MC
    
    style NC stroke-width:2px
```

### Key Normalization Functions
- **`normalizeConfig(value: unknown)`**: Iterates through all config keys, applying validation for models, roles, and service lists while cleaning up retired flags like `xGrokAutoTranslateEnabled` [src/core/config/model.ts](), [tests/model.test.ts]().
- **`normalizeCustomBodyMapping`**: Validates custom JSON payload overrides for AI services [src/core/config/customBody.ts]() via `mergeCustomBody`.
- **`normalizeVideoSubtitleFontSize`**: Constrains video subtitle font scaling between 80% and 160% in steps of 10 [src/core/config/model.ts]().
- **`normalizeCustomOpenAIProviders`**: Limits and validates custom OpenAI-compatible endpoints and models [src/core/config/customOpenAI.ts]().
- **`normalizeInterfaceSkin` & Appearance**: Validates theme motifs, visibility toggles, and popup module ordering [src/core/config/interfaceAppearance.ts]().

Sources:
- [src/core/config/model.ts]() (`normalizeConfig`)
- [tests/model.test.ts]() (Normalization test suites)
- [src/core/config/customOpenAI.ts]() (Custom provider sanitization)
- [src/core/config/interfaceAppearance.ts]() (Interface normalizers)

---

## Service Catalog and Model Migration (`catalog.ts`)

The catalog defines supported translation providers, grouping them into machine translation and AI families, and provides fallback resolvers.

### Service Types and Capabilities
The `servicesType` helper maps out provider capabilities using strict checks:
- **`servicesType.machine`**: Traditional MT engines (Microsoft, DeepL, Google, Youdao, Tencent, Chrome Translator, etc.) [src/core/config/catalog.ts]().
- **`servicesType.AI`**: Large language model providers (OpenAI, Gemini, Claude, DeepSeek, Tongyi, Zhipu, etc.) [src/core/config/catalog.ts]().
- **`servicesType.aiSdk`**: Providers integrated via the Vercel AI SDK OpenAI-compatible adapter layer [src/core/config/catalog.ts]().
- **`resolveConfiguredModel`**: Maps user selections to executable model IDs, resolving strings like `customModelString` [src/core/config/catalog.ts]().

Sources:
- [src/core/config/catalog.ts]() (Catalog definitions and `servicesType`)
- [tests/configDomainBoundaries.test.ts]() (Capability assertions)

---

## Scheduling Limits and Throttling

Task scheduling relies on configuration constants and normalizers to control request concurrency and API pressure.

### Default Scheduling Limits
- **Max Concurrent Translations**: Default to **6** simultaneous requests [src/core/config/scheduling.ts](), [docs/guide/features.md]().
- **Requests Per Second**: Default to **10** requests per second [src/core/config/scheduling.ts](), [docs/guide/features.md]().
- **Requests Per Minute**: Default upper limit of **250** requests per minute [src/core/config/scheduling.ts](), [docs/guide/features.md]().
- **Backoff & Retries**: Configures exponential backoff base, max backoff, and maximum retry attempts [src/core/config/scheduling.ts]().

Sources:
- [src/core/config/scheduling.ts]() (Scheduling normalizers and constants)
- [docs/guide/features.md]() (Task scheduling default values)

---

## Custom OpenAI Provider Sanitization

Users can define custom OpenAI-compatible endpoints with custom parameters.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserInput["UserDefinedCustomProviderInput"]
    end

    subgraph "CodeEntitySpace"
        Sanitizer["normalizeCustomOpenAIProviders()"]
        ModelSanitizer["normalizeCustomOpenAIModels()"]
        LimitCheck["MAX_CUSTOM_OPENAI_PROVIDERS"]
    end

    UserInput --> Sanitizer
    Sanitizer --> LimitCheck
    Sanitizer --> ModelSanitizer
    ModelSanitizer --> ValidatedOutput["SanitizedProviderList"]

    style Sanitizer stroke-width:2px
```

- **`MAX_CUSTOM_OPENAI_PROVIDERS`**: Restricts the maximum number of custom OpenAI provider slots [src/core/config/customOpenAI.ts]().
- **`MAX_CUSTOM_OPENAI_MODELS_PER_PROVIDER`**: Caps the model list length per custom provider [src/core/config/customOpenAI.ts]().
- **Sanitization Logic**: Strips malformed objects, invalid URLs, and ensures unique identifiers while preserving valid custom headers and endpoints.

Sources:
- [src/core/config/customOpenAI.ts]() (Custom OpenAI sanitization rules)
- [tests/model.test.ts]() (Custom provider tests)

---

## Interface Appearance Normalizers

The UI layer relies on appearance normalizers to keep popup and options panels visually consistent.

- **Interface Skins**: Enforces valid theme motifs (e.g., palette, ocean, matcha, paper) via `normalizeInterfaceSkin` [src/core/config/interfaceAppearance.ts]().
- **Popup Modules & Quick Features**: Normalizes ordering arrays and visibility flags for popup widgets, filtering out unrecognized identifiers [src/core/config/interfaceAppearance.ts]().

Sources:
- [src/core/config/interfaceAppearance.ts]() (Interface appearance normalizer logic)

---

## Domain Boundary Tests

Config domain boundary tests ensure that unexpected inputs, malformed imports, or legacy formats fail gracefully without breaking the background engine or UI bindings.

- **Strict Fallbacks**: Non-string languages default to canonical pairs (`auto` to `zh-Hans`), and out-of-range limits revert to safe defaults [tests/configDomainBoundaries.test.ts]().
- **Credential Isolation**: Ensures sensitive keys are properly filtered out during export and diff generation [tests/configDomainBoundaries.test.ts]().

Sources:
- [tests/configDomainBoundaries.test.ts]() (Domain boundary test suite)
- [tests/model.test.ts]() (Model normalization tests)

---

# Page: Config Persistence and Synchronization

# Config Persistence and Synchronization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-firefox-config-persistence.mjs](scripts/run-firefox-config-persistence.mjs)
- [scripts/run-privacy-boundary-test.cjs](scripts/run-privacy-boundary-test.cjs)
- [src/app/background/configMessageHandlers.ts](src/app/background/configMessageHandlers.ts)
- [src/app/background/handlers/configPersistence.ts](src/app/background/handlers/configPersistence.ts)
- [src/app/content/pageLifecycle.ts](src/app/content/pageLifecycle.ts)
- [src/app/content/qqMailFrameRuntime.ts](src/app/content/qqMailFrameRuntime.ts)
- [src/platform/shadow-ui/pageBridgeCore.ts](src/platform/shadow-ui/pageBridgeCore.ts)
- [src/platform/storage/configStorage.ts](src/platform/storage/configStorage.ts)
- [src/services/config/store.ts](src/services/config/store.ts)
- [src/services/translation/legacyPageCache.ts](src/services/translation/legacyPageCache.ts)
- [tests/backgroundConfigPersistenceHandler.test.ts](tests/backgroundConfigPersistenceHandler.test.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/configStorage.test.ts](tests/configStorage.test.ts)
- [tests/mainWorldBridgeCore.test.ts](tests/mainWorldBridgeCore.test.ts)

</details>



## Purpose and Scope
This page details the configuration persistence and synchronization architecture of FluentRead, centered around `src/services/config/store.ts` [src/services/config/store.ts:1-7](), `src/platform/storage/configStorage.ts` [src/platform/storage/configStorage.ts:1-7](), and background handlers [src/app/background/configMessageHandlers.ts:1-7](). It explains the initialization barriers (`configReady`, `subscribeConfig`), background mutation coordination, storage broadcast and revision echo suppression, AES-GCM encrypted IndexedDB storage, history/backup stacks, and the Firefox RDP persistence verification script.

Sources: [src/services/config/store.ts:1-7](), [src/platform/storage/configStorage.ts:1-7](), [src/app/background/configMessageHandlers.ts:1-7]().

---

## 1. Configuration Initialization and Subscription

The configuration system maintains a shared reactive `config` instance [src/services/config/store.ts:122-123]() hydrated from the background persistence layer. Initialization is guarded by the `configReady` promise [src/services/config/store.ts:127](), ensuring modules do not read or write settings before normalization and credential hydration conclude.

*   **`configReady`**: A deferred promise resolving once storage is read, parsed via `parseStoredConfig` [src/services/config/schema.ts:42](), and normalized via `normalizeConfig` [src/core/config/model.ts:200]().
*   **`subscribeConfig`**: Allows runtime components to register `ConfigListener` callbacks executed upon storage updates.
*   **Revision Management**: Internal revisions (`__fluentConfigRevision`) track updates but are stripped from public projections [src/core/config/schema.ts:13-17](), [tests/config.test.ts:134-145]().

### Diagram: Config Hydration and Subscription Pipeline

**Config Hydration and Subscription Pipeline**
```mermaid
graph TD
    subgraph "Storage Layer"
        IDB["EncryptedConfigRepository (IndexedDB)"]
        LOCAL["browser.storage.local"]
    end

    subgraph "Code Entity Space (store.ts)"
        PARSE["parseStoredConfig()"]
        NORM["normalizeConfig()"]
        READY["configReady (Promise)"]
        RUNTIME["config (Reactive Config)"]
        SUB["subscribeConfig()"]
    end

    IDB --> PARSE
    LOCAL --> PARSE
    PARSE --> NORM
    NORM --> RUNTIME
    RUNTIME --> READY
    READY --> SUB
    SUB --> UI["Vue Components & Content Runtimes"]
```
Sources: [src/services/config/store.ts:122-127](), [src/core/config/model.ts:200-244](), [tests/config.test.ts:121-132]().

Sources: [src/services/config/store.ts:122-127](), [src/core/config/model.ts:200-244](), [tests/config.test.ts:121-132]().

---

## 2. Encrypted Storage and Storage Port

FluentRead abstracts storage through `ConfigStoragePort` [src/platform/storage/configStorage.ts:46-53](). While generic preferences reside in `browser.storage.local`, sensitive authentication tokens and API keys are managed by `EncryptedConfigRepository` in a dedicated IndexedDB database (`FluentReadConfiguration`) [src/platform/storage/configRepository.ts:45-60]().

*   **Encryption**: Values are protected via AES-GCM with a key derived through SHA-256 [src/platform/storage/configEncryption.ts:60-66]().
*   **Initialization Vector (IV)**: A unique 96-bit IV is generated per write [src/platform/storage/configEncryption.ts:74]().
*   **Atomic Commits**: `setItems` uses Dexie transactions to commit multi-key entries atomically [src/platform/storage/configRepository.ts:128-146]().

Sources: [src/platform/storage/configStorage.ts:1-180](), [src/platform/storage/configRepository.ts:45-60]().

---

## 3. Write Queuing, Revision Echo Suppression, and Local Updates

To prevent race conditions and infinite loops across contexts, `store.ts` sequences all persistence operations and filters out local echo notifications.

*   **`writeQueue`**: Serializes asynchronous storage writes [src/services/config/store.ts:72, 431-441]().
*   **Revision Echo Suppression**: When `storage.watch` detects a storage mutation, the revision is compared against the local `writeRevision`. If it matches, the background change notification is suppressed as an echo of a local write [src/services/config/store.ts:211-239]().
*   **Remote Delegated Saves**: In ephemeral contexts like the popup, saves are delegated via messages to the background worker [src/services/config/store.ts:456-476]().

### Diagram: Background Persistence and Revision Echo Suppression

**Background Persistence and Revision Echo Suppression**
```mermaid
graph TD
    subgraph "Code Entity Space (store.ts)"
        SAVE["saveConfig()"]
        QUEUE["writeQueue"]
        REV["writeRevision++"]
        REPO["EncryptedConfigRepository"]
    end

    subgraph "Platform Storage"
        IDB["IndexedDB / Storage Runtime"]
        WATCH["storage.watch()"]
    end

    SAVE --> QUEUE
    QUEUE --> REV
    REV --> REPO
    REPO --> IDB
    IDB --> WATCH
    WATCH --> CHECK{"Incoming Revision == writeRevision?"}
    CHECK -- "Yes (Echo)" --> SUPPRESS["Suppress Notification"]
    CHECK -- "No (External)" --> UPDATE["Update Local config & Notify Listeners"]
```
Sources: [src/services/config/store.ts:72-89](), [src/services/config/store.ts:401-447]().

Sources: [src/services/config/store.ts:72-89](), [src/services/config/store.ts:401-447]().

---

## 4. Background Config Persistence Handlers & Mutation Coordination

Configuration updates originating from popup, options, or content scripts are processed in the background via `createConfigBackgroundHandlers` [src/app/background/configMessageHandlers.ts:36-70]().

*   **`ConfigMutationCoordinator`**: Ensures that all writes, translation count increments, history changes, and auto-backup restorations are queued strictly [src/app/background/configMessageHandlers.ts:37-38]().
*   **`createConfigPersistenceHandler`**: Handles `replace` and `patch` persistence modes [src/app/background/handlers/configPersistence.ts:11-12](). Validates `clientId` and `sequence` numbers to drop stale out-of-order writes [src/app/background/handlers/configPersistence.ts:240-259]().
*   **Credential Permissions**: Inspects sender URLs to ensure only trusted extension pages (such as options) can update credentials [src/app/background/handlers/configPersistence.ts:261-267](), [tests/backgroundConfigPersistenceHandler.test.ts:44-71](). Content scripts are denied credential write access [tests/backgroundConfigPersistenceHandler.test.ts:155-176]().
*   **Optimistic Locking (`expected`)**: Patch operations verify the expected baseline fields against the current state, rejecting updates if concurrent modifications occurred [src/app/background/handlers/configPersistence.ts:270-280](), [tests/backgroundConfigPersistenceHandler.test.ts:119-153]().
*   **`createConfigPersistenceBatchHandler`**: Validates and executes batches of up to 256 patches sequentially [src/app/background/handlers/configPersistence.ts:154-168]().

Sources: [src/app/background/configMessageHandlers.ts:36-70](), [src/app/background/handlers/configPersistence.ts:1-322](), [tests/backgroundConfigPersistenceHandler.test.ts:1-178]().

---

## 5. Config History and Auto-Backup Runtime

History and backups prevent data loss across configuration sessions.

*   **History Stack**: Maintained in `local:configHistory` with a maximum depth of 10 entries [src/services/config/store.ts:57, 86](), [src/services/config/history.ts:10](). Rapid changes are debounced by 350ms [src/services/config/store.ts:60, 520-532]().
*   **Undo/Redo Actions**: `applyConfigHistoryAction` shifts the cursor and restores target snapshots [src/services/config/store.ts:546-574]().
*   **Automatic Backups**: `autoBackupStore.ts` stores encrypted rolling snapshots in IndexedDB [src/services/config/autoBackupStore.ts:108-115](), merging restored configurations with active session credentials [src/services/config/autoBackupStore.ts:155-166]().

Sources: [src/services/config/store.ts:57-65](), [src/services/config/history.ts:10-79](), [src/services/config/autoBackupStore.ts:108-166]().

---

## 6. Firefox Persistence RDP Verification Script

To protect against process termination on Firefox, verification runs via `scripts/run-firefox-config-persistence.mjs` using the Firefox Remote Debugging Protocol (RDP) [scripts/run-firefox-config-persistence.mjs:1-170]().

*   Connects to Firefox instances via remote debugging [scripts/run-firefox-config-persistence.mjs:7]().
*   Executes asynchronous evaluations (`evaluateAsyncJson`) to inspect storage projections and credential states [scripts/run-firefox-config-persistence.mjs:78-99](), [scripts/run-firefox-config-persistence.mjs:107-109]().
*   Confirms that encrypted records and sentinel checks pass prior to process teardown [scripts/run-firefox-config-persistence.mjs:124-170]().

Sources: [scripts/run-firefox-config-persistence.mjs:1-170]().

---

# Page: Config History, Diff, Backup and Transfer

# Config History, Diff, Backup and Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/vocabulary-book.md](docs/guide/vocabulary-book.md)
- [scripts/testing/run-settings-center-ui-test.cjs](scripts/testing/run-settings-center-ui-test.cjs)
- [src/core/config/diff.ts](src/core/config/diff.ts)
- [src/core/config/transfer.ts](src/core/config/transfer.ts)
- [src/features/settings/model/credentialPreview.ts](src/features/settings/model/credentialPreview.ts)
- [src/features/settings/model/dataBackup.ts](src/features/settings/model/dataBackup.ts)
- [src/features/settings/model/navigation.ts](src/features/settings/model/navigation.ts)
- [src/features/settings/ui/ConfigManagement.vue](src/features/settings/ui/ConfigManagement.vue)
- [src/features/settings/ui/LocalDataManagement.vue](src/features/settings/ui/LocalDataManagement.vue)
- [src/features/settings/ui/SettingsSections.vue](src/features/settings/ui/SettingsSections.vue)
- [src/features/vocabulary/public.ts](src/features/vocabulary/public.ts)
- [tests/configDiff.test.ts](tests/configDiff.test.ts)
- [tests/credentialPreview.test.ts](tests/credentialPreview.test.ts)
- [tests/dataBackup.test.ts](tests/dataBackup.test.ts)
- [tests/optionsNavigation.test.ts](tests/optionsNavigation.test.ts)
- [tests/settingsUiArchitecture.test.ts](tests/settingsUiArchitecture.test.ts)

</details>



This page details FluentRead's configuration management features, including the undo/redo history stack, configuration diffing with credential masking, automatic runtime backups, and the user interface for local data management, export, and import with credential previews.

## Configuration History and Auto-Backup

FluentRead maintains a history of configuration changes, allowing users to revert to previous settings. This history is managed by the `src/services/config/history.ts` module. There are two types of history entries:

1.  **Recent Changes**: These are automatically recorded whenever a user modifies settings. Up to 10 recent changes are kept [src/features/settings/ui/ConfigManagement.vue:22-23]().
2.  **Automatic Snapshots**: The background service worker periodically saves a configuration snapshot every 6 hours, retaining up to 10 such backups [src/features/settings/ui/ConfigManagement.vue:47-48]().

Both types of history entries are displayed in the "备份与恢复" (Backup and Restore) section of the settings UI, managed by `src/features/settings/ui/ConfigManagement.vue` [src/features/settings/ui/ConfigManagement.vue:7-124](). Users can view summaries of these entries and preview the differences before applying them.

### Data Flow for History and Backups

```mermaid
graph TD
    "User Modifies Config in UI" --> B["Config Persistence Service"]
    B --> C["ConfigHistoryService"]
    C --> D["IndexedDB (Config History)"]
    B --> E["ConfigAutoBackupService"]
    E --> F["IndexedDB (Auto Backups)"]
    G["Background Service Worker"] --> E
    H["ConfigManagement.vue"] --> C
    H --> E
    C --> I["getConfigHistorySnapshot()"]
    E --> J["getConfigAutoBackupsSnapshot()"]
    I --> H
    J --> H
```
**Diagram 1: Config History and Auto-Backup Data Flow**

Sources:
- [src/features/settings/ui/ConfigManagement.vue:7-124]()
- [src/features/settings/ui/ConfigManagement.vue:22-23]()
- [src/features/settings/ui/ConfigManagement.vue:47-48]()
- [src/services/config/history.ts]()

### Key Functions and Classes

*   `ConfigManagement.vue`: The Vue component responsible for displaying and interacting with config history and auto-backups [src/features/settings/ui/ConfigManagement.vue:7-124]().
*   `configHistoryReady`, `getConfigHistorySnapshot`, `subscribeConfigHistory`: Functions from `src/services/config/history.ts` for managing and accessing the config history [src/features/settings/ui/ConfigManagement.vue:137-147]().
*   `configAutoBackupsReady`, `getConfigAutoBackupsSnapshot`, `subscribeConfigAutoBackups`: Functions from `src/services/config/history.ts` for managing and accessing auto-backups [src/features/settings/ui/ConfigManagement.vue:137-147]().
*   `toRestorableConfig`: A utility function in `src/services/config/history.ts` that prepares a config object for restoration [src/features/settings/ui/ConfigManagement.vue:149]().

Sources:
- [src/features/settings/ui/ConfigManagement.vue:7-149]()
- [src/services/config/history.ts]()

## Configuration Diffing

When viewing a history entry or an imported configuration, FluentRead provides a detailed diff to show changes compared to the current active configuration. This diffing mechanism is implemented in `src/core/config/diff.ts`.

### Credential Masking

A critical aspect of the diffing and transfer process is the handling of sensitive information like API keys and credentials. The `buildConfigDiff` function ensures that credentials and other sensitive nested content are masked, displaying only a "敏感内容已隐藏" (Sensitive content hidden) summary [src/core/config/diff.ts:76-76](). This prevents accidental exposure of private data.

The `isSensitiveConfigKey` function [src/core/config/diff.ts:7-7]() and `CONFIG_CREDENTIAL_FIELDS` [src/core/config/diff.ts:7-7]() define which fields are considered sensitive.

### Diff Grouping and Formatting

The diff is organized into logical groups such as "通用设置" (General Settings), "翻译服务" (Translation Services), "网站规则" (Site Rules), etc., defined by `CONFIG_DIFF_GROUPS` [src/core/config/diff.ts:19-29](). Each change within a group is presented with its key, a user-friendly label, and the "before" and "after" values [src/core/config/diff.ts:33-38]().

Specialized formatters are used to present complex values (like enums, mappings, or long text) in a human-readable way. For example, UI language changes are formatted to show the language names [tests/configDiff.test.ts:22-28](), and interface skin changes display descriptive labels [tests/configDiff.test.ts:122-131]().

```mermaid
graph TD
    A["Old Config"] --> B["buildConfigDiff(old, new)"]
    C["New Config"] --> B
    B --> D["ConfigDiffResult"]
    D --> E["ConfigDiffGroup[]"]
    E --> F["ConfigDiffItem[]"]
    F --> G["Credential Masking"]
    G --> H["Formatted Values"]
    H --> I["ConfigManagement.vue (UI Display)"]
```
**Diagram 2: Configuration Diffing Process**

Sources:
- [src/core/config/diff.ts:7-7]()
- [src/core/config/diff.ts:19-29]()
- [src/core/config/diff.ts:33-38]()
- [src/core/config/diff.ts:76-76]()
- [tests/configDiff.test.ts:22-28]()
- [tests/configDiff.test.ts:122-131]()

### Key Functions and Classes

*   `buildConfigDiff(before: Config, after: Config)`: The core function that compares two `Config` objects and returns a `ConfigDiffResult` [src/core/config/diff.ts:50-50]().
*   `ConfigDiffResult`: An interface describing the output of the diffing process, containing `changeCount` and an array of `ConfigDiffGroup` [src/core/config/diff.ts:46-49]().
*   `ConfigDiffGroup`: Represents a category of changes, containing an `id`, `label`, and an array of `ConfigDiffItem` [src/core/config/diff.ts:40-44]().
*   `ConfigDiffItem`: Represents a single change, with `key`, `label`, `before` value, and `after` value [src/core/config/diff.ts:33-38]().
*   `isSensitiveConfigKey(key: string)`: Determines if a configuration key holds sensitive information [src/core/config/diff.ts:7-7]().
*   `sanitizeSensitiveValue(value: unknown)`: Recursively sanitizes sensitive values within an object, replacing them with a summary string [src/core/config/diff.ts:101-131]().

Sources:
- [src/core/config/diff.ts:7-131]()

## Local Data Management UI

The "备份与恢复" (Backup and Restore) section in the settings (`src/features/settings/ui/ConfigManagement.vue`) also integrates `src/features/settings/ui/LocalDataManagement.vue` to provide comprehensive local data management capabilities. This includes exporting and importing user data.

### Export Functionality

Users can export a "完整备份" (complete backup) which includes settings, vocabulary book data, and model usage statistics [src/features/settings/ui/LocalDataManagement.vue:10-12](). This backup is a versioned JSON file. Crucially, when exporting, all API keys and other private credentials are included in the backup [src/features/settings/ui/LocalDataManagement.vue:26-26](). This is handled by `prepareConfigForExport` [src/core/config/transfer.ts]() which ensures sensitive fields are retained for a full transfer, unlike `sanitizeConfigForExport` which removes them [tests/configTransfer.test.ts:100-100]().

### Import Functionality

The import process supports:
*   **Complete Backups**: FluentRead's own versioned backup format (`FluentReadDataBackup`) [src/features/settings/model/dataBackup.ts:32-40]().
*   **Legacy Files**: Older versions of configuration, vocabulary book, or model usage files are also recognized and handled [src/features/settings/model/dataBackup.ts:157-159]().

Before applying an import, the system provides a detailed preview of the changes, including:
*   **Config Changes**: A diff of how the settings will change, similar to the history diff, but also showing credential changes [src/features/settings/ui/LocalDataManagement.vue:108-132]().
*   **Vocabulary Book**: Summary of entries and review logs [src/features/settings/ui/LocalDataManagement.vue:96-100]().
*   **Model Usage**: Summary of recorded events [src/features/settings/ui/LocalDataManagement.vue:101-105]().

### Credential Previews

A unique feature during import is the `credentialPreviewChanges` [src/features/settings/ui/LocalDataManagement.vue:116-131](). This specifically highlights how sensitive credentials will be affected by the import, ensuring users are aware of potential overwrites or additions of API keys. This is generated by `buildCredentialPreviewChanges` [src/features/settings/model/credentialPreview.ts]().

```mermaid
graph TD
    A["User Clicks 'Export Backup'"] --> B["createFluentReadDataBackup()"]
    B --> C["prepareConfigForExport()"]
    C --> D["VocabularyBookExport"]
    C --> E["ModelUsageTransferDocument"]
    C --> F["FluentReadDataBackup (JSON File)"]
    F --> G["User Downloads File"]

    H["User Clicks 'Import Backup'"] --> I["File Input / Paste JSON"]
    I --> J["parseLocalDataImport()"]
    J --> K{"LocalDataImport Type?"}
    K -- "Complete Backup" --> L["buildConfigDiff(current, imported)"]
    K -- "Complete Backup" --> M["buildCredentialPreviewChanges(current, imported)"]
    K -- "Vocabulary" --> N["Vocabulary Summary"]
    K -- "Model Usage" --> O["Model Usage Summary"]
    K -- "Config" --> L
    L --> P["Import Preview UI"]
    M --> P
    N --> P
    O --> P
    P --> Q["User Confirms Import"]
    Q --> R["Apply Changes"]
```
**Diagram 3: Local Data Management Flow**

Sources:
- [src/features/settings/ui/LocalDataManagement.vue:10-12]()
- [src/features/settings/ui/LocalDataManagement.vue:26-26]()
- [src/features/settings/ui/LocalDataManagement.vue:96-100]()
- [src/features/settings/ui/LocalDataManagement.vue:101-105]()
- [src/features/settings/ui/LocalDataManagement.vue:108-132]()
- [src/features/settings/ui/LocalDataManagement.vue:116-131]()
- [src/features/settings/model/dataBackup.ts:32-40]()
- [src/features/settings/model/dataBackup.ts:157-159]()
- [src/features/settings/model/credentialPreview.ts]()
- [src/core/config/transfer.ts]()
- [tests/configTransfer.test.ts:100-100]()

### Key Functions and Classes

*   `LocalDataManagement.vue`: The Vue component that orchestrates the export and import UI and logic [src/features/settings/ui/LocalDataManagement.vue:1-147]().
*   `createFluentReadDataBackup`: Creates a structured backup object containing config, vocabulary, and model usage data [src/features/settings/model/dataBackup.ts:107-130]().
*   `parseLocalDataImport`: Analyzes an imported JSON object to determine its type (complete backup, vocabulary, model usage, or config) and validates its structure [src/features/settings/model/dataBackup.ts:132-161]().
*   `summarizeLocalDataImport`: Provides a high-level summary of what an imported file contains, used for the preview UI [src/features/settings/model/dataBackup.ts:48-54]().
*   `prepareConfigForExport`: Prepares the current configuration for export, ensuring all relevant fields, including credentials, are included [src/core/config/transfer.ts]().
*   `prepareConfigForImport`: Prepares an imported configuration for application, handling migrations and normalization [src/core/config/transfer.ts]().
*   `isConfigImportValid`: Validates the basic structure and types of an imported configuration object [src/core/config/transfer.ts]().
*   `buildCredentialPreviewChanges`: Generates a diff specifically for sensitive credential fields, showing how they will change upon import [src/features/settings/model/credentialPreview.ts]().
*   `FluentReadDataBackup`: The interface defining the structure of a complete data backup [src/features/settings/model/dataBackup.ts:32-40]().

Sources:
- [src/features/settings/ui/ConfigManagement.vue]()
- [src/features/settings/ui/LocalDataManagement.vue:1-147]()
- [src/features/settings/model/dataBackup.ts:32-161]()
- [src/features/settings/model/credentialPreview.ts]()
- [src/core/config/transfer.ts]()

---

# Page: User Interface Layer

# User Interface Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [styles/theme.css](styles/theme.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



FluentRead's user interface layer is built using **Vue 3** and **Element Plus**, distributed across three primary execution contexts: the browser action popup, the full-screen options settings center, and injected content script components. The UI layer is designed to be highly responsive to configuration changes, utilizing a shared `Config` state and plugin-based internationalization to ensure consistency across all views.

## Overview of UI Architecture

The interface layer bridges user intent with the underlying translation engines. It handles service selection, credential management, layout ordering, and real-time feature toggling. A dedicated view-model layer transforms raw configuration data into searchable and grouped structures for the UI.

### UI Component Relationship
```mermaid
graph TD
    subgraph "Extension Contexts"
        POP["PopupApp.vue (src/app/popup/PopupApp.vue)"]
        OPT["Options Page (entrypoints/options/main.ts)"]
        CS["Content Scripts (Injected UI)"]
    end

    subgraph "View Model & Logic"
        SCV["serviceCatalog.ts (Search/Group Logic)"]
        CONF["Config Persistence (services/config/store.ts)"]
        I18N["i18n (core/i18n, ui/i18n.ts)"]
    end

    POP -->|mountPopupApp| SCV
    OPT -->|mountOptionsApp| SCV
    POP -.->|Message Bus| CS
    SCV -->|reads| CONF
    POP -->|hydration| CONF
    OPT -->|hydration| CONF
    POP -->|uses| I18N
    OPT -->|uses| I18N
    CS -->|uses| I18N
```
Sources: [entrypoints/popup/main.ts:1-9](), [entrypoints/options/main.ts:1-9](), [src/app/popup/PopupApp.vue:1-6](), [src/ui/i18n.ts:1-11]()

---

## 6.1 Popup Interface

The Popup serves as the primary control center for quick interactions, hosted via `PopupApp.vue` [src/app/popup/PopupApp.vue:1-1442]() and styled by `popup.css` [src/app/popup/popup.css:1-539](). It is designed with configurable widths per skin and blocks early interaction via the `:inert` attribute until configuration hydration completes [src/app/popup/PopupApp.vue:9-22](). An initial language onboarding screen (`UiLanguageOnboarding`) handles first-run setup [src/app/popup/PopupApp.vue:24-28]().

For details, see [Popup Interface](#6.1).
Sources: [src/app/popup/PopupApp.vue:1-1442](), [src/app/popup/popup.css:1-539]()

---

## 6.2 Options / Settings Center

The Options settings center provides a comprehensive environment for detailed configuration [docs/config/index.md:1-37](). Managed via `OptionsApp.vue` and organized through `SettingsSections.vue` and `InterfaceSettings.vue`, it exposes panes for general behavior, translation services, prompts, OCR, and the popup layout workbench [src/features/settings/ui/InterfaceSettings.vue:1-596]().

For details, see [Options / Settings Center](#6.2).
Sources: [docs/config/index.md:1-37](), [src/features/settings/ui/InterfaceSettings.vue:1-596]()

### 6.2.1 Popup Layout Workbench

The popup layout editor subsystem (`PopupLayoutEditor.vue`, `PopupLayoutPreview.vue`, and the `usePopupLayoutReorder` composable) empowers users to customize module ordering, quick-feature visibility, and arrangement [src/features/settings/ui/components/PopupLayoutPreview.vue:1-674](). Changes are validated through robust unit suites [tests/interfaceAppearance.test.ts:100-158]().

For details, see [Options / Settings Center](#6.2).
Sources: [src/features/settings/ui/components/PopupLayoutPreview.vue:1-674](), [tests/interfaceAppearance.test.ts:100-158]()

### 6.2.2 Interface Skins and Theming

Defined in `src/core/config/interfaceAppearance.ts`, the interface skin registry supports multiple utility and palette-based visual motifs (`default`, `minimal`, `compact`, `contrast`, `cheese`, `ocean`, `matcha`, `sakura`, `emoji`, `midnight`, `paper`, `aurora`, `arcade`, `sunset`) [src/core/config/interfaceAppearance.ts:8-176](). These are assembled via modular stylesheets (`interface-skins.css`, `minimal.css`, `compact.css`) to govern density, spacing, and CSS token bindings [src/ui/styles/interface-skins.css:1-35](), [src/ui/styles/interface-skins/minimal.css:1-12](), [src/ui/styles/interface-skins/compact.css:1-12]().

For details, see [Options / Settings Center (#6.2)](._).
Sources: [src/core/config/interfaceAppearance.ts:8-176](), [src/ui/styles/interface-skins.css:1-35](), [src/ui/styles/interface-skins/minimal.css:1-12](), [src/ui/styles/interface-skins/compact.css:1-12]()

---

## 6.3 Injected Content UI Components

Injected UI components operate directly within host web pages, isolated via **Shadow DOM** to prevent CSS leakage or conflict. This layer includes `FloatingBall`, `SelectionTranslator`, area translation overlays, progress panels, and reading panels.

For details, see [Injected Content UI Components](#6.3).
Sources: [src/app/content/index.ts:1-50]()

---

## Shared UI Components and Styling Tokens

Shared UI components leverage global CSS variables defined in `src/ui/styles/tokens.css` and `styles/theme.css` to manage styling tokens across both light and dark modes.

- **Styling Tokens**: Handle color-schemes, component backgrounds, and typography [styles/theme.css:1-39]().
- **Element Plus Integration**: Extended with custom style overrides for dropdowns, inputs, and collapse components [styles/theme.css:41-119]().

### Dark Mode Variable Overrides
```mermaid
graph TD
    A[":root (Light Mode Defaults)"] --> B["--fr-bg-color: #ffffff;"]
    A --> C["--fr-text-color: #000000;"]
    A --> D["--fr-border-color: #dcdfe6;"]

    E[":root.dark (Dark Mode Overrides)"] --> F["--fr-bg-color: #1a1a1a;"]
    E --> G["--fr-text-color: #ffffff;"]
    E --> H["--fr-border-color: #4c4c4c;"]

    F --> I["Element Plus Components (e.g., .el-input__wrapper)"]
    G --> J["Element Plus Components (e.g., .el-select-dropdown__item)"]
    H --> K["Element Plus Components (e.g., .el-select-dropdown)"]
```
Sources: [styles/theme.css:1-39]()

---

## 6.4 Internationalization (UI i18n)

The UI supports multi-language capabilities through `src/core/i18n` message catalogs covering 7 locales, structured around the `MessageCatalog` type [src/core/i18n/types.ts:1-9](). Language resolution maps browser environments to supported UI locales via `resolveUiLanguageFromLocale` [src/core/i18n/language.ts:1-8](), while `src/ui/i18n.ts` supplies the Vue i18n plugin and the `v-ui-i18n` directive for runtime element localization.

For details, see [Internationalization (UI i18n)](#6.4).
Sources: [src/core/i18n/types.ts:1-9](), [src/core/i18n/language.ts:1-8](), [src/ui/i18n.ts:1-11]()

---

# Page: Popup Interface

# Popup Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [entrypoints/document/index.html](entrypoints/document/index.html)
- [entrypoints/popup/index.html](entrypoints/popup/index.html)
- [marketing/README.md](marketing/README.md)
- [marketing/chrome-web-store/en/title.txt](marketing/chrome-web-store/en/title.txt)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/core/i18n/language.ts](src/core/i18n/language.ts)
- [src/core/i18n/types.ts](src/core/i18n/types.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/components/UiLanguageOnboarding.vue](src/ui/components/UiLanguageOnboarding.vue)
- [src/ui/components/UiLanguageSelector.vue](src/ui/components/UiLanguageSelector.vue)
- [src/ui/i18n.ts](src/ui/i18n.ts)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)
- [tests/popupFeatureVisibility.test.ts](tests/popupFeatureVisibility.test.ts)

</details>



The Popup Interface serves as the primary user-facing control panel for FluentRead, implemented as a Vue 3 application located in `src/app/popup/PopupApp.vue`. It provides immediate access to global translation toggles, source/target language pairs, pluggable translation service selection, site-specific rules, and quick feature cards.

---

## 1. Overview and Entrypoint

The popup execution context is initialized by the WXT entrypoint script (`entrypoints/popup/index.ts`), which mounts `PopupApp.vue` into the root `#app` DOM node [entrypoints/popup/index.ts:84-99](). 

### Hydration Gating Lifecycle
To prevent race conditions where users interact with uninitialized settings or stale persisted data, the popup implements a strict hydration gatekeeper:
* **Hydration State**: The `hydrated` reactive reference tracks whether the configuration store has finished loading [src/app/popup/PopupApp.vue:11-15]().
* **Interaction Blocking**: The shell element uses `:inert="!hydrated"` and `:aria-busy="!hydrated"` to block pointer and keyboard events until configuration data is fully resolved [src/app/popup/PopupApp.vue:13-21]().
* **Visual Presentation**: While loading, the `.config-loading` class disables pointer events at the CSS layer [src/app/popup/popup.css:51]().

Sources: [entrypoints/popup/index.ts:84-99](), [src/app/popup/PopupApp.vue:11-21](), [src/app/popup/popup.css:51-51]()

---

## 2. Composition and Main Panels

`PopupApp.vue` organizes its internal layout into distinct reactive modules controlled by `config.popupModuleOrder` and `config.interfaceVisibility` [src/app/popup/PopupApp.vue:15-20]().

### 2.1. Hero Card: Translation Controls
The hero card hosts the primary execution switches and language configuration:
* **Global Power Switch**: Bound to `config.on`. Toggling it active or paused updates the extension state across background and content contexts [src/app/popup/PopupApp.vue:83-86]().
* **Language Pair Selectors**: Bound to `config.from` and `config.to`. Target languages utilize multi-lingual label formatting via `getMultilingualTargetLanguageLabel` [src/app/popup/PopupApp.vue:90-104]().
* **Service Picker Trigger**: Displays the active translation service label and model name, opening the searchable service dropdown menu [src/app/popup/PopupApp.vue:106-127]().

### 2.2. Quick Feature Cards Grid
The popup renders a configurable grid of quick feature cards based on `config.popupQuickFeatureOrder` and visibility rules [src/app/popup/PopupApp.vue:15-18](). These include entries for hover translation, selection translation, area translation, image OCR, video subtitles, and document translation [src/core/config/interfaceAppearance.ts:195-203]().

Sources: [src/app/popup/PopupApp.vue:80-143](), [src/core/config/interfaceAppearance.ts:195-203]()

---

## 3. Language Onboarding

On first installation or when UI language configuration is incomplete, the popup displays `UiLanguageOnboarding.vue` [src/app/popup/PopupApp.vue:24-28]().
* **Isolation**: The main popup content container is marked `:inert="showLanguageOnboarding"` to trap focus inside the onboarding flow [src/app/popup/PopupApp.vue:30]().
* **Steps**: The flow transitions from a welcome greeting sequence (`step === 'welcome'`) to a language selection view (`step === 'setup'`) [src/ui/components/UiLanguageOnboarding.vue:27-123]().
* **Persistence**: Confirming a selection triggers `handleLanguageOnboardingConfirmed`, saving the UI language preference and unblocking the main popup [src/app/popup/PopupApp.vue:26]().

Sources: [src/app/popup/PopupApp.vue:24-30](), [src/ui/components/UiLanguageOnboarding.vue:27-123](), [tests/popupFeatureVisibility.test.ts:11-22]()

---

## 4. Styling and Skin-Driven Sizing

The visual layout and dimensions of the popup are governed by `src/app/popup/popup.css` [src/app/popup/popup.css:1-539]() and theme-specific CSS modules [src/ui/styles/interface-skins.css:1-22]().
* **Width and Height Constraints**: Root HTML and body widths bind to `--interface-popup-width` (defaulting to `360px`, or adjusted by skins like minimal/compact) [src/app/popup/popup.css:38](), [src/core/config/interfaceAppearance.ts:29-54](). A maximum height of `560px` with vertical scrolling prevents overflow [src/app/popup/popup.css:56]().
* **Pluggable Skins**: Attributes such as `data-interface-skin` on the `.popup-shell` apply modular CSS themes (e.g., `minimal`, `compact`, `cheese`, `ocean`, `matcha`, `midnight`, `paper`) [src/app/popup/PopupApp.vue:14](), [src/core/config/interfaceAppearance.ts:21-176]().

Sources: [src/app/popup/popup.css:1-56](), [src/core/config/interfaceAppearance.ts:21-176](), [src/ui/styles/interface-skins.css:1-35]()

---

## 5. Testing and Automation

Popup behavior and rendering contracts are verified via automated test suites:
* **Feature Visibility Tests**: `tests/popupFeatureVisibility.test.ts` asserts hydration gating invariants, multilingual label usage, and language onboarding mount states [tests/popupFeatureVisibility.test.ts:10-55]().
* **Startup UI Tests**: `scripts/testing/run-popup-startup-ui-test.cjs` automates browser sessions to validate frame-by-frame startup behavior and prevent visual artifacts during configuration load.

Sources: [tests/popupFeatureVisibility.test.ts:10-112](), [scripts/testing/run-popup-startup-ui-test.cjs:1-123]()

---

## 6. Architecture Diagrams

### Popup UI to Code Entity Mapping
This diagram bridges the natural language UI elements in `PopupApp.vue` to their underlying data structures in `Config`.

```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_PowerToggle["Global Power Switch"]
        UI_SourceLang["Source Language Select"]
        UI_TargetLang["Target Language Select"]
        UI_ServiceButton["Service Picker Button"]
        UI_Onboarding["UI Language Onboarding"]
    end

    subgraph "Code Entity Space (Config Model)"
        Config_On["Config.on"]
        Config_From["Config.from"]
        Config_To["Config.to"]
        Config_Service["Config.service"]
        Config_UiLang["Config.uiLanguage"]
    end

    UI_PowerToggle -- "v-model" --> Config_On
    UI_SourceLang -- "v-model" --> Config_From
    UI_TargetLang -- "v-model" --> Config_To
    UI_ServiceButton -- "displays" --> Config_Service
    UI_Onboarding -- "persists" --> Config_UiLang

    style UI_PowerToggle stroke-dasharray: 5 5
    style UI_ServiceButton stroke-dasharray: 5 5
```
Sources: [src/app/popup/PopupApp.vue:80-143](), [src/core/config/model.ts:1-100]()

### Service Selection and Search Pipeline
This diagram illustrates how raw configuration options are transformed into the searchable service picker interface.

```mermaid
flowchart TD
    RawOptions["RawServiceOptions"] --> BuildGroups["buildServiceGroups"]
    BuildGroups --> GroupedCatalog["ServiceGroup[]"]
    
    SearchQuery["User Search Input"] --> SearchLogic["searchServiceOptions"]
    GroupedCatalog --> SearchLogic
    
    SearchLogic --> FilteredOptions["ServiceSearchOption[]"]
    FilteredOptions --> RenderUI["Render service-option buttons"]
    
    RenderUI -- "Click Event" --> SelectSrv["selectService"]
    SelectSrv --> UpdateStore["Update config.service"]

    style RawOptions stroke-dasharray: 5 5
    style SearchQuery stroke-dasharray: 5 5
```
Sources: [src/app/popup/PopupApp.vue:106-127](), [src/ui/view-model/serviceCatalog.ts:1-150]()

---

# Page: Options / Settings Center

# Options / Settings Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reports/settings-group-frames-20260908/README.md](docs/reports/settings-group-frames-20260908/README.md)
- [docs/reports/settings-sidebar-20260909/README.md](docs/reports/settings-sidebar-20260909/README.md)
- [docs/reports/settings-sidebar-20260909/desktop.png](docs/reports/settings-sidebar-20260909/desktop.png)
- [scripts/testing/run-settings-center-ui-test.cjs](scripts/testing/run-settings-center-ui-test.cjs)
- [src/app/options/OptionsApp.vue](src/app/options/OptionsApp.vue)
- [src/core/config/diff.ts](src/core/config/diff.ts)
- [src/features/settings/model/navigation.ts](src/features/settings/model/navigation.ts)
- [src/features/settings/ui/SettingsNavigationIcon.vue](src/features/settings/ui/SettingsNavigationIcon.vue)
- [src/features/settings/ui/SettingsSections.vue](src/features/settings/ui/SettingsSections.vue)
- [src/features/settings/ui/components/SettingsGroup.vue](src/features/settings/ui/components/SettingsGroup.vue)
- [src/features/settings/ui/settings-page.css](src/features/settings/ui/settings-page.css)
- [src/features/settings/ui/settings-sections.css](src/features/settings/ui/settings-sections.css)
- [tests/configDiff.test.ts](tests/configDiff.test.ts)
- [tests/optionsNavigation.test.ts](tests/optionsNavigation.test.ts)
- [tests/settingsUiArchitecture.test.ts](tests/settingsUiArchitecture.test.ts)

</details>



The Options page is the central configuration hub for FluentRead, implemented as a full-page Vue.js application. It manages everything from basic UI preferences and hotkeys to complex AI service orchestrations, OCR resource management, and configuration history.

## Architecture Overview

The options interface follows a master-detail pattern. The shell is managed by `src/app/options/OptionsApp.vue`, which handles navigation and search, while `src/features/settings/ui/SettingsSections.vue` acts as the primary router for specific setting sections.

### Component Hierarchy
- **`OptionsApp.vue`**: Root container. Manages the sidebar navigation, top search bar, and the high-level view state [tests/settingsUiArchitecture.test.ts:114]().
- **`SettingsSections.vue`**: The core business orchestrator. It hosts the majority of setting sections and bridges the UI to the `Config` reactive object [src/features/settings/ui/SettingsSections.vue:7-121]().
- **`ServiceCatalog.vue`**: A specialized component for browsing and selecting translation providers (Machine vs. AI) [src/features/settings/ui/SettingsSections.vue:56-73]().
- **`ServiceConfiguration.vue`**: Dynamic form generator that renders credential inputs and connection tests based on the selected service [src/features/settings/ui/SettingsSections.vue:74-86]().
- **`ConfigManagement.vue`**: Handles configuration history, backups, and JSON import/export [tests/settingsUiArchitecture.test.ts:101]().

### Data Flow Diagram: Configuration Persistence and History

The following diagram illustrates how user interactions in the UI update the global state and persist to encrypted browser storage.

```mermaid
graph TD
    subgraph "UI Layer (Vue)"
        SS["SettingsSections.vue"]
        SC["ServiceConfiguration.vue"]
        CM["ConfigManagement.vue"]
    end

    subgraph "State & Services"
        ConfigStore["src/services/config/store.ts"]
        MutationQueue["Mutation Queue src/core/config/"]
    end

    subgraph "Persistence Layer"
        IndexedDB["Encrypted IndexedDB (AES-GCM)"]
        HistoryStack["configHistory (10 slots)"]
        BackupStack["configAutoBackups (6h interval)"]
    end

    SS -->|v-model| ConfigStore
    SC -->|v-model| ConfigStore
    ConfigStore -->|saveConfig| MutationQueue
    MutationQueue -->|Write| IndexedDB
    MutationQueue -->|Push Snapshot| HistoryStack
    
    CM -->|restoreHistory| MutationQueue
    CM -->|exportJSON| SS
```
**Sources:** [src/features/settings/ui/SettingsSections.vue:1-6](), [tests/settingsUiArchitecture.test.ts:101](), [src/services/config/store.ts:1-200]()

---

## Core Functional Modules

### 1. Service Management and Configuration
The service configuration uses a registry-based approach to render specific fields for different providers.

- **Service Catalog**: Groups providers into categories. It supports filtering available services based on browser capabilities (e.g., hiding Chrome Built-in AI on Firefox) [src/features/settings/ui/SettingsSections.vue:56-73]().
- **Dynamic Forms**: `ServiceConfiguration.vue` uses computed properties to determine which fields (API Keys, Endpoints, Regions) to display [src/features/settings/ui/SettingsSections.vue:74-86]().
- **MiniMax/MiMo Logic**: Includes specific logic for handling regional endpoints and billing plans for providers like MiniMax and Xiaomi MiMo [src/core/config/diff.ts:182-187]().
- **Connection Testing**: Users can trigger a `testConnection` call which dispatches a message to the background to verify credentials.
- **Prompt Editor**: For AI services, a prompt editor (`PromptTemplateEditor.vue`) allows users to customize system and user roles, and even the raw request body for advanced use cases. This includes support for custom body merging.

### 2. Configuration History and Safety
Managed by configuration management modules, this component provides a safety net for configuration changes.
- **Recent Modifications**: Automatically records valid configuration changes, keeping up to 10 versions [src/core/config/diff.ts:20-30]().
- **Automatic Backups**: The background worker performs a baseline backup and subsequent backups every 6 hours, retaining snapshots.
- **Import/Export**: Provides a JSON-based migration tool. Exported JSON includes credentials and is intended for trusted device transfer.

### 3. Image OCR Language Management
The `settings-image-translation` section handles the lifecycle of Tesseract.js language packs.
- **Feature Toggles**: Allows independent activation of hover-based image translation and area-selection translation [src/features/settings/ui/SettingsSections.vue:96-101]().
- **OCR Settings**: The `ImageOcrSettings` component manages the download and status of local OCR language packs [src/features/settings/ui/SettingsSections.vue:113]().

### 4. Harness Settings
The `settings-harness` section configures the DeepSeek Harness feature, which provides AI-powered reading assistance.
- **HarnessSettings.vue**: This component allows users to configure the service, context range, and response preferences for the reading assistant [src/features/settings/ui/SettingsSections.vue:54-56]().

### 5. Loading Style Settings
Loading style settings allow users to customize the visual feedback during translation.
- **Loading Style Options**: Users can choose from various loading animations like `minimal`, `ring`, `dots`, `orbit`, `sparkle`, `pulse`, `wave`, `sweep`, `hourglass`, `comet`, `flip`, `bounce`, `typing`, `scan`, and `signal` [scripts/testing/run-settings-center-ui-test.cjs:95-111]().
- **Preview**: The settings UI provides a preview of each loading style.

### 6. Interface Settings & Popup Layout Workbench
For details on customizing the UI appearance, including interface skins and theme tokens, see [Interface Skins and Theming](#6.2.2). For details on the popup layout editor subsystem (`PopupLayoutEditor.vue`, reordering composables), see [Popup Layout Workbench](#6.2.1).

**Sources:** [src/features/settings/ui/SettingsSections.vue](), [src/core/config/diff.ts](), [scripts/testing/run-settings-center-ui-test.cjs:95-111]()

---

## Technical Mapping: UI to Code Entities

This diagram maps visual sections of the Settings Center to their underlying implementation files and models.

```mermaid
classDiagram
    class NavigationItem {
        +string id
        +string label
        +string searchDescription
    }
    class SettingsSections_Vue {
        +Config config
        +availableServiceOptions
    }
    class ServiceConfiguration_Vue {
        +testConnection()
    }
    class HarnessSettings_Vue {
        +Config config
    }
    class ImageOcrSettings_Vue {
        +downloadedLanguages[]
    }

    SettingsSections_Vue ..> NavigationItem : "Resolves via id"
    SettingsSections_Vue --> ServiceConfiguration_Vue : "Renders"
    SettingsSections_Vue --> HarnessSettings_Vue : "Renders"
    SettingsSections_Vue --> ImageOcrSettings_Vue : "Renders"
```
**Sources:** [src/features/settings/model/navigation.ts:7-19](), [src/features/settings/ui/SettingsSections.vue:62-95](), [src/features/settings/ui/SettingsSections.vue:54-56](), [src/features/settings/ui/SettingsSections.vue:113]()

---

## Navigation and Search Logic

The settings page implements a unified navigation system defined in `src/features/settings/model/navigation.ts`.

- **Navigation Groups**: Items are organized into "基础配置" (Basic Configuration), "专项翻译" (Specialized Translation), "工具与学习" (Tools & Learning), and "系统与数据" (System & Data) [src/features/settings/model/navigation.ts:26-147]().
- **Search Engine**: `filterNavigationItems` performs a case-insensitive search across `label`, `description`, `heading`, `summary`, and `searchDescription` fields [src/features/settings/model/navigation.ts:7-19]().
- **Routing**: Navigation state is synced with the URL hash. The system includes section routing helpers to ensure backward compatibility for old links [tests/optionsNavigation.test.ts:70-92]().

## Automated UI Testing

The settings interface is validated via `scripts/testing/run-settings-center-ui-test.cjs`, which uses Playwright to verify:
- **Navigation Matrix**: Ensures all sections (General, Services, Translation, etc.) are reachable and display correct titles [scripts/testing/run-settings-center-ui-test.cjs:67-85]().
- **Configuration Integrity**: Asserts that exported JSON contains all required credential fields and excludes runtime-only fields [scripts/testing/run-settings-center-ui-test.cjs:112-133]().
- **Storage Encryption**: Inspects IndexedDB to ensure records like `local:config` and credentials are present and correctly handled [scripts/testing/run-settings-center-ui-test.cjs:112-118]().
- **Cache Management Isolation**: Verifies that cache management UI is only accessible within the "Advanced Settings" section and not exposed as a separate navigation item [tests/settingsUiArchitecture.test.ts:131-140]().

**Sources:** [src/features/settings/model/navigation.ts:26-147](), [scripts/testing/run-settings-center-ui-test.cjs:67-133](), [tests/settingsUiArchitecture.test.ts:131-140]()

---

# Page: Popup Layout Workbench

# Popup Layout Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



This page details the implementation of the Popup Layout Workbench, a subsystem within FluentRead that allows users to customize the layout and visibility of modules and quick features in the extension's popup interface. It covers the core Vue components involved, the composable for drag-and-drop reordering, and the logic for normalizing and testing the order of these UI elements.

## Overview

The Popup Layout Workbench provides a visual editor for users to arrange the various sections (modules) and quick action buttons (quick features) that appear in the FluentRead browser extension popup. This includes drag-and-drop functionality, keyboard-based reordering, and toggling the visibility of individual items. The system is designed to be flexible, allowing for different interface skins and ensuring accessibility.

The primary components are:
*   `PopupLayoutEditor.vue`: The main editor interface where users manage the order and visibility of popup items.
*   `PopupLayoutPreview.vue`: A live preview of the popup layout, reflecting changes made in the editor [src/features/settings/ui/components/PopupLayoutPreview.vue:2-6]().
*   `PopupLayoutPreviewItem.vue`: A reusable component for individual draggable items within the preview.
*   `usePopupLayoutReorder.ts`: A Vue composable that encapsulates the drag-and-drop and keyboard reordering logic.

## Architecture and Data Flow

The Popup Layout Workbench is integrated into the `InterfaceSettings.vue` component, which is part of the broader settings center [src/features/settings/ui/InterfaceSettings.vue:77-80](). The `InterfaceSettings.vue` component orchestrates the `PopupLayoutEditor` and `PopupLayoutPreview` components, passing configuration data and handling updates to the popup layout order and visibility [src/features/settings/ui/InterfaceSettings.vue:117-148]().

The data flow for layout customization involves:
1.  **Configuration**: The current popup module and quick feature orders (`props.config.popupModuleOrder` and `props.config.popupQuickFeatureOrder`) are passed down from `InterfaceSettings.vue` to `PopupLayoutPreview.vue` and `PopupLayoutEditor.vue` [src/features/settings/ui/InterfaceSettings.vue:121-124]().
2.  **Editing**:
    *   In `PopupLayoutEditor.vue`, users can drag and drop items, use keyboard shortcuts, or click buttons to change the order or visibility of modules/features.
    *   These actions trigger `update:order` or `update:visibility` events.
3.  **Preview**: `PopupLayoutPreview.vue` receives the updated order and visibility data and renders a scaled, interactive representation of the popup [src/features/settings/ui/components/PopupLayoutPreview.vue:118-124](). It also uses the `usePopupLayoutReorder` composable to allow direct drag-and-drop reordering within the preview itself [src/features/settings/ui/components/PopupLayoutPreview.vue:132]().
4.  **Persistence**: The `InterfaceSettings.vue` component listens for these update events and applies the changes to the application's configuration, which is then persisted.

### Diagram: Popup Layout Workbench Component Interaction

```mermaid
graph TD
    A["InterfaceSettings.vue"] --> B["Popup Layout Workbench"]
    B --> C["PopupLayoutEditor.vue"]
    B --> D["PopupLayoutPreview.vue"]
    D --> E["PopupLayoutPreviewItem.vue"]
    C -- "update:order, update:visibility events" --> A
    D -- "update:moduleOrder, update:quickFeatureOrder, edit:scope events" --> A
    C -- "items, order, defaultOrder, scope, copyPrefix props" --> C
    D -- "skin, skinLabel, moduleItems, moduleOrder, quickFeatureItems, quickFeatureOrder, editScope props" --> D
    C -- "usePopupLayoutReorder" --> F["usePopupLayoutReorder.ts"]
    D -- "usePopupLayoutReorder" --> F
    E -- "controller prop" --> F
    A -- "config prop" --> C
    A -- "config prop" --> D
```
Sources:
*   [src/features/settings/ui/InterfaceSettings.vue:118-128]()
*   [src/features/settings/ui/components/PopupLayoutPreview.vue:143-157]()
*   [src/features/settings/ui/usePopupLayoutReorder.ts:18-148]()

## Key Components and Functions

### `PopupLayoutEditor.vue`

This component provides the primary interface for users to customize the popup layout. It displays two lists: "visible items" and "hidden items".

*   **Props**:
    *   `items`: An array of items, each representing a module or quick feature with `id`, `label`, `description`, `visible`, and `required` properties.
    *   `order`: The current ordered list of item IDs.
    *   `defaultOrder`: The default ordered list of item IDs.
    *   `scope`: Indicates whether the editor is managing `popupModule` or `quickFeature` items.
    *   `copyPrefix`: A string used for i18n keys.
*   **Events**:
    *   `update:order`: Emitted when the order of items changes.
    *   `update:visibility`: Emitted when an item's visibility changes.
*   **Functionality**:
    *   **Drag-and-Drop**: Items in the "visible items" list can be dragged and dropped to reorder them.
    *   **Keyboard Reordering**: Users can use arrow keys on the drag handle to move items up or down.
    *   **Visibility Toggle**: Buttons are provided to hide visible items or add hidden items back to the visible list.
    *   **Restore Default**: A button to reset the order to its default state.
    *   **Accessibility**: Uses `aria-live="polite"` for announcements and `aria-label` for interactive elements.

### `PopupLayoutPreview.vue`

This component renders a scaled, interactive preview of the popup based on the current layout configuration [src/features/settings/ui/components/PopupLayoutPreview.vue:2-6]().

*   **Props**:
    *   `skin`, `skinLabel`: Information about the selected interface skin for visual consistency [src/features/settings/ui/components/PopupLayoutPreview.vue:144-145]().
    *   `moduleItems`, `moduleOrder`: Data and order for popup modules [src/features/settings/ui/components/PopupLayoutPreview.vue:146-147]().
    *   `quickFeatureItems`, `quickFeatureOrder`: Data and order for quick features [src/features/settings/ui/components/PopupLayoutPreview.vue:148-149]().
    *   `editScope`: Indicates whether the user is currently editing `popupModule` or `quickFeature` [src/features/settings/ui/components/PopupLayoutPreview.vue:150]().
*   **Events**:
    *   `update:moduleOrder`, `update:quickFeatureOrder`: Emitted when the order changes within the preview [src/features/settings/ui/components/PopupLayoutPreview.vue:154-155]().
    *   `edit:scope`: Emitted to switch the active editing scope between modules and quick features [src/features/settings/ui/components/PopupLayoutPreview.vue:156]().
*   **Functionality**:
    *   **Live Rendering**: Displays a miniature version of the popup, showing how modules and quick features are arranged and which ones are visible [src/features/settings/ui/components/PopupLayoutPreview.vue:8-124]().
    *   **Interactive Drag-and-Drop**: Users can directly drag and drop items within the preview to reorder them, using `PopupLayoutPreviewItem.vue` and `usePopupLayoutReorder` [src/features/settings/ui/components/PopupLayoutPreview.vue:26-28](), [src/features/settings/ui/components/PopupLayoutPreview.vue:95-97]().
    *   **Scope Switching**: A button allows switching to edit quick features directly from the preview [src/features/settings/ui/components/PopupLayoutPreview.vue:87-91]().

### `PopupLayoutPreviewItem.vue`

A generic component used within `PopupLayoutPreview.vue` to make individual layout elements draggable and reorderable.

*   **Props**:
    *   `item`: The data for the item being rendered.
    *   `editable`: Boolean indicating if the item is currently editable (draggable).
    *   `controller`: An instance of the `usePopupLayoutReorder` composable to manage drag/drop events.
    *   `axis`: Specifies the drag axis (`x` or `y`).
*   **Functionality**:
    *   Wraps content to make it draggable.
    *   Provides a drag handle for accessibility and visual indication.
    *   Handles `dragstart`, `dragover`, `drop`, `dragend`, and keyboard events, delegating to the `controller`.

### `usePopupLayoutReorder.ts`

This composable provides the core logic for drag-and-drop and keyboard-based reordering of layout items. It is designed to be agnostic to the specific UI elements and focuses solely on managing the order of IDs.

*   **`PopupLayoutReorderOptions`**: An interface defining the required options for the composable:
    *   `order()`: A function that returns the current full order of all items (visible and hidden).
    *   `visibleIds()`: A function that returns the IDs of currently visible items.
    *   `onUpdate(order: string[], movedId: string)`: A callback function invoked when the order changes.
*   **State**:
    *   `draggedItem`: The ID of the item currently being dragged.
    *   `dropTarget`: The ID of the item over which the dragged item is hovering.
    *   `dropPosition`: Indicates whether the dragged item should be placed `before` or `after` the `dropTarget`.
*   **Key Functions**:
    *   `start(event: DragEvent, id: string)`: Initiates a drag operation, setting `draggedItem` and `dataTransfer` properties.
    *   `over(event: DragEvent, id: string, axis: PopupLayoutDropAxis)`: Handles `dragover` events, determining the `dropTarget` and `dropPosition` based on the event coordinates and axis.
    *   `drop(event: DragEvent, id: string, axis: PopupLayoutDropAxis)`: Finalizes a drag-and-drop operation, reordering the visible items and calling `onUpdate`.
    *   `finish()`: Resets the drag state.
    *   `move(id: string, offset: -1 | 1)`: Reorders an item using keyboard input, moving it up or down within the visible items list.
    *   `reorderVisibleSlots(...)`: A crucial helper that reorders only the *visible* items while preserving the relative positions of *hidden* items within the overall order. This ensures that hidden items maintain their "slot" in the full order, so they reappear in a predictable place if made visible again.
    *   `visibleOrder(order: readonly string[])`: Filters the full order to return only the IDs of currently visible items, handling duplicates and unregistered IDs.

### Diagram: `usePopupLayoutReorder` Logic

```mermaid
graph TD
    A["User Action: Drag Start / Key Press"] --> B["usePopupLayoutReorder"]
    B -- "start(event, id)" --> C["Set draggedItem"]
    B -- "move(id, offset)" --> D["Calculate new visible index"]

    C --> E["Drag Over Event"]
    E -- "over(event, id, axis)" --> F["Determine dropTarget and dropPosition"]
    F -- "getDropPosition(event, axis)" --> G["Calculate midpoint of target element"]

    F --> H["Drop Event"]
    H -- "drop(event, id, axis)" --> I["Call reorderVisibleSlots"]
    D --> I

    I -- "reorderVisibleSlots(fullOrder, sourceId, targetId, position)" --> J["Filter fullOrder to get visible items"]
    J --> K["Reorder visible items array"]
    K --> L["Map reordered visible items back to fullOrder, preserving hidden items' positions"]
    L --> M["options.onUpdate(newFullOrder, movedId)"]
    M --> N["Update Configuration"]

    H --> O["finish()"]
    O --> P["Reset draggedItem, dropTarget, dropPosition"]
```
Sources:
*   [src/features/settings/ui/usePopupLayoutReorder.ts:1-148]()

## Module/Quick-Feature Order Normalization

Order normalization is handled by functions such as `normalizePopupModuleOrder` and `normalizePopupQuickFeatureOrder` defined in `src/core/config/interfaceAppearance.ts` [src/core/config/interfaceAppearance.ts:186-215]() and tested extensively in `tests/interfaceAppearance.test.ts` [tests/interfaceAppearance.test.ts:100-157](). This is crucial for robustness, ensuring that:
1.  Only registered items are included in the order [tests/interfaceAppearance.test.ts:100-115]().
2.  Duplicate entries are removed [tests/interfaceAppearance.test.ts:100-115]().
3.  Any new items not yet present in the saved `order` are appended to the end [tests/interfaceAppearance.test.ts:100-115]().

This normalization guarantees that the UI always displays a consistent and valid set of items, even if the underlying configuration has become stale or contains invalid entries.

Sources:
*   [src/core/config/interfaceAppearance.ts:186-215]()
*   [tests/interfaceAppearance.test.ts:100-157]()

## Drag-and-Drop Tests

Reordering behavior is verified via unit tests (e.g., in `tests/interfaceAppearance.test.ts` and related workbench tests) which cover various scenarios:

*   **Reordering visible slots while preserving hidden entries**: Verifies that hidden items maintain their relative positions when visible items are reordered [tests/interfaceAppearance.test.ts:100-157]().
*   **Handling invalid input**: Tests that unknown IDs, duplicate registrations, and malformed arrays are handled gracefully without causing errors or incorrect updates.
*   **Normalization consistency**: Confirms that default lists align with expected registry schemas.

These tests are critical for ensuring the reliability and predictability of the drag-and-drop functionality, which is a central part of the Popup Layout Workbench's user experience.

Sources:
*   [tests/interfaceAppearance.test.ts:1-183]()

---

# Page: Interface Skins and Theming

# Interface Skins and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/config/index.md](docs/config/index.md)
- [entrypoints/options/index.html](entrypoints/options/index.html)
- [entrypoints/options/main.ts](entrypoints/options/main.ts)
- [entrypoints/popup/main.ts](entrypoints/popup/main.ts)
- [src/app/popup/PopupApp.vue](src/app/popup/PopupApp.vue)
- [src/app/popup/popup.css](src/app/popup/popup.css)
- [src/core/config/interfaceAppearance.ts](src/core/config/interfaceAppearance.ts)
- [src/features/settings/ui/InterfaceSettings.vue](src/features/settings/ui/InterfaceSettings.vue)
- [src/features/settings/ui/components/InterfaceSkinPreview.vue](src/features/settings/ui/components/InterfaceSkinPreview.vue)
- [src/features/settings/ui/components/PopupLayoutPreview.vue](src/features/settings/ui/components/PopupLayoutPreview.vue)
- [src/ui/styles/interface-skins.css](src/ui/styles/interface-skins.css)
- [src/ui/styles/interface-skins/cheese.css](src/ui/styles/interface-skins/cheese.css)
- [src/ui/styles/interface-skins/compact.css](src/ui/styles/interface-skins/compact.css)
- [src/ui/styles/interface-skins/matcha.css](src/ui/styles/interface-skins/matcha.css)
- [src/ui/styles/interface-skins/midnight.css](src/ui/styles/interface-skins/midnight.css)
- [src/ui/styles/interface-skins/minimal.css](src/ui/styles/interface-skins/minimal.css)
- [src/ui/styles/interface-skins/ocean.css](src/ui/styles/interface-skins/ocean.css)
- [src/ui/styles/interface-skins/palette.css](src/ui/styles/interface-skins/palette.css)
- [src/ui/styles/interface-skins/paper.css](src/ui/styles/interface-skins/paper.css)
- [styles/theme.css](styles/theme.css)
- [tests/interfaceAppearance.test.ts](tests/interfaceAppearance.test.ts)

</details>



This page details FluentRead's interface skin and theming system, covering the configuration registries in `src/core/config/interfaceAppearance.ts](), the CSS modules that define each skin (`src/ui/styles/interface-skins.css](), `src/ui/styles/interface-skins/minimal.css](), `src/ui/styles/interface-skins/compact.css]()), the `InterfaceSkinPreview` and `InterfaceBackdrop` Vue components used for visual previews, and the global CSS tokens in `styles/theme.css`() that support dark mode. The system allows users to customize the appearance of the extension's popup and options pages.

---

## 1. Interface Skin Configuration & Registries

The core of the interface skin system is defined in `src/core/config/interfaceAppearance.ts](). This file acts as a single source of truth for pluggable skins, popup module layouts, and column visibility configurations. It maintains registries for interface skin groups, individual skin options, and their associated metadata.

### Skin Groups and Options

Interface skins are categorized into two main groups: `'utility'` and `'palette'` [src/core/config/interfaceAppearance.ts:8-19]().

- **Utility Skins**: Focus on efficiency and readability, offering familiar, minimal, compact, and high-contrast options.
- **Palette Skins**: Emphasize aesthetic styles with colors, backgrounds, and small patterns (e.g., cheese, ocean, matcha, sakura, midnight, paper, aurora, arcade, sunset).

The `interfaceSkinOptions` array [src/core/config/interfaceAppearance.ts:21-175]() defines each available skin with properties such as:
- `value`: A unique identifier for the skin (e.g., `'default'`, `'minimal'`, `'ocean'`) [src/core/config/interfaceAppearance.ts:23, 34, 78]().
- `motif`: A string indicating a background motif, often matching the `value` for palette skins or `'none'` for utility skins [src/core/config/interfaceAppearance.ts:24, 35, 79]().
- `label` and `description`: User-facing text for the skin [src/core/config/interfaceAppearance.ts:25-26, 36-37]().
- `group`: The category the skin belongs to (`'utility'` or `'palette'`) [src/core/config/interfaceAppearance.ts:27, 38]().
- `kind`: General classification (`'default'`, `'minimal'`, `'compact'`, `'contrast'`, `'palette'`) [src/core/config/interfaceAppearance.ts:28, 39]().
- `popupHeight`: Always `'content'`, indicating the popup height adapts to its content dynamically [src/core/config/interfaceAppearance.ts:29, 40]().
- `popupWidth`: The default width for the popup when this skin is active (e.g., `360` for `'default'`, `350` for `'minimal'`, `340` for `'compact'`) [src/core/config/interfaceAppearance.ts:30, 41, 52]().
- `preview`: An object containing color values (`canvas`, `surface`, `accent`, `ink`) used for rendering a miniature preview of the skin [src/core/config/interfaceAppearance.ts:31, 42]().

The `interfaceSkinByValue` Map provides quick lookup for skin options by their `value` [src/core/config/interfaceAppearance.ts:182-184]().

### Normalization Functions

Several functions are provided to normalize and manage skin-related configurations:
- `normalizeInterfaceSkin(skin: string | null | undefined)`: Ensures that the selected skin is a registered one, defaulting to `'default'` if an unknown or invalid skin is provided.
- `interfaceSkinUsesContentHeight(skin: InterfaceSkin)`: Returns `true` for all registered skins, indicating that the popup height is content-driven.
- `interfaceSkinPopupWidth(skin: InterfaceSkin)`: Returns the `popupWidth` for a given skin, defaulting to `360` if the skin is not found.

These normalization functions are tested in `tests/interfaceAppearance.test.ts`() to ensure correct behavior and fallback mechanisms [tests/interfaceAppearance.test.ts:167-183]().

#### Interface Skin Configuration Flow

```mermaid
graph TD
    "A[User selects skin in Options]" --> "B{Config.interfaceSkin}"
    "B -- Stored value" --> "C[src/core/config/interfaceAppearance.ts::interfaceSkinOptions]"
    "C -- Lookup skin metadata" --> "D[getInterfaceSkinOption]"
    "D -- Apply to UI" --> "E[Popup/Options Root Element]"
    "E -- data-interface-skin attribute" --> "F[src/ui/styles/interface-skins.css]"
    "F -- Imports specific skin CSS" --> "G[src/ui/styles/interface-skins/minimal.css]"
    "G -- Applies styles based on attribute" --> "E"
    "B -- Normalization" --> "H[normalizeInterfaceSkin]"
    "H -- Ensures valid skin" --> "B"
```
Sources:
- `src/core/config/interfaceAppearance.ts`
- `tests/interfaceAppearance.test.ts`
- `src/ui/styles/interface-skins.css`

---

## 2. Interface Skin CSS Modules

The visual implementation of interface skins is handled through dedicated CSS modules located in `src/ui/styles/interface-skins/`().

### Central Assembly

`src/ui/styles/interface-skins.css`() acts as the central assembly point, importing all individual skin CSS files [src/ui/styles/interface-skins.css:8-21](). This file also includes global rules that apply to all skins, such as ensuring popup height adapts to content and handling multi-language text wrapping [src/ui/styles/interface-skins.css:23-51]().

### Individual Skin Modules

Each skin has its own CSS file, targeting the root attribute `[data-interface-skin="..."]`:
- `src/ui/styles/interface-skins/minimal.css`(): Defines styles for the `'minimal'` skin, focusing on whitespace, light gray controls, and rounded corners without heavy box shadows [src/ui/styles/interface-skins/minimal.css:1-38]().
- `src/ui/styles/interface-skins/compact.css`(): Implements the `'compact'` style by reducing spacing, padding, and control heights for high-frequency operations [src/ui/styles/interface-skins/compact.css:1-120]().
- `src/app/popup/popup.css`(): Defines the base layout structure, default color system, and responsiveness rules for the popup shell [src/app/popup/popup.css:1-50]().

Sources:
- `src/ui/styles/interface-skins.css`
- `src/ui/styles/interface-skins/minimal.css`
- `src/ui/styles/interface-skins/compact.css`
- `src/app/popup/popup.css`

---

## 3. Visual Preview Subsystem

To allow users to preview skins before applying them, FluentRead uses specialized Vue components located across `src/features/settings/ui/components/` and `src/ui/components/`.

### InterfaceSkinPreview and InterfaceBackdrop

- **`InterfaceSkinPreview.vue`**: Renders a miniature, non-interactive example of the currently selected interface skin in the settings center [src/features/settings/ui/InterfaceSettings.vue:18-23](). It dynamically sets CSS variables (`--skin-preview-canvas`, `--skin-preview-surface`, `--skin-preview-accent`, `--skin-preview-ink`) based on the `preview` property of the selected `InterfaceSkinOption` [src/features/settings/ui/InterfaceSettings.vue:49-57]().
- **`InterfaceBackdrop.vue`**: Used within `InterfaceSkinPreview` and `PopupApp.vue` to render background motifs for palette skins [src/app/popup/PopupApp.vue:23](), [src/features/settings/ui/InterfaceSettings.vue:59](). It accepts a `motif` prop corresponding to the skin's motif attribute.
- **`PopupLayoutPreview.vue`**: In the layout workbench, this component renders a scaled interactive preview of the popup module order and quick feature cards, updating dynamically when items are reordered or toggled [src/features/settings/ui/components/PopupLayoutPreview.vue:8-124]().

#### Preview Subsystem Data Flow

```mermaid
graph TD
    "A[InterfaceSettings.vue]" --> "B[InterfaceSkinPreview.vue]"
    "B -- props: skin" --> "C[InterfaceBackdrop.vue]"
    "C -- renders motif background" --> "D[Preview Canvas DOM]"
    "A[InterfaceSettings.vue]" --> "E[PopupLayoutPreview.vue]"
    "E -- props: moduleOrder/quickFeatureOrder" --> "F[PopupLayoutPreviewItem.vue]"
```
Sources:
- `src/features/settings/ui/InterfaceSettings.vue`
- `src/features/settings/ui/components/PopupLayoutPreview.vue`
- `src/ui/components/InterfaceBackdrop.vue`

---

## 4. Global Theming, Tokens, and Dark Mode

FluentRead supports light and dark modes through CSS custom properties defined in `styles/theme.css`().

### CSS Tokens

`styles/theme.css`() defines a set of root variables (`--fr-bg-color`, `--fr-text-color`, `--fr-border-color`, `--fr-hover-color`) governing the global canvas and component base states [styles/theme.css:2-14](). 

The `:root.dark` selector overrides these variables for dark mode, mapping them to dark background layers and lighter text colors while instructing the browser via `color-scheme: dark` [styles/theme.css:23-39]().

### Element Plus and Custom Component Adaptation

Third-party UI components (such as Element Plus dropdowns, inputs, and dialogs) are styled via explicit selectors in `styles/theme.css`() to ensure they respect the active theme and dark mode states without flash-of-unstyled-content (FOUC) [styles/theme.css:41-149](). Smooth transitions are applied to `background-color`, `color`, and `border-color` properties across all elements [styles/theme.css:151-153]().

Sources:
- `styles/theme.css`

---

# Page: Injected Content UI Components

# Injected Content UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/features/floating-ball/content/runtime.ts](src/features/floating-ball/content/runtime.ts)
- [src/features/floating-ball/ui/FloatingBall.vue](src/features/floating-ball/ui/FloatingBall.vue)
- [src/features/full-page-translation/progress.ts](src/features/full-page-translation/progress.ts)
- [src/features/full-page-translation/ui/TranslationProgressPanel.vue](src/features/full-page-translation/ui/TranslationProgressPanel.vue)
- [src/ui/components/FeatureEnableCard.vue](src/ui/components/FeatureEnableCard.vue)
- [tests/contentUiRuntime.test.ts](tests/contentUiRuntime.test.ts)
- [tests/floatingUiPresentation.test.ts](tests/floatingUiPresentation.test.ts)
- [tests/fullPageTranslationProgress.test.ts](tests/fullPageTranslationProgress.test.ts)

</details>



FluentRead utilizes **Shadow DOM** to inject UI components into host pages, ensuring that the extension's styles do not conflict with the website's CSS and vice-versa. These components are managed by a central `createVueShadowUi` utility and coordinated through the content script lifecycle [src/features/floating-ball/content/runtime.ts:18]().

## Architecture Overview

The injected UI layer consists of several Vue components mounted into isolated Shadow Roots. The lifecycle of these components (mounting/unmounting) is governed by the user's configuration and runtime state.

### System Entity Map: UI to Code

The following diagram maps high-level UI features to their respective implementation classes and utility controllers.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["FloatingBall"]
      B["SelectionTranslator"]
      C["AreaTranslator"]
      D["TranslationProgressPanel"]
      E["PageNotice"]
      F["ReadingPanel"]
    end

    subgraph "CodeEntitySpace"
      A --> FB_VUE["FloatingBall.vue"]
      A --> FB_RUNTIME["floating-ball/content/runtime.ts"]
      
      B --> ST_VUE["SelectionTranslator.vue"]
      B --> ST_RUNTIME["selection-translation/content/runtime.ts"]
      B --> ST_CORE["selection-translation/core.ts"]
      
      C --> AT_VUE["AreaTranslator.vue"]
      C --> AT_RUNTIME["area-translation/content/runtime.ts"]
      C --> AT_CORE["area-translation/core.ts"]

      D --> TPP_VUE["TranslationProgressPanel.vue"]
      D --> TPP_RUNTIME["full-page-translation/content/progressPanel.ts"]
      D --> TPP_PROGRESS["full-page-translation/progress.ts"]

      E --> PN_VUE["PageNotice.vue"]
      E --> PN_RUNTIME["page-notice/content/runtime.ts"]

      F --> RP_VUE["ReadingPanel.vue"]
      F --> RP_RUNTIME["reading-assistant/content/runtime.ts"]
    end

    FB_RUNTIME --> SHADOW_UI["platform/shadow-ui.ts"]
    ST_RUNTIME --> SHADOW_UI
    AT_RUNTIME --> SHADOW_UI
    TPP_RUNTIME --> SHADOW_UI
    PN_RUNTIME --> SHADOW_UI
    RP_RUNTIME --> SHADOW_UI
```
**Sources:** `src/features/floating-ball/content/runtime.ts:1-19()`, `src/features/floating-ball/ui/FloatingBall.vue:1-6()`, `src/features/full-page-translation/ui/TranslationProgressPanel.vue:1-6()`, `src/features/full-page-translation/progress.ts:1-6()`, `src/platform/shadow-ui.ts:1-19()`

---

## FloatingBall Component

The `FloatingBall` serves as the primary entry point for page-level actions. It supports dragging, position persistence, and triggers full-page translation [src/features/floating-ball/ui/FloatingBall.vue:3-5]().

### Key Implementation Details
- **Position Persistence:** The ball detects its side (`left` or `right`) and vertical position (`draggedY`). Changes are persisted to `config.floatingBallPosition` via `requestConfigPatch` [src/features/floating-ball/content/runtime.ts:65-68]().
- **Drag Logic:** Uses `PointerEvents` (`startDrag`, `handlePointerMove`) with a `DRAG_THRESHOLD` of 6px to distinguish between clicks and drags [src/features/floating-ball/ui/FloatingBall.vue:79-80](), [src/features/floating-ball/ui/FloatingBall.vue:169-192]().
- **Event Orchestration:** Toggling translation via the ball calls `autoTranslateEnglishPage()` or `restoreOriginalContent()` [src/features/floating-ball/content/runtime.ts:74-78]().
- **Shadow DOM Mode:** The Floating Ball UI is mounted with `mode: 'closed'` to prevent host page scripts from dispatching synthetic clicks to its controls [src/features/floating-ball/content/runtime.ts:82]().

### Component Data Flow
```mermaid
sequenceDiagram
    participant User
    participant FB_VUE as "FloatingBall.vue"
    participant FB_RUNTIME as "floating-ball/content/runtime.ts"
    participant Config as "services/config/store.ts"
    participant FullPageTrans as "full-page-translation/public.ts"

    User->>FB_VUE: "Pointer Down + Move"
    FB_VUE->>FB_VUE: "updatePositionStyle()"
    User->>FB_VUE: "Pointer Up"
    FB_VUE->>FB_RUNTIME: "onPositionChanged(newPosition)"
    FB_RUNTIME->>Config: "requestConfigPatch({floatingBallPosition: newPosition})"
    
    User->>FB_VUE: "Click Translate Icon"
    FB_VUE->>FB_RUNTIME: "onTranslationToggle(isTranslating)"
    alt isTranslating is true
        FB_RUNTIME->>FullPageTrans: "autoTranslateEnglishPage()"
    else isTranslating is false
        FB_RUNTIME->>FullPageTrans: "restoreOriginalContent()"
    end
    FB_RUNTIME->>FB_VUE: "setTranslationState(isTranslating)"
```
**Sources:** `src/features/floating-ball/ui/FloatingBall.vue:79-192()`, `src/features/floating-ball/content/runtime.ts:50-96()`

---

## SelectionTranslator Component

The `SelectionTranslator` handles text selection, dictionary lookups (Word Learning Cards), and Text-to-Speech (TTS). It uses `requestAnimationFrame` to merge high-frequency `selectionchange` and `pointerup` events.

### Selection Geometry and Triggering
The component uses `calculateSelectionPopupPosition` to anchor the UI relative to the user's selection while keeping it within the viewport.
- **Trigger Modes:** Supports `direct` (immediate), `icon` (default), and `dot` (compact) trigger modes defined in `selectionTranslatorTrigger`.
- **Multi-line handling:** It uses `chooseSelectionRect` to find the visual end of a selection (forward or backward) to place the trigger icon correctly.
- **Exclusion Zones:** It ignores selections within `input`, `textarea`, `code`, `pre`, or elements with `contenteditable` via `shouldIgnoreSelection`.

### Word Learning Cards
When a single word is selected, the component fetches detailed dictionary data. The data sourcing follows a fallback chain:
1. **ECDICT:** Built-in offline high-frequency dictionary.
2. **Youdao:** Web query interface for phonetics and Chinese definitions.
3. **Free Dictionary API / Datamuse / Wiktionary:** Fallbacks for IPA, audio, and English definitions.

### TTS Pipeline
1. **Normalization:** Language codes are mapped to BCP 47 tags via `normalizeSpeechLanguage`.
2. **Synthesis Chain:** 
    - **Edge TTS:** Primary high-quality voice source.
    - **Browser Speech:** Fallback to `SpeechSynthesis`.
    - **Google TTS:** Final URL-based fallback.
3. **Request Isolation:** Uses `SelectionRequestTokenGate` to ensure late-arriving translation results from previous selections do not overwrite current UI state.

**Sources:** `src/features/selection-translation/ui/SelectionTranslator.vue:1-80()`

---

## AreaTranslator Component

The `AreaTranslator` provides a crosshair UI for selecting screen regions to perform OCR and in-place translation.

- **Capture:** Utilizes `captureVisibleAreaInExtension` which sends a `fluentReadAreaCapture` message to the background script to take a tab screenshot.
- **Translation:** The captured image and coordinates are sent to `translateCapturedAreaInExtension`, returning OCR lines with background color data for inpainting.
- **Mounting:** Controlled by `config.selectionAreaEnabled` and mounted at a high `zIndex` (2,147,483,647) to overlay all page content.
- **Hotkey:** The area translation is triggered by `Shift+Z` [tests/areaTranslationCore.test.ts:6](). The `isAreaHotkey` and `isAreaZKey` functions handle the key press and release events [tests/areaTranslationCore.test.ts:5-16]().
- **Area Geometry:** `normalizeAreaRect` ensures the selected area is within the viewport and `isUsableAreaRect` filters out small, accidental selections [tests/areaTranslationCore.test.ts:18-35](). `areaRectToImageCrop` maps CSS viewport rectangles to high DPI screenshot pixel coordinates [tests/areaTranslationCore.test.ts:37-47]().

**Sources:** `src/features/area-translation/core.ts:1-5()`, `tests/areaTranslationCore.test.ts:1-48()`

---

## Translation Progress Panel

The `TranslationProgressPanel` (`TranslationProgressPanel.vue`) displays the status of full-page translation [src/features/full-page-translation/ui/TranslationProgressPanel.vue:2-6]().

### Key Implementation Details
- **Visibility Logic:** The panel is visible (`isVisible`) if there's an active translation session that hasn't been dismissed by the user [src/features/full-page-translation/ui/TranslationProgressPanel.vue:98-99]().
- **Active Work vs. Compact State:**
    - `hasActiveFullPageTranslationWork` determines if there are active or queued translation tasks [src/features/full-page-translation/progress.ts:51-54]().
    - `shouldShowCompactFullPageTranslationStatus` triggers a compact checkmark display when only offscreen candidates remain and the floating ball is disabled [src/features/full-page-translation/progress.ts:58-62](), [tests/floatingUiPresentation.test.ts:86-98]().
- **Progress Data:** Subscribes to `FullPageTranslationProgress` updates via `subscribeFullPageTranslationProgress` [src/features/full-page-translation/ui/TranslationProgressPanel.vue:123-126]().
- **Theming:** Adapts to the user's configured theme (`dark`, `light`, `auto`) and system dark mode preference [src/features/full-page-translation/ui/TranslationProgressPanel.vue:89-91]().
- **Dismissal:** Users can dismiss the panel for the current session via a close action [src/features/full-page-translation/ui/TranslationProgressPanel.vue:58-62](), [src/features/full-page-translation/ui/TranslationProgressPanel.vue:117]().

### Progress State Management
The `progress.ts` module manages state:
- **Session Isolation:** Uses `sessionId` to distinguish between different translation sessions [src/features/full-page-translation/progress.ts:65-66](), [tests/fullPageTranslationProgress.test.ts:63-78]().
- **Normalization:** Ensures counts are non-negative integers [src/features/full-page-translation/progress.ts:46-48](), [tests/fullPageTranslationProgress.test.ts:105-114]().
- **Subscription Model:** Provides subscription handlers with cloned snapshots and error isolation [src/features/full-page-translation/progress.ts:33-39](), [tests/fullPageTranslationProgress.test.ts:118-145]().

**Sources:** `src/features/full-page-translation/ui/TranslationProgressPanel.vue:1-140()`, `src/features/full-page-translation/progress.ts:1-125()`, `tests/floatingUiPresentation.test.ts:86-98()`, `tests/fullPageTranslationProgress.test.ts:1-157()`

---

## Page Notices and Reading Panel

In addition to translation controls, the injected UI layer supports auxiliary components:
- **Page Notice (`PageNotice.vue`):** Surfaces site-specific notices, error messages, or fallback notifications when full-page translation encounters blocking conditions.
- **Reading Panel (`ReadingPanel.vue`):** Provides an interactive sidebar or overlay for the Reading Assistant feature, supporting AI-powered conversation streams and reading reports.

**Sources:** `src/features/reading-assistant/content/runtime.ts:1-15()`, `src/features/page-notice/content/runtime.ts:1-15()`

---

## Platform Helpers and Shadow DOM Management

All components are wrapped using `createVueShadowUi` from `src/platform/shadow-ui.ts` to ensure strict isolation. Styles are bundled via scoped CSS and shared tokens in `page.css`.

| Component | Host ID | Shadow DOM Mode | Z-Index |
| :--- | :--- | :--- | :--- |
| Floating Ball | `fluent-read-floating-ball-container` | `closed` | Default |
| Selection Translator | `fluent-read-selection-translator-container` | `closed` | 2,147,483,646 |
| Area Translator | `fluent-read-area-translator-container` | `closed` | 2,147,483,647 |
| Translation Progress Panel | `fluent-read-translation-progress-panel-container` | `closed` | 2,147,483,645 |

**Sources:** `src/platform/shadow-ui.ts:1-40()`, `src/features/floating-ball/content/runtime.ts:50-82()`, `tests/contentUiRuntime.test.ts:108-112()`

---

# Page: Internationalization (UI i18n)

# Internationalization (UI i18n)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/i18n/index.ts](src/core/i18n/index.ts)
- [src/core/i18n/language.ts](src/core/i18n/language.ts)
- [src/core/i18n/messages/en-US.ts](src/core/i18n/messages/en-US.ts)
- [src/core/i18n/messages/es-ES.ts](src/core/i18n/messages/es-ES.ts)
- [src/core/i18n/messages/fr-FR.ts](src/core/i18n/messages/fr-FR.ts)
- [src/core/i18n/messages/ja-JP.ts](src/core/i18n/messages/ja-JP.ts)
- [src/core/i18n/messages/ko-KR.ts](src/core/i18n/messages/ko-KR.ts)
- [src/core/i18n/messages/legacy-overrides.ts](src/core/i18n/messages/legacy-overrides.ts)
- [src/core/i18n/messages/ru-RU.ts](src/core/i18n/messages/ru-RU.ts)
- [src/core/i18n/messages/zh-CN.ts](src/core/i18n/messages/zh-CN.ts)
- [src/core/i18n/types.ts](src/core/i18n/types.ts)
- [src/ui/components/UiLanguageOnboarding.vue](src/ui/components/UiLanguageOnboarding.vue)
- [src/ui/components/UiLanguageSelector.vue](src/ui/components/UiLanguageSelector.vue)
- [src/ui/i18n.ts](src/ui/i18n.ts)
- [tests/i18n.test.ts](tests/i18n.test.ts)
- [tests/popupFeatureVisibility.test.ts](tests/popupFeatureVisibility.test.ts)
- [tests/test-matrix.json](tests/test-matrix.json)
- [vitest.coverage.config.ts](vitest.coverage.config.ts)

</details>



This page details the internationalization (i18n) system for the FluentRead user interface. It covers the message catalog structure across 7 locales, the `MessageCatalog` type, legacy-overrides migration dictionaries, language resolution logic, the `ui/i18n.ts` Vue plugin featuring the `v-ui-i18n` MutationObserver directive, and specialized UI components including language onboarding and selectors.

## Message Catalogs and `MessageCatalog` Type

FluentRead's UI internationalization relies on message catalogs, which are collections of key-value pairs where keys are message identifiers and values are the translated strings. These catalogs are defined in `src/core/i18n/messages/` for each supported locale.

The base language for all message catalogs is Simplified Chinese (`zh-CN`), defined in `src/core/i18n/messages/zh-CN.ts` [src/core/i18n/messages/zh-CN.ts:1-12](). Other languages, such as English (`en-US`), Japanese (`ja-JP`), Korean (`ko-KR`), French (`fr-FR`), Russian (`ru-RU`), and Spanish (`es-ES`), extend or build upon the catalog structure [src/core/i18n/messages/en-US.ts:1-13](), [src/core/i18n/messages/es-ES.ts:1-12](), [src/core/i18n/messages/fr-FR.ts:1-12](), [src/core/i18n/messages/ja-JP.ts:1-12](), [src/core/i18n/messages/ko-KR.ts:1-12](), [src/core/i18n/messages/ru-RU.ts:1-12](). This ensures that if a specific message key is missing in a localized catalog, fallback mechanisms handle the missing key gracefully.

The `MessageCatalog` type is defined as a read-only record:
```typescript
export type MessageCatalog = Readonly<Record<string, string>>;
```
This type guarantees that message catalogs remain immutable records at runtime.

Contract tests in `tests/i18n.test.ts` verify that all translated catalogs are present, correctly structured, and fully populated [tests/i18n.test.ts:33-42]().

### Message Catalog Structure

```mermaid
graph TD
    A[src/core/i18n/messages/zh-CN.ts] --> B[MessageCatalogZH["MessageCatalog zh-CN"]]
    B --> C[DEFAULT_UI_LANGUAGE]
    A --> D[src/core/i18n/messages/en-US.ts]
    D --> E[MessageCatalogEN["MessageCatalog en-US"]]
    E --> F[src/core/i18n/messages/ja-JP.ts]
    E --> G[src/core/i18n/messages/ko-KR.ts]
    E --> H[src/core/i18n/messages/fr-FR.ts]
    E --> I[src/core/i18n/messages/ru-RU.ts]
    E --> J[src/core/i18n/messages/es-ES.ts]
    F --> K[MessageCatalogJA["MessageCatalog ja-JP"]]
    G --> L[MessageCatalogKO["MessageCatalog ko-KR"]]
    H --> M[MessageCatalogFR["MessageCatalog fr-FR"]]
    I --> N[MessageCatalogRU["MessageCatalog ru-RU"]]
    J --> O[MessageCatalogES["MessageCatalog es-ES"]]

    subgraph "Message Catalogs Space"
        B
        E
        K
        L
        M
        N
        O
    end
```
Sources:
- src/core/i18n/messages/en-US.ts
- src/core/i18n/messages/es-ES.ts
- src/core/i18n/messages/fr-FR.ts
- src/core/i18n/messages/ja-JP.ts
- src/core/i18n/messages/ko-KR.ts
- src/core/i18n/messages/ru-RU.ts
- src/core/i18n/messages/zh-CN.ts
- tests/i18n.test.ts

## Legacy Overrides Migration Dictionaries

The `legacy-overrides.ts` file plays a critical role in migrating older, un-keyed UI text to the i18n system [src/core/i18n/messages/legacy-overrides.ts:1-8](). It provides dictionaries for specific UI elements that were previously hardcoded in Chinese and require explicit translation mappings across supported locales.

Key dictionaries include:
*   `providerNames`: Maps Chinese provider names to their localized brand equivalents [src/core/i18n/messages/legacy-overrides.ts:11-29]().
*   `languageBadges`: Maps shorthand language badges [src/core/i18n/messages/legacy-overrides.ts:31-34]().
*   `systemShortcutTextOverrides`: Provides localized descriptions and warnings for system shortcuts [src/core/i18n/messages/legacy-overrides.ts:37-110]().
*   `interfaceSkinTextOverrides`: Localizes interface skin titles and background descriptions [src/core/i18n/messages/legacy-overrides.ts:113-125]().

These overrides are invoked by `translateLegacyText` to ensure backward compatibility for legacy strings [tests/i18n.test.ts:11-13]().

```mermaid
graph TD
    A[LegacyChineseText] --> B{IsItKnownLegacyText?}
    B -- Yes --> C[src/core/i18n/messages/legacy-overrides.ts]
    C --> D[providerNames]
    C --> E[languageBadges]
    C --> F[systemShortcutTextOverrides]
    C --> G[interfaceSkinTextOverrides]
    D --> H[TranslatedProvider]
    E --> I[TranslatedBadge]
    F --> J[TranslatedShortcut]
    G --> K[TranslatedSkinText]
    B -- No --> L[FallbackDefault]
```
Sources:
- src/core/i18n/messages/legacy-overrides.ts
- tests/i18n.test.ts

## Language Resolution

The FluentRead UI determines its active language through a resolution pipeline combining user preferences, configuration storage, and browser locale detection.

*   `DEFAULT_UI_LANGUAGE` defaults to `'zh-CN'` [tests/i18n.test.ts:68]().
*   `normalizeUiLanguage` validates that a given locale string belongs to the supported set (`zh-CN`, `en-US`, `ja-JP`, `ko-KR`, `fr-FR`, `ru-RU`, `es-ES`), falling back to `zh-CN` on invalid input [tests/i18n.test.ts:70-81]().
*   `resolveUiLanguageFromLocale` maps browser locales (e.g., `en-GB` to `en-US`, `zh-TW` to `zh-CN`) for first-time runs [tests/i18n.test.ts:110-119]().
*   `Config` tracks `uiLanguage` and `uiLanguageSetupCompleted` [tests/i18n.test.ts:69-80]().

```mermaid
graph TD
    A[BrowserLocale] --> B[resolveUiLanguageFromLocale]
    B --> C[ConfigUiLanguage]
    C --> D[normalizeUiLanguage]
    D --> E[ValidatedLocale]
    E --> F[translateFunction]
```
Sources:
- tests/i18n.test.ts

## `ui/i18n.ts` Plugin with `v-ui-i18n` MutationObserver Directive

The `src/ui/i18n.ts` module exposes the Vue i18n plugin and the `v-ui-i18n` directive. 

The `useUiI18n` composable provides reactive bindings for the current UI language, translation helpers (`translate`), and bilingual utilities [tests/popupFeatureVisibility.test.ts:52-55](). The `v-ui-i18n` directive leverages a `MutationObserver` to watch DOM subtrees for elements tagged with `data-i18n-key`, automatically re-translating content when the active locale mutates or updates.

```mermaid
graph TD
    A[VueComponent] --> B[useUiI18n]
    B --> C[ReactiveLanguageState]
    D[ElementWithVUiI18n] --> E[DataI18nKeyAttribute]
    E --> F[MutationObserver]
    F --> G[isRelevantUiMutation]
    G --> H[ReTranslateElement]
```
Sources:
- tests/popupFeatureVisibility.test.ts

## Onboarding and Selector Components

FluentRead provides specialized UI components for managing language preferences:
*   `UiLanguageOnboarding.vue`: Manages the initial welcome screen and language selection flow for new users, rendering bilingual options and locking popup interaction via `inert` until confirmed [tests/popupFeatureVisibility.test.ts:13-31]().
*   `UiLanguageSelector.vue`: Renders a dropdown selection component within the settings center to update `uiLanguage` dynamically [tests/popupFeatureVisibility.test.ts:93-100]().

```mermaid
graph TD
    A[FirstOpenPopup] --> B[UiLanguageOnboarding]
    B --> C[SelectLanguageOption]
    C --> D[EmitConfirmedEvent]
    D --> E[UpdateConfigUiLanguage]
    F[SettingsCenter] --> G[UiLanguageSelector]
    G --> H[UpdateUiLanguagePreference]
```
Sources:
- tests/popupFeatureVisibility.test.ts

---

# Page: Specialized Translation Features

# Specialized Translation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/features.md](docs/guide/features.md)
- [scripts/run-video-subtitle-fixture-test.cjs](scripts/run-video-subtitle-fixture-test.cjs)
- [scripts/run-video-subtitle-test.cjs](scripts/run-video-subtitle-test.cjs)
- [src/features/settings/ui/services/PromptTemplateEditor.vue](src/features/settings/ui/services/PromptTemplateEditor.vue)
- [src/services/translation/templates.ts](src/services/translation/templates.ts)
- [tests/model.test.ts](tests/model.test.ts)
- [tests/template.test.ts](tests/template.test.ts)
- [tests/videoSubtitle.test.ts](tests/videoSubtitle.test.ts)

</details>



FluentRead extends beyond standard DOM text translation to support complex media, interactive workflows, and generative assistants. This section covers the specialized subsystems designed for image OCR, streaming video subtitles, document parsing, selection word lookups, vocabulary tracking, reading/writing assistants, and quick input hooks. These vertical slices often require coordinated execution across the **Content Script**, **Background Service Worker**, and the **Offscreen Document** to bypass browser security constraints like CORS and Content Security Policy (CSP).

### System Overview

The specialized features are orchestrated through the central message bus, utilizing the Offscreen Document for heavy computational tasks (OCR) or restricted API access (TTS/Image Fetching).

#### Translation Flow to Code Entity Mapping
The following diagram maps high-level user actions to the internal code entities responsible for processing them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["UserAction"]
        ImgHover["HoverImage"]
        VidWatch["WatchVideo"]
        TxtSelect["SelectText"]
        DocDrop["DropDocument"]
        InputText["TypeInInputBox"]
        ReviewWords["ReviewVocabulary"]
        AskHarness["AskReadingAssistant"]
        WriteText["WriteAndTranslate"]
    end

    subgraph "CodeEntitySpaceContent"
        IT_Feature["features/image-translation"]
        VS_Feature["features/video-subtitle"]
        ST_Feature["features/selection-translation"]
        DT_App["src/app/document-translation"]
        IT_Feature_Input["features/input-translation"]
        VB_Feature["features/vocabulary"]
        RA_Feature["features/reading-assistant"]
        WA_Feature["features/writing-assistant"]
    end

    subgraph "CodeEntitySpaceBackground"
        OCR_Offscreen["offscreen/imageOcr.ts::recognizeImage"]
        TTS_Offscreen["offscreen/audio.ts::playAudio"]
        Translate_Client["app/translation/client.ts::translateText"]
        Doc_Runtime["document-translation/runtime.ts::createDocumentDownload"]
        Vocab_Repo["vocabulary/repository.ts::saveEntry"]
        Harness_Runtime["harness/runtime.ts::startHarness"]
        Writing_Runtime["services/writing/runtime.ts"]
    end

    UserAction --> ImgHover
    UserAction --> VidWatch
    UserAction --> TxtSelect
    UserAction --> DocDrop
    UserAction --> InputText
    UserAction --> ReviewWords
    UserAction --> AskHarness
    UserAction --> WriteText

    ImgHover --> IT_Feature
    VidWatch --> VS_Feature
    TxtSelect --> ST_Feature
    DocDrop --> DT_App
    InputText --> IT_Feature_Input
    ReviewWords --> VB_Feature
    AskHarness --> RA_Feature
    WriteText --> WA_Feature

    IT_Feature -- "OCR Request" --> OCR_Offscreen
    IT_Feature -- "Translate Text" --> Translate_Client
    VS_Feature -- "Translate Cues" --> Translate_Client
    ST_Feature -- "Translate Selection" --> Translate_Client
    ST_Feature -- "TTS Request" --> TTS_Offscreen
    DT_App -- "Translate Segments" --> Translate_Client
    DT_App -- "Document Parsing/Export" --> Doc_Runtime
    VB_Feature -- "Save/Load Words" --> Vocab_Repo
    RA_Feature -- "Process Query" --> Harness_Runtime
    IT_Feature_Input -- "Translate Input" --> Translate_Client
    WA_Feature -- "Writing Runtime" --> Writing_Runtime
```
**Sources:** [docs/guide/features.md:13-24](), [docs/guide/features.md:67](), [src/app/document-translation/DocumentApp.vue:1-6](), [src/app/document-translation/index.ts:7-28](), [src/features/video-subtitle/content/runtime.ts:1-6](), [src/features/vocabulary/ui/VocabularyBook.vue:1-6]()

---

### 7.1 Image Translation and OCR

FluentRead provides a non-destructive image translation overlay. The system fetches images via the background to bypass CORS, performs OCR using **Tesseract.js** in the Offscreen Document, and renders a canvas overlay containing the translated text. It also supports "Area Translation" (Z-Key + Drag) for non-selectable regions.

*   **Key Logic:** OCR results are normalized and merged to handle fragmented text blocks.
*   **Area Selection:** Uses `normalizeAreaRect` to handle arbitrary drag directions and viewport constraints.

For details on the hover trigger, remote image fetching, Tesseract OCR runtime in offscreen, line merging, canvas overlay, language pack management, and security contract tests, see **[Image Translation and OCR](#7.1)**.

**Sources:** [docs/guide/features.md:25-27]()

---

### 7.2 Video Subtitle Translation

The video subsystem intercepts YouTube timedtext requests or scrapes the DOM, while supporting X (Twitter) native subtitles and local AI full-capture transcription. It features a progressive rendering engine that matches the appearance of native captions.

*   **Pre-translation:** To reduce latency, machine translation is prefetched in advance, managed via `getVideoPretranslationWindowMs` [src/features/video-subtitle/content/runtime.ts:26]().
*   **Display Modes & Panels:** Supports bilingual panels, display modes, appearance settings, and SRT export using `translateVideoSubtitleCues` [src/features/video-subtitle/content/runtime.ts:82-147]().

For details on the YouTube timedtext bridge vs DOM scraping, X native subtitles, pre-translation windows, display modes, SRT export, and test scripts, see **[Video Subtitle Translation](#7.2)**.

**Sources:** [docs/guide/features.md:33-35](), [src/features/video-subtitle/content/runtime.ts:1-6](), [src/features/video-subtitle/content/runtime.ts:55-59]()

---

### 7.3 Selection Translation and Word Lookup

The `SelectionTranslator` component provides immediate feedback for highlighted text. It distinguishes between short selections (triggering "Learning Mode" with ECDICT word cards, phonetics, definitions, and examples) and long selections (standard translation).

*   **TTS Fallback:** Implements a chain starting with **Edge TTS** (via Offscreen), falling back to browser `speechSynthesis`, and Google TTS.
*   **Anchoring & Geometry:** Manages trigger modes, modal dialog hosts, and selection trigger test scripts.

For details on core geometry, `SelectionTranslator.vue`, word cards, and the TTS fallback chain, see **[Selection Translation and Word Lookup](#7.3)**.

**Sources:** [docs/guide/features.md:16-21]()

---

### 7.4 Document Translation

This feature allows users to translate local files in a specialized reading flow UI. The `DocumentApp.vue` component [src/app/document-translation/DocumentApp.vue:8-10]() orchestrates the user experience.

*   **Local Parsing:** Files are parsed locally in browser assets (using pdfjs), and batch-queued.
*   **Segment Editing & Export:** Provides segment editors, bilingual reading flows, and export functionality managed by `downloadDocument` [src/app/document-translation/DocumentApp.vue:123-124]().

For details on supported formats, corpus and binary tests, and binary sample generation, see **[Document Translation](#7.4)**.

**Sources:** [docs/guide/features.md:28-32](), [src/app/document-translation/DocumentApp.vue:1-6](), [src/app/document-translation/index.ts:7-7]()

---

### 7.5 Vocabulary Book and Learning Center

The Vocabulary Book allows users to "star" words from selection cards to save them for later review. The `VocabularyBook.vue` component [src/features/vocabulary/ui/VocabularyBook.vue:8-10]() provides the main options interface.

*   **Storage:** Saves records to local IndexedDB.
*   **Mastery & Review:** Supports spaced-repetition mastery states, review intervals managed by `rateReview` [src/features/vocabulary/ui/VocabularyBook.vue:73-74](), keyboard review UIs, and Anki export.

For details on the review workflow and database schema, see **[Vocabulary Book and Learning Center](#7.5)**.

**Sources:** [docs/guide/features.md:66-67](), [src/features/vocabulary/ui/VocabularyBook.vue:1-6]()

---

### 7.6 Reading Assistant / DeepSeek Harness

The Reading Assistant provides an AI-powered conversational interface to help users understand content. This feature leverages a background harness runtime and services loop.

*   **Reading Panel UI:** Presents conversation history persisted in IndexedDB.
*   **Model Gateway & Streaming:** Integrates with streaming providers via `HarnessSettings.vue` and harness reading reports.

For details on the background harness runtime, model gateway, and conversation storage, see **[Reading Assistant / DeepSeek Harness](#7.6)**.

---

### 7.7 Writing Assistant and Translation Center

The Writing Assistant (`features/writing-assistant`) provides specialized writing surfaces, editors, and background runtimes (`services/writing/runtime.ts`) guided by `core/config/writing.ts` and `WritingSettings.vue`. It integrates closely with the aggregated translation workspace in `features/translation-center`.

*   **Components:** `WritingPanel` and `WritingSurface` handle text composition and inline AI-assisted rewriting or translation.
*   **Translation Center:** Aggregates multiple specialized workflows into a unified workspace.

For details on the writing runtime, UI panels, and configuration contracts, see **[Writing Assistant and Translation Center](#7.7)**.

---

### 7.8 Input Box, Hotkeys and Quick Translation

This feature set enhances translation capabilities for form input fields and provides fast execution paths via hotkeys and quick translation profiles.

*   **Input Box Hooking:** Intercepts textareas and editable inputs to provide inline tooltips and quick translation triggers.
*   **Hotkey Runtime & Conflict Resolution:** Manages global/local hotkey profiles, resolving conflicts across quick translation targets.
*   **Site Rules:** Handles special cases like the QQ Mail iframe structure.

For details on input box hooking, hotkey profiles, and site rule exceptions, see **[Input Box, Hotkeys and Quick Translation](#7.8)**.

---

### Subsystem Interaction Map

This diagram illustrates how these specialized features share common infrastructure for translation and data storage.

```mermaid
graph LR
    subgraph "SpecializedModules"
        IMG_F["features/image-translation"]
        VID_F["features/video-subtitle"]
        SEL_F["features/selection-translation"]
        DOC_F["src/app/document-translation"]
        VOC_F["features/vocabulary"]
        RA_F["features/reading-assistant"]
        WA_F["features/writing-assistant"]
        INP_F["features/input-translation"]
    end

    subgraph "SharedInfrastructure"
        T_API["services/translation/client.ts::translateText"]
        OFF_DOC["src/app/offscreen"]
        CONF_SYS["src/core/config/model.ts::Config"]
        DB_IDX["IndexedDB"]
        I18N["src/core/i18n"]
    end

    IMG_F --> OFF_DOC
    IMG_F --> T_API
    VID_F --> T_API
    SEL_F --> OFF_DOC
    SEL_F --> T_API
    DOC_F --> T_API
    VOC_F --> DB_IDX
    RA_F --> DB_IDX
    RA_F --> T_API
    WA_F --> T_API
    INP_F --> T_API
    
    IMG_F --> CONF_SYS
    VID_F --> CONF_SYS
    SEL_F --> CONF_SYS
    DOC_F --> CONF_SYS
    VOC_F --> CONF_SYS
    RA_F --> CONF_SYS
    WA_F --> CONF_SYS
    INP_F --> CONF_SYS

    IMG_F --> I18N
    VID_F --> I18N
    SEL_F --> I18N
    DOC_F --> I18N
    VOC_F --> I18N
    RA_F --> I18N
    WA_F --> I18N
    INP_F --> I18N
```
**Sources:** [docs/guide/features.md:13-24](), [src/features/video-subtitle/content/runtime.ts:1-6](), [src/app/document-translation/index.ts:7-28](), [src/features/vocabulary/ui/VocabularyBook.vue:1-6](), [src/core/config/model.ts:1-6](), [src/core/i18n/index.ts:1-6]()

---

# Page: Image Translation and OCR

# Image Translation and OCR

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/area-translation.md](docs/guide/area-translation.md)
- [scripts/testing/run-image-translation-flow-test.cjs](scripts/testing/run-image-translation-flow-test.cjs)
- [scripts/testing/verify-extension-manifests.mjs](scripts/testing/verify-extension-manifests.mjs)
- [src/app/offscreen/messageRouter.ts](src/app/offscreen/messageRouter.ts)
- [src/features/area-translation/protocol.ts](src/features/area-translation/protocol.ts)
- [src/features/image-translation/ocrLanguages.ts](src/features/image-translation/ocrLanguages.ts)
- [src/features/image-translation/services/ocrRuntime.ts](src/features/image-translation/services/ocrRuntime.ts)
- [src/features/image-translation/services/ocrWorkerRuntime.ts](src/features/image-translation/services/ocrWorkerRuntime.ts)
- [src/features/image-translation/services/offscreenRuntime.ts](src/features/image-translation/services/offscreenRuntime.ts)
- [src/features/image-translation/ui/ImageOcrSettings.vue](src/features/image-translation/ui/ImageOcrSettings.vue)
- [src/platform/offscreen/client.ts](src/platform/offscreen/client.ts)
- [tests/backgroundFeatureHandlers.test.ts](tests/backgroundFeatureHandlers.test.ts)
- [tests/featureVerticalSliceRegression.test.ts](tests/featureVerticalSliceRegression.test.ts)
- [tests/imageOcrRuntime.test.ts](tests/imageOcrRuntime.test.ts)
- [tests/imageTranslation.test.ts](tests/imageTranslation.test.ts)
- [tests/ocrWorkerRuntime.test.ts](tests/ocrWorkerRuntime.test.ts)
- [tests/offscreenClient.test.ts](tests/offscreenClient.test.ts)
- [tests/offscreenMessageRouter.test.ts](tests/offscreenMessageRouter.test.ts)

</details>



FluentRead provides a sophisticated image translation pipeline that allows users to translate text within images directly on a webpage or via a "Select Area" screenshot tool. The system leverages **Tesseract.js** running within a Chrome **Offscreen Document** via `createOcrWorkerRuntime` [src/features/image-translation/services/ocrWorkerRuntime.ts:50-52]() to perform OCR, applies a custom **Inpainting** algorithm to remove original text, and renders the translated result using a canvas overlay.

## 1. High-Level Pipeline

The image translation process follows a multi-stage pipeline that bridges the Content Script, Background Service Worker, and Offscreen Document.

### Data Flow Overview

1.  **Trigger**: User hovers over an image (showing a "文" button) or uses the `Shift + Z` hotkey for area selection [tests/areaTranslationCore.test.ts:5-9]().
2.  **Fetch/Capture**: For hover translation, the image is fetched via the background to bypass CORS and prevent credential leakage [src/features/image-translation/services/remoteImage.ts:125-129](). For area translation, a tab screenshot is taken [tests/featureTranslationClients.test.ts:27-28]().
3.  **OCR Dispatch**: The image (as a Data URL) is sent to the **Offscreen Document** and routed through `createOffscreenMessageListener` [src/app/offscreen/messageRouter.ts:158-158]() for processing by Tesseract.js.
4.  **Text Processing**: OCR results are normalized and merged into logical lines via `normalizeOcrLines`, filtering low-confidence results [tests/imageTranslation.test.ts:93-113]().
5.  **Translation**: Extracted text is sent to the configured translation provider via `translateImageTextsInExtension` [src/features/image-translation/services/offscreenRuntime.ts:94-98]().
6.  **Inpainting & Rendering**: The Offscreen context removes original text using `inpaintTextRegions` [src/features/image-translation/services/inpainting.ts]() and draws translated text onto a new bitmap using `drawTranslatedImageText` [src/features/image-translation/services/rendering.ts]().
7.  **Overlay**: The final translated image is returned to the Content Script and displayed in a Shadow DOM overlay.

### Code Entity Relationship
The following diagram maps high-level system components to their corresponding code entities, bridging natural language spaces to exact codebase identifiers.

**Diagram: System Architecture to Code Mapping**
```mermaid
graph TD
    ContentHover["Image Hover Trigger"] --> ContentRuntime["src/features/image-translation/content/runtime.ts"]
    AreaSelection["Area Selection UI"] --> AreaTranslator["src/features/area-translation/content/AreaTranslator.vue"]

    BackgroundIndex["src/app/background/index.ts"] -- "Message Router" --> ImageHandlers["src/features/image-translation/background/handlers.ts"]
    ImageHandlers -- "Delegates" --> OffscreenAdapter["src/features/image-translation/background/offscreenAdapter.ts"]
    ImageHandlers -- "Manages" --> OcrRepo["src/features/image-translation/background/ocrLanguageRepository.ts"]
    ImageHandlers -- "Translation" --> TranslationSvc["src/services/translation/index.ts"]

    OffscreenIndex["src/app/offscreen/index.ts"] -- "Router" --> OffscreenRouter["src/app/offscreen/messageRouter.ts"]
    OffscreenRouter -- "Executes" --> OffscreenRuntime["src/features/image-translation/services/offscreenRuntime.ts"]
    OffscreenRuntime -- "Worker Runtime" --> OcrWorkerRuntime["src/features/image-translation/services/ocrWorkerRuntime.ts"]
    OcrWorkerRuntime -- "Tesseract" --> TesseractCore["tesseract.js createWorker"]
    OffscreenRuntime -- "Canvas" --> RenderingSvc["src/features/image-translation/services/rendering.ts"]
    OffscreenRuntime -- "Remote Fetch" --> RemoteImageSvc["src/features/image-translation/services/remoteImage.ts"]

    ContentRuntime -.->|"fluentReadImageOcr / fluentReadImageTranslate"| ImageHandlers
    AreaTranslator -.->|"fluentReadAreaCapture"| ImageHandlers
    OffscreenAdapter -.->|"FLUENT_READ_IMAGE_OCR_OFFSCREEN"| OffscreenRouter
```
**Sources:** [src/features/image-translation/background/handlers.ts:17-22](), [src/features/image-translation/background/offscreenAdapter.ts:64-74](), [src/features/image-translation/background/ocrLanguageRepository.ts:1-20](), [src/features/image-translation/content/runtime.ts:9-11](), [src/features/image-translation/services/offscreenRuntime.ts:1-10](), [src/features/image-translation/services/ocrWorkerRuntime.ts:50-52]()

---

## 2. OCR Worker Runtime and Line Normalization

FluentRead manages Tesseract.js via a dedicated worker runtime (`src/features/image-translation/services/ocrWorkerRuntime.ts`) which serializes operations and handles parallel task isolation.

### Key Architecture: `createOcrWorkerRuntime`
*   **Sequential Queue**: `runExclusive` queues operations to prevent simultaneous worker termination or parameter overwriting [src/features/image-translation/services/ocrWorkerRuntime.ts:110-118]().
*   **Progress Reporting**: Real-time percentage progress is monitored and filtered via `reportWorkerProgress`, discarding duplicates or backward ticks [src/features/image-translation/services/ocrWorkerRuntime.ts:61-69]().
*   **Abort Signal Handling**: `runAbortable` ensures cancellation requests terminate pending workers or clean up active recognition tasks safely [src/features/image-translation/services/ocrWorkerRuntime.ts:81-108]().

### Line Normalization: `normalizeOcrLines`
Tesseract often returns separate blocks for words. The `normalizeOcrLines` function merges these into cohesive lines based on geometric proximity:
*   **Vertical Overlap**: Words are considered on the same row if they share significant vertical alignment.
*   **Horizontal Gap**: Words are merged if the horizontal gap is within threshold [tests/imageTranslation.test.ts:69-90]().
*   **CJK Handling**: Smart spacing is applied; spaces are removed between CJK characters during the merge [tests/imageTranslation.test.ts:92-113]().
*   **Confidence Filtering**: Words with low confidence (e.g., < 10) or invalid dimensions are discarded [tests/imageTranslation.test.ts:102-103]().

**Sources:** [src/features/image-translation/services/ocrWorkerRuntime.ts:50-118](), [tests/imageTranslation.test.ts:38-53](), [tests/imageTranslation.test.ts:68-113]()

---

## 3. Image Inpainting and Text Rendering

To provide a seamless "translated image" look without heavy AI models, FluentRead uses a lightweight **Boundary Diffusion Inpainting** algorithm.

### Inpainting and Color Detection
The rendering pipeline analyzes the original image to ensure the translated text blends in:
*   **Background Detection**: `getImageTextBackgroundColor` identifies the dominant color behind the original text [tests/imageTranslation.test.ts:138-140]().
*   **Foreground Selection**: `getImageTextColor` determines if the translated text should be light or dark based on background contrast [tests/imageTranslation.test.ts:142-144]().

### Rendering Logic
The system applies the following steps in the offscreen context (`src/features/image-translation/services/offscreenRuntime.ts`):
1.  **Masking**: A mask is created around OCR bounding boxes.
2.  **Inpainting**: The `inpaintTextRegions` function fills the masked area by interpolating colors from the boundaries [tests/imageTranslation.test.ts:147-176]().
3.  **Text Overlay**: Translated text is drawn over the inpainted regions using the detected colors and scaled bounding boxes [tests/imageTranslation.test.ts:21-36]().

**Sources:** [src/features/image-translation/services/offscreenRuntime.ts:1-10](), [tests/imageTranslation.test.ts:3-5](), [tests/imageTranslation.test.ts:21-36](), [tests/imageTranslation.test.ts:147-176]()

---

## 4. Area Translation (Screenshot & Protocol)

The Area Translation feature allows users to translate any part of the screen, including non-selectable text or images.

**Diagram: Area Translation Data Flow with Code Mappings**
```mermaid
sequenceDiagram
    participant User as User (Shift+Z)
    participant UI as AreaTranslator.vue
    participant Handlers as features/area-translation/background/handlers.ts
    participant Protocol as features/area-translation/protocol.ts
    participant Offscreen as offscreenRuntime.ts

    User->>UI: "Drag selection rectangle"
    UI->>Handlers: "fluentReadAreaCapture"
    Handlers-->>UI: "Base64 Screenshot"
    UI->>Handlers: "fluentReadAreaTranslateCapture"
    Handlers->>Offscreen: "FLUENT_READ_AREA_TRANSLATE_OFFSCREEN"
    Offscreen->>Protocol: "areaRectToImageCrop()"
    Offscreen->>Offscreen: "recognizeImage()" (Tesseract OCR)
    Offscreen-->>Handlers: "OcrLine[]"
    Handlers->>Handlers: "translateTexts()"
    Handlers->>Offscreen: "prepareTranslatedImage()"
    Offscreen->>Offscreen: "inpaintTextRegions() + drawTranslatedImageText()"
    Offscreen-->>UI: "Final Translated Data URL"
```
**Sources:** [src/features/area-translation/protocol.ts:1-8](), [src/features/image-translation/services/offscreenRuntime.ts:156-168](), [tests/featureTranslationClients.test.ts:23-28]()

### Geometry Mapping
Because screenshots are taken at physical device resolutions (High DPI), the system maps CSS viewport coordinates to pixel coordinates using `areaRectToImageCrop` [src/features/area-translation/protocol.ts](). It also filters out accidental clicks via validation checks.

**Sources:** [src/features/area-translation/protocol.ts:1-8](), [tests/imageTranslation.test.ts:21-36]()

---

## 5. Language Pack Management

Tesseract.js requires specific `traineddata` files for different languages. FluentRead manages these via `ImageOcrSettings.vue` [src/features/image-translation/ui/ImageOcrSettings.vue:1-6](), `ocrLanguages.ts` [src/features/image-translation/ocrLanguages.ts:1-6](), and a dedicated repository.

### Language Matrix
| Language | Code | Purpose |
| :--- | :--- | :--- |
| English | `eng` | Default for Latin scripts [tests/imageTranslation.test.ts:9-9]() |
| Simplified Chinese | `chi_sim` | Required for Chinese OCR [tests/imageTranslation.test.ts:10-10]() |
| Japanese | `jpn` | Required for Japanese OCR [tests/imageTranslation.test.ts:11-11]() |

### Implementation Details
*   **Metadata & Selection**: `getRequiredImageOcrLanguages` inspects source language tags (including Chinese script variants) to determine the minimal necessary OCR pack set [src/features/image-translation/ocrLanguages.ts:70-83]().
*   **Persistence**: `normalizeImageOcrLanguageCodes` sanitizes and deduplicates stored language arrays against the supported list [src/features/image-translation/ocrLanguages.ts:85-89]().
*   **UI**: The `ImageOcrSettings.vue` component displays download progress, handles single or batch language downloads via `fluentReadImageOcrDownload` messages, and provides error feedback [src/features/image-translation/ui/ImageOcrSettings.vue:121-138]().

**Sources:** [src/features/image-translation/ui/ImageOcrSettings.vue:60-143](), [src/features/image-translation/ocrLanguages.ts:1-89]()

---

## 6. CORS-Safe Remote Image Fetching

To handle cross-origin images, FluentRead implements a secure fetching mechanism through the offscreen document.

### The Fetching Pipeline
1.  **Content Script Request**: When a content script needs to process a cross-origin image, it sends a `fluentReadImageFetch` message.
2.  **Background Delegation**: The background script validates the request and delegates it to the Offscreen Document.
3.  **Offscreen Fetch**: The Offscreen Document performs the actual `fetch` request using `src/features/image-translation/services/remoteImage.ts`.
4.  **Security Checks**: Enforces strict protocols including HTTPS enforcement, domain restrictions, redirect limitations, MIME-type checks, and size boundaries (`MAX_REMOTE_IMAGE_BYTES`).
5.  **Data URL Conversion**: The fetched image is converted into a `data:image/` URL and returned.

**Sources:** [src/features/image-translation/services/remoteImage.ts:1-80](), [tests/imageTranslationSecurityContract.test.ts:37-71]()

---

## 7. Hover Trigger and Canvas Overlay

The `src/features/image-translation/content/runtime.ts` module manages the lifecycle of image translation on a webpage.

### Lifecycle and UI Elements
*   **Hover Detection**: The runtime listens for `pointerover` events on `HTMLImageElement`s.
*   **Minimum Dimensions**: Images must meet `MIN_IMAGE_WIDTH` and `MIN_IMAGE_HEIGHT` thresholds.
*   **Shadow DOM Root**: An isolated shadow DOM root hosts the translation UI.
*   **Translation Button**: A "文" overlay button appears on hover to initiate translation.
*   **Canvas Overlay**: Draws the translated image over the original while maintaining correct scale and positioning.

**Sources:** [src/features/image-translation/content/runtime.ts:1-138]()

---

# Page: Video Subtitle Translation

# Video Subtitle Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/area-translation.md](docs/en/guide/area-translation.md)
- [docs/en/guide/video-subtitles.md](docs/en/guide/video-subtitles.md)
- [docs/guide/video-subtitles.md](docs/guide/video-subtitles.md)
- [scripts/run-video-subtitle-settings-test.cjs](scripts/run-video-subtitle-settings-test.cjs)
- [scripts/run-x-native-subtitle-test.cjs](scripts/run-x-native-subtitle-test.cjs)
- [scripts/run-x-subtitle-sync-test.cjs](scripts/run-x-subtitle-sync-test.cjs)
- [scripts/testing/run-reported-fixes-test.cjs](scripts/testing/run-reported-fixes-test.cjs)
- [src/core/config/videoSubtitleAppearance.ts](src/core/config/videoSubtitleAppearance.ts)
- [src/features/image-translation/public.ts](src/features/image-translation/public.ts)
- [src/features/model-usage/model/tokenFormat.ts](src/features/model-usage/model/tokenFormat.ts)
- [src/features/settings/ui/VideoLocalModelSettings.vue](src/features/settings/ui/VideoLocalModelSettings.vue)
- [src/features/settings/ui/VideoSubtitleAppearanceSettings.vue](src/features/settings/ui/VideoSubtitleAppearanceSettings.vue)
- [src/features/video-subtitle/content/transcriptionCacheClient.ts](src/features/video-subtitle/content/transcriptionCacheClient.ts)
- [src/features/video-subtitle/content/ui.ts](src/features/video-subtitle/content/ui.ts)
- [src/features/video-subtitle/content/video-ai/fullCapture.ts](src/features/video-subtitle/content/video-ai/fullCapture.ts)
- [src/features/video-subtitle/content/videoPlayerBinding.ts](src/features/video-subtitle/content/videoPlayerBinding.ts)
- [src/features/video-subtitle/public.ts](src/features/video-subtitle/public.ts)
- [tests/modelUsageTokenFormat.test.ts](tests/modelUsageTokenFormat.test.ts)
- [tests/videoAiFullCapture.test.ts](tests/videoAiFullCapture.test.ts)
- [tests/videoAiFullCaptureFailures.test.ts](tests/videoAiFullCaptureFailures.test.ts)
- [tests/videoPlayerBinding.test.ts](tests/videoPlayerBinding.test.ts)
- [tests/videoTranscriptionCacheClient.test.ts](tests/videoTranscriptionCacheClient.test.ts)

</details>



The Video Subtitle Translation subsystem provides real-time, bilingual subtitle overlays for YouTube and X (formerly Twitter) videos. It supports a hybrid runtime combining YouTube timedtext network bridging, DOM scraping, X native subtitles, and local AI full-capture speech-to-text transcription using browser-local Whisper models (Tiny/Base), alongside customizable appearance skins, pre-translation windows, and SRT export.

## Architecture: Interception, DOM Scraping, and Player Binding

FluentRead uses a multi-layered approach to subtitle acquisition and player integration, ensuring that controls remain anchored correctly across dynamic Single Page Applications and custom video players.

### TimedText Interception and DOM Scraping
For YouTube, the `youtubeTimedTextMessage.ts` script is injected into the `MAIN` world at `document_start` to intercept `/api/timedtext` network streams [src/features/video-subtitle/content/youtubeTimedTextMessage.ts:1-15](). Simultaneously, DOM scraping monitors visual cues via `VIDEO_CAPTION_SEGMENT_SELECTOR` [src/features/video-subtitle/content/ui.ts:78]() to align text rendering with the player clock.

### Player Binding and Control Anchoring
The `createVideoPlayerBinding` function in `src/features/video-subtitle/content/videoPlayerBinding.ts` coordinates button mounting and menu positioning across YouTube (`VIDEO_RIGHT_CONTROLS_SELECTOR`) and X settings elements (`VIDEO_X_SETTINGS_CONTROL_SELECTOR`) [src/features/video-subtitle/content/videoPlayerBinding.ts:50-61](). When native controls are absent or hidden (such as when X hides playback toolbars), it manages a fallback control container (`VIDEO_FALLBACK_CONTROLS_CLASS`) while preserving open menus and focus states [src/features/video-subtitle/content/videoPlayerBinding.ts:149-187]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User watches video on YouTube / X"]
        AudioStream["Video Audio / Native Subtitles"]
    end

    subgraph "Code Entity Space"
        TimedBridge["youtubeTimedTextMessage.ts<br/>(Network Interceptor)"]
        PlayerLocator["videoPlayerLocator.ts<br/>(Player Target Resolution)"]
        PlayerBinding["videoPlayerBinding.ts<br/>(Control Mounting & Fallback)"]
        DOMScraper["ui.ts<br/>(VIDEO_CAPTION_SEGMENT_SELECTOR)"]
    end

    AudioStream --> TimedBridge
    UserAction --> PlayerLocator
    PlayerLocator -- "VideoPlayerTarget" --> PlayerBinding
    PlayerBinding -- "Native Controls / Fallback" --> DOMScraper
```
Sources: [src/features/video-subtitle/content/youtubeTimedTextMessage.ts:1-15](), [src/features/video-subtitle/content/videoPlayerBinding.ts:50-61](), [src/features/video-subtitle/content/ui.ts:78]()

---

## X Native Subtitles and Local AI Full-Capture Transcription

When an X or web video lacks native subtitles, FluentRead's desktop extension (Chrome/Edge) can execute local AI transcription using Whisper models (Tiny or Base) [docs/en/guide/video-subtitles.md:15-24]().

### Local Model Management
Users download Whisper models via `VideoLocalModelSettings.vue`, which manages local storage keys (`VIDEO_LOCAL_TRANSCRIPTION_STATE_KEY`) and communicates download progress [src/features/settings/ui/VideoLocalModelSettings.vue:18-51]().

### Full-Capture Transcription Runtime
The `VideoAiFullCaptureController` within `src/features/video-subtitle/content/video-ai/fullCapture.ts` handles end-to-end local speech recognition:
1.  **Audio Windowing:** `createVideoAiFullAudioWindows` slices extracted PCM audio into fixed windows (10 seconds for Tiny, 14 seconds for Base) with a 1.2-second overlap, respecting Whisper's 30-second token limit [src/features/video-subtitle/content/video-ai/fullCapture.ts:83-149]().
2.  **Cue Consolidation:** `consolidateVideoAiFullCues` evaluates overlapping transcription segments to filter out boundary hallucinations or partial duplicates while preserving high-confidence sentence endings [src/features/video-subtitle/content/video-ai/fullCapture.ts:172-186]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        VideoAudio["Uncaptioned Video Audio Stream"]
        SpokenDialogue["Spoken Dialogue / Audio Chunks"]
    end

    subgraph "Code Entity Space"
        ModelSettings["VideoLocalModelSettings.vue<br/>(Whisper Tiny/Base Selection)"]
        FullCapture["fullCapture.ts<br/>(VideoAiFullCaptureController)"]
        WindowSplitter["fullCapture.ts<br/>(createVideoAiFullAudioWindows)"]
        Consolidator["fullCapture.ts<br/>(consolidateVideoAiFullCues)"]
    end

    VideoAudio --> ModelSettings
    ModelSettings -- "Model Weights" --> FullCapture
    SpokenDialogue --> WindowSplitter
    WindowSplitter -- "FullAudioWindow[]" --> FullCapture
    FullCapture -- "Stabilized Cues" --> Consolidator
```
Sources: [src/features/settings/ui/VideoLocalModelSettings.vue:18-51](), [src/features/video-subtitle/content/video-ai/fullCapture.ts:83-149](), [src/features/video-subtitle/content/video-ai/fullCapture.ts:172-186]()

---

## Pre-translation Windows and Bilingual Display

To reduce playback lag, the system utilizes lookahead pre-translation windows [tests/videoSubtitle.test.ts:93-94]():
*   **Machine Translation (MT):** 10-second lookahead window.
*   **AI / LLM Translation:** 30-second lookahead window to absorb inference latency.

### Progressive Revelation and Display Modes
For auto-generated streams, `revealVideoSubtitleTranslation` proportionally displays translated segments as the original source text is revealed [tests/videoSubtitle.test.ts:102-109](). Users can toggle between three display modes via the menu [tests/videoSubtitle.test.ts:88-91]():
1.  `bilingual`: Displays both original and translated text.
2.  `translation-only`: Shows only the translated output.
3.  `original-only`: Hides translations entirely.

Sources: [tests/videoSubtitle.test.ts:88-109]()

---

## Appearance Settings and Skins

The visual presentation of video subtitles is managed by `VideoSubtitleAppearanceSettings.vue` and normalized through `src/core/config/videoSubtitleAppearance.ts` [src/core/config/videoSubtitleAppearance.ts:1-6]().

### Skins and CSS Variables
The subsystem offers multiple predefined visual skins (e.g., `classic`, `clean`, `glass`, `contrast`, `paper`, `terminal`, `neon`, `minimal`) [src/core/config/videoSubtitleAppearance.ts:8-17](). The `getVideoSubtitleAppearanceCssVars` function maps parameters—such as font scale (80%–160%), background opacity, line spacing, maximum width, and vertical positioning (`bottom`, `center`, `top`)—into CSS variables consumable by isolated DOM overlays [src/core/config/videoSubtitleAppearance.ts:91-103]().

| Function / Component | Role |
| :--- | :--- |
| `normalizeVideoSubtitleAppearance` | Sanitizes numerical bounds, color hex strings, and skin IDs [src/core/config/videoSubtitleAppearance.ts:66-89]() |
| `VideoSubtitleAppearanceSettings.vue` | Options UI pane providing live preview scaling and skin selection [src/features/settings/ui/VideoSubtitleAppearanceSettings.vue:7-55]() |
| `getVideoSubtitleAppearanceCssVars` | Generates CSS custom properties for subtitle layout [src/core/config/videoSubtitleAppearance.ts:91-103]() |

Sources: [src/core/config/videoSubtitleAppearance.ts:8-103](), [src/features/settings/ui/VideoSubtitleAppearanceSettings.vue:7-55]()

---

## SRT Export and Caching

FluentRead supports exporting processed subtitle cues into standard SubRip (`.srt`) format using `cuesToSrt` [src/features/video-subtitle/content/ui.ts:156-157](). Completed AI transcripts and network subtitle tracks are cached locally to prevent redundant downloads or re-transcription operations across repeat video views [docs/en/guide/video-subtitles.md:29]().

Sources: [src/features/video-subtitle/content/ui.ts:156-157](), [docs/en/guide/video-subtitles.md:29]()

---

## Test Infrastructure and Automation Scripts

The subsystem is validated via comprehensive unit suites and end-to-end browser automation scripts:
*   `tests/videoPlayerBinding.test.ts`: Verifies native control anchoring, fallback mounting, and focus states [tests/videoPlayerBinding.test.ts:58-132]().
*   `tests/videoAiFullCapture.test.ts`: Tests local Whisper audio windowing and cue consolidation logic under various chunking conditions [tests/videoAiFullCapture.test.ts:15-171]().
*   `scripts/run-video-subtitle-settings-test.cjs`: Automates browser test runs validating video settings persistence and appearance adjustments [scripts/run-video-subtitle-settings-test.cjs:123-173]().
*   `scripts/run-x-native-subtitle-test.cjs`: Performs production-grade integration testing for X native `TextTrack` flows [scripts/run-x-native-subtitle-test.cjs:79-149]().

Sources: [tests/videoPlayerBinding.test.ts:58-132](), [tests/videoAiFullCapture.test.ts:15-171](), [scripts/run-video-subtitle-settings-test.cjs:123-173](), [scripts/run-x-native-subtitle-test.cjs:79-149]()

---

# Page: Selection Translation and Word Lookup

# Selection Translation and Word Lookup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reports/selection-translation-core-report-2026-08-16.md](docs/reports/selection-translation-core-report-2026-08-16.md)
- [public/ecdict-core.LICENSE.md](public/ecdict-core.LICENSE.md)
- [public/ecdict-core.json](public/ecdict-core.json)
- [scripts/run-selection-trigger-test.cjs](scripts/run-selection-trigger-test.cjs)
- [scripts/testing/run-page-loop-ui-test.cjs](scripts/testing/run-page-loop-ui-test.cjs)
- [src/app/content/pageAvailability.ts](src/app/content/pageAvailability.ts)
- [src/features/selection-translation/content/modalDialogHost.ts](src/features/selection-translation/content/modalDialogHost.ts)
- [src/features/selection-translation/core.ts](src/features/selection-translation/core.ts)
- [src/features/selection-translation/services/edgeTtsPolicy.ts](src/features/selection-translation/services/edgeTtsPolicy.ts)
- [src/features/video-subtitle/content/videoPlayerLocator.ts](src/features/video-subtitle/content/videoPlayerLocator.ts)
- [tests/contentFeatureLifecycle.test.ts](tests/contentFeatureLifecycle.test.ts)
- [tests/edgeTtsPolicy.test.ts](tests/edgeTtsPolicy.test.ts)
- [tests/modalDialogHost.test.ts](tests/modalDialogHost.test.ts)
- [tests/selectionTranslatorCore.test.ts](tests/selectionTranslatorCore.test.ts)
- [tests/videoPlayerLocator.test.ts](tests/videoPlayerLocator.test.ts)
- [tests/wordDictionary.test.ts](tests/wordDictionary.test.ts)

</details>



The **Selection Translation** subsystem provides on-demand translation and linguistic analysis for text selected by the user. Unlike full-page translation, this feature focuses on interactive, high-precision lookups, offering three distinct trigger modes and a specialized "Word Learning Card" for single-word queries. It incorporates a sophisticated geometric anchoring system for multi-line selections and a robust Text-to-Speech (TTS) pipeline.

## 1. Trigger Modes and Lifecycle

The `SelectionTranslator` component manages the transition from a browser-native `Selection` to a FluentRead translation tooltip. The system avoids high-frequency DOM updates by using `requestAnimationFrame` to batch `selectionchange` events [docs/reports/selection-translation-core-report-2026-08-16.md:15-16]().

### Trigger Logic
Users can configure how the translation is initiated via the `selectionTranslatorTrigger` setting [docs/reports/selection-translation-core-report-2026-08-16.md:128]():

| Mode | Behavior | Implementation |
| :--- | :--- | :--- |
| `direct` | Immediately fetches translation upon selection completion. | [docs/reports/selection-translation-core-report-2026-08-16.md:134]() |
| `icon` | Displays a floating button (↗) near the selection; click to translate. | [docs/reports/selection-translation-core-report-2026-08-16.md:135]() |
| `dot` | Displays a small, low-interference dot near the selection; click to translate. | [docs/reports/selection-translation-core-report-2026-08-16.md:136]() |

### Data Flow: From Event to Tooltip
```mermaid
graph TD
    A["selectionchange / pointerup"] -- "requestAnimationFrame 合并" --> B["克隆 Range 快照"]
    B --> C["normalizeSelectionText()"]
    C --> D{{"触发方式"}}
    D -- "icon/dot" --> E["显示可发现入口"]
    D -- "direct" --> F["直接请求翻译"]
    E -- "用户点击" --> F
    F --> G["请求序号校验"]
    G --> H["翻译卡片"]
    
    subgraph "Selection Logic Space"
        B["Range Snapshot"]
        C["normalizeSelectionText"]
        G["SelectionRequestTokenGate"]
    end
```
**Sources:** [docs/reports/selection-translation-core-report-2026-08-16.md:73-87](), [tests/selectionTranslatorCore.test.ts:135-160](), [src/features/selection-translation/core.ts:45-60]()

## 2. Geometric Anchoring

To ensure the tooltip does not obscure the selected text or get cut off by viewport boundaries, the system uses a pure-function calculation engine defined in the `selection-translation/core` [src/features/selection-translation/core.ts:2-6]().

### Multi-line Selection Handling
When a user selects multiple lines, the component must decide where to anchor the UI. The `chooseSelectionRect` function analyzes the `getClientRects()` array [tests/selectionTranslatorCore.test.ts:105]():
*   **Forward Selection:** Anchors to the last rectangle (visual end) [tests/selectionTranslatorCore.test.ts:140]().
*   **Backward Selection:** Anchors to the first rectangle (visual start) [tests/selectionTranslatorCore.test.ts:141]().

### Viewport Clamping and Flipping
The `calculateSelectionPopupPosition` function calculates coordinates based on the anchor rect, popup dimensions, and viewport size [src/features/selection-translation/core.ts:300-339]():
1.  **Placement:** Checks if there is enough space above the selection. If not, it flips to `bottom` [src/features/selection-translation/core.ts:314-320]().
2.  **Clamping:** Ensures the `left` and `top` values stay within the viewport boundaries [src/features/selection-translation/core.ts:321-338]().

**Sources:** [tests/selectionTranslatorCore.test.ts:134-160](), [docs/reports/selection-translation-core-report-2026-08-16.md:99-108](), [src/features/selection-translation/core.ts:300-339]()

## 3. Word Learning Cards and ECDICT Dictionary

When the selected text is identified as a single word or term, the component can integrate local dictionary fallbacks alongside machine/AI translations.

### ECDICT Dictionary Fallback Chain
To provide instant offline results, FluentRead utilizes a bundled compact dictionary:
1.  **ECDICT Local:** A frequency-ranked subset stored in `public/ecdict-core.json` [public/ecdict-core.json:1]() with associated license information [public/ecdict-core.LICENSE.md:1-27]().
2.  **Bundled Fallback Resolution:** Handled by `canUseBundledDictionaryFallback()` and `resolveSelectionDictionaryFallback()` in `src/features/selection-translation/core.ts` [src/features/selection-translation/core.ts:68-79]().
3.  **Vocabulary Answer Reconciliation:** `resolveSelectionVocabularyAnswer()` coordinates between translation results and local dictionary definitions based on generation tokens [src/features/selection-translation/core.ts:81-96]().

**Sources:** [src/features/selection-translation/core.ts:68-96](), [public/ecdict-core.json:1](), [public/ecdict-core.LICENSE.md:1-27]()

## 4. TTS Pipeline and Audio Transport

FluentRead employs a multi-tier TTS strategy to provide high-quality audio while maintaining functionality across different browser environments.

### The Fallback Chain
The system attempts to synthesize audio in the following order [docs/reports/selection-translation-core-report-2026-08-16.md:21]():
1.  **Edge TTS (Preferred):** Uses Microsoft's consumer endpoint with high-quality "Neural" voices [tests/selectionTranslatorCore.test.ts:20-24]().
    *   **Voices:** English defaults to `en-US-AvaMultilingualNeural`; Simplified Chinese uses `zh-CN-XiaoxiaoMultilingualNeural` [docs/reports/selection-translation-core-report-2026-08-16.md:117-118]().
    *   **SSML:** Explicitly sets locale, voice, rate, and pitch via SSML generation [docs/reports/selection-translation-core-report-2026-08-16.md:118-119]().
2.  **Browser Speech API:** Falls back to `window.speechSynthesis` if network synthesis fails [docs/reports/selection-translation-core-report-2026-08-16.md:120-121]().
3.  **Google Translate TTS:** The final fallback using the `translate_tts` URL [docs/reports/selection-translation-core-report-2026-08-16.md:121-122]().

### Audio Synthesis Coordination
```mermaid
sequenceDiagram
    participant UI as "SelectionTranslator.vue"
    participant BG as "Background Service Worker"
    participant TTS as "Edge TTS Engine"
    
    UI->>BG: "Message: SYNTHESIZE_TTS (text, lang)"
    BG->>BG: "edgeTtsVoiceForLanguage(lang)"
    BG->>BG: "buildEdgeTtsSsml(text, voice)"
    BG->>TTS: "POST /wus/v1/synthesis"
    TTS-->>BG: "Binary Audio Data (MPEG)"
    BG-->>UI: "ArrayBuffer / Blob URL"
    UI->>UI: "play()"
```

### Language Normalization
The system maps internal language codes to BCP 47 tags via `normalizeSpeechLanguage` (and related policies in `src/features/selection-translation/services/edgeTtsPolicy.ts`) to ensure compatibility with speech engines [tests/selectionTranslatorCore.test.ts:162-172](), [src/features/selection-translation/services/edgeTtsPolicy.ts:33-42](). For example, `zh-Hans` is mapped to `zh-CN` and `zh-Hant` to `zh-TW` [tests/selectionTranslatorCore.test.ts:164-165](), [src/features/selection-translation/services/edgeTtsPolicy.ts:36-37]().

**Sources:** [docs/reports/selection-translation-core-report-2026-08-16.md:110-124](), [tests/selectionTranslatorCore.test.ts:18-25](), [tests/selectionTranslatorCore.test.ts:162-172](), [src/features/selection-translation/services/edgeTtsPolicy.ts:33-42]()

## 5. Modal Dialog Host and Integration Scripts

When selections occur inside native modal dialogs (`<dialog open>`), standard absolute positioning can fail or place elements behind the top layer. 

### Modal Dialog Host Controller
Managed via `src/features/selection-translation/content/modalDialogHost.ts`, the system detects common ancestor modal elements using `findSelectionModalDialog()` [src/features/selection-translation/content/modalDialogHost.ts:46-51]() and creates an overlay slot calibrated via `calibrateModalDialogHostSlot()` [src/features/selection-translation/content/modalDialogHost.ts:95-134]().

### Verification and Test Scripts
Automated validation is provided by integration test scripts such as `scripts/run-selection-trigger-test.cjs` and `scripts/testing/run-page-loop-ui-test.cjs`, ensuring that DOM re-insertion loops are contained and native modal boundaries are respected [scripts/run-selection-trigger-test.cjs:1-1461](), [scripts/testing/run-page-loop-ui-test.cjs:1-114]().

**Sources:** [src/features/selection-translation/content/modalDialogHost.ts:1-315](), [scripts/run-selection-trigger-test.cjs:1-1461](), [scripts/testing/run-page-loop-ui-test.cjs:1-114]()

---

# Page: Document Translation

# Document Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/document-translation.md](docs/en/guide/document-translation.md)
- [docs/guide/document-translation.md](docs/guide/document-translation.md)
- [docs/reports/document-batch-20260908.md](docs/reports/document-batch-20260908.md)
- [docs/reports/document-workbench-20260906.md](docs/reports/document-workbench-20260906.md)
- [examples/document-translation/sample.pdf](examples/document-translation/sample.pdf)
- [scripts/generate-document-binary-examples.py](scripts/generate-document-binary-examples.py)
- [scripts/run-document-translation-test.cjs](scripts/run-document-translation-test.cjs)
- [src/app/document-translation/DocumentApp.vue](src/app/document-translation/DocumentApp.vue)
- [src/app/document-translation/DocumentSegmentEditor.vue](src/app/document-translation/DocumentSegmentEditor.vue)
- [src/app/document-translation/document-page.css](src/app/document-translation/document-page.css)
- [src/app/document-translation/index.ts](src/app/document-translation/index.ts)
- [src/features/document-translation/services/translation.ts](src/features/document-translation/services/translation.ts)
- [src/features/document-translation/ui/presentation.ts](src/features/document-translation/ui/presentation.ts)
- [src/features/translation-center/ui/TranslationCenter.vue](src/features/translation-center/ui/TranslationCenter.vue)
- [src/features/video-subtitle/content/runtime.ts](src/features/video-subtitle/content/runtime.ts)
- [tests/documentBatchComponent.test.ts](tests/documentBatchComponent.test.ts)
- [tests/documentTranslation.test.ts](tests/documentTranslation.test.ts)
- [tests/documentTranslationApi.test.ts](tests/documentTranslationApi.test.ts)
- [tests/documentTranslationBinary.test.ts](tests/documentTranslationBinary.test.ts)
- [tests/documentTranslationExamplesApi.test.ts](tests/documentTranslationExamplesApi.test.ts)
- [tests/documentTranslationPresentation.test.ts](tests/documentTranslationPresentation.test.ts)

</details>



The Document Translation subsystem (`src/app/document-translation` and `features/document-translation`) provides local file parsing, multi-file batch queuing, bilingual reading flows, full-document segment proofreading, and original-format export. It supports fixed-layout formats (PDF via `pdfjs-dist`), reflowable e-books (ePub), office documents (DOCX), structured formats (HTML, Markdown, JSON), plain text, and various subtitle/lyric files (SRT, VTT, ASS, SSA, LRC).

Sources: [src/app/document-translation/DocumentApp.vue:1-6](), [docs/reports/document-workbench-20260906.md:1-18]()

## Supported Formats and Identification

FluentRead identifies documents based on file extensions and maps them to internal parsing engines and MIME types.

| Format | Supported Extensions | MIME Type | Implementation Strategy |
| :--- | :--- | :--- | :--- |
| **PDF** | `.pdf` | `application/pdf` | Binary parsing with `pdfjs-dist` assets [tests/documentTranslationBinary.test.ts:38-41]() |
| **ePub** | `.epub` | `application/epub+zip` | Zip-based XHTML extraction [tests/documentTranslationBinary.test.ts:39-42]() |
| **DOCX** | `.docx` | `application/vnd.openxml...` | OOXML structure parsing [tests/documentTranslationBinary.test.ts:40-43]() |
| **HTML** | `.html`, `.htm` | `text/html` | DOM-based text node replacement [tests/documentTranslation.test.ts:14-24]() |
| **Markdown** | `.md`, `.markdown` | `text/markdown` | Line-based parsing with code block protection [tests/documentTranslation.test.ts:18-54]() |
| **Subtitles** | `.srt`, `.vtt`, `.ass`, `.ssa`, `.lrc` | `text/plain` / `text/vtt` | Regex-based timeline and cue extraction [tests/documentTranslation.test.ts:19-72]() |
| **JSON** | `.json` | `application/json` | Key-value string extraction with path mapping [tests/documentTranslation.test.ts:121-125]() |
| **Plain Text**| `.txt` | `text/plain` | Paragraph/newline preservation [tests/documentTranslation.test.ts:49-51]() |

Sources: [tests/documentTranslation.test.ts:12-28](), [tests/documentTranslationBinary.test.ts:36-47](), [docs/guide/document-translation.md:5-10]()

## Translation Pipeline and Batch Queue

The translation workspace (`DocumentApp.vue`) manages imported files through a batch queue supporting sequential processing, pause/resume lifecycles, error isolation, and incremental translation commits [src/app/document-translation/DocumentApp.vue:25-46](), [tests/documentTranslation.test.ts:70-114]().

### Data Flow: From File to Bilingual Output

1.  **File Input & Drop Zone**: Users drop or select files via `handleFileInput` and `handleDrop` [src/app/document-translation/DocumentApp.vue:23-67]().
2.  **Parsing**: Files are parsed locally using `parseDocument` (text-based) or `parseBinaryDocument` (binary-based) into a normalized `ParsedDocument` containing an array of `DocumentSegment` entries [tests/documentTranslation.test.ts:7-9](), [tests/documentTranslationBinary.test.ts:14-17]().
3.  **Batch Execution**: `startBatch` iterates over uncompleted queue items, passing segments to `translateDocumentSegments` while respecting abort signals and saving incremental translations per segment [src/app/document-translation/DocumentApp.vue:31](), [tests/documentBatchComponent.test.ts:80-114]().
4.  **Reconstruction & Download**: `createDocumentDownload` compiles the bilingual or translated-only structure back into the original file format [src/app/document-translation/index.ts:29]().

### Code Entity Mapping: Parsing and Rendering Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User File Drop / Select"]
        BatchProc["Batch Queue Processing"]
        FileOut["Bilingual ZIP / Single Export"]
    end

    subgraph "Code Entity Space"
        Input --> FileInput["DocumentApp.vue handleFileInput()"]
        FileInput --> FormatCheck["getDocumentFormat()"]
        FormatCheck --> ParseText["parseDocument()"]
        FormatCheck --> ParseBin["parseBinaryDocument()"]
        
        ParseText -- "Text Formats" --> Segments["ParsedDocument.segments"]
        ParseBin -- "Binary Formats" --> Segments
        
        Segments --> Batch["startBatch() / translateDocumentSegments()"]
        Batch --> Editor["DocumentSegmentEditor.vue"]
        
        Editor --> Export["createDocumentDownload()"]
        Export --> FileOut
    end
    
    style ParseText stroke-dasharray: 5 5
    style ParseBin stroke-dasharray: 5 5
```
Sources: [src/app/document-translation/DocumentApp.vue:23-67](), [tests/documentTranslation.test.ts:4-10](), [tests/documentTranslationBinary.test.ts:7-17](), [src/app/document-translation/DocumentSegmentEditor.vue:7-30]()

## Binary Document Implementation

### PDF Layout and Extraction
PDF parsing extracts text blocks along with coordinates (`x`, `y`, `width`, `height`) and page numbers using `pdfjs-dist` assets [tests/documentTranslationBinary.test.ts:49-66](). Bilingual PDF generation structures a side-by-side or stacked layout preserving page boundaries [scripts/run-document-translation-test.cjs:79-86](). Scanned PDFs lack a text layer and are constrained by local text extraction rules [docs/guide/document-translation.md:42-46]().

### ePub and DOCX Handling
*   **ePub**: Navigates ZIP structures, locates the `OEBPS` spine, extracts XHTML chapters, and preserves HTML entities [tests/documentTranslationBinary.test.ts:68-73](), [tests/documentTranslationBinary.test.ts:88-117]().
*   **DOCX**: Extracts text from main bodies, headers, and footers while maintaining OOXML package integrity (`[Content_Types].xml`, `word/document.xml`) [tests/documentTranslationBinary.test.ts:119-135]().

### Subtitle and Lyric Logic
Subtitles (SRT, VTT, ASS, SSA, LRC) preserve cue timestamps (`timeStart`, `timeEnd`) [tests/documentTranslation.test.ts:70-74](). Bilingual export for ASS/SRT stacks source and target text using formatting separators [tests/documentTranslation.test.ts:108-113]().

Sources: [tests/documentTranslationBinary.test.ts:36-135](), [docs/guide/document-translation.md:5-10]()

## Bilingual Reading Flow and Segment Editor

The UI is structured around a split workspace: the left sidebar handles file queues, metadata, and configuration, while the main view presents the document reader and proofreading editor (`DocumentSegmentEditor.vue`) [src/app/document-translation/DocumentApp.vue:84-121](), [src/app/document-translation/DocumentSegmentEditor.vue:7-30]().

### Segment Editor Features
*   **Pagination & Filtering**: Limits DOM nodes by paginating 40 segments per page and allowing real-time searches across source text, translations, path labels, and cue markers [src/app/document-translation/DocumentSegmentEditor.vue:9-28]().
*   **Un-translated Filter**: Toggles visibility to inspect only pending segments needing review [src/app/document-translation/DocumentSegmentEditor.vue:11]().
*   **Manual Correction**: Direct textarea inputs emit update events (`@update`) to persist human corrections immediately, keeping edits isolated per document [src/app/document-translation/DocumentSegmentEditor.vue:21](), [tests/documentBatchComponent.test.ts:116-132]().

```mermaid
graph LR
    subgraph "UI Layer"
        DocApp["DocumentApp.vue Workspace"]
        SegmentEditor["DocumentSegmentEditor.vue"]
        Toolbar["Batch Toolbar & Queue"]
    end

    subgraph "Core Logic"
        Parser["parseDocument()"]
        Translator["translateDocumentSegments()"]
        Downloader["createDocumentDownload()"]
    end

    Toolbar --> DocApp
    DocApp --> Parser
    Parser --> SegmentEditor
    SegmentEditor --> Translator
    Translator --> Downloader
```
Sources: [src/app/document-translation/DocumentApp.vue:84-121](), [src/app/document-translation/DocumentSegmentEditor.vue:7-30](), [tests/documentBatchComponent.test.ts:116-132]()

## Export, Binary Sample Generation, and Testing

Document translation results can be exported individually or batched into a `.zip` archive containing bilingual or translation-only output, ensuring correct folder segregation for duplicate filenames [docs/reports/document-batch-20260908.md:8-12]().

### Test Suites and Automation
*   **Unit & Component Tests**: `tests/documentTranslation.test.ts` and `tests/documentBatchComponent.test.ts` verify parser resilience, batch lifecycle queue isolation, pause/resume mechanics, and setting-change protection [tests/documentTranslation.test.ts:1-134](), [tests/documentBatchComponent.test.ts:69-140]().
*   **Binary Integrity**: `tests/documentTranslationBinary.test.ts` validates ZIP and Office XML output structures [tests/documentTranslationBinary.test.ts:1-135]().
*   **Binary Sample Generator**: `scripts/generate-document-binary-examples.py` creates standardized sample files (`examples/document-translation/sample.pdf`, etc.) used in test pipelines [scripts/generate-document-binary-examples.py:1-8]().
*   **Playwright Regression Suite**: `scripts/run-document-translation-test.cjs` automates end-to-end user journeys in a persistent browser profile, verifying multi-format imports, deterministic fixtures, and download safety [scripts/run-document-translation-test.cjs:1-103]().

Sources: [tests/documentBatchComponent.test.ts:69-140](), [scripts/generate-document-binary-examples.py:1-8](), [scripts/run-document-translation-test.cjs:1-103]()

---

# Page: Vocabulary Book and Learning Center

# Vocabulary Book and Learning Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guide/vocabulary-book.md](docs/guide/vocabulary-book.md)
- [src/core/config/transfer.ts](src/core/config/transfer.ts)
- [src/features/settings/model/credentialPreview.ts](src/features/settings/model/credentialPreview.ts)
- [src/features/settings/ui/ConfigManagement.vue](src/features/settings/ui/ConfigManagement.vue)
- [src/features/vocabulary/public.ts](src/features/vocabulary/public.ts)
- [src/features/vocabulary/ui/VocabularyBook.vue](src/features/vocabulary/ui/VocabularyBook.vue)
- [tests/credentialPreview.test.ts](tests/credentialPreview.test.ts)

</details>



## Purpose and Scope
The Vocabulary Book and Learning Center (`src/features/vocabulary/`) provides an integrated, local-first learning loop for vocabulary, phrases, and sentences captured during reading [docs/guide/vocabulary-book.md:1-3](). It enables one-click starring from selection cards, persistent storage in IndexedDB, spaced repetition (SRS) mastery tracking, a keyboard-driven review UI, and Anki export capabilities, all without requiring external cloud accounts [docs/guide/vocabulary-book.md:3-34]().

Sources: [docs/guide/vocabulary-book.md:1-34](), [src/features/vocabulary/ui/VocabularyBook.vue:1-6]()

## 1. Feature Overview and Capabilities
The learning center extends translation lookup into structured active recall [docs/guide/vocabulary-book.md:3]().
* **One-Click Starring**: Words and sentences are captured directly from selection cards [docs/guide/vocabulary-book.md:5-10]().
* **Context Capture**: Stores surrounding text (up to character limits), page titles, and source URLs [src/features/vocabulary/ui/VocabularyBook.vue:68-77]().
* **Spaced Repetition (SRS)**: Manages progress through states (*New* → *Learning* / *Familiar* → *Mastered*) with interval scheduling [src/features/vocabulary/ui/VocabularyBook.vue:43-50]().
* **Interoperability**: Provides Anki TSV export with customizable options for context and source inclusion [docs/guide/vocabulary-book.md:34]().

Sources: [docs/guide/vocabulary-book.md:3-34](), [src/features/vocabulary/ui/VocabularyBook.vue:43-77]()

## 2. Data Model, Repository, and Mastery Intervals
Vocabulary data is isolated in a dedicated IndexedDB database (`FluentReadVocabularyBook`) to ensure long-term persistence independent of translation cache sweeps.

### Mastery States and Scheduling Intervals
The review logic calculates subsequent intervals based on user rating:
* **Again (Forgot)**: Transitions or remains in `learning` state, scheduling re-review in ~10 minutes [src/features/vocabulary/ui/VocabularyBook.vue:79]().
* **Good (Remembered)**: Progresses through intervals (1, 3, 7, 14, 30 days) depending on current mastery tier [src/features/vocabulary/ui/VocabularyBook.vue:80]().

### Data Identity and Normalization
Terms are normalized via text normalization functions (`normalizeLearningSourceText`) to generate stable identity keys, preventing duplicate entries when the same term is starred multiple times from different contexts [src/features/vocabulary/public.ts:1-21]().

Sources: [src/features/vocabulary/public.ts:1-21](), [src/features/vocabulary/ui/VocabularyBook.vue:78-82]()

## 3. System Architecture and Data Flow
The vocabulary subsystem links content script selection triggers to the background repository and options page UI (`VocabularyBook.vue`) [src/features/vocabulary/ui/VocabularyBook.vue:1-113]().

Diagram: Word Capture and Repository Pipeline (Code Entity Bridge)
```mermaid
sequenceDiagram
    participant SelectionTranslator as "SelectionTranslator.vue"
    participant VocabularyBackground as "background/vocabularyHandler.ts"
    participant VocabularyRepo as "VocabularyBookRepository"
    participant IDB as "IndexedDB FluentReadVocabularyBook"

    SelectionTranslator->>VocabularyBackground: "sendRuntimeMessage({type: VOCABULARY_BOOK_MESSAGE.UPSERT})"
    VocabularyBackground->>VocabularyRepo: "normalizeLearningSourceText(term)"
    VocabularyRepo->>IDB: "put(entry)"
    IDB-->>VocabularyRepo: "resolved record ID"
    VocabularyRepo-->>VocabularyBackground: "success response"
    VocabularyBackground-->>SelectionTranslator: "updated vocabulary state"
```
Sources: [src/features/vocabulary/public.ts:1-21](), [src/features/vocabulary/ui/VocabularyBook.vue:68-113]()

## 4. Review Interface, Active Recall, and Learning Flow
The review UI inside `src/features/vocabulary/ui/VocabularyBook.vue` implements a keyboard-driven active recall workflow [src/features/vocabulary/ui/VocabularyBook.vue:52-91]().

### Review Session Execution
1. **Queue Generation**: Due entries are filtered using review interval timestamps.
2. **Cloze Deletion**: Context strings undergo cloze transformation to hide the target term during recall prompts [src/features/vocabulary/ui/VocabularyBook.vue:60-63]().
3. **Rating Actions**: Users compare their written recall draft against stored reference translations and rate their memory (`again` or `good`) [src/features/vocabulary/ui/VocabularyBook.vue:66-81]().

Diagram: Review and Active Recall Execution (Code Entity Bridge)
```mermaid
graph TD
    subgraph "UI Layer"
        VB["VocabularyBook.vue"] -->|startReview| RQ["reconcileVocabularyReviewQueue()"]
        VB -->|rateReview('good' | 'again')| SR["VocabularyBookRepository.rate()"]
    end

    subgraph "Domain & Storage Layer"
        RQ --> IDB[(IDB FluentReadVocabularyBook)]
        SR --> IDB
        SR -->|Calculate Interval| IRV["VOCABULARY_REVIEW_GOOD_INTERVALS_MS"]
    end

    style VB fill:#f9f,stroke:#333,stroke-width:2px
    style IDB fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [src/features/vocabulary/ui/VocabularyBook.vue:52-91](), [src/features/vocabulary/public.ts:1-21]()

## 5. Export and Interoperability
Data portability is supported through Anki-compatible TSV generation [src/features/vocabulary/public.ts:7-13]().

### Anki TSV Construction
The `buildAnkiTsv` function formats entries into tab-separated values containing terms, meanings, optional cloze/full contexts, and source URLs, tagged appropriately with `fluentread` [docs/guide/vocabulary-book.md:34]().

Sources: [src/features/vocabulary/public.ts:7-13](), [docs/guide/vocabulary-book.md:34]()

## 6. Technical Implementation Details and File Map
| File Path | Code Role & Responsibility |
| :--- | :--- |
| `src/features/vocabulary/ui/VocabularyBook.vue` | Primary settings UI for vocabulary lists, study sessions, and review queues [src/features/vocabulary/ui/VocabularyBook.vue:1-6](). |
| `src/features/vocabulary/public.ts` | Public API contract exposing constants, Anki builders, and message protocols [src/features/vocabulary/public.ts:1-21](). |
| `src/features/vocabulary/learningModel.ts` | Domain logic for text normalization, cloze generation, and interval math [src/features/vocabulary/public.ts:7-21](). |

Sources: [src/features/vocabulary/ui/VocabularyBook.vue:1-6](), [src/features/vocabulary/public.ts:1-21]()

---

# Page: Reading Assistant / DeepSeek Harness

# Reading Assistant / DeepSeek Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/guide/deepseek-harness.md](docs/en/guide/deepseek-harness.md)
- [docs/guide/deepseek-harness.md](docs/guide/deepseek-harness.md)
- [docs/reports/harness-learning-center-20260905.md](docs/reports/harness-learning-center-20260905.md)
- [docs/reports/harness-learning-center-20260905/delivery-browser/build-provenance.json](docs/reports/harness-learning-center-20260905/delivery-browser/build-provenance.json)
- [docs/reports/harness-learning-center-20260905/delivery-browser/harness-html-modal-reading-audio.png](docs/reports/harness-learning-center-20260905/delivery-browser/harness-html-modal-reading-audio.png)
- [docs/reports/harness-learning-center-20260905/delivery-browser/harness-settings-reopened.png](docs/reports/harness-learning-center-20260905/delivery-browser/harness-settings-reopened.png)
- [docs/reports/harness-learning-center-20260905/delivery-browser/report.json](docs/reports/harness-learning-center-20260905/delivery-browser/report.json)
- [docs/reports/harness-learning-center-20260905/delivery-browser/settings-ui-continuous-latest-write-wins.png](docs/reports/harness-learning-center-20260905/delivery-browser/settings-ui-continuous-latest-write-wins.png)
- [docs/reports/harness-learning-center-20260905/delivery-browser/settings-ui-quick-close-pending-save.png](docs/reports/harness-learning-center-20260905/delivery-browser/settings-ui-quick-close-pending-save.png)
- [docs/reports/harness-learning-center-20260905/delivery-build.json](docs/reports/harness-learning-center-20260905/delivery-build.json)
- [docs/reports/harness-learning-center-20260905/validation.json](docs/reports/harness-learning-center-20260905/validation.json)
- [docs/reports/harness-reading-20260905.md](docs/reports/harness-reading-20260905.md)
- [docs/reports/harness-reading-20260905/integration-browser-report.json](docs/reports/harness-reading-20260905/integration-browser-report.json)
- [docs/reports/harness-reading-20260905/integration-reading-panel.png](docs/reports/harness-reading-20260905/integration-reading-panel.png)
- [docs/reports/harness-reading-20260905/integration-reading-partial.png](docs/reports/harness-reading-20260905/integration-reading-partial.png)
- [docs/reports/harness-reading-20260905/integration-settings-1280.png](docs/reports/harness-reading-20260905/integration-settings-1280.png)
- [docs/reports/harness-reading-20260905/integration-settings-390.png](docs/reports/harness-reading-20260905/integration-settings-390.png)
- [docs/reports/harness-reading-20260905/integration-settings-dark.png](docs/reports/harness-reading-20260905/integration-settings-dark.png)
- [docs/reports/harness-reading-20260905/integration-settings-history.png](docs/reports/harness-reading-20260905/integration-settings-history.png)
- [docs/reports/harness-reading-ux-20260905.md](docs/reports/harness-reading-ux-20260905.md)
- [docs/reports/harness-reading-ux-20260905/integration-browser-report.json](docs/reports/harness-reading-ux-20260905/integration-browser-report.json)
- [docs/reports/harness-reading-ux-20260905/integration-build-provenance.json](docs/reports/harness-reading-ux-20260905/integration-build-provenance.json)
- [docs/reports/harness-reading-ux-20260905/integration-harness-reading-panel.png](docs/reports/harness-reading-ux-20260905/integration-harness-reading-panel.png)
- [docs/reports/harness-reading-ux-20260905/integration-harness-settings-history-detail.png](docs/reports/harness-reading-ux-20260905/integration-harness-settings-history-detail.png)
- [scripts/run-harness-reading-test.cjs](scripts/run-harness-reading-test.cjs)
- [src/core/config/harness.ts](src/core/config/harness.ts)
- [src/core/harness/promptLocales.ts](src/core/harness/promptLocales.ts)
- [src/core/harness/prompts.ts](src/core/harness/prompts.ts)
- [src/features/reading-assistant/background.ts](src/features/reading-assistant/background.ts)
- [src/features/reading-assistant/public.ts](src/features/reading-assistant/public.ts)
- [src/features/reading-assistant/types.ts](src/features/reading-assistant/types.ts)
- [src/features/reading-assistant/ui/ReadingPanel.vue](src/features/reading-assistant/ui/ReadingPanel.vue)
- [src/features/selection-translation/ui/SelectionTranslator.vue](src/features/selection-translation/ui/SelectionTranslator.vue)
- [src/features/settings/ui/HarnessPromptSettings.vue](src/features/settings/ui/HarnessPromptSettings.vue)
- [src/features/settings/ui/HarnessSettings.vue](src/features/settings/ui/HarnessSettings.vue)
- [src/services/harness/conversation.ts](src/services/harness/conversation.ts)
- [src/services/harness/runtime.ts](src/services/harness/runtime.ts)
- [tests/configHarness.test.ts](tests/configHarness.test.ts)
- [tests/harnessBackground.test.ts](tests/harnessBackground.test.ts)
- [tests/harnessConversationPersistence.test.ts](tests/harnessConversationPersistence.test.ts)
- [tests/harnessRuntime.test.ts](tests/harnessRuntime.test.ts)
- [tests/readingPanelLifecycle.test.ts](tests/readingPanelLifecycle.test.ts)

</details>



This page details the implementation of the Reading Assistant feature, also known as DeepSeek Harness, within FluentRead. It covers the user interface for the reading panel (`ReadingPanel.vue`), the persistence of conversations using IndexedDB, the background runtime for the harness (`harnessRuntime.ts`), model gateway, streaming capabilities, `HarnessSettings.vue`, and the harness reading report. The purpose is to provide a comprehensive technical overview of how this feature is integrated and functions within the FluentRead codebase.

Sources: [docs/guide/deepseek-harness.md:1-12](), [src/features/settings/ui/HarnessSettings.vue:1-6](), [src/services/harness/runtime.ts:1-6]()

## Overview of the DeepSeek Harness Feature

The DeepSeek Harness feature provides an interactive reading assistant directly within the web page. Users can select text and initiate various learning actions like "meaning" (读懂), "grammar" (拆句), "usage" (用法), and "practice" (练习). The system supports streaming responses from AI models, persistence of conversation history, and integration with existing FluentRead services like vocabulary and configuration.

The feature is designed to be non-intrusive, only activating model requests upon explicit user interaction. It reuses existing service credentials and model usage tracking.

### User Interaction Flow

The user experience for the DeepSeek Harness is centered around the selection of text on a webpage.

```mermaid
flowchart "UserInteraction"
    A["User selects text (double-click or drag)"] --> B["Reading entry point appears near selection (no model request yet)"]
    B --> C{"User action?"}
    C -- "Click 'Understand'" --> D["Run default action (Meaning, Grammar, Usage, Practice)"]
    D --> E["Model streams text response"]
    E --> F{"User action?"}
    F -- "Continue asking questions or submit practice answer" --> E
    E --> G["Copy answer"]
    E --> H["Add eligible words to Vocabulary Book"]
    C -- "Click 'Understand Whole Sentence' (if available)" --> D
    E --> I["Close card or change selection: cancels request, updates session state"]
    B -- "Click 'Recent'" --> J["Restore local session (no model request)"]
    J --> F
    I --> K["Local session saved (30 days per turn)"]
    K --> J
```
Sources: [docs/reports/harness-reading-20260905.md:30-47]()

### Settings and Configuration

The DeepSeek Harness settings are managed through `HarnessSettings.vue` [src/features/settings/ui/HarnessSettings.vue:1-59](). This component allows users to enable/disable the feature, select the AI service and model, define the context scope (current paragraph or selection), and customize learning preferences. It also provides a local example of the learning actions and manages the display of recent conversation history.

```mermaid
flowchart "HarnessSettings"
    A["Tools & Learning"] --> B["DeepSeek Harness"]
    B --> C["Common Settings"]
    B --> D["Local Example Demo (no model call)"]
    B --> E["More Preferences (collapsed by default)"]
    B --> F["Recent Sessions (30 days, collapsed by default)"]
    C --> C1["Enable Switch (default off)"]
    C --> C2["Service & Model (follow default or independent selection)"]
    C --> C3["Context Scope (current paragraph or selection)"]
    E --> E1["Max Context Length"]
    E --> E2["Default & Available Actions"]
    E --> E3["Explanation Depth & Learning Level"]
    F --> F1["View Full Q&A"]
    F --> F2["Delete Single Session or Clear All"]
```
Sources: [docs/reports/harness-reading-20260905.md:51-66]()

## Core Harness Loop

The core of the DeepSeek Harness functionality is implemented in `src/core/harness/loop.ts`. This module orchestrates the interaction between user messages, AI model generation, and tool execution in a provider-agnostic manner. It maintains a ledger of events to ensure the sequence of operations is recorded correctly.

The `runHarnessLoop` function is the central entry point. It takes `HarnessLoopInput` which includes the AI model's `generate` function, an `executeTool` function, system and user prompts, conversation history, and tool definitions. It manages model call limits, tool call limits, and a global timeout.

Key components:
*   `HarnessLedger`: Records all events in the conversation, ensuring an append-only projection of the session surface.
*   `HarnessGenerate`: An interface for the AI model's generation capability, taking system messages, user messages, tools, and an abort signal.
*   `HarnessToolExecutor`: An interface for executing tools defined by the AI model. Currently, only `read_context` is implemented.

The loop proceeds in steps, making model calls and executing tools as directed by the model. It enforces limits on the number of model calls and tool calls to prevent infinite loops and manage resource usage.

```mermaid
graph "HarnessLoop"
    A["runHarnessLoop Input"] --> B["Initialize Ledger, Limits, Abort Signal, Timer"]
    B --> C["Append History to Ledger"]
    C --> D["Append User Message to Ledger"]
    subgraph "Model Call Steps (maxModelCalls)"
    D --> E["Check for Abort/Timeout"]
    E --> F["Call input.generate with Ledger Snapshot"]
    F --> G["Check for Abort/Timeout"]
    G --> H["Validate Model Response: Assistant Message, Tool Calls"]
    H -- "No Tool Calls" --> I["Return Result: Text from Assistant, Ledger Events"]
    H -- "Tool Calls Present" --> J["Validate Tool Calls, Check maxTools Limit"]
    subgraph "Tool Execution"
    J --> K["Check for Abort/Timeout"]
    K --> L["Execute Tool via input.executeTool"]
    L --> M["Check for Abort/Timeout"]
    M --> N["Append Tool Result to Ledger"]
    end
    N --> F
    end
    F -- "maxModelCalls reached" --> O["Error: Max Model Calls Reached"]
    B -- "Timeout or External Abort" --> P["Error: Request Cancelled/Timeout"]
```
Sources: [src/core/harness/loop.ts:1-100]()

## Background Harness Runtime

The background runtime for the DeepSeek Harness is set up in `src/app/background/harnessRuntime.ts`. This is an application composition root that integrates the harness functionality with the extension's background service worker.

It performs the following key tasks:
1.  **Initializes `HarnessRuntime`**: This runtime (`src/services/harness/runtime.ts`) adapts the core `runHarnessLoop` to FluentRead's AI SDK and model usage tracking.
2.  **Initializes `HarnessConversationRuntime`**: This component (`src/services/harness/conversation.ts`) handles conversation persistence, streaming, and recovery.
3.  **Creates `ReadingAssistantHandler`**: This handler (`src/features/reading-assistant/background.ts`) manages concurrent reading requests, enforces site eligibility rules, and handles request cancellation based on tab changes or user actions.
4.  **Sets up `ReadingSessionHandler`**: Manages session-related messages, such as listing and retrieving historical sessions.
5.  **Attaches Stream Port**: Uses `attachReadingStreamPort` to enable real-time streaming of AI responses to the content script.
6.  **Persistence and Cleanup**: Integrates with `harnessSessionRepository` for IndexedDB storage of sessions and sets up alarms for periodic cleanup of old sessions.
7.  **Config and Tab Lifecycle Integration**: Listens for configuration changes to cancel active requests if settings change and cancels requests when tabs are removed or updated.

```mermaid
graph "HarnessBackground"
    A["installHarnessBackgroundRuntime"] --> B["createHarnessRuntime"]
    B --> C["createHarnessConversationRuntime"]
    C --> D["createReadingAssistantHandler"]
    C --> E["createReadingSessionHandler"]
    D -- "Handles 'fluentReadHarness' messages" --> F["Background Message Router"]
    E -- "Handles 'fluentReadHarness' sessions- messages" --> F
    F --> G["browser.runtime.onConnect"]
    G -- "Port for streaming" --> H["attachReadingStreamPort"]
    H --> D
    D -- "Eligibility Check" --> I["isExtensionDisabledOnSite"]
    C -- "Session Storage" --> J["harnessSessionRepository"]
    J -- "Recovery & Pruning" --> K["browser.alarms.onAlarm"]
    K --> L["harnessSessionRepository.prune"]
    A --> M["subscribeConfig"]
    M -- "Config Changes" --> D
    A --> N["browser.tabs.onRemoved"]
    N --> D
    A --> O["browser.tabs.onUpdated"]
    O --> D
```
Sources: [src/app/background/harnessRuntime.ts:1-65]()

## Conversation Persistence in IndexedDB

Conversation persistence is handled by `src/services/harness/conversation.ts` and `src/platform/storage/harnessSessionRepository.ts`. The `createHarnessConversationRuntime` function is responsible for managing the lifecycle of a reading session, including saving partial and complete responses, handling cancellations, and recovering interrupted sessions.

*   **`HarnessSessionRepository`**: Interacts with IndexedDB to store `HarnessSession` objects. It provides methods for `upsertTurn`, `get`, `list`, `delete`, `clear`, and `recoverInterrupted`.
*   **Session Structure**: Each session (`HarnessSession`) contains the original text, context, and a list of turns (`HarnessStoredTurn`). Each turn includes the question, answer, intent, status, and model information.
*   **Streaming Checkpoints**: During streaming, partial answers are periodically saved (checkpointed) to IndexedDB every 500ms. This allows for recovery of partially generated responses if the extension restarts or the user navigates away.
*   **30-Day Retention**: Sessions are retained for 30 days from their creation date. A pruning mechanism (triggered by alarms) cleans up expired sessions.
*   **Incognito Mode**: In incognito mode, sessions are not saved or retrieved to maintain user privacy.
*   **Concurrency and Generation**: Uses a "generation" mechanism (`captureGeneration`) to prevent stale snapshots from being saved if a session is deleted or cleared while it's being restored or updated.

```mermaid
sequenceDiagram
    actor U as "User (Content Script)"
    participant RP as "ReadingPanel.vue"
    participant BG as "Background Script (harnessRuntime)"
    participant CR as "HarnessConversationRuntime"
    participant HR as "HarnessSessionRepository (IndexedDB)"
    participant LLM as "AI Model (via HarnessRuntime)"

    U->>RP: Selects text, clicks "Understand"
    RP->>BG: "fluentReadHarness" message (action: 'run')
    BG->>CR: run(request, signal, onProgress, privateContext)
    CR->>HR: get(sessionId) (if restoring)
    HR-->>CR: previousSession (or null)
    CR->>HR: upsertTurn(session, initialTurn, generation)
    CR->>LLM: run(restoredRequest, signal, publish)
    loop Streaming Response
        LLM-->>CR: progress (kind: 'text', 'model')
        CR->>RP: onProgress (via streamPort)
        CR->>HR: (throttled) upsertTurn(session, currentTurn, generation)
    end
    alt Request Completed Successfully
        LLM-->>CR: final response (success: true)
        CR->>HR: upsertTurn(session, completedTurn, generation)
        CR-->>BG: final response
    else User Cancels / Aborts
        RP->>BG: "fluentReadHarness" message (action: 'cancel')
        BG->>CR: signal.abort()
        CR->>HR: upsertTurn(session, stoppedTurn, generation)
        CR-->>BG: cancelled response
    else Model/Network Error
        LLM-->>CR: error response
        CR->>HR: upsertTurn(session, errorTurn, generation)
        CR-->>BG: error response
    end
    BG-->>RP: final response (or error/cancellation)

    Note over HR: Periodic prune() removes sessions older than 30 days
    Note over HR: recoverInterrupted() on startup
```
Sources: [src/services/harness/conversation.ts:1-109](), [tests/harnessConversationPersistence.test.ts:1-99]()

## Reading Panel UI

The user interface for the Reading Assistant is implemented in `src/features/reading-assistant/ui/ReadingPanel.vue` [src/features/reading-assistant/ui/ReadingPanel.vue:1-44](). This Vue component is injected into the page as part of the selection translation card.

Key features of the UI:
*   **Action Buttons**: Displays buttons for "Meaning," "Grammar," "Usage," and "Practice" based on user preferences.
*   **Streaming Display**: Shows the AI model's response incrementally as it arrives.
*   **Conversation History**: Allows users to view recent sessions and restore them. It also displays the full Q&A for a selected session.
*   **Follow-up Questions**: Provides an input field for users to ask follow-up questions within the same session.
*   **Error Handling**: Displays error messages and provides options to retry or open settings.
*   **Vocabulary Integration**: If the response contains an English word, a button to "Add to Vocabulary Book" is shown.
*   **Context Control**: Displays the active text (selection or whole sentence) and offers an "Understand Whole Sentence" option if applicable.
*   **Session Status**: Indicates if the session is in private mode (not saved) or if it's saved locally for 30 days.

Sources: [src/features/reading-assistant/ui/ReadingPanel.vue:1-54]()

## Streaming Implementation

Streaming of AI responses is a critical part of the DeepSeek Harness user experience.
*   **`attachReadingStreamPort`**: Called in the background script to listen for connection requests from content scripts. When a port is established, it attaches a listener to handle streaming progress updates from the `ReadingAssistantHandler`.
*   **`ReadingAssistantHandler`**: When `deps.run` publishes progress updates, the `publish` function within `ReadingAssistantHandler` sends these updates over the established stream port to the content script.
*   **`ReadingPanel.vue`**: The Vue component listens for these streaming updates and incrementally renders the AI's response in real-time.

This setup ensures that users see the AI's response as it's being generated, improving perceived performance and user engagement.

Sources: [src/features/reading-assistant/background.ts:97-101](), [src/features/reading-assistant/ui/ReadingPanel.vue:1-44]()

## Harness Reading Report

The `docs/reports/harness-reading-20260905.md` document serves as a detailed implementation report for the DeepSeek Harness feature. It outlines the implemented functionalities, product positioning, core kernel details, and current boundaries.

Key aspects covered in the report:
*   **Implemented Features**: A table detailing capabilities like reading entry points, session restoration, whole sentence understanding, four learning actions (meaning, grammar, usage, practice), continuous learning, result operations (stop, retry, copy, add to vocabulary), context control, service/model selection, settings, and lifecycle management.
*   **Kernel and Open Source Origin**: Specifies that FluentRead integrates a subset of DeepSeek Harness session surface, adapting it for the browser environment. It clarifies that the model/tool loop is an independent, bounded implementation within FluentRead.
*   **Current Boundaries**: Explicitly states what the current implementation does *not* cover, such as full-page translation integration or independent grammar parsers.
*   **Streaming and 30-Day Sessions**: Details how streaming responses are handled, how partial answers are saved, and the 30-day retention policy for conversation history in IndexedDB.
*   **Verification Records**: Includes comprehensive testing results, including unit, architecture, and coverage tests, as well as browser automation and regression scripts.

Sources: [docs/reports/harness-reading-20260905.md:1-175]()

---

# Page: Writing Assistant and Translation Center

# Writing Assistant and Translation Center

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reports/document-workbench-20260906.md](docs/reports/document-workbench-20260906.md)
- [docs/writing-assistant.md](docs/writing-assistant.md)
- [scripts/testing/run-writing-assistant-test.cjs](scripts/testing/run-writing-assistant-test.cjs)
- [src/app/document-translation/DocumentSegmentEditor.vue](src/app/document-translation/DocumentSegmentEditor.vue)
- [src/app/document-translation/index.ts](src/app/document-translation/index.ts)
- [src/core/config/catalog.ts](src/core/config/catalog.ts)
- [src/core/config/writing.ts](src/core/config/writing.ts)
- [src/features/document-translation/services/translation.ts](src/features/document-translation/services/translation.ts)
- [src/features/document-translation/ui/presentation.ts](src/features/document-translation/ui/presentation.ts)
- [src/features/settings/ui/WritingSettings.vue](src/features/settings/ui/WritingSettings.vue)
- [src/features/translation-center/ui/TranslationCenter.vue](src/features/translation-center/ui/TranslationCenter.vue)
- [src/features/video-subtitle/content/runtime.ts](src/features/video-subtitle/content/runtime.ts)
- [src/features/writing-assistant/background.ts](src/features/writing-assistant/background.ts)
- [src/features/writing-assistant/editors.ts](src/features/writing-assistant/editors.ts)
- [src/features/writing-assistant/types.ts](src/features/writing-assistant/types.ts)
- [src/features/writing-assistant/ui/WritingPanel.vue](src/features/writing-assistant/ui/WritingPanel.vue)
- [src/features/writing-assistant/ui/WritingSurface.vue](src/features/writing-assistant/ui/WritingSurface.vue)
- [src/services/writing/runtime.ts](src/services/writing/runtime.ts)
- [tests/documentTranslationApi.test.ts](tests/documentTranslationApi.test.ts)
- [tests/documentTranslationPresentation.test.ts](tests/documentTranslationPresentation.test.ts)
- [tests/translationLanguage.test.ts](tests/translationLanguage.test.ts)
- [tests/writingCore.test.ts](tests/writingCore.test.ts)
- [tests/writingRuntime.test.ts](tests/writingRuntime.test.ts)

</details>



This leaf page details the implementation, data flows, and architectural boundaries of FluentRead's **Writing Assistant** (`features/writing-assistant`) and **Translation Center** (`features/translation-center`) subsystems. The Writing Assistant provides context-aware AI text generation, reply drafting, translation, and refinement integrated directly into web editors (Gmail and GitHub), backed by strict language isolation and role-based prompt construction. The Translation Center provides a multi-service comparison workspace for evaluating translation outputs across distinct providers concurrently.

---

## 1. Writing Assistant Configuration and Domain Model

The writing assistant configuration layer, defined in `src/core/config/writing.ts` [src/core/config/writing.ts:1-101](), manages user preferences, available writing intents, formatting options, and domain-specific entry rules.

### Preferences and Normalization

Writing behavior is governed by `WritingPreferences` [src/core/config/writing.ts:39-42](), which specifies enablement state, service/model selection, output language, reference language, tone, length, style, and role. Normalization functions such as `normalizeWritingPreferences` [src/core/config/writing.ts:78-91]() validate inputs, filter against available custom OpenAI providers, and apply safe defaults (e.g., short length, natural tone, auto style).

Supported writing intents (`WRITING_ACTIONS`) include drafting (`draft`), replying (`reply`), polishing (`polish`), continuation (`continue`), shortening (`shorten`), translation (`translate`), summarization (`summarize`), and free chat (`chat`) [src/core/config/writing.ts:13-18]().

### Web Editor Domain Boundaries

To prevent unauthorized or noisy DOM injection, writing entry points are restricted via `isWritingPage(url)` [src/core/config/writing.ts:94-101](). The assistant strictly operates under `https://` on two supported domains:
- **Gmail**: `mail.google.com` matching path `/mail(/|$)` [src/core/config/writing.ts:98]().
- **GitHub**: `github.com` matching specific issue or pull request routes `/[:owner]/[:repo]/(issues|pull)/[:id](/|$)` [src/core/config/writing.ts:99]().

```mermaid
graph TD
  A["User URL Input"] --> B{{"isWritingPage(url)"}}
  B -->|"https://mail.google.com/mail/"| C["Enable Gmail Writing Integration"]
  B -->|"https://github.com/owner/repo/issues/1"| D["Enable GitHub Writing Integration"]
  B -->|"Other Domains / HTTP"| E["Disable Writing Injection"]

  sub-title ["Natural Language Space to Code Entity Space"]
  click A "https://github.com/FluentRead/FluentRead" "Natural Language Input"
  click B "src/core/config/writing.ts:94-101" "Code Entity: isWritingPage"
```
*Diagram 1: Mapping target web environments to `isWritingPage` verification logic.*

Sources: `src/core/config/writing.ts` [src/core/config/writing.ts:1-101]()

---

## 2. Writing Model Runtime and AI Orchestration

The writing model runtime (`src/services/writing/runtime.ts` [src/services/writing/runtime.ts:1-110]()) bridges user requests with AI generation services using the Vercel AI SDK (`streamText`) [src/services/writing/runtime.ts:7-]().

### Execution Pipeline

When a `WritingRequest` is received, `createWritingRuntime` [src/services/writing/runtime.ts:39-] performs these validation and execution steps:
1. **Config & Credential Check**: Validates that the writing assistant is enabled [src/services/writing/runtime.ts:43](), a valid harness service is configured [src/services/writing/runtime.ts:46](), and API keys are present via `isApiKeyRequired` [src/services/writing/runtime.ts:48]().
2. **Language Isolation**: Resolves target languages via `resolveWritingLanguage` [src/services/writing/runtime.ts:51]() and constructs strict system prompts (`languageRequirement`) [src/services/writing/runtime.ts:53]() mandating that the response be written *exclusively* in the target language, ignoring conflicting instructions embedded within user drafts or web page context.
3. **Intent & Role Prompt Construction**: Appends intent-specific instructions (e.g., `instructions[request.intent]` [src/services/writing/runtime.ts:18-23]()), tone adjustments [src/services/writing/runtime.ts:56](), and role presets (e.g., maintainer, developer, support) [src/services/writing/runtime.ts:29-38]() while enforcing strict factual boundaries (e.g., developer/maintainer roles must not fabricate permission or automated issue resolution) [src/services/writing/runtime.ts:76-77]().
4. **Model Streaming**: Invokes `streamText` using a model instance resolved through the harness gateway (`createHarnessLanguageModel`) [src/services/writing/runtime.ts:13]() and records usage metrics (`createHarnessUsageEvent`) [src/services/writing/runtime.ts:14]().

```mermaid
graph TD
  Req["WritingRequest (intent, draft, instruction)"] --> Val["createWritingRuntime validation"]
  Val --> Lang["resolveWritingLanguage and languageRequirement"]
  Lang --> Prompts["Compose system prompt (intent + role + tone + length)"]
  Prompts --> Gateway["createHarnessLanguageModel"]
  Gateway --> Stream["streamText (Vercel AI SDK)"]
  Stream --> Res["WritingResponse (success, text, usage)"]

  sub-title ["Natural Language Space to Code Entity Space"]
  click Req "src/features/writing-assistant/types.ts" "WritingRequest Type"
  click Val "src/services/writing/runtime.ts:40-50" "Validation Logic"
  click Gateway "src/services/harness/modelGateway.ts" "Model Gateway"
  click Stream "src/services/writing/runtime.ts:7" "streamText execution"
```
*Diagram 2: Writing runtime execution data flow from request to streamed AI output.*

Sources: `src/services/writing/runtime.ts` [src/services/writing/runtime.ts:1-110](), `tests/writingRuntime.test.ts` [tests/writingRuntime.test.ts:1-211]()

---

## 3. Writing Assistant UI and Host Editor Integration

The user-facing writing interface centers around `WritingPanel.vue` (`src/features/writing-assistant/ui/WritingPanel.vue` [src/features/writing-assistant/ui/WritingPanel.vue:1-223]()) and supporting surface components (`WritingSurface.vue`).

### UI Components and Workflow

- **WritingPopover**: Anchors the floating panel adjacent to active text areas in Gmail and GitHub.
- **Style and Language Controls**: Allows users to dynamically switch output languages, reference languages, and adjust reply length, tone, style, and persona role [src/features/writing-assistant/ui/WritingPanel.vue:21-26]().
- **Safe Markdown Preview**: Renders generated text using `ReadingAnswer` with a strict subset of Markdown, disabling execution of embedded scripts or external asset loading [src/features/writing-assistant/ui/WritingPanel.vue:41]().
- **Editor Synchronization**: Writes generated content back to the host editor. For Gmail, it outputs clean plain text stripped of heavy markup; for GitHub, it preserves Markdown syntax [docs/writing-assistant.md:23]().

Sources: `src/features/writing-assistant/ui/WritingPanel.vue` [src/features/writing-assistant/ui/WritingPanel.vue:1-223](), `docs/writing-assistant.md` [docs/writing-assistant.md:1-27]()

---

## 4. Translation Center Aggregated Workspace

The Translation Center (`features/translation-center`) provides a side-by-side comparison workspace where users can submit input text and evaluate simultaneous outputs from multiple machine and AI translation services.

### Core Architecture and UI (`TranslationCenter.vue`)

Implemented in `src/features/translation-center/ui/TranslationCenter.vue` [src/features/translation-center/ui/TranslationCenter.vue:1-903](), the workspace manages:
- **Source and Target Language Selectors**: Synchronized with core language options (`options.to`, `options.from`) with support for language swapping and persistence patches [src/features/translation-center/ui/TranslationCenter.vue:11-34]().
- **Service Picker Popover**: Allows users to search and add translation services from a categorized catalog, filtering out unavailable browser-native engines (e.g., Chrome Built-in Translator when unsupported) [src/features/translation-center/ui/TranslationCenter.vue:9-88]().
- **Card Sorting & State Management**: Supports drag-and-drop reordering of comparison cards, individual card retry operations, and concurrent translation execution with granular state tracking (`idle`, `loading`, `success`, `error`) [src/features/translation-center/ui/TranslationCenter.vue:148-156]().
- **Batch Operations**: Provides a "Copy All" utility to aggregate successful results across all comparison cards [src/features/translation-center/ui/TranslationCenter.vue:137-145]().

Sources: `src/features/translation-center/ui/TranslationCenter.vue` [src/features/translation-center/ui/TranslationCenter.vue:1-903]()

---

# Page: Input Box, Hotkeys and Quick Translation

# Input Box, Hotkeys and Quick Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/background/configMessageHandlers.ts](src/app/background/configMessageHandlers.ts)
- [src/app/content/hotkeyRuntime.ts](src/app/content/hotkeyRuntime.ts)
- [src/app/content/pageLifecycle.ts](src/app/content/pageLifecycle.ts)
- [src/app/content/qqMailFrameRuntime.ts](src/app/content/qqMailFrameRuntime.ts)
- [src/platform/shadow-ui/pageBridgeCore.ts](src/platform/shadow-ui/pageBridgeCore.ts)
- [src/services/config/store.ts](src/services/config/store.ts)
- [src/services/translation/legacyPageCache.ts](src/services/translation/legacyPageCache.ts)
- [tests/config.test.ts](tests/config.test.ts)
- [tests/contentHotkeyRuntime.test.ts](tests/contentHotkeyRuntime.test.ts)
- [tests/fixtures/translation-pages/github-pr-4038.html](tests/fixtures/translation-pages/github-pr-4038.html)
- [tests/fixtures/translation-pages/qqmail-reading.html](tests/fixtures/translation-pages/qqmail-reading.html)
- [tests/mainWorldBridgeCore.test.ts](tests/mainWorldBridgeCore.test.ts)
- [tests/translationDocumentCorpus.test.ts](tests/translationDocumentCorpus.test.ts)

</details>



This page details the implementation of input box translation, hotkey management, and quick translation features within FluentRead. It covers how input fields are hooked, the hotkey runtime and profiles, conflict resolution for quick translation profiles, and special handling for site rules and QQ Mail frames.

## Input Box Hooking and Tooltip

The input box translation feature allows users to translate text directly within input fields. This involves identifying eligible input elements, capturing user input, sending it for translation, and then displaying the translated text.

The core logic for identifying and interacting with input elements resides in `src/features/input-translation/content/inputBox.ts` [src/features/input-translation/content/inputBox.ts:1-10]().

Key functions and their roles:
*   `isInputElement(element: HTMLElement)` [src/features/input-translation/content/inputBox.ts:40-54](): Determines if a given HTML element is a valid input field for translation. It checks for `INPUT`, `TEXTAREA`, and `contenteditable="plaintext-only"` elements, while excluding password fields, disabled inputs, and rich text editors.
*   `getDeepActiveElement(document: Document)` [tests/inputBox.test.ts:57-64](): Traverses Shadow DOM boundaries to find the truly active element, ensuring that inputs within shadow roots are correctly identified.
*   `getInputBoxText(element: HTMLElement)` [tests/inputBox.test.ts:75-77](): Extracts the text content from an input element, handling both `value` for `<input>`/`<textarea>` and `innerText`/`textContent` for `contenteditable` elements.
*   `getInputBoxValueSnapshot(element: HTMLElement)` [tests/inputBox.test.ts:79-89](): Captures a snapshot of the input element's value. This snapshot is crucial for detecting user edits during the asynchronous translation process, preventing translated text from overwriting new user input [tests/inputBox.test.ts:106-127]().
*   `canCommitInputBoxTranslation(...)` [tests/inputBox.test.ts:95-142](): A guard function that checks various conditions before committing a translation to an input box. These conditions include:
    *   The feature signal not being aborted (e.g., due to the feature being disabled) [tests/inputBox.test.ts:95-104]().
    *   The current value of the input box matching the value that was sent for translation (`expectedValue === currentValue`) [tests/inputBox.test.ts:106-127](). This prevents overwriting user edits.
    *   The configuration generation matching, ensuring that the translation is based on the currently active settings [tests/inputBox.test.ts:129-142]().
    *   The feature being enabled and the site not being disabled.

The tooltip for input box translation provides visual feedback to the user, indicating that translation is available or in progress.

Sources:
*   [src/features/input-translation/content/inputBox.ts:1-10]()
*   [src/features/input-translation/content/inputBox.ts:40-54]()
*   [tests/inputBox.test.ts:57-64]()
*   [tests/inputBox.test.ts:75-77]()
*   [tests/inputBox.test.ts:79-89]()
*   [tests/inputBox.test.ts:95-142]()
*   [tests/inputBox.test.ts:106-127]()
*   [tests/inputBox.test.ts:129-142]()

## Hotkey Runtime and Profiles

The hotkey runtime (`src/app/content/hotkeyRuntime.ts` [src/app/content/hotkeyRuntime.ts:1-6]()) is responsible for intercepting keyboard and mouse events on the host page and routing them to the appropriate FluentRead translation actions based on user configuration, site-specific rules, and conflict resolution logic.

### Hotkey Processing Flow

The `createContentHotkeyRuntime` function [src/app/content/hotkeyRuntime.ts:45-47]() initializes an isolated keyboard state for a given document. This prevents hotkey combinations from lingering if a page becomes invalid.

1.  **Event Listening**: The runtime attaches `keydown` and `keyup` event listeners to the `document` [src/app/content/hotkeyRuntime.ts:145-146]().
2.  **Event Trust and Site Rules**: It first checks if the event is trusted (`event.isTrusted`) and if the FluentRead extension is disabled on the current site (`isSiteDisabled()`) [src/app/content/hotkeyRuntime.ts:146-147](). Untrusted events or events on disabled sites are ignored.
3.  **Hotkey Normalization**: Special keys (e.g., `escape`, `enter`, `alt`, `control`) are normalized for consistent matching [src/app/content/hotkeyRuntime.ts:18-34]().
4.  **Conflict Resolution (Selection vs. Full-Page)**:
    *   If a selection is active and a selection translation hotkey is pressed, it takes precedence over full-page translation hotkeys [src/app/content/hotkeyRuntime.ts:149-154]().
    *   `shouldReserveSelectionShortcut(event: KeyboardEvent)` [src/app/content/hotkeyRuntime.ts:73-86]() determines if the current event should be reserved for selection translation. This involves checking if selection translation is enabled, if there's an active selection candidate (`hasActiveSelectionTranslationCandidate()`), and if the event matches the configured selection hotkey.
5.  **Full-Page Translation Hotkey**:
    *   The `installFloatingBallHotkey` function [src/app/content/hotkeyRuntime.ts:105-106]() handles the hotkey for toggling full-page translation.
    *   It tracks currently pressed hotkeys in `hotkeysPressed` [src/app/content/hotkeyRuntime.ts:106-107]().
    *   When the configured full-page hotkey combination is detected, it calls `toggleFullPageTranslation()` [src/app/content/hotkeyRuntime.ts:160-161]().
    *   `toggleFullPageTranslation()` [src/app/content/hotkeyRuntime.ts:98-103]() checks `isFullPageTranslationActive()` [src/features/full-page-translation/public.ts:12]() to determine whether to `restoreOriginalContent()` [src/features/full-page-translation/public.ts:15]() or `autoTranslateEnglishPage()` [src/features/full-page-translation/public.ts:8](). This ensures consistency with the actual full-page translation state, not just the floating ball's local state [src/app/content/hotkeyRuntime.ts:99-100]().

### Hotkey Profiles

FluentRead supports different hotkey profiles for various translation actions:

*   **Selection Translation Hotkey**: Configured via `config.selectionTranslatorTrigger` and `config.customSelectionTranslatorHotkey` [src/app/content/hotkeyRuntime.ts:51-54]().
*   **Floating Ball / Full-Page Translation Hotkey**: Configured via `config.floatingBallHotkey` and `config.customFloatingBallHotkey` [src/app/content/hotkeyRuntime.ts:113-116]().

The `matchesConfiguredHotkey` and `shouldClaimConfiguredHotkey` functions from `src/core/hotkey` [src/app/content/hotkeyRuntime.ts:9]() are used to match events against these configured profiles.

```mermaid
graph TD
    A["User Keyboard/Mouse Event"] --> B{"Event.isTrusted?"};
    B -- No --> F["Ignore Event"];
    B -- Yes --> C{"Site Disabled?"};
    C -- Yes --> F;
    C -- No --> D{"Selection Translation Enabled?"};
    D -- No --> E{"Full-Page Hotkey Pressed?"};
    D -- Yes --> G{"Active Selection Candidate?"};
    G -- Yes --> H{"Event matches Selection Hotkey?"};
    H -- Yes --> I["Perform Selection Translation"];
    H -- No --> E;
    E -- Yes --> J["Toggle Full-Page Translation"];
    E -- No --> F;

    subgraph "Selection Translation Logic"
        G -- No --> E;
        I --> K["Prevent Default"];
    end

    subgraph "Full-Page Translation Logic"
        J --> L{"isFullPageTranslationActive?"};
        L -- Yes --> M["Restore Original Content"];
        L -- No --> N["Auto-Translate Page"];
    end
```
Title: "Hotkey Runtime Flow"

Sources:
*   [src/app/content/hotkeyRuntime.ts:1-6]()
*   [src/app/content/hotkeyRuntime.ts:9]()
*   [src/app/content/hotkeyRuntime.ts:18-34]()
*   [src/app/content/hotkeyRuntime.ts:45-47]()
*   [src/app/content/hotkeyRuntime.ts:51-54]()
*   [src/app/content/hotkeyRuntime.ts:73-86]()
*   [src/app/content/hotkeyRuntime.ts:98-103]()
*   [src/app/content/hotkeyRuntime.ts:105-106]()
*   [src/app/content/hotkeyRuntime.ts:106-107]()
*   [src/app/content/hotkeyRuntime.ts:113-116]()
*   [src/app/content/hotkeyRuntime.ts:145-146]()
*   [src/app/content/hotkeyRuntime.ts:146-147]()
*   [src/app/content/hotkeyRuntime.ts:149-154]()
*   [src/app/content/hotkeyRuntime.ts:160-161]()
*   [src/features/full-page-translation/public.ts:8]()
*   [src/features/full-page-translation/public.ts:12]()
*   [src/features/full-page-translation/public.ts:15]()

## Quick Translation Profile Conflict Resolution

The `src/app/content/quickTranslationRuntime.ts` [src/app/content/quickTranslationRuntime.ts:1-6]() module integrates quick translation gestures with the current page configuration, selection priority, and full-page/hover translation executors. It resolves request-level overrides for quick translation profiles and manages conflicts between different translation actions.

### Integration with Hotkey Runtime

The `mountConfiguredQuickTranslation` function [src/app/content/quickTranslationRuntime.ts:22-29]() is the entry point for setting up quick translation. It takes the global `Config`, the `ContentHotkeyRuntime`, `isSiteDisabled` status, an `AbortSignal` for lifecycle management, and optional callbacks for legacy keyboard gestures and full-page translation.

It then calls `mountQuickTranslationContentFeature` from `src/features/quick-translation/public` [src/app/content/quickTranslationRuntime.ts:10]() to install the quick translation feature. This feature receives various dependencies, including:

*   **Hotkey-related functions**: `shouldReserveSelectionShortcut`, `getConfiguredSelectionHotkey`, `getCustomSelectionHotkey`, `hasActiveSelectionTranslationCandidate` from the `ContentHotkeyRuntime` [src/app/content/quickTranslationRuntime.ts:40-43](). This allows quick translation to respect selection hotkey priorities.
*   **Translation execution functions**: `runHover` and `runFullPage` [src/app/content/quickTranslationRuntime.ts:46-63]().

### Conflict Resolution Logic

1.  **Selection Priority**: The `ContentHotkeyRuntime` ensures that if a selection translation hotkey is pressed and there's an active selection, it takes precedence over other hotkeys, including quick translation hotkeys [src/app/content/hotkeyRuntime.ts:149-154]().
2.  **Quick Translation Profile Resolution**: When a quick translation hotkey is triggered, `resolveQuickTranslationInvocation` from `src/features/quick-translation/core` [src/app/content/quickTranslationRuntime.ts:9]() is used to determine the specific translation parameters (service, model, target language, display mode) based on the activated profile and the global configuration [tests/quickTranslationRuntime.test.ts:74-85]().
3.  **Full-Page Quick Translation**:
    *   If a quick translation profile specifies a "full-page" action, the `runFullPage` callback is invoked [src/app/content/quickTranslationRuntime.ts:50-63]().
    *   This function first calls `cancelPendingHoverTranslation()` [src/app/content/quickTranslationRuntime.ts:52]() to clear any ongoing hover translations.
    *   If a `runFullPage` callback is provided (e.g., for QQ Mail frames), it's used directly [src/app/content/quickTranslationRuntime.ts:51-52]().
    *   Otherwise, it checks `isFullPageTranslationActive()` [src/app/content/quickTranslationRuntime.ts:54]() to determine if a full-page translation is already in progress.
        *   If active and the *same* quick translation profile is triggered again, it `restoreOriginalContent()` [src/app/content/quickTranslationRuntime.ts:56]() to stop the translation.
        *   If active but a *different* profile is triggered, it `restoreOriginalContent()` [src/app/content/quickTranslationRuntime.ts:56]() and then `autoTranslateEnglishPage()` [src/app/content/quickTranslationRuntime.ts:62]() with the new profile's invocation [tests/quickTranslationRuntime.test.ts:102-137]().
        *   If not active, it `restoreOriginalContent()` [src/app/content/quickTranslationRuntime.ts:60]() (to ensure a clean slate) and then `autoTranslateEnglishPage()` [src/app/content/quickTranslationRuntime.ts:62]() with the new profile's invocation.
    *   The `activeFullPageInvocation` variable [src/app/content/quickTranslationRuntime.ts:30]() tracks the identity of the currently active full-page quick translation to enable toggling with the same hotkey.

```mermaid
graph TD
    A["mountConfiguredQuickTranslation"] --> B{"mountQuickTranslationContentFeature"};
    B --> C["Quick Translation Hotkey Triggered"];
    C --> D{"Resolve Quick Translation Profile"};
    D --> E{"Profile Action: Hover or Full-Page?"};

    E -- Hover --> F["runHover(profile, mouseX, mouseY, invocation)"];
    F --> G["handleTranslation(resolvedInvocation)"];

    E -- Full-Page --> H["runFullPage(profile)"];
    H --> I["cancelPendingHoverTranslation()"];
    H --> J{"External runFullPage callback?"};
    J -- Yes --> K["Call External runFullPage(resolvedInvocation)"];
    J -- No --> L{"isFullPageTranslationActive()?"};
    L -- Yes --> M{"Same Profile as activeFullPageInvocation?"};
    M -- Yes --> N["restoreOriginalContent()"];
    M -- No --> O["restoreOriginalContent()"];
    O --> P["autoTranslateEnglishPage(resolvedInvocation)"];
    L -- No --> Q["restoreOriginalContent()"];
    Q --> P;
    P --> R["Set activeFullPageInvocation"];
```
Title: "Quick Translation Profile Resolution and Execution"

Sources:
*   [src/app/content/hotkeyRuntime.ts:149-154]()
*   [src/app/content/quickTranslationRuntime.ts:1-6]()
*   [src/app/content/quickTranslationRuntime.ts:9]()
*   [src/app/content/quickTranslationRuntime.ts:10]()
*   [src/app/content/quickTranslationRuntime.ts:22-29]()
*   [src/app/content/quickTranslationRuntime.ts:30]()
*   [src/app/content/quickTranslationRuntime.ts:40-43]()
*   [src/app/content/quickTranslationRuntime.ts:46-63]()
*   [src/app/content/quickTranslationRuntime.ts:50-63]()
*   [src/app/content/quickTranslationRuntime.ts:51-52]()
*   [src/app/content/quickTranslationRuntime.ts:52]()
*   [src/app/content/quickTranslationRuntime.ts:54]()
*   [src/app/content/quickTranslationRuntime.ts:56]()
*   [src/app/content/quickTranslationRuntime.ts:60]()
*   [src/app/content/quickTranslationRuntime.ts:62]()
*   [tests/quickTranslationRuntime.test.ts:74-85]()
*   [tests/quickTranslationRuntime.test.ts:102-137]()

## Site Rules and QQ Mail Frame Special Case

FluentRead respects site-specific rules to disable the extension on certain domains (`config.disabledExtensionDomains`) [src/features/site-rules/domain.ts:3](). This is checked by `isSiteDisabled()` callbacks passed to the hotkey and quick translation runtimes.

### QQ Mail Frame Handling

QQ Mail presents a special case due to its use of iframes for displaying email content. FluentRead provides specific handling for both the top-level QQ Mail frame and the `readmail` iframe.

#### Top-Level QQ Mail Frame (`src/app/content/qqMailFrameRuntime.ts` [src/app/content/qqMailFrameRuntime.ts:27-56]())

*   The `installQqMailTopFrameBridge` function [src/app/content/qqMailFrameRuntime.ts:27-28]() is called if the current URL matches `isQqMailLegacyTopUrl` [src/app/content/qqMailFrameRuntime.ts:28]().
*   It sets up a message listener (`browser.runtime.onMessage.addListener`) to receive commands from the `readmail` iframe and respond with the current full-page translation state (`getFullPageTranslationFrameState()`) [src/app/content/qqMailFrameRuntime.ts:44-46]().
*   It also provides a `toggle` function that can be called by the `readmail` iframe to initiate or stop full-page translation in the top frame [src/app/content/qqMailFrameRuntime.ts:35-42](). This ensures that full-page translation actions originating from the iframe are executed in the main context.
*   Events `fluentread-translation-started` and `fluentread-translation-ended` are listened to, and a `qqMailFrameChanged` message is sent to the background script to notify about translation state changes [src/app/content/qqMailFrameRuntime.ts:52-53]().

#### QQ Mail `readmail` Iframe (`src/app/content/qqMailFrameRuntime.ts` [src/app/content/qqMailFrameRuntime.ts:59-118]())

*   The `startQqMailFrameApp` function [src/app/content/qqMailFrameRuntime.ts:59-60]() is executed if the current frame is an iframe (`window.top !== window`) and its URL matches `isQqMailReadmailUrl` [src/app/content/qqMailFrameRuntime.ts:59]().
*   It establishes communication with the top frame to determine if translation is authorized (`authorized`) [src/app/content/qqMailFrameRuntime.ts:68]().
*   A `createFrameSessionController` [src/app/content/qqMailFrameRuntime.ts:107]() is used to manage the translation session within the iframe, reading state from the top frame and sending commands back.
*   **Limited Features**: The `readmail` iframe only mounts hover translation and hotkey runtime, but *not* the floating ball or other top-level UI elements [src/app/content/qqMailFrameRuntime.ts:79-80]().
*   **Full-Page Action Forwarding**: When a full-page translation hotkey is pressed within the `readmail` iframe, the `toggle` function is called, which sends a `qqMailFrameRequest` message to the background script. The background script then forwards this command to the top-level frame to initiate or stop full-page translation [src/app/content/qqMailFrameRuntime.ts:72-77](). This is reflected in the `runFullPage` callback passed to `mountConfiguredQuickTranslation` [src/app/content/qqMailFrameRuntime.ts:104-105]().
*   **Styles**: `installPageStyles` [src/app/content/pageStyles.ts:10]() is used to inject necessary CSS into the iframe.
*   **Bilingual Sentence Highlight**: `syncBilingualSentenceHighlight` [src/app/content/qqMailFrameRuntime.ts:86]() is enabled if configured.

### Background Script Role (`src/features/full-page-translation/background/qqMailFrameHandlers.ts` [src/features/full-page-translation/background/qqMailFrameHandlers.ts:1-6]())

The background script acts as a relay for messages between the top-level QQ Mail frame and its `readmail` iframe.

*   `createQqMailFrameBackgroundHandlers` [src/features/full-page-translation/background/qqMailFrameHandlers.ts:95-96]() registers two handlers:
    *   `requestHandler`: Processes `qqMailFrameRequest` messages from the `readmail` iframe. It validates the sender (ensuring it's a `readmail` iframe within a legacy QQ Mail top frame) and forwards the translation command to the top-level frame (`frameId: 0`) [src/features/full-page-translation/background/qqMailFrameHandlers.ts:62-74]().
    *   `changedHandler`: Processes `qqMailFrameChanged` messages from the top-level QQ Mail frame. It validates the sender (ensuring it's the top frame) and broadcasts a `qqMailFrameRefresh` message to all `readmail` iframes within that tab, prompting them to refresh their state [src/features/full-page-translation/background/qqMailFrameHandlers.ts:78-92]().

This intricate communication ensures that translation actions initiated in the `readmail` iframe correctly affect the entire QQ Mail page, and that the iframe's state remains synchronized with the top frame's translation status.

Sources:
*   [src/app/content/pageStyles.ts:10]()
*   [src/app/content/qqMailFrameRuntime.ts:27-28]()
*   [src/app/content/qqMailFrameRuntime.ts:27-56]()
*   [src/app/content/qqMailFrameRuntime.ts:28]()
*   [src/app/content/qqMailFrameRuntime.ts:35-42]()
*   [src/app/content/qqMailFrameRuntime.ts:44-46]()
*   [src/app/content/qqMailFrameRuntime.ts:52-53]()
*   [src/app/content/qqMailFrameRuntime.ts:59]()
*   [src/app/content/qqMailFrameRuntime.ts:59-60]()
*   [src/app/content/qqMailFrameRuntime.ts:59-118]()
*   [src/app/content/qqMailFrameRuntime.ts:68]()
*   [src/app/content/qqMailFrameRuntime.ts:72-77]()
*   [src/app/content/qqMailFrameRuntime.ts:79-80]()
*   [src/app/content/qqMailFrameRuntime.ts:86]()
*   [src/app/content/qqMailFrameRuntime.ts:104-105]()
*   [src/app/content/qqMailFrameRuntime.ts:107]()
*   [src/features/full-page-translation/background/qqMailFrameHandlers.ts:1-6]()
*   [src/features/full-page-translation/background/qqMailFrameHandlers.ts:62-74]()
*   [src/features/full-page-translation/background/qqMailFrameHandlers.ts:78-92]()
*   [src/features/full-page-translation/background/qqMailFrameHandlers.ts:95-96]()
*   [src/features/site-rules/domain.ts:3]()

---

# Page: Testing and Development Tooling

# Testing and Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [src/core/i18n/messages/en-US.ts](src/core/i18n/messages/en-US.ts)
- [src/core/i18n/messages/es-ES.ts](src/core/i18n/messages/es-ES.ts)
- [src/core/i18n/messages/fr-FR.ts](src/core/i18n/messages/fr-FR.ts)
- [src/core/i18n/messages/ja-JP.ts](src/core/i18n/messages/ja-JP.ts)
- [src/core/i18n/messages/ko-KR.ts](src/core/i18n/messages/ko-KR.ts)
- [src/core/i18n/messages/ru-RU.ts](src/core/i18n/messages/ru-RU.ts)
- [src/core/i18n/messages/zh-CN.ts](src/core/i18n/messages/zh-CN.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [tests/test-matrix.json](tests/test-matrix.json)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)
- [vitest.coverage.config.ts](vitest.coverage.config.ts)

</details>



FluentRead employs a comprehensive verification strategy to ensure the reliability and correctness of its translation engine, WXT extension architecture, and browser integrations [docs/testing.md:1-4](). This strategy is built upon a four-group test matrix (`tests/test-matrix.json`), Vitest-based unit, functional, and architecture suites with strict coverage configurations (`vitest.coverage.config.ts`), and Playwright-driven browser automation scripts (`scripts/`) [docs/testing.md:3-16]().

The purpose of this page is to provide a high-level overview of the testing and development tooling, outlining the verification strategy and linking to child pages for detailed information on each component.

## Testing Philosophy and Matrix

The codebase emphasizes bridging the "Natural Language Space" with the "Code Entity Space," ensuring that DOM structures identified as translatable in `src/core/translation/dom.ts` and `src/core/translation/public.ts` are correctly handled by internal engines and safely rendered back to the page [tests/translationCore.test.ts:4-25](). The test suite is organized into four main groups: `architecture`, `unit`, `functional`, and `regression` [tests/test-matrix.json:4-154](). Each test file must belong to exactly one group, and the system enforces strict rules against miscategorization, duplicates, `.only` usage, unreasoned `.skip`, and coverage exclusion directives [docs/testing.md:3-5]().

### System Verification Flow

The following diagram illustrates how the testing tools interact with the extension components, highlighting the flow from development to code entities and natural language space.

```mermaid
graph TD
    subgraph "Development_Tooling"
        A["VitestRunner"] --> B["UnitAndArchitectureTests"]
        A --> C["CoverageEnforcement"]
        D["PlaywrightAutomation"] --> E["BrowserRegressionScripts"]
    end

    subgraph "Code_Entity_Space"
        E --> F["ExtensionBuildTargets"]
        F --> G["ContentAppRuntime"]
        G --> H["TranslationCore"]
        H --> I["TranslationProviders"]
    end

    subgraph "Natural_Language_Space"
        E --> J["RealWorldWebPages"]
        J --> K["TranslatedContentUI"]
    end

    B --> H
    C --> H
    C --> I
    E --> J
    K --> D
```
**Sources:** [tests/test-matrix.json:4-154](), [docs/testing.md:3-5](), [vitest.coverage.config.ts:1-10](), [src/core/translation/dom.ts:1-7]()

---

## Unit, Architecture and Coverage Tests

FluentRead utilizes Vitest for its unit, architecture, and functional tests. These tests are organized under the `tests/` directory and are designed to verify isolated logic, module boundaries, and the correct functioning of various components without requiring a full browser environment [tests/translationCore.test.ts:1-25]().

The `tests/test-matrix.json` file defines the categorization of all test files into `architecture`, `unit`, and `functional` groups [tests/test-matrix.json:4-290](). The `vitest.coverage.config.ts` enforces strict 100% coverage thresholds for statements, branches, functions, and lines for critical business modules [vitest.coverage.config.ts:1-10](). This ensures that core logic, such as configuration normalization, translation core (`src/core/translation/public.ts`), and provider implementations, is thoroughly tested [vitest.coverage.config.ts:105-140]().

For details on suite organization, specific test categories, and coverage configuration, see [Unit, Architecture and Coverage Tests](#8.1).

**Sources:** [tests/test-matrix.json:4-290](), [vitest.coverage.config.ts:1-10](), [docs/testing.md:3-5]()

---

## Browser Automation and Regression Scripts

Located in the `scripts/` directory, these Node.js scripts leverage Playwright to automate browser instances for end-to-end regression testing. They simulate real user interactions and verify the behavior of the extension in actual browser environments, including Chrome, Firefox, and the Userscript variant [docs/testing.md:52-94]().

These scripts cover critical scenarios such as full-page translation regression, site translation matrix testing, UI audits for the settings center and popup startup, and focus-safe persistent context management [docs/testing.md:52-152](). They are crucial for verifying the visual stability, performance, and functional correctness of the extension across different browsers and configurations.

For details on Playwright configuration, specific regression tests, and how these scripts ensure browser compatibility, see [Browser Automation and Regression Scripts](#8.2).

**Sources:** [docs/testing.md:52-152](), [tests/test-matrix.json:4-32]()

---

## Documentation Site, Reports and Marketing Assets

The `docs/` directory houses the VitePress-powered documentation site, which serves as a central repository for project information, guides, and technical specifications. Beyond static documentation, this system also generates various reports and artifacts that are crucial for development and quality assurance.

These artifacts include harness reading screenshots, selection translation core reports, and other outputs that provide visual and data-driven insights into the extension's behavior. The `public/` directory contains static assets, and the documentation also includes third-party notices, ensuring transparency and compliance.

For details on the VitePress configuration, the inventory of guide pages, and the types of reports generated, see [Documentation Site, Reports and Marketing Assets](#8.3).

**Sources:** [docs/testing.md:1-16]()

---

## Developer Tooling Summary

The following table summarizes key commands for testing and development:

| Command | Purpose | Primary Files |
| :--- | :--- | :--- |
| `pnpm test:audit` | Audits test matrix, duplicates, disabled items | [docs/testing.md:8]() |
| `pnpm test:architecture` | Verifies layering, dependency direction, verification ownership | [docs/testing.md:9]() |
| `pnpm test:unit` | Tests pure functions, state machines, parsers, caches, handlers | [docs/testing.md:10]() |
| `pnpm test:functional` | Verifies multi-module collaboration, mocks external boundaries | [docs/testing.md:11]() |
| `pnpm test:regression` | Tests historical defects with minimal reproduction | [docs/testing.md:12]() |
| `pnpm test:coverage` | Enforces 100% coverage for migrated executable business modules | [docs/testing.md:13]() |
| `pnpm test:document` | Tests document format, export, cancellation, boundaries, and historical regression | [docs/testing.md:14]() |
| `pnpm verify:extension-manifests` | Verifies fresh Chrome/Firefox manifest permissions, Offscreen, runtime markers | [docs/testing.md:15]() |
| `node scripts/verify-userscript-build.mjs` | Verifies userscript metadata and product boundaries | [docs/testing.md:16]() |

**Sources:** [docs/testing.md:7-16]()

---

# Page: Unit, Architecture and Coverage Tests

# Unit, Architecture and Coverage Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [src/core/i18n/messages/en-US.ts](src/core/i18n/messages/en-US.ts)
- [src/core/i18n/messages/es-ES.ts](src/core/i18n/messages/es-ES.ts)
- [src/core/i18n/messages/fr-FR.ts](src/core/i18n/messages/fr-FR.ts)
- [src/core/i18n/messages/ja-JP.ts](src/core/i18n/messages/ja-JP.ts)
- [src/core/i18n/messages/ko-KR.ts](src/core/i18n/messages/ko-KR.ts)
- [src/core/i18n/messages/ru-RU.ts](src/core/i18n/messages/ru-RU.ts)
- [src/core/i18n/messages/zh-CN.ts](src/core/i18n/messages/zh-CN.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/features/image-translation/core.ts](src/features/image-translation/core.ts)
- [tests/contentTrustBoundary.test.ts](tests/contentTrustBoundary.test.ts)
- [tests/test-matrix.json](tests/test-matrix.json)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)
- [vitest.coverage.config.ts](vitest.coverage.config.ts)

</details>



This page documents the testing and verification infrastructure of FluentRead, covering the organization of the `tests/` directory (`tests/test-matrix.json`), architecture boundary tests, configuration and model normalization test suites, translation core and DOM stability tests (`src/core/translation/dom.ts`, `tests/translationCore.test.ts`), provider and i18n tests, and the strict 100% coverage thresholds defined in `vitest.coverage.config.ts`.

---

## 1. Test Suite Organization and Test Matrix

FluentRead categorizes its test suite by testing intent rather than bundling all tests into a monolithic execution command [docs/testing.md:3-4](). Every test file under `tests/**/*.test.ts` must be mapped to a single group within `tests/test-matrix.json` [docs/testing.md:3](). 

The test groups include:
*   **`architecture`**: Enforces layering rules, dependency directions, security boundaries, and artifact contracts.
*   **`unit`**: Validates isolated pure functions, state machines, parsers, caches, and handlers without browser dependencies.
*   **`functional`**: Verifies multi-module collaboration while mocking network, browser APIs, time, or storage boundaries [docs/testing.md:11]().
*   **`regression`**: Minimal reproductions of historical defects [docs/testing.md:12]().

Additionally, `tests/architecture/sourceFileHeaders.test.ts` scans all source, Vue, CSS, and Markdown files under `src/` to verify that their header comments include precise `@file` paths and non-empty semantic sections covering responsibility, content, and boundaries [docs/testing.md:26]().

```mermaid
graph TD
    TestMatrix["tests/test-matrix.json"] --> ArchGroup["Architecture Group"]
    TestMatrix --> UnitGroup["Unit Group"]
    TestMatrix --> FuncGroup["Functional Group"]
    
    ArchGroup --> ModuleBoundaries["tests/architecture/moduleBoundaries.test.ts"]
    ArchGroup --> SourceHeaders["tests/architecture/sourceFileHeaders.test.ts"]
    
    UnitGroup --> ModelTest["tests/model.test.ts"]
    UnitGroup --> TranslationCoreTest["tests/translationCore.test.ts"]
    
    FuncGroup --> ContentRuntime["tests/contentRuntimeLifecycle.test.ts"]
```
Sources: [docs/testing.md:1-26](), [tests/test-matrix.json:1-32]()

---

## 2. Configuration and Model Normalization Tests

Configuration domain tests ensure that user settings are robustly initialized, migrated, and normalized across version updates.

*   **Model Migration**: Validates that deprecated or retired model IDs are cleanly migrated to current standards [tests/model.test.ts:82-83]().
*   **Normalization Pipeline (`normalizeConfig`)**: Ensures partial or malformed configuration objects receive safe defaults, enforcing non-negative integer limits for translation counters and stripping legacy fields [tests/model.test.ts:27-51]().
*   **Feature Flags**: Coerces boolean flags like `enableAIContext` and `enableAIMultiSegment` safely [tests/model.test.ts:53-70]().

**Natural Language to Code Entity Space: Configuration Testing**

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration UI"]
        StorageState["Stored JSON State"]
        Migration["Model Migration Map"]
        Normalization["Config Normalization"]
    end

    subgraph "Code Entity Space"
        ConfigClass["ConfigModel (src/core/config/model.ts)"]
        NormalizeConfig["normalizeConfig (src/core/config/model.ts)"]
        ConfigStore["configStore (src/services/config/store.ts)"]
        ModelTest["tests/model.test.ts"]
        ConfigDomainTest["tests/configDomainBoundaries.test.ts"]
    end

    UserConfig -- "Updates" --> ConfigStore
    ConfigStore -- "Persists" --> StorageState
    StorageState -- "Loads & Passes to" --> NormalizeConfig
    NormalizeConfig -- "Applies" --> Migration
    NormalizeConfig -- "Applies" --> Normalization
    NormalizeConfig -- "Returns Valid" --> ConfigClass
    ModelTest -- "Verifies" --> NormalizeConfig
    ConfigDomainTest -- "Verifies" --> ConfigClass
```
Sources: [tests/model.test.ts:1-70](), [tests/configDomainBoundaries.test.ts:1-5]()

---

## 3. Translation Core, State and DOM Stability Tests

The translation core package (`src/core/translation/`) and state management are rigorously tested against edge cases such as form-input property shadowing, icon-font ligatures, and DOM mutation resilience.

*   **DOM Guards (`src/core/translation/dom.ts`)**: 
    *   `getElementTagName`: Mitigates form controls with named inputs (e.g., `<input name="tagName">`) shadowing native properties by inspecting prototype getters [src/core/translation/dom.ts:10-20]().
    *   `isExtensionElement`: Filters out extension UI containers to prevent translating injected widgets [src/core/translation/dom.ts:71-73]().
    *   `isHardPruneTag` & `isProtectedTextElement`: Excludes tags like `script`, `style`, `pre`, `code`, and `math` from translation consideration [src/core/translation/dom.ts:35-44]().
    *   `isDocumentSurfaceNoTranslateShell` & `isTopLevelApplicationShell`: Allows explicit translation requests to pass through root-level application frameworks carrying `translate="no"`, while preserving strict local protection for nested containers [src/core/translation/dom.ts:114-137]().

**Natural Language to Code Entity Space: DOM Candidate Discovery**

```mermaid
graph TD
    subgraph "Natural Language Space"
        WebPage["Web Page DOM Tree"]
        SecurityFilters["Security & Prune Filters"]
        ProtectedBlocks["Protected Code/Script Blocks"]
    end

    subgraph "Code Entity Space"
        DomModule["src/core/translation/dom.ts"]
        GetTagName["getElementTagName()"]
        IsExtension["isExtensionElement()"]
        IsHardPrune["isHardPruneTag()"]
        TranslationCoreTest["tests/translationCore.test.ts"]
    end

    WebPage -- "Traverses" --> DomModule
    DomModule -- "Checks Name" --> GetTagName
    DomModule -- "Filters Widget" --> IsExtension
    DomModule -- "Prunes Tags" --> IsHardPrune
    GetTagName -- "Verified by" --> TranslationCoreTest
    IsExtension -- "Verified by" --> TranslationCoreTest
```
Sources: [src/core/translation/dom.ts:10-137](), [tests/translationCore.test.ts:72-84]()

---

## 4. Provider and Integration Tests

Provider test suites (`tests/auth.test.ts`, `tests/aiSdkEndpoints.test.ts`, `tests/customOpenAI.test.ts`) validate request generation, credential binding, error taxonomies, and connection testing across machine translation and LLM families [tests/test-matrix.json:37-41]().

*   **Template Generation**: Verifies correct formatting of request prompts and payload merging via `mergeCustomBody` [tests/test-matrix.json:130]().
*   **Connection Testing**: Ensures provider health checks report success or failure correctly, feeding status updates to UI components like `ServiceConfiguration.vue` [docs/testing.md:11]().

Sources: [tests/test-matrix.json:37-41](), [docs/testing.md:11]()

---

## 5. Internationalization and Boundary Tests

*   **i18n Message Catalogs**: Validates message key resolution across supported locales (`en-US`, `zh-CN`, `ja-JP`, `ko-KR`, `fr-FR`, `ru-RU`, `es-ES`) [src/core/i18n/messages/en-US.ts:1-15]().
*   **Architecture Boundary Tests**: 
    *   `tests/architecture/moduleBoundaries.test.ts` enforces that lower-level core modules do not depend on high-level app composition roots or feature slices.
    *   `tests/architecture/verificationOwnership.test.ts` ensures every source file maps to a validation pipeline [docs/testing.md:32-33]().

Sources: [src/core/i18n/messages/en-US.ts:1-15](), [tests/test-matrix.json:4-8]()

---

## 6. Strict Coverage Enforcement (`vitest.coverage.config.ts`)

Project coverage is enforced via two complementary mechanisms:
1.  **V8 Code Coverage Thresholds (`vitest.coverage.config.ts`)**: Migrated executable business modules listed in `vitest.coverage.config.ts` must achieve **100%** across statements, branches, functions, and lines [vitest.coverage.config.ts:1-10]().
2.  **Verification Ownership Audits (`verificationOwnership.test.ts`)**: Non-executable or glue files (such as Vue SFCs, WXT entrypoints, and CSS tokens) are audited to guarantee they have designated build, contract, or browser regression coverage [docs/testing.md:30-33]().

Sources: [vitest.coverage.config.ts:1-15](), [docs/testing.md:30-33]()

---

# Page: Browser Automation and Regression Scripts

# Browser Automation and Regression Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/run-all-nodes-translation-test.cjs](scripts/run-all-nodes-translation-test.cjs)
- [scripts/run-site-translation-matrix.cjs](scripts/run-site-translation-matrix.cjs)
- [scripts/run-site-translation-test.cjs](scripts/run-site-translation-test.cjs)
- [scripts/testing/run-full-regression.mjs](scripts/testing/run-full-regression.mjs)
- [scripts/testing/run-settings-center-ui-test.cjs](scripts/testing/run-settings-center-ui-test.cjs)
- [scripts/testing/run-translation-mutation-test.cjs](scripts/testing/run-translation-mutation-test.cjs)
- [src/core/config/diff.ts](src/core/config/diff.ts)
- [src/core/translation/README.md](src/core/translation/README.md)
- [src/features/settings/model/navigation.ts](src/features/settings/model/navigation.ts)
- [src/features/settings/ui/SettingsSections.vue](src/features/settings/ui/SettingsSections.vue)
- [tests/browser-translation-cases.json](tests/browser-translation-cases.json)
- [tests/configDiff.test.ts](tests/configDiff.test.ts)
- [tests/fixtures/all-nodes-translation-fixture.html](tests/fixtures/all-nodes-translation-fixture.html)
- [tests/fixtures/translation-pages/mutation-focus-links.html](tests/fixtures/translation-pages/mutation-focus-links.html)
- [tests/fullRegressionRunner.test.ts](tests/fullRegressionRunner.test.ts)
- [tests/optionsNavigation.test.ts](tests/optionsNavigation.test.ts)
- [tests/settingsUiArchitecture.test.ts](tests/settingsUiArchitecture.test.ts)
- [tests/siteTranslationHarness.test.ts](tests/siteTranslationHarness.test.ts)

</details>



This page details the Node.js automation infrastructure used for integration testing, performance benchmarking, cross-browser persistence verification, and UI auditing. These scripts leverage Playwright to simulate real user interactions, keyboard shortcuts, and network conditions within the extension environment.

## 1. Full-Page Translation Regression Test

The script `scripts/run-full-page-translation-test.cjs` is a dedicated integration test for the full-page translation engine. It uses a temporary browser profile to avoid interfering with user data and simulates the `Alt+T` shortcut to trigger translation [scripts/run-full-page-translation-test.cjs:47]().

### Implementation Details
- **Environment Isolation**: The script mandates a dedicated profile directory in the system temporary folder to prevent accidental modification of the user's daily browser settings [scripts/run-full-page-translation-test.cjs:20-35]().
- **Shortcut Simulation**: Instead of injecting JavaScript events, it uses the Playwright Keyboard API to send actual `Alt` and `T` key sequences, testing the extension's shortcut listeners [scripts/run-full-page-translation-test.cjs:47]().
- **Fixture Verification**: It targets `tests/fixtures/unified-translation-fixture.html` to verify handling of:
    - Shadow DOM translation [scripts/run-full-page-translation-test.cjs:4-6]().
    - Dynamic node insertion (MutationObserver).
    - Protected elements (e.g., buttons, code blocks) [scripts/run-full-page-translation-test.cjs:4-6]().
- **Network Mocking**: It starts a local fixture server to intercept translation API requests, ensuring deterministic results without hitting real external endpoints [scripts/run-full-page-translation-test.cjs:107-147]().

### Data Flow: Translation Trigger to Verification
```mermaid
graph TD
    subgraph "Node.js Process"
        A["run-full-page-translation-test.cjs"] -->|launchPersistentContext| B["Playwright Browser"]
        A -->|start| S["Fixture Server :90"]
    end
    
    subgraph "Browser Context"
        B -->|keyboard.press('Alt+T')| C["Content Script"]
        C -->|sendMessage| D["Background Service Worker"]
        D -->|fetch| S
        S -->|Mocked Translation JSON| D
        D -->|onMessage| C
        C -->|DOM Manipulation| F["DOM Fixture"]
    end
    
    subgraph "Assertion Phase"
        A -->|evaluate| G["readShortcutDiagnostics"]
        G -->|querySelectors| F
        F -->|Bilingual Nodes| A
    end
```
**Diagram Sources:** [scripts/run-full-page-translation-test.cjs:4-6](), [scripts/run-full-page-translation-test.cjs:20-35](), [scripts/run-full-page-translation-test.cjs:47](), [scripts/run-full-page-translation-test.cjs:107-147]()

**Sources:** [scripts/run-full-page-translation-test.cjs:4-147]()

---

## 2. YouTube Video Subtitle Fixture Test

The script `scripts/run-video-subtitle-fixture-test.cjs` validates the YouTube subtitle interception and rendering logic defined in the video subtitle features.

### Implementation
- **Mock YouTube Environment**: It creates a local HTML fixture `OFFLINE_YOUTUBE_FIXTURE_HTML` containing a `#movie_player` div and `ytInitialPlayerResponse` to simulate the YouTube player environment [scripts/run-video-subtitle-fixture-test.cjs:123-125]().
- **Config Persistence**: The script uses `persistExtensionConfig` to inject specific service configurations into the extension's background storage via `chrome.runtime.sendMessage` [scripts/run-video-subtitle-fixture-test.cjs:93-121]().
- **Incremental Display Test**: It verifies that the system correctly reveals translations as the native subtitle DOM grows (incremental cues) [tests/videoSubtitle.test.ts:94-103]().

### Subtitle Data Pipeline (Natural Language to Code Entity)
```mermaid
graph LR
    subgraph "Natural Language Space"
        NL1[""Video Subtitle Translation""]
        NL2[""TimedText Interception""]
    end

    subgraph "Code Entity Space"
        A["src/features/video-subtitle/runtime.ts"]
        B["src/features/video-subtitle/youtubeTimedTextMessage.ts"]
        C["translateVideoSubtitleCues"]
        D["scripts/run-video-subtitle-fixture-test.cjs"]
    end

    NL1 --> A
    NL2 --> B
    D -->|calls| A
    A -->|calls| B
    B -->|validate| F["TimedText Message"]
    A -->|calls| C
    C -->|Network Request| E["Playwright Route Mock"]
    E -->|Mocked JSON| C
    C -->|translatedText| A
    A -->|revealVideoSubtitleTranslation| G["DOM Subtitle Overlay"]
```
**Diagram Sources:** [scripts/run-video-subtitle-fixture-test.cjs:93-125](), [tests/videoSubtitle.test.ts:26-32]()

**Sources:** [scripts/run-video-subtitle-fixture-test.cjs:93-125](), [tests/videoSubtitle.test.ts:26-140]()

---

## 3. Firefox Config Persistence RDP Test

Firefox requires specialized handling for configuration persistence. The script `scripts/run-firefox-config-persistence.mjs` uses the Firefox Remote Debugging Protocol (RDP) to verify that configuration changes survive browser cycles.

### Key Functions
- `connect(port)`: Establishes a connection to the Firefox RDP server [scripts/run-firefox-config-persistence.mjs:7-7]().
- `evaluateAsyncJson(client, frame, source)`: Executes asynchronous JavaScript within the browser context and returns the result as JSON, handling the `chrome.runtime.sendMessage` async bridge [scripts/run-firefox-config-persistence.mjs:78-99]().
- `credentialStorageSnapshotSource(sentinel)`: A complex JS payload injected into the browser to inspect `IndexedDB`, `storage.local`, and `storage.session` simultaneously to verify encryption and migration status [scripts/run-firefox-config-persistence.mjs:124-158]().

### Persistence Logic
The script asserts that sensitive credentials are stored in `IndexedDB` as encrypted blobs using AES-GCM, while the decryption material is isolated in `storage.session` unless the user explicitly enables persistence [scripts/run-firefox-config-persistence.mjs:159-170]().

**Sources:** [scripts/run-firefox-config-persistence.mjs:7-170]()

---

## 4. Settings Center UI Test

The script `scripts/testing/run-settings-center-ui-test.cjs` performs structural and functional validation of the Options page and navigation subsystems (`src/features/settings/model/navigation.ts`, `src/features/settings/ui/SettingsSections.vue`).

### Implementation Details
- **Navigation Matrix**: It verifies all 17 settings sections (General, Interface, Services, Translation, Harness, Image, Area, Video, Sites, Writing, Translation Center, Vocabulary, Glossary, Model Usage, Advanced, Data, About) are reachable and display correct titles [scripts/testing/run-settings-center-ui-test.cjs:67-85](), [src/features/settings/model/navigation.ts:26-148]().
- **Encryption Verification**: It opens the `FluentReadConfiguration` IndexedDB directly via Playwright to ensure that records like `local:config` and `session:credentials` are properly structured and encrypted [scripts/testing/run-settings-center-ui-test.cjs:108-114](), [scripts/testing/run-settings-center-ui-test.cjs:157-170]().
- **Export/Import Integrity**: It simulates configuration export and diff previewing (`src/core/config/diff.ts`) to assert that exported JSON contains required fields while excluding runtime-only state [scripts/testing/run-settings-center-ui-test.cjs:108-131](), [src/core/config/diff.ts:69-75]().

### UI Architecture and Navigation Space Bridge
```mermaid
graph TD
    subgraph "User Interface Space"
        U1[""Settings Navigation Sidebar""]
        U2[""Settings Group Panes""]
    end

    subgraph "Code Entity Space"
        C1["src/features/settings/model/navigation.ts"]
        C2["src/features/settings/ui/SettingsSections.vue"]
        C3["tests/optionsNavigation.test.ts"]
        C4["tests/settingsUiArchitecture.test.ts"]
    end

    U1 --> C1
    U2 --> C2
    C3 -->|validates| C1
    C4 -->|validates| C2
```
**Diagram Sources:** [src/features/settings/model/navigation.ts:26-148](), [src/features/settings/ui/SettingsSections.vue:7-120](), [tests/optionsNavigation.test.ts:13-68](), [tests/settingsUiArchitecture.test.ts:92-140]()

**Sources:** [scripts/testing/run-settings-center-ui-test.cjs:67-170](), [src/features/settings/model/navigation.ts:1-148](), [src/features/settings/ui/SettingsSections.vue:1-120](), [src/core/config/diff.ts:1-75](), [tests/optionsNavigation.test.ts:1-171](), [tests/settingsUiArchitecture.test.ts:1-972]()

---

## 5. Selection and Hover Trigger Matrix

The `scripts/run-selection-trigger-test.cjs` script validates the `SelectionTranslator` component across various trigger modes.

### Trigger Matrix
| Mode | Action | Expected Behavior |
| :--- | :--- | :--- |
| **Direct** | Select text | Card appears immediately at selection boundary [scripts/run-selection-trigger-test.cjs:12-13](). |
| **Icon** | Select text | Floating icon appears; clicking it opens the card. |
| **Hotkey** | Select text + `Ctrl` | Card appears only when hotkey is held. |

The script simulates mouse movements and selection events using `page.mouse.move`, `down`, and `up` to ensure the geometric anchoring logic correctly positions the UI relative to the text [scripts/run-selection-trigger-test.cjs:12-13]().

**Sources:** [scripts/run-selection-trigger-test.cjs:1-25]()

---

## 6. Browser Automation and Regression Scripts Overview

The `scripts/testing/run-full-regression.mjs` script orchestrates a comprehensive regression test suite (`tests/fullRegressionRunner.test.ts`). It integrates various browser automation scripts to ensure the stability and correctness of the FluentRead extension across different functionalities and browser environments.

### Full Regression Runner Workflow
```mermaid
graph TD
    A["run-full-regression.mjs"] --> B{Parse CLI Arguments}
    B --> C{Determine Test Scope}
    C -- "If --browser" --> D["Launch Playwright Browser Context"]
    D --> E["run-settings-center-ui-test.cjs"]
    D --> F["run-popup-startup-ui-test.cjs"]
    D --> G["run-loading-motion-ui-test.cjs"]
    D --> H["run-full-page-translation-test.cjs"]
    D --> I["run-site-translation-test.cjs"]
    D --> J["run-privacy-boundary-test.cjs"]
    D --> K["run-userscript-smoke-test.cjs"]
    D --> L["run-video-subtitle-test.cjs"]
    D --> M["run-video-performance-test.cjs"]
    C -- "Always" --> N["pnpm test:audit"]
    C -- "Always" --> O["pnpm test:architecture"]
    C -- "Always" --> P["pnpm test:unit"]
    C -- "Always" --> Q["pnpm test:functional"]
    C -- "Always" --> R["pnpm test:regression"]
    C -- "Always" --> S["pnpm test:coverage"]
    C -- "Always" --> T["pnpm test:document"]
    C -- "Always" --> U["pnpm verify:extension-manifests"]
    C -- "Always" --> V["node scripts/verify-userscript-build.mjs"]
    X["Generate Comprehensive Report"] <-- E & F & G & H & I & J & K & L & M & N & O & P & Q & R & S & T & U & V
```
**Diagram Sources:** [scripts/testing/run-full-regression.mjs](), [tests/fullRegressionRunner.test.ts:44-81]()

**Sources:** [scripts/testing/run-full-regression.mjs](), [tests/fullRegressionRunner.test.ts:1-205]()

### Focus-Safe Persistent Context
Many browser automation scripts utilize a "focus-safe persistent context" provided by `scripts/focus-safe-browser.cjs` [tests/fullRegressionRunner.test.ts:10](). This helper ensures that the automated browser window remains visible on a secondary screen without stealing focus from the primary display, allowing developers to continue working while tests run in the background [scripts/testing/run-settings-center-ui-test.cjs:25]().

The `launchFocusSafePersistentContext` function manages the browser process ID and uses OS-specific commands (such as AppleScript on macOS) to verify that the test browser remains in the background [scripts/testing/run-settings-center-ui-test.cjs:11-15](), [scripts/testing/run-settings-center-ui-test.cjs:142-152]().

**Sources:** [scripts/testing/run-settings-center-ui-test.cjs:11-155](), [tests/fullRegressionRunner.test.ts:1-205]()

### UI Audits

#### Popup Startup UI Audit
Audits startup performance and visual stability of the extension popup, recording visible frames to detect UI flashes or incorrect initial rendering when configuration loading is delayed.

#### Loading Motion UI Audit
Verifies loading animations (`src/core/config/translationLoadingStyle.ts`), checking correct motion, termination, and graceful fallback when system-wide reduced motion settings are enabled, ensuring cross-document style isolation.

**Sources:** [scripts/testing/run-settings-center-ui-test.cjs:95-111](), [src/core/config/diff.ts:16-16]()

### Site Translation Matrix
The `scripts/run-site-translation-test.cjs` script, informed by `tests/browser-translation-cases.json` and `tests/siteTranslationHarness.test.ts`, performs regression tests on specific websites. This matrix defines:
- `url`: The target URL for the test.
- `hoverSelector`: CSS selector for elements to hover over.
- `requiredSelectors`: Elements that must be translated.
- `coverageRules`: Rules to ensure specific content types (headings, paragraphs, lists) are covered.
- `forbiddenSelectors`: Elements that must *not* be translated.
- `modes`: Specifies whether to test hover or full-page translation.
- `tier`: Categorizes the importance of the test case (e.g., "required").

This script catches regressions related to site-specific translation adapters (defined in `src/core/translation/README.md`) and ensures that the translation engine correctly identifies content while respecting exclusion rules [tests/browser-translation-cases.json:1-171](), [src/core/translation/README.md:1-88]().

**Sources:** [scripts/run-site-translation-test.cjs:1-179](), [tests/browser-translation-cases.json:1-171](), [tests/siteTranslationHarness.test.ts:1-1894](), [src/core/translation/README.md:1-88]()

### Userscript Smoke Test
Performs a basic smoke test for the userscript build variant (`userscript/`), verifying that core functionality operates correctly without relying on browser extension APIs [tests/fullRegressionRunner.test.ts:126-127]().

**Sources:** [tests/fullRegressionRunner.test.ts:126-127]()

---

## 7. Build and Environment Scripts

The build and packaging pipeline is governed by WXT and Vite configurations, accompanied by test suites (`tests/fullRegressionRunner.test.ts`) that verify bundle size analysis, manifest correctness, and cross-browser output structure.

**Sources:** [tests/fullRegressionRunner.test.ts:1-205]()

---

# Page: Documentation Site, Reports and Marketing Assets

# Documentation Site, Reports and Marketing Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/.vitepress/theme/ProductHome.vue](docs/.vitepress/theme/ProductHome.vue)
- [docs/.vitepress/theme/ProductHomeEn.vue](docs/.vitepress/theme/ProductHomeEn.vue)
- [docs/.vitepress/theme/SupportOptions.vue](docs/.vitepress/theme/SupportOptions.vue)
- [docs/.vitepress/theme/custom.css](docs/.vitepress/theme/custom.css)
- [docs/en/config/index.md](docs/en/config/index.md)
- [docs/en/config/site-adaptation.md](docs/en/config/site-adaptation.md)
- [docs/en/guide/index.md](docs/en/guide/index.md)
- [docs/en/guide/support.md](docs/en/guide/support.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/guide/custom-hotkey.md](docs/guide/custom-hotkey.md)
- [docs/guide/faq.md](docs/guide/faq.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/guide/support.md](docs/guide/support.md)
- [docs/index.md](docs/index.md)
- [docs/maintainers/product-site-validation-20260906.md](docs/maintainers/product-site-validation-20260906.md)
- [docs/public/product-icon.png](docs/public/product-icon.png)
- [docs/reports/upstream-integration-20260905.md](docs/reports/upstream-integration-20260905.md)
- [docs/reports/upstream-integration-20260905/github-technical-labels.png](docs/reports/upstream-integration-20260905/github-technical-labels.png)
- [docs/reports/upstream-integration-20260905/verification-summary.json](docs/reports/upstream-integration-20260905/verification-summary.json)
- [marketing/asset-manifest.json](marketing/asset-manifest.json)
- [marketing/chrome-web-store/en/description.txt](marketing/chrome-web-store/en/description.txt)
- [marketing/chrome-web-store/en/listing.json](marketing/chrome-web-store/en/listing.json)
- [marketing/chrome-web-store/en/short-description.txt](marketing/chrome-web-store/en/short-description.txt)
- [marketing/chrome-web-store/zh-CN/description.txt](marketing/chrome-web-store/zh-CN/description.txt)
- [marketing/chrome-web-store/zh-CN/listing.json](marketing/chrome-web-store/zh-CN/listing.json)
- [marketing/chrome-web-store/zh-CN/short-description.txt](marketing/chrome-web-store/zh-CN/short-description.txt)
- [marketing/copy/zh-CN.md](marketing/copy/zh-CN.md)
- [misc/README_ZH.md](misc/README_ZH.md)

</details>



This page details the configuration of the FluentRead documentation site built with VitePress, inventories the bilingual guide and configuration pages, covers the artifacts generated for test reports, examines marketing and store listings, and highlights static assets and third-party notices in `public/`.

## VitePress Site Configuration and Theme Components

The FluentRead documentation site is structured as a VitePress project located in the `docs/` directory [docs/.vitepress/config.ts:1-177](). It supports bilingual locales (`zh-CN` and `en`) with custom theme styling and Vue components for landing pages and support options.

The core site configuration is established via `defineConfig` in `docs/.vitepress/config.ts` [docs/.vitepress/config.ts:1-177]() which sets metadata, locales, search options, and excludes development architecture notes and reports from production output:
- `title` and `description`: Defined per locale, with `zh-CN` as root and `en` under the `en` locale prefix [docs/.vitepress/config.ts:133-148]().
- `srcExclude`: Excludes internal design documents like `architecture.md`, `testing.md`, and the `reports/`, `maintainers/`, `contributing/` folders [docs/.vitepress/config.ts:120-127]().
- `head`: Injects `localeBootstrap`, theme-color meta tags (`#bc2854`), and favicons [docs/.vitepress/config.ts:128-132]().
- `themeConfig`: Configures navigation bars (`theme.nav`), sidebars (`theme.sidebar`), local search providers, and social links pointing to the GitHub repository [docs/.vitepress/config.ts:67-176]().

Theme styling is managed through CSS custom properties in `docs/.vitepress/theme/custom.css` [docs/.vitepress/theme/custom.css:1-21](), defining brand colors (`--vp-c-brand-1: #bc2854`) and dark mode overrides [docs/.vitepress/theme/custom.css:12-21](). Vue components like `ProductHome.vue` [docs/.vitepress/theme/ProductHome.vue:1-73](), `ProductHomeEn.vue` [docs/.vitepress/theme/ProductHomeEn.vue:1-72](), and `SupportOptions.vue` [docs/.vitepress/theme/SupportOptions.vue:1-64]() power the landing pages and support section.

```mermaid
graph TD
    subgraph "Configuration Space"
      A["docs/.vitepress/config.ts"] --> B["defineConfig"]
      B --> C["locales (root: zh-CN, en)"]
      B --> D["srcExclude (reports/, architecture.md)"]
      B --> E["themeConfig (nav, sidebar, search)"]
    end
    subgraph "Theme & Component Space"
      E --> F["docs/.vitepress/theme/custom.css"]
      E --> G["ProductHome.vue"]
      E --> H["ProductHomeEn.vue"]
      E --> I["SupportOptions.vue"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- `docs/.vitepress/config.ts`
- `docs/.vitepress/theme/custom.css`
- `docs/.vitepress/theme/ProductHome.vue`
- `docs/.vitepress/theme/ProductHomeEn.vue`
- `docs/.vitepress/theme/SupportOptions.vue`

## Bilingual Guide and Configuration Page Inventory

The documentation site maintains an organized set of markdown files for user guides and configuration manuals, mirrored across Chinese and English directory structures.

### Guide and Configuration Index
- **Getting Started & Installation**: `docs/guide/getting-started.md` covers browser extension installation from Chrome Web Store, Edge Add-ons, and Firefox Add-ons, along with first-run verification steps [docs/guide/getting-started.md:1-53]().
- **User Guide Index**: `docs/guide/index.md` and `docs/en/guide/index.md` provide high-level entry points to features, settings, and help resources [docs/guide/index.md:1-24]().
- **Frequently Asked Questions**: `docs/guide/faq.md` addresses troubleshooting steps for missing translations, partial rendering, API key misconfigurations, and local model issues [docs/guide/faq.md:1-52]().
- **Support Page**: `docs/en/guide/support.md` and `docs/.vitepress/theme/SupportOptions.vue` define community contribution channels and financial support via WeChat and Ko-fi [docs/en/guide/support.md:1-16](), [docs/.vitepress/theme/SupportOptions.vue:1-64]().

```mermaid
graph TD
    subgraph "Documentation Inventory"
      A["docs/index.md"] --> B["docs/guide/index.md"]
      B --> C["docs/guide/getting-started.md"]
      B --> D["docs/guide/faq.md"]
      B --> E["docs/en/guide/support.md"]
      F["docs/en/index.md"] --> G["docs/en/guide/index.md"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- `docs/guide/getting-started.md`
- `docs/guide/faq.md`
- `docs/guide/index.md`
- `docs/en/guide/support.md`
- `docs/.vitepress/theme/SupportOptions.vue`

## Reports Artifacts and Maintainer Notes

The `docs/reports/` directory holds diagnostic summaries, integration reports, and visual verification assets generated by test runners and maintainer tooling. Because these reports contain internal performance measurements and test snapshots, they are excluded from the VitePress site build via `srcExclude` [docs/.vitepress/config.ts:120-127]().

Key artifact sets include:
- **Harness Reading Reports**: Found under `docs/reports/harness-reading-20260905/`, containing browser integration test reports (`integration-browser-report.json`, `streaming-browser-report.json`) and visual snapshots (`integration-reading-panel.png`, `integration-settings-dark.png`) [docs/reports/harness-reading-20260905/integration-browser-report.json:1-237]().
- **Upstream Integration Maps**: Files such as `docs/reports/upstream-integration-20260905.md` record dependency mappings and integration boundaries for third-party libraries like the DeepSeek Harness session core [README.md:31-36]().

```mermaid
graph TD
    subgraph "Test & Report Generation"
      A["Automation Scripts / Test Runner"] --> B["docs/reports/harness-reading-YYYYMMDD/"]
      B --> C["integration-browser-report.json"]
      B --> D["integration-reading-panel.png"]
      B --> E["streaming-browser-report.json"]
      A --> F["docs/reports/upstream-integration-YYYYMMDD.md"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- `docs/.vitepress/config.ts`
- `docs/reports/harness-reading-20260905/integration-browser-report.json`
- `README.md`

## Marketing Assets, Store Listings and Public Notices

Public-facing marketing metadata, store listings, and legal attribution notices reside outside the documentation directory in dedicated root folders.

- **Store Listings**: The `marketing/` directory maintains localized store metadata, short descriptions, and promotional JSON files for the Chrome Web Store and Edge Add-ons (e.g., `marketing/chrome-web-store/en/listing.json`, `marketing/chrome-web-store/zh-CN/listing.json`) [README.md:60-65]().
- **Asset Manifests**: `marketing/asset-manifest.json` tracks promotional graphics, icon resolutions, and banner imagery.
- **Third-Party Notices**: Legal attributions and open-source license texts are located under `public/third-party-notices/` (such as `ai-sdk-adapters-Apache-2.0.txt` and `deepseek-harness-MIT.txt`), ensuring compliance with upstream licenses [README.md:78-81]().

```mermaid
graph TD
    subgraph "Marketing & Compliance Space"
      A["marketing/"] --> B["chrome-web-store/en/listing.json"]
      A --> C["chrome-web-store/zh-CN/listing.json"]
      A --> D["asset-manifest.json"]
      E["public/third-party-notices/"] --> F["ai-sdk-adapters-Apache-2.0.txt"]
      E --> G["deepseek-harness-MIT.txt"]
    end
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
```
Sources:
- `README.md`
- `marketing/asset-manifest.json`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/en/guide/image-translation.md](docs/en/guide/image-translation.md)
- [docs/guide/getting-started.md](docs/guide/getting-started.md)
- [docs/guide/image-translation.md](docs/guide/image-translation.md)
- [docs/guide/index.md](docs/guide/index.md)
- [docs/index.md](docs/index.md)
- [docs/testing.md](docs/testing.md)
- [misc/README_ZH.md](misc/README_ZH.md)
- [scripts/run-kofi-tooltip-test.cjs](scripts/run-kofi-tooltip-test.cjs)
- [src/core/config/model.ts](src/core/config/model.ts)
- [src/core/config/scheduling.ts](src/core/config/scheduling.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [src/features/image-translation/content/controls.ts](src/features/image-translation/content/controls.ts)
- [tests/configDomainBoundaries.test.ts](tests/configDomainBoundaries.test.ts)
- [tests/imageTranslationFlow.test.ts](tests/imageTranslationFlow.test.ts)
- [tests/translateQueue.test.ts](tests/translateQueue.test.ts)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)

</details>



This wiki page defines technical terms, domain concepts, abbreviations, and codebase-specific jargon used across the FluentRead codebase to assist onboarding engineers and maintainers.

## Core Concepts

### Translation Candidate
A `TranslationCandidate` represents a logical unit of content discovered in the DOM that is eligible for translation. Unlike raw DOM nodes, a candidate encapsulates metadata required for the translation pipeline, including its "kind" (text, attribute, etc.) and its ownership relationship with a specific DOM element.

* **Implementation**: Defined as a type in the translation core [src/core/translation/engine.ts:44-48]().
* **Discovery**: Candidates are identified during DOM traversal via `TranslationCandidateCore` [src/core/translation/engine.ts:165-189]().

Sources: [src/core/translation/engine.ts:44-189]()

### Full-Page Session (`FullPageSession`)
An object managing the lifecycle of a translation operation applied to an entire document. It coordinates intersection observation for lazy translation of off-screen content and mutation observation to handle dynamic DOM updates.

* **Data Structure**: Tracks active discovery steps, in-flight requests, and slot caches to prevent redundant calls.
* **Lifecycle**: Initialized when a user triggers full-page translation via the popup, floating ball, or shortcut.

Sources: [docs/testing.md:42-50]()

### Floating Ball
A draggable UI component injected into the page that provides quick access to full-page translation toggles and settings.

* **Orchestration**: Managed by the content script app composition root [src/core/translation/dom.ts:23-26]().

Sources: [src/core/translation/dom.ts:23-26]()

### Interface Skin / Motif
A predefined visual theme that alters the appearance of FluentRead's user interface, including the popup and settings pages. Skins can change color palettes, background patterns, and overall aesthetic.

* **Implementation**: Defined in `interfaceAppearance.ts` [src/core/config/model.ts:65-79]().
* **Configuration**: Users can select skins in the interface appearance section of the configuration model.

Sources: [src/core/config/model.ts:65-79]()

### Popup Module / Quick Feature
These terms refer to the configurable cards and sections displayed within the extension's popup interface. "Modules" are broader categories, while "quick features" are individual, actionable items within those modules. Users can reorder and hide these elements.

* **Configuration**: Managed via popup module and quick feature normalizers [src/core/config/model.ts:66-78]().

Sources: [src/core/config/model.ts:66-78]()

### Harness
A system, primarily for the DeepSeek Harness feature, that allows users to select text and invoke AI models for various learning assistance tasks like understanding, sentence breakdown, usage examples, and practice.

* **Configuration**: Managed through harness preferences [src/core/config/model.ts:106-106]().

Sources: [src/core/config/model.ts:106-106]()

### Timedtext Bridge
A mechanism specifically for YouTube video subtitle translation. It refers to the interception of YouTube's native subtitle data (`timedtext`) to provide translations, rather than relying on audio analysis or screen scraping.

Sources: [README.md:13-14]()

### Capitulation Registry
A registry used in full-page translation to manage the lifecycle of bilingual artifacts and handle cases where original DOM elements are removed or replaced, ensuring translated content remains stable.

Sources: [docs/testing.md:42-50]()

### Glossary Library
The structured configuration entity that manages multiple built-in and user-defined term libraries (glossaries) used during translation substitution to enforce specific domain translations.

* **Implementation**: Managed via glossary normalization and libraries configuration [src/core/config/model.ts:58-58]().

Sources: [src/core/config/model.ts:58-58]()

---

## Translation Pipeline Terms

### Translation Slot Cache
A session-scoped cache that maps source text slots to their translation results, preventing re-translating identical prose if host frameworks remount DOM nodes during layout shifts.

* **Configuration**: Governed by translation cache limits [src/core/config/model.ts:50-53]().

Sources: [src/core/config/model.ts:50-53]()

### Sentinel / Slot
In batch translation, "slots" refer to individual segments of text extracted from the DOM. "Sentinels" are markers used to maintain the order of these segments when sending requests to providers that do not natively support array-based batching.

Sources: [src/core/translation/dom.ts:31-32]()

### Free Translation Fallback
A built-in reliability mechanism that chains multiple free machine translation providers (e.g. Microsoft, DeepLX, Google) when the primary free service fails.

* **Implementation**: Configured via free translation order and timeout normalizers [src/core/config/model.ts:32-35]().

Sources: [src/core/config/model.ts:32-35]()

---

## Technical Infrastructure

### WXT (Web Extension Toolbox)
The build framework used to develop FluentRead, handling Manifest V3 packaging, entrypoint orchestration, and cross-browser (Chrome/Firefox) compatibility.

Sources: [README.md:51-58]()

### Offscreen Document
A hidden document context used to perform tasks requiring a full DOM environment or specific APIs unavailable in Service Workers, such as Tesseract.js OCR or audio playback.

Sources: [README.md:81-82]()

### Config Normalization (`normalizeConfig`)
A pipeline that sanitizes user configuration, ensuring data types are correct and migrating legacy settings to new formats.

* **Implementation**: Central configuration validator and normalizer [src/core/config/model.ts:1-161]().

Sources: [src/core/config/model.ts:1-161]()

---

## Data Flow Diagrams

### Translation Request Flow
This diagram maps the natural language intent of translating a page or segment to the specific code entities involved in discovery, queuing, and background dispatch.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User requests webpage translation"]
    end

    subgraph "CodeEntitySpaceContent"
        TransCore["TranslationCandidateCore discover()"]
        Engine["src/core/translation/engine.ts"]
        DomGuard["evaluateHardGuard()"]
    end

    subgraph "CodeEntitySpaceBackground"
        BackgroundEntry["entrypoints/background.ts"]
        TranslationBroker["Translation Broker Service"]
        ProviderAdapter["Provider Adapter src/providers/translation"]
    end

    UserIntent --> TransCore
    TransCore --> Engine
    Engine --> DomGuard
    Engine -- "Runtime Message" --> BackgroundEntry
    BackgroundEntry --> TranslationBroker
    TranslationBroker --> ProviderAdapter
```

Sources: [src/core/translation/engine.ts:165-189](), [src/core/translation/dom.ts:13-17]()

### Configuration & Model Resolution
This diagram shows how user-selected services and settings are normalized into structured configuration objects and model resolution pipelines.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserConfig["User adjusts service or model settings"]
    end

    subgraph "CodeEntitySpaceConfig"
        ConfigModel["src/core/config/model.ts"]
        NormalizeConfig["normalizeConfig()"]
        Catalog["src/core/config/catalog.ts"]
        ResolveModel["resolveConfiguredModel()"]
    end

    subgraph "CodeEntitySpaceProviders"
        ServiceRegistry["services and servicesType"]
    end

    UserConfig --> NormalizeConfig
    NormalizeConfig --> ConfigModel
    ConfigModel --> Catalog
    Catalog --> ResolveModel
    ResolveModel --> ServiceRegistry
```

Sources: [src/core/config/model.ts:10-18](), [tests/configDomainBoundaries.test.ts:86-118]()

---

## Domain Vocabulary

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Bilingual Style** | The visual layout of translated text (e.g., original alongside translation or translation only). | [README.md:21-23]() |
| **Always Translate** | A per-site rule triggering full-page translation automatically upon page load. | [src/core/config/model.ts:86-88]() |
| **Pre-translation Window** | The time before a video subtitle is displayed that the system starts fetching its translation. | [src/core/config/model.ts:108-111]() |
| **Token Plan** | A billing method for Chinese AI providers (MiMo/MiniMax) using pre-purchased tokens. | [src/core/config/model.ts:19-19]() |
| **Vocabulary Book** | A feature to save starred words from selection cards to local IndexedDB for review. | [README.md:23-23]() |

Sources: [README.md:21-23](), [src/core/config/model.ts:19-111]()

---

## Common Abbreviations

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **MT** | Machine Translation | Traditional cloud translation services (Google, Microsoft, DeepL). |
| **TTS** | Text-to-Speech | Used for word pronunciation in selection and reading cards. |
| **OCR** | Optical Character Recognition | Used in image and area translation via Tesseract.js. |
| **CSP** | Content Security Policy | Security rules defined in the extension build manifests. |
| **IPA** | International Phonetic Alphabet | Phonetic transcription metadata in dictionary lookups. |
| **RDP** | Remote Debugging Protocol | Used in automated browser persistence and regression testing. |

Sources: [README.md:23-27](), [docs/testing.md:14-16]()