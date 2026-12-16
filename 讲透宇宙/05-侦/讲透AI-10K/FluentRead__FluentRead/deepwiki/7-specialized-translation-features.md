<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 7 Specialized Translation Features · fetched 2026-11-19 -->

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

