# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/PR.check.yml](.github/workflows/PR.check.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/README-RU.md](docs/README-RU.md)
- [src/Translumo.Translation/Papago/PapagoTranslator.cs](src/Translumo.Translation/Papago/PapagoTranslator.cs)

</details>



This document provides a high-level introduction to Translumo, explaining its core purpose, key features, and overall system architecture. It serves as an entry point for understanding the codebase structure and main components.

For detailed information about specific subsystems, see [Architecture](#2) for the overall system design, [Core Components](#3) for OCR engines and translation services, [User Interface Components](#4) for UI architecture, and [Input Systems](#5) for hotkey and gamepad support.

## What is Translumo

Translumo is an advanced real-time screen translation application designed primarily for PC games but capable of translating text from any screen area. The application captures screen regions, extracts text using OCR engines, translates the content through various translation services, and displays results in an overlay window with optional text-to-speech output.

**Sources:** [README.md:1-137](), [docs/README-RU.md:1-122]()

## Key Features

| Feature | Description | Implementation |
|---------|-------------|----------------|
| **Multi-OCR Engine Support** | Combines Windows OCR, Tesseract 5.2, and EasyOCR with ML-based quality scoring | Uses machine learning to select best OCR result |
| **Multiple Translation Services** | DeepL, Google Translate, Yandex Translate, Naver Papago | Load-balanced with proxy pool support |
| **Game-Oriented Design** | Real-time translation with low latency optimizations | Designed for windowed/borderless game modes |
| **Language Support** | 5 recognition languages, 34+ translation languages | Comprehensive language configuration system |
| **Text-to-Speech** | Windows TTS and Silero TTS integration | Audio output for translated text |
| **Input Methods** | Hotkeys, gamepad support, mouse interactions | Global hotkey system with customization |

**Sources:** [README.md:30-51](), [docs/README-RU.md:28-47]()

## System Requirements

### Minimal Requirements (Windows OCR/Tesseract)
- Windows 10 version 2004 (build 19041) or later, or Windows 11
- DirectX 11 compatible GPU
- 2 GB RAM

### Enhanced Requirements (EasyOCR)
- NVIDIA GPU with CUDA SDK 11.8 support (GTX 750, 8xxM, 9xx series or newer)
- 8 GB RAM
- At least 5 GB free storage space

**Sources:** [README.md:53-63](), [docs/README-RU.md:49-59]()

## High-Level System Architecture

The following diagram shows the main system components and their relationships using actual code entities:

```mermaid
graph TB
    subgraph "Application Layer"
        App["App.xaml.cs<br/>Entry Point & DI Container"]
        MainWindow["MainWindow<br/>Hidden Shell"]
    end
    
    subgraph "UI Components"
        ChatWindowView["ChatWindowView<br/>Translation Display"]
        SettingsView["SettingsView<br/>Configuration Panel"] 
        SelectionAreaWindow["SelectionAreaWindow<br/>Area Selection Overlay"]
        SystemTray["System Tray<br/>Always Available Controls"]
    end
    
    subgraph "ViewModels (MVVM)"
        ChatWindowViewModel["ChatWindowViewModel<br/>Main UI Coordinator"]
        SettingsViewModel["Settings ViewModels<br/>Configuration Management"]
    end
    
    subgraph "Core Services"
        TranslationProcessingService["TranslationProcessingService<br/>Main Pipeline Coordinator"]
        LanguageService["LanguageService<br/>Language Management"]
        HotKeyService["HotKeyService<br/>Global Input Handling"]
    end
    
    subgraph "Processing Pipeline"
        ScreenCapturer["Screen Capturer<br/>DirectX/GDI+ Implementation"]
        TextDetectionProvider["TextDetectionProvider<br/>OCR Engine Coordination"]
        MLTextScorer["ML Text Scorer<br/>Quality Assessment"]
        TranslationService["Translation Service<br/>Multi-Provider Manager"]
        TTSService["TTS Service<br/>Audio Output"]
    end
    
    subgraph "Configuration System"
        LanguageDescriptorFactory["LanguageDescriptorFactory<br/>Language Definitions"]
        TranslationConfiguration["TranslationConfiguration<br/>Service Settings"]
        OCRConfiguration["OCRConfiguration<br/>Engine Settings"]
        TTSConfiguration["TTSConfiguration<br/>Audio Settings"]
    end
    
    App --> ChatWindowViewModel
    App --> SettingsViewModel
    ChatWindowViewModel --> TranslationProcessingService
    TranslationProcessingService --> ScreenCapturer
    TranslationProcessingService --> TextDetectionProvider
    TranslationProcessingService --> MLTextScorer
    TranslationProcessingService --> TranslationService
    TranslationProcessingService --> TTSService
    
    LanguageDescriptorFactory --> LanguageService
    LanguageService --> TranslationProcessingService
    
    HotKeyService --> ChatWindowViewModel
    
    ChatWindowViewModel --> ChatWindowView
    SettingsViewModel --> SettingsView
    ChatWindowViewModel --> SelectionAreaWindow
    
    TranslationConfiguration --> TranslationService
    OCRConfiguration --> TextDetectionProvider
    TTSConfiguration --> TTSService
```

**Sources:** Based on system architecture diagrams and [README.md:30-51]()

## Core Translation Processing Pipeline

This diagram illustrates the main processing flow from user input to translation output using concrete code components:

```mermaid
graph LR
    subgraph "Input Stage"
        UserInput["User Input<br/>Hotkey/Mouse/Gamepad"]
        HotKeyService["HotKeyService<br/>Global Input Handler"]
    end
    
    subgraph "Capture Stage"
        SelectionAreaWindow["SelectionAreaWindow<br/>Area Definition"]
        ScreenCapturer["ScreenCapturer<br/>DirectX Implementation"]
        ImageData["byte[] Image Data"]
    end
    
    subgraph "OCR Processing"
        TextDetectionProvider["TextDetectionProvider<br/>Parallel OCR Manager"]
        WindowsOCR["WindowsOCREngine"]
        TesseractOCR["TesseractOCREngine"] 
        EasyOCR["EasyOCREngine"]
    end
    
    subgraph "Quality Assessment"
        MLTextScorer["MLTextScorer<br/>Result Quality Evaluation"]
        BestResult["Best OCR Result<br/>Selection Algorithm"]
        ResultCache["Translation Cache<br/>Duplicate Prevention"]
    end
    
    subgraph "Translation"
        TranslationService["TranslationService<br/>Load Balancer"]
        DeepLTranslator["DeepLTranslator"]
        GoogleTranslator["GoogleTranslator"]
        YandexTranslator["YandexTranslator"]
        PapagoTranslator["PapagoTranslator"]
    end
    
    subgraph "Output"
        ChatWindowView["ChatWindowView<br/>Translation Display"]
        TTSService["TTSService<br/>Audio Output"]
        NotificationService["System Notifications"]
    end
    
    UserInput --> HotKeyService
    HotKeyService --> SelectionAreaWindow
    SelectionAreaWindow --> ScreenCapturer
    ScreenCapturer --> ImageData
    ImageData --> TextDetectionProvider
    
    TextDetectionProvider --> WindowsOCR
    TextDetectionProvider --> TesseractOCR
    TextDetectionProvider --> EasyOCR
    
    WindowsOCR --> MLTextScorer
    TesseractOCR --> MLTextScorer
    EasyOCR --> MLTextScorer
    
    MLTextScorer --> BestResult
    BestResult --> ResultCache
    ResultCache --> TranslationService
    
    TranslationService --> DeepLTranslator
    TranslationService --> GoogleTranslator
    TranslationService --> YandexTranslator
    TranslationService --> PapagoTranslator
    
    DeepLTranslator --> ChatWindowView
    GoogleTranslator --> ChatWindowView
    YandexTranslator --> ChatWindowView
    PapagoTranslator --> ChatWindowView
    
    ChatWindowView --> TTSService
    ChatWindowView --> NotificationService
```

**Sources:** [src/Translumo.Translation/Papago/PapagoTranslator.cs:1-78](), processing pipeline diagrams

## Technology Stack

### Core Framework
- **.NET 8** - Primary application framework
- **WPF (XAML)** - User interface framework with Material Design
- **MVVM Pattern** - UI architecture pattern

### OCR Engines
- **Windows OCR** - Built-in Windows 10/11 OCR (recommended)
- **Tesseract 5.2** - Open-source OCR engine (legacy)
- **EasyOCR** - Python-based OCR with PyTorch (legacy)

### Translation Services
- **DeepL API** - Premium translation service (recommended)
- **Google Translate** - Google's translation API
- **Yandex Translate** - Yandex translation service  
- **Naver Papago** - Korean-focused translation service

### Text-to-Speech
- **Windows TTS** - Built-in Windows speech synthesis
- **Silero TTS** - Neural text-to-speech models

**Sources:** [README.md:45-47](), [docs/README-RU.md:41-43](), [.github/workflows/PR.check.yml:1-30]()

## Build and Development

The project requires Visual Studio 2022 and .NET 8 SDK. During build, the `binaries_extract.bat` script automatically downloads required models and Python binaries (~400 MB) to the output directory.

**Sources:** [README.md:110-120](), [docs/README-RU.md:105-115]()

## Related Documentation

- **[Architecture](#2)** - Detailed system architecture and design patterns
- **[Core Components](#3)** - OCR engines, translation services, and TTS systems  
- **[User Interface Components](#4)** - XAML views, ViewModels, and UI interactions
- **[Input Systems](#5)** - Hotkey management and gamepad support
- **[Project Structure and Dependencies](#6)** - Solution organization and external libraries
- **[Localization and Internationalization](#7)** - Multi-language UI support

**Sources:** Table of contents structure

---

# Page: System Requirements and Installation

# System Requirements and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [binaries_extract.bat](binaries_extract.bat)

</details>



This document covers the system requirements, installation process, and binary management system for Translumo. It explains hardware and software prerequisites, the automated dependency management system, and storage requirements for different OCR engine configurations.

For information about configuring languages and OCR engines after installation, see [Language System](#2.2). For details about the individual OCR engines and their capabilities, see [OCR Engines](#3.1).

## System Requirements

Translumo has different system requirements depending on which OCR engines you plan to use. The application supports three OCR engines with varying resource requirements.

### Windows OCR and Tesseract Requirements

| Component | Requirement |
|-----------|-------------|
| **Operating System** | Windows 10 version 2004 (build 19041) or later, or Windows 11 |
| **Graphics** | DirectX 11 compatible GPU |
| **Memory** | 2 GB RAM minimum |
| **Storage** | ~1 GB for base installation |
| **Framework** | .NET 8 Runtime (included with installer) |

### EasyOCR Additional Requirements

EasyOCR requires significantly more resources due to its Python runtime and PyTorch dependencies:

| Component | Requirement |
|-----------|-------------|
| **Graphics** | NVIDIA GPU with CUDA SDK 11.8 support (GTX 750, 8xxM, 9xx series or newer) |
| **Memory** | 8 GB RAM minimum |
| **Storage** | Additional 5 GB free space for Python runtime and models |
| **Dependencies** | Python 3.x runtime with PyTorch and EasyOCR packages |

**Note**: EasyOCR is considered legacy and not recommended for new installations due to performance and reliability issues.

*Sources: [README.md:53-64]()*

## Installation Process

### Standard Installation

The standard installation process is straightforward:

1. Download the latest release archive from the GitHub releases page
2. Extract the ZIP file to your desired installation directory  
3. Run `Translumo.exe` to start the application

The current stable version is available as a direct download:
- **Latest Version**: Translumo_1.0.2.zip
- **Download Size**: ~50-100 MB (base application)
- **Total Size After Installation**: 1-6 GB (depending on OCR engines)

```mermaid
graph TD
    Download["Download Translumo_1.0.2.zip"]
    Extract["Extract ZIP Archive"]
    FirstRun["First Run: Translumo.exe"]
    AutoDownload["Automatic Binary Download"]
    Ready["Application Ready"]
    
    Download --> Extract
    Extract --> FirstRun
    FirstRun --> AutoDownload
    AutoDownload --> Ready
    
    AutoDownload --> PythonRuntime["Python Runtime (~200 MB)"]
    AutoDownload --> OCRModels["OCR Models (~100-500 MB)"]
    AutoDownload --> TessData["Tesseract Data (~50 MB)"]
    AutoDownload --> MLModels["ML Prediction Models (~10 MB)"]
```

*Sources: [README.md:22-29](), [binaries_extract.bat:1-57]()*

## Binary Management System

Translumo uses an automated binary management system to handle external dependencies. The system is implemented through the `binaries_extract.bat` script that runs during the build process and first application startup.

### Binary Download and Extraction Flow

```mermaid
graph TB
    BuildTrigger["Build Process Triggered"]
    CheckFolders["Check Target Folders Exist"]
    FoldersExist{"All Folders\nExist?"}
    SkipExtraction["Skip: Extraction Not Needed"]
    
    CheckZip["Check components.zip"]
    ZipExists{"ZIP File\nExists?"}
    DownloadZip["Download from GitHub Releases"]
    ExtractZip["Extract components.zip"]
    CopyBinaries["Copy Binaries to Target Locations"]
    Complete["Binary Setup Complete"]
    
    BuildTrigger --> CheckFolders
    CheckFolders --> FoldersExist
    FoldersExist -->|Yes| SkipExtraction
    FoldersExist -->|No| CheckZip
    CheckZip --> ZipExists
    ZipExists -->|Yes| ExtractZip
    ZipExists -->|No| DownloadZip
    DownloadZip --> ExtractZip
    ExtractZip --> CopyBinaries
    CopyBinaries --> Complete
```

### Binary Extraction Configuration

The `binaries_extract.bat` script manages four main binary categories:

| Target Path | Source | Purpose |
|-------------|---------|---------|
| `python\` | `ext_components\python` | Python 3.x runtime for EasyOCR |
| `models\easyocr\` | `ext_components\models\easyocr` | EasyOCR language models |
| `models\tessdata\` | `ext_components\models\tessdata` | Tesseract OCR language data |
| `models\prediction\` | `ext_components\models\prediction` | ML text quality scoring models |

The system downloads a single components archive from GitHub releases:
- **Download URL**: `https://github.com/ramjke/Translumo/releases/download/v.0.8.5/_components_v.1.0.0.zip`
- **Extracted Size**: ~400 MB total
- **Cache Location**: `ext_components\` directory (excluded from version control)

*Sources: [binaries_extract.bat:5-18](), [binaries_extract.bat:46-54](), [.gitignore:7-8]()*

### Installation Folder Structure

After successful binary extraction, the application directory contains:

```
Translumo/
├── Translumo.exe                 # Main application executable
├── *.dll                         # Application dependencies
├── python/                       # Python runtime (for EasyOCR)
│   ├── python.exe
│   ├── Lib/
│   └── Scripts/
├── models/
│   ├── easyocr/                  # EasyOCR language models
│   │   ├── english_g2.pth
│   │   ├── japanese_g2.pth
│   │   └── [other language models]
│   ├── tessdata/                 # Tesseract language data
│   │   ├── eng.traineddata
│   │   ├── jpn.traineddata
│   │   └── [other .traineddata files]
│   └── prediction/               # ML scoring models
│       └── text_quality_model.onnx
└── ext_components/               # Temporary extraction cache
    └── [extracted files]
```

## Build Requirements

For developers building Translumo from source:

### Development Environment

| Requirement | Version |
|-------------|---------|
| **IDE** | Visual Studio 2022 |
| **Framework** | .NET 8 SDK |
| **Build Tools** | MSBuild (included with VS) |
| **Git** | Any recent version |

### Build Process

The build process automatically handles binary dependencies:

1. Clone the repository (master branch corresponds to latest release)
2. Open the solution in Visual Studio 2022
3. Build the solution - this triggers `binaries_extract.bat`
4. The script downloads and extracts ~400 MB of external components
5. Binaries are copied to the output directory automatically

```bash
git clone https://github.com/ramjke/Translumo.git
# Open Translumo.sln in Visual Studio
# Build -> Build Solution (triggers binary extraction)
```

**Important**: The application path must contain only Latin letters to avoid issues with TesseractOCREngine path handling.

*Sources: [README.md:110-121](), [README.md:107-109]()*

## Storage and Performance Considerations

### Disk Space Requirements by Configuration

| Configuration | Base App | Additional Components | Total |
|---------------|----------|--------------------|-------|
| **Windows OCR Only** | ~100 MB | ~50 MB (Tesseract data) | ~150 MB |
| **+ Tesseract** | ~100 MB | ~100 MB (Tesseract + ML models) | ~200 MB |
| **+ EasyOCR** | ~100 MB | ~5 GB (Python + PyTorch + models) | ~5.1 GB |

### Network Requirements

- Initial download: 50-100 MB for application
- Binary components: ~400 MB download (extracts to ~5 GB)
- Translation APIs: Internet connection required for all translation services
- Optional: VPN connection may be required for EasyOCR package downloads in some regions

*Sources: [README.md:58-64](), [README.md:101-102](), [binaries_extract.bat:19]()*

---

# Page: Architecture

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

# Page: Core Processing Pipeline

# Core Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo.Processing/TextProcessing/TextDetectionResult.cs](src/Translumo.Processing/TextProcessing/TextDetectionResult.cs)
- [src/Translumo.Processing/TextProcessing/TextResultCacheService.cs](src/Translumo.Processing/TextProcessing/TextResultCacheService.cs)
- [src/Translumo.Processing/TranslationProcessingService.cs](src/Translumo.Processing/TranslationProcessingService.cs)
- [src/Translumo.Translation/BaseTranslator.cs](src/Translumo.Translation/BaseTranslator.cs)
- [src/Translumo.Utils/Extensions/StringExtensions.cs](src/Translumo.Utils/Extensions/StringExtensions.cs)
- [src/Translumo.Utils/Http/HttpReader.cs](src/Translumo.Utils/Http/HttpReader.cs)

</details>



## Purpose and Scope

This document covers the core translation processing pipeline that orchestrates the entire workflow from screen capture through OCR text detection, translation, and output delivery. The pipeline is implemented primarily in the `TranslationProcessingService` class and handles real-time continuous processing as well as one-time translation requests.

For information about individual OCR engines, see [OCR Engines](#3.1). For translation service implementations, see [Translation Services](#3.2). For TTS output handling, see [Text-to-Speech System](#3.3).

## Pipeline Overview

The core processing pipeline follows a multi-stage architecture with parallel OCR processing, machine learning-based result selection, caching, and asynchronous translation delivery.

```mermaid
flowchart TB
    subgraph Input["Input Stage"]
        StartProc["StartProcessing()"]
        ProcessOnce["ProcessOnce(RectangleF)"]
    end
    
    subgraph Capture["Screen Capture Stage"]
        CapturerFactory["ICapturerFactory"]
        ScreenCapturer["IScreenCapturer"]
        Screenshot["byte[] screenshot"]
    end
    
    subgraph OCR["OCR Processing Stage"]
        TextProvider["TextDetectionProvider"]
        PrimaryOCR["Primary OCR Engine"]
        OtherOCR["Other OCR Engines[]"]
        ParallelTasks["Task<TextDetectionResult>[]"]
    end
    
    subgraph Selection["Result Selection Stage"]
        BestResult["GetBestDetectionResult()"]
        ValidityCheck["ValidityScore > MIN_SCORE_THRESHOLD"]
        MLScoring["Machine Learning Scoring"]
    end
    
    subgraph Cache["Caching Stage"]
        CacheService["TextResultCacheService"]
        SimilarityCheck["Text Similarity Analysis"]
        CacheHit["Cache Hit/Miss Decision"]
    end
    
    subgraph Translation["Translation Stage"]
        TranslatorFactory["TranslatorFactory"]
        Translator["ITranslator"]
        TranslateAsync["TranslateTextAsync()"]
    end
    
    subgraph Output["Output Stage"]
        ChatMediator["IChatTextMediator"]
        TTSEngine["ITTSEngine"]
        DisplayText["SendText()"]
        SpeechOutput["SpeechText()"]
    end
    
    StartProc --> CapturerFactory
    ProcessOnce --> CapturerFactory
    CapturerFactory --> ScreenCapturer
    ScreenCapturer --> Screenshot
    Screenshot --> TextProvider
    
    TextProvider --> PrimaryOCR
    TextProvider --> OtherOCR
    PrimaryOCR --> ParallelTasks
    OtherOCR --> ParallelTasks
    
    ParallelTasks --> BestResult
    BestResult --> ValidityCheck
    ValidityCheck --> MLScoring
    
    MLScoring --> CacheService
    CacheService --> SimilarityCheck
    SimilarityCheck --> CacheHit
    
    CacheHit -->|Cache Miss| TranslatorFactory
    CacheHit -->|Cache Hit| ChatMediator
    TranslatorFactory --> Translator
    Translator --> TranslateAsync
    
    TranslateAsync --> ChatMediator
    ChatMediator --> DisplayText
    DisplayText --> TTSEngine
    TTSEngine --> SpeechOutput
```

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:26-442]()

## Processing Service Architecture

The `TranslationProcessingService` serves as the central orchestrator for the entire translation pipeline, managing dependencies and coordinating between different processing stages.

### Core Dependencies

| Component | Type | Purpose |
|-----------|------|---------|
| `_capturerFactory` | `ICapturerFactory` | Creates screen capture instances |
| `_chatTextMediator` | `IChatTextMediator` | Handles text output to UI |
| `_enginesFactory` | `OcrEnginesFactory` | Manages OCR engine instances |
| `_translatorFactory` | `TranslatorFactory` | Creates translation service instances |
| `_textProvider` | `TextDetectionProvider` | Coordinates OCR processing |
| `_textResultCacheService` | `TextResultCacheService` | Manages result caching |

### Service Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialized : Constructor
    Initialized --> Started : StartProcessing()
    Started --> Processing : TranslateInternal()
    Processing --> Processing : Continuous Loop
    Processing --> Stopped : StopProcessing()
    Stopped --> [*]
    
    Initialized --> OneTime : ProcessOnce()
    OneTime --> Initialized : TranslateOnceInternal()
    
    Processing --> Error : Exception Handling
    Error --> Processing : Retry Logic
    Error --> Stopped : Fatal Error
```

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:83-119](), [src/Translumo.Processing/TranslationProcessingService.cs:103-112]()

## OCR Processing and Result Selection

The pipeline implements a sophisticated multi-engine OCR approach with machine learning-based result selection to maximize text detection accuracy.

### Primary vs Secondary OCR Strategy

The system employs a tiered OCR processing strategy:

1. **Primary OCR Engine**: Determined by highest `PrimaryPriority` value
2. **Secondary OCR Engines**: All other configured engines
3. **Parallel Execution**: Secondary engines run asynchronously while primary processes immediately

```mermaid
flowchart LR
    subgraph OCREngines["OCR Engine Pool"]
        Primary["Primary OCR<br/>(Highest Priority)"]
        Secondary1["Secondary OCR 1"]
        Secondary2["Secondary OCR 2"]
        SecondaryN["Secondary OCR N"]
    end
    
    subgraph Processing["Processing Strategy"]
        Screenshot["Screenshot Data"]
        PrimaryTask["Primary Detection<br/>(Immediate)"]
        SecondaryTasks["Secondary Tasks<br/>(Parallel Array)"]
        TaskWait["Task.WaitAll()"]
    end
    
    subgraph Selection["Result Selection"]
        BestResult["GetBestDetectionResult()"]
        Consensus["Consensus Check<br/>(≥3 same results)"]
        MaxScore["Highest ValidityScore"]
        FinalResult["Selected Result"]
    end
    
    Primary --> PrimaryTask
    Secondary1 --> SecondaryTasks
    Secondary2 --> SecondaryTasks
    SecondaryN --> SecondaryTasks
    
    Screenshot --> PrimaryTask
    Screenshot --> SecondaryTasks
    
    PrimaryTask --> TaskWait
    SecondaryTasks --> TaskWait
    TaskWait --> BestResult
    
    BestResult --> Consensus
    Consensus -->|Found| FinalResult
    Consensus -->|Not Found| MaxScore
    MaxScore --> FinalResult
```

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:126-127](), [src/Translumo.Processing/TranslationProcessingService.cs:222-232]()

### Best Result Selection Algorithm

The `GetBestDetectionResult` method implements a sophisticated selection algorithm that prioritizes consensus among OCR engines:

**Selection Criteria (in order of priority):**
1. **Consensus Priority**: If ≥3 engines return identical `ValidatedText`, select the one with highest `Confidence`
2. **Maximum Score**: Otherwise, select result with highest `ValidityScore`
3. **Engine Confidence**: Break ties using engine-specific confidence values

**Minimum Quality Threshold**: Results must exceed `MIN_SCORE_THRESHOLD = 2.1f` to be processed

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:54](), [src/Translumo.Processing/TranslationProcessingService.cs:360-392]()

## Caching and Performance Optimization

The `TextResultCacheService` implements a multi-layered caching strategy to prevent redundant processing and improve performance.

### Cache Architecture

```mermaid
flowchart TD
    subgraph CacheTypes["Cache Types"]
        TextCache["Text Cache<br/>LimitedDictionary<string, float>"]
        TransCache["Translation Cache<br/>LimitedQueue<(string, Guid)>"]
        IterCache["Iteration Cache<br/>List<KeyValuePair>"]
    end
    
    subgraph SimilarityEngine["Similarity Analysis"]
        JaroAlg["Jaro Similarity<br/>Algorithm"]
        DiceAlg["Dice Coefficient<br/>Algorithm"]
        CombinedScore["Combined Similarity Score"]
    end
    
    subgraph Thresholds["Similarity Thresholds"]
        Standard["Standard: 0.65"]
        Asian["Asian Languages: 0.55"]  
        Upper["Upper Bound: 0.9"]
        Translation["Translation: 0.955"]
    end
    
    TextCache --> SimilarityEngine
    TransCache --> SimilarityEngine
    SimilarityEngine --> JaroAlg
    SimilarityEngine --> DiceAlg
    JaroAlg --> CombinedScore
    DiceAlg --> CombinedScore
    
    CombinedScore --> Standard
    CombinedScore --> Asian
    CombinedScore --> Upper
    CombinedScore --> Translation
```

### Cache Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `CacheCapacity` | 20 | Maximum cached text entries |
| `CacheLifeTimeMs` | 3000ms | Time before cache expires |
| `SIMILARITY_THRESHOLD` | 0.65 | Standard similarity threshold |
| `LOWER_SIMILARITY_THRESHOLD` | 0.55 | Asian language threshold |
| `TRANSLATED_SIMILARITY_THRESHOLD` | 0.955 | Translation cache threshold |

### Sequential Text Handling

The system includes special logic for handling sequential text (like scrolling content):

- **Detection**: Text length difference > `SEQUENTIAL_DIFF_LETTERS = 3`
- **Processing**: Bypasses normal caching for incremental content
- **Timing**: Uses longer iteration delays (`620ms`) for sequential processing

Sources: [src/Translumo.Processing/TextResultCacheService.cs:9-183](), [src/Translumo.Processing/TranslationProcessingService.cs:214-217]()

## Translation Processing and Output

### Asynchronous Translation Pipeline

The translation stage operates asynchronously with configurable concurrency limits and retry mechanisms:

```mermaid
sequenceDiagram
    participant TPS as TranslationProcessingService
    participant TF as TranslatorFactory  
    participant T as ITranslator
    participant CM as IChatTextMediator
    participant TTS as ITTSEngine
    
    TPS->>+TF: CreateTranslator(config)
    TF-->>-TPS: ITranslator instance
    
    Note over TPS: MAX_TRANSLATE_TASK_POOL = 4
    
    TPS->>+TPS: TranslateTextAsync(text, iterationId)
    TPS->>+T: TranslateTextAsync(text)
    T-->>-TPS: translation result
    
    TPS->>TPS: Check translation cache
    alt Not cached
        TPS->>+CM: SendText(translation, true)
        TPS->>+TTS: SpeechText(translation)
        TPS->>TPS: Update _lastTranslatedTextTicks
    end
```

### Task Pool Management

The system maintains a controlled pool of active translation tasks:
- **Maximum Concurrent Tasks**: `MAX_TRANSLATE_TASK_POOL = 4`
- **Task Cleanup**: Completed tasks are automatically removed from the active pool
- **Error Propagation**: Faulted tasks trigger exception handling in the main loop

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:123](), [src/Translumo.Processing/TranslationProcessingService.cs:331-340](), [src/Translumo.Processing/TranslationProcessingService.cs:189-199]()

## Error Handling and Resilience

The pipeline implements comprehensive error handling with specific recovery strategies for different failure types:

### Exception Hierarchy

| Exception Type | Recovery Strategy | User Notification |
|----------------|------------------|-------------------|
| `CaptureException` | Recreate capturer instance | Screen capture failure message |
| `TranslationException` | Retry with different translator | Service-specific error message |
| `TextDetectionException` | Continue with other OCR engines | OCR engine failure notification |
| `AggregateException` | Handle inner exceptions | Specific error context |

### Adaptive Timing Strategy

The system uses dynamic iteration delays based on processing results:

```mermaid
flowchart TD
    IterationType{"Last Iteration Type"}
    SequentialCheck{"Sequential Text?"}
    
    IterationType -->|"IterationType.Full"| FullDelay["320ms delay"]
    IterationType -->|"IterationType.Short"| ShortDelay["115ms delay"] 
    IterationType -->|"IterationType.None"| NoDelay["0ms delay"]
    
    SequentialCheck -->|"Yes"| SeqDelay["620ms delay"]
    SequentialCheck -->|"No"| IterationType
    
    FullDelay --> Continue["Continue Processing"]
    ShortDelay --> Continue
    NoDelay --> Continue
    SeqDelay --> Continue
```

### Capturer Recovery Logic

When screen capture fails, the system implements automatic recovery:
1. **Error Detection**: `CaptureException` caught in main loop
2. **Resource Cleanup**: Dispose existing capturer instance
3. **Reinitialization**: Create new capturer via `CapturerEnsureInitialized()`
4. **Continuation**: Resume normal processing if recovery succeeds

Sources: [src/Translumo.Processing/TranslationProcessingService.cs:251-279](), [src/Translumo.Processing/TranslationProcessingService.cs:342-358](), [src/Translumo.Processing/TranslationProcessingService.cs:157-171]()

---

# Page: Language System

# Language System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs](src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs)
- [src/Translumo.Infrastructure/Language/Languages.cs](src/Translumo.Infrastructure/Language/Languages.cs)
- [src/Translumo/Dialog/Stages/StagesFactory.cs](src/Translumo/Dialog/Stages/StagesFactory.cs)
- [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs)

</details>



## Purpose and Scope

The Language System provides comprehensive language configuration and management for Translumo's OCR, translation, and text-to-speech capabilities. It defines language-specific properties, handles dynamic installation of language packs, and provides UI for language configuration. The system supports both full OCR-capable languages and translation-only languages, with automatic detection and installation of missing dependencies.

For information about the core translation processing pipeline, see [Core Processing Pipeline](#2.1). For details about individual OCR engines, see [OCR Engines](#3.1).

## Core Language Architecture

The language system is built around a centralized factory pattern that provides language descriptors containing all necessary configuration for each supported language across different subsystems.

```mermaid
graph TB
    subgraph "Language Core"
        LDF["LanguageDescriptorFactory"]
        LD["LanguageDescriptor[]"]
        LE["Languages enum"]
    end
    
    subgraph "Language Configuration"
        WOCR["Windows OCR Config"]
        TOCR["Tesseract Config"] 
        EOCR["EasyOCR Config"]
        TTS["TTS Config"]
        TRANS["Translation Config"]
        TP["Text Processing Rules"]
    end
    
    subgraph "UI Management"
        LSVM["LanguagesSettingsViewModel"]
        DS["DialogService"]
        SF["StagesFactory"]
    end
    
    subgraph "Installation System"
        WOCRStages["Windows OCR Stages"]
        TTSStages["Windows TTS Stages"] 
        PyStages["Python Module Stages"]
    end
    
    LDF --> LD
    LD --> LE
    
    LD --> WOCR
    LD --> TOCR
    LD --> EOCR
    LD --> TTS
    LD --> TRANS
    LD --> TP
    
    LSVM --> DS
    LSVM --> SF
    SF --> WOCRStages
    SF --> TTSStages
    SF --> PyStages
    
    LSVM --> LD
```

**Sources:** [src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs:5-76](), [src/Translumo.Infrastructure/Language/Languages.cs:4-43](), [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:27-257]()

## Language Descriptors

Each language is defined by a `LanguageDescriptor` object that contains configuration for all subsystems. The system supports two types of languages: full OCR-capable languages and translation-only languages.

### Full OCR-Capable Languages

Five languages support complete OCR functionality with detailed configuration:

| Language | Windows Code | EasyOCR Code | Tesseract Code | ISO Code | Unicode Blocks | Text Processing |
|----------|--------------|--------------|----------------|----------|----------------|----------------|
| English | en-US | en | eng | en | IsBasicLatin | Standard punctuation |
| Russian | ru-RU | ru | rus | ru | IsCyrillic | Standard punctuation |
| Chinese | zh-CN | ch_sim | chi_sim | zh | IsCJKUnifiedIdeographs | Tokenization + spacing |
| Japanese | ja-JP | ja | jpn | ja | IsHiragana, IsKatakana | Tokenization + spacing |
| Korean | ko-KR | ko | kor | ko | IsHangulJamo, IsHangulSyllables | Tokenization only |

**Sources:** [src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs:11-43]()

### Translation-Only Languages

Twenty-eight additional languages support translation services only, defined with minimal configuration containing `Code`, `IsoCode`, and `TranslationOnly = true`.

**Sources:** [src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs:44-74]()

### Text Processing Configuration

Language descriptors include text processing rules that affect how text is handled after OCR:

```mermaid
graph LR
    subgraph "Text Processing Rules"
        UEP["UseEndPunctuation"]
        UWT["UseWordTokenizer"] 
        USR["UseSpaceRemover"]
        Asian["Asian flag"]
        Blocks["SupportedNamedBlocks"]
    end
    
    subgraph "Western Languages"
        WL["English, Russian"]
        WL --> UEP
        WL --> StandardPunct["Standard Punctuation"]
    end
    
    subgraph "Asian Languages"  
        AL["Chinese, Japanese, Korean"]
        AL --> Asian
        AL --> UWT
        AL --> Blocks
        Chinese --> USR
        Japanese --> USR
    end
    
    subgraph "Unicode Validation"
        Blocks --> CharValidation["Character Validation"]
        CharValidation --> OCRFilter["OCR Result Filtering"]
    end
```

**Sources:** [src/Translumo.Infrastructure/Language/LanguageDescriptorFactory.cs:15-42]()

## Language Installation System

The system automatically detects missing language dependencies and guides users through installation workflows using a staged interaction pattern.

### Installation Workflow Architecture

```mermaid
graph TB
    subgraph "Language Change Trigger"
        UI["User Selects Language"]
        LSVM["LanguagesSettingsViewModel"]
    end
    
    subgraph "Stage Factory"
        SF["StagesFactory"]
        BaseStage["CreateLanguageChangeStages"]
        WOCRCheck["CreateWindowsOcrCheckingStages"]
        TTSCheck["CreateWindowsTtsCheckingStages"]
        PyCheck["CreateEasyOcrCheckingStages"]
    end
    
    subgraph "Installation Stages"
        ConditionalStage["ConditionalInteractionStage"]
        DialogStage["DialogQuestionInteractionStage"]
        ActionStage["ActionInteractionStage"]
        ExceptionStage["ExceptionInteractionStage"]
    end
    
    subgraph "System Integration"
        WinOCR["WindowsOCRHelper"]
        WinTTS["WindowsTTSHelper"] 
        Python["PythonProvider"]
    end
    
    UI --> LSVM
    LSVM --> SF
    SF --> BaseStage
    SF --> WOCRCheck
    SF --> TTSCheck
    SF --> PyCheck
    
    BaseStage --> ConditionalStage
    WOCRCheck --> ConditionalStage
    TTSCheck --> ConditionalStage
    PyCheck --> ConditionalStage
    
    ConditionalStage --> DialogStage
    DialogStage --> ActionStage
    ActionStage --> ExceptionStage
    
    WOCRCheck --> WinOCR
    TTSCheck --> WinTTS
    PyCheck --> Python
```

**Sources:** [src/Translumo/Dialog/Stages/StagesFactory.cs:9-161](), [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:155-229]()

### Windows OCR Language Pack Installation

When a user selects a source language that requires Windows OCR, the system checks for the language pack and guides installation:

1. **Capability Check**: `WindowsOCRHelper.IsLanguageOcrCapabilityInstalled(languageCode)`
2. **User Confirmation**: Dialog asking to install language pack
3. **Installation**: `WindowsOCRHelper.InstallOcrLanguageCapatibility(languageCode)`
4. **Restart Notification**: Informs user that restart may be required

**Sources:** [src/Translumo/Dialog/Stages/StagesFactory.cs:21-56]()

### Windows TTS Language Pack Installation

Similar workflow for TTS language packs when users change target language or TTS engine:

1. **TTS Capability Check**: `WindowsTTSHelper.IsLanguageTTSCapabilityInstalled(languageCode)`
2. **Installation Workflow**: Parallel to OCR installation with TTS-specific helpers
3. **Configuration Update**: Updates `TtsSettings.InstalledWinTtsLanguages`

**Sources:** [src/Translumo/Dialog/Stages/StagesFactory.cs:58-93](), [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:206-216]()

### Python Module Installation

For EasyOCR functionality, the system manages Python dependencies:

- **Required Modules**: `easyocr==1.6.2`, `torch`, `torchvision`, `Pillow==9.5.0`
- **PyTorch Installation**: Uses CUDA 11.8 index URL for GPU acceleration
- **Sequential Installation**: Installs PyTorch first, then EasyOCR, then Pillow

**Sources:** [src/Translumo/Dialog/Stages/StagesFactory.cs:95-116]()

## UI Integration

The language system integrates with the settings UI through `LanguagesSettingsViewModel`, which manages language selection and installation workflows.

### Language Lists and Display

The ViewModel creates two separate language collections:

```mermaid
graph LR
    subgraph "Language Service"
        LS["LanguageService.GetAll()"]
        AllLangs["All Languages"]
    end
    
    subgraph "UI Collections"
        AvailLangs["AvailableLanguages"]
        AvailTransLangs["AvailableTranslationLanguages"]
    end
    
    subgraph "Filtering Logic"
        OCRFilter["!lang.TranslationOnly"]
        AllFilter["All Languages"]
        Sorting["OrderBy DisplayName"]
    end
    
    subgraph "Localization"
        LocalMgr["LocalizationManager"]
        LangKeys["Str.Languages.{language}"]
        DisplayLang["DisplayLanguage objects"]
    end
    
    LS --> AllLangs
    AllLangs --> OCRFilter
    AllLangs --> AllFilter
    
    OCRFilter --> Sorting
    AllFilter --> Sorting
    
    Sorting --> AvailLangs
    Sorting --> AvailTransLangs
    
    LocalMgr --> LangKeys
    LangKeys --> DisplayLang
    DisplayLang --> AvailLangs
    DisplayLang --> AvailTransLangs
```

**Sources:** [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:102-114](), [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:231-241]()

### Language Change Workflows

The ViewModel coordinates language changes through asynchronous workflows:

- **Source Language**: Triggers OCR language pack checking if Windows OCR enabled
- **Target Language**: Updates both translation and TTS configurations, checking TTS capabilities
- **TTS Engine**: Validates language compatibility with selected TTS engine

**Sources:** [src/Translumo/MVVM/ViewModels/LanguagesSettingsViewModel.cs:155-195]()

---

# Page: User Interface Architecture

# User Interface Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo.Utils/Win32Interfaces.cs](src/Translumo.Utils/Win32Interfaces.cs)
- [src/Translumo/Dialog/DialogService.cs](src/Translumo/Dialog/DialogService.cs)
- [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs](src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs)
- [src/Translumo/MVVM/Views/SettingsView.xaml](src/Translumo/MVVM/Views/SettingsView.xaml)
- [src/Translumo/MVVM/Views/SettingsView.xaml.cs](src/Translumo/MVVM/Views/SettingsView.xaml.cs)
- [src/Translumo/Resources/Icons/lookupper.png](src/Translumo/Resources/Icons/lookupper.png)

</details>



This document describes the MVVM-based user interface architecture of Translumo, including the main UI components, window management system, and user interaction patterns. For information about the core processing pipeline that drives the translation functionality, see [Core Processing Pipeline](#2.1). For details about individual UI components and their XAML implementations, see [User Interface Components](#4).

## MVVM Architecture Overview

Translumo implements a clean MVVM (Model-View-ViewModel) pattern using WPF and Material Design components. The architecture separates presentation logic from UI implementation, enabling maintainable and testable code.

### Core MVVM Structure

```mermaid
graph TB
    subgraph "View Layer"
        CWV["ChatWindowView<br/>(Main Translation Display)"]
        SV["SettingsView<br/>(Configuration Window)"]
        SAW["SelectionAreaWindow<br/>(Screen Area Selection)"]
        HSV["HotkeysSettingsView"]
        LSV["LanguagesSettingsView"]
        OSV["OcrSettingsView"]
        ASV["AppearanceSettingsView"]
    end
    
    subgraph "ViewModel Layer"
        CWVM["ChatWindowViewModel<br/>(Main Coordinator)"]
        SVM["SettingsViewModel<br/>(Settings Controller)"]
        HSVM["HotkeysSettingsViewModel"]
        LSVM["LanguagesSettingsViewModel"]
        OSVM["OcrSettingsViewModel"]
        ASVM["AppearanceSettingsViewModel"]
    end
    
    subgraph "Model Layer"
        CWM["ChatWindowModel<br/>(UI State & Data)"]
        TC["TranslationConfiguration"]
        OC["OCRConfiguration"]
        SC["SystemConfiguration"]
    end
    
    subgraph "Services Layer"
        DS["DialogService<br/>(Window Management)"]
        HKS["HotKeysServiceManager"]
        TPS["TranslationProcessingService"]
    end
    
    %% View-ViewModel bindings
    CWV -.->|"Data Binding"| CWVM
    SV -.->|"Data Binding"| SVM
    HSV -.->|"Data Binding"| HSVM
    LSV -.->|"Data Binding"| LSVM
    OSV -.->|"Data Binding"| OSVM
    ASV -.->|"Data Binding"| ASVM
    
    %% ViewModel-Model relationships
    CWVM --> CWM
    CWVM --> DS
    CWVM --> HKS
    SVM --> TC
    SVM --> OC
    SVM --> SC
    SVM --> DS
    
    %% Service integrations
    CWVM --> TPS
    DS --> SVM
    DS --> SAW
```

**Sources:** [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:20-63](), [src/Translumo/MVVM/Views/SettingsView.xaml:1-30](), [src/Translumo/Dialog/DialogService.cs:15-34]()

### ViewModel Responsibilities

The ViewModels handle presentation logic and coordinate between Views and the business layer:

| ViewModel | Primary Responsibilities | Key Dependencies |
|-----------|-------------------------|------------------|
| `ChatWindowViewModel` | Main UI coordination, hotkey handling, translation state management | `ChatWindowModel`, `DialogService`, `HotKeysServiceManager` |
| `SettingsViewModel` | Settings navigation, configuration persistence | Configuration models, sub-ViewModels |
| `LanguagesSettingsViewModel` | Language configuration, OCR/TTS setup | `LanguageDescriptorFactory`, installation services |
| `HotkeysSettingsViewModel` | Hotkey configuration and validation | `HotKeysServiceManager` |

## Core UI Components

### ChatWindowView - Main Translation Interface

The `ChatWindowView` serves as the primary user interface, displaying translated text and system messages. It maintains minimal visual presence while providing essential functionality.

```mermaid
graph TB
    subgraph "ChatWindowView Structure"
        CWV["ChatWindowView<br/>(Main Window)"]
        CWM["ChatWindowModel<br/>(Data & State)"]
        CWVM["ChatWindowViewModel<br/>(Controller)"]
        
        subgraph "UI Elements"
            ChatList["Chat Messages List"]
            StatusBar["Translation Status"]
            TrayIcon["System Tray Integration"]
        end
        
        subgraph "Input Handlers"
            HotKeys["Global HotKeys"]
            MouseEvents["Mouse Interactions"]
            GamepadInput["Gamepad Support"]
        end
        
        subgraph "Services"
            DS["DialogService"]
            HKM["HotKeysServiceManager"]
            TPS["TranslationProcessingService"]
        end
    end
    
    CWVM --> CWM
    CWVM --> DS
    CWVM --> HKM
    CWVM --> TPS
    
    CWV -.->|"Data Binding"| CWVM
    
    HotKeys --> CWVM
    MouseEvents --> CWVM
    GamepadInput --> CWVM
    
    CWVM -->|"Show/Hide"| ChatList
    CWVM -->|"Update"| StatusBar
    CWVM -->|"Control"| TrayIcon
```

**Sources:** [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:42-63](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:65-97]()

### SettingsView - Configuration Interface

The settings window provides comprehensive configuration options through a navigation-based interface using Material Design components.

```mermaid
graph LR
    subgraph "SettingsView Layout"
        Nav["SideNavigation<br/>(mde:SideNavigation)"]
        Content["ContentControl<br/>(Dynamic Content Area)"]
        
        subgraph "Navigation Items"
            AppNav["Appearance Settings"]
            LangNav["Languages Settings"]
            HotNav["Hotkeys Settings"]
            OCRNav["OCR Settings"]
        end
        
        subgraph "Content Views"
            AppView["AppearanceSettingsView"]
            LangView["LanguagesSettingsView"]
            HotView["HotkeysSettingsView"]
            OCRView["OcrSettingsView"]
        end
    end
    
    Nav --> AppNav
    Nav --> LangNav
    Nav --> HotNav
    Nav --> OCRNav
    
    AppNav -.->|"DataTemplate"| AppView
    LangNav -.->|"DataTemplate"| LangView
    HotNav -.->|"DataTemplate"| HotView
    OCRNav -.->|"DataTemplate"| OCRView
    
    Content --> AppView
    Content --> LangView
    Content --> HotView
    Content --> OCRView
```

**Sources:** [src/Translumo/MVVM/Views/SettingsView.xaml:76-90](), [src/Translumo/MVVM/Views/SettingsView.xaml:32-43](), [src/Translumo/MVVM/Views/SettingsView.xaml:146-151]()

## Dialog and Window Management System

The `DialogService` provides centralized window and dialog management, supporting both modal dialogs and non-modal windows with automatic view resolution.

### DialogService Architecture

```mermaid
graph TB
    subgraph "DialogService Core"
        DS["DialogService"]
        OpenWindows["_openedWindows<br/>(ConcurrentDictionary)"]
        ViewResolver["View Resolution<br/>(_viewModelReplaceRegex)"]
    end
    
    subgraph "Window Operations"
        ShowDialog["ShowDialogAsync<TViewModel>()"]
        ShowWindow["ShowWindowAsync<TViewModel>()"]
        CloseWindow["CloseWindow<TViewModel>()"]
        GetHandle["GetWindowHandle<TViewModel>()"]
    end
    
    subgraph "Window Types"
        ModalDialog["Modal Dialogs<br/>(MaterialDesign DialogHost)"]
        Window["Non-Modal Windows<br/>(WPF Windows)"]
        SelectionWindow["SelectionAreaWindow<br/>(Special Dialog)"]
    end
    
    DS --> OpenWindows
    DS --> ViewResolver
    DS --> ShowDialog
    DS --> ShowWindow
    DS --> CloseWindow
    DS --> GetHandle
    
    ShowDialog --> ModalDialog
    ShowWindow --> Window
    ShowWindow --> SelectionWindow
    
    ViewResolver -.->|"ViewModel → View"| Window
    OpenWindows -.->|"Track State"| Window
```

**Sources:** [src/Translumo/Dialog/DialogService.cs:35-62](), [src/Translumo/Dialog/DialogService.cs:64-80](), [src/Translumo/Dialog/DialogService.cs:104-119]()

### Window Lifecycle Management

The dialog service automatically manages window lifecycles and provides type-safe window operations:

```mermaid
sequenceDiagram
    participant CWVM as "ChatWindowViewModel"
    participant DS as "DialogService"
    participant SVM as "SettingsViewModel"
    participant SV as "SettingsView"
    
    CWVM->>DS: ShowWindowAsync<SettingsViewModel>()
    DS->>DS: GetViewByViewModel<Window>()
    DS->>SV: Create SettingsView instance
    DS->>SV: Set DataContext to ViewModel
    DS->>SV: Show()
    DS->>DS: Track in _openedWindows
    
    Note over SV: User interacts with settings
    
    SV->>DS: Window.Closed event
    DS->>DS: Remove from _openedWindows
    DS->>CWVM: onCloseCallback()
```

**Sources:** [src/Translumo/Dialog/DialogService.cs:64-80](), [src/Translumo/Dialog/DialogService.cs:131-141](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:146-160]()

## Material Design Integration

The UI leverages Material Design in XAML (MaterialDesignInXamlToolkit) for consistent styling and modern visual components.

### Key Material Design Components

| Component | Usage | Location |
|-----------|-------|----------|
| `materialDesign:DialogHost` | Modal dialog container | Settings window |
| `mde:SideNavigation` | Settings navigation panel | SettingsView |
| `materialDesign:ColorZone` | Themed background areas | Navigation sections |
| Material Design brushes | Consistent color theming | Throughout UI |

### Theme and Styling System

```mermaid
graph LR
    subgraph "Material Design Resources"
        MDT["MaterialDesignThemes"]
        MDE["MaterialDesignExtensions"]
        Brushes["Theme Brushes<br/>(Primary, Secondary, etc.)"]
    end
    
    subgraph "Custom Resources"
        Converters["Value Converters<br/>(CaseConverter, BoolBrushConverter)"]
        Styles["Custom Styles<br/>(SystemAdditionalButton, etc.)"]
        DataTemplates["DataTemplates<br/>(ViewModel → View mapping)"]
    end
    
    subgraph "UI Components"
        Settings["SettingsView"]
        Chat["ChatWindowView"]
        Dialogs["Dialog Views"]
    end
    
    MDT --> Settings
    MDE --> Settings
    Brushes --> Settings
    Brushes --> Chat
    
    Converters --> Settings
    Styles --> Settings
    DataTemplates --> Settings
```

**Sources:** [src/Translumo/MVVM/Views/SettingsView.xaml:7-13](), [src/Translumo/MVVM/Views/SettingsView.xaml:44-49](), [src/Translumo/MVVM/Views/SettingsView.xaml:78-89]()

## Input System Integration

The UI architecture integrates with multiple input systems through the `ChatWindowViewModel`, which serves as the central coordinator for user interactions.

### Hotkey Integration Pattern

```mermaid
graph TB
    subgraph "Input Sources"
        GlobalHotkeys["Global Hotkeys<br/>(System-wide)"]
        GamepadInput["Gamepad Buttons"]
        MouseActions["Mouse Interactions"]
    end
    
    subgraph "HotKeysServiceManager"
        HKM["HotKeysServiceManager"]
        KeyEvents["Key Event Handlers"]
        Configuration["Hotkey Configuration"]
    end
    
    subgraph "ChatWindowViewModel Handlers"
        SelectArea["HotKeysManagerOnSelectAreaKeyPressed"]
        TranslationState["HotKeysManagerOnTranslationStateKeyPressed"]
        ChatVisibility["HotKeysManagerOnChatVisibilityKeyPressed"]
        SettingsVisibility["HotKeysManagerOnSettingVisibilityKeyPressed"]
        WindowStyle["HotKeysManagerOnWindowStyleChangeKeyPressed"]
    end
    
    subgraph "UI Actions"
        ShowDialog["DialogService.ShowWindowDialog"]
        StartTranslation["Model.StartTranslation()"]
        ToggleVisibility["ChatWindowIsVisible"]
        LockWindow["Win32 Window Style Changes"]
    end
    
    GlobalHotkeys --> HKM
    GamepadInput --> HKM
    MouseActions --> HKM
    
    HKM --> KeyEvents
    KeyEvents --> SelectArea
    KeyEvents --> TranslationState
    KeyEvents --> ChatVisibility
    KeyEvents --> SettingsVisibility
    KeyEvents --> WindowStyle
    
    SelectArea --> ShowDialog
    TranslationState --> StartTranslation
    ChatVisibility --> ToggleVisibility
    SettingsVisibility --> ShowDialog
    WindowStyle --> LockWindow
```

**Sources:** [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:54-61](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:98-107](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:133-144]()

## State Management and Data Flow

The UI architecture maintains clear separation of concerns with unidirectional data flow patterns.

### ChatWindowViewModel State Coordination

The `ChatWindowViewModel` serves as the primary coordinator, managing application state and orchestrating interactions between services:

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Ready: OnLoadedCommand()
    
    state Ready {
        [*] --> TranslationStopped
        TranslationStopped --> TranslationRunning: StartTranslation()
        TranslationRunning --> TranslationStopped: EndTranslation()
        
        TranslationStopped --> SettingsOpen: ShowSettings()
        SettingsOpen --> TranslationStopped: CloseSettings()
        
        TranslationStopped --> AreaSelection: SelectArea()
        AreaSelection --> TranslationStopped: AreaSelected()
    }
    
    Ready --> WindowHidden: HideChat()
    WindowHidden --> Ready: ShowChat()
    
    state "Chat Window Management" as CWM {
        ChatWindowIsVisible --> true
        ChatWindowIsVisible --> false
    }
```

**Sources:** [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:175-184](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:200-213](), [src/Translumo/MVVM/ViewModels/ChatWindowViewModel.cs:162-173]()

The architecture provides a robust foundation for Translumo's user interface, with clear separation of concerns, comprehensive input handling, and maintainable MVVM patterns that support the application's real-time translation capabilities.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo.Infrastructure/Constants/RegexStorage.cs](src/Translumo.Infrastructure/Constants/RegexStorage.cs)
- [src/Translumo.Infrastructure/Language/LanguageDescriptor.cs](src/Translumo.Infrastructure/Language/LanguageDescriptor.cs)
- [src/Translumo.OCR/Translumo.OCR.csproj](src/Translumo.OCR/Translumo.OCR.csproj)
- [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs](src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs)
- [src/Translumo.Processing/Translumo.Processing.csproj](src/Translumo.Processing/Translumo.Processing.csproj)
- [src/Translumo.Translation/Deepl/DeepLRequest.cs](src/Translumo.Translation/Deepl/DeepLRequest.cs)
- [src/Translumo.Translation/Google/GoogleTranslator.cs](src/Translumo.Translation/Google/GoogleTranslator.cs)
- [src/Translumo.Translation/Translumo.Translation.csproj](src/Translumo.Translation/Translumo.Translation.csproj)
- [src/Translumo.Translation/Yandex/YandexTranslator.cs](src/Translumo.Translation/Yandex/YandexTranslator.cs)
- [src/Translumo.Utils/Translumo.Utils.csproj](src/Translumo.Utils/Translumo.Utils.csproj)

</details>



This document provides detailed documentation of the major functional subsystems that power Translumo's translation capabilities. These components form the processing backbone of the application, handling optical character recognition (OCR), translation services, text-to-speech synthesis, and the coordination between them.

For specific implementation details of individual OCR engines, see [OCR Engines](#3.1). For translation service integrations, see [Translation Services](#3.2). For text-to-speech implementation details, see [Text-to-Speech System](#3.3).

## Component Architecture Overview

The core components are organized into distinct subsystems that communicate through well-defined interfaces and dependency injection. Each major subsystem is implemented as a separate project within the solution.

**Core Component Structure**
```mermaid
graph TB
    subgraph "Translumo.Processing"
        TDP["TextDetectionProvider"]
        TPS["TranslationProcessingService"]
        TPC["TextProcessingConfiguration"]
    end
    
    subgraph "Translumo.OCR"
        IOCR["IOCREngine Interface"]
        WinOCR["WindowsOCREngine"]
        TessOCR["TesseractEngine"] 
        EasyOCR["EasyOCREngine"]
        OCRF["OCREngineFactory"]
    end
    
    subgraph "Translumo.Translation"
        BTrans["BaseTranslator<T>"]
        DeepL["DeepLTranslator"]
        Google["GoogleTranslator"]
        Yandex["YandexTranslator"]
        Naver["NaverTranslator"]
        TransF["TranslationServiceFactory"]
    end
    
    subgraph "Translumo.TTS"
        ITTS["ITTSEngine Interface"]
        WinTTS["WindowsTTSEngine"]
        Silero["SileroTTSEngine"]
        TTSF["TTSEngineFactory"]
    end
    
    subgraph "Translumo.Infrastructure"
        LD["LanguageDescriptor"]
        LS["LanguageService"]
        TC["TranslationConfiguration"]
    end
    
    TPS --> TDP
    TDP --> OCRF
    TPS --> TransF
    TPS --> TTSF
    
    OCRF --> WinOCR
    OCRF --> TessOCR
    OCRF --> EasyOCR
    
    TransF --> DeepL
    TransF --> Google
    TransF --> Yandex
    TransF --> Naver
    
    TTSF --> WinTTS
    TTSF --> Silero
    
    TDP --> LS
    BTrans --> LS
    BTrans --> TC
    
    LS --> LD
```

Sources: [src/Translumo.Processing/Translumo.Processing.csproj:8-12](), [src/Translumo.OCR/Translumo.OCR.csproj](), [src/Translumo.Translation/Translumo.Translation.csproj]()

## OCR Engine System

The OCR subsystem provides a unified interface for multiple optical character recognition engines through the factory pattern. The `IOCREngine` interface abstracts the different implementations, allowing the system to use Windows OCR, Tesseract, or EasyOCR interchangeably.

| Component | Purpose | Dependencies |
|-----------|---------|--------------|
| `IOCREngine` | Common interface for all OCR implementations | Infrastructure |
| `WindowsOCREngine` | Windows built-in OCR capabilities | Windows 10+ OCR APIs |
| `TesseractEngine` | Open-source Tesseract OCR integration | Tesseract 5.2.0 |
| `EasyOCREngine` | Python-based deep learning OCR | Python environment, PyTorch |
| `OCREngineFactory` | Factory for creating OCR engine instances | Configuration system |

The OCR engines are coordinated by `TextDetectionProvider`, which processes images through multiple engines in parallel and uses machine learning to select the best result.

**OCR Processing Flow**
```mermaid
graph LR
    Img["byte[] image"] --> TDP["TextDetectionProvider"]
    TDP --> WOCRTask["WindowsOCR.GetTextLines()"]
    TDP --> TessTask["Tesseract.GetTextLines()"]
    TDP --> EasyTask["EasyOCR.GetTextLines()"]
    
    WOCRTask --> TVP["TextValidityPredictor"]
    TessTask --> TVP
    EasyTask --> TVP
    
    TVP --> Best["Best Result Selection"]
    Best --> TDR["TextDetectionResult"]
    
    TDR --> Validity["ValidityScore"]
    TDR --> Text["Text"]
    TDR --> Validated["ValidatedText"]
```

Sources: [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs:40-59](), [src/Translumo.OCR/Translumo.OCR.csproj:7-13]()

## Translation Service System

The translation subsystem implements multiple translation service providers through a common base class architecture. Each translator handles service-specific authentication, request formatting, and response parsing while maintaining a consistent interface.

| Service | Implementation Class | Key Features |
|---------|---------------------|--------------|
| DeepL | `DeepLTranslator` | Complex JSON-RPC requests, timestamp calculation |
| Google Translate | `GoogleTranslator` | HTML scraping, proxy rotation |
| Yandex Translate | `YandexTranslator` | SID token management, browser automation fallback |
| Naver Papago | `NaverTranslator` | Korean language specialization |

**Translation Service Architecture**
```mermaid
graph TB
    subgraph "BaseTranslator<T>"
        BT["BaseTranslator<T>"]
        Container["T Container"]
        Proxy["Proxy Management"]
    end
    
    subgraph "Service Implementations" 
        DL["DeepLTranslator"]
        GT["GoogleTranslator"] 
        YT["YandexTranslator"]
        NT["NaverTranslator"]
    end
    
    subgraph "Request Handling"
        DLReq["DeepLRequest.DeepLTranslatorRequest"]
        GReq["HTTP GET with URL encoding"]
        YReq["YandexRequestFactory"]
        NReq["Naver API Request"]
    end
    
    subgraph "Response Processing"
        DLResp["JSON-RPC Response"]
        GResp["HTML Regex Extraction"]
        YResp["JSON Response"]
        NResp["JSON Response"]
    end
    
    BT --> DL
    BT --> GT
    BT --> YT
    BT --> NT
    
    DL --> DLReq
    GT --> GReq
    YT --> YReq
    NT --> NReq
    
    DLReq --> DLResp
    GReq --> GResp
    YReq --> YResp
    NReq --> NResp
```

The `DeepLTranslator` implements particularly complex request handling, splitting text into jobs and calculating timestamps for the JSON-RPC protocol:

Sources: [src/Translumo.Translation/Deepl/DeepLRequest.cs:23-40](), [src/Translumo.Translation/Google/GoogleTranslator.cs:16-35](), [src/Translumo.Translation/Yandex/YandexTranslator.cs:15-26]()

## Text-to-Speech System

The TTS subsystem provides audio synthesis capabilities through multiple engines, similar to the OCR system architecture. The factory pattern allows dynamic selection between Windows built-in TTS and the Silero neural TTS system.

| Component | Purpose | Technology |
|-----------|---------|------------|
| `ITTSEngine` | Common TTS interface | .NET interface |
| `WindowsTTSEngine` | System TTS integration | Windows SAPI |
| `SileroTTSEngine` | Neural TTS synthesis | PyTorch, ONNX models |
| `TTSEngineFactory` | Engine instantiation | Configuration-driven |

Sources: [src/Translumo.Processing/Translumo.Processing.csproj:11]()

## Text Processing Pipeline

The `TextDetectionProvider` serves as the core coordination component, orchestrating OCR processing and quality assessment. It implements parallel processing of multiple OCR engines and uses machine learning to select the best results.

**Text Processing Workflow**
```mermaid
graph TB
    Input["byte[] image"] --> TDP["TextDetectionProvider.GetTextAsync()"]
    
    TDP --> ParallelOCR["Parallel OCR Processing"]
    ParallelOCR --> Engine1["ocrEngine.GetTextLines()"]
    ParallelOCR --> Engine2["ocrEngine.GetTextLines()"]
    ParallelOCR --> Engine3["ocrEngine.GetTextLines()"]
    
    Engine1 --> Preprocess["PreProcessTextLines()"]
    Engine2 --> Preprocess
    Engine3 --> Preprocess
    
    Preprocess --> TVP["TextValidityPredictor.Predict()"]
    TVP --> Result["TextDetectionResult"]
    
    Result --> Score["ValidityScore"]
    Result --> Text["Processed Text"]
    Result --> Validated["ValidatedText"]
    
    subgraph "Text Preprocessing"
        Preprocess --> MSR["MultipleSpacesRegex.Replace()"]
        MSR --> Join["string.Join(' ', textLines)"]
    end
```

The preprocessing stage uses regex patterns from `RegexStorage` to clean text:

```
MultipleSpacesRegex: \s{2,}     // Remove multiple spaces
StartDotRegex: ^\.{3,}          // Remove leading dots  
EndDotRegex: \.{3,}$            // Remove trailing dots
```

Sources: [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs:40-69](), [src/Translumo.Infrastructure/Constants/RegexStorage.cs:26-28]()

## Language and Configuration Integration

The core components integrate tightly with the language descriptor system, which provides language-specific configuration for OCR, translation, and TTS engines. Each `LanguageDescriptor` contains engine-specific codes and processing flags.

**Language Configuration Structure**
```mermaid
graph LR
    subgraph "LanguageDescriptor Properties"
        LD["LanguageDescriptor"]
        Lang["Languages enum"]
        Codes["Language Codes"]
        Flags["Processing Flags"]
    end
    
    subgraph "Engine-Specific Codes"
        TC["TesseractCode"]
        EOC["EasyOcrCode"] 
        IC["IsoCode"]
        EOM["EasyOcrModel"]
        TSP["TextScorePredictorModel"]
    end
    
    subgraph "Processing Configuration"
        UEP["UseEndPunctuation"]
        UWT["UseWordTokenizer"]
        USR["UseSpaceRemover"] 
        Asian["Asian"]
        RV["RegionalVariant"]
    end
    
    LD --> Lang
    LD --> Codes
    LD --> Flags
    
    Codes --> TC
    Codes --> EOC
    Codes --> IC
    Codes --> EOM
    Codes --> TSP
    
    Flags --> UEP
    Flags --> UWT
    Flags --> USR
    Flags --> Asian
    Flags --> RV
```

The language system enables engine-specific optimizations. For example, Asian languages use different tokenization rules, and some languages require specific Unicode block validation.

Sources: [src/Translumo.Infrastructure/Language/LanguageDescriptor.cs:3-48](), [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs:16-24]()

## Inter-component Communication

Components communicate through dependency injection and shared configuration objects. The processing pipeline coordinates all subsystems through service interfaces and factory patterns.

| Communication Pattern | Usage | Implementation |
|----------------------|--------|----------------|
| Dependency Injection | Service resolution | .NET DI container |
| Factory Pattern | Engine instantiation | `OCREngineFactory`, `TranslationServiceFactory` |
| Configuration Objects | Settings propagation | `TranslationConfiguration`, `TextProcessingConfiguration` |
| Event Dispatching | Async operations | `IActionDispatcher` for browser automation |

The `TranslationProcessingService` serves as the main orchestrator, coordinating between OCR, translation, and TTS subsystems while managing caching and error handling.

Sources: [src/Translumo.Translation/Yandex/YandexTranslator.cs:71-87](), [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs:32-38]()

---

# Page: OCR Engines

# OCR Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo.OCR/OcrEnginesFactory.cs](src/Translumo.OCR/OcrEnginesFactory.cs)
- [src/Translumo.OCR/Translumo.OCR.csproj](src/Translumo.OCR/Translumo.OCR.csproj)
- [src/Translumo.OCR/WindowsOCR/WindowsOCRHelper.cs](src/Translumo.OCR/WindowsOCR/WindowsOCRHelper.cs)
- [src/Translumo.Processing/Translumo.Processing.csproj](src/Translumo.Processing/Translumo.Processing.csproj)
- [src/Translumo.Translation/Translumo.Translation.csproj](src/Translumo.Translation/Translumo.Translation.csproj)
- [src/Translumo.Utils/Translumo.Utils.csproj](src/Translumo.Utils/Translumo.Utils.csproj)

</details>



This document covers the OCR (Optical Character Recognition) engine system in Translumo, including the engine factory pattern, Windows OCR integration, Tesseract support, and EasyOCR implementation. The OCR system provides the text extraction capabilities from captured screen images that feed into the translation pipeline.

For information about the overall processing pipeline that uses these OCR engines, see [Core Processing Pipeline](#2.1). For details about language configuration and management, see [Language System](#2.2).

## OCR Engine Architecture

The OCR system follows a factory pattern with the `OcrEnginesFactory` class as the central orchestrator. This factory creates and manages multiple OCR engines based on configuration, handles engine lifecycle, and provides caching for performance optimization.

### OCR Engine Factory

The `OcrEnginesFactory` serves as the primary entry point for creating OCR engines. It takes OCR configurations and a detection language, then returns appropriate engine instances based on the enabled configurations.

```mermaid
graph TB
    subgraph "OCR Engine Factory System"
        Factory[OcrEnginesFactory]
        LS[LanguageService]
        PE[PythonEngineWrapper]
        Cache[Engine Cache]
    end
    
    subgraph "Configuration Types"
        WinConf[WindowsOCRConfiguration]
        TessConf[TesseractOCRConfiguration] 
        EasyConf[EasyOCRConfiguration]
    end
    
    subgraph "Engine Implementations"
        WinEngine[WindowsOCREngine]
        WinPre[WinOCREngineWithPreprocess]
        TessEngine[TesseractOCREngine]
        TessPre[TesseractOCREngineWIthPreprocess]
        EasyEngine[EasyOCREngine]
    end
    
    subgraph "Engine Interface"
        IOCREngine[IOCREngine]
        DetectText["DetectText(byte[])"]
        DetectionLang[DetectionLanguage]
        Dispose[IDisposable]
    end
    
    Factory --> LS
    Factory --> PE
    Factory --> Cache
    
    WinConf --> Factory
    TessConf --> Factory
    EasyConf --> Factory
    
    Factory --> WinEngine
    Factory --> WinPre
    Factory --> TessEngine  
    Factory --> TessPre
    Factory --> EasyEngine
    
    WinEngine -.-> IOCREngine
    WinPre -.-> IOCREngine
    TessEngine -.-> IOCREngine
    TessPre -.-> IOCREngine
    EasyEngine -.-> IOCREngine
    
    IOCREngine --> DetectText
    IOCREngine --> DetectionLang
    IOCREngine --> Dispose
```

**Sources:** [src/Translumo.OCR/OcrEnginesFactory.cs:14-152]()

The factory implements intelligent caching and lifecycle management:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Engine Caching | `_cachedEngines` list stores created engines | Avoid recreation overhead |
| Language Validation | Checks if cached engine matches detection language | Ensures language consistency |
| Configuration-Based Creation | Creates engines only for enabled configurations | Resource optimization |
| Disposal Management | Properly disposes engines when language changes | Memory management |
| Exception Handling | Try-catch wrapper for engine creation | Graceful failure handling |

### Engine Creation Workflow

The engine creation follows a specific workflow that handles caching, language validation, and configuration checking:

```mermaid
graph TD
    Start[GetEngines Called] --> CheckConfig{Configuration Enabled?}
    CheckConfig -->|No| RemoveCache[RemoveCachedEngine]
    CheckConfig -->|Yes| CheckCache{Engine in Cache?}
    
    RemoveCache --> NextConfig[Next Configuration]
    
    CheckCache -->|No| CreateNew[Create New Engine]
    CheckCache -->|Yes| CheckLang{Language Matches?}
    
    CheckLang -->|Yes| ReturnCached[Return Cached Engine]
    CheckLang -->|No| RemoveOld[Remove Old Engine]
    
    RemoveOld --> CreateNew
    CreateNew --> AddCache[Add to Cache]
    AddCache --> ReturnNew[Return New Engine]
    ReturnCached --> NextConfig
    ReturnNew --> NextConfig
    
    NextConfig --> CheckConfig
    
    CreateNew --> TryCreate{Try Create Engine}
    TryCreate -->|Success| AddCache
    TryCreate -->|Exception| LogError[Log Error]
    LogError --> ReturnNull[Return null]
    ReturnNull --> NextConfig
```

**Sources:** [src/Translumo.OCR/OcrEnginesFactory.cs:97-151]()

## Windows OCR Integration

Windows OCR provides native text recognition capabilities through the Windows Runtime APIs. The system includes automatic language pack management and installation capabilities.

### Windows OCR Helper

The `WindowsOCRHelper` class manages Windows OCR language capabilities, including installation and validation of language packs:

```mermaid
graph TB
    subgraph "Windows OCR Management"
        Helper[WindowsOCRHelper]
        InstallMethod[InstallOcrLanguageCapatibility]
        CheckMethod[IsLanguageOcrCapabilityInstalled]
        GetLangs[GetAllLanguageOCRCapabilities]
    end
    
    subgraph "Windows OCR Runtime"
        OcrEngine[OcrEngine.AvailableRecognizerLanguages]
        Language[Windows.Globalization.Language]
        WinCapability[Windows Capability System]
    end
    
    subgraph "PowerShell Integration" 
        PSProcess[PowerShell Process]
        AddCapability[Add-WindowsCapability]
        GetCapability[Get-WindowsCapability]
    end
    
    subgraph "Language Capabilities"
        LangCap[LanguageOCRCapability]
        NameTag[NameTag]
        LangTag[LanguageTag] 
        ShortTag[ShortTag]
    end
    
    Helper --> InstallMethod
    Helper --> CheckMethod  
    Helper --> GetLangs
    
    InstallMethod --> PSProcess
    PSProcess --> AddCapability
    PSProcess --> GetCapability
    
    CheckMethod --> OcrEngine
    OcrEngine --> Language
    
    GetLangs --> LangCap
    LangCap --> NameTag
    LangCap --> LangTag
    LangCap --> ShortTag
    
    AddCapability --> WinCapability
```

**Sources:** [src/Translumo.OCR/WindowsOCR/WindowsOCRHelper.cs:11-147]()

### Language Pack Installation

Windows OCR language pack installation is handled through PowerShell elevation with comprehensive error handling:

| Installation Step | Implementation | Details |
|------------------|----------------|---------|
| Capability Discovery | `Get-WindowsCapability` with pattern matching | Finds language packs like `Language.OCR~~~en-US~*` |
| Elevation Request | `Verb = "runas"` in ProcessStartInfo | Requests administrator privileges |
| Installation Command | `Add-WindowsCapability -Online` | Installs the capability system-wide |
| Progress Feedback | PowerShell host UI updates | Shows installation status to user |
| Error Handling | Try-catch with user messaging | Graceful failure with manual fallback |

**Sources:** [src/Translumo.OCR/WindowsOCR/WindowsOCRHelper.cs:35-74]()

### Supported Languages

The system maintains a comprehensive list of Windows OCR language capabilities:

```mermaid
graph LR
    subgraph "European Languages"
        EN[en-US, en-GB]
        FR[fr-FR, fr-CA] 
        DE[de-DE]
        ES[es-ES, es-MX]
        IT[it-IT]
        PT[pt-PT, pt-BR]
        Slavic[cs-CZ, pl-PL, ru-RU, hr-HR, bg-BG, sk-SK, sl-SI]
        Nordic[da-DK, fi-FI, sv-SE, nb-NO, nl-NL]
        Balkan[sr-CYRL-RS, sr-LATN-RS, bs-LATN-BA]
        Other[el-GR, hu-HU, ro-RO, tr-TR]
    end
    
    subgraph "Asian Languages"
        CJK[zh-CN, zh-HK, zh-TW, ja-JP, ko-KR]
    end
    
    subgraph "Middle Eastern"
        AR[ar-SA]
    end
```

**Sources:** [src/Translumo.OCR/WindowsOCR/WindowsOCRHelper.cs:91-131]()

## Tesseract Integration

Tesseract provides open-source OCR capabilities with support for multiple languages and advanced text recognition features. The integration includes both basic and preprocessed variants.

### Tesseract Engine Types

The system provides two Tesseract engine implementations:

| Engine Type | Class Name | Purpose |
|-------------|------------|---------|
| Basic Tesseract | `TesseractOCREngine` | Direct Tesseract OCR without preprocessing |
| Preprocessed Tesseract | `TesseractOCREngineWIthPreprocess` | Tesseract with image preprocessing for better accuracy |

**Sources:** [src/Translumo.OCR/OcrEnginesFactory.cs:56-71]()

### Dependencies and Configuration

Tesseract integration relies on specific NuGet packages and language model files:

| Component | Version/Details | Purpose |
|-----------|----------------|---------|
| Tesseract Package | 5.2.0 | Core Tesseract OCR library |
| Language Models | Downloaded separately | Language-specific recognition models |
| OpenCV Integration | OpenCvSharp4 4.7.0 | Image preprocessing capabilities |

**Sources:** [src/Translumo.OCR/Translumo.OCR.csproj:12]()

## EasyOCR Integration

EasyOCR provides deep learning-based OCR through Python integration, offering high accuracy for complex text recognition scenarios.

### EasyOCR Architecture

```mermaid
graph TB
    subgraph "EasyOCR Integration"
        EasyEngine[EasyOCREngine]
        PythonWrapper[PythonEngineWrapper]
        Logger[ILogger]
    end
    
    subgraph "Python Runtime"
        EasyOCRModule[easyocr Python Module]
        PyTorch[PyTorch Framework]
        Models[Pre-trained Models]
    end
    
    subgraph "Language Support"
        LangDescriptor[LanguageDescriptor]
        EasyOCRConf[EasyOCRConfiguration]
    end
    
    EasyEngine --> PythonWrapper
    EasyEngine --> Logger
    EasyEngine --> LangDescriptor
    
    PythonWrapper --> EasyOCRModule
    EasyOCRModule --> PyTorch
    EasyOCRModule --> Models
    
    EasyOCRConf --> EasyEngine
```

**Sources:** [src/Translumo.OCR/OcrEnginesFactory.cs:73-81]()

### Python Dependencies

EasyOCR requires a Python environment with specific packages:

| Requirement | Purpose |
|-------------|---------|
| Python Runtime | Host environment for EasyOCR |
| EasyOCR Package | Core OCR functionality |
| PyTorch | Deep learning framework |
| Pre-trained Models | Language-specific recognition models |

The `PythonEngineWrapper` manages the Python runtime and module loading for EasyOCR integration.

## Engine Configuration System

The OCR engine system uses a configuration-driven approach where each engine type has its own configuration class:

```mermaid
graph TB
    subgraph "Configuration Classes"
        OcrConfig[OcrConfiguration]
        WinOCRConfig[WindowsOCRConfiguration]
        TessConfig[TesseractOCRConfiguration] 
        EasyConfig[EasyOCRConfiguration]
    end
    
    subgraph "Configuration Properties"
        Enabled[Enabled Property]
        EngineSpecific[Engine-Specific Settings]
    end
    
    subgraph "Factory Processing"
        Factory[OcrEnginesFactory]
        TypeCheck[Configuration Type Check]
        EnabledCheck[Enabled Check]
    end
    
    OcrConfig --> WinOCRConfig
    OcrConfig --> TessConfig
    OcrConfig --> EasyConfig
    
    WinOCRConfig --> Enabled
    TessConfig --> Enabled
    EasyConfig --> Enabled
    
    WinOCRConfig --> EngineSpecific
    TessConfig --> EngineSpecific
    EasyConfig --> EngineSpecific
    
    WinOCRConfig --> Factory
    TessConfig --> Factory
    EasyConfig --> Factory
    
    Factory --> TypeCheck
    Factory --> EnabledCheck
```

**Sources:** [src/Translumo.OCR/OcrEnginesFactory.cs:30-95]()

## Project Structure and Dependencies

The OCR system is organized as a separate project within the Translumo solution:

| Project Component | Details |
|------------------|---------|
| Target Framework | .NET 8.0 Windows 10.0.19041.0 |
| Core Dependencies | Microsoft.Extensions.Logging 7.0.0 |
| Computer Vision | OpenCvSharp4 4.7.0.20230115 with Windows runtime |
| OCR Libraries | Tesseract 5.2.0 |
| Project References | Translumo.Infrastructure |

**Sources:** [src/Translumo.OCR/Translumo.OCR.csproj:1-19]()

The OCR project integrates with the broader Translumo ecosystem through the Infrastructure project, which provides language services, Python engine wrapper, and logging infrastructure.

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/PR.check.yml](.github/workflows/PR.check.yml)
- [docs/README-RU.md](docs/README-RU.md)
- [src/Translumo.Infrastructure/Constants/RegexStorage.cs](src/Translumo.Infrastructure/Constants/RegexStorage.cs)
- [src/Translumo.Infrastructure/Language/LanguageDescriptor.cs](src/Translumo.Infrastructure/Language/LanguageDescriptor.cs)
- [src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs](src/Translumo.Processing/TextProcessing/TextDetectionProvider.cs)
- [src/Translumo.Translation/Deepl/DeepLRequest.cs](src/Translumo.Translation/Deepl/DeepLRequest.cs)
- [src/Translumo.Translation/Google/GoogleTranslator.cs](src/Translumo.Translation/Google/GoogleTranslator.cs)
- [src/Translumo.Translation/Papago/PapagoTranslator.cs](src/Translumo.Translation/Papago/PapagoTranslator.cs)
- [src/Translumo.Translation/Yandex/YandexTranslator.cs](src/Translumo.Translation/Yandex/YandexTranslator.cs)

</details>



## Purpose and Scope

This document covers the Translation Services subsystem of Translumo, which provides multi-provider translation capabilities with load balancing, proxy support, and automatic failover. The translation services integrate with the core processing pipeline to convert OCR-detected text from source languages to target languages using various online translation APIs.

For information about OCR text detection, see [OCR Engines](#3.1). For the overall processing workflow, see [Core Processing Pipeline](#2.1).

## Architecture Overview

The translation services follow a provider pattern with a base translator class and specific implementations for each service. All translators support proxy rotation and load balancing to prevent rate limiting and IP blocking.

```mermaid
graph TB
    subgraph "Translation Service Layer"
        BT["BaseTranslator&lt;T&gt;<br/>Abstract Base"]
        TC["TranslationConfiguration<br/>Service Selection"]
    end
    
    subgraph "Translator Implementations"
        DT["DeepLTranslator<br/>Premium Service"]
        GT["GoogleTranslator<br/>Free Service"]
        YT["YandexTranslator<br/>Free Service"]
        PT["PapagoTranslator<br/>Asian Languages"]
    end
    
    subgraph "Container Management"
        DC["DeepLContainer<br/>Connection Pool"]
        GC["GoogleContainer<br/>Connection Pool"]
        YC["YandexContainer<br/>Connection Pool"]
        PC["PapagoContainer<br/>Connection Pool"]
    end
    
    subgraph "Request Processing"
        DR["DeepLRequest<br/>JSON-RPC Protocol"]
        GR["HTTP GET Requests<br/>URL Parameters"]
        YR["YandexRequestFactory<br/>POST Requests"]
        PR["PapagoRequestFactory<br/>Auth Token"]
    end
    
    subgraph "Support Services"
        PS["ProxySettings<br/>IP Rotation"]
        LS["LanguageService<br/>Language Mapping"]
        RS["RegexStorage<br/>Response Parsing"]
    end
    
    BT --> DT
    BT --> GT
    BT --> YT
    BT --> PT
    
    DT --> DC
    GT --> GC
    YT --> YC
    PT --> PC
    
    DC --> DR
    GC --> GR
    YC --> YR
    PC --> PR
    
    TC --> PS
    TC --> LS
    
    GT --> RS
    YT --> RS
    
    style BT fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style TC fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [src/Translumo.Translation/Papago/PapagoTranslator.cs:14-78](), [src/Translumo.Translation/Google/GoogleTranslator.cs:16-66](), [src/Translumo.Translation/Yandex/YandexTranslator.cs:15-89]()

## Translation Provider Implementations

### DeepL Translator

DeepL provides the highest quality translations and is the recommended service. It uses a JSON-RPC protocol with complex request structures and timestamp-based authentication.

```mermaid
graph LR
    subgraph "DeepL Request Flow"
        Text["Source Text<br/>Input"]
        Parse["DeepLRequest.DeepLTranslatorRequest<br/>JSON-RPC Builder"]
        Regex["RegexStorage.DeeplSentenceRegex<br/>Text Segmentation"]
        Jobs["Job Objects<br/>Context Aware"]
        JSON["JSON Serialization<br/>with Timestamp"]
        API["DeepL API<br/>translate.deepl.com"]
    end
    
    Text --> Parse
    Parse --> Regex
    Regex --> Jobs
    Jobs --> JSON
    JSON --> API
```

The DeepL implementation segments text into sentences using regex patterns and builds context-aware job objects for better translation quality.

**Sources:** [src/Translumo.Translation/Deepl/DeepLRequest.cs:10-156](), [src/Translumo.Infrastructure/Constants/RegexStorage.cs:32]()

### Google Translator

Google Translate provides free translation services through a mobile web interface. It uses simple HTTP GET requests with URL-encoded parameters.

| Feature | Implementation |
|---------|----------------|
| **URL Template** | `https://translate.google.com/m?hl={1}&sl={0}&tl={1}&ie=UTF-8&prev=_m&q={2}` |
| **Request Method** | HTTP GET with URL encoding |
| **Response Parsing** | Regex extraction from HTML response |
| **Language Limitations** | Excludes `Languages.PortugueseBrazil` |

**Sources:** [src/Translumo.Translation/Google/GoogleTranslator.cs:18-66](), [src/Translumo.Infrastructure/Constants/RegexStorage.cs:29]()

### Yandex Translator

Yandex Translator requires session ID (SID) extraction and maintains session state. It supports regional language variants and includes browser-based fallback authentication.

```mermaid
graph TB
    subgraph "Yandex Authentication Flow"
        Start["Translation Request"]
        CheckSid{"SID Available?"}
        ExtractSid["Extract SID<br/>from Response"]
        BrowserFallback["Browser-based<br/>SID Extraction"]
        Translate["YandexRequestFactory<br/>Create Request"]
        Success["Translation Result"]
    end
    
    Start --> CheckSid
    CheckSid -->|No| ExtractSid
    CheckSid -->|Yes| Translate
    ExtractSid --> BrowserFallback
    ExtractSid --> Translate
    BrowserFallback --> Translate
    Translate --> Success
```

**Sources:** [src/Translumo.Translation/Yandex/YandexTranslator.cs:28-88]()

### Papago Translator (Naver)

Papago specializes in Asian language translation but has limited language support. It requires dynamic auth key extraction similar to Yandex's SID mechanism.

**Language Support Exclusions:**
- `Languages.Turkish`
- `Languages.Arabic`  
- `Languages.PortugueseBrazil`
- `Languages.Greek`
- `Languages.Belarusian`
- `Languages.Polish`
- `Languages.Persian`

**Sources:** [src/Translumo.Translation/Papago/PapagoTranslator.cs:17-77]()

## Container-Based Connection Management

Each translator uses a container pattern to manage multiple connections with proxy support and load balancing.

```mermaid
graph TB
    subgraph "Container Architecture"
        BaseTranslator["BaseTranslator&lt;TContainer&gt;<br/>Load Balancer"]
        CreateContainers["CreateContainers()<br/>Factory Method"]
        PrimaryContainer["Primary Container<br/>Direct Connection"]
        ProxyContainers["Proxy Containers<br/>IP Rotation"]
    end
    
    subgraph "Connection Pool"
        Container1["Container[0]<br/>Primary"]
        Container2["Container[1]<br/>Proxy A"]
        Container3["Container[2]<br/>Proxy B"]
        ContainerN["Container[N]<br/>Proxy N"]
    end
    
    BaseTranslator --> CreateContainers
    CreateContainers --> PrimaryContainer
    CreateContainers --> ProxyContainers
    
    PrimaryContainer --> Container1
    ProxyContainers --> Container2
    ProxyContainers --> Container3
    ProxyContainers --> ContainerN
```

Each translator implements `CreateContainers()` to build a connection pool:
- One primary container (direct connection)
- Additional containers for each configured proxy
- Load balancing across all available containers

**Sources:** [src/Translumo.Translation/Google/GoogleTranslator.cs:58-64](), [src/Translumo.Translation/Yandex/YandexTranslator.cs:63-69](), [src/Translumo.Translation/Papago/PapagoTranslator.cs:70-76]()

## Language Configuration Integration

Translation services integrate with the language system through `LanguageDescriptor` objects that define language mappings and capabilities.

| Property | Purpose | Example |
|----------|---------|---------|
| `Language` | Enum identifier | `Languages.Japanese` |
| `IsoCode` | ISO language code | `"ja"` |
| `Code` | Service-specific code | `"ja"` |
| `RegionalVariant` | Regional variant flag | `true` for Brazilian Portuguese |
| `TranslationOnly` | OCR disabled flag | Translation-only languages |

The `LanguageService` provides language descriptor lookup and validation for translation requests.

**Sources:** [src/Translumo.Infrastructure/Language/LanguageDescriptor.cs:1-49]()

## Error Handling and Response Processing

Translation services implement robust error handling with regex-based response parsing and exception management.

```mermaid
graph LR
    subgraph "Response Processing Pipeline"
        APIResponse["Translation API<br/>Response"]
        RegexParsing["RegexStorage<br/>Pattern Matching"]
        Validation["Response Validation<br/>Success Check"]
        ErrorHandling["TranslationException<br/>Error Management"]
        Result["Translated Text<br/>Output"]
    end
    
    APIResponse --> RegexParsing
    RegexParsing --> Validation
    Validation -->|Success| Result
    Validation -->|Failure| ErrorHandling
```

**Common Error Scenarios:**
- Rate limiting and IP blocking
- Authentication failures (SID/Auth key)
- Malformed API responses
- Unsupported language combinations

**Sources:** [src/Translumo.Infrastructure/Constants/RegexStorage.cs:6-34](), [src/Translumo.Translation/Google/GoogleTranslator.cs:46-55]()

---

# Page: Text-to-Speech System

# Text-to-Speech System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [src/Translumo.TTS/Engines/ITTSEngine.cs](src/Translumo.TTS/Engines/ITTSEngine.cs)
- [src/Translumo.TTS/Engines/NoneTTSEngine.cs](src/Translumo.TTS/Engines/NoneTTSEngine.cs)
- [src/Translumo.TTS/Engines/SileroTTSEngine.cs](src/Translumo.TTS/Engines/SileroTTSEngine.cs)
- [src/Translumo.TTS/Engines/WindowsTTSEngine.cs](src/Translumo.TTS/Engines/WindowsTTSEngine.cs)
- [src/Translumo.TTS/TTSEngines.cs](src/Translumo.TTS/TTSEngines.cs)
- [src/Translumo.TTS/TtsFactory.cs](src/Translumo.TTS/TtsFactory.cs)

</details>



This document covers Translumo's text-to-speech (TTS) system, which provides audio output for translated text. The system uses a factory pattern to create appropriate TTS engines based on configuration and language requirements. For information about the broader translation processing workflow, see [Core Processing Pipeline](#2.1). For details about language configuration and support, see [Language System](#2.2).

## System Architecture

The TTS system is built around a factory pattern that creates engine instances based on configuration. The system currently supports Windows built-in TTS with provisions for additional engines.

**TTS System Architecture**
```mermaid
graph TB
    subgraph "TTS Factory Layer"
        TtsFactory["TtsFactory"]
        TtsConfig["TtsConfiguration"]
        LanguageService["LanguageService"]
    end
    
    subgraph "Engine Interface"
        ITTSEngine["ITTSEngine"]
    end
    
    subgraph "Engine Implementations"
        WindowsTTS["WindowsTTSEngine"]
        SileroTTS["SileroTTSEngine (Disabled)"]
        NoneTTS["NoneTTSEngine"]
    end
    
    subgraph "External Dependencies"
        SpeechSynthesizer["System.Speech.Synthesis.SpeechSynthesizer"]
        PythonEngine["PythonEngineWrapper"]
        AudioDevice["Default Audio Device"]
    end
    
    TtsFactory --> TtsConfig
    TtsFactory --> LanguageService
    TtsFactory --> ITTSEngine
    
    ITTSEngine --> WindowsTTS
    ITTSEngine --> SileroTTS
    ITTSEngine --> NoneTTS
    
    WindowsTTS --> SpeechSynthesizer
    SileroTTS --> PythonEngine
    WindowsTTS --> AudioDevice
```

Sources: [src/Translumo.TTS/TtsFactory.cs:1-33](), [src/Translumo.TTS/Engines/ITTSEngine.cs:1-7]()

## TTS Engine Factory

The `TtsFactory` class is responsible for creating appropriate TTS engine instances based on configuration. It uses the `TTSEngines` enum to determine which implementation to instantiate.

**Factory Creation Process**
```mermaid
graph LR
    TtsConfig["TtsConfiguration"] --> Factory["TtsFactory.CreateTtsEngine()"]
    LanguageService["LanguageService.GetLanguageDescriptor()"] --> Factory
    
    Factory --> Switch{"ttsConfiguration.TtsSystem"}
    
    Switch -->|"TTSEngines.None"| NoneTTS["NoneTTSEngine"]
    Switch -->|"TTSEngines.WindowsTTS"| WindowsTTS["WindowsTTSEngine"]
    Switch -->|"TTSEngines.SileroTTS"| Disabled["NotSupportedException (Commented Out)"]
    
    WindowsTTS --> LangCode["GetLangCode()"]
    LangCode --> WindowsImpl["new WindowsTTSEngine(langCode)"]
```

The factory method `CreateTtsEngine()` accepts a `TtsConfiguration` parameter and returns an `ITTSEngine` implementation. Language codes are resolved through the `LanguageService` using `GetLanguageDescriptor()`.

Sources: [src/Translumo.TTS/TtsFactory.cs:21-32](), [src/Translumo.TTS/TTSEngines.cs:1-10]()

## Engine Implementations

### ITTSEngine Interface

All TTS engines implement the `ITTSEngine` interface, which extends `IDisposable` and defines a single method for text synthesis.

| Method | Description |
|--------|-------------|
| `SpeechText(string text)` | Converts text to speech and plays audio |
| `Dispose()` | Releases engine resources |

Sources: [src/Translumo.TTS/Engines/ITTSEngine.cs:3-6]()

### WindowsTTSEngine

The `WindowsTTSEngine` uses .NET's built-in `System.Speech.Synthesis` namespace to provide TTS functionality through Windows speech services.

**Windows TTS Engine Architecture**
```mermaid
graph TB
    Constructor["WindowsTTSEngine(languageCode)"] --> SpeechSynthesizer["SpeechSynthesizer"]
    Constructor --> VoiceSelection["GetInstalledVoices(CultureInfo)"]
    
    VoiceSelection --> VoiceInfo["VoiceInfo (First Match)"]
    SpeechSynthesizer --> AudioDevice["SetOutputToDefaultAudioDevice()"]
    SpeechSynthesizer --> Rate["Rate = 3"]
    
    SpeechText["SpeechText(text)"] --> PromptBuilder["PromptBuilder"]
    PromptBuilder --> StartVoice["StartVoice(voiceInfo)"]
    StartVoice --> AppendText["AppendText(text)"]
    AppendText --> EndVoice["EndVoice()"]
    EndVoice --> CancelAll["SpeakAsyncCancelAll()"]
    CancelAll --> SpeakAsync["SpeakAsync(builder)"]
```

The engine initializes by finding the first installed voice matching the specified language culture and sets up audio output to the default device with a speech rate of 3.

Sources: [src/Translumo.TTS/Engines/WindowsTTSEngine.cs:11-18](), [src/Translumo.TTS/Engines/WindowsTTSEngine.cs:20-33]()

### SileroTTSEngine (Disabled)

The `SileroTTSEngine` implementation is currently commented out but shows the intended architecture for Python-based neural TTS using Silero models.

**Planned Silero TTS Architecture**
```mermaid
graph TB
    subgraph "Initialization"
        Constructor["SileroTTSEngine(pythonEngine, langCode)"] --> ModelPath["GetModelFullPath()"]
        ModelPath --> Init["Init()"]
    end
    
    subgraph "Python Environment"
        Init --> PyImport["Import numpy, torch, IPython"]
        PyImport --> ModelLoad["torch.package.PackageImporter.load_pickle()"]
        ModelLoad --> Device["torch.device('cpu')"]
        Device --> Speakers["model.speakers (First Voice)"]
    end
    
    subgraph "Audio Generation"
        SpeechText["SpeechText(text)"] --> CancelPrevious["Cancel Previous Tasks"]
        CancelPrevious --> GenerateAudio["GenerateAudio(text)"]
        GenerateAudio --> ModelApply["model.apply_tts()"]
        ModelApply --> AudioData["IPython.display.Audio"]
        AudioData --> PlayWav["PlayWavBytes()"]
    end
```

The implementation would support multiple languages with pre-trained models and use asynchronous audio generation with cancellation support.

Sources: [src/Translumo.TTS/Engines/SileroTTSEngine.cs:7-150]()

### NoneTTSEngine

The `NoneTTSEngine` provides a null object pattern implementation that performs no operations, used when TTS is disabled.

Sources: [src/Translumo.TTS/Engines/NoneTTSEngine.cs:3-16]()

## Configuration and Language Integration

The TTS system integrates with Translumo's language configuration system to determine appropriate language codes and voice selection.

| Configuration Element | Purpose |
|----------------------|---------|
| `TtsConfiguration.TtsSystem` | Selects which TTS engine to use |
| `TtsConfiguration.TtsLanguage` | Specifies target language for synthesis |
| `LanguageService.GetLanguageDescriptor()` | Resolves language codes for TTS engines |

The factory uses `GetLangCode()` to convert language descriptors into culture-specific codes required by TTS engines, particularly for Windows TTS voice selection.

Sources: [src/Translumo.TTS/TtsFactory.cs:30-31]()

## Integration with Translation Pipeline

The TTS system operates as the final stage in Translumo's translation pipeline, receiving translated text and converting it to audio output. TTS engines are created on-demand by the factory and managed through dependency injection.

**Pipeline Integration**
```mermaid
graph LR
    Translation["Translation Service"] --> Text["Translated Text"]
    Text --> TtsFactory["TtsFactory"]
    TtsFactory --> Engine["ITTSEngine"]
    Engine --> Audio["Audio Output"]
    
    Config["TtsConfiguration"] --> TtsFactory
    Language["LanguageService"] --> TtsFactory
```

The system supports cancellation of previous speech operations when new text arrives, ensuring responsive audio feedback during rapid translation updates.

Sources: [src/Translumo.TTS/TtsFactory.cs:14-19](), [src/Translumo.TTS/Engines/WindowsTTSEngine.cs:31-32]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml](src/Translumo/MVVM/Views/AppearanceSettingsView.xaml)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml](src/Translumo/MVVM/Views/ChatWindowView.xaml)
- [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml](src/Translumo/MVVM/Views/LanguagesSettingsView.xaml)
- [src/Translumo/OverlayWindow.xaml](src/Translumo/OverlayWindow.xaml)

</details>



This document provides detailed documentation of the individual UI components, windows, and user interaction elements that comprise the Translumo user interface. It covers the XAML structure, data binding patterns, and interaction behaviors of the core UI components.

For information about the overall UI architecture and MVVM pattern, see [User Interface Architecture](#2.3). For specific implementation details of individual windows, see [Chat Window and Translation Display](#4.1), [Settings and Configuration UI](#4.2), and [Selection Area Window](#4.3).

## Component Architecture Overview

Translumo's UI is built using WPF with a clear separation between view components (XAML) and their corresponding ViewModels. The main UI components are organized as either Windows or UserControls, each serving specific functional roles in the application.

```mermaid
graph TB
    subgraph "Main Application Windows"
        CWV["ChatWindowView.xaml<br/>Main Translation Display"]
        OW["OverlayWindow.xaml<br/>Transparent Selection Overlay"]
        MW["MainWindow<br/>Hidden Application Shell"]
    end
    
    subgraph "Settings UserControls"
        LSV["LanguagesSettingsView.xaml<br/>Language & Translation Config"]
        ASV["AppearanceSettingsView.xaml<br/>Visual Customization"]
        OSV["Other Settings Views<br/>Additional Configurations"]
    end
    
    subgraph "Custom Controls"
        TC["TrayControl<br/>System Tray Integration"]
        PEL["ProxyEditList<br/>Proxy Management"]
        CSC["ColorSelectionControl<br/>Color Picker"]
    end
    
    subgraph "ViewModels"
        CWVM["ChatWindowViewModel"]
        LSVM["LanguagesSettingsViewModel"]
        ASVM["AppearanceSettingsViewModel"]
    end
    
    CWV --> CWVM
    LSV --> LSVM
    ASV --> ASVM
    
    CWV --> TC
    LSV --> PEL
    ASV --> CSC
    
    MW --> CWV
    MW --> OW
```

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:1-74](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:1-140](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:1-192](), [src/Translumo/OverlayWindow.xaml:1-15]()

## Settings Components

### LanguagesSettingsView

The `LanguagesSettingsView` is a UserControl that provides comprehensive language and translation configuration options. It uses a two-column layout with the main settings on the left and conditional proxy settings on the right.

#### Data Binding Structure

```mermaid
graph LR
    subgraph "ViewModel Properties"
        AL["AvailableLanguages"]
        ATL["AvailableTranslationLanguages"]
        TFL["TranslateFromLang"]
        TTL["TranslateToLang"]
        TS["TtsSystem"]
        PC["ProxyCollection"]
    end
    
    subgraph "XAML Controls"
        CB1["Source Language ComboBox"]
        CB2["Target Language ComboBox"]
        CB3["Translator ComboBox"]
        CB4["TTS System ComboBox"]
        PEL["ProxyEditList Control"]
    end
    
    AL --> CB1
    ATL --> CB2
    TFL --> CB1
    TTL --> CB2
    TS --> CB4
    PC --> PEL
```

The view includes several key functional areas:

- **Language Selection**: Source and target language ComboBoxes bound to `AvailableLanguages` and `AvailableTranslationLanguages` collections [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:48-72]()
- **Service Configuration**: Translator and TTS system selection using ObjectDataProvider for enum binding [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:75-98]()
- **Proxy Management**: Expandable proxy settings with custom ProxyEditList control [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:122-138]()

### AppearanceSettingsView

The `AppearanceSettingsView` provides visual customization options using a grid-based layout with dynamic color previews and real-time configuration updates.

#### Component Layout Structure

```mermaid
graph TB
    subgraph "Color Controls"
        BWC["Background Color Button<br/>colorBrushWindow"]
        FCC["Font Color Button<br/>colorBrushFont"]
        CSC["ColorSelectionControl<br/>Color Picker Panel"]
    end
    
    subgraph "Typography Controls"
        FSS["FontSize OversizedNumberSpinner"]
        LSS["LineSpacing OversizedNumberSpinner"]
        TAC["TextAlignment ComboBox"]
        BTB["Bold ToggleButton"]
    end
    
    subgraph "Behavior Controls"
        ACT["AutoClearTexts ToggleButton"]
        EFC["ExcludeFromCapture ToggleButton"]
        KFT["KeepFormatting ToggleButton"]
        BOS["BackgroundOpacity Slider"]
    end
    
    BWC --> CSC
    FCC --> CSC
    ACT --> LSS
```

Key features include:

- **Dynamic Color Binding**: Color buttons use SolidColorBrush resources bound to ViewModel color properties [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-18]()
- **Conditional Visibility**: Auto-clear timing controls appear only when auto-clear is enabled [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:162-174]()
- **Real-time Preview**: Test button allows immediate preview of appearance changes [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:139-144]()

Sources: [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:14-140](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:16-192]()

## Main Display Components

### ChatWindowView

The `ChatWindowView` is the primary application window that displays translation results and provides system tray integration. It uses a transparent, borderless window design with dynamic styling.

#### Window Configuration

```mermaid
graph TB
    subgraph "Window Properties"
        AT["AllowsTransparency=True"]
        WS["WindowStyle=None"]
        ST["ShowInTaskbar=False"]
        RM["ResizeMode=CanResizeWithGrip"]
    end
    
    subgraph "Content Structure"
        TC["TrayControl<br/>System Tray Integration"]
        RTB["RichTextBox<br/>Translation Display"]
        TB["TextBlock<br/>Font Style Templates"]
    end
    
    subgraph "Dynamic Styling"
        BC["Background Color Binding"]
        BO["Background Opacity Binding"]
        FC["Font Color Binding"]
        FS["Font Size Binding"]
    end
    
    AT --> TC
    AT --> RTB
    BC --> RTB
    BO --> RTB
    FC --> TB
    FS --> TB
```

The window implements several sophisticated features:

- **Transparency and Overlay**: Fully transparent window with dynamic opacity control [src/Translumo/MVVM/Views/ChatWindowView.xaml:17-32]()
- **Font Template System**: Hidden TextBlock containing styled Run elements for font inheritance [src/Translumo/MVVM/Views/ChatWindowView.xaml:53-72]()
- **Event-driven Visibility**: Window visibility controlled through ViewModel binding with activation/deactivation events [src/Translumo/MVVM/Views/ChatWindowView.xaml:16-24]()

### OverlayWindow

The `OverlayWindow` provides a minimal transparent overlay for screen area selection operations.

```mermaid
graph LR
    subgraph "OverlayWindow Properties"
        BG["Background=Transparent"]
        AT["AllowsTransparency=True"]
        WS["WindowStyle=None"]
        ST["ShowInTaskbar=False"]
    end
    
    subgraph "Functionality"
        SA["Screen Area Selection"]
        UI["User Interaction Capture"]
        TR["Transparent Rendering"]
    end
    
    BG --> TR
    AT --> TR
    WS --> SA
    ST --> UI
```

This window serves as a foundation for selection area functionality with minimal overhead [src/Translumo/OverlayWindow.xaml:1-15]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:1-74](), [src/Translumo/OverlayWindow.xaml:1-15]()

## Data Binding Patterns

### Resource and Converter Usage

Translumo's UI components use several common patterns for data binding and resource management:

| Component | Converter Type | Purpose |
|-----------|---------------|---------|
| ChatWindowView | `BoldFontConverter` | Convert boolean to FontWeight |
| AppearanceSettingsView | `SliderPercentValueConverter` | Convert opacity values for slider |
| All Views | `BooleanToVisibilityConverter` | Control element visibility |

### Dynamic Resource Binding

```mermaid
graph LR
    subgraph "Resource Binding Pattern"
        VM["ViewModel Property"]
        SB["SolidColorBrush Resource"]
        UI["UI Element"]
        UPD["UI Updates"]
    end
    
    VM --> SB
    SB --> UI
    VM --> UPD
    UPD --> UI
    
    subgraph "Example: Color Binding"
        BGC["Model.BackgroundColor"]
        CBW["colorBrushWindow"]
        BTN["Color Button Background"]
    end
    
    BGC --> CBW
    CBW --> BTN
```

The color binding system demonstrates this pattern where ViewModel color properties are bound to SolidColorBrush resources, which then style UI elements [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-18]().

### Command Binding Architecture

```mermaid
graph TB
    subgraph "Command Patterns"
        CC["Color Change Commands"]
        PC["Proxy Commands"]
        TC["Test Commands"]
        SC["Settings Commands"]
    end
    
    subgraph "UI Triggers"
        CB["Color Buttons"]
        PB["Proxy Buttons"]
        TB["Test Button"]
        SB["Settings Buttons"]
    end
    
    subgraph "ViewModel Handlers"
        CCH["ChangeBackColorClickedCommand"]
        PAC["ProxyItemAddCommand"]
        STC["SendTestTextCommand"]
        PSC["ProxySettingsClickedCommand"]
    end
    
    CB --> CCH
    PB --> PAC
    TB --> STC
    SB --> PSC
```

Commands are bound directly to UI elements with parameter passing for context-sensitive operations [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:57-73]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:27-36](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:17-21](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:113-118]()

## Component Interaction Patterns

### Conditional UI Display

The UI components implement sophisticated conditional visibility patterns based on ViewModel state:

```mermaid
stateDiagram-v2
    [*] --> Collapsed
    Collapsed --> Visible : Property=True
    Visible --> Collapsed : Property=False
    
    state Visible {
        [*] --> FullPanel
        FullPanel --> ConditionalElements : SubProperty=True
        ConditionalElements --> FullPanel : SubProperty=False
    }
```

Examples include:
- Proxy settings panel visibility based on `ProxySettingsIsOpened` [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:125-126]()
- Auto-clear timing controls based on `AutoClearTexts` setting [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:166]()
- Color picker panel based on `ColorPickerIsOpened` [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:180]()

### Event Handling Integration

The UI components integrate multiple event handling patterns:

```mermaid
graph TB
    subgraph "Event Sources"
        WE["Window Events<br/>Activated/Deactivated"]
        BE["Button Events<br/>Click Handlers"]
        IE["Interaction Events<br/>Mouse/Focus"]
    end
    
    subgraph "Event Handlers"
        WEH["Window Event Handlers"]
        CEH["Command Event Handlers"]
        BEH["Behavior Event Handlers"]
    end
    
    subgraph "Response Actions"
        VC["Visibility Changes"]
        SC["State Changes"]
        UC["UI Updates"]
    end
    
    WE --> WEH
    BE --> CEH
    IE --> BEH
    
    WEH --> VC
    CEH --> SC
    BEH --> UC
```

The ChatWindowView demonstrates this with window activation events, mouse events, and command bindings working together [src/Translumo/MVVM/Views/ChatWindowView.xaml:16-50]().

Sources: [src/Translumo/MVVM/Views/ChatWindowView.xaml:34-50](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:125-138](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:176-190]()

---

# Page: Chat Window and Translation Display

# Chat Window and Translation Display

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/Configuration/ChatWindowConfiguration.cs](src/Translumo/Configuration/ChatWindowConfiguration.cs)
- [src/Translumo/MVVM/Models/DisplayAlignment.cs](src/Translumo/MVVM/Models/DisplayAlignment.cs)
- [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml](src/Translumo/MVVM/Views/ChatWindowView.xaml)
- [src/Translumo/OverlayWindow.xaml](src/Translumo/OverlayWindow.xaml)
- [src/Translumo/Themes/ComboBox.xaml](src/Translumo/Themes/ComboBox.xaml)

</details>



This document covers the main chat window that displays translated text in Translumo. It includes the XAML structure, styling system, configuration management, and the integration between the view and its associated view models. This window serves as the primary output interface where users see real-time translations.

For information about the settings interface that configures this window, see [Settings and Configuration UI](#4.2). For details about the overall UI architecture, see [User Interface Architecture](#2.3).

## Overview

The chat window is implemented as a borderless, semi-transparent overlay window that displays translation results. It uses a `RichTextBox` control for text rendering and supports extensive customization through a configuration system.

### Core Components Architecture

```mermaid
graph TB
    subgraph "UI Layer"
        CWV["ChatWindowView.xaml<br/>Main Window"]
        RTB["RichTextBox<br/>rtbChat"]
        TC["TrayControl<br/>System Tray Integration"]
        TB["TextBlock<br/>Font Templates"]
    end
    
    subgraph "Configuration Layer"
        CWC["ChatWindowConfiguration<br/>Appearance Settings"]
        ASV["AppearanceSettingsViewModel<br/>Settings Controller"]
        DA["DisplayAlignment<br/>Text Alignment Model"]
    end
    
    subgraph "Data Binding"
        BG["Background Binding<br/>Color + Opacity"]
        FONT["Font Binding<br/>Size, Weight, Color"]
        VIS["Visibility Binding<br/>Show/Hide State"]
        ALIGN["Alignment Binding<br/>Text Position"]
    end
    
    subgraph "Event System"
        LOAD["LoadedCommand<br/>Window Initialization"]
        MOUSE["MouseDown Events<br/>User Interaction"]
        ACTIV["Activation Events<br/>Focus Management"]
    end
    
    CWV --> RTB
    CWV --> TC
    CWV --> TB
    
    CWC --> BG
    CWC --> FONT
    CWC --> VIS
    CWC --> ALIGN
    
    ASV --> CWC
    ASV --> DA
    
    BG --> CWV
    FONT --> TB
    VIS --> CWV
    ALIGN --> TB
    
    LOAD --> CWV
    MOUSE --> RTB
    ACTIV --> CWV
```

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml:1-74](), [src/Translumo/Configuration/ChatWindowConfiguration.cs:1-120](), [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:1-132]()

## XAML Structure and Window Properties

The `ChatWindowView` is defined as a borderless, transparent overlay window with specific properties that enable it to function as a floating translation display.

### Window Configuration

```mermaid
graph LR
    subgraph "Window Properties"
        TRANS["AllowsTransparency=True<br/>Enable Alpha Blending"]
        STYLE["WindowStyle=None<br/>Remove Window Chrome"]
        TASK["ShowInTaskbar=False<br/>Hide from Taskbar"]
        RESIZE["ResizeMode=CanResizeWithGrip<br/>User Resizable"]
    end
    
    subgraph "Event Handlers"
        INIT["SourceInitialized<br/>Window Setup"]
        ACT["Activated/Deactivated<br/>Focus Events"]
        LOAD["Loaded Command<br/>Initialization"]
    end
    
    subgraph "Data Bindings"
        VIS["Visibility Binding<br/>ChatWindowIsVisible"]
        BG["Background Binding<br/>Color + Opacity"]
        TITLE["Title Binding<br/>ApplicationName"]
    end
    
    TRANS --> STYLE
    STYLE --> TASK
    TASK --> RESIZE
    
    INIT --> ACT
    ACT --> LOAD
    
    VIS --> BG
    BG --> TITLE
```

The window uses several key properties:
- `AllowsTransparency="True"` enables the semi-transparent overlay effect
- `WindowStyle="None"` removes the standard window chrome
- `ShowInTaskbar="False"` keeps the window hidden from the Windows taskbar
- `ResizeMode="CanResizeWithGrip"` allows users to resize the window

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml:17-24]()

