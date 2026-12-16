<!-- source: DeepWiki mcp.deepwiki.com · repo RayVentura/ShortGPT · page 7 User Interface · fetched 2026-11-17 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [gui/content_automation_ui.py](gui/content_automation_ui.py)
- [gui/gui_gradio.py](gui/gui_gradio.py)
- [runShortGPT.py](runShortGPT.py)
- [shortGPT/database/content_database.py](shortGPT/database/content_database.py)

</details>



This document provides a technical overview of the ShortGPT user interface system, which serves as the primary interface for users to interact with the ShortGPT content generation framework. The UI allows users to create automated short-form videos, longer-form videos, and translate videos into multiple languages through a web-based interface built with Gradio.

For information about specific Content Engines that power the functionality behind the UI, see [Content Engine System](#2). For details on Asset Management that supports the UI, see [Asset Management](#4).

## UI Architecture Overview

ShortGPT implements a web-based user interface using the Gradio framework. The UI is organized into a tab-based structure with primary tabs for Content Automation, Asset Library, and Configuration.

```mermaid
graph TD
    ShortGptUI["ShortGptUI (Main Interface)"] --> ContentTab["Content Automation Tab"]
    ShortGptUI --> AssetTab["Asset Library Tab"]
    ShortGptUI --> ConfigTab["Configuration Tab"]
    
    ContentTab --> ShortUI["Short Automation UI"]
    ContentTab --> VideoUI["Video Automation UI"]
    ContentTab --> TranslationUI["Video Translation UI"]
    
    ShortUI --> RedditShort["Reddit Short Automation"]
    ShortUI --> FactsShort["Facts Short Automation"]
    
    AssetTab --> AssetUpload["Asset Upload"]
    AssetTab --> AssetBrowser["Asset Browser"]
    
    ConfigTab --> APIKeys["API Key Configuration"]
```

Sources: [gui/gui_gradio.py:19-28](), [gui/content_automation_ui.py:14-29]()

## Main UI Components

### ShortGptUI Class

The `ShortGptUI` class is the central component that initializes and manages the entire user interface. It inherits from `AbstractBaseUI` and is responsible for:

1. Creating the Gradio interface with all tabs
2. Launching the web server
3. Handling server configuration (local vs. Colab)

The interface is served on port 31415 by default and can be configured to run locally or be shared via Colab.

```mermaid
classDiagram
    class AbstractBaseUI {
        +ui_name: string
    }
    
    class ShortGptUI {
        -colab: boolean
        +create_interface()
        +launch()
    }
    
    AbstractBaseUI <|-- ShortGptUI
```

Sources: [gui/gui_gradio.py:11-37](), [runShortGPT.py:1-4]()

### Content Automation UI

The Content Automation tab provides access to three main automation options:

1. **Short Automation**: Create short-form videos (like TikTok, Instagram Reels, YouTube Shorts)
2. **Video Automation**: Create longer-form videos with stock assets
3. **Video Translation**: Translate and dub existing videos into multiple languages

The `GradioContentAutomationUI` class manages this tab and dynamically shows/hides the appropriate UI based on user selection.

Sources: [gui/content_automation_ui.py:9-29]()

## UI-to-Engine Interaction

The user interface communicates with the underlying Content Engines to execute automation tasks. Each specialized UI component connects to its corresponding Content Engine.

```mermaid
graph TD
    ShortUI["Short Automation UI"] --> ShortEngine["ContentShortEngine"]
    ShortUI --> RedditEngine["RedditShortEngine"]
    ShortUI --> FactsEngine["FactsShortEngine"]
    
    VideoUI["Video Automation UI"] --> VideoEngine["ContentVideoEngine"]
    
    TranslationUI["Video Translation UI"] --> TranslationEngine["ContentTranslationEngine"]
    TranslationUI --> MultiLanguageEngine["MultiLanguageTranslationEngine"]
    
    subgraph "UI Layer"
        ShortUI
        VideoUI
        TranslationUI
    end
    
    subgraph "Engine Layer"
        ShortEngine
        RedditEngine
        FactsEngine
        VideoEngine
        TranslationEngine
        MultiLanguageEngine
    end
```

Sources: [gui/content_automation_ui.py:14-29]()

## UI Launch and Initialization Process

When ShortGPT starts, the following sequence occurs to initialize and launch the UI:

1. The `runShortGPT.py` script creates an instance of `ShortGptUI`
2. The `launch()` method creates the interface and starts the server
3. The server begins listening on port 31415
4. Signal handlers are set up to handle graceful shutdown

```mermaid
sequenceDiagram
    participant runShortGPT
    participant ShortGptUI
    participant Gradio
    
    runShortGPT->>ShortGptUI: ShortGptUI(colab=False)
    runShortGPT->>ShortGptUI: launch()
    ShortGptUI->>ShortGptUI: create_interface()
    ShortGptUI->>+Gradio: queue().launch(port=31415)
    Gradio-->>-ShortGptUI: server running
```

Sources: [runShortGPT.py:1-4](), [gui/gui_gradio.py:30-37]()

## Detailed Tab Structure

### Content Automation Tab

The Content Automation tab is the primary interface for creating content. It provides three main options that users can select via radio buttons:

- **Short Automation**: For creating viral-style short-form videos
- **Video Automation**: For creating longer educational or informational videos
- **Video Translation**: For translating existing videos to other languages

Each option displays a different UI when selected, using Gradio's dynamic visibility features.

Sources: [gui/content_automation_ui.py:14-29]()

### Asset Library Tab

The Asset Library tab allows users to:

1. Upload custom assets (images, videos, audio)
2. Browse existing assets in the database
3. Preview assets before using them in content

The Asset Library UI is created by the `AssetLibrary` class and connects to the `AssetDatabase` backend for persistence.

Sources: [gui/gui_gradio.py:26](), [shortGPT/database/content_database.py:5-27]()

### Configuration Tab

The Configuration tab provides interfaces for:

1. Setting up API keys for various services (OpenAI, ElevenLabs, etc.)
2. Configuring global settings
3. Managing voice and language preferences

The Configuration UI is created by the `ConfigUI` class.

Sources: [gui/gui_gradio.py:27]()

## Docker Deployment

ShortGPT's UI can be deployed using Docker, which encapsulates the application and its dependencies. The Dockerfile:

1. Uses Python 3.10 as the base image
2. Installs FFmpeg for video processing
3. Installs Python dependencies
4. Exposes port 31415 for web access
5. Runs `runShortGPT.py` to start the UI

```mermaid
graph TD
    DockerBuild["Docker Build"] --> DockerImage["ShortGPT Docker Image"]
    DockerImage --> DockerRun["Docker Run Container"]
    DockerRun --> UIAccess["Access UI at http://localhost:31415"]
```

Sources: [Dockerfile:1-27]()

## User Interaction Flow

The typical user flow through the ShortGPT UI follows this pattern:

```mermaid
graph TD
    Start["Start ShortGPT"] --> ConfigSetup["Configure API Keys"]
    ConfigSetup --> SelectTask["Select Content Task"]
    SelectTask --> InputPrompt["Input Content Prompt/Description"]
    InputPrompt --> ConfigOptions["Configure Options"]
    ConfigOptions --> GenerateContent["Generate Content"]
    GenerateContent --> ReviewOutput["Review Output"]
    ReviewOutput --> Download["Download Content"]
    
    SelectTask --> UploadAssets["Upload Custom Assets (Optional)"]
    UploadAssets --> InputPrompt
```

Sources: [gui/content_automation_ui.py:14-29](), [gui/gui_gradio.py:19-28]()

## Technical Implementation

ShortGPT's UI is built using Gradio 3.x, which provides a Python-based framework for creating web interfaces. The main technical aspects include:

1. **Component Organization**: UI components are organized into classes that represent tabs and sections
2. **Event Handling**: Gradio's event system is used to handle user interactions
3. **Dynamic Visibility**: Components are shown/hidden based on user selections
4. **Server Configuration**: The Gradio server is configured for various deployment scenarios

The UI runs as a web server that can be accessed via a browser, making it compatible with both local development and cloud environments like Google Colab.

Sources: [gui/gui_gradio.py:11-37](), [gui/content_automation_ui.py:9-29]()

---

