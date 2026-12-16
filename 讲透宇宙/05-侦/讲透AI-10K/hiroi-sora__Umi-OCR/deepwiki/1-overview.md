<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [README_ja.md](README_ja.md)
- [UmiOCR-data/about.json](UmiOCR-data/about.json)
- [UmiOCR-data/py_src/imports/umi_about.py](UmiOCR-data/py_src/imports/umi_about.py)
- [UmiOCR-data/py_src/run.py](UmiOCR-data/py_src/run.py)
- [UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png](UmiOCR-data/qt_res/images/Umi-OCR_logo_full.png)
- [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml](UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml)
- [UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml](UmiOCR-data/qt_res/qml/Widgets/MarkdownView.qml)

</details>



Umi-OCR is a free, open-source offline OCR (Optical Character Recognition) application designed with a modular architecture. This document provides a high-level overview of the system's purpose, architecture, and key components.

## Purpose and Scope

Umi-OCR aims to provide offline text recognition capabilities with multiple interfaces and processing modes. The software supports:

- Screenshot OCR for quick text capture
- Batch OCR for processing multiple images
- Document OCR for PDFs and other document formats 
- QR code recognition and generation

The application is designed to operate completely offline, requiring no internet connection, while supporting multiple platforms including Windows and Linux.

Sources: [README.md:15-78](), [README_en.md:15-74](), [README_ja.md:14-52]()

## System Architecture

Umi-OCR is built with a modular architecture that separates user interfaces, core processing systems, and output formatting.

### Architecture Overview

```mermaid
flowchart TD
    subgraph "User Interfaces"
        gui["GUI Interface"]
        cli["Command Line Interface"]
        http["HTTP API"]
    end

    subgraph "Core Systems"
        mission["Mission System"]
        ocr["OCR Engine"]
        config["Configuration System"]
        i18n["Internationalization System"]
    end

    subgraph "OCR Features"
        screenshot["Screenshot OCR"]
        batch["Batch OCR"]
        doc["Document OCR"]
        qr["QR Code Processing"]
    end

    subgraph "Output Systems"
        text_proc["Text Post-Processing"]
        output["Output Formatters"]
    end

    gui --> mission
    cli --> mission
    http --> mission

    mission --> ocr
    mission --> screenshot
    mission --> batch
    mission --> doc
    mission --> qr

    screenshot --> ocr
    batch --> ocr
    doc --> ocr
    qr --> ocr

    ocr --> text_proc
    text_proc --> output

    config --> mission
    config --> ocr
    config --> text_proc
    config --> output

    i18n --> gui
    i18n --> cli
    i18n --> http
```

Sources: [README.md:79-146](), [README_en.md:75-134](), [UmiOCR-data/py_src/run.py:78-107]()

### Component Interaction

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        qml["QML UI Components"]
        cli["Command Line Interface"]
        http["HTTP API"]
    end
    
    subgraph "Business Logic Layer"
        tag_conn["TagPageConnector"]
        mission_conn["MissionConnector"]
        pubsub["PubSubConnector"]
        key_mouse["KeyMouseConnector"]
        plugins["PluginsConnector"]
        utils["UtilsConnector"]
        global_conf["GlobalConfigsConnector"]
        theme["ThemeConnector"]
        image["ImageConnector"]
        doc_preview["DocPreviewConnector"]
    end
    
    subgraph "Data Layer"
        ocr_engine["OCR Engine Plugins"]
        text_proc["Text Block Post-Processing"]
        output_fmt["Output Formatters"]
        file_sys["File System"]
    end
    
    qml <--> tag_conn
    qml <--> mission_conn
    qml <--> pubsub
    qml <--> key_mouse
    qml <--> utils
    qml <--> global_conf
    qml <--> theme
    qml <--> image
    qml <--> doc_preview
    
    cli <--> mission_conn
    http <--> mission_conn
    
    mission_conn --> ocr_engine
    image --> ocr_engine
    ocr_engine --> text_proc
    text_proc --> output_fmt
    output_fmt --> file_sys
    
    plugins <--> ocr_engine