### Content Structure

The window contains three main UI elements within a `Grid` container:

| Element | Purpose | Key Properties |
|---------|---------|----------------|
| `TrayControl` | System tray integration | Provides chat and settings commands |
| `RichTextBox` (rtbChat) | Main text display | Read-only, transparent background |
| `TextBlock` (templates) | Font styling templates | Hidden, used for data binding |

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml:40-72]()

## Configuration System

The `ChatWindowConfiguration` class manages all appearance and behavior settings for the chat window. It implements `BindableBase` for property change notifications and includes an event system for configuration updates.

### Configuration Properties

```mermaid
graph TB
    subgraph "Color Configuration"
        BC["BackgroundColor<br/>Color"]
        FC["FontColor<br/>Color"]
        BO["BackgroundOpacity<br/>float (0-1)"]
    end
    
    subgraph "Typography Configuration"
        FS["FontSize<br/>int (pixels)"]
        FB["FontBold<br/>bool"]
        LS["LineSpacing<br/>int"]
        TA["TextAlignment<br/>Left/Center/Right/Justify"]
    end
    
    subgraph "Behavior Configuration"
        EFC["ExcludeFromCaptue<br/>bool"]
        TPC["TextProcessing<br/>TextProcessingConfiguration"]
    end
    
    subgraph "Event System"
        ECE["ExcludeFromCaptueChanged<br/>EventHandler"]
    end
    
    BC --> BO
    FC --> FS
    FS --> FB
    FB --> LS
    LS --> TA
    
    EFC --> ECE
    TPC --> EFC
```

