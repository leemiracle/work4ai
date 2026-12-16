<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 5 OCR and Recognition · fetched 2026-11-19 -->

# OCR and Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/logo/eudic.png](public/logo/eudic.png)
- [src/services/collection/eudic/info.ts](src/services/collection/eudic/info.ts)
- [src/services/collection/index.jsx](src/services/collection/index.jsx)
- [src/services/recognize/index.jsx](src/services/recognize/index.jsx)
- [src/services/tts/index.jsx](src/services/tts/index.jsx)
- [src/window/Recognize/ControlArea/index.jsx](src/window/Recognize/ControlArea/index.jsx)
- [src/window/Recognize/TextArea/index.jsx](src/window/Recognize/TextArea/index.jsx)
- [src/window/Recognize/index.jsx](src/window/Recognize/index.jsx)

</details>



This page provides a technical overview of the OCR (Optical Character Recognition) and Recognition system in Pot Desktop. The OCR system enables users to extract text from images, screenshots, and visual sources, supporting both offline and online recognition services. For details about the user interface and interaction flow, see [Recognition UI and Workflow](#5.1). For specific information about individual recognition services and their implementation, see [Recognition Services](#5.2).

## System Architecture

The OCR and Recognition system in Pot Desktop follows a modular architecture where multiple recognition services are registered and made available through a central service registry. This design allows for easy extension and configuration of OCR capabilities.

**High-Level Component Architecture**

```mermaid
graph TB
    subgraph "User Triggers"
        OcrHotkey["OCR Recognize Hotkey"]
        OcrTranslateHotkey["OCR Translate Hotkey"]
        ExternalAPI["HTTP API<br/>127.0.0.1:port/ocr_recognize"]
    end

    subgraph "Screenshot Capture"
        ScreenshotWindow["Screenshot Window"]
        GetBase64["get_base64()<br/>Tauri command"]
        CacheFile["pot_screenshot_cut.png"]
    end

    subgraph "Recognition Window - src/window/Recognize"
        RecognizeIndex["index.jsx<br/>Main container"]
        ImageArea["ImageArea/index.jsx<br/>base64Atom"]
        TextArea["TextArea/index.jsx<br/>textAtom"]
        ControlArea["ControlArea/index.jsx<br/>currentServiceInstanceKeyAtom"]
    end

    subgraph "Recognition Services"
        ServiceRegistry["src/services/recognize/index.jsx<br/>Service implementations"]
        PluginSystem["invoke_plugin('recognize')<br/>src/utils/invoke_plugin"]
        BuiltinServices["Built-in OCR services<br/>system, tesseract, etc."]
        PluginServices["Plugin OCR services<br/>.potext packages"]
    end

    subgraph "Output Actions"
        DisplayText["Display in TextArea"]
        AutoCopy["Auto-copy to clipboard<br/>recognize_auto_copy"]
        TranslateAPI["POST /translate<br/>HTTP API call"]
    end

    OcrHotkey --> ScreenshotWindow
    OcrTranslateHotkey --> ScreenshotWindow
    ExternalAPI --> CacheFile
    
    ScreenshotWindow --> GetBase64
    GetBase64 --> ImageArea
    CacheFile --> GetBase64
    
    ImageArea --> RecognizeIndex
    TextArea --> RecognizeIndex
    ControlArea --> RecognizeIndex
    
    RecognizeIndex --> ServiceRegistry
    ServiceRegistry --> BuiltinServices
    ServiceRegistry --> PluginSystem
    PluginSystem --> PluginServices
    
    BuiltinServices --> TextArea
    PluginServices --> TextArea
    TextArea --> DisplayText
    DisplayText --> AutoCopy
    DisplayText --> TranslateAPI
```

Sources:
- [src/window/Recognize/index.jsx:1-158]()
- [src/window/Recognize/TextArea/index.jsx:20-132]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/services/recognize/index.jsx:1-31]()

## Recognition Capabilities

Pot Desktop supports multiple categories of OCR services through a unified service interface. Services are categorized into built-in modules and external plugins.

**Service Categories and Implementation**

| Category | Services | Implementation Location | Configuration |
|----------|----------|------------------------|---------------|
| **System OCR (Offline)** | Windows.Media.OCR, Apple Vision Framework | [src/services/recognize/system.js]() | `recognize_service_list` config |
| **Local OCR (Offline)** | Tesseract OCR | [src/services/recognize/tesseract.js]() | `recognize_service_list` config |
| **Online API Services** | Baidu, Tencent, Volcengine, iFlytek | [src/services/recognize/index.jsx:19-30]() | Per-service credentials in store |
| **Specialized Recognition** | QR Code, LaTeX | [src/services/recognize/index.jsx:24-31]() | `recognize_service_list` config |
| **Plugin-based** | Custom .potext packages | `plugins/recognize/` directory | [src/window/Recognize/index.jsx:60-81]() |

**Service Selection and Invocation**

