<!-- source: DeepWiki mcp.deepwiki.com · repo immersive-translate/immersive-translate · page 5 Translation Pipeline · fetched 2026-11-19 -->

# Translation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dist/chrome/background.js](dist/chrome/background.js)
- [dist/chrome/content_script.js](dist/chrome/content_script.js)
- [dist/chrome/default_config.json](dist/chrome/default_config.json)
- [dist/chrome/manifest.json](dist/chrome/manifest.json)
- [dist/chrome/options.js](dist/chrome/options.js)
- [dist/chrome/popup.js](dist/chrome/popup.js)
- [dist/firefox/background.js](dist/firefox/background.js)
- [dist/firefox/content_script.js](dist/firefox/content_script.js)
- [dist/firefox/manifest.json](dist/firefox/manifest.json)
- [dist/firefox/options.js](dist/firefox/options.js)
- [dist/firefox/popup.js](dist/firefox/popup.js)
- [dist/userscript/immersive-translate.user.js](dist/userscript/immersive-translate.user.js)

</details>



## Purpose and Scope

This document describes the complete translation workflow in Immersive Translate, from initial content detection through processing and translation to final rendering. The pipeline handles multiple content types (web pages, PDFs, videos, images, e-books, input fields) and routes each to specialized processors that integrate with translation services.