The configuration provides default values through a static `Default` property:

| Property | Default Value | Purpose |
|----------|---------------|---------|
| `BackgroundColor` | Black (0,0,0) | Window background |
| `FontColor` | White (255,255,255) | Text color |
| `BackgroundOpacity` | 0.65f | Transparency level |
| `FontSize` | 15 | Text size in pixels |
| `FontBold` | true | Bold text weight |
| `ExcludeFromCaptue` | true | Prevent self-capture |
| `LineSpacing` | 14 | Line height |
| `TextAlignment` | Left | Text alignment |

**Sources:** [src/Translumo/Configuration/ChatWindowConfiguration.cs:98-108]()

### Property Change Events

The configuration implements an event system for the `ExcludeFromCaptue` property, which is critical for preventing the translation window from being captured during screen analysis:

```
ExcludeFromCaptueChanged?.Invoke(this, EventArgs.Empty);
```

**Sources:** [src/Translumo/Configuration/ChatWindowConfiguration.cs:59-68]()

## Styling and Data Binding

The chat window uses WPF data binding extensively to connect the configuration properties to UI elements. The binding system enables real-time updates when settings are changed.

### Resource Definitions

The window defines several key resources for styling:

```mermaid
graph LR
    subgraph "Static Resources"
        BFC["brushFontColor<br/>SolidColorBrush"]
        BFC_BIND["Bound to FontColor<br/>Configuration Property"]
        
        BG_BRUSH["Window.Background<br/>SolidColorBrush"]
        BG_BIND["Bound to BackgroundColor<br/>+ BackgroundOpacity"]
    end
    
    subgraph "Converters"
        BFC_CONV["BoldFontConverter<br/>bool to FontWeight"]
        VIS_CONV["BooleanToVisibilityConverter<br/>bool to Visibility"]
    end
    
    BFC --> BFC_BIND
    BG_BRUSH --> BG_BIND
    BFC_CONV --> BFC_BIND
    VIS_CONV --> BG_BIND
```

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml:26-33]()

