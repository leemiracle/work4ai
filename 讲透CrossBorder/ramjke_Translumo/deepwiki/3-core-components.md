<!-- source: DeepWiki mcp.deepwiki.com · repo ramjke/Translumo · page 3 Core Components · fetched 2026-11-17 -->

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

