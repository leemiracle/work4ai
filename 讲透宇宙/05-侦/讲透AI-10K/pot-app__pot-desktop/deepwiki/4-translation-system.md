<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 4 Translation System · fetched 2026-11-19 -->

# Translation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/i18n/locales/en_US.json](src/i18n/locales/en_US.json)
- [src/i18n/locales/zh_CN.json](src/i18n/locales/zh_CN.json)
- [src/services/translate/index.jsx](src/services/translate/index.jsx)
- [src/window/Recognize/ImageArea/index.jsx](src/window/Recognize/ImageArea/index.jsx)
- [src/window/Translate/components/LanguageArea/index.jsx](src/window/Translate/components/LanguageArea/index.jsx)
- [src/window/Translate/components/SourceArea/index.jsx](src/window/Translate/components/SourceArea/index.jsx)
- [src/window/Translate/components/TargetArea/index.jsx](src/window/Translate/components/TargetArea/index.jsx)
- [src/window/Translate/index.jsx](src/window/Translate/index.jsx)

</details>



## Purpose and Scope

The Translation System is the core workflow of Pot Desktop, responsible for accepting text input through multiple channels, routing it through configured translation services, and delivering results with various output actions. This document covers the overall architecture, data flow, input methods, translation execution, and output handling.

For details on UI components and state atoms, see [Translation UI Components](#4.1). For information on built-in and AI translation services, see [Translation Services](#4.2). For language detection mechanisms, see [Language Detection](#4.3).

## Architecture Overview

The translation system is organized into four main layers: Input, Processing, Execution, and Output. The frontend components manage state using Jotai atoms, while translation services (built-in and plugins) execute in parallel.

```mermaid
graph TB
    subgraph "Input Layer"
        SelectionTranslate["Selection Translate<br/>(Global Hotkey)"]
        InputTranslate["Input Translate<br/>(Manual Entry)"]
        ClipboardMonitor["Clipboard Monitor<br/>(clipboard_monitor config)"]
        ImageTranslate["Image Translate<br/>(OCR → Text)"]
    end
    
    subgraph "Processing Layer"
        SourceArea["SourceArea Component<br/>sourceTextAtom<br/>detectLanguageAtom"]
        LanguageArea["LanguageArea Component<br/>sourceLanguageAtom<br/>targetLanguageAtom"]
        LangDetect["detect() function<br/>src/utils/lang_detect"]
    end
    
    subgraph "Execution Layer"
        TargetAreaInstances["Multiple TargetArea Instances<br/>(translate_service_list)"]
        ServiceRouter["Service Routing Logic<br/>invoke_plugin() or builtin"]
        BuiltinServices["Built-in Services<br/>src/services/translate/*"]
        PluginServices["Plugin Services<br/>~/.config/pot/plugins/translate/*"]
    end
    
    subgraph "Output Layer"
        ResultDisplay["Result Display<br/>(string or structured object)"]
        AutoCopy["Auto Copy<br/>(translate_auto_copy config)"]
        TTSOutput["TTS Output<br/>(lingva_tts service)"]
        HistoryDB["History Database<br/>sqlite:history.db"]
        CollectionServices["Collection Services<br/>(Anki, Eudic)"]
    end
    
    SelectionTranslate --> SourceArea
    InputTranslate --> SourceArea
    ClipboardMonitor --> SourceArea
    ImageTranslate --> SourceArea
    
    SourceArea --> LangDetect
    LangDetect --> LanguageArea
    SourceArea --> TargetAreaInstances
    LanguageArea --> TargetAreaInstances
    
    TargetAreaInstances --> ServiceRouter
    ServiceRouter --> BuiltinServices
    ServiceRouter --> PluginServices
    
    BuiltinServices --> ResultDisplay
    PluginServices --> ResultDisplay
    ResultDisplay --> AutoCopy
    ResultDisplay --> TTSOutput
    ResultDisplay --> HistoryDB
    ResultDisplay --> CollectionServices
```

**Sources:** [src/window/Translate/index.jsx:12-14](), [src/window/Translate/components/SourceArea/index.jsx:52-166](), [src/window/Translate/components/TargetArea/index.jsx:163-317]()

## Data Flow

The translation workflow follows a unidirectional data flow pattern using Jotai atoms for state management. Changes to source atoms trigger reactive updates through the dependency chain.

```mermaid
graph LR
    subgraph "Atom State"
        sourceTextAtom["sourceTextAtom<br/>(source text string)"]
        detectLanguageAtom["detectLanguageAtom<br/>(detected lang code)"]
        sourceLanguageAtom["sourceLanguageAtom<br/>(source lang selection)"]
        targetLanguageAtom["targetLanguageAtom<br/>(target lang selection)"]
    end
    
    subgraph "Triggering Conditions"
        TextChange["Text Change Event"]
        LangChange["Language Change Event"]
        ServiceChange["Service Instance Change"]
        ConfigChange["Config Change<br/>(autoCopy, hideWindow)"]
    end
    
    subgraph "Translation Execution"
        UseEffect["useEffect Hook<br/>(TargetArea:96-124)"]
        TranslateFunc["translate() function<br/>(TargetArea:163-317)"]
        ParallelExec["Parallel Execution<br/>(multiple TargetArea instances)"]
    end
    
    subgraph "Result Handling"
        SetResult["setResult() state update"]
        SetError["setError() state update"]
        SetLoading["setLoading() state update"]
    end
    
    TextChange --> sourceTextAtom
    sourceTextAtom --> UseEffect
    sourceLanguageAtom --> UseEffect
    targetLanguageAtom --> UseEffect
    detectLanguageAtom --> UseEffect
    ConfigChange --> UseEffect
    
    UseEffect --> TranslateFunc
    TranslateFunc --> ParallelExec
    ParallelExec --> SetResult
    ParallelExec --> SetError
    ParallelExec --> SetLoading
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:96-124](), [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12]()

## Input Methods

The translation system supports four distinct input methods, each triggering the same downstream processing pipeline but with different text acquisition mechanisms.

| Input Method | Trigger | Implementation | Text Source |
|--------------|---------|----------------|-------------|
| **Selection Translate** | Global hotkey | `listen('new_text')` event | Selected text from any application |
| **Input Translate** | Manual hotkey | `[INPUT_TRANSLATE]` marker | User types in SourceArea textarea |
| **Clipboard Monitor** | Clipboard change | `clipboard_monitor` config enabled | System clipboard content |
| **Image Translate** | Screenshot OCR | `[IMAGE_TRANSLATE]` marker + `get_base64()` | OCR result from screenshot |

The `handleNewText()` function in `SourceArea` processes all input types:

```mermaid
graph TD
    HandleNewText["handleNewText(text)<br/>(SourceArea:52-166)"]
    CheckMarker{"Check text<br/>marker"}
    InputMode["Set windowType = '[INPUT_TRANSLATE]'<br/>Clear sourceText<br/>Show window"]
    ImageMode["Set windowType = '[IMAGE_TRANSLATE]'<br/>Call OCR service<br/>Extract text"]
    SelectionMode["Set windowType = '[SELECTION_TRANSLATE]'<br/>Process newlines if deleteNewline=true<br/>Set sourceText"]
    DetectLang["detect_language(text)<br/>(SourceArea:21-21)"]
    SyncAtom["syncSourceText()<br/>(triggers translation)"]
    
    HandleNewText --> CheckMarker
    CheckMarker -->|"[INPUT_TRANSLATE]"| InputMode
    CheckMarker -->|"[IMAGE_TRANSLATE]"| ImageMode
    CheckMarker -->|"Normal text"| SelectionMode
    
    ImageMode --> DetectLang
    SelectionMode --> DetectLang
    DetectLang --> SyncAtom
```

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:52-166](), [src/window/Translate/components/SourceArea/index.jsx:21-21]()

## Translation Execution

Translation execution occurs in parallel across multiple `TargetArea` component instances. Each instance corresponds to one service configured in `translate_service_list`. The system distinguishes between built-in services and plugin services using the `serviceInstanceKey` format.

### Service Instance Identification

Service instances follow the pattern `serviceName@randomId` for multi-instance support. Legacy single-instance services use just `serviceName`.

| Instance Type | Key Format | Example | Source |
|---------------|------------|---------|--------|
| Built-in | `serviceName` | `deepl`, `google` | [src/services/translate/index.jsx:1-43]() |
| Plugin | `pluginName` | `custom-plugin` | [src/window/Translate/components/TargetArea/index.jsx:169-170]() |

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:167-170](), [src/services/translate/index.jsx:1-43]()

### Translation Pipeline

Each `TargetArea` instance executes the following pipeline when dependencies change:

```mermaid
graph TD
    TriggerEffect["useEffect Triggered<br/>(sourceText, sourceLanguage,<br/>targetLanguage, etc.)"]
    GenerateID["Generate nanoid<br/>translateID[index] = id"]
    CheckPlugin{"whetherPluginService()<br/>(TargetArea:169)"}
    
    PluginPath["Load Plugin<br/>invoke_plugin('translate', translateServiceName)"]
    PluginLangCheck{"Check language support<br/>in pluginInfo.language"}
    PluginExec["Execute plugin function<br/>func(text, sourceLang, targetLang, options)"]
    
    BuiltinPath["Load Built-in Service<br/>builtinServices[translateServiceName]"]
    BuiltinLangCheck{"Check language support<br/>in Language enum"}
    BuiltinExec["Execute translate()<br/>translate(text, sourceLang, targetLang, options)"]
    
    HandleResult["Promise.then()<br/>setResult(v)<br/>setIsLoading(false)"]
    HandleError["Promise.catch()<br/>setError(e)<br/>setIsLoading(false)"]
    
    TriggerEffect --> GenerateID
    GenerateID --> CheckPlugin
    
    CheckPlugin -->|Plugin| PluginPath
    PluginPath --> PluginLangCheck
    PluginLangCheck -->|Supported| PluginExec
    PluginLangCheck -->|Not Supported| HandleError
    
    CheckPlugin -->|Built-in| BuiltinPath
    BuiltinPath --> BuiltinLangCheck
    BuiltinLangCheck -->|Supported| BuiltinExec
    BuiltinLangCheck -->|Not Supported| HandleError
    
    PluginExec --> HandleResult
    PluginExec --> HandleError
    BuiltinExec --> HandleResult
    BuiltinExec --> HandleError
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:163-317](), [src/utils/service_instance.js:49-49]()