### Font Template System

The window uses hidden `TextBlock` elements as templates for applying consistent styling across different text types:

| Template | Purpose | Styling |
|----------|---------|---------|
| `fontRunInstance` | Normal text | Size, weight, and color from configuration |
| `fontRunErrorInstance` | Error messages | Fixed size 14, error brush color |
| `fontRunInfoInstance` | Info messages | Fixed size 14, italic, primary color |

These templates are bound to configuration properties and used by the text rendering system.

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml:53-72]()

## Appearance Settings Integration

The `AppearanceSettingsViewModel` provides the interface for users to customize the chat window appearance. It manages color picker interactions and provides test functionality.

### Settings Management Flow

```mermaid
graph TB
    subgraph "User Interaction"
        USER["User Clicks<br/>Color Button"]
        TEST["Send Test Text<br/>Button"]
    end
    
    subgraph "AppearanceSettingsViewModel"
        CBC["ChangeBackColorClickedCommand<br/>Background Color"]
        CFC["ChangeFontColorClickedCommand<br/>Font Color"]
        STT["SendTestTextCommand<br/>Test Message"]
        CPC["ColorIsPickedCommand<br/>Apply/Cancel"]
    end
    
    subgraph "Color Picker System"
        CP["ColorPickerIsOpened<br/>bool Property"]
        SC["SelectedColor<br/>Color Property"]
        CS["_newColorSetter<br/>Action Delegate"]
    end
    
    subgraph "Configuration Update"
        CWC_UPD["ChatWindowConfiguration<br/>Property Updates"]
        NOTIFY["PropertyChanged<br/>Notifications"]
    end
    
    USER --> CBC
    USER --> CFC
    TEST --> STT
    
    CBC --> CP
    CFC --> CP
    CP --> SC
    SC --> CS
    
    CPC --> CWC_UPD
    CWC_UPD --> NOTIFY
    
    STT --> CWC_UPD
```

