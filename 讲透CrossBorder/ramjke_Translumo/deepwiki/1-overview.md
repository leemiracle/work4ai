<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 1 Overview · fetched 2026-11-17 -->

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