For detailed information about specific content type handlers, see:
- Content type identification: [Content Type Detection](#5.1)
- Individual content processors: [Webpage Translation](#5.2), [PDF Translation](#5.3), [Video Subtitle Translation](#5.4), [Image & Manga Translation](#5.5), [E-book Translation](#5.6), [Input Box Translation](#5.7)
- Translation service configuration: [Translation Service Configuration](#3.2)

## Pipeline Architecture

The translation pipeline operates in four distinct phases: **Detection**, **Extraction**, **Translation**, and **Rendering**. The `content_script.js` orchestrates this flow, coordinating between the page DOM, background script, and specialized injected scripts.

### High-Level Pipeline Flow

```mermaid
graph TB
    PageLoad["Page Load Event"]
    Detection["Content Type Detection"]
    
    subgraph "Content Type Routing"
        WebDetect["isWebPage()"]
        PDFDetect["isPDF()"]
        VideoDetect["hasVideoSubtitles()"]
        ImageDetect["isMangaSite()"]
        EbookDetect["isEPUB()"]
        InputDetect["isInputField()"]
    end
    
    subgraph "Specialized Processors"
        WebProc["Web Page Processor<br/>DOM text extraction"]
        PDFProc["PDF Processor<br/>pdf/index.html iframe"]
        VideoProc["Video Subtitle Processor<br/>video-subtitle/inject.js"]
        ImageProc["Image Processor<br/>image/inject.js + OCR"]
        EbookProc["EPUB Processor<br/>e-book viewer"]
        InputProc["Input Box Processor<br/>Live translation"]
    end
    
    subgraph "Translation Layer"
        ServiceSelector["Translation Service Selector<br/>translationService config"]
        TranslationAPI["Translation API Handler<br/>background.js"]
        Cache["Translation Cache<br/>browser.storage"]
    end
    
    subgraph "Rendering Layer"
        RenderMode["Translation Mode<br/>dual | translation"]
        DOMInjection["DOM Injection<br/>styles/inject.css"]
        UIComponents["UI Components<br/>float ball, tooltips"]
    end
    
    PageLoad --> Detection
    Detection --> WebDetect
    Detection --> PDFDetect
    Detection --> VideoDetect
    Detection --> ImageDetect
    Detection --> EbookDetect
    Detection --> InputDetect
    
    WebDetect --> WebProc
    PDFDetect --> PDFProc
    VideoDetect --> VideoProc
    ImageDetect --> ImageProc
    EbookDetect --> EbookProc
    InputDetect --> InputProc
    
    WebProc --> ServiceSelector
    PDFProc --> ServiceSelector
    VideoProc --> ServiceSelector
    ImageProc --> ServiceSelector
    EbookProc --> ServiceSelector
    InputProc --> ServiceSelector
    
    ServiceSelector --> TranslationAPI
    TranslationAPI --> Cache
    Cache --> RenderMode
    
    RenderMode --> DOMInjection
    RenderMode --> UIComponents
```

**Sources:** [dist/chrome/content_script.js:1-2802720](), [dist/chrome/background.js:1-776199](), [dist/chrome/manifest.json:10-30]()

## Content Detection and Routing

The pipeline begins by analyzing the current page context to determine which specialized processor should handle the content. This detection runs early in the page lifecycle (`document_start` in manifest).

### Detection Decision Tree

```mermaid
graph TD
    Start["content_script.js initialization"]
    
    CheckURL["Check window.location"]
    CheckDOM["Inspect DOM structure"]
    CheckMeta["Read meta tags"]
    
    IsPDF{"PDF Detection<br/>Content-Type: application/pdf<br/>or embed[type='application/pdf']"}
    IsVideo{"Video Detection<br/>video element present<br/>+ subtitle track"}
    IsEbook{"EPUB Detection<br/>specialized viewer URL"}
    IsImage{"Image/Manga Detection<br/>supportedMangaSites match"}
    IsInput{"Input Field Focus<br/>textarea | input[type=text]"}
    IsWeb["Default: Web Page"]
    
    Start --> CheckURL
    CheckURL --> CheckDOM
    CheckDOM --> CheckMeta
    
    CheckMeta --> IsPDF
    IsPDF -->|Yes| PDFHandler["Load pdf/index.html<br/>Create iframe overlay"]
    IsPDF -->|No| IsVideo
    
    IsVideo -->|Yes| VideoHandler["Inject video-subtitle/inject.js<br/>Intercept subtitle tracks"]
    IsVideo -->|No| IsEbook
    
    IsEbook -->|Yes| EbookHandler["Load EPUB viewer<br/>Extract text segments"]
    IsEbook -->|No| IsImage
    
    IsImage -->|Yes| ImageHandler["Inject image/inject.js<br/>Initialize Tesseract OCR"]
    IsImage -->|No| IsInput
    
    IsInput -->|Yes| InputHandler["Monitor input events<br/>Real-time translation"]
    IsInput -->|No| IsWeb
    
    IsWeb --> WebHandler["Standard DOM walker<br/>Text node extraction"]
```

**Sources:** [dist/chrome/content_script.js:35-47](), [dist/chrome/manifest.json:35-47](), [dist/chrome/default_config.json:1]()

### Content Type Configuration

The system uses URL pattern matching and DOM selectors to identify content types. Key configuration patterns:

| Content Type | Detection Method | Config Location |
|--------------|------------------|-----------------|
| PDF | `Content-Type` header, `<embed>` tags | Manifest content_scripts |
| Video Subtitles | `<video>` + `<track>` elements | Site-specific rules in `rules` array |
| Manga/Images | Domain match against `supportedMangaSites` | default_config.json |
| EPUB | URL pattern for e-book viewer | `matches` patterns |
| Web Pages | Default fallback | N/A |

**Sources:** [dist/chrome/default_config.json:1](), [dist/chrome/manifest.json:35-47]()

## Translation Processing Stages

Once content type is determined, the pipeline follows a consistent processing pattern across all content types, with type-specific adaptations.

### Text Extraction and Segmentation

```mermaid
graph LR
    subgraph "Extraction Phase"
        DOMWalk["DOM Tree Walker"]
        TextNodes["Identify Text Nodes"]
        Filter["Filter Rules<br/>excludeSelectors<br/>excludeTags"]
        Segment["Segment into<br/>Paragraphs"]
    end
    
    subgraph "Segmentation Rules"
        MinChars["Min Characters<br/>immediateTranslationTextCount"]
        BlockLevel["Block-level Elements<br/>p, div, h1-h6"]
        Inline["Inline Elements<br/>span, a, em"]
    end
    
    subgraph "Special Handling"
        CodeBlock["Code Blocks<br/>Skip translation"]
        FormFields["Form Fields<br/>Separate pipeline"]
        DynamicContent["Dynamic Content<br/>MutationObserver"]
    end
    
    DOMWalk --> TextNodes
    TextNodes --> Filter
    Filter --> Segment
    
    Segment --> MinChars
    Segment --> BlockLevel
    Segment --> Inline
    
    Filter --> CodeBlock
    Filter --> FormFields
    DOMWalk --> DynamicContent
```

**Sources:** [dist/chrome/default_config.json:1]() (immediateTranslationTextCount: 4999), [dist/chrome/content_script.js:1-2802720]()

### Translation Service Integration

The pipeline integrates with 60+ translation services through a unified abstraction layer in `background.js`:

```mermaid
graph TB
    subgraph "Content Script"
        ExtractedText["Extracted Text Segments"]
        MessageSend["chrome.runtime.sendMessage"]
    end
    
    subgraph "Background Script Translation Handler"
        MessageReceive["chrome.runtime.onMessage"]
        ServiceSelector["Get translationService<br/>from config"]
        
        ServiceRouter["Translation Service Router"]
        
        subgraph "Service Categories"
            FreeServices["Free Services<br/>Bing, Google, BabelLite"]
            ProServices["Pro Services<br/>DeepL, OpenAI, Claude"]
            AIServices["AI Services<br/>Gemini, DeepSeek, Zhipu"]
            CustomServices["Custom Services<br/>User-configured endpoints"]
        end
        
        APIHandler["API Request Handler"]
        RateLimit["Rate Limiting"]
        ErrorHandler["Error Handling & Retry"]
    end
    
    subgraph "Translation Cache"
        CacheCheck["Check browser.storage"]
        CacheWrite["Write translation"]
    end
    
    subgraph "Response"
        TranslatedText["Translated Text"]
        MessageResponse["Return to content_script"]
    end
    
    ExtractedText --> MessageSend
    MessageSend --> MessageReceive
    MessageReceive --> CacheCheck
    CacheCheck -->|Cache miss| ServiceSelector
    CacheCheck -->|Cache hit| TranslatedText
    
    ServiceSelector --> ServiceRouter
    ServiceRouter --> FreeServices
    ServiceRouter --> ProServices
    ServiceRouter --> AIServices
    ServiceRouter --> CustomServices
    
    FreeServices --> APIHandler
    ProServices --> APIHandler
    AIServices --> APIHandler
    CustomServices --> APIHandler
    
    APIHandler --> RateLimit
    RateLimit --> ErrorHandler
    ErrorHandler --> CacheWrite
    CacheWrite --> TranslatedText
    TranslatedText --> MessageResponse
```

**Sources:** [dist/chrome/background.js:1-776199](), [dist/chrome/default_config.json:1]() (translationService: "bing")

### Translation Modes

The system supports two primary translation modes configured via `translationMode`:

| Mode | Description | Use Case | Rendering |
|------|-------------|----------|-----------|
| `dual` | Original + Translation side-by-side | Language learning, verification | Both texts visible |
| `translation` | Translation only | Content consumption | Original hidden |

Translation mode can be configured globally, per-URL pattern, or per-language pair:

```mermaid
graph LR
    ConfigCheck["Check Translation Mode"]
    
    GlobalMode["Global translationMode<br/>default_config.json"]
    URLPattern["URL Pattern Override<br/>translationModeUrlPattern"]
    LangPattern["Language Pair Override<br/>translationModeLanguagePattern"]
    
    DualRender["Dual Mode Rendering<br/>Original + Translation"]
    TransOnlyRender["Translation Only Rendering<br/>Hide original"]
    
    ConfigCheck --> GlobalMode
    ConfigCheck --> URLPattern
    ConfigCheck --> LangPattern
    
    GlobalMode --> DualRender
    GlobalMode --> TransOnlyRender
    
    URLPattern --> DualRender
    URLPattern --> TransOnlyRender
    
    LangPattern --> DualRender
    LangPattern --> TransOnlyRender
```

**Sources:** [dist/chrome/default_config.json:1]() (translationMode: "dual", translationModeUrlPattern, translationModeLanguagePattern)

## Translation Request Flow

The message passing between content script and background script follows a structured protocol:

```mermaid
sequenceDiagram
    participant CS as content_script.js
    participant BG as background.js
    participant API as Translation API
    participant Cache as browser.storage
    
    CS->>BG: sendMessage({type: 'translate', texts: [...], service: 'bing'})
    
    BG->>Cache: Check cached translations
    
    alt Cache Hit
        Cache-->>BG: Return cached results
        BG-->>CS: {translations: [...]}
    else Cache Miss
        BG->>API: Translate request
        API-->>BG: Translation response
        BG->>Cache: Store translations
        BG-->>CS: {translations: [...]}
    end
    
    CS->>CS: Inject translated text into DOM
    CS->>CS: Apply styles/inject.css
    CS->>CS: Update UI components
```

**Sources:** [dist/chrome/content_script.js:1-2802720](), [dist/chrome/background.js:1-776199]()

## Rendering and Display

After translation completes, the rendering layer injects translated content into the page DOM with styling and UI enhancements.

### DOM Injection Strategy

```mermaid
graph TB
    TranslatedText["Translated Text Response"]
    
    subgraph "Injection Strategies"
        InlineInjection["Inline Injection<br/>Insert after original"]
        OverlayInjection["Overlay Injection<br/>Position: absolute"]
        ReplaceInjection["Replace Injection<br/>Hide original, show translation"]
    end
    
    subgraph "Styling Application"
        InjectCSS["Load styles/inject.css"]
        ThemeMode["Apply translationTheme<br/>underline, highlight, mask, etc"]
        DarkMode["Detect dark mode"]
    end
    
    subgraph "UI Components"
        FloatBall["Float Ball<br/>Quick actions"]
        Tooltip["Translation Tooltip<br/>Hover actions"]
        Panel["Side Panel<br/>Context UI"]
    end
    
    TranslatedText --> InlineInjection
    TranslatedText --> OverlayInjection
    TranslatedText --> ReplaceInjection
    
    InlineInjection --> InjectCSS
    OverlayInjection --> InjectCSS
    ReplaceInjection --> InjectCSS
    
    InjectCSS --> ThemeMode
    ThemeMode --> DarkMode
    
    DarkMode --> FloatBall
    DarkMode --> Tooltip
    DarkMode --> Panel
```

**Sources:** [dist/chrome/manifest.json:10-24]() (web_accessible_resources includes styles/inject.css), [dist/chrome/content_script.js:1-2802720]()

### Translation Display Themes

The system provides multiple visual themes for displaying translations:

| Theme | Description | CSS Implementation |
|-------|-------------|-------------------|
| `underline` | Underlined translation | Border-bottom styling |
| `highlight` | Background highlight | Background-color overlay |
| `mask` | Masked original with hover reveal | Opacity transitions |
| `thinDashed` | Dashed underline | Border-style: dashed |
| `dotted` | Dotted underline | Border-style: dotted |
| `dashed` | Thick dashed line | Border-width variations |
| `dividingLine` | Clear separator | Border-top between texts |
| `wavy` | Wavy underline | Text-decoration: wavy |

**Sources:** [dist/chrome/styles/inject.css]() (referenced in manifest.json), [dist/chrome/default_config.json:1]()

## Pipeline Optimization

The pipeline includes several optimization mechanisms to improve performance and user experience:

### Immediate Translation Pattern

Certain sites are configured for immediate translation without waiting for user interaction:

```mermaid
graph TD
    PageLoad["Page Load"]
    CheckPattern["Check immediateTranslationPattern"]
    
    Matches["URL matches patterns:<br/>twitter.com, x.com<br/>medium.com, reddit.com<br/>app.immersivetranslate.*/pdf*"]
    
    NoWait["Skip translation delay<br/>Start immediately"]
    CheckScroll["Check scroll position<br/>immediateTranslationScrollLimitScreens"]
    
    TranslateVisible["Translate visible content"]
    LazyLoad["Lazy load remaining"]
    
    PageLoad --> CheckPattern
    CheckPattern --> Matches
    Matches --> NoWait
    NoWait --> CheckScroll
    CheckScroll --> TranslateVisible
    TranslateVisible --> LazyLoad
```

**Sources:** [dist/chrome/default_config.json:1]() (immediateTranslationPattern with matches array, immediateTranslationScrollLimitScreens: 1)

### Dynamic Translation Mode

The `translationStartMode` configuration determines when translation begins:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `dynamic` | Translate as user scrolls | Large pages, bandwidth efficiency |
| `immediate` | Translate entire page on load | Small pages, immediate access |
| `manual` | User-triggered translation | On-demand, specific sections |

**Sources:** [dist/chrome/default_config.json:1]() (translationStartMode: "dynamic", domReadyDetectTimeout: 3000)

## Error Handling and Fallbacks

The pipeline implements robust error handling at each stage:

```mermaid
graph TB
    subgraph "Error Detection"
        ServiceError["Translation API Error"]
        NetworkError["Network Timeout"]
        ParseError["Response Parse Error"]
        QuotaError["Rate Limit / Quota Exceeded"]
    end
    
    subgraph "Fallback Strategy"
        RetryLogic["Retry with Exponential Backoff"]
        FallbackService["Switch to Fallback Service"]
        CachedResult["Return Cached Result if Available"]
        UserNotification["Show Error Toast/Notification"]
    end
    
    subgraph "Recovery Actions"
        SkipSegment["Skip Failed Segment"]
        ContinuePipeline["Continue with Remaining"]
        LogError["Log to Background Console"]
        ReportTelemetry["Report Error (if enabled)"]
    end
    
    ServiceError --> RetryLogic
    NetworkError --> RetryLogic
    ParseError --> FallbackService
    QuotaError --> FallbackService
    
    RetryLogic --> CachedResult
    FallbackService --> UserNotification
    CachedResult --> SkipSegment
    
    SkipSegment --> ContinuePipeline
    UserNotification --> LogError
    LogError --> ReportTelemetry
```

**Sources:** [dist/chrome/background.js:1-776199](), [dist/chrome/default_config.json:1]() (sensitiveConfig.telemetry: true)

## Performance Monitoring

The system includes performance monitoring disabled by default but configurable for specific sites:

```mermaid
graph LR
    PerfCheck["Check enablePerformanceReport"]
    BlockList["Check performanceBlockUrls"]
    
    Banking["Banking Sites:<br/>chase.com, bankofamerica.com<br/>wellsfargo.com, etc."]
    
    Enabled["Performance tracking enabled"]
    Disabled["Performance tracking disabled"]
    
    PerfCheck -->|false| Disabled
    PerfCheck -->|true| BlockList
    BlockList --> Banking
    Banking --> Disabled
    BlockList -->|Not in list| Enabled
```

The `performanceBlockUrls` array in configuration lists 100+ financial institution domains where performance monitoring is explicitly disabled for security and privacy reasons.

**Sources:** [dist/chrome/default_config.json:1]() (enablePerformanceReport: false, performanceBlockUrls array with banking domains)

---