```mermaid
graph LR
    ControlArea["ControlArea/index.jsx<br/>currentServiceInstanceKeyAtom"] --> ServiceType{getServiceSouceType?}
    
    ServiceType -->|"ServiceSourceType.BUILTIN"| BuiltinPath["builtinServices[serviceName].recognize()"]
    ServiceType -->|"ServiceSourceType.PLUGIN"| PluginPath["invoke_plugin('recognize', serviceName)"]
    
    BuiltinPath --> Execute["Execute recognition"]
    PluginPath --> Execute
    
    Execute --> TextArea["TextArea/index.jsx<br/>setText(result)"]
```

Sources:
- [src/window/Recognize/TextArea/index.jsx:49-130]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/services/recognize/index.jsx:1-31]()

## Recognition Execution Workflow

The recognition process follows a reactive pattern using Jotai atoms for state management. The `TextArea` component monitors changes to the image and service configuration to trigger recognition.

**Complete Recognition Flow**

```mermaid
sequenceDiagram
    participant ImageArea as "ImageArea<br/>base64Atom"
    participant TextArea as "TextArea<br/>recognizeFlagAtom trigger"
    participant ServiceCheck as "Service Type Check<br/>getServiceSouceType()"
    participant BuiltinExec as "Built-in Execution<br/>builtinServices[name].recognize()"
    participant PluginExec as "Plugin Execution<br/>invoke_plugin('recognize')"
    participant Output as "Text Output<br/>setText(result)"
    participant Actions as "Post-Recognition Actions"

    ImageArea->>TextArea: base64 updated (useEffect dependency)
    TextArea->>ServiceCheck: Check service type
    
    alt ServiceSourceType.PLUGIN
        ServiceCheck->>PluginExec: invoke_plugin('recognize', name)
        PluginExec->>Output: setText(v)
    else ServiceSourceType.BUILTIN
        ServiceCheck->>BuiltinExec: builtinServices[name].recognize()
        BuiltinExec->>Output: setText(v)
    end
    
    alt recognize_delete_newline enabled
        Actions->>Actions: v.replace(/\-\s+/g, '').replace(/\s+/g, ' ')
    end
    
    alt recognize_auto_copy enabled
        Actions->>Actions: writeText(v)
    end
```

**Key State Atoms**

The recognition system uses several Jotai atoms for reactive state management:

| Atom | Location | Purpose |
|------|----------|---------|
| `base64Atom` | [src/window/Recognize/ImageArea/index.jsx:17]() | Stores base64-encoded screenshot |
| `textAtom` | [src/window/Recognize/TextArea/index.jsx:20]() | Stores recognized text result |
| `recognizeFlagAtom` | [src/window/Recognize/ControlArea/index.jsx:25]() | Trigger for re-recognition |
| `currentServiceInstanceKeyAtom` | [src/window/Recognize/ControlArea/index.jsx:23]() | Currently selected service |
| `languageAtom` | [src/window/Recognize/ControlArea/index.jsx:24]() | Target recognition language |
| `pluginListAtom` | [src/window/Recognize/index.jsx:19]() | Available plugin services |

Sources:
- [src/window/Recognize/TextArea/index.jsx:20-132]()
- [src/window/Recognize/ControlArea/index.jsx:23-50]()
- [src/window/Recognize/index.jsx:19-20]()

## Plugin System for OCR

The OCR system is extensible through plugins. These are loaded dynamically from the application's configuration directory.

**Plugin Loading and Registration**

```mermaid
graph TB
    AppConfig["AppConfig Directory"]
    RecognizePlugins["plugins/recognize/"]
    LoadPlugin["loadPluginList()<br/>src/window/Recognize/index.jsx:60-81"]
    
    subgraph "Plugin Package"
        InfoJSON["info.json<br/>metadata & config"]
        IconFile["icon file"]
    end
    
    PluginListAtom["pluginListAtom"]
    ServiceList["ControlArea Dropdown"]
    
    AppConfig --> RecognizePlugins
    RecognizePlugins --> LoadPlugin
    LoadPlugin --> InfoJSON
    InfoJSON --> PluginListAtom
    PluginListAtom --> ServiceList
```

When a plugin service is selected, the recognition is executed via `invoke_plugin`. The system retrieves the specific recognition function and utility set provided by the plugin framework.

Sources:
- [src/window/Recognize/index.jsx:60-81]()
- [src/window/Recognize/TextArea/index.jsx:55-60]()

## Configuration and State Management

The OCR system uses several configuration keys stored via `tauri-plugin-store`. The window lifecycle is managed through event listeners for `tauri://blur` and `tauri://focus` to handle automatic closing behaviors.

**Recognition Configuration Keys**

| Config Key | Type | Default | Purpose |
|------------|------|---------|---------|
| `recognize_service_list` | Array | `['system', 'tesseract']` | List of enabled service instances |
| `recognize_language` | String | `'auto'` | Default recognition language |
| `recognize_auto_copy` | Boolean | `false` | Auto-copy text to clipboard |
| `recognize_delete_newline` | Boolean | `false` | Post-process text to remove line breaks |
| `recognize_close_on_blur` | Boolean | `false` | Close window when it loses focus |

Sources:
- [src/window/Recognize/index.jsx:23-57]()
- [src/window/Recognize/TextArea/index.jsx:25-30]()
- [src/window/Recognize/ControlArea/index.jsx:30-31]()

---