### Test Text Functionality

The settings view model includes a test feature that sends sample text to verify appearance changes:

```
_chatMediator.SendText($"Translated test text was sent", true);
```

This allows users to preview their styling changes in real-time.

**Sources:** [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:84-87]()

### Text Alignment Options

The system provides text alignment options through the `DisplayAlignment` model, which maps `TextAlignment` enum values to localized display strings:

```mermaid
graph LR
    subgraph "Alignment System"
        TA_ENUM["TextAlignment Enum<br/>Left/Center/Right/Justify"]
        DA_MODEL["DisplayAlignment Model<br/>Enum + Display Text"]
        LOC["LocalizationManager<br/>Translated Labels"]
    end
    
    subgraph "UI Binding"
        CB["ComboBox<br/>Alignment Selector"]
        BIND["ItemsSource Binding<br/>AvailableAlignments"]
    end
    
    TA_ENUM --> DA_MODEL
    LOC --> DA_MODEL
    DA_MODEL --> BIND
    BIND --> CB
```

**Sources:** [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:63-66](), [src/Translumo/MVVM/Models/DisplayAlignment.cs:1-36]()

---

# Page: Settings and Configuration UI

# Settings and Configuration UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/Configuration/ChatWindowConfiguration.cs](src/Translumo/Configuration/ChatWindowConfiguration.cs)
- [src/Translumo/MVVM/Models/DisplayAlignment.cs](src/Translumo/MVVM/Models/DisplayAlignment.cs)
- [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs)
- [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml](src/Translumo/MVVM/Views/AppearanceSettingsView.xaml)
- [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml](src/Translumo/MVVM/Views/LanguagesSettingsView.xaml)
- [src/Translumo/Themes/ComboBox.xaml](src/Translumo/Themes/ComboBox.xaml)