```

Sources: [UmiOCR-data/py_src/run.py:78-107]()

## Key Components

### 1. Mission Management System

The Mission Management System handles task queuing, execution, and callback management. It provides a framework for processing OCR requests asynchronously with features like prioritization, pausing/resuming, and progress tracking.

Key components include:
- `Mission` base class for task management
- Specialized mission classes like `MissionOCR`, `MissionDOC`, and `MissionQRCode`
- Task lifecycle management and status reporting

Sources: [UmiOCR-data/py_src/run.py:80-82]()

### 2. OCR Engine System

The OCR engine system performs the actual text recognition from images. It supports multiple OCR engines through a plugin architecture.

Key features:
- Support for different OCR engines (PaddleOCR, RapidOCR)
- Text Block Post-Processing for arranging recognized text blocks
- Layout parsing for different text arrangements (horizontal, vertical)
- Ignore region functionality to exclude portions of images

Sources: [README.md:162-202](), [README_en.md:145-178]()

### 3. User Interface System

Umi-OCR provides multiple user interfaces:

#### GUI Interface

The GUI is built with Qt/QML and features a tabbed interface with different functional pages:

```mermaid
flowchart LR
    subgraph "Main Window"
        nav["Navigation Page"]
        tabs["Tab System"]
        tray["System Tray"]
    end
    
    subgraph "Functional Tabs"
        screenshot["Screenshot OCR"]
        batch["Batch OCR"]
        doc["Document OCR"]
        qr["QR Code"]
        settings["Global Settings"]
    end
    
    subgraph "UI Components"
        results_table["Results Table"]
        files_table["Files Table"]
        config_panel["Configuration Panel"]
        mission_ctrl["Mission Control Panel"]
    end
    
    nav --> tabs
    tabs --> screenshot
    tabs --> batch
    tabs --> doc
    tabs --> qr
    tabs --> settings
    
    screenshot --> results_table
    screenshot --> config_panel
    screenshot --> mission_ctrl
    
    batch --> files_table
    batch --> results_table
    batch --> config_panel
    batch --> mission_ctrl
    
    doc --> files_table
    doc --> config_panel
    doc --> mission_ctrl
    
    qr --> results_table
    qr --> config_panel
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/Navigation/Navigation.qml:12-135](), [README.md:147-161](), [README_en.md:135-144]()

#### Command Line Interface

The CLI allows for scripting and automation of OCR tasks from the command line.

Sources: [README.md:249-252](), [README_en.md:225-226](), [UmiOCR-data/py_src/run.py:142-149]()

#### HTTP API

The HTTP API enables integration with other applications and remote control of Umi-OCR functionality.

Sources: [README.md:249-252](), [README_en.md:225-226]()

### 4. Configuration System

The configuration system manages application settings at both global and feature-specific levels. It handles user preferences, OCR engine parameters, and interface settings.

Key features:
- Persistent storage of settings
- Default configurations for various components
- Live updating of settings throughout the application

Sources: [README.md:238-248](), [README_en.md:212-219](), [UmiOCR-data/py_src/run.py:88]()

### 5. Internationalization System

The internationalization system enables multilingual support throughout the application.

Key features:
- Multiple language support (Chinese, English, Japanese, etc.)
- Translation files management
- Automatic language detection based on system settings

Sources: [README.md:138-146](), [README_en.md:122-127](), [UmiOCR-data/py_src/run.py:92-110](), [UmiOCR-data/about.json:29-148]()

## Processing Workflow

The core workflow of Umi-OCR can be summarized as follows:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant Mission as "Mission System"
    participant OCR as "OCR Engine"
    participant TextProc as "Text Processing"
    participant Output as "Output System"
    
    UI->>Mission: Create OCR task
    Mission->>OCR: Process image(s)
    OCR->>TextProc: Return recognized text blocks
    TextProc->>TextProc: Apply layout parsing
    TextProc->>TextProc: Apply ignore regions (if configured)
    TextProc->>Output: Format results
    Output->>Mission: Return formatted results
    Mission->>UI: Update UI with results
```

Sources: [README.md:154-161](), [README_en.md:139-144]()

## Data Flow

```mermaid
flowchart LR
    subgraph "Input"
        screenshot["Screenshot Capture"]
        image_file["Image Files"]
        document["PDF/Document"]
        qr_input["QR Code Input"]
    end
    
    subgraph "Processing"
        mission["Mission Manager"]
        image_preproc["Image Preprocessing"]
        ocr_engine["OCR Engine"]
        text_process["Text Post-Processing"]
    end
    
    subgraph "Output"
        text_out["Text Output"]
        pdf_out["PDF Output"]
        json_out["JSON Output"]
        csv_out["CSV Output"]
    end
    
    screenshot --> mission
    image_file --> mission
    document --> mission
    qr_input --> mission
    
    mission --> image_preproc
    image_preproc --> ocr_engine
    ocr_engine --> text_process
    
    text_process --> text_out
    text_process --> pdf_out
    text_process --> json_out
    text_process --> csv_out
```

Sources: [README.md:182-190](), [README_en.md:162-166]()

## Extension Mechanisms

Umi-OCR is designed to be extensible through its plugin system, allowing for additional OCR engines and features to be integrated.

Key extension points:
- OCR engine plugins
- Text post-processing modules
- Output format handlers

For more details on the plugin system, refer to the [Plugin System](#6.1) page.

Sources: [README.md:257-264](), [README_en.md:229-236](), [UmiOCR-data/py_src/run.py:86]()

## Integration with Other Systems

Umi-OCR provides interfaces for integration with other systems:

- **Command Line Interface**: For scripting and automation. See [Command Line Interface](#3.2) for details.
- **HTTP API**: For remote control and integration with web applications. See [HTTP API](#3.3) for details.

Sources: [README.md:249-252](), [README_en.md:225-226]()

## Technology Stack

Umi-OCR is built using the following core technologies:

| Component | Technology |
|-----------|------------|
| Frontend | Qt/QML |
| Backend | Python |
| OCR Engines | PaddleOCR, RapidOCR |
| Runtime Packaging | PyStand (customized) |
| Supported Platforms | Windows, Linux |

Sources: [README.md:285-294](), [README_en.md:229-236](), [UmiOCR-data/py_src/run.py:1-10]()

---