### Parallel Execution

The drag-and-drop list of services in the translate window renders multiple `TargetArea` components simultaneously. Each executes independently:

```javascript
// From src/window/Translate/index.jsx:301-315
{translateServiceInstanceList.map((serviceInstanceKey, index) => {
    return (
        <TargetArea
            key={serviceInstanceKey}
            index={index}
            name={serviceInstanceKey}
            translateServiceInstanceList={translateServiceInstanceList}
            pluginList={pluginList}
            serviceInstanceConfigMap={serviceInstanceConfigMap}
            {...provided.dragHandleProps}
            {...provided.draggableProps}
        />
    );
})}
```

**Sources:** [src/window/Translate/index.jsx:301-315]()

### Translation ID Deduplication

To prevent race conditions when source text changes rapidly, each translation attempt generates a unique ID. Results from stale requests are discarded:

```javascript
// From src/window/Translate/components/TargetArea/index.jsx:164-165
let id = nanoid();
translateID[index] = id;

// Later in Promise handler:
if (translateID[index] !== id) return;  // Discard stale result
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:164-186]()

## Output Actions

Translation results trigger multiple output actions based on configuration.

### Auto-Copy Modes

The `translate_auto_copy` configuration supports several modes:

| Mode | Behavior | Trigger Condition |
|------|----------|-------------------|
| `disable` | No auto-copy | - |
| `source` | Copy source text | On text input (before translation) |
| `target` | Copy translation result | On translation completion |
| `source_target` | Copy both | On translation completion |

Auto-copy of source text is disabled when `clipboard_monitor` is enabled to prevent infinite loops.

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:107-113](), [src/window/Translate/components/TargetArea/index.jsx:209-231]()

### History Persistence

If `history_disable` is false, completed translations are saved to `sqlite:history.db`:

```javascript
// From src/window/Translate/components/TargetArea/index.jsx:127-148
const addToHistory = async (text, source, target, serviceInstanceKey, result) => {
    const db = await Database.load('sqlite:history.db');
    await db.execute(
        'INSERT into history (text, source, target, service, result, timestamp) VALUES ($1, $2, $3, $4, $5, $6)',
        [text, source, target, serviceInstanceKey, result, Date.now()]
    );
};
```

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:127-148]()

## State Management

The translation system uses Jotai atoms for reactive state management. Atoms are defined in their respective components and shared across the component tree.

### Core Atoms

| Atom | Location | Type | Purpose |
|------|----------|------|---------|
| `sourceTextAtom` | [SourceArea:26]() | `string` | Stores the text to be translated |
| `detectLanguageAtom` | [SourceArea:27]() | `string` | Stores detected language code |
| `sourceLanguageAtom` | [LanguageArea:11]() | `string` | User-selected source language |
| `targetLanguageAtom` | [LanguageArea:12]() | `string` | User-selected target language |

**Sources:** [src/window/Translate/components/SourceArea/index.jsx:26-27](), [src/window/Translate/components/LanguageArea/index.jsx:11-12]()

### Configuration State

Translation behavior is controlled by configuration values loaded via the `useConfig` hook:

| Config Key | Default | Effect |
|------------|---------|--------|
| `translate_auto_copy` | `'disable'` | Controls auto-copy mode |
| `translate_hide_window` | `false` | Auto-hide window after translation |
| `translate_close_on_blur` | `true` | Close window when focus lost |
| `translate_service_list` | `['deepl', 'bing', ...]` | Active translation services |
| `incremental_translate` | `false` | Append new text instead of replacing |
| `dynamic_translate` | `false` | Translate during typing |
| `translate_delete_newline` | `false` | Auto-clean newlines from input |

**Sources:** [src/window/Translate/components/TargetArea/index.jsx:63-79](), [src/window/Translate/components/SourceArea/index.jsx:34-44]()

---