</details>



## Purpose and Scope

This document covers the user interface components responsible for configuring Translumo's translation and appearance settings. The settings UI provides users with controls to customize language pairs, translation services, visual appearance, text processing options, and proxy configurations. For information about the underlying language configuration system, see [Language System](#2.2). For details about how these settings affect the main translation display, see [Chat Window and Translation Display](#4.1).

The settings UI consists of two primary views: `LanguagesSettingsView` for translation-related configuration and `AppearanceSettingsView` for visual customization. These components follow the MVVM pattern and integrate with the application's configuration system to provide real-time settings management.

## Settings UI Architecture

The settings system is built around two main UserControl components that provide comprehensive configuration capabilities:

```mermaid
graph TB
    subgraph "Settings UI Components"
        LSV["LanguagesSettingsView<br/>(Language Configuration)"]
        ASV["AppearanceSettingsView<br/>(Visual Configuration)"]
    end
    
    subgraph "ViewModels"
        LSVM["LanguagesSettingsViewModel<br/>(Language Logic)"]
        ASVM["AppearanceSettingsViewModel<br/>(Appearance Logic)"]
    end
    
    subgraph "Configuration Models"
        TC["TranslationConfiguration<br/>(Service Settings)"]
        CWC["ChatWindowConfiguration<br/>(Appearance Settings)"]
        TPC["TextProcessingConfiguration<br/>(Text Processing)"]
    end
    
    subgraph "UI Controls"
        CB["ComboBox Controls<br/>(Language/Service Selection)"]
        CS["ColorSelectionControl<br/>(Color Picker)"]
        PEL["ProxyEditList<br/>(Proxy Management)"]
        ONS["OversizedNumberSpinner<br/>(Numeric Input)"]
    end
    
    LSV --> LSVM
    ASV --> ASVM
    
    LSVM --> TC
    ASVM --> CWC
    CWC --> TPC
    
    LSV --> CB
    LSV --> PEL
    ASV --> CS
    ASV --> ONS
    ASV --> CB
    
    style LSV fill:#e3f2fd
    style ASV fill:#f3e5f5
    style CWC fill:#e8f5e8
```

Sources: [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:1-140](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:1-192](), [src/Translumo/Configuration/ChatWindowConfiguration.cs:1-120](), [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:1-132]()

## Language Settings Interface

The `LanguagesSettingsView` provides comprehensive controls for configuring translation-related settings, including language selection, translator choice, TTS system selection, and proxy configuration.

### Language Selection Controls

The language settings interface contains several key components for translation configuration:

| Control Type | Binding | Purpose |
|--------------|---------|---------|
| Source Language ComboBox | `AvailableLanguages` → `TranslateFromLang` | Select source language for OCR |
| Target Language ComboBox | `AvailableTranslationLanguages` → `TranslateToLang` | Select target language for translation |
| Translator ComboBox | `Translators` enum → `Model.Translator` | Choose translation service |
| TTS System ComboBox | `TTSEngines` enum → `TtsSystem` | Select text-to-speech engine |

The language ComboBoxes use `DisplayMemberPath="DisplayName"` and `SelectedValuePath="LanguageDescriptor.Language"` to provide user-friendly language names while binding to internal language identifiers [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:48-67]().

### Proxy Configuration Section

The proxy settings are organized within a `GroupBox` that includes:

- Informational text explaining proxy usage [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:108-112]()
- A button to open proxy settings [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:113-118]()
- A `ProxyEditList` control for managing proxy entries [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:127-137]()

The proxy list visibility is controlled by the `ProxySettingsIsOpened` property and uses a `BooleanToVisibilityConverter` [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:126]().

Sources: [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:41-121](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:122-139]()

## Appearance Settings Interface

The `AppearanceSettingsView` provides extensive visual customization options organized in a two-column grid layout with specialized controls for different setting types.

### Visual Configuration Controls

```mermaid
graph TB
    subgraph "Appearance Settings UI Structure"
        Grid["Grid Layout<br/>(2 Columns)"]
        
        subgraph "Column 0: Main Settings"
            CC["Color Controls<br/>(Background/Font)"]
            NS["Number Spinners<br/>(Size/Spacing)"]
            CB_A["ComboBox<br/>(Text Alignment)"]
            TB["Toggle Buttons<br/>(Boolean Settings)"]
            SL["Slider<br/>(Opacity Control)"]
        end
        
        subgraph "Column 1: Extended Panels"
            CSC["ColorSelectionControl<br/>(Color Picker Panel)"]
        end
    end
    
    subgraph "Configuration Model"
        CWC_Model["ChatWindowConfiguration"]
        TPC_Model["TextProcessingConfiguration"]
    end
    
    Grid --> CC
    Grid --> NS
    Grid --> CB_A
    Grid --> TB
    Grid --> SL
    Grid --> CSC
    
    CC --> CWC_Model
    NS --> CWC_Model
    CB_A --> CWC_Model
    TB --> CWC_Model
    TB --> TPC_Model
    SL --> CWC_Model
    CSC --> CWC_Model
    
    style CWC_Model fill:#e8f5e8
    style CSC fill:#fff3e0
```

### Color and Visual Properties

The appearance settings include several categories of visual controls:

**Color Configuration:**
- Background color button with `colorBrushWindow` brush binding [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:54-60]()
- Font color button with `colorBrushFont` brush binding [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:68-74]()
- Color picker panel that appears conditionally [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:181-189]()

**Typography Controls:**
- Font size using `OversizedNumberSpinner` with max value 80 [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:80-84]()
- Line spacing using `OversizedNumberSpinner` with max value 50 [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:90-94]()
- Bold font toggle button [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:151-152]()
- Text alignment ComboBox with `AvailableAlignments` binding [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:102-109]()

**Advanced Settings:**
- Window opacity slider with `SliderPercentValueConverter` [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:133-138]()
- Auto-clear texts toggle with conditional delay spinner [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:116-174]()
- Exclude from capture toggle for window transparency [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:127-130]()

Sources: [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:49-175](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:176-191]()

## Configuration Data Flow

The settings UI implements a comprehensive data binding system that connects user interface controls to configuration models:

```mermaid
graph LR
    subgraph "UI Layer"
        LSV_UI["LanguagesSettingsView<br/>XAML Controls"]
        ASV_UI["AppearanceSettingsView<br/>XAML Controls"]
    end
    
    subgraph "ViewModel Layer"
        ASVM_VM["AppearanceSettingsViewModel<br/>IAdditionalPanelController"]
        Commands["ICommand Implementations<br/>(Color/Test Commands)"]
    end
    
    subgraph "Configuration Models"
        CWC_Config["ChatWindowConfiguration<br/>BindableBase"]
        TPC_Config["TextProcessingConfiguration<br/>Nested in CWC"]
        Properties["Configuration Properties<br/>(Colors, Sizes, Flags)"]
    end
    
    subgraph "UI State Management"
        ColorPicker["ColorPickerIsOpened<br/>(Panel Visibility)"]
        SelectedColor["SelectedColor<br/>(Color Picker State)"]
        Events["Property Change Events<br/>(INotifyPropertyChanged)"]
    end
    
    LSV_UI --> CWC_Config
    ASV_UI --> ASVM_VM
    ASVM_VM --> CWC_Config
    ASVM_VM --> Commands
    ASVM_VM --> ColorPicker
    ASVM_VM --> SelectedColor
    
    CWC_Config --> TPC_Config
    CWC_Config --> Properties
    CWC_Config --> Events
    
    Properties --> Events
    Events --> LSV_UI
    Events --> ASV_UI
    
    style CWC_Config fill:#e8f5e8
    style ASVM_VM fill:#f3e5f5
    style Events fill:#fff3e0
```

### Configuration Model Structure

The `ChatWindowConfiguration` class serves as the primary configuration model, implementing `BindableBase` for property change notifications [src/Translumo/Configuration/ChatWindowConfiguration.cs:10]():

**Core Visual Properties:**
- `BackgroundColor` and `FontColor` as `Color` values [src/Translumo/Configuration/ChatWindowConfiguration.cs:14-30]()
- `BackgroundOpacity` as float with range validation [src/Translumo/Configuration/ChatWindowConfiguration.cs:32-39]()
- `FontSize`, `LineSpacing` as integers [src/Translumo/Configuration/ChatWindowConfiguration.cs:41-77]()
- `FontBold` and `ExcludeFromCaptue` as boolean flags [src/Translumo/Configuration/ChatWindowConfiguration.cs:50-68]()

**Text Processing Integration:**
The configuration includes a nested `TextProcessingConfiguration` marked with `[MapInternal]` attribute [src/Translumo/Configuration/ChatWindowConfiguration.cs:88-96](), providing settings for text processing behavior.

**Default Configuration:**
A static `Default` property provides sensible defaults including black background, white font, 65% opacity, and 15px font size [src/Translumo/Configuration/ChatWindowConfiguration.cs:98-108]().

Sources: [src/Translumo/Configuration/ChatWindowConfiguration.cs:10-119](), [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:18-66]()

## ViewModel Implementation

The `AppearanceSettingsViewModel` implements the `IAdditionalPanelController` interface to manage expandable UI panels and color picker functionality.

### Panel State Management

The ViewModel manages UI state through several key mechanisms:

**Color Picker Management:**
- `ColorPickerIsOpened` property controls color picker panel visibility [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:30-38]()
- `PanelStateIsChanged` event notifies the parent window of panel state changes [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:20]()
- Color picker state is tracked per trigger control to allow toggling [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:108-113]()

**Command Implementation:**
- `ChangeBackColorClickedCommand` and `ChangeFontColorClickedCommand` handle color button clicks [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:46-47]()
- `SendTestTextCommand` provides preview functionality [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:48]()
- `ColorIsPickedCommand` handles color selection completion [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:49]()

### Text Alignment Display Model

The `DisplayAlignment` class provides localized display text for `TextAlignment` enum values [src/Translumo/MVVM/Models/DisplayAlignment.cs:6-35](), enabling user-friendly text alignment selection with automatic localization support [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:63-72]().

Sources: [src/Translumo/MVVM/ViewModels/AppearanceSettingsViewModel.cs:18-131](), [src/Translumo/MVVM/Models/DisplayAlignment.cs:1-36]()

## Control Styling and Theming

The settings UI uses consistent styling based on Material Design principles with custom ComboBox styling defined in the theme system.

### ComboBox Standardization

The `ComboBoxBase` style provides consistent appearance across language and appearance settings [src/Translumo/Themes/ComboBox.xaml:3-5](), inheriting from `MaterialDesignComboBox` with a standardized width of 130 pixels.

**Style Applications:**
- Language selection ComboBoxes use `ComboBoxBase` style [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:54]()
- Appearance alignment ComboBox uses `ComboBoxBase` style [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:109]()
- Service selection ComboBoxes use `MaterialDesignComboBox` directly [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:80]()

The theming system ensures visual consistency while maintaining functional clarity across all configuration interfaces.

Sources: [src/Translumo/Themes/ComboBox.xaml:1-6](), [src/Translumo/MVVM/Views/LanguagesSettingsView.xaml:54](), [src/Translumo/MVVM/Views/AppearanceSettingsView.xaml:109]()

---

# Page: Selection Area Window

# Selection Area Window

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/SelectionAreaWindow.xaml](src/Translumo/SelectionAreaWindow.xaml)
- [src/Translumo/SelectionAreaWindow.xaml.cs](src/Translumo/SelectionAreaWindow.xaml.cs)

</details>



## Purpose and Scope

The Selection Area Window is a fullscreen overlay component that enables users to interactively select rectangular screen regions for OCR and translation processing. This document covers the window's XAML structure, mouse interaction handling, and integration with Translumo's translation pipeline.

For information about the overall translation processing pipeline that uses these selected areas, see [Core Processing Pipeline](#2.1). For details about the main chat window that displays translation results, see [Chat Window and Translation Display](#4.1).

## Window Structure and Configuration

The `SelectionAreaWindow` is implemented as a WPF window with specialized properties for fullscreen overlay functionality. The window configuration creates a semi-transparent black overlay that covers the entire screen.

### Window Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `AllowsTransparency` | `True` | Enables semi-transparent overlay effect |
| `Background` | `Black` | Provides darkened backdrop |
| `Opacity` | `0.3` | Creates subtle screen dimming |
| `WindowState` | `Maximized` | Covers entire screen |
| `WindowStyle` | `None` | Removes title bar and borders |
| `ShowInTaskbar` | `False` | Hides from taskbar |
| `ResizeMode` | `NoResize` | Prevents window resizing |

The window layout consists of a `Grid` container with a `Canvas` that holds the selection rectangle visualization.

```mermaid
graph TB
    SAW["SelectionAreaWindow"]
    Grid["theGrid (Grid)"]
    Canvas["Canvas"]
    Rect["selectionBox (Rectangle)"]
    
    SAW --> Grid
    Grid --> Canvas
    Canvas --> Rect
    
    Grid -.-> MouseEvents["Mouse Events:<br/>MouseDown, MouseMove, MouseUp"]
    SAW -.-> KeyEvents["Keyboard Events:<br/>KeyDown"]
    SAW -.-> WindowEvents["Window Events:<br/>Activated, Loaded"]
```

*Sources: [src/Translumo/SelectionAreaWindow.xaml:1-35]()*

## Operating Modes

The `SelectionAreaWindow` supports two distinct operating modes controlled by the `_readonlyMode` field:

### Selection Mode (Interactive)
- **Constructor**: `SelectionAreaWindow()`
- **Behavior**: Allows user to draw selection rectangle with mouse
- **Purpose**: Initial area selection for new translation regions

### Readonly Mode (Display Only)
- **Constructor**: `SelectionAreaWindow(RectangleF rectangle)`
- **Behavior**: Displays predefined rectangle, exits on any interaction
- **Purpose**: Visual confirmation of existing selection areas

```mermaid
flowchart TD
    Constructor{{"Constructor Called"}}
    DefaultCtor["SelectionAreaWindow()"]
    RectCtor["SelectionAreaWindow(RectangleF)"]
    
    SelectionMode["Selection Mode<br/>_readonlyMode = false"]
    ReadonlyMode["Readonly Mode<br/>_readonlyMode = true<br/>SelectedArea = rectangle"]
    
    MouseDown["Mouse Down Event"]
    AnyInput["Any Mouse/Key Input"]
    
    DrawRect["Enable Rectangle Drawing"]
    ExitImmediate["CloseDialog(true)"]
    
    Constructor --> DefaultCtor
    Constructor --> RectCtor
    
    DefaultCtor --> SelectionMode
    RectCtor --> ReadonlyMode
    
    SelectionMode --> MouseDown
    ReadonlyMode --> AnyInput
    
    MouseDown --> DrawRect
    AnyInput --> ExitImmediate
```

*Sources: [src/Translumo/SelectionAreaWindow.xaml.cs:23-34]()*

## Mouse Interaction Handling

The selection rectangle drawing is implemented through coordinated mouse event handlers that track mouse state and update the visual selection box.

### Selection Process Flow

```mermaid
sequenceDiagram
    participant User
    participant Grid as "theGrid"
    participant SelectionBox as "selectionBox"
    participant Window as "SelectionAreaWindow"
    
    User->>Grid: Mouse Down (Left Button)
    Grid->>Window: Grid_MouseDown()
    Window->>Window: _mouseIsDown = true
    Window->>Window: Store _relativeInitialPos
    Window->>Grid: CaptureMouse()
    Window->>SelectionBox: DrawSelection() - Initial
    Window->>SelectionBox: Set Visibility.Visible
    
    loop Mouse Movement
        User->>Grid: Mouse Move
        Grid->>Window: Grid_MouseMove()
        Window->>SelectionBox: Update Position/Size
    end
    
    User->>Grid: Mouse Up
    Grid->>Window: Grid_MouseUp()
    Window->>Window: Calculate SelectedArea
    Window->>SelectionBox: Set Visibility.Collapsed
    Window->>Grid: ReleaseMouseCapture()
    Window->>Window: CloseDialog(false)
```

### Coordinate System Management

The window handles coordinate transformations between relative window coordinates and absolute screen coordinates:

- **Relative Coordinates**: Used for visual rectangle positioning within the window
- **Screen Coordinates**: Used for the final `SelectedArea` result that other components consume

Key coordinate transformation methods:
- `PointToScreen()`: Converts window-relative coordinates to screen coordinates
- `PointFromScreen()`: Converts screen coordinates to window-relative coordinates

*Sources: [src/Translumo/SelectionAreaWindow.xaml.cs:36-126]()*

## Rectangle Calculation and Visualization

### Dynamic Rectangle Updates

The `Grid_MouseMove` event handler implements real-time rectangle updates during mouse dragging. The algorithm handles all four possible drag directions by comparing initial and current mouse positions:

```mermaid
flowchart TD
    MouseMove["Grid_MouseMove()"]
    CheckDown{"_mouseIsDown?"}
    GetPos["mousePos = e.GetPosition(theGrid)"]
    
    CheckX{"_relativeInitialPos.X < mousePos.X?"}
    SetLeftX1["Canvas.SetLeft(selectionBox, _relativeInitialPos.X)<br/>Width = mousePos.X - _relativeInitialPos.X"]
    SetLeftX2["Canvas.SetLeft(selectionBox, mousePos.X)<br/>Width = _relativeInitialPos.X - mousePos.X"]
    
    CheckY{"_relativeInitialPos.Y < mousePos.Y?"}
    SetTopY1["Canvas.SetTop(selectionBox, _relativeInitialPos.Y)<br/>Height = mousePos.Y - _relativeInitialPos.Y"]
    SetTopY2["Canvas.SetTop(selectionBox, mousePos.Y)<br/>Height = _relativeInitialPos.Y - mousePos.Y"]
    
    MouseMove --> CheckDown
    CheckDown -->|true| GetPos
    CheckDown -->|false| Return["Return"]
    
    GetPos --> CheckX
    CheckX -->|true| SetLeftX1
    CheckX -->|false| SetLeftX2
    
    SetLeftX1 --> CheckY
    SetLeftX2 --> CheckY
    
    CheckY -->|true| SetTopY1
    CheckY -->|false| SetTopY2
```

### Final Area Calculation

The `CalculateArea` method converts the selection coordinates to a `RectangleF` structure that represents the selected screen region:

```csharp
// From SelectionAreaWindow.xaml.cs:88-94
private RectangleF CalculateArea(Point firstPoint, Point secondPoint)
{
    return new RectangleF((int)Math.Min(firstPoint.X, secondPoint.X),
        (int)Math.Min(firstPoint.Y, secondPoint.Y),
        (int)Math.Abs(firstPoint.X - secondPoint.X),
        (int)Math.Abs(firstPoint.Y - secondPoint.Y));
}
```

*Sources: [src/Translumo/SelectionAreaWindow.xaml.cs:88-125]()*

## Integration with Translation Pipeline

The `SelectionAreaWindow` serves as an input component in Translumo's translation processing workflow. The selected area coordinates are consumed by downstream components for screen capture and OCR processing.

### Component Integration

```mermaid
graph LR
    User["User Input<br/>(Hotkey/Menu)"]
    SAW["SelectionAreaWindow"]
    Result["SelectedArea<br/>(RectangleF)"]
    Capture["Screen Capture<br/>Component"]
    OCR["OCR Processing<br/>Pipeline"]
    
    User --> SAW
    SAW --> Result
    Result --> Capture
    Capture --> OCR
    
    SAW -.-> DialogResult["DialogResult<br/>(bool success)"]
```

### Window Lifecycle

The window operates as a modal dialog with the following lifecycle:

1. **Initialization**: Window created in appropriate mode
2. **User Interaction**: Mouse/keyboard events processed
3. **Area Calculation**: Final rectangle computed from user selection
4. **Dialog Closure**: `DialogResult` set based on success/cancellation
5. **Result Consumption**: `SelectedArea` property accessed by calling component

The `CloseDialog` method manages the window's termination state:
- `CloseDialog(false)`: Successful selection, `DialogResult = true`
- `CloseDialog(true)`: Cancelled selection, `DialogResult = false`

*Sources: [src/Translumo/SelectionAreaWindow.xaml.cs:128-156]()*

## Event Handling and User Experience

### Keyboard Support

The window responds to keyboard input for cancellation functionality:
- **Selection Mode**: Keyboard input ignored during active selection
- **Readonly Mode**: Any key press closes the window immediately

### Window Activation Behavior

The `Window_Activated` event ensures the selection window remains on top of all other windows by setting `Topmost = true`. This prevents other applications from interfering with the selection process.

### Visual Feedback

The selection rectangle provides real-time visual feedback with:
- **Fill**: White color (`Color.FromRgb(255, 255, 255)`)
- **Stroke**: Black border with 1px thickness
- **Visibility**: Hidden by default, shown during selection, hidden on completion

*Sources: [src/Translumo/SelectionAreaWindow.xaml.cs:134-156]()*

---

# Page: Input Systems

# Input Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/AssemblyInfo.cs](src/Translumo/AssemblyInfo.cs)
- [src/Translumo/HotKeys/HotKey.cs](src/Translumo/HotKeys/HotKey.cs)
- [src/Translumo/HotKeys/HotKeysConfiguration.cs](src/Translumo/HotKeys/HotKeysConfiguration.cs)
- [src/Translumo/HotKeys/HotKeysServiceManager.cs](src/Translumo/HotKeys/HotKeysServiceManager.cs)
- [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs)
- [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs](src/Translumo/MVVM/Views/ChatWindowView.xaml.cs)
- [src/Translumo/Utils/UIElementExtensions.cs](src/Translumo/Utils/UIElementExtensions.cs)

</details>



This document covers Translumo's comprehensive input handling system, which provides multiple ways for users to control the application through keyboard shortcuts, gamepad inputs, and mouse interactions. The input system enables global hotkeys for translation control, gamepad support for accessibility, and mouse-based window management.

For information about UI components that display input configurations, see [Settings and Configuration UI](#4.2). For details about the hotkey-specific settings interface, see [Hotkey System](#5.1).

## System Overview

Translumo's input system consists of three primary components working together to provide flexible user control:

```mermaid
graph TB
    subgraph "Input Sources"
        KB["Keyboard Input<br/>Global Hotkeys"]
        GP["Gamepad Input<br/>XInput Controllers"]
        MS["Mouse Input<br/>Window Interactions"]
    end
    
    subgraph "Input Management"
        HKSM["HotKeysServiceManager<br/>Central Coordinator"]
        CIP["IControllerInputProvider<br/>Gamepad Abstraction"]
        UIExt["UIElementExtensions<br/>Controller Integration"]
    end
    
    subgraph "Configuration"
        HKC["HotKeysConfiguration<br/>Key Mappings"]
        HKSVM["HotkeysSettingsViewModel<br/>UI Management"]
    end
    
    subgraph "Application Actions"
        CW["Chat Window<br/>Show/Hide/Drag"]
        SA["Selection Area<br/>Define/Show"]
        TS["Translation State<br/>Start/Stop"]
        SET["Settings<br/>Open/Close"]
        WS["Window Style<br/>Change"]
    end
    
    KB --> HKSM
    GP --> CIP
    CIP --> HKSM
    MS --> CW
    
    HKSM --> HKC
    HKSM --> CW
    HKSM --> SA
    HKSM --> TS
    HKSM --> SET
    HKSM --> WS
    
    HKC --> HKSVM
    CIP --> UIExt
    
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style HKC fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:11-252](), [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-172](), [src/Translumo/Utils/UIElementExtensions.cs:13-87]()

## Hotkey System Architecture

The hotkey system provides global keyboard shortcuts that work system-wide, even when Translumo is not the active application. It uses Windows API functions to register global hotkeys and handle their events.

```mermaid
graph TB
    subgraph "Hotkey Registration"
        HK["HotKey Class<br/>Individual Hotkey"]
        RegAPI["Windows API<br/>RegisterHotKey"]
        UnregAPI["Windows API<br/>UnregisterHotKey"]
        CD["ComponentDispatcher<br/>Message Handler"]
    end
    
    subgraph "Hotkey Management"
        HKSM["HotKeysServiceManager<br/>Coordinator"]
        RegHK["_registeredHotKeys<br/>Dictionary<string, HotKey>"]
        RegGHK["_registeredGamepadHotKeys<br/>Dictionary<string, GamepadHotKey>"]
    end
    
    subgraph "Event Handling"
        EVT1["SelectAreaKeyPressed"]
        EVT2["ChatVisibilityKeyPressed"]
        EVT3["TranslationStateKeyPressed"]
        EVT4["SettingVisibilityKeyPressed"]
        EVT5["ShowSelectionAreaKeyPressed"]
        EVT6["OnceTranslateKeyPressed"]
        EVT7["WindowStyleChangeKeyPressed"]
    end
    
    subgraph "Action Callbacks"
        CB1["OnSelectAreaPressed"]
        CB2["OnChatVisibilityPressed"]
        CB3["OnTranslationStatePressed"]
        CB4["OnSettingVisibilityPressed"]
        CB5["OnShowSelectionAreaPressed"]
        CB6["OnOnceTranslatePressed"]
        CB7["OnWindowStyleChangePressed"]
    end
    
    HKSM --> RegHK
    HKSM --> RegGHK
    RegHK --> HK
    HK --> RegAPI
    HK --> CD
    
    CD --> CB1
    CD --> CB2
    CD --> CB3
    CD --> CB4
    CD --> CB5
    CD --> CB6
    CD --> CB7
    
    CB1 --> EVT1
    CB2 --> EVT2
    CB3 --> EVT3
    CB4 --> EVT4
    CB5 --> EVT5
    CB6 --> EVT6
    CB7 --> EVT7
    
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style HK fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKey.cs:10-179](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:203-250]()

### Key Hotkey Actions

The system supports seven primary hotkey actions, each mapped to both keyboard and gamepad inputs:

| Action | Default Keyboard | Purpose |
|--------|------------------|---------|
| `SelectAreaKey` | Alt+Q | Select screen area for translation |
| `ChatVisibilityKey` | Alt+T | Toggle chat window visibility |
| `TranslationStateKey` | ~ (Tilde) | Start/stop translation mode |
| `SettingVisibilityKey` | Alt+G | Open/close settings window |
| `ShowSelectionAreaKey` | Alt+Y | Highlight current selection area |
| `OnceTranslateKey` | Shift+F | Perform single translation |
| `WindowStyleChangeKey` | Ctrl+T | Change chat window style |

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:9-26]()

