<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/main.py](UmiOCR-data/main.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or extend the Umi-OCR project. It covers the architecture, development environment setup, extension mechanisms, and best practices for working with the codebase. The guide focuses on technical aspects of the software's implementation rather than end-user functionality.

For information about using the application as an end-user, see [Overview](#1). For details about specific features like the HTTP API or CLI, refer to [User Interfaces](#3).

## Development Environment Setup

### Prerequisites

To develop for Umi-OCR, you'll need:

- Python 3.7 or higher
- Git
- Knowledge of Qt/QML (for GUI components)
- OCR engine requirements (depending on which plugins you're working with)

### Setting Up the Development Environment

1. Clone the main repository:
   ```bash
   git clone https://github.com/hiroi-sora/Umi-OCR.git
   ```

2. Follow platform-specific setup instructions:
   - For Windows: https://github.com/hiroi-sora/Umi-OCR_runtime_windows
   - For Linux: https://github.com/hiroi-sora/Umi-OCR_runtime_linux

3. Install development dependencies according to the runtime instructions.

Sources: [README.md:295-300]()

## Project Structure

Umi-OCR is organized into several repositories that work together:

- **Main Repository**: Contains the core application code, UI, and business logic
- **Plugins Repository**: Contains OCR engine plugins and extensions
- **Runtime Libraries**: Platform-specific runtime environments

```
Umi-OCR/
├─ UmiOCR-data/          # Main application directory
│  ├─ main.py            # Entry point for Windows runtime
│  ├─ version.py         # Version information
│  ├─ qt_res/            # Qt resources (icons, QML)
│  ├─ py_src/            # Python source code
│  ├─ plugins/           # OCR engine plugins
│  └─ i18n/              # Translation files
```

Sources: [README.md:257-284](), [.gitignore:20-39]()

## Architecture Overview

### High-Level Architecture

The diagram below shows the high-level architecture of Umi-OCR:

```mermaid
flowchart TD
    subgraph "UI Layer"
        QML["QML Interface"]
        CLI["Command Line Interface"]
        HTTP["HTTP API"]
    end
    
    subgraph "Core Layer"
        Mission["Mission System"]
        Config["Configuration System"]
        I18n["Internationalization"]
    end
    
    subgraph "OCR Layer"
        OCREngine["OCR Engine"]
        TBPU["Text Block Post-Processing"]
        QRProcessor["QR Code Processor"]
    end
    
    QML --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    Mission --> OCREngine
    Mission --> QRProcessor
    OCREngine --> TBPU
    
    Config --> Mission
    Config --> OCREngine
    Config --> TBPU
    
    I18n --> QML
    I18n --> CLI
    I18n --> HTTP
```

The architecture is modular, with clear separation between the UI, core business logic, and OCR processing components. This allows for extensibility and the ability to use different interfaces to access the same core functionality.

Sources: [README.md:257-265]()

### Key Subsystems

#### Mission System

The Mission System is responsible for task management, handling asynchronous OCR operations, and coordinating between the UI and OCR engines.

```mermaid
flowchart LR
    subgraph "Mission System"
        MissionBase["Mission Base Class"]
        MissionOCR["Mission OCR"]
        MissionDOC["Mission Document OCR"]
        MissionQR["Mission QR Code"]
    end
    
    subgraph "Task Management"
        TaskQueue["Task Queue"]
        WorkerPool["Worker Pool"]
        Callbacks["Callback System"]
    end
    
    subgraph "UI Interfaces"
        ProgressUpdate["Progress Updates"]
        ResultsView["Results View"]
    end
    
    MissionBase --> TaskQueue
    MissionBase --> WorkerPool
    MissionBase --> Callbacks
    
    MissionOCR --> MissionBase
    MissionDOC --> MissionBase
    MissionQR --> MissionBase
    
    TaskQueue --> ProgressUpdate
    Callbacks --> ResultsView
```

The Mission System allows different OCR tasks to be processed asynchronously, with status updates reflected in the UI.

Sources: [README.md:186-190]()

#### OCR Processing Pipeline

The OCR Processing Pipeline handles the flow of data from input sources through recognition to output formats:

```mermaid
flowchart LR
    subgraph "Input Sources"
        Screenshot["Screenshot Capture"]
        ImageFiles["Image Files"]
        PDFDoc["PDF Documents"]
        QRImage["QR Code Images"]
    end
    
    subgraph "Processing"
        ImagePrep["Image Preprocessing"]
        OCREngine["OCR Engine"]
        TextPostProc["Text Post-Processing"]
        RegionIgnore["Region Ignoring"]
    end
    
    subgraph "Output"
        TextOutput["Text Output"]
        JSONOutput["JSON Output"]
        MDOutput["Markdown Output"]
        CSVOutput["CSV Output"]
        PDFOutput["PDF Output"]
    end
    
    Screenshot --> ImagePrep
    ImageFiles --> ImagePrep
    PDFDoc --> ImagePrep
    QRImage --> OCREngine
    
    ImagePrep --> OCREngine
    RegionIgnore --> OCREngine
    OCREngine --> TextPostProc
    
    TextPostProc --> TextOutput
    TextPostProc --> JSONOutput
    TextPostProc --> MDOutput
    TextPostProc --> CSVOutput
    TextPostProc --> PDFOutput
```

The pipeline is flexible and configurable, allowing for different processing paths depending on the input type and desired output format.

Sources: [README.md:162-166](), [README.md:192-201]()

## Extension Mechanisms

### Plugin System

Umi-OCR supports a plugin architecture primarily for OCR engines. The plugins repository contains various OCR engine implementations.

To implement a new OCR engine plugin:

1. Create a new directory in the plugins folder
2. Implement the required interface methods
3. Register the plugin with the main application

Key plugin-related files and directories:
- `UmiOCR-data/plugins/`: Main plugins directory
- Plugin interface specifications in core codebase

Sources: [README.md:287-290]()

### Adding New Features

To add new features to Umi-OCR:

1. Identify the appropriate layer for your feature (UI, Core, OCR)
2. Implement the feature following the existing architecture patterns
3. Update configuration system if needed
4. Add internationalization support
5. Create tests for your feature

For UI extensions, work primarily in the QML files in `qt_res/`. For backend features, extend the Python classes in `py_src/`.

## Building and Packaging

### Building from Source

Umi-OCR uses different build processes for Windows and Linux.

For Windows:
1. Set up the Windows runtime environment
2. Run the build script
3. Package the application with dependencies

For Linux:
1. Set up the Linux runtime environment
2. Run the build script
3. Package as appropriate for your distribution

Refer to the platform-specific runtime repositories for detailed instructions.

Sources: [README.md:295-300]()

### Running in Development Mode

During development, you can run Umi-OCR directly from source:

1. Navigate to the UmiOCR-data directory
2. Run `python main.py` to start the application

This launches the application using your development environment, allowing you to test changes without building a full package.

Sources: [main.py:123-156]()

## Integration and APIs

### Command Line Interface

Umi-OCR provides a command-line interface for scripting and automation. The CLI supports various OCR operations and options.

For full documentation on the CLI, refer to `docs/README_CLI.md`.

### HTTP API

The HTTP API allows other applications to integrate with Umi-OCR. It provides endpoints for OCR operations and configuration.

Key HTTP API features:
- RESTful API design
- JSON request/response format
- Status and progress monitoring endpoints

For detailed API documentation, refer to `docs/http/README.md`.

Sources: [README.md:249-252]()

## Internationalization (i18n)

Umi-OCR supports multiple languages through its internationalization system.

```mermaid
flowchart TD
    subgraph "i18n System"
        TranslationFiles["Translation Files"]
        LanguageDetector["Language Detector"]
        TranslationLoader["Translation Loader"]
    end
    
    subgraph "Application"
        UITexts["UI Text Elements"]
        MessageBoxes["Message Boxes"]
        CLIMessages["CLI Messages"]
        HTTPResponses["HTTP Responses"]
    end
    
    SystemLocale["System Locale"] --> LanguageDetector
    UserSelection["User Language Selection"] --> LanguageDetector
    
    LanguageDetector --> TranslationLoader
    TranslationFiles --> TranslationLoader
    
    TranslationLoader --> UITexts
    TranslationLoader --> MessageBoxes
    TranslationLoader --> CLIMessages
    TranslationLoader --> HTTPResponses
```

To add support for a new language:
1. Create a new translation file in `UmiOCR-data/i18n/`
2. Use the Weblate platform to contribute translations: https://hosted.weblate.org/engage/umi-ocr/

Sources: [README.md:304-329]()

## Contribution Guidelines

When contributing to Umi-OCR:

1. Fork the repository and create a feature branch
2. Follow the existing code style and architecture
3. Add appropriate documentation and comments
4. Include translations for any user-facing text
5. Test your changes thoroughly
6. Submit a pull request with a clear description of the changes

## Debugging and Troubleshooting

### Logging

Umi-OCR includes a logging system for debugging. Key files:
- `py_src/imports/umi_log.py`: Logger implementation

### Common Development Issues

1. **QML Loading Issues**: Ensure Qt resources are correctly registered
2. **Plugin Loading Failures**: Check that plugins conform to the expected interface
3. **Path Issues**: Be mindful of platform-specific path handling

## Additional Resources

- [Main Repository](https://github.com/hiroi-sora/Umi-OCR)
- [Plugin Repository](https://github.com/hiroi-sora/Umi-OCR_plugins)
- [Windows Runtime](https://github.com/hiroi-sora/Umi-OCR_runtime_windows)
- [Linux Runtime](https://github.com/hiroi-sora/Umi-OCR_runtime_linux)

For more specific development topics, refer to:
- [Plugin System](#6.1) for creating OCR engine plugins
- [Building and Deploying](#6.2) for platform-specific build instructions

---

