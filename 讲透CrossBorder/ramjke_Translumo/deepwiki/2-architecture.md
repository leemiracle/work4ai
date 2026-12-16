<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 2 Architecture · fetched 2026-11-17 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/App.xaml.cs](src/Translumo/App.xaml.cs)
- [src/Translumo/AssemblyInfo.cs](src/Translumo/AssemblyInfo.cs)
- [src/Translumo/HotKeys/HotKey.cs](src/Translumo/HotKeys/HotKey.cs)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs](src/Translumo/MVVM/Views/ChatWindowView.xaml.cs)

</details>



This document explains the overall system architecture of Translumo, including the main application structure, MVVM pattern implementation, dependency injection system, and core service organization. For detailed information about specific processing workflows, see [Core Processing Pipeline](#2.1). For language configuration and management details, see [Language System](#2.2). For UI component specifics, see [User Interface Architecture](#2.3).

## Application Structure and Lifecycle

Translumo is built as a WPF application using .NET with a modular architecture organized around dependency injection and the MVVM pattern. The application follows a single-instance model with a hidden main window shell and multiple specialized UI components.

### Application Entry Point and Dependency Injection

The `App` class serves as the application entry point and configures the entire dependency injection container with over 30 registered services.

```mermaid
graph TB
    App["App.xaml.cs<br/>Application Entry Point"]
    SC["ServiceCollection<br/>DI Container"]
    SP["ServiceProvider<br/>Service Resolution"]
    
    subgraph "Core Services"
        CWVM["ChatWindowViewModel<br/>Main UI Controller"]
        CWMODEL["ChatWindowModel<br/>Data Model"]
        DS["DialogService<br/>Window Management"]
        TPS["TranslationProcessingService<br/>Core Pipeline"]
    end
    
    subgraph "Configuration Services"
        CS["ConfigurationStorage<br/>Settings Persistence"]
        CWC["ChatWindowConfiguration<br/>UI Settings"]
        OGC["OcrGeneralConfiguration<br/>OCR Settings"]
        TC["TranslationConfiguration<br/>Service Settings"]
        TTSC["TtsConfiguration<br/>Audio Settings"]
    end
    
    subgraph "Factory Services"
        OEF["OcrEnginesFactory<br/>OCR Engine Creation"]
        TF["TranslatorFactory<br/>Translation Service Creation"]
        TTSF["TtsFactory<br/>TTS Engine Creation"]
        LDF["LanguageDescriptorFactory<br/>Language Configuration"]
    end
    
    subgraph "Processing Services"
        TDP["TextDetectionProvider<br/>OCR Coordination"]
        TVP["TextValidityPredictor<br/>ML Quality Assessment"]
        TRCS["TextResultCacheService<br/>Result Caching"]
        LS["LanguageService<br/>Language Operations"]
    end
    
    App --> SC
    SC --> SP
    SP --> CWVM
    SP --> CWMODEL
    SP --> DS
    SP --> TPS
    SP --> CS
    SP --> CWC
    SP --> OGC
    SP --> TC
    SP --> TTSC
    SP --> OEF
    SP --> TF
    SP --> TTSF
    SP --> LDF
    SP --> TDP
    SP --> TVP
    SP --> TRCS
    SP --> LS
```

Sources: [src/Translumo/App.xaml.cs:114-164]()

The application lifecycle is managed through several key phases:

| Phase | Method | Responsibility |
|-------|--------|----------------|
| Initialization | `App()` constructor | Logger setup, service configuration, exception handlers |
| Startup | `OnStartup()` | Path validation, configuration loading, main window display |
| Shutdown | `OnExit()` | Configuration persistence, cleanup |

### Configuration and Settings Management

The application uses a comprehensive configuration system with multiple specialized configuration classes managed by `ConfigurationStorage`:

```mermaid
graph TB
    subgraph "Configuration Architecture"
        CS["ConfigurationStorage<br/>Central Config Manager"]
        
        subgraph "UI Configuration"
            CWC["ChatWindowConfiguration<br/>Display Settings"]
            TPC["TextProcessingConfiguration<br/>Text Rules"]
        end
        
        subgraph "Service Configuration"
            TC["TranslationConfiguration<br/>API Keys & Services"]
            OGC["OcrGeneralConfiguration<br/>OCR Engines"]
            TTSC["TtsConfiguration<br/>Audio Settings"]
        end
        
        subgraph "System Configuration"
            HKC["HotKeysConfiguration<br/>Keyboard Shortcuts"]
            SC["SystemConfiguration<br/>System Settings"]
            SCC["ScreenCaptureConfiguration<br/>Capture Settings"]
        end
    end
    
    CS --> CWC
    CS --> TPC
    CS --> TC
    CS --> OGC
    CS --> TTSC
    CS --> HKC
    CS --> SC
    CS --> SCC
    
    CWC --> TPC
```

Sources: [src/Translumo/App.xaml.cs:124-131]()

## MVVM Architecture Implementation

Translumo implements a comprehensive MVVM pattern with clear separation between Views, ViewModels, and Models. The architecture supports multiple windows and complex user interactions while maintaining loose coupling.

### Core MVVM Components

```mermaid
graph TB
    subgraph "View Layer"
        CWV["ChatWindowView<br/>Main Translation Display"]
        SV["SettingsView<br/>Configuration UI"]
        SAW["SelectionAreaWindow<br/>Screen Area Selection"]
        MW["MainWindow<br/>Hidden Shell"]
    end
    
    subgraph "ViewModel Layer"
        CWVM["ChatWindowViewModel<br/>Main UI Logic"]
        SVM["SettingsViewModel<br/>Settings Coordination"]
        ASVM["AppearanceSettingsViewModel<br/>UI Customization"]
        LSVM["LanguagesSettingsViewModel<br/>Language Management"]
        HSVM["HotkeysSettingsViewModel<br/>Input Configuration"]
        OSVM["OcrSettingsViewModel<br/>OCR Configuration"]
    end
    
    subgraph "Model Layer"
        CWM["ChatWindowModel<br/>Translation Data"]
        CUTM["ChatUITextMediator<br/>Text Management"]
    end
    
    subgraph "Service Layer"
        DS["DialogService<br/>Window Management"]
        HKSM["HotKeysServiceManager<br/>Input Handling"]
        TPS["TranslationProcessingService<br/>Core Processing"]
    end
    
    CWV --> CWVM
    SV --> SVM
    SAW --> CWVM
    MW --> CWVM
    
    CWVM --> CWM
    CWVM --> CUTM
    CWVM --> DS
    CWVM --> HKSM
    CWVM --> TPS
    
    SVM --> ASVM
    SVM --> LSVM
    SVM --> HSVM
    SVM --> OSVM
```

Sources: [src/Translumo/App.xaml.cs:118-123](), [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs:18-127]()

### Window Management and UI Coordination

The `DialogService` provides centralized window management, while ViewModels coordinate complex UI interactions:

| Component | Responsibility |
|-----------|----------------|
| `DialogService` | Window lifecycle, modal dialogs, async window operations |
| `ChatWindowViewModel` | Main UI coordination, processing pipeline integration |
| `ChatUITextMediator` | Text display management, chat message coordination |
| `ChatWindowModel` | Translation data storage, event notifications |

## Service Architecture and Factories

The application uses a factory-based service architecture to manage different engines and providers dynamically. This allows for runtime configuration and extensibility.

### Factory Pattern Implementation

```mermaid
graph TB
    subgraph "Core Factories"
        OEF["OcrEnginesFactory<br/>Creates OCR Engines"]
        TF["TranslatorFactory<br/>Creates Translation Services"] 
        TTSF["TtsFactory<br/>Creates TTS Engines"]
        LDF["LanguageDescriptorFactory<br/>Creates Language Configs"]
        ICF["ICapturerFactory<br/>Creates Screen Capturers"]
    end
    
    subgraph "OCR Engine Types"
        WOCR["Windows OCR Engine"]
        TOCR["Tesseract OCR Engine"] 
        EOCR["EasyOCR Engine"]
    end
    
    subgraph "Translation Service Types"
        DEEPL["DeepL Translator"]
        GOOGLE["Google Translator"]
        YANDEX["Yandex Translator"]
        NAVER["Naver Translator"]
    end
    
    subgraph "TTS Engine Types"
        WTTS["Windows TTS Engine"]
        STTS["Silero TTS Engine"]
    end
    
    subgraph "Supporting Services"
        TDP["TextDetectionProvider<br/>OCR Coordination"]
        TVP["TextValidityPredictor<br/>ML Quality Assessment"] 
        TRCS["TextResultCacheService<br/>Performance Optimization"]
        PEW["PythonEngineWrapper<br/>Python Integration"]
    end
    
    OEF --> WOCR
    OEF --> TOCR
    OEF --> EOCR
    
    TF --> DEEPL
    TF --> GOOGLE
    TF --> YANDEX
    TF --> NAVER
    
    TTSF --> WTTS
    TTSF --> STTS
    
    TDP --> OEF
    TVP --> TDP
    TRCS --> TF
    PEW --> EOCR
    PEW --> STTS
```

Sources: [src/Translumo/App.xaml.cs:154-160]()

## Input System Architecture

Translumo supports multiple input methods through a unified input system that handles global hotkeys and gamepad controls.

### Input Event Flow

```mermaid
graph TB
    subgraph "Input Sources"
        KB["Keyboard<br/>Global Hotkeys"]
        GP["Gamepad<br/>Controller Input"]
        MOUSE["Mouse<br/>Area Selection"]
    end
    
    subgraph "Input Processing"
        HK["HotKey<br/>Win32 Hotkey Registration"]
        CIP["ControllerInputProvider<br/>XInput Processing"]
        GS["GamepadService<br/>Controller Management"]
        PIPE["ObservablePipe&lt;Keystroke&gt;<br/>Event Coordination"]
    end
    
    subgraph "Input Management"
        HKSM["HotKeysServiceManager<br/>Hotkey Coordination"]
        IAD["InteractionActionDispatcher<br/>Action Routing"]
    end
    
    subgraph "Application Response"
        CWVM["ChatWindowViewModel<br/>Main UI Logic"]
        TPS["TranslationProcessingService<br/>Processing Trigger"]
        SAW["SelectionAreaWindow<br/>Area Selection"]
    end
    
    KB --> HK
    GP --> CIP
    MOUSE --> SAW
    
    HK --> HKSM
    CIP --> GS
    GS --> PIPE
    PIPE --> IAD
    
    HKSM --> IAD
    IAD --> CWVM
    CWVM --> TPS
    CWVM --> SAW
```

Sources: [src/Translumo/App.xaml.cs:138-147](), [src/Translumo/HotKeys/HotKey.cs:10-178]()

The `HotKey` class provides low-level Win32 hotkey registration with the following key features:

| Feature | Implementation |
|---------|----------------|
| Global Registration | `RegisterHotKey()` Win32 API |
| Message Filtering | `ComponentDispatcher.ThreadFilterMessage` |
| Modifier Support | `KeyModifier` flags (Alt, Ctrl, Shift, Win) |
| Dynamic Management | Register/Unregister/Suspend operations |

Sources: [src/Translumo/HotKeys/HotKey.cs:14-102]()

## Project Organization and Module Structure

The Translumo solution is organized into multiple projects that provide clear separation of concerns:

| Project | Purpose | Key Components |
|---------|---------|----------------|
| `Translumo` | Main application, UI, MVVM | `App.xaml.cs`, Views, ViewModels |
| `Translumo.Infrastructure` | Core abstractions, utilities | Language system, ML components |
| `Translumo.OCR` | OCR engine implementations | Windows OCR, Tesseract, EasyOCR |
| `Translumo.Translation` | Translation service integrations | DeepL, Google, Yandex, Naver |
| `Translumo.Processing` | Core processing pipeline | Text detection, caching, validation |
| `Translumo.TTS` | Text-to-speech engines | Windows TTS, Silero TTS |
| `Translumo.Utils` | Shared utilities | Helper functions, extensions |

Sources: [src/Translumo/App.xaml.cs:1-36]()

---