## Gamepad Support

Translumo includes comprehensive gamepad support through XInput, allowing users to control the application using Xbox-compatible controllers. This system runs parallel to keyboard hotkeys and provides the same functionality.

```mermaid
graph TB
    subgraph "Gamepad Input Layer"
        XInput["XInput API<br/>Controller Detection"]
        CIP["IControllerInputProvider<br/>Input Abstraction"]
        CS["IControllerService<br/>State Management"]
    end
    
    subgraph "Gamepad Hotkey System"
        GHK["GamepadHotKey<br/>Individual Mapping"]
        GHKI["GamepadHotKeyInfo<br/>Configuration Data"]
        GKC["GamepadKeyCode<br/>Button Enumeration"]
    end
    
    subgraph "Integration with Keyboard"
        HKSM["HotKeysServiceManager<br/>Unified Management"]
        Assoc["Key Association<br/>Keyboard ↔ Gamepad"]
        Suspend["Suspension Logic<br/>Prevent Conflicts"]
    end
    
    subgraph "UI Integration"
        UIExt["UIElementExtensions<br/>Controller Events"]
        Sub["SubscribeControllerKeyDown"]
        Unsub["UnsubscribeControllerKeyDown"]
    end
    
    XInput --> CIP
    CIP --> CS
    CIP --> GHK
    GHK --> GHKI
    GHKI --> GKC
    
    CIP --> HKSM
    HKSM --> Assoc
    Assoc --> Suspend
    
    CIP --> UIExt
    UIExt --> Sub
    UIExt --> Unsub
    
    style CIP fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:24-55](), [src/Translumo/Utils/UIElementExtensions.cs:24-86]()

### Gamepad-Keyboard Coordination

The system implements intelligent coordination between gamepad and keyboard inputs to prevent conflicts:

- When a gamepad button is assigned to an action, the corresponding keyboard hotkey is automatically suspended
- Each keyboard action has an associated gamepad action through the `_keyNamesLink` mapping
- The `SuspendAssociativeHotKey` method [src/Translumo/HotKeys/HotKeysServiceManager.cs:142-154]() ensures only one input method is active per action

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:36-45](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:156-166]()

## Mouse Interactions

Mouse input primarily handles window management and UI interactions within Translumo's interface.

### Window Dragging

The chat window supports mouse-based dragging functionality:

```csharp
private void rtbChat_MouseDown(object sender, MouseButtonEventArgs e)
{
    if (e.ChangedButton == MouseButton.Left)
    {
        this.DragMove();
    }
}
```

This allows users to reposition the chat window by clicking and dragging anywhere on the text area.

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs:65-71]()

### Window Activation Behavior

The chat window implements always-on-top behavior with specific activation handling:

```csharp
private void Window_Activated(object sender, EventArgs e)
{
    this.Topmost = true;
}

private void Window_Deactivated(object sender, EventArgs e)
{
    this.Topmost = true;
    this.Activate();
}
```

**Sources:** [src/Translumo/MVVM/Views/ChatWindowView.xaml.cs:73-82]()

## Configuration Management

The input configuration system provides persistent storage and runtime management of all input mappings through a centralized configuration model.

```mermaid
graph TB
    subgraph "Configuration Data Model"
        HKC["HotKeysConfiguration<br/>Main Config Class"]
        HKI["HotKeyInfo<br/>Keyboard Mapping"]
        GHKI["GamepadHotKeyInfo<br/>Gamepad Mapping"]
        KM["KeyModifier<br/>Modifier Flags"]
        GKC["GamepadKeyCode<br/>Button Enumeration"]
    end
    
    subgraph "Default Values"
        Def["HotKeysConfiguration.Default<br/>Factory Method"]
        DefKB["Default Keyboard<br/>Mappings"]
        DefGP["Default Gamepad<br/>None Assignments"]
    end
    
    subgraph "Runtime Management"
        HKSVM["HotkeysSettingsViewModel<br/>UI Controller"]
        HKM["HotKeyModel<br/>UI Data Model"]
        PropChange["PropertyChanged<br/>Event Handling"]
    end
    
    subgraph "Persistence"
        Save["Configuration Save"]
        Load["Configuration Load"]
        Bind["Property Binding"]
    end
    
    HKC --> HKI
    HKC --> GHKI
    HKI --> KM
    GHKI --> GKC
    
    Def --> DefKB
    Def --> DefGP
    
    HKSVM --> HKM
    HKM --> PropChange
    PropChange --> HKC
    
    HKC --> Save
    Load --> HKC
    HKC --> Bind
    
    style HKC fill:#f3e5f5,stroke:#4a148c,stroke-width:3px
    style HKSVM fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-172](), [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:15-135]()

### Configuration Structure

The `HotKeysConfiguration` class maintains parallel sets of properties for keyboard and gamepad inputs:

| Keyboard Property | Gamepad Property | Function |
|------------------|------------------|----------|
| `ChatVisibilityKey` | `ChatVisibilityGamepadKey` | Toggle chat window |
| `SelectAreaKey` | `SelectAreaGamepadKey` | Select translation area |
| `TranslationStateKey` | `TranslationStateGamepadKey` | Start/stop translation |
| `SettingVisibilityKey` | `SettingVisibilityGamepadKey` | Open settings |
| `ShowSelectionAreaKey` | `ShowSelectionAreaGamepadKey` | Show selection area |
| `OnceTranslateKey` | `OnceTranslateGamepadKey` | Single translation |
| `WindowStyleChangeKey` | `WindowStyleChangeGamepadKey` | Change window style |

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:28-154]()

## Input Event Flow

The complete flow from input detection to application action follows this pattern:

```mermaid
sequenceDiagram
    participant U as "User Input"
    participant API as "Windows API"
    participant HK as "HotKey Class"
    participant CD as "ComponentDispatcher"
    participant HKSM as "HotKeysServiceManager"
    participant App as "Application"
    
    U->>API: Press Global Hotkey
    API->>CD: WM_HOTKEY Message
    CD->>HK: ComponentDispatcherThreadFilterMessage
    HK->>HK: Lookup Action by ID
    HK->>HKSM: Execute Callback
    HKSM->>HKSM: Fire Specific Event
    HKSM->>App: Event Handler Invoked
    App->>App: Perform Action
```

**Sources:** [src/Translumo/HotKeys/HotKey.cs:105-123](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:168-201]()

The system ensures reliable input handling through:

1. **Global Registration**: Hotkeys work system-wide using Windows API
2. **Event Delegation**: Message handling through `ComponentDispatcher`
3. **Action Mapping**: Direct callback invocation for each hotkey
4. **Conflict Resolution**: Automatic suspension of conflicting inputs
5. **Configuration Persistence**: Settings survive application restarts

**Sources:** [src/Translumo/HotKeys/HotKey.cs:53-81](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:119-140]()

---

# Page: Hotkey System

# Hotkey System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/HotKeys/HotKeysConfiguration.cs](src/Translumo/HotKeys/HotKeysConfiguration.cs)
- [src/Translumo/HotKeys/HotKeysServiceManager.cs](src/Translumo/HotKeys/HotKeysServiceManager.cs)
- [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs](src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs)
- [src/Translumo/Utils/UIElementExtensions.cs](src/Translumo/Utils/UIElementExtensions.cs)

</details>



The Hotkey System provides global keyboard and gamepad input handling for Translumo's core translation functions. It manages registration and configuration of system-wide hotkeys that allow users to trigger translation actions from any application without requiring focus on Translumo's windows.

This system handles both traditional keyboard shortcuts with modifier keys and Xbox controller gamepad inputs. For information about other input mechanisms like mouse interactions, see the Selection Area Window documentation.

## Architecture Overview

The hotkey system is built around a central `HotKeysServiceManager` that coordinates between configuration, input providers, and event handlers. It supports dual input modes where gamepad inputs can override keyboard shortcuts when configured.

```mermaid
graph TB
    subgraph "Configuration Layer"
        HKC["HotKeysConfiguration"]
        HKI["HotKeyInfo"]
        GHKI["GamepadHotKeyInfo"]
    end
    
    subgraph "Management Layer"
        HKSM["HotKeysServiceManager"]
        HK["HotKey"]
        GHK["GamepadHotKey"]
    end
    
    subgraph "Input Providers"
        CIP["IControllerInputProvider"]
        CS["IControllerService"]
        WinAPI["Windows API<br/>Global Hooks"]
    end
    
    subgraph "UI Integration"
        HKVM["HotkeysSettingsViewModel"]
        UIEXT["UIElementExtensions"]
    end
    
    subgraph "Application Events"
        CWVM["ChatWindowViewModel"]
        TPS["TranslationProcessingService"]
        SAW["SelectionAreaWindow"]
    end
    
    HKC --> HKI
    HKC --> GHKI
    HKC --> HKSM
    
    HKSM --> HK
    HKSM --> GHK
    HKSM --> CIP
    HKSM --> CS
    
    HK --> WinAPI
    GHK --> CIP
    
    HKVM --> HKSM
    UIEXT --> CIP
    
    HKSM -.-> CWVM
    HKSM -.-> TPS
    HKSM -.-> SAW
    
    style HKSM fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style HKC fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:11-58](), [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-26](), [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:15-28]()

## Core Components

### HotKeysServiceManager

The `HotKeysServiceManager` class serves as the central coordinator for all hotkey operations. It maintains dictionaries of registered keyboard and gamepad hotkeys and provides event-driven notifications when hotkeys are triggered.

| Event | Purpose | Default Keyboard Shortcut | Gamepad Support |
|-------|---------|---------------------------|-----------------|
| `SelectAreaKeyPressed` | Start area selection for translation | Alt+Q | Configurable |
| `ChatVisibilityKeyPressed` | Toggle translation window visibility | Alt+T | Configurable |
| `TranslationStateKeyPressed` | Enable/disable continuous translation | ~ (tilde) | Configurable |
| `SettingVisibilityKeyPressed` | Open settings window | Alt+G | Configurable |
| `ShowSelectionAreaKeyPressed` | Display selection area overlay | Alt+Y | Configurable |
| `OnceTranslateKeyPressed` | Perform single translation | Shift+F | Configurable |
| `WindowStyleChangeKeyPressed` | Cycle through window styles | Ctrl+T | Configurable |

The manager handles automatic suspension of keyboard hotkeys when corresponding gamepad hotkeys are configured, preventing conflicts between input methods [src/Translumo/HotKeys/HotKeysServiceManager.cs:142-154]().

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:11-28](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:203-250]()

### HotKeysConfiguration

The `HotKeysConfiguration` class stores user-configurable hotkey settings and implements `INotifyPropertyChanged` for real-time updates. It maintains parallel sets of keyboard and gamepad configurations.

```mermaid
graph LR
    subgraph "Keyboard Hotkeys"
        CVK["ChatVisibilityKey"]
        SAK["SelectAreaKey"]
        TSK["TranslationStateKey"]
        SVK["SettingVisibilityKey"]
        SSAK["ShowSelectionAreaKey"]
        OTK["OnceTranslateKey"]
        WSCK["WindowStyleChangeKey"]
    end
    
    subgraph "Gamepad Hotkeys"
        CVGK["ChatVisibilityGamepadKey"]
        SAGK["SelectAreaGamepadKey"]
        TSGK["TranslationStateGamepadKey"]
        SVGK["SettingVisibilityGamepadKey"]
        SSAGK["ShowSelectionAreaGamepadKey"]
        OTGK["OnceTranslateGamepadKey"]
        WSCGK["WindowStyleChangeGamepadKey"]
    end
    
    subgraph "Configuration Data"
        HKI["HotKeyInfo<br/>Key + Modifier"]
        GHKI["GamepadHotKeyInfo<br/>GamepadKeyCode"]
    end
    
    CVK --> HKI
    SAK --> HKI
    TSK --> HKI
    SVK --> HKI
    SSAK --> HKI
    OTK --> HKI
    WSCK --> HKI
    
    CVGK --> GHKI
    SAGK --> GHKI
    TSGK --> GHKI
    SVGK --> GHKI
    SSAGK --> GHKI
    OTGK --> GHKI
    WSCGK --> GHKI
```

Default keyboard shortcuts are defined in the `Default` property, while gamepad hotkeys default to `GamepadKeyCode.None` (disabled) [src/Translumo/HotKeys/HotKeysConfiguration.cs:9-26]().

**Sources:** [src/Translumo/HotKeys/HotKeysConfiguration.cs:7-171]()

## Event Flow and Registration

The hotkey system follows a registration-based pattern where hotkeys are registered with the operating system for global access. The flow supports dynamic reconfiguration without requiring application restart.

```mermaid
sequenceDiagram
    participant App as "Application Startup"
    participant HKSM as "HotKeysServiceManager"
    participant HK as "HotKey"
    participant WinAPI as "Windows API"
    participant CIP as "IControllerInputProvider"
    participant Handler as "Event Handler"
    
    App->>HKSM: "Initialize with configuration"
    HKSM->>HK: "Create keyboard hotkeys"
    HKSM->>CIP: "Create gamepad hotkeys"
    
    HKSM->>HKSM: "RegisterAll()"
    HKSM->>HK: "Register()"
    HK->>WinAPI: "RegisterHotKey()"
    HKSM->>CIP: "RegisterHotKey(gamepad)"
    
    Note over WinAPI,CIP: "User presses hotkey"
    
    WinAPI->>HK: "Hotkey triggered"
    HK->>HKSM: "Event callback"
    HKSM->>Handler: "Fire application event"
    
    Note over HKSM: "Configuration changed"
    HKSM->>HK: "Unregister()"
    HKSM->>HK: "Reassign(newKey, newModifier)"
    HK->>WinAPI: "RegisterHotKey()"
```

The system automatically handles conflicts by unregistering the previous hotkey when a new one is assigned to the same action [src/Translumo/HotKeys/HotKeysServiceManager.cs:119-140]().

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:60-76](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:90-100](), [src/Translumo/HotKeys/HotKeysServiceManager.cs:119-140]()

## Gamepad Integration

The hotkey system integrates with Xbox controllers through the `IControllerInputProvider` interface and `IControllerService`. Gamepad support is conditionally enabled based on controller availability.

### Gamepad Priority System

When a gamepad hotkey is configured (not `GamepadKeyCode.None`), it takes priority over the corresponding keyboard hotkey. The keyboard hotkey is automatically suspended to prevent dual activation [src/Translumo/HotKeys/HotKeysServiceManager.cs:142-154]().

### Controller Input Extensions

The `UIElementExtensions` class provides extension methods for UI elements to subscribe to gamepad events:

- `SubscribeControllerKeyDown()` - Subscribe to gamepad button press events
- `UnsubscribeControllerKeyDown()` - Unsubscribe from button press events  
- `SubscribeControllerKeyUp()` - Subscribe to gamepad button release events
- `UnsubscribeControllerKeyUp()` - Unsubscribe from button release events

These extensions maintain a subscriber list to properly manage event handler lifecycle [src/Translumo/Utils/UIElementExtensions.cs:17-21]().

**Sources:** [src/Translumo/HotKeys/HotKeysServiceManager.cs:29-55](), [src/Translumo/Utils/UIElementExtensions.cs:24-85]()

## Configuration UI Integration

The `HotkeysSettingsViewModel` provides the UI binding layer for hotkey configuration. It creates `HotKeyModel` instances that wrap both keyboard and gamepad configurations for each action.

### Edit Mode Management

The settings UI implements an edit mode system that temporarily disables hotkey registration while users configure new shortcuts:

- `EnterEditModeCommand` - Calls `UnregisterAll()` to disable hotkeys during editing
- `ExitEditModeCommand` - Calls `RegisterAll()` to re-enable hotkeys after editing

This prevents conflicts while users test new hotkey combinations [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:66-74]().

### Conflict Resolution

The view model automatically resolves hotkey conflicts by reassigning the conflicting hotkey back to its previous value when a user attempts to set a duplicate shortcut [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:94-122]().

**Sources:** [src/Translumo/MVVM/ViewModels/HotkeysSettingsViewModel.cs:15-134]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Translumo.sln](Translumo.sln)
- [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj](src/Translumo.Infrastructure/Translumo.Infrastructure.csproj)
- [src/Translumo/Translumo.csproj](src/Translumo/Translumo.csproj)

</details>



This document covers the .NET solution structure, project organization, and external dependencies for the Translumo application. It focuses on the build system, NuGet package dependencies, and inter-project relationships. For information about the internal code architecture and component organization, see [Architecture](#2). For details about specific project implementations, see [Solution Organization](#6.1).

## Solution Structure Overview

Translumo is organized as a multi-project .NET solution targeting .NET 8.0 with Windows-specific functionality. The solution follows a modular architecture where core functionality is separated into specialized libraries referenced by the main WPF application.

### Solution Project Hierarchy

```mermaid
graph TB
    subgraph "Translumo.sln"
        Main["Translumo<br/>(Main WPF Application)"]
        Infrastructure["Translumo.Infrastructure<br/>(ML & Python Integration)"]
        OCR["Translumo.OCR<br/>(OCR Engine Implementations)"]
        Translation["Translumo.Translation<br/>(Translation Service APIs)"]
        Processing["Translumo.Processing<br/>(Core Processing Pipeline)"]
        TTS["Translumo.TTS<br/>(Text-to-Speech Engines)"]
        Utils["Translumo.Utils<br/>(Shared Utilities)"]
    end
    
    Main --> Processing
    Processing --> Infrastructure
    Processing --> OCR
    Processing --> Translation
    Processing --> TTS
    Processing --> Utils
    Infrastructure --> Utils
    
    style Main fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Processing fill:#e1f5fe,stroke:#01579b,stroke-width:2px
```

Sources: [Translumo.sln:6-24](), [src/Translumo/Translumo.csproj:94-95]()

## Main Application Configuration

The main `Translumo` project is configured as a Windows-specific WPF application with self-contained deployment capabilities.

### Core Framework Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `TargetFramework` | `net8.0-windows10.0.19041.0` | Windows 10 May 2020 Update minimum |
| `OutputType` | `WinExe` | Windows executable application |
| `UseWPF` | `true` | Enables WPF framework |
| `RuntimeIdentifier` | `win-x64` | 64-bit Windows deployment |
| `PublishSingleFile` | `true` | Single executable deployment |
| `SelfContained` | `true` | Includes .NET runtime |

### Build Configuration Features

The project includes several specialized build configurations:

- **Unsafe Code Support**: Enabled via `AllowUnsafeBlocks` for both Debug and Release configurations, required for direct memory operations in screen capture
- **Application Manifest**: Custom manifest file [`app.manifest`] for UAC and system integration
- **Resource Management**: Embedded icons, fonts, and localization resources
- **Pre-build Automation**: Binary extraction via `binaries_extract.bat` for external dependencies

Sources: [src/Translumo/Translumo.csproj:3-27](), [src/Translumo/Translumo.csproj:144-146]()

## Dependency Categories

The application relies on several categories of external dependencies, each serving specific functional areas.

### UI Framework Dependencies

```mermaid
graph LR
    subgraph "UI_Frameworks"
        WPF["Microsoft WPF Framework"]
        MD["MaterialDesignThemes"]
        MDE["MaterialDesignExtensions"]
        MDC["MaterialDesignColors"]
        Toolkit["Extended.Wpf.Toolkit"]
        WebView["Microsoft.Web.WebView2"]
        Behaviors["Microsoft.Xaml.Behaviors.Wpf"]
        NotifyIcon["Hardcodet.NotifyIcon.Wpf"]
    end
    
    WPF --> MD
    MD --> MDE
    MD --> MDC
    WPF --> Toolkit
    WPF --> WebView
    WPF --> Behaviors
    WPF --> NotifyIcon
```

Key UI packages:
- `MaterialDesignThemes` (4.2.1): Material Design styling framework
- `MaterialDesignExtensions` (3.3.0): Extended Material Design controls
- `Extended.Wpf.Toolkit` (4.5.0): Additional WPF controls and components
- `Microsoft.Web.WebView2` (1.0.1823.32): Embedded web browser control
- `Hardcodet.NotifyIcon.Wpf` (1.1.0): System tray integration

Sources: [src/Translumo/Translumo.csproj:74-82]()

### System Integration Dependencies

The application includes dependencies for low-level system integration:

- **DirectX Integration**: `SharpDX` (4.2.0), `SharpDX.Direct3D11` (4.2.0) for hardware-accelerated screen capture
- **Input Handling**: `SharpDX.XInput` (4.2.0) for gamepad support
- **Graphics Processing**: `System.Drawing.Common` (7.0.0) for image manipulation
- **System Management**: `System.Management.Automation` (7.1.7) for PowerShell integration

### Architecture and Logging Dependencies

- **Dependency Injection**: `Microsoft.Extensions.DependencyInjection` (7.0.0)
- **MVVM Framework**: `Microsoft.Toolkit.Mvvm` (7.1.1)
- **Logging**: `Serilog` (2.12.0), `Serilog.Extensions.Logging` (3.1.0), `Serilog.Sinks.File` (5.0.0)

Sources: [src/Translumo/Translumo.csproj:79-91]()

## Infrastructure Project Dependencies

The `Translumo.Infrastructure` project handles machine learning and Python integration with specialized dependencies:

### ML and Python Integration

```mermaid
graph TB
    subgraph "Infrastructure_Dependencies"
        ML["Microsoft.ML<br/>(2.0.1)"]
        Python["pythonnet<br/>(3.0.1)"]
        Utils["Translumo.Utils<br/>(Project Reference)"]
    end
    
    Infrastructure["Translumo.Infrastructure"] --> ML
    Infrastructure --> Python
    Infrastructure --> Utils
    
    ML --> MLModels["ML Text Scoring Models"]
    Python --> EasyOCR["EasyOCR Python Engine"]
    Python --> SileroTTS["Silero TTS Engine"]
```

- `Microsoft.ML` (2.0.1): Machine learning framework for text quality scoring
- `pythonnet` (3.0.1): Python.NET integration for EasyOCR and Silero TTS engines

Sources: [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj:8-14]()

## Build System and Deployment

### Binary Management System

The application uses a custom binary extraction system for managing external dependencies:

```mermaid
graph LR
    subgraph "Build_Process"
        PreBuild["PreBuild Target"]
        BinExtract["binaries_extract.bat"]
        TargetDir["$(TargetDir)"]
        External["External Binaries"]
    end
    
    PreBuild --> BinExtract
    BinExtract --> TargetDir
    External --> BinExtract
    
    subgraph "Deployment_Config"
        SelfContained["SelfContained=true"]
        SingleFile["PublishSingleFile=true"]
        WinX64["RuntimeIdentifier=win-x64"]
    end
    
    TargetDir --> SelfContained
    SelfContained --> SingleFile
    SingleFile --> WinX64
```

The pre-build target executes `binaries_extract.bat` to extract required external binaries to the target directory, supporting the self-contained deployment model.

### Deployment Characteristics

- **Self-Contained**: Includes .NET 8.0 runtime for deployment independence
- **Single File**: Entire application packaged as single executable
- **Architecture-Specific**: Targets 64-bit Windows exclusively
- **Resource Embedding**: Icons, fonts, and localization resources embedded in executable

Sources: [src/Translumo/Translumo.csproj:4](), [src/Translumo/Translumo.csproj:12-16](), [src/Translumo/Translumo.csproj:144-146]()

## Project Interdependency Graph

```mermaid
graph TB
    subgraph "Solution_Dependencies"
        Main["Translumo<br/>(Main Application)"]
        Proc["Translumo.Processing<br/>(Orchestration Layer)"]
        Infra["Translumo.Infrastructure<br/>(ML & Python)"]
        OCR["Translumo.OCR<br/>(Text Recognition)"]
        Trans["Translumo.Translation<br/>(Translation APIs)"]
        TTS["Translumo.TTS<br/>(Speech Synthesis)"]
        Utils["Translumo.Utils<br/>(Shared Components)"]
    end
    
    Main --> Proc
    Proc --> Infra
    Proc --> OCR
    Proc --> Trans
    Proc --> TTS
    Proc --> Utils
    Infra --> Utils
    
    subgraph "External_Framework"
        NET8["NET 8.0 Windows"]
        WPF["WPF Framework"]
        ML["Microsoft.ML"]
        PyNet["pythonnet"]
    end
    
    Main --> NET8
    Main --> WPF
    Infra --> ML
    Infra --> PyNet
```

The dependency structure follows a layered architecture where:
- `Translumo` (main) depends only on `Translumo.Processing`
- `Translumo.Processing` orchestrates all functional libraries
- `Translumo.Infrastructure` provides cross-cutting ML and Python integration
- `Translumo.Utils` serves as the foundation library for shared functionality

Sources: [Translumo.sln:6-24](), [src/Translumo/Translumo.csproj:94-95](), [src/Translumo.Infrastructure/Translumo.Infrastructure.csproj:13-14]()

---

# Page: Solution Organization

# Solution Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Translumo.sln](Translumo.sln)
- [src/Translumo.OCR/Translumo.OCR.csproj](src/Translumo.OCR/Translumo.OCR.csproj)
- [src/Translumo.Processing/Translumo.Processing.csproj](src/Translumo.Processing/Translumo.Processing.csproj)
- [src/Translumo.Translation/Translumo.Translation.csproj](src/Translumo.Translation/Translumo.Translation.csproj)
- [src/Translumo.Utils/Translumo.Utils.csproj](src/Translumo.Utils/Translumo.Utils.csproj)

</details>



This document describes the multi-project .NET solution structure of Translumo, explaining how the codebase is organized into distinct functional modules and their interdependencies. The solution follows a layered architecture pattern with clear separation of concerns across six specialized projects.

For information about the overall system architecture and processing pipeline, see [Architecture](#2). For details about specific functional components within these projects, see [Core Components](#3).

## Project Structure Overview

The Translumo solution is organized as a multi-project .NET 8 solution with six distinct projects, each serving specific functional domains within the translation application.

```mermaid
graph TB
    subgraph "Solution: Translumo.sln"
        Main["Translumo<br/>(Main Application)"]
        Infrastructure["Translumo.Infrastructure<br/>(Core Abstractions)"]
        Processing["Translumo.Processing<br/>(Orchestration Layer)"]
        OCR["Translumo.OCR<br/>(Text Recognition)"]
        Translation["Translumo.Translation<br/>(Translation Services)"]
        TTS["Translumo.TTS<br/>(Speech Synthesis)"]
        Utils["Translumo.Utils<br/>(Utilities)"]
    end
    
    Main --> Infrastructure
    Main --> Processing
    Processing --> OCR
    Processing --> Translation
    Processing --> TTS
    OCR --> Infrastructure
    Translation --> Infrastructure
```

**Solution Organization Diagram**

Sources: [Translumo.sln:1-66]()

## Project Dependencies and Layered Architecture

The solution implements a clean layered architecture where higher-level projects depend on lower-level abstractions, ensuring maintainability and testability.

```mermaid
graph TB
    subgraph "Application Layer"
        MainApp["Translumo<br/>WPF Application<br/>UI Components<br/>ViewModels"]
    end
    
    subgraph "Orchestration Layer"
        ProcessingLayer["Translumo.Processing<br/>TranslationProcessingService<br/>Pipeline Coordination<br/>Result Aggregation"]
    end
    
    subgraph "Service Layer"
        OCRServices["Translumo.OCR<br/>OCR Engine Factory<br/>Windows OCR<br/>Tesseract<br/>EasyOCR"]
        
        TransServices["Translumo.Translation<br/>Translation Services<br/>DeepL API<br/>Google Translate<br/>Yandex API"]
        
        TTSServices["Translumo.TTS<br/>TTS Engine Factory<br/>Windows Speech<br/>Silero TTS"]
    end
    
    subgraph "Foundation Layer"
        Infrastructure["Translumo.Infrastructure<br/>Interfaces<br/>Configuration<br/>Language System<br/>Common Models"]
        
        Utilities["Translumo.Utils<br/>Helper Functions<br/>Extensions<br/>Shared Utilities"]
    end
    
    MainApp --> ProcessingLayer
    MainApp --> Infrastructure
    ProcessingLayer --> OCRServices
    ProcessingLayer --> TransServices
    ProcessingLayer --> TTSServices
    OCRServices --> Infrastructure
    TransServices --> Infrastructure
    TTSServices --> Infrastructure
```

**Layered Architecture Dependencies**

Sources: [Translumo.sln:6-24](), [src/Translumo.Processing/Translumo.Processing.csproj:8-12]()

## Project Specifications and Technology Stack

Each project targets specific .NET frameworks and includes specialized NuGet packages aligned with their functional responsibilities.

| Project | Target Framework | Runtime Identifier | Key Dependencies | Purpose |
|---------|-----------------|-------------------|------------------|---------|
| `Translumo` | net8.0-windows10.0.19041.0 | win-x64 | WPF, Dependency Injection | Main WPF application and UI |
| `Translumo.Infrastructure` | net8.0-windows10.0.19041.0 | - | Core abstractions | Interfaces and shared models |
| `Translumo.Processing` | net8.0-windows10.0.19041.0 | win-x64 | All service projects | Orchestration and pipeline |
| `Translumo.OCR` | net8.0-windows10.0.19041.0 | - | OpenCV, Tesseract | OCR engine implementations |
| `Translumo.Translation` | net8.0-windows10.0.19041.0 | - | HTTP clients | Translation API integrations |
| `Translumo.TTS` | net8.0-windows10.0.19041.0 | - | Speech libraries | Text-to-speech engines |
| `Translumo.Utils` | net8.0 | - | None | Cross-platform utilities |

Sources: [src/Translumo.OCR/Translumo.OCR.csproj:4](), [src/Translumo.Processing/Translumo.Processing.csproj:4-5](), [src/Translumo.Translation/Translumo.Translation.csproj:4](), [src/Translumo.Utils/Translumo.Utils.csproj:4]()

## Key Package Dependencies by Project

### Translumo.OCR Package Dependencies

The OCR project includes specialized computer vision and text recognition libraries:

- `OpenCvSharp4` (4.7.0.20230115) - Image preprocessing and manipulation
- `OpenCvSharp4.Extensions` - Integration helpers for .NET
- `OpenCvSharp4.runtime.win` - Windows-specific OpenCV runtime
- `Tesseract` (5.2.0) - Tesseract OCR engine .NET wrapper
- `Microsoft.Extensions.Logging` (7.0.0) - Structured logging support

Sources: [src/Translumo.OCR/Translumo.OCR.csproj:8-13]()

### Translumo.Translation Package Dependencies

The Translation project maintains minimal external dependencies, focusing on HTTP-based API integrations:

- `Microsoft.Extensions.Logging` (7.0.0) - Logging infrastructure

Sources: [src/Translumo.Translation/Translumo.Translation.csproj:8]()

## Inter-Project Reference Structure

The solution implements a clear dependency hierarchy where the `Translumo.Processing` project serves as the central orchestration layer, aggregating functionality from specialized service projects.

```mermaid
graph LR
    subgraph "Core Services"
        OCR["Translumo.OCR"]
        Translation["Translumo.Translation"] 
        TTS["Translumo.TTS"]
    end
    
    subgraph "Foundation"
        Infrastructure["Translumo.Infrastructure"]
        Utils["Translumo.Utils"]
    end
    
    subgraph "Application"
        Processing["Translumo.Processing"]
        Main["Translumo"]
    end
    
    Processing --> OCR
    Processing --> Translation
    Processing --> TTS
    OCR --> Infrastructure
    Translation --> Infrastructure
    TTS --> Infrastructure
    Main --> Processing
    Main --> Infrastructure
```

**Project Reference Dependencies**

The `Translumo.Processing` project acts as the primary aggregation point, referencing all three core service projects to provide unified translation pipeline functionality.

Sources: [src/Translumo.Processing/Translumo.Processing.csproj:9-11](), [src/Translumo.OCR/Translumo.OCR.csproj:16](), [src/Translumo.Translation/Translumo.Translation.csproj:12]()

## Framework Targeting Strategy

The solution employs a strategic framework targeting approach:

- **Windows-Specific Projects**: Most projects target `net8.0-windows10.0.19041.0` to leverage Windows-specific APIs (OCR, TTS, UI)
- **Cross-Platform Utilities**: `Translumo.Utils` targets standard `net8.0` for maximum portability
- **Runtime Identification**: Performance-critical projects specify `win-x64` runtime for optimized deployment

This targeting strategy ensures optimal performance on Windows while maintaining code organization that could support future cross-platform expansion.

Sources: [src/Translumo.Utils/Translumo.Utils.csproj:4](), [src/Translumo.Processing/Translumo.Processing.csproj:4-5]()

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Translumo/Resources/Localization/lang.en-US.xaml](src/Translumo/Resources/Localization/lang.en-US.xaml)
- [src/Translumo/Resources/Localization/lang.ru-RU.xaml](src/Translumo/Resources/Localization/lang.ru-RU.xaml)

</details>



This document covers Translumo's localization and internationalization system, which provides multi-language support for the user interface. The system uses WPF ResourceDictionary files to manage localized strings and integrates with the application's MVVM architecture to display translated content.

For information about language detection and translation capabilities, see [Language System](#2.2). For UI component implementation details, see [User Interface Architecture](#2.3).

## Localization Architecture

Translumo implements localization using WPF's ResourceDictionary system with XAML-based string resources. The localization infrastructure supports dynamic language switching and integrates with the application's overall language management system.

```mermaid
graph TB
    subgraph "Localization Resources"
        enUS["lang.en-US.xaml<br/>English Strings"]
        ruRU["lang.ru-RU.xaml<br/>Russian Strings"]
        other["Additional Language<br/>Resource Files"]
    end
    
    subgraph "WPF Application Layer"
        app["App.xaml.cs<br/>Application Entry Point"]
        resources["Application.Resources<br/>ResourceDictionary Collection"]
        binding["Data Binding System<br/>{DynamicResource}"]
    end
    
    subgraph "UI Components"
        settings["SettingsView<br/>Configuration Interface"]
        chat["ChatWindowView<br/>Translation Display"]
        tray["System Tray<br/>Context Menus"]
        dialogs["Dialog Windows<br/>Installation/Error Messages"]
    end
    
    subgraph "Localization Keys"
        generic["Str.Generic.*<br/>Common UI Elements"]
        navigation["Str.Navigation.*<br/>Menu Items"]
        languages["Str.Languages.*<br/>Language Names"]
        stages["Str.Stages.*<br/>Process Messages"]
    end
    
    %% Resource loading flow
    app --> resources
    enUS --> resources
    ruRU --> resources
    other --> resources
    
    %% Key organization
    resources --> generic
    resources --> navigation
    resources --> languages
    resources --> stages
    
    %% UI binding flow
    binding --> settings
    binding --> chat
    binding --> tray
    binding --> dialogs
    
    %% Resource consumption
    generic --> binding
    navigation --> binding
    languages --> binding
    stages --> binding
    
    style resources fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style binding fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:1-166](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:1-165]()

## Resource Dictionary Structure

The localization system uses XAML ResourceDictionary files located in `src/Translumo/Resources/Localization/`. Each language file contains `system:String` entries with standardized key names and localized values.

### File Organization

| Language | File Path | Coverage |
|----------|-----------|----------|
| English (US) | `lang.en-US.xaml` | Primary language, complete coverage |
| Russian | `lang.ru-RU.xaml` | Complete translation |
| Additional | `lang.{culture}.xaml` | Extensible for new languages |

### ResourceDictionary Structure

```mermaid
graph LR
    subgraph "XAML ResourceDictionary"
        header["ResourceDictionary Declaration<br/>xmlns definitions"]
        entries["system:String Entries<br/>x:Key + Content"]
        sections["Organized Comment Sections<br/>Logical Grouping"]
    end
    
    subgraph "Key Categories"
        generic["Generic<br/>Str.Login, Str.Password"]
        titles["Window Titles<br/>Str.Title.*"]
        tray["Tray Menu<br/>Str.Tray.*"]
        settings["Settings UI<br/>Str.*Settings.*"]
        hotkeys["Hotkey Descriptions<br/>Str.Hotkeys.*"]
        languages["Language Names<br/>Str.Languages.*"]
        stages["Installation Stages<br/>Str.Stages.*"]
    end
    
    header --> entries
    entries --> sections
    sections --> generic
    sections --> titles
    sections --> tray
    sections --> settings
    sections --> hotkeys
    sections --> languages
    sections --> stages
    
    style entries fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style sections fill:#fff3e0,stroke:#ef6c00,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:1-5](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:1-5]()

## Key Naming Conventions

The localization system uses a hierarchical naming convention for resource keys, enabling logical organization and easy maintenance.

### Key Structure Pattern

```
Str.{Section}.{Component}[.{Subsection}]
```

### Key Categories

| Category | Pattern | Example | Purpose |
|----------|---------|---------|---------|
| Generic | `Str.{Name}` | `Str.Login` | Common UI elements |
| Window Titles | `Str.Title.{Window}` | `Str.Title.SettingWindow` | Window captions |
| Tray Menu | `Str.Tray.{Action}` | `Str.Tray.ShowHideSettings` | System tray items |
| Chat Window | `Str.Chat.{State}` | `Str.Chat.WindowLocked` | Translation display |
| Language Settings | `Str.LangSettings.{Field}` | `Str.LangSettings.SourceLang` | Language configuration |
| Hotkeys | `Str.Hotkeys.{Function}` | `Str.Hotkeys.SelectArea` | Keyboard shortcuts |
| Appearance | `Str.AppearanceSettings.{Property}` | `Str.AppearanceSettings.FontColor` | UI customization |
| OCR Settings | `Str.OcrSettings.{Engine}` | `Str.OcrSettings.TesseractOcr` | Text recognition |
| Navigation | `Str.Navigation.{Section}` | `Str.Navigation.Languages` | Menu navigation |
| Languages | `Str.Languages.{Language}` | `Str.Languages.English` | Language display names |
| Installation | `Str.Stages.{Process}` | `Str.Stages.CheckPyModules` | Setup workflows |

### Special Formatting

The system supports special formatting features:

- **Line breaks**: `xml:space="preserve"` with `&#13;` for newlines
- **Bold text**: `&lt;Bold&gt;...&lt;/Bold&gt;` markup within strings  
- **Parameter placeholders**: `{0}`, `{1}` for string formatting

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:6-165](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:6-164]()

## UI Integration Flow

The localization system integrates with WPF's data binding mechanism to provide dynamic string resolution throughout the user interface.

```mermaid
graph TB
    subgraph "Resource Loading"
        startup["Application Startup<br/>App.xaml.cs"]
        culture["Culture Detection<br/>System.Globalization"]
        load["ResourceDictionary Loading<br/>Dynamic Resource Resolution"]
    end
    
    subgraph "XAML Binding"
        elements["UI Elements<br/>TextBlock, Button, etc."]
        binding["DynamicResource Binding<br/>{DynamicResource Str.Key}"]
        resolver["Resource Resolver<br/>WPF Framework"]
    end
    
    subgraph "Runtime Updates"
        langswitch["Language Switch Event<br/>Settings Change"]
        dictswap["Dictionary Replacement<br/>Resource Collection Update"]
        refresh["UI Refresh<br/>Automatic Rebinding"]
    end
    
    subgraph "Localization Coverage"
        windows["Main Windows<br/>Settings, Chat, About"]
        menus["Context Menus<br/>Tray, Right-click"]
        notifications["Notifications<br/>System Messages"]
        dialogs["Dialog Boxes<br/>Installation, Errors"]
    end
    
    %% Loading flow
    startup --> culture
    culture --> load
    load --> resolver
    
    %% Binding flow
    elements --> binding
    binding --> resolver
    resolver --> windows
    resolver --> menus
    resolver --> notifications
    resolver --> dialogs
    
    %% Dynamic updates
    langswitch --> dictswap
    dictswap --> resolver
    resolver --> refresh
    refresh --> elements
    
    style resolver fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style binding fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:16-47](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:16-47]()

## Language Support Coverage

The localization system provides comprehensive coverage for all major UI components and user interactions.

### UI Component Coverage

| Component | Key Prefix | Coverage | Examples |
|-----------|------------|----------|----------|
| **Window Titles** | `Str.Title.*` | Complete | Settings, Browser windows |
| **System Tray** | `Str.Tray.*` | Complete | Show/Hide, Exit commands |
| **Chat Window** | `Str.Chat.*` | Complete | Lock status, instruction messages |
| **Settings Pages** | `Str.*Settings.*` | Complete | Language, Appearance, OCR, Proxy |
| **Navigation Menu** | `Str.Navigation.*` | Complete | Languages, Appearance, OCR, Hotkeys |
| **Hotkey Descriptions** | `Str.Hotkeys.*` | Complete | All keyboard shortcuts and help text |
| **Installation Dialogs** | `Str.Stages.*` | Complete | Python modules, language packs |
| **Language Names** | `Str.Languages.*` | Extensive | 33+ language display names |
| **Error Messages** | Various prefixes | Comprehensive | Installation, configuration errors |
| **About Window** | `Str.About.*` | Complete | Author credits, project links |

### Language Display Names

The system includes localized display names for all supported translation languages:

```mermaid
graph LR
    subgraph "European Languages"
        euro["English, Russian, German<br/>French, Italian, Spanish<br/>Portuguese, Polish, etc."]
    end
    
    subgraph "Asian Languages"  
        asian["Japanese, Korean<br/>Chinese (Simplified)<br/>Vietnamese, Thai"]
    end
    
    subgraph "Additional Languages"
        other["Arabic, Persian<br/>Turkish, Greek<br/>Indonesian, etc."]
    end
    
    subgraph "Resource Keys"
        keys["Str.Languages.English<br/>Str.Languages.Japanese<br/>Str.Languages.Arabic<br/>...33+ languages"]
    end
    
    euro --> keys
    asian --> keys  
    other --> keys
    
    style keys fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

### Installation and Configuration Messages

The localization system provides extensive coverage for installation workflows and configuration processes:

- **Python module installation**: EasyOCR, PyTorch dependency management
- **Windows language pack installation**: OCR and TTS capabilities  
- **Error handling**: Installation failures, permission issues
- **Progress indicators**: Multi-step installation processes
- **User confirmations**: Space requirements, restart notifications

**Sources:** [src/Translumo/Resources/Localization/lang.en-US.xaml:99-155](), [src/Translumo/Resources/Localization/lang.ru-RU.xaml:99-155]()