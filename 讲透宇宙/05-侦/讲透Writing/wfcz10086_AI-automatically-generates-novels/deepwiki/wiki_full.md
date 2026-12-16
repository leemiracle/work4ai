# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



The AI Novel Writing Assistant is a productivity tool designed to accelerate novel creation through AI-powered content generation and sophisticated prompt management. This system enables authors and writing studios to efficiently produce high-quality novels by leveraging advanced AI language models with professionally crafted writing prompts.

For detailed system architecture information, see [System Architecture](#1.1). To learn about specific features, refer to [Key Features](#1.2). For setup instructions, check the [Getting Started](#1.3) guide.

## System Purpose

The AI Novel Writing Assistant serves as a comprehensive novel writing environment that:

1. Accelerates the writing process through AI-generated content
2. Maintains writing quality through specialized prompts and optimization tools
3. Organizes novel structure through hierarchical content management
4. Enhances productivity through specialized tools and shortcut systems
5. Provides versatility through support for multiple AI models

## High-Level System Overview

The following diagram illustrates the primary components of the AI Novel Writing Assistant:

```mermaid
graph TD
    subgraph "User Interface Components"
        WebUI["Web Interface"]
        PromptMgmt["Prompt Management"]
        NovelStructure["Novel Structure Management"]
        AITools["AI Optimization Tools"]
        EnhancementTools["Enhancement Tools"]
    end

    subgraph "Backend Components"
        Flask["Flask Server"]
        GenEndpoint["/gen Endpoint"]
        Gen2Endpoint["/gen2 Endpoint"]
    end

    subgraph "AI Services"
        DeepSeek["DeepSeek API"]
        OtherModels["Alternative AI Models"]
    end

    User(("Author/User")) --> WebUI
    WebUI --> PromptMgmt
    WebUI --> NovelStructure
    WebUI --> AITools
    WebUI --> EnhancementTools
    
    WebUI --> Flask
    Flask --> GenEndpoint
    Flask --> Gen2Endpoint
    
    GenEndpoint --> DeepSeek
    Gen2Endpoint --> DeepSeek
    GenEndpoint --> OtherModels
    Gen2Endpoint --> OtherModels
```

Sources: [README.md:104-106](). This diagram is derived from the system description and architecture information in the README file.

## Key Components

### Web Interface

The system provides a comprehensive web-based interface that integrates all the novel writing tools in one environment. It includes specialized views for outline creation, chapter planning, and content generation, along with various enhancement tools.

### Prompt Management System

At the core of the system is a sophisticated three-tier prompt management system designed specifically for novel writing:

```mermaid
graph TD
    subgraph "Prompt Management System"
        OutlinePrompts["Outline Prompts"]
        ChapterPrompts["Chapter Prompts"]
        ContentPrompts["Content Prompts"]
        VariableSystem["Variable Substitution System"]
    end
    
    OutlinePrompts --> ChapterPrompts
    ChapterPrompts --> ContentPrompts
    
    subgraph "Variables"
        Background["${background}"]
        Characters["${characters}"]
        Relationships["${relationships}"]
        Plot["${plot}"]
        Style["${style}"]
        Outline["${outline}"]
        ChapterOutline["${chapter_outline}"]
    end
    
    VariableSystem --> Background
    VariableSystem --> Characters
    VariableSystem --> Relationships
    VariableSystem --> Plot
    VariableSystem --> Style
    VariableSystem --> Outline
    VariableSystem --> ChapterOutline
```

Sources: [README.md:147-219]()

The prompt system uses variables like `${background}`, `${characters}`, and `${outline}` to dynamically incorporate novel-specific content into the prompts, creating contextually relevant generations.

### Novel Structure Management

The system organizes novel content in a hierarchical structure:

| Level | Purpose | Tools |
|-------|---------|-------|
| Outline | Story structure, plot points, character arcs | Mind map editor, AI generation, right-click optimization |
| Chapters | Chapter-by-chapter planning with key events | Mind map expansion, AI generation, right-click optimization |
| Content | Detailed narrative text | AI generation with context, right-click enhancement options |

Sources: [README.md:263-268]()

### AI Generation System

The core of the content generation system is built around two main API endpoints:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant Flask as "Flask Backend"
    participant AI as "AI Models"
    
    User->>WebUI: Request Content Generation
    WebUI->>Flask: POST /gen with prompt
    Note right of WebUI: High-quality generation endpoint
    Flask->>AI: Forward request to AI model
    AI-->>Flask: Stream response
    Flask-->>WebUI: Stream response to UI
    WebUI-->>User: Display generated content
    
    User->>WebUI: Request Self-Optimization
    WebUI->>Flask: POST /gen2 with prompt
    Note right of WebUI: Self-optimization/iteration endpoint
    Flask->>AI: Forward request to AI model
    AI-->>Flask: Stream response
    Flask-->>WebUI: Stream response to UI
    WebUI-->>User: Display optimized content
```

Sources: [README.md:20-21]()

The system supports two main endpoints:
- `/gen`: For high-quality generation of outlines, chapters, and content
- `/gen2`: For AI self-optimization and book splitting functionality

### Enhancement Tools

The system includes several specialized tools to enhance the novel writing process:

1. **Mind Map Editor**: Visual creation of novel outlines and chapter structures
2. **Book Splitter**: Tool for analyzing and splitting books into chapters
3. **Theme Customization**: Personalized UI appearance
4. **Knowledge Base**: Management system for storing and reusing information
5. **Right-Click Menu System**: Context-sensitive optimization options
6. **Book Info Generator**: AI-assisted creation of book titles and summaries
7. **AI Optimizer**: Text enhancement and refinement tool

Sources: [README.md:115-142]()

## Workflow Overview

The typical workflow for using the AI Novel Writing Assistant follows these steps:

```mermaid
graph TD
    Start["Start New Project"] --> SetupBasics["Setup Basic Information"]
    SetupBasics --> GenerateTitleInfo["Generate Book Title & Info"]
    GenerateTitleInfo --> CreateOutline["Create Novel Outline"]
    CreateOutline --> ExpandChapters["Expand into Chapter Outlines"]
    ExpandChapters --> GenerateContent["Generate Chapter Content"]
    GenerateContent --> Optimize["Optimize Content"]
    Optimize --> Export["Export Completed Novel"]
    
    subgraph "Iterative Process"
        Optimize --> RefineOutline["Refine Outline"]
        RefineOutline --> ExpandChapters
    end
    
    subgraph "Tools Used"
        CreateOutline --- MindMap["Mind Map Editor"]
        CreateOutline --- PromptSystem["Outline Prompts"]
        ExpandChapters --- ChapterPrompts["Chapter Prompts"]
        GenerateContent --- ContentPrompts["Content Prompts"]
        Optimize --- RightClickMenu["Right-Click Menu"]
        Optimize --- AIOptimizer["AI Optimizer"]
    end
```

Sources: [README.md:242-268]()

## Technical Stack

The AI Novel Writing Assistant is built on the following technologies:

| Component | Technologies |
|-----------|--------------|
| Frontend | HTML, CSS, JavaScript, jQuery |
| Backend | Python, Flask |
| AI Integration | DeepSeek API, support for other LLMs |
| Data Storage | Local browser storage, JSON files |
| User Experience | Client-side rendering, event-driven UI |

Sources: [README.md:270-280]()

## Model Support

The system is designed to work with multiple AI language models:

1. DeepSeek (default)
2. ChatGPT
3. Other major models through configurable API endpoints

The model can be configured by modifying the appropriate API settings in the Flask application.

Sources: [README.md:285-304]()

For more detailed information about specific system components and features, please refer to the other sections of this documentation.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app.py
- static/fix.js
- templates/index.html

</details>



This document describes the overall architecture of the AI Novel Writing Assistant system, detailing the major components, their interactions, and implementation details. For specific features and how-to guides, see [Key Features](#1.2) and [Getting Started](#1.3).

## Overview

The AI Novel Writing Assistant is an AI-powered creative writing tool built with a browser-centric architecture. The system employs a web interface for user interaction, a Flask backend for server-side processing, and integrates with the DeepSeek AI API for text generation. The application is designed to provide a comprehensive environment for novel creation, from initial concept development to detailed chapter writing.

Sources: [README.md:1-100](), [app.py:1-10]()

## High-Level Architecture

```mermaid
graph TD
    subgraph "Client Browser"
        WebUI["Web Interface (HTML/JS/CSS)"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "Server"
        Flask["Flask Backend"]
    end
    
    subgraph "External Services"
        DeepSeekAPI["DeepSeek AI API"]
    end
    
    WebUI <--> LocalStorage
    WebUI <--> |"HTTP Requests/Responses"| Flask
    Flask <--> |"API Calls"| DeepSeekAPI
    
    class WebUI,Flask,DeepSeekAPI primary
    classDef primary stroke-width:2px
```

The architecture follows a client-server model with:
- **Client-side**: Web interface handling most user interactions and local data storage
- **Server-side**: Flask backend primarily acting as a proxy to the AI model
- **External services**: DeepSeek AI API providing the text generation capabilities

Sources: [app.py:1-139](), [templates/index.html:1-25]()

## Core Components

### Web Interface (Frontend)

The frontend provides a rich user interface for novel writing and management, built with HTML, CSS, JavaScript, and jQuery.

```mermaid
graph TD
    subgraph "Web Interface"
        MainUI["Main UI Components"]
        EnhancementTools["Enhancement Tools"]
        LocalData["Local Data Management"]
        EventHandlers["Event Handlers"]
    end
    
    subgraph "Main UI Components"
        Settings["Settings Panel"]
        Outline["Outline Editor"]
        ChapterMgmt["Chapter Management"]
        ContentEditor["Content Editor"]
        ContextMenus["Context Menus"]
    end
    
    subgraph "Enhancement Tools"
        ThemeSwitcher["theme-switcher.js"]
        ModeShortcut["mode-shortcut.js"]
        BookSplitter["book-splitter.js"]
        PromptEditor["prompt-editor.js"]
        KnowledgeBase["knowledge-base.js"]
        MindMap["mind.js"]
        BookInfoGen["bookinfo.js"]
    end
    
    MainUI --> Settings
    MainUI --> Outline
    MainUI --> ChapterMgmt
    MainUI --> ContentEditor
    MainUI --> ContextMenus
    
    EnhancementTools --> ThemeSwitcher
    EnhancementTools --> ModeShortcut
    EnhancementTools --> BookSplitter
    EnhancementTools --> PromptEditor
    EnhancementTools --> KnowledgeBase
    EnhancementTools --> MindMap
    EnhancementTools --> BookInfoGen
    
    MainUI <--> LocalData
    MainUI <--> EventHandlers
    EnhancementTools <--> LocalData
    EnhancementTools <--> EventHandlers
```

Key frontend components:
- **Main UI Components**: Core interface elements for novel creation
- **Enhancement Tools**: Additional tools to improve workflow and functionality
- **Local Data Management**: Handles storing and retrieving data from browser's localStorage
- **Event Handlers**: Manages user interactions and system events

Sources: [templates/index.html:21-358](), [templates/index.html:1076-1085]()

### Flask Backend

The Flask backend serves the web interface and acts as a proxy to the DeepSeek AI API.

```mermaid
graph TD
    subgraph "Flask Backend"
        Server["app.py: Flask Server"]
        Routes["API Routes"]
        ErrorHandling["Error Handling"]
        StreamProcessing["Stream Processing"]
    end
    
    subgraph "API Routes"
        IndexRoute["/: Serve Web Interface"]
        GenRoute["/gen: High-Quality Generation"]
        Gen2Route["/gen2: Secondary Generation"]
    end
    
    Server --> Routes
    Server --> ErrorHandling
    Server --> StreamProcessing
    
    Routes --> IndexRoute
    Routes --> GenRoute
    Routes --> Gen2Route
    
    GenRoute --> StreamProcessing
    Gen2Route --> StreamProcessing
```

The backend implements:
- **Route `/`**: Serves the main web interface
- **Route `/gen`**: Primary AI generation endpoint for high-quality content
- **Route `/gen2`**: Secondary endpoint for AI self-optimization and analysis
- **Stream Processing**: Handles streamed responses from the AI API

Sources: [app.py:19-136]()

### AI Integration

The system integrates with the DeepSeek AI API for text generation capabilities.

```mermaid
sequenceDiagram
    participant WebUI as "Web UI"
    participant Backend as "Flask Backend"
    participant AI as "DeepSeek API"
    
    WebUI->>Backend: POST /gen with prompt
    Backend->>AI: Stream request to API_ENDPOINT
    AI-->>Backend: Stream response
    loop For each chunk
        Backend-->>WebUI: Stream text chunk
        WebUI->>WebUI: Update UI
    end
```

Key aspects of AI integration:
- **API Configuration**: Endpoint and authentication ([app.py:10-17]())
- **Streaming**: Real-time text streaming for responsive UI
- **Error Handling**: Robust error management for API issues

Sources: [app.py:10-17](), [app.py:23-78](), [app.py:80-135]()

## Data Flow Architecture

```mermaid
flowchart TD
    User([User])
    WebInterface["Web Interface"]
    
    subgraph "User Input Flow"
        Settings["Novel Settings"]
        PromptConfig["Prompt Configuration"]
        GenRequest["Generation Request"]
    end
    
    subgraph "Backend Processing"
        Flask["Flask Server"]
        AIRequest["Format AI Request"]
        StreamHandler["Stream Handler"]
    end
    
    subgraph "AI Processing"
        DeepSeekAPI["DeepSeek API"]
        TextGeneration["Text Generation"]
    end
    
    subgraph "Response Flow"
        StreamResponse["Streamed Response"]
        UIUpdate["UI Update"]
        LocalSave["Save to localStorage"]
    end
    
    User -->|"Inputs"| WebInterface
    WebInterface -->|"Configures"| Settings
    WebInterface -->|"Customizes"| PromptConfig
    WebInterface -->|"Triggers"| GenRequest
    
    GenRequest -->|"POST /gen or /gen2"| Flask
    Settings & PromptConfig -->|"Variables"| AIRequest
    Flask -->|"Formats request"| AIRequest
    AIRequest -->|"API call"| DeepSeekAPI
    DeepSeekAPI -->|"Processes"| TextGeneration
    TextGeneration -->|"Returns"| StreamResponse
    StreamResponse -->|"Handled by"| StreamHandler
    StreamHandler -->|"Sends chunks"| UIUpdate
    UIUpdate -->|"Updates"| WebInterface
    WebInterface -->|"Stores"| LocalSave
    LocalSave -->|"Persists between sessions"| WebInterface
    WebInterface -->|"Displays to"| User
```

The data flow follows these steps:
1. User configures novel settings and prompts
2. User triggers content generation (outline, chapter, content)
3. Request is sent to Flask backend
4. Backend formats request and forwards to DeepSeek API
5. API generates text and returns streamed response
6. Backend processes stream and forwards to frontend
7. Frontend updates UI in real-time and saves to localStorage

Sources: [templates/index.html:500-645](), [app.py:23-78]()

## Key Subsystems

### Prompt Management System

The Prompt Management System is a sophisticated template engine that builds AI prompts using configurable templates and variable substitution.

```mermaid
graph TD
    subgraph "Prompt Management System"
        Templates["Prompt Templates"]
        Variables["Variable System"]
        Substitution["Variable Substitution"]
    end
    
    subgraph "Prompt Templates"
        OutlinePrompt["outline-prompt"]
        ChapterPrompt["chapter-prompt"]
        ContentPrompt["content-prompt"]
        ContextMenuPrompts["Right-Click Prompts"]
    end
    
    subgraph "Variable System"
        BackgroundVar["${background}"]
        CharactersVar["${characters}"]
        RelationshipsVar["${relationships}"]
        PlotVar["${plot}"]
        StyleVar["${style}"]
        OutlineVar["${outline}"]
        ChapterVar["${chapter_outline}"]
        SelectedTextVar["${selected_text}"]
    end
    
    Templates --> OutlinePrompt
    Templates --> ChapterPrompt
    Templates --> ContentPrompt
    Templates --> ContextMenuPrompts
    
    Variables --> BackgroundVar
    Variables --> CharactersVar
    Variables --> RelationshipsVar
    Variables --> PlotVar
    Variables --> StyleVar
    Variables --> OutlineVar
    Variables --> ChapterVar
    Variables --> SelectedTextVar
    
    OutlinePrompt & ChapterPrompt & ContentPrompt & ContextMenuPrompts --> Substitution
    BackgroundVar & CharactersVar & RelationshipsVar & PlotVar & StyleVar & OutlineVar & ChapterVar & SelectedTextVar --> Substitution
```

The system:
- Supports three primary prompt types: outline, chapter, and content
- Uses a variable substitution system to inject context
- Allows for full customization of prompt templates
- Powers the right-click context menu system

Sources: [templates/index.html:42-196](), [templates/index.html:501-507](), [templates/index.html:524-532](), [templates/index.html:608-615](), [templates/index.html:860-867]()

### Novel Structure Management

The system organizes novels in a hierarchical structure:

| Level | Purpose | Storage | Generation |
|-------|---------|---------|------------|
| Outline | Overall novel structure | `#outline` textarea | `/gen` endpoint |
| Chapters | Chapter-by-chapter planning | `.chapter-outline` textareas | `/gen` using chapter template |
| Content | Detailed chapter content | `.chapter-content-text` textareas | `/gen` using content template |

```mermaid
graph TD
    subgraph "Novel Structure"
        Outline["Outline (Story Overview)"]
        Chapters["Chapters (Plot Structure)"]
        Content["Content (Detailed Writing)"]
    end
    
    subgraph "Generation Process"
        OutlineGen["generateOutline()"]
        ChapterGen["generateChaptersFromOutline()"]
        ContentGen["generateContent()"]
    end
    
    subgraph "UI Elements"
        OutlineUI["#outline textarea"]
        ChapterUI["#chapter-temp-content"]
        ContentUI["chapter-content-text textareas"]
        
        SplitFunction["splitIntoChapters()"]
    end
    
    Outline --> Chapters --> Content
    
    OutlineGen --> Outline
    ChapterGen --> Chapters
    ContentGen --> Content
    
    Outline <--> OutlineUI
    Chapters <--> ChapterUI
    ChapterUI --> SplitFunction --> ContentUI
    Content <--> ContentUI
```

Key features:
- **Outline Generation**: Creates overall novel structure
- **Chapter Generation**: Expands outline into detailed chapter plans
- **Content Generation**: Develops fully written chapter content
- **Chapter Splitting**: Intelligently splits generated chapter outlines

Sources: [templates/index.html:317-357](), [templates/index.html:500-645]()

### Right-Click Menu System

The system provides context-sensitive right-click menus for optimizing content at different levels.

```mermaid
graph TD
    subgraph "Right-Click Menu System"
        MenuConfig["Menu Configuration"]
        MenuDisplay["Menu Display"]
        ActionHandler["Action Handler"]
        ResultPreview["Result Preview"]
    end
    
    subgraph "Menu Configuration"
        OutlineMenu["outline-menu-config"]
        ChapterMenu["chapter-menu-config"]
        ContentMenu["content-menu-config"]
    end
    
    subgraph "Context Detection"
        ElementType["Element Type Detection"]
        TextSelection["Selected Text Capture"]
    end
    
    subgraph "Menu Actions"
        AIEval["AI Evaluation"]
        ContentOptimization["Content Optimization"]
        StyleImprovement["Style Improvement"]
        DetailAddition["Detail Addition"]
    end
    
    MenuConfig --> OutlineMenu
    MenuConfig --> ChapterMenu
    MenuConfig --> ContentMenu
    
    OutlineMenu & ChapterMenu & ContentMenu --> MenuDisplay
    
    Context["User Right-Click"] --> ElementType
    Context --> TextSelection
    ElementType & TextSelection --> MenuDisplay
    
    MenuDisplay --> ActionHandler
    ActionHandler --> AIEval
    ActionHandler --> ContentOptimization
    ActionHandler --> StyleImprovement
    ActionHandler --> DetailAddition
    
    AIEval & ContentOptimization & StyleImprovement & DetailAddition --> ResultPreview
    ResultPreview --> UserApproval["User Approval"]
    UserApproval -->|"Apply Changes"| DocumentUpdate["Document Update"]
```

This subsystem:
- Provides different menu options based on context (outline, chapter, content)
- Captures selected text for targeted enhancement
- Sends context-aware prompts to the AI model
- Previews changes before applying them
- Dynamically binds to all content areas

Sources: [templates/index.html:198-312](), [templates/index.html:789-906](), [templates/index.html:1005-1074]()

### Enhancement Tools

The system includes various enhancement tools to improve the writing experience:

```mermaid
graph TD
    subgraph "Enhancement Tools"
        ThemeSwitcher["theme-switcher.js: UI Appearance"]
        ModeShortcut["mode-shortcut.js: Keyboard Shortcuts"]
        BookSplitter["book-splitter.js: Book Analysis"]
        PromptEditor["prompt-editor.js: Prompt Management"]
        KnowledgeBase["knowledge-base.js: Reference Storage"]
        MindMap["mind.js: Visual Planning"]
        BookInfo["bookinfo.js: Title & Summary Generation"]
    end
    
    WebUI["Web Interface"] --> ThemeSwitcher
    WebUI --> ModeShortcut
    WebUI --> BookSplitter
    WebUI --> PromptEditor
    WebUI --> KnowledgeBase
    WebUI --> MindMap
    WebUI --> BookInfo
    
    ThemeSwitcher --> UICustomization["UI Customization"]
    ModeShortcut --> ShortcutManagement["Shortcut Management"]
    BookSplitter --> TextAnalysis["Text Analysis"]
    PromptEditor --> PromptCustomization["Prompt Customization"]
    KnowledgeBase --> ReferenceManagement["Reference Management"]
    MindMap --> VisualPlanning["Visual Planning"]
    BookInfo --> MetadataGeneration["Metadata Generation"]
```

Each tool serves a specific purpose:
- **Theme Switcher**: Customizes the application's appearance
- **Mode Shortcuts**: Provides keyboard shortcuts for efficient workflow
- **Book Splitter**: Analyzes existing books and splits them into chapters
- **Prompt Editor**: Advanced editing of AI prompts
- **Knowledge Base**: Stores reference information for consistent writing
- **Mind Map Editor**: Visual tool for planning novel structure
- **Book Info Generator**: Creates titles and summaries for books

Sources: [templates/index.html:1076-1085](), [README.md:115-143]()

## Data Persistence

The system uses browser's localStorage for data persistence, storing:

| Data Type | Purpose | Implementation |
|-----------|---------|----------------|
| Novel Settings | Background, characters, relationships, etc. | `saveState()`/`loadState()` |
| Prompt Configurations | Custom prompt templates | `saveState()`/`loadState()` |
| Menu Configurations | Custom right-click menu options | `saveState()`/`loadState()` |
| Novel Content | Outline, chapters, and content | `saveState()`/`loadState()` |
| UI Preferences | Theme, mode settings | Tool-specific storage |

```mermaid
graph TD
    subgraph "Data Persistence System"
        AutoSave["Automatic Saving"]
        ManualSave["Manual Operations"]
        StateManagement["State Management"]
    end
    
    subgraph "Saved Data"
        Settings["Novel Settings"]
        PromptConfig["Prompt Configurations"]
        MenuConfig["Menu Configurations"]
        NovelContent["Novel Content"]
        UIPreferences["UI Preferences"]
    end
    
    subgraph "Storage Mechanisms"
        LocalStorage["Browser localStorage"]
    end
    
    InputEvents["User Input Events"] --> AutoSave
    ButtonClicks["Button Click Events"] --> ManualSave
    
    AutoSave & ManualSave --> StateManagement
    StateManagement -->|"saveState()"| LocalStorage
    LocalStorage -->|"loadState()"| StateManagement
    
    StateManagement --> Settings
    StateManagement --> PromptConfig
    StateManagement --> MenuConfig
    StateManagement --> NovelContent
    StateManagement --> UIPreferences
```

Implementation details:
- `saveState()` and `loadState()` functions handle data serialization
- Automatic saving on input events
- Manual saving on specific operations
- Debounced saving to prevent excessive writes

Sources: [templates/index.html:372-499](), [templates/index.html:976-997]()

## Communication Protocol

The system's communication architecture is based on HTTP:

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant Backend as "Flask Backend"
    participant AI as "DeepSeek API"
    
    User->>WebUI: Configure novel settings
    User->>WebUI: Request content generation
    WebUI->>Backend: POST /gen with prompt
    Backend->>AI: POST to API_ENDPOINT
    AI-->>Backend: Stream response
    Backend-->>WebUI: Stream text chunks
    WebUI-->>User: Display generated text
    
    User->>WebUI: Select text for optimization
    User->>WebUI: Right-click, select menu option
    WebUI->>Backend: POST /gen with optimization prompt
    Backend->>AI: POST to API_ENDPOINT
    AI-->>Backend: Stream response
    Backend-->>WebUI: Stream text chunks
    WebUI-->>User: Show preview
    User->>WebUI: Apply or cancel changes
```

Key protocols:
- **Client to Server**: HTTP POST requests with JSON payloads
- **Server to AI**: HTTP POST with stream processing
- **UI Updates**: Real-time streaming of text chunks
- **Data Storage**: localStorage API for client-side persistence

Sources: [app.py:19-78](), [templates/index.html:500-645]()

## Extensibility and Integration

The system is designed for extensibility:

| Extension Point | Purpose | Implementation |
|-----------------|---------|----------------|
| AI Models | Support for different AI providers | Multiple `app-*.py` files |
| Enhancement Tools | Additional writing tools | Modular JS files in `static/` |
| UI Themes | Custom appearance | `theme-switcher.js` |
| Prompt Templates | Custom generation instructions | Editable templates |

```mermaid
graph TD
    subgraph "Core System"
        WebUI["Web Interface"]
        Backend["Flask Backend"]
    end
    
    subgraph "Extensibility Points"
        AIModels["Alternative AI Models"]
        NewTools["Additional Tools"]
        UIThemes["UI Themes"]
        PromptTemplates["Prompt Templates"]
    end
    
    Backend --> AIModels
    WebUI --> NewTools
    WebUI --> UIThemes
    WebUI --> PromptTemplates
    
    AIModels -->|"Implementation"| ModelFiles["Multiple app-*.py files"]
    NewTools -->|"Implementation"| JSModules["Modular JS files"]
    UIThemes -->|"Implementation"| ThemeSystem["Theme Switcher"]
    PromptTemplates -->|"Implementation"| TemplateEditor["Prompt Editor"]
```

The architecture allows for:
- Easy switching between AI providers
- Adding new enhancement tools
- Customizing UI appearance
- Tailoring prompts for different writing styles

Sources: [README.md:104-114](), [README.md:285-305]()

## Conclusion

The AI Novel Writing Assistant uses a browser-centric architecture with minimal backend dependencies, optimized for flexibility and ease of use. The system's key strengths are:

1. Sophisticated prompt management with variable substitution
2. Hierarchical novel structure organization
3. Context-sensitive optimization tools
4. Rich enhancement features
5. Client-side persistence
6. Extensible architecture for various AI models

This architecture enables a powerful creative writing environment that leverages AI capabilities while maintaining user control over the creative process.

Sources: [README.md:1-357]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This page documents the key features of the AI Novel Writing Assistant, a comprehensive system designed to accelerate novel creation through AI-powered content generation and prompt management. We focus on the technical implementation details and core functionality that enable efficient novel writing.

For information about installation and setup, see [Getting Started](#1.3). For details on the overall system design, refer to [System Architecture](#1.1).

## Feature Overview

```mermaid
graph TB
    subgraph "AI Novel Writing Assistant Feature Architecture"
        PromptSystem["Prompt Management System"]
        AIGeneration["AI Content Generation"]
        RightClickSystem["Context Menu System"]
        EnhancementTools["Enhancement Tools"]
        DataManagement["Data Management"]
    end
    
    PromptSystem --> VariableSystem["Variable Substitution"]
    PromptSystem --> OutlinePrompt["Outline Prompts"]
    PromptSystem --> ChapterPrompt["Chapter Prompts"] 
    PromptSystem --> ContentPrompt["Content Prompts"]
    
    AIGeneration --> OutlineGen["Outline Generation"]
    AIGeneration --> ChapterGen["Chapter Generation"]
    AIGeneration --> ContentGen["Content Generation"]
    AIGeneration --> BookInfoGen["Book Info Generation"]
    
    RightClickSystem --> OutlineMenu["Outline Optimization"]
    RightClickSystem --> ChapterMenu["Chapter Optimization"]
    RightClickSystem --> ContentMenu["Content Optimization"]
    
    EnhancementTools --> ThemeSwitcher["Theme Customization"]
    EnhancementTools --> BookSplitter["Book Splitter"]
    EnhancementTools --> MindMap["Mind Map Editor"]
    EnhancementTools --> KnowledgeBase["Knowledge Base"]
    EnhancementTools --> ModeShortcut["Mode & Shortcuts"]
    
    DataManagement --> LocalStorage["Local Storage"]
    DataManagement --> ImportExport["Config Import/Export"]
    DataManagement --> AutoSave["Auto-Save"]
```

Sources: [README.md:115-145]()

## Multi-level Prompt System

The system implements a hierarchical prompt architecture to guide the AI through different stages of novel creation. Each level has specialized prompts optimized for specific writing tasks.

### Prompt Hierarchy

```mermaid
graph TD
    subgraph "promptSystem"
        basePrompts["Base Prompts"] --> outlinePrompts["Outline Prompts"]
        basePrompts --> chapterPrompts["Chapter Prompts"]
        basePrompts --> contentPrompts["Content Prompts"]
    end
    
    outlinePrompts --> outlineFunctions["Story Structure Design"]
    chapterPrompts --> chapterFunctions["Chapter Structure Planning"]
    contentPrompts --> contentFunctions["Writing Technique Guidance"]
    
    outlineFunctions --> O1["coreConflictDesign()"]
    outlineFunctions --> O2["turningPointPlacement()"]
    outlineFunctions --> O3["characterDevelopment()"]
    
    chapterFunctions --> C1["chapterHighlightDefinition()"]
    chapterFunctions --> C2["plotThreadsAdvancement()"]
    chapterFunctions --> C3["emotionalArcPlanning()"]
    chapterFunctions --> C4["foreshadowingPlacement()"]
    
    contentFunctions --> W1["multiSensoryDescription()"]
    contentFunctions --> W2["dialogueCrafting()"]
    contentFunctions --> W3["sceneConstruction()"]
    contentFunctions --> W4["pacingControl()"]
```

Sources: [README.md:146-176]()

### Prompt Content Types

The system offers specialized prompt templates for each novel creation level:

| Prompt Type | Purpose | Implementation Example |
|-------------|---------|------------------------|
| Outline Prompts | Guide story structure design | `作为一名专业的网络小说策划，基于背景、人物、关系等信息设计...` |
| Chapter Prompts | Define chapter structure | `每章节包含：核心看点、情节线索、感情线发展、伏笔设置...` |
| Content Prompts | Direct writing style | `多感官描写要求：视觉场景细节、听觉环境声音、触觉物理感受...` |

Sources: [README.md:146-176]()

### Variable Substitution System

The prompt system includes a dynamic variable substitution mechanism:

```mermaid
graph LR
    subgraph "variableSystem"
        rawPrompt["Raw Template"]
        variablePlaceholders["Variable Placeholders"]
        actualValues["Stored Values"]
        processedPrompt["Final Prompt"]
    end
    
    variablePlaceholders --> |"defined in"| rawPrompt
    actualValues --> |"substituted into"| variablePlaceholders
    rawPrompt --> |"transformed to"| processedPrompt
    
    subgraph "systemVariables"
        var1["${background}"]
        var2["${characters}"]
        var3["${relationships}"]
        var4["${plot}"]
        var5["${style}"]
        var6["${outline}"]
        var7["${chapter_outline}"]
    end
```

Sources: [README.md:210-219]()

## Intelligent Right-Click Menu System

The system features context-sensitive right-click menus that provide specialized optimization options for different content types.

### Menu Structure

```mermaid
graph TB
    subgraph "contextMenuSystem"
        rightClickHandler["Right-Click Event Handler"]
        outlineMenu["Outline Menu"]
        chapterMenu["Chapter Menu"]
        contentMenu["Content Menu"]
    end
    
    rightClickHandler --> |"context: outline"| outlineMenu
    rightClickHandler --> |"context: chapter"| chapterMenu
    rightClickHandler --> |"context: content"| contentMenu
    
    outlineMenu --> O1["aiScoring()"]
    outlineMenu --> O2["deepenConflict()"]
    outlineMenu --> O3["addForeshadowing()"]
    outlineMenu --> O4["improveCharacterMotivation()"]
    outlineMenu --> O5["enhanceEmotionalArc()"]
    
    chapterMenu --> C1["scoreChapter()"]
    chapterMenu --> C2["deepenPlot()"]
    chapterMenu --> C3["intensifyConflict()"]
    chapterMenu --> C4["optimizeStructure()"]
    
    contentMenu --> W1["scoreText()"]
    contentMenu --> W2["enhanceStyle()"]
    contentMenu --> W3["expandDialogue()"]
    contentMenu --> W4["strengthenEmotion()"]
    contentMenu --> W5["addDetail()"]
```

Sources: [README.md:177-209]()

### Optimization Options Table

Each context menu provides targeted optimization options:

| Content Type | Available Optimization Functions |
|--------------|----------------------------------|
| Outline | `aiScoring()`, `deepenConflict()`, `addForeshadowing()`, `improveCharacterMotivation()`, `enhanceEmotionalArc()`, `optimizeRhythm()`, `expandDetail()`, `enhanceClimax()` |
| Chapter | `scoreChapter()`, `deepenPlot()`, `intensifyConflict()`, `optimizeStructure()`, `addDetail()`, `improveDialogue()`, `setupForeshadowing()`, `enhanceEmotion()` |
| Content | `scoreText()`, `enhanceStyle()`, `expandDialogue()`, `strengthenEmotion()`, `addDetail()`, `rewriteViewpoint()`, `removeDidacticism()`, `polishText()` |

Sources: [README.md:177-209]()

## AI Content Generation

The AI Novel Writing Assistant leverages advanced AI models to generate various novel elements through a structured approach.

### Generation Flow

```mermaid
graph TD
    subgraph "contentGenerationFlow"
        userInput["User Input"] --> bookInfoGen["Book Info Generation"]
        bookInfoGen --> outlineGen["Outline Generation"]
        outlineGen --> chapterGen["Chapter Generation"]
        chapterGen --> contentGen["Content Generation"]
        contentGen --> optimization["Content Optimization"]
    end
    
    subgraph "apiIntegration"
        promptConstructor["Prompt Constructor"] --> genEndpoint["POST /gen Endpoint"]
        genEndpoint --> deepSeekAPI["DeepSeek AI API"]
        deepSeekAPI --> responseHandler["Response Handler"]
        responseHandler --> streamHandler["Stream Handler"]
    end
    
    userInput --> promptConstructor
    responseHandler --> bookInfoGen
    responseHandler --> outlineGen
    responseHandler --> chapterGen
    responseHandler --> contentGen
    responseHandler --> optimization
```

Sources: [README.md:19-22](), [README.md:263-269]()

### API Endpoints

| Endpoint | Purpose | Features |
|----------|---------|----------|
| `/gen` | High-quality content generation | Used for outlines, chapters, and content |
| `/gen2` | AI self-optimization and book splitting | Lower-cost model for batch operations |

Sources: [README.md:19-22]()

## Enhancement Tools

The system includes specialized tools to enhance the novel writing experience.

### Tool Integration Map

```mermaid
graph TB
    subgraph "enhancementTools"
        webInterface["Web Interface"] 
        themeSwitcher["Theme Switcher"]
        bookSplitter["Book Splitter"]
        mindMapEditor["Mind Map Editor"]
        knowledgeBase["Knowledge Base"]
        promptEditor["Prompt Editor"]
        modeShortcut["Mode & Shortcuts"]
        bookInfoGenerator["Book Info Generator"]
    end
    
    webInterface --> themeSwitcher
    webInterface --> bookSplitter
    webInterface --> mindMapEditor
    webInterface --> knowledgeBase
    webInterface --> promptEditor
    webInterface --> modeShortcut
    webInterface --> bookInfoGenerator
    
    themeSwitcher --> themeOptions["Theme Options"]
    themeOptions --> lightTheme["light()"]
    themeOptions --> darkTheme["dark()"]
    themeOptions --> customColors["customColors()"]
    
    bookSplitter --> splitFunctions["Splitting Functions"]
    splitFunctions --> chapterDivision["divideChapters()"]
    splitFunctions --> contentAnalysis["analyzeContent()"]
    
    mindMapEditor --> mapOperations["Map Operations"]
    mapOperations --> dragDropInterface["dragNode()"]
    mapOperations --> outlineConversion["convertToOutline()"]
    
    knowledgeBase --> kbFunctions["Knowledge Functions"]
    kbFunctions --> dataStorage["storeData()"]
    kbFunctions --> quickRetrieval["retrieveData()"]
```

Sources: [README.md:8-16](), [README.md:116-133]()

### Tool Capabilities

| Tool | Technical Implementation | Key Features |
|------|--------------------------|--------------|
| Theme Switcher | CSS variable manipulation | Light/dark themes, custom colors |
| Book Splitter | Text analysis algorithms | Smart chapter division, content analysis |
| Mind Map Editor | Draggable interface | Visual planning, outline conversion |
| Knowledge Base | JSON-based storage | Information persistence, context retention |
| Prompt Editor | Preview system | Pre-submission prompt modification |
| Mode & Shortcuts | Keyboard event handling | UI mode switching, Shift+L quick access |
| Book Info Generator | AI integration | Title and summary generation |

Sources: [README.md:222-242](), [README.md:116-133]()

## Data Management

The system provides robust data management for preserving and transferring work.

### Storage Architecture

```mermaid
graph TD
    subgraph "dataManagementSystem"
        localStorage["Browser localStorage"]
        importExportSystem["Import/Export System"]
        autoSaveModule["Auto-Save Module"]
    end
    
    localStorage --> storedDataTypes["Stored Data Types"]
    storedDataTypes --> novelContent["Novel Content"]
    storedDataTypes --> userSettings["User Settings"]
    storedDataTypes --> promptTemplates["Prompt Templates"]
    storedDataTypes --> knowledgeBaseData["Knowledge Base (JSON)"]
    
    importExportSystem --> exportFunction["exportConfiguration()"]
    importExportSystem --> importFunction["importConfiguration()"]
    
    autoSaveModule --> saveTriggers["Save Triggers"]
    saveTriggers --> timeBasedSave["scheduleAutoSave()"]
    saveTriggers --> eventBasedSave["contentChangeListener()"]
```

Sources: [README.md:237-242]()

## Multi-Model Support

The system is designed to integrate with multiple AI models through a flexible API architecture.

```mermaid
graph LR
    subgraph "apiIntegrationSystem"
        appPy["app.py"]
        modelAdapters["Model Adapters"]
    end
    
    appPy --> modelAdapters
    modelAdapters --> deepseekAdapter["app-deepseek.py"]
    modelAdapters --> chatgptAdapter["app-chatgpt.py"] 
    modelAdapters --> qianwenAdapter["app-qianwen.py"]
    modelAdapters --> wenxinAdapter["app-wenxin.py"]
    modelAdapters --> doubanAdapter["app-douban.py"]
    
    subgraph "endpointImplementation"
        genEndpoint["/gen Endpoint"]
        gen2Endpoint["/gen2 Endpoint"]
    end
    
    modelAdapters --> genEndpoint
    modelAdapters --> gen2Endpoint
```

Sources: [README.md:287-304]()

## Writing Assistant Workflow

The complete novel writing workflow enabled by these features:

```mermaid
flowchart TD
    start["Start: Configure Base Settings"] --> bookInfo["Generate Book Title/Summary"]
    bookInfo --> outline["Generate Novel Outline"]
    outline --> chapters["Expand to Chapter Outlines"]
    chapters --> content["Generate Chapter Content"]
    content --> optimize["Optimize with Right-Click Menu"]
    optimize --> review["Review and Edit"]
    review --> export["Export Final Novel"]
    
    subgraph "Enhancement Tools Usage"
        direction TB
        mindMap["Create Mind Map"] --> convertOutline["Convert to Outline"]
        knowledgeUse["Manage Knowledge Base"] --> contextEnrich["Enrich Context"]
        themeSwitch["Customize Theme"] --> visualComfort["Improve Visual Comfort"]
    end
    
    start --> mindMap
    outline --> knowledgeUse
    start --> themeSwitch
```

Sources: [README.md:242-269]()

## Integration with AI Models

The system is designed to work with multiple AI models through a flexible backend.

| Model | Integration File | Features |
|-------|------------------|----------|
| DeepSeek | `app-deepseek.py` | Primary high-quality generation |
| ChatGPT | `app-chatgpt.py` | Alternative model support |
| 阿里千问 (Qianwen) | `app-qianwen.py` | Alternative model support |
| 文心一言 (Wenxin) | `app-wenxin.py` | Alternative model support |
| 豆包 (Douban) | `app-douban.py` | Alternative model support |

Sources: [README.md:287-304](), [README.md:104-114]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This document provides instructions for setting up and starting to use the AI Novel Writing Assistant. You will learn how to install the system, configure it properly, and begin creating your first AI-assisted novel. For information about the system's key features, please see [Key Features](#1.2).

## System Requirements

Before installing the AI Novel Writing Assistant, ensure your system meets the following requirements:

- Python 3.6 or higher
- Web browser (Chrome, Firefox, Safari, or Edge)
- Internet connection (for AI API access)
- Git (for repository cloning)

## Installation Process

```mermaid
flowchart TD
    clone["Git Clone Repository"] --> install["Install Dependencies"]
    install --> configure["Configure AI Model"]
    configure --> launch["Launch Application"]
    launch --> access["Access Web Interface"]
    
    clone --> |"git clone https://github.com/wfcz10086/AI-automatically-generates-novels.git"| install
    install --> |"pip install -r requirements.txt"| configure
    configure --> |"Setup app.py with API key"| launch
    launch --> |"python app.py"| access
    access --> |"http://localhost:20000"| browser["Web Browser"]
```

### 1. Clone the Repository

Open your terminal or command prompt and run:

```bash
git clone https://github.com/wfcz10086/AI-automatically-generates-novels.git
cd AI-automatically-generates-novels
```

Sources: [README.md:272-274]()

### 2. Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Sources: [README.md:275]()

### 3. Configure the AI Model

The system supports multiple AI models. You have two configuration options:

a. Use an existing model configuration file:
```bash
# Copy or rename the model-specific file to app.py
# Example for DeepSeek model:
cp app-deepseek.py app.py  
```

b. Modify app.py directly to configure your preferred AI model API credentials.

Sources: [README.md:295-299]()

### 4. Launch the Application

Start the Flask server:

```bash
python app.py
```

Sources: [README.md:276]()

### 5. Access the Web Interface

Open your web browser and navigate to:
```
http://localhost:20000
```

You should now see the AI Novel Writing Assistant interface in your browser.

Sources: [README.md:279]()

## Initial Setup and Configuration

Before you can start generating novel content, you need to configure the basic settings and customize prompt templates.

```mermaid
graph TD
    subgraph "Setup Process"
        BasicSettings["1. Basic Settings"] --> PromptConfig["2. Prompt Configuration"]
        PromptConfig --> MenuConfig["3. Right-Click Menu Configuration"]
    end
    
    subgraph "Basic Settings Components"
        background["background"] -->|"Novel world & setting"| BasicSettings
        characters["characters"] -->|"Character profiles"| BasicSettings
        relationships["relationships"] -->|"Character dynamics"| BasicSettings
        plot["plot/knowledge base"] -->|"Story information"| BasicSettings
        style["style"] -->|"Writing approach"| BasicSettings
    end
    
    subgraph "Prompt Configuration"
        outlinePrompt["outline-prompt"] -->|"Story structure generation"| PromptConfig
        chapterPrompt["chapter-prompt"] -->|"Chapter planning"| PromptConfig
        contentPrompt["content-prompt"] -->|"Detailed writing"| PromptConfig
    end
    
    subgraph "Menu Configuration"
        outlineMenu["outline-menu-config"] -->|"Story optimization"| MenuConfig
        chapterMenu["chapter-menu-config"] -->|"Chapter enhancement"| MenuConfig
        contentMenu["content-menu-config"] -->|"Text refinement"| MenuConfig
    end
```

### 1. Basic Settings

In the "Basic Settings" section, fill in the following information:

| Setting | Description | Purpose |
|---------|-------------|---------|
| Novel Background | World, time period, setting | Provides context for AI generation |
| Character Settings | Main characters and their traits | Shapes character development |
| Character Relationships | How characters interact | Informs dialog and conflict |
| Knowledge Base | Additional world-building details | Ensures consistent world rules |
| Writing Style | Preferred narrative approach | Guides the tone and style |

Example:
```
Novel Background: A cyberpunk world where technology and magic have merged, creating a society divided between tech corporations and underground magical resistance.
```

Sources: [templates/index.html:25-38]()

### 2. Prompt Configuration

The system uses three types of prompts to guide the AI in generating different parts of your novel:

1. **Outline Prompts**: Define the overall story structure
2. **Chapter Prompts**: Expand the outline into detailed chapter plans
3. **Content Prompts**: Generate the actual written content

Each prompt contains variable placeholders like `${background}` that automatically pull in your basic settings.

Sources: [templates/index.html:43-195]()

### 3. Right-Click Menu Configuration

The system features context-specific optimization menus that can be accessed by right-clicking on text:

- **Outline Optimization Menu**: Options for story structure improvement
- **Chapter Optimization Menu**: Options for chapter plan enhancement
- **Content Optimization Menu**: Options for text refinement

These menus are configured in JSON format and can be customized to your needs.

Sources: [templates/index.html:198-312]()

## Creating Your First Novel

Once you've configured the basic settings, you can start creating your novel following this workflow:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Backend as "Flask Backend"
    participant AI as "AI Model API"
    
    User->>UI: Configure basic settings
    User->>UI: Click "Generate Outline"
    UI->>Backend: POST /gen with outline prompt
    Backend->>AI: Forward prompt
    AI-->>Backend: Stream generated outline
    Backend-->>UI: Stream to browser
    UI-->>User: Display outline
    
    User->>UI: Click "Generate Chapters from Outline"
    UI->>Backend: POST /gen with chapter prompt
    Backend->>AI: Forward prompt
    AI-->>Backend: Stream chapter content
    Backend-->>UI: Stream to browser
    UI-->>User: Display in temporary area
    
    User->>UI: Click "Split into Chapters"
    UI->>UI: Create individual chapter sections
    
    User->>UI: Select chapter and click "Generate Content"
    UI->>Backend: POST /gen with content prompt
    Backend->>AI: Forward prompt
    AI-->>Backend: Stream chapter text
    Backend-->>UI: Stream to browser
    UI-->>User: Display chapter content
    
    User->>UI: Right-click on text for optimization
    UI->>Backend: POST /gen with optimization prompt
    Backend->>AI: Forward prompt
    AI-->>Backend: Stream optimized text
    Backend-->>UI: Show preview
    User->>UI: Apply changes
```

### 1. Generate an Outline

1. Fill in your basic settings (background, characters, etc.)
2. Click the "Generate Outline" button
3. Wait for the AI to create your novel outline
4. Review and edit the outline as needed

Sources: [templates/index.html:322-324](), [templates/index.html:500-521]()

### 2. Generate Chapters

1. Click "Generate Chapters from Outline"
2. The system will create chapter plans in the temporary area
3. Click "Split into Chapters" to organize them into individual sections
4. Review and edit chapter plans as needed

Sources: [templates/index.html:334-347](), [templates/index.html:524-559](), [templates/index.html:563-602]()

### 3. Generate Content

1. For each chapter, click the "Generate Content" button
2. Wait for the AI to write the chapter content
3. Review and edit the content as needed
4. Use right-click menu options to optimize specific passages

Sources: [templates/index.html:673-678](), [templates/index.html:605-629]()

### 4. Use Right-Click Enhancement

1. Select text in any section (outline, chapter, or content)
2. Right-click to show the context menu with optimization options
3. Choose an enhancement option (e.g., "Add Details", "Optimize Style")
4. Review the AI's suggestions in the preview modal
5. Click "Apply" to accept changes

Sources: [templates/index.html:790-830](), [templates/index.html:852-891]()

## Data Storage

The AI Novel Writing Assistant automatically saves your work in the browser's local storage. This means:

- Your novel is preserved between browser sessions
- No account creation is required
- Your data stays on your local device

**Note**: To prevent data loss, avoid clearing your browser cache and consider making regular backups by copying your content to external files.

Sources: [templates/index.html:372-422]()

## Next Steps

After successfully setting up and creating your first novel, explore these other features:

- [Theme Customization](#2.1) - Change the application's appearance
- [Mode Shortcuts](#2.2) - Learn keyboard shortcuts for faster operation
- [Prompt Management](#4) - Advanced prompt techniques
- [Enhancement Tools](#7) - Additional tools like Mind Map Editor, Book Splitter, and more

Sources: [README.md:114-143]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/cs.css
- static/fix.js
- templates/index.html

</details>



This page documents the main web interface components and layout of the AI Novel Writing Assistant. The interface provides an integrated environment for authors to generate, edit, and optimize novel content using AI assistance.

For information about theme customization, see [Theme Customization](#2.1). For information about keyboard shortcuts, see [Mode Shortcuts](#2.2).

## Overview

The web interface of the AI Novel Writing Assistant follows a two-panel design optimized for a novel writing workflow. The interface provides authors with control over the AI generation process while maintaining an organized structure for content management.

```mermaid
graph TB
    User([User]) --- UI["Web Interface"]
    
    subgraph "Main Interface Panels"
        UI --> Settings["Settings Panel"]
        UI --> Content["Content Panel"]
    end
    
    subgraph "Settings Panel Components"
        Settings --> BasicSettings["Basic Settings"]
        Settings --> PromptConfig["Prompt Configuration"]
        Settings --> MenuConfig["Right-Click Menu Configuration"]
    end
    
    subgraph "Content Panel Components"
        Content --> OutlineSection["Outline Section"]
        Content --> ChapterGen["Chapter Generation Area"]
        Content --> ChaptersContainer["Chapters Container"]
    end
    
    subgraph "Enhancement Tools"
        UI --> ContextMenus["Context Menu System"]
        UI --> ThemeSwitcher["Theme Switcher"]
        UI --> BookSplitter["Book Splitter"]
        UI --> ModeShortcut["Mode Shortcuts"]
        UI --> KnowledgeBase["Knowledge Base"]
        UI --> PromptEditor["Prompt Editor"]
        UI --> MindMap["Mind Map Editor"]
        UI --> BookInfo["Book Info Generator"]
    end
```

Sources: [templates/index.html:21-359]()

## Interface Layout

The interface is divided into two primary panels:

1. **Settings Panel (Left)**: Contains all configuration options that control how the AI generates content
2. **Content Panel (Right)**: Where content is displayed, edited, and managed in a hierarchical structure

### Settings Panel

The Settings Panel includes three collapsible sections:

| Section | Purpose | HTML Element IDs |
|---------|---------|------------------|
| Basic Settings | Provides context to the AI about the novel | `background`, `characters`, `relationships`, `plot`, `style` |
| Prompt Configuration | Contains template prompts for content generation | `outline-prompt`, `chapter-prompt`, `content-prompt` |
| Right-Click Menu Configuration | Defines context menus for optimizing content | `outline-menu-config`, `chapter-menu-config`, `content-menu-config` |

```mermaid
graph TB
    Settings["Settings Panel"] --> BasicSettings["Basic Settings"]
    Settings --> PromptConfig["Prompt Configuration"] 
    Settings --> MenuConfig["Right-Click Menu Configuration"]
    
    BasicSettings --> Background["Novel Background<br/>(id: background)"]
    BasicSettings --> Characters["Character Settings<br/>(id: characters)"]
    BasicSettings --> Relationships["Character Relationships<br/>(id: relationships)"]
    BasicSettings --> KnowledgeBase["Knowledge Base<br/>(id: plot)"]
    BasicSettings --> Style["Writing Style<br/>(id: style)"]
    
    PromptConfig --> OutlinePrompt["Outline Prompt<br/>(id: outline-prompt)"]
    PromptConfig --> ChapterPrompt["Chapter Prompt<br/>(id: chapter-prompt)"]
    PromptConfig --> ContentPrompt["Content Prompt<br/>(id: content-prompt)"]
    
    MenuConfig --> OutlineMenu["Outline Menu Config<br/>(id: outline-menu-config)"]
    MenuConfig --> ChapterMenu["Chapter Menu Config<br/>(id: chapter-menu-config)"]
    MenuConfig --> ContentMenu["Content Menu Config<br/>(id: content-menu-config)"]
```

Sources: [templates/index.html:22-313]()

### Content Panel

The Content Panel follows a hierarchical structure that mirrors the novel creation process:

| Section | Purpose | HTML Element IDs |
|---------|---------|------------------|
| Outline Section | Contains the novel's overall structure | `outline` |
| Chapter Generation Area | Temporary area for processing AI-generated chapter outlines | `chapter-temp-container`, `chapter-temp-content` |
| Chapters Container | Holds individual chapter sections with outlines and content | `chapters-container`, `chapters` |

Sources: [templates/index.html:317-358]()

## Key Components

### Basic Settings

The Basic Settings section contains five textarea fields that provide context to the AI:

```mermaid
graph LR
    BasicSettings["Basic Settings Section"] --> Background["Novel Background"]
    BasicSettings --> Characters["Character Settings"]
    BasicSettings --> Relationships["Character Relationships"]
    BasicSettings --> KnowledgeBase["Knowledge Base"]
    BasicSettings --> Style["Writing Style"]
```

Each field stores information that will be substituted into prompts using variables like `${background}` or `${characters}`.

Sources: [templates/index.html:24-39]()

### Prompt Configuration

The Prompt Configuration section contains templates that guide the AI in generating different types of content:

| Prompt Type | Purpose | Variable Substitution |
|-------------|---------|------------------------|
| Outline Prompt | Generates the novel's overall structure | `${background}`, `${characters}`, `${relationships}`, `${plot}`, `${style}` |
| Chapter Prompt | Creates detailed chapter outlines | All basic settings + `${outline}` |
| Content Prompt | Generates narrative text for chapters | All basic settings + `${outline}` + `${chapter_outline}` |

Sources: [templates/index.html:42-195]()

### Right-Click Menu Configuration

This section contains JSON configurations that define context-sensitive menus for different content types:

```mermaid
graph TB
    RightClick["Right-Click Menu System"] --> OutlineMenu["Outline Menu"]
    RightClick --> ChapterMenu["Chapter Menu"]
    RightClick --> ContentMenu["Content Menu"]
    
    OutlineMenu --> OutlineMenuItems["Menu Items:<br/>- AI Scoring<br/>- Deepen Conflict<br/>- Add Foreshadowing<br/>- Improve Character Motivation<br/>- Strengthen Emotional Arc<br/>- Optimize Pacing<br/>- Add Details<br/>- Enhance Climax"]
    
    ChapterMenu --> ChapterMenuItems["Menu Items:<br/>- AI Scoring<br/>- Deepen Plot<br/>- Strengthen Conflict<br/>- Optimize Structure<br/>- Add Details<br/>- Improve Dialogue<br/>- Add Foreshadowing<br/>- Strengthen Emotions"]
    
    ContentMenu --> ContentMenuItems["Menu Items:<br/>- AI Scoring<br/>- Improve Prose<br/>- Expand Dialogue<br/>- Strengthen Emotions<br/>- Add Details<br/>- Rewrite Perspective<br/>- Remove Exposition<br/>- Enhance Literary Quality"]
```

Each menu item is defined with a name and a prompt template that's used when the user selects that option.

Sources: [templates/index.html:198-312]()

### Outline Section

The Outline Section displays the AI-generated novel outline and provides buttons for key actions:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| Generate Outline | Creates a new outline | `generateOutline()` |
| Rewrite Outline | Regenerates the outline | `regenerateOutline()` |
| Generate Chapters from Outline | Creates chapter outlines | `generateChaptersFromOutline()` |
| Reset All Content | Clears all content | `resetAll()` |

Sources: [templates/index.html:319-328](), [templates/index.html:500-521](), [templates/index.html:523-560]()

### Chapter Generation Area

This area is initially hidden and shows temporary chapter generation output:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| Split into Chapters | Divides content into chapters | `splitIntoChapters()` |
| Clear Content | Removes all content | `clearTempContent()` |
| Hide Area | Collapses this section | `hideTempContainer()` |

Sources: [templates/index.html:331-347](), [templates/index.html:562-602]()

### Chapters Container

This section displays individual chapters with controls for each:

| Button | Function | JavaScript Function |
|--------|----------|---------------------|
| New Chapter | Adds an empty chapter | `addChapter()` |
| Reset All Chapters | Removes all chapters | `resetChapters()` |
| Generate Content | Creates content for a chapter | `generateContent()` |
| Rewrite Content | Regenerates chapter content | `regenerateContent()` |
| Reset Content | Clears a chapter's content | `resetChapterContent()` |
| Delete Chapter | Removes a specific chapter | `deleteChapter()` |

Sources: [templates/index.html:349-357](), [templates/index.html:654-688](), [templates/index.html:605-630]()

## Context Menu System

The right-click menu system provides context-sensitive AI optimization options:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface Elements"
    participant CM as "Context Menu (context-menu)"
    participant PM as "Preview Modal (preview-modal)"
    participant Backend as "Flask Backend"
    
    User->>UI: Right-click on selected text
    UI->>CM: Call showContextMenu(event, config, target)
    CM->>UI: Display menu options
    User->>CM: Select optimization option
    CM->>PM: Call handleContextMenuAction(item)
    PM->>UI: Display "generating content" message
    PM->>Backend: Send optimization prompt
    Backend->>PM: Stream response
    PM->>UI: Update preview content
    User->>PM: Click "Apply" or "Cancel"
    alt User clicks "Apply"
        PM->>UI: Replace selected text with optimized version
        UI->>UI: Call saveState()
    else User clicks "Cancel"
        PM->>UI: Close preview modal
    end
```

The right-click menu system is implemented through several key JavaScript functions:

| Function | Purpose |
|----------|---------|
| `showContextMenu()` | Displays the context menu at the cursor position |
| `handleContextMenuAction()` | Processes the selected optimization option |
| `applyChanges()` | Replaces the selected text with the optimized version |
| `closePreview()` | Closes the preview modal without applying changes |

Sources: [templates/index.html:788-891](), [templates/index.html:1038-1074]()

## User Workflow

The typical workflow for creating a novel with this interface follows these steps:

```mermaid
graph TD
    A["1. Enter basic settings<br/>(background, characters, etc.)"] --> B["2. Customize prompts if needed"]
    B --> C["3. Generate novel outline"]
    C --> D["4. Review and edit outline"]
    D --> E["5. Generate chapter outlines"]
    E --> F["6. Split into individual chapters"]
    F --> G["7. Generate content for each chapter"]
    G --> H["8. Use right-click menu to optimize content"]
    H --> I["9. Edit and finalize novel"]
```

This workflow is supported by the hierarchical structure of the interface, which guides users through the novel creation process from outline to finished content.

Sources: [templates/index.html:500-911]()

## Enhancement Tools

The interface includes several enhancement tools that extend its functionality:

| Tool | JavaScript File | Purpose |
|------|-----------------|---------|
| Theme Switcher | `theme-switcher.js` | Customizes the appearance of the interface |
| Book Splitter | `book-splitter.js` | Divides large blocks of text into chapters |
| Mode Shortcuts | `mode-shortcut.js` | Provides keyboard shortcuts for common actions |
| Prompt Editor | `prompt-editor.js` | Allows advanced editing of AI prompts |
| Knowledge Base | `knowledge-base.js` | Manages reference information for the novel |
| Mind Map Editor | `mind.js` | Visually organizes novel elements |
| Book Info Generator | `bookinfo.js` | Creates book titles and summaries |

These tools are loaded as JavaScript modules that integrate with the main interface.

Sources: [templates/index.html:1076-1085]()

## Local Storage and State Management

The interface automatically saves all content and settings to the browser's localStorage:

| Function | Purpose |
|----------|---------|
| `saveState()` | Stores current UI state in localStorage |
| `loadState()` | Retrieves and applies saved state from localStorage |
| `debouncedSave()` | Optimized version that prevents excessive saving |

This allows users to:
- Continue working across sessions
- Recover from accidental closures
- Synchronize content across multiple tabs

Sources: [templates/index.html:373-423](), [templates/index.html:426-498](), [templates/index.html:987-997]()

## Responsive Design

The interface includes responsive design features to adapt to different screen sizes:

- Flexible two-panel layout
- Collapsible sections for settings
- Responsive buttons and controls
- Mobile-friendly adjustments for smaller screens

CSS media queries handle layout changes for different viewport sizes.

Sources: [static/cs.css:32-36](), [static/cs.css:178-192](), [static/cs.css:561-571]()

## UI Enhancement Features

The interface includes several enhancements for usability:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Collapsible Textareas | `fix.js` | Reduces visual clutter by allowing textareas to be collapsed |
| Auto-resize Textareas | JavaScript event handlers | Automatically adjusts textarea height to content |
| Save Indicators | `showSavedIndicator()` | Provides visual feedback when content is saved |
| Error Handling | `handleError()` | Displays user-friendly error messages |

Sources: [static/fix.js:3-136](), [templates/index.html:971-974](), [templates/index.html:976-985](), [templates/index.html:964-968]()

## Summary

The User Interface of the AI Novel Writing Assistant provides a comprehensive environment for novel creation with AI assistance. Its two-panel design, hierarchical content structure, and context-sensitive optimization tools guide users through the novel writing process from initial concept to finished content.

The interface balances powerful AI generation capabilities with user control, allowing authors to leverage AI assistance while maintaining creative direction over their work.

---

# Page: Theme Customization

# Theme Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/theme-switcher.js

</details>



## Purpose and Scope

The Theme Customization feature allows users to personalize the appearance and layout of the AI Novel Writing Assistant interface. This system provides multiple visual themes, layout options, and editing modes to enhance the user experience while writing novels.

This page documents the theme switcher implementation, available themes, layout options, and additional UI configurations. For information about keyboard shortcuts, see [Mode Shortcuts](#2.2).

Sources: [static/theme-switcher.js:1-15]()

## Theme Switcher Interface

The theme switcher is implemented as a draggable floating button with an expandable menu that provides access to various customization options.

```mermaid
graph TD
    subgraph "Theme Switcher Components"
        TS["ThemeSwitcher Interface"] --> TB["ThemeBall"]
        TS --> TM["ThemeMenu"]
        
        TM --> MS1["MenuSection: Themes"]
        TM --> MS2["MenuSection: Layouts"]
        TM --> MS3["MenuSection: Edit Modes"]
        TM --> MS4["MenuSection: Other Settings"]
        
        MS1 --> BTN1["Theme Buttons"]
        MS2 --> BTN2["Layout Buttons"]
        MS3 --> BTN3["Edit Mode Buttons"]
        MS4 --> BTN4["Settings Buttons"]
    end
    
    BTN1 --> |"Elegant, Dark, Flat,\nNature, Sunset"| TH["Themes"]
    BTN2 --> |"Grid, Flex, Masonry,\nCentered"| LA["Layouts"]
    BTN3 --> |"Focus Mode,\nAuto Center"| EM["Edit Modes"]
    BTN4 --> |"Reset Data,\nToggle Animations"| OS["Other Settings"]
```

Sources: [static/theme-switcher.js:181-225](), [static/theme-switcher.js:500-521]()

### User Interface Elements

The theme switcher consists of:

1. **Theme Ball**: A draggable circular button that opens the theme menu when clicked
2. **Theme Menu**: A dropdown panel containing customization options organized in sections
3. **Theme Buttons**: Buttons for selecting different visual themes
4. **Layout Buttons**: Buttons for changing the layout structure of the text areas
5. **Edit Mode Buttons**: Toggles for enabling special editing behaviors
6. **Settings Buttons**: Additional options for managing data and animations

Sources: [static/theme-switcher.js:181-225](), [static/theme-switcher.js:523-554]()

## Available Themes

The application offers five distinct visual themes that change colors, shadows, border radius, and other styling aspects.

| Theme Name | Primary Color | Background | Text Color | Style Characteristics |
|------------|--------------|------------|------------|------------------------|
| Elegant (Default) | Blue (#2196F3) | Light Blue (#E3F2FD) | Dark Gray (#333) | Rounded corners (12px), subtle shadows |
| Dark | Dark Blue-Gray (#455A64) | Dark Gray (#37474F) | Light Gray (#ECEFF1) | Moderate corners (8px), stronger shadows |
| Flat | Gray (#9E9E9E) | Light Gray (#F5F5F5) | Very Dark Gray (#212121) | Minimal corners (4px), no shadows |
| Nature | Green (#4CAF50) | Light Green (#E8F5E9) | Dark Green (#1B5E20) | Very rounded corners (16px) |
| Sunset | Orange (#FF9800) | Light Orange (#FFF3E0) | Dark Orange (#E65100) | Extremely rounded corners (20px) |

Sources: [static/theme-switcher.js:21-123]()

### Theme Implementation Details

Themes are implemented using CSS variables and dynamic styling. Each theme defines:

1. **CSS Variables**: Color schemes, shadows, and transitions
2. **Style Properties**: Border radius, transform scale, and padding values

When a theme is applied, the system:
1. Sets CSS variables on the document root element
2. Updates styles for all text areas
3. Saves the selection to localStorage for persistence
4. Shows a notification to confirm the change

Sources: [static/theme-switcher.js:745-768]()

```mermaid
sequenceDiagram
    participant User
    participant TB as "ThemeBall Component"
    participant ESS as "EnhancedStyleSwitcher"
    participant DOM as "Document Root"
    participant TA as "Text Areas"
    participant LS as "LocalStorage"
    
    User->>TB: Clicks theme button
    TB->>ESS: Triggers applyTheme(themeName)
    ESS->>DOM: Sets CSS variables
    ESS->>TA: Updates text area styles
    ESS->>LS: Saves theme setting
    ESS->>User: Shows notification
```

Sources: [static/theme-switcher.js:745-768](), [static/theme-switcher.js:800-810]()

## Layout Options

The theme switcher also allows customizing the layout structure of text areas. Four layout options are available:

| Layout Name | Container Style | Text Area Style | Best Use Case |
|-------------|----------------|----------------|--------------|
| Grid (Default) | Auto-fit grid columns | Variable height | Multiple areas of varying length |
| Flex | Flex with wrap | Fixed height | Evenly spaced content |
| Masonry | Column layout | Prevents column breaks | Content of varying heights |
| Centered | Centered column | 80% width, auto height | Focused single-column reading |

Sources: [static/theme-switcher.js:126-179](), [static/theme-switcher.js:770-789]()

### Layout Application Process

When a layout is selected:

1. The system retrieves the layout configuration
2. Applies container styles to all container elements
3. Applies text area styles to all text areas
4. Saves the selection to localStorage
5. Shows a confirmation notification

Sources: [static/theme-switcher.js:770-789]()

## Special Editing Modes

The theme switcher includes two special editing modes to enhance the writing experience:

### Focus Mode

Focus Mode helps users concentrate on one text area at a time by:
- Reducing the opacity of non-focused text areas
- Displaying the focused text area in a fixed, centered position
- Adding an overlay behind the focused text area

Sources: [static/theme-switcher.js:363-401](), [static/theme-switcher.js:684-691]()

### Auto Center Mode

Auto Center Mode improves the editing experience by:
- Automatically centering the text area being edited
- Adjusting the text area width for optimal readability
- Setting consistent margins for better reading comfort

Sources: [static/theme-switcher.js:404-429](), [static/theme-switcher.js:693-700]()

## System Architecture

The Theme Customization system is built around the `EnhancedStyleSwitcher` class, which manages all aspects of theme and layout customization.

```mermaid
classDiagram
    class EnhancedStyleSwitcher {
        -themes
        -layouts
        -currentTheme
        -currentLayout
        -textAreas
        -menuOpen
        -activeTextArea
        +constructor()
        +init()
        +initializeThemes()
        +initializeLayouts()
        +createSwitcher()
        +addSwitcherStyles()
        +initializeButtons()
        +initializeDragging()
        +applyTheme()
        +applyLayout()
        +toggleFocusMode()
        +toggleAutoCenter()
        +saveSettings()
        +loadSavedSettings()
    }
    
    EnhancedStyleSwitcher --> DocumentDOM : "Manipulates"
    EnhancedStyleSwitcher --> LocalStorage : "Persists settings"
    EnhancedStyleSwitcher --> TextAreas : "Styles"
    EnhancedStyleSwitcher --> ThemeBall : "Creates"
    EnhancedStyleSwitcher --> Notifications : "Displays"
    
    class DocumentDOM {
        CSS Variables
        Style Elements
    }
    
    class LocalStorage {
        theme-switcher-settings
        textarea-content-*
    }
    
    class TextAreas {
        Style properties
        Event listeners
    }
    
    class ThemeBall {
        Theme Menu
        Drag behavior
    }
    
    class Notifications {
        Temporary messages
        Animation
    }
```

Sources: [static/theme-switcher.js:2-12](), [static/theme-switcher.js:14-20]()

## Persistence and State Management

The Theme Customization system maintains its state using browser localStorage:

### Saved Settings

The following settings are saved to localStorage under the key `theme-switcher-settings`:

- Current theme
- Current layout
- Theme switcher position
- Focus mode status
- Auto Center mode status
- Animation toggle status

Sources: [static/theme-switcher.js:800-810](), [static/theme-switcher.js:812-838]()

### Loading Settings

On initialization, the system:

1. Checks for saved settings in localStorage
2. Applies the saved theme and layout
3. Restores the theme switcher position
4. Enables saved modes (Focus Mode, Auto Center)
5. Configures animation settings
6. Updates UI button states to reflect current settings

Sources: [static/theme-switcher.js:812-838]()

## Interactive Features

### Draggable Interface

The theme ball can be dragged anywhere on the screen:

- Supports both mouse and touch interactions
- Maintains position within viewport boundaries
- Saves position to localStorage for persistence

Sources: [static/theme-switcher.js:555-618]()

### Notifications System

The theme switcher provides feedback through a notification system:

- Shows temporary notifications for actions
- Provides visual confirmation of changes
- Displays with animation effects
- Auto-dismisses after a short delay

Sources: [static/theme-switcher.js:898-967]()

## Integration with Text Areas

The theme system directly interacts with text areas in the application:

1. **Style Application**: Applies theme-specific styles to all text areas
2. **Auto-Resizing**: Adjusts text area height based on content
3. **Focus Handling**: Manages special styling for focused elements
4. **Content Persistence**: Saves and restores text area content

Sources: [static/theme-switcher.js:620-631](), [static/theme-switcher.js:632-657]()

## Initialization Process

The Theme Customization system initializes automatically when the DOM content is loaded:

```mermaid
flowchart TD
    DOMLoad["DOMContentLoaded Event"] --> CreateSwitcher["Create EnhancedStyleSwitcher instance"]
    CreateSwitcher --> Init["Init() method"]
    Init --> A["Create UI components"]
    Init --> B["Initialize text areas"]
    Init --> C["Set up resize observer"]
    Init --> D["Load saved settings"]
    A --> A1["Create theme ball"]
    A --> A2["Create theme menu"]
    A --> A3["Add event listeners"]
    B --> B1["Find all text areas"]
    B --> B2["Apply styles"]
    B --> B3["Set up events"]
    D --> D1["Apply saved theme"]
    D --> D2["Apply saved layout"]
    D --> D3["Restore UI state"]
```

Sources: [static/theme-switcher.js:14-20](), [static/theme-switcher.js:970-973]()

## Summary

The Theme Customization system provides a comprehensive set of tools for personalizing the AI Novel Writing Assistant interface. Through a well-designed, draggable UI component, users can switch between different visual themes, layout structures, and editing modes to create their ideal writing environment.

---

# Page: Mode Shortcuts

# Mode Shortcuts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/mode-shortcut.js

</details>



The Mode Shortcuts feature provides users with a flexible way to switch between different UI modes and manage text shortcuts within the AI Novel Writing Assistant. This functionality enables writers to customize their writing environment and quickly insert frequently used text snippets, enhancing productivity during the novel creation process.

## Purpose and Scope

This document covers:
- The floating UI interface for accessing mode and shortcut options
- Switching between Professional and Simple UI modes
- Managing text shortcuts for quick insertion into your novel
- Importing and exporting user settings

For information about other enhancement tools, see [Enhancement Tools](#7).

## Core Components

### Mode Shortcuts System Architecture

```mermaid
graph TD
    subgraph "Mode Shortcuts System"
        FloatingUI["Floating UI"]
        ModeToggle["Mode Toggle"]
        ShortcutManagement["Shortcut Management"]
        ImportExport["Import/Export Settings"]
    end
    
    FloatingUI --> ModeToggle
    FloatingUI --> ShortcutManagement
    FloatingUI --> ImportExport
    
    ModeToggle --> UIState["UI State Storage"]
    ShortcutManagement --> ShortcutStorage["Shortcut Storage"]
    ImportExport --> UIState
    ImportExport --> ShortcutStorage
    
    UIState --> LocalStorage[("localStorage")]
    ShortcutStorage --> LocalStorage
```

Sources: [static/mode-shortcut.js:422-449](), [static/mode-shortcut.js:520-566]()

### UI Components

```mermaid
graph TD
    subgraph "UI Elements"
        FloatingButton["Floating Button"]
        FloatingMenu["Floating Menu"]
        ShortcutsModal["Shortcuts Modal"]
        ImportExportModal["Import/Export Modal"]
        ShortcutsDropdown["Shortcuts Dropdown"]
    end
    
    FloatingButton --> FloatingMenu
    FloatingMenu --> |"Toggle"| ModeSwitch["Mode Switch"]
    FloatingMenu --> |"Open"| ShortcutsModal
    FloatingMenu --> |"Open"| ImportExportModal
    
    ShortcutsModal --> |"Manage"| ShortcutsList["Shortcuts List"]
    ShortcutsModal --> |"Add"| AddShortcut["Add Shortcut Input"]
    
    ShiftL["Shift+L Hotkey"] --> |"Trigger"| ShortcutsDropdown
    ShortcutsDropdown --> |"Insert at Cursor"| TextArea["Editor Text Area"]
```

Sources: [static/mode-shortcut.js:44-256](), [static/mode-shortcut.js:258-321]()

## Floating Interface

The Mode Shortcuts feature provides a non-intrusive floating button in the bottom-left corner of the screen that gives access to all mode and shortcut functionality.

### Floating Button and Menu

The interface consists of:
- A circular floating button (☰) that remains visible at all times
- A floating menu that appears when the button is clicked

The floating button is styled as a green circular button with a hamburger icon (☰), positioned at the bottom left of the screen. When clicked, it toggles the visibility of the floating menu.

Sources: [static/mode-shortcut.js:44-81](), [static/mode-shortcut.js:326-329]()

## Mode Switching

The system offers two distinct UI modes designed for different writing workflows:

| Mode | Description | UI Elements |
|------|-------------|------------|
| Professional Mode | Default mode with complete access to all features | All UI elements visible |
| Simple Mode | Streamlined interface for focused writing | Non-essential elements hidden |

### Mode Toggle Implementation

Switching between modes is handled by the `updateUIMode()` function, which:
1. Updates the UI based on the selected mode
2. Shows/hides appropriate UI elements
3. Saves the mode preference to localStorage

```mermaid
flowchart TD
    start["Mode Toggle Clicked"] --> checkMode{"Is Simple Mode?"}
    
    checkMode -->|"Yes"| enableSimple["Enable Simple Mode"]
    checkMode -->|"No"| enablePro["Enable Professional Mode"]
    
    enableSimple --> hideElements["Hide Advanced UI Elements"]
    enableSimple --> showBasic["Show Only Essential Elements"]
    
    enablePro --> showAll["Show All UI Elements"]
    
    hideElements --> savePreference["Save Mode Preference"]
    showBasic --> savePreference
    showAll --> savePreference
    
    savePreference --> end["End"]
```

Sources: [static/mode-shortcut.js:422-449](), [static/mode-shortcut.js:338-341]()

### UI Differences Between Modes

In Simple Mode:
- Settings panel is hidden
- Outline section is hidden
- Only essential chapter buttons remain visible
- Focus is placed on content creation

The mode selection persists between sessions through localStorage, automatically restoring your preferred mode when you return to the application.

Sources: [static/mode-shortcut.js:423-447]()

## Shortcut Management System

The shortcut management system allows users to store and quickly insert frequently used text snippets, which is especially useful for novel writing elements like character descriptions, settings, or formulaic phrases.

### Default Shortcuts

The system comes pre-configured with a set of default shortcuts related to novel writing, particularly for fantasy/cultivation genres:

- Cultivation systems (e.g., "九转玄元功??基础功法+三品+化气归元+温和性功法")
- Cultivation realms (e.g., "练气境??1-9层+凡人踏入修行第一步+感应天地灵气")
- Item descriptions (e.g., "聚气丹??练气期+增进修为+辅助修炼+常见丹药")
- Magical artifacts (e.g., "下品法器??一阶法器+增幅灵力+常见材质+适合低阶修士")
- Secret realms (e.g., "荒古遗迹??上古修士留存+蕴含机缘+危险与机遇并存")
- Battle descriptions (e.g., "法术对决??真元对抗+法术相克+虚实变换+胜负难料")
- Cultivation sects (e.g., "太玄门??正道大宗+底蕴深厚+传承久远+门规严谨")
- Spiritual beasts (e.g., "五阶灵兽??化形在即+通灵具智+掌握神通+忠心护主")

Sources: [static/mode-shortcut.js:1-42]()

### Managing Shortcuts

The system provides a modal interface for managing shortcuts:

```mermaid
sequenceDiagram
    participant User
    participant UI as "User Interface"
    participant Storage as "localStorage"
    
    User->>UI: Click floating button
    UI-->>User: Show floating menu
    User->>UI: Click "快捷词条管理"
    UI-->>User: Show shortcuts modal
    
    User->>UI: Enter search term
    UI->>Storage: Retrieve shortcuts
    UI->>UI: Filter shortcuts by search term
    UI-->>User: Display filtered shortcuts
    
    alt Add shortcut
        User->>UI: Enter new shortcut
        User->>UI: Click "添加"
        UI->>Storage: Save new shortcut
        UI->>UI: Update shortcuts list
    else Delete shortcut
        User->>UI: Click "删除" on shortcut
        UI->>UI: Show confirmation dialog
        User->>UI: Confirm deletion
        UI->>Storage: Remove shortcut
        UI->>UI: Update shortcuts list
    end
```

Sources: [static/mode-shortcut.js:450-500](), [static/mode-shortcut.js:569-582]()

### Using Shortcuts

Shortcuts can be inserted into the text using the following process:

1. Place the cursor at the desired insertion point in a text field
2. Press Shift+L to open the shortcuts dropdown
3. Optionally search for a specific shortcut
4. Click on a shortcut to insert it at the cursor position

The shortcut dropdown is positioned near the cursor for convenient access.

Sources: [static/mode-shortcut.js:390-419](), [static/mode-shortcut.js:502-517]()

## Import/Export Settings

The system allows users to save and load their personalized settings, including shortcuts and UI mode preferences.

### Exporting Settings

When exporting settings:
1. The system collects current shortcuts and mode preferences from localStorage
2. Creates a JSON file with this data
3. Triggers a download of this file to the user's device

### Importing Settings

When importing settings:
1. User selects a previously exported JSON file
2. System validates the file contents
3. If valid, it updates localStorage with the imported settings
4. Reloads the page to apply the new settings

```mermaid
flowchart TD
    subgraph "Export Process"
        exportStart["Export Settings"] --> collectData["Collect Data from localStorage"]
        collectData --> createJSON["Create JSON File"]
        createJSON --> downloadFile["Download File"]
    end
    
    subgraph "Import Process"
        importStart["Import Settings"] --> selectFile["Select File"]
        selectFile --> readFile["Read File Contents"]
        readFile --> validateJSON{"Validate JSON"}
        validateJSON -->|"Valid"| updateStorage["Update localStorage"]
        validateJSON -->|"Invalid"| showError["Show Error"]
        updateStorage --> reloadPage["Reload Page"]
    end
```

Sources: [static/mode-shortcut.js:520-566]()

## Technical Implementation Details

### Storage Mechanism

All user settings are stored in the browser's localStorage with the following keys:
- `shortcuts`: Array of user-defined shortcut strings
- `editorMode`: String value (`'simple'` or `'professional'`)

### Key Functions

| Function | Purpose |
|----------|---------|
| `injectStyles()` | Injects CSS styles into the page |
| `initializeElements()` | Creates and appends all required UI elements |
| `initializeEvents()` | Sets up event handlers for user interactions |
| `updateUIMode()` | Updates the UI based on the selected mode |
| `updateShortcutsList()` | Updates the displayed shortcuts list based on search term |
| `addShortcut()` | Adds a new shortcut to localStorage |
| `deleteShortcut()` | Removes a shortcut from localStorage |
| `insertShortcut()` | Inserts a shortcut at the current cursor position |
| `exportSettings()` | Exports user settings to a JSON file |
| `importSettings()` | Imports user settings from a JSON file |

Sources: [static/mode-shortcut.js:258-589]()

### Initialization Process

When the page loads, the Mode Shortcuts feature is initialized through the following process:

```mermaid
flowchart TD
    documentReady["Document Ready"] --> injectStyles["Inject CSS Styles"]
    injectStyles --> initElements["Initialize UI Elements"]
    initElements --> initEvents["Initialize Event Handlers"]
    initEvents --> loadSettings["Load Saved Settings"]
    loadSettings --> restoreMode["Restore UI Mode"]
```

The system is initialized when the document is ready, ensuring that the feature is available immediately when the user accesses the application.

Sources: [static/mode-shortcut.js:584-589]()

## Usage Examples

### Typical Workflow

1. Access the floating menu by clicking the floating button (☰)
2. Switch to your preferred UI mode using the toggle switch
3. Open the shortcuts management modal and add frequently used phrases
4. While writing, press Shift+L at any point to access your shortcuts
5. Click a shortcut to insert it at the cursor position
6. Export your settings for backup or sharing with other users

The Mode Shortcuts system significantly enhances productivity by providing quick access to common phrases and allowing users to tailor the interface to their preferred workflow.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app.py

</details>



## Purpose and Scope

The Backend System serves as the critical intermediary between the web-based user interface and the DeepSeek AI API in the AI Novel Writing Assistant. This document covers the Flask-based server implementation, its API endpoints, and how it handles streaming responses from the AI service. The backend's primary responsibility is to proxy requests from the frontend to the AI service and stream generated content back to the user interface.

For information about the User Interface that connects to this backend, see [User Interface](#2). For details about the Prompt Management System that formulates requests to this backend, see [Prompt Management System](#4).

## System Architecture

The backend system is implemented as a lightweight Flask application that creates a bridge between the web frontend and the DeepSeek AI API. It receives prompts from the frontend, forwards them to the AI service, and streams the AI-generated content back to the user interface.

```mermaid
flowchart TD
    subgraph "Backend System Architecture"
        Frontend["Web Interface"]
        Backend["Flask Application (app.py)"]
        DeepSeekAPI["DeepSeek AI API"]
        
        Frontend --"1. POST /gen or /gen2\n(prompt)"-->Backend
        Backend --"2. API Request\n(formatted prompt)"-->DeepSeekAPI
        DeepSeekAPI --"3. Stream Response\n(generated content)"-->Backend
        Backend --"4. Stream Response\n(content chunks)"-->Frontend
    end
```

Sources: [app.py:1-138]()

## API Endpoints

The backend exposes three primary endpoints:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Serves the main application HTML page |
| `/gen` | POST | Primary endpoint for AI text generation |
| `/gen2` | POST | Secondary endpoint for AI text generation (identical implementation) |

### Root Endpoint

The root endpoint (`/`) simply serves the main HTML page of the application.

```mermaid
flowchart LR
    Client["Client Browser"] --"GET /"-->RootEndpoint["/route handler"]
    RootEndpoint --"render_template\n('index.html')"-->Client
```

Sources: [app.py:19-21]()

### Generation Endpoints

Both `/gen` and `/gen2` endpoints accept POST requests containing a prompt and return a streamed response of generated text. These endpoints have identical implementation but might be used for different purposes in the frontend.

```mermaid
sequenceDiagram
    participant Client as "Frontend Client"
    participant GenEndpoint as "/gen or /gen2 Endpoint"
    participant DeepSeekAPI as "DeepSeek AI API"
    
    Client->>GenEndpoint: POST {prompt: "..."}
    GenEndpoint->>DeepSeekAPI: POST request with formatted prompt
    activate DeepSeekAPI
    DeepSeekAPI-->>GenEndpoint: Stream chunks of generated text
    deactivate DeepSeekAPI
    loop For each chunk
        GenEndpoint-->>Client: Yield text chunk
    end
```

Sources: [app.py:23-135]()

## Request Processing

### Headers and Authentication

The backend uses API key authentication when communicating with the DeepSeek API:

```mermaid
flowchart TD
    CreateHeaders["create_headers() function"]-->Headers["Headers Object"]
    Headers-->|Used in|APIRequest["API Request"]
    
    CreateHeaders-->|Sets|ContentType["Content-Type: application/json"]
    CreateHeaders-->|Sets|Authorization["Authorization: Bearer {API_KEY}"]
```

Sources: [app.py:13-17]()

### Request Payload Structure

When forwarding requests to the DeepSeek API, the backend constructs a payload with the following structure:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"deepseek-chat"` | Specifies the AI model to use |
| `messages` | `[{"role": "user", "content": prompt}]` | The prompt formatted as a chat message |
| `stream` | `true` | Enables streaming response |
| `temperature` | `0.7` | Controls randomness of generation |

Sources: [app.py:31-36](), [app.py:88-93]()

## Response Streaming Implementation

A key feature of the backend is its streaming response mechanism, which allows the frontend to display generated text progressively as it's produced by the AI service.

```mermaid
flowchart TD
    subgraph "generate_stream() Function"
        MakeRequest["Make POST request\nto DeepSeek API"]
        ProcessStream["Process streaming response"]
        ErrorHandling["Handle errors and exceptions"]
        
        MakeRequest-->CheckStatus["Check response status code"]
        CheckStatus-->|"200 OK"|ProcessStream
        CheckStatus-->|"Error"|YieldError1["Yield error message"]
        
        ProcessStream-->ParseLines["Parse response line by line"]
        ParseLines-->ProcessLine["Process each line"]
        ProcessLine-->ExtractContent["Extract content from JSON"]
        ExtractContent-->YieldContent["Yield content chunk"]
        
        ProcessLine-->|"JSON Error"|HandleJSONError["Log error and continue"]
    end
    
    TryCatch["Try/Except block"]-->MakeRequest
    TryCatch-->|"Exception"|YieldError2["Yield error message"]
```

Sources: [app.py:29-77](), [app.py:86-134]()

### Stream Processing Steps

1. The backend makes a streaming request to the DeepSeek API
2. It receives the response as a stream of lines
3. For each line:
   - Decode from UTF-8
   - Remove `data: ` prefix if present
   - Skip `[DONE]` messages
   - Parse JSON data
   - Extract content from the `delta` field in `choices[0]`
   - Yield content to the client

Sources: [app.py:53-72](), [app.py:110-129]()

## Error Handling

The backend implements robust error handling at multiple levels:

1. **API Response Status Checking**: Verifies HTTP status codes from the AI API
2. **JSON Parsing Error Handling**: Catches and logs JSON decode errors
3. **Overall Exception Handling**: Wraps the entire streaming process in a try/except block

All errors are:
- Logged using Flask's logging system
- Returned to the client as part of the response stream

```mermaid
flowchart TD
    subgraph "Error Handling Flow"
        Request["API Request"]
        
        Request-->|"Non-200 Response"|StatusError["Log API error\nYield error message"]
        Request-->|"Success"|ProcessResponse["Process Response"]
        
        ProcessResponse-->|"JSON Parse Error"|JSONError["Log JSON error\nContinue processing"]
        ProcessResponse-->|"Success"|YieldContent["Yield content"]
        
        subgraph "Try/Except Wrapper"
            Request
            StatusError
            ProcessResponse
            JSONError
            YieldContent
        end
        
        TryCatch["Exception in any step"]-->GeneralError["Log error\nYield error message"]
    end
```

Sources: [app.py:45-49](), [app.py:69-71](), [app.py:73-76](), [app.py:102-106](), [app.py:126-128](), [app.py:130-133]()

## Server Configuration

The Flask server is configured to run with the following settings:

| Setting | Value | Purpose |
|---------|-------|---------|
| `debug` | `True` | Enables debug mode for development |
| `port` | `60001` | The port the server listens on |
| `host` | `"0.0.0.0"` | Accepts connections from any IP address |

Sources: [app.py:137-138]()

## Integration with Frontend

The backend system is designed to be consumed by the frontend through fetch requests to the `/gen` and `/gen2` endpoints. The frontend needs to:

1. Send POST requests with JSON bodies containing the prompt
2. Process the streamed response as it arrives
3. Display content to the user progressively

```mermaid
flowchart LR
    subgraph "Frontend"
        UserInput["User Input"]
        FetchRequest["Fetch Request"]
        StreamReader["Response Stream Reader"]
        UIUpdate["UI Update"]
    end
    
    subgraph "Backend"
        APIEndpoint["/gen or /gen2 Endpoint"]
        DeepSeekProxy["DeepSeek API Proxy"]
    end
    
    UserInput-->FetchRequest
    FetchRequest-->APIEndpoint
    APIEndpoint-->DeepSeekProxy
    DeepSeekProxy-->StreamReader
    StreamReader-->UIUpdate
```

Sources: [app.py:23-78](), [app.py:80-135]()

## Technical Considerations

### Performance

- The streaming approach allows for faster perceived performance as users see content appear progressively
- Processing each line individually minimizes memory usage
- The duplicate endpoints (`/gen` and `/gen2`) could be consolidated to simplify maintenance

### Security

- The API key is stored directly in the source code, which is not a secure practice for production environments
- No input validation is performed on the prompt content before forwarding to the AI API

### Logging

- The application uses Flask's logging system with DEBUG level enabled
- Logs include:
  - Received prompts
  - Successful stream creation
  - Content chunks (in debug mode)
  - Errors with detailed messages

Sources: [app.py:7](), [app.py:27](), [app.py:51](), [app.py:67](), [app.py:84](), [app.py:108](), [app.py:124]()

---

# Page: Prompt Management System

# Prompt Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/knowledge-base.js
- static/prompt-editor.js

</details>



The Prompt Management System is a core component of the AI Novel Writing Assistant that handles the creation, storage, and execution of prompts used to guide AI text generation. This document describes how prompts are structured, managed, and used throughout the application to generate novel content, from outlines to chapters to detailed text.

For information about the variable substitution mechanism used in prompts, see [Variable System](#4.1). For knowledge base integration, see [Knowledge Base](#4.2).

## System Overview

The Prompt Management System provides a structured approach to AI prompt engineering specifically tailored for novel writing. It organizes prompts by content type and generation context, manages variable substitution, and provides tools for prompt editing and refinement.

```mermaid
graph TD
    User["User"] --> WebUI["Web Interface"]
    WebUI --> PromptSystem["Prompt Management System"]
    PromptSystem --> FlaskBackend["Flask Backend"]
    FlaskBackend --> AIAPI["DeepSeek AI API"]
    
    subgraph "PromptManagementComponents"
        PromptTemplates["Prompt Templates Repository"]
        VariableSystem["Variable Substitution System"]
        PromptEditor["Prompt Editor Interface"]
        RightClickMenus["Context-Sensitive Menus"]
    end
    
    PromptSystem --> PromptTemplates
    PromptSystem --> VariableSystem
    PromptSystem --> PromptEditor
    PromptSystem --> RightClickMenus
    
    KnowledgeBase["Knowledge Base"] --> VariableSystem
```

Sources: [README.md:146-167]()</file>, [static/prompt-editor.js:1-60]()

## Prompt Hierarchy

The system maintains a multi-level hierarchy of prompts designed for different stages of the novel creation process:

```mermaid
graph TD
    PromptSystem["Prompt Management System"] --> OutlinePrompts["Outline Prompts"]
    PromptSystem --> ChapterPrompts["Chapter Prompts"]
    PromptSystem --> ContentPrompts["Content Prompts"]
    
    OutlinePrompts --> OutlineGeneration["generateOutline() function"]
    ChapterPrompts --> ChapterGeneration["generateChaptersFromOutline() function"]
    ContentPrompts --> ContentGeneration["generateContent() function"]
    
    subgraph "TemplateStorage"
        OutlinePromptConfig["#outline-prompt textarea"]
        ChapterPromptConfig["#chapter-prompt textarea"]
        ContentPromptConfig["#content-prompt textarea"]
    end
    
    OutlinePrompts --> OutlinePromptConfig
    ChapterPrompts --> ChapterPromptConfig
    ContentPrompts --> ContentPromptConfig
```

Sources: [README.md:148-176]()</file>, [static/prompt-editor.js:240-276]()

### Outline Prompts

Outline prompts are crafted to guide the AI in developing a comprehensive novel structure from a professional planning perspective. These prompts focus on story architecture, character development, and plot progression.

**Example Outline Prompt Structure:**
```
作为一名专业的网络小说策划，基于背景、人物、关系等信息设计...
1. 提炼核心冲突，设计多重矛盾
2. 设计3-5个重大转折点
3. 人物塑造要立体，性格鲜明
...
```

When a user clicks "Generate Outline", the `generateOutline()` function retrieves the outline prompt template, substitutes variables, and sends it to the AI.

Sources: [README.md:150-156]()</file>, [static/prompt-editor.js:240-245]()

### Chapter Prompts

Chapter prompts guide the AI in developing detailed structures for individual chapters based on the overall outline. These prompts focus on chapter-specific elements and progression.

**Example Chapter Prompt Structure:**
```
每章节包含：
- 核心看点
- 情节线索
- 感情线发展
- 伏笔设置
...
```

The `generateChaptersFromOutline()` function handles the process of retrieving chapter prompts, replacing variables (including the outline), and sending them to the AI.

Sources: [README.md:158-165]()</file>, [static/prompt-editor.js:254-258]()

### Content Prompts

Content prompts direct the AI in generating the actual narrative text for each chapter. These prompts emphasize writing techniques, sensory details, and narrative quality.

**Example Content Prompt Structure:**
```
多感官描写要求：
- 视觉：场景细节、人物表情
- 听觉：环境声音、语气语调
- 触觉：物理感受、温度变化
...
```

The `generateContent()` function manages content prompt processing, incorporating chapter-specific information before sending to the AI.

Sources: [README.md:167-175]()</file>, [static/prompt-editor.js:261-267]()

## Context Menu System

The Prompt Management System includes a sophisticated right-click menu system that provides context-specific operations for different content areas:

```mermaid
graph TD
    ContextMenuSystem["Right-Click Menu System"] --> OutlineMenu["Outline Menu"]
    ContextMenuSystem --> ChapterMenu["Chapter Menu"]
    ContextMenuSystem --> ContentMenu["Content Menu"]
    
    OutlineMenu --> OutlineMenuConfig["#outline-menu-config"]
    ChapterMenu --> ChapterMenuConfig["#chapter-menu-config"]
    ContentMenu --> ContentMenuConfig["#content-menu-config"]
    
    OutlineMenu --> OutlineOperations["Outline Operations"]
    ChapterMenu --> ChapterOperations["Chapter Operations"]
    ContentMenu --> ContentOperations["Content Operations"]
    
    subgraph "OutlineOptimizationOptions"
        O1["AI评分"]
        O2["深化冲突"]
        O3["增加伏笔"]
        O4["完善人物动机"]
        O5["强化感情线"]
        O6["优化节奏"]
        O7["扩充细节"]
        O8["提升高潮"]
    end
    
    subgraph "ChapterOptimizationOptions"
        C1["章节评分"]
        C2["深化情节"]
        C3["强化冲突"]
        C4["优化结构"]
        C5["增加细节"]
        C6["完善对话"]
        C7["设置伏笔"]
        C8["强化感情"]
    end
    
    subgraph "ContentOptimizationOptions"
        T1["文字评分"]
        T2["优化文笔"]
        T3["扩写对话"]
        T4["强化情感"]
        T5["添加细节"]
        T6["改写视角"]
        T7["去除说教"]
        T8["润色升华"]
    end
    
    OutlineOperations --> OutlineOptimizationOptions
    ChapterOperations --> ChapterOptimizationOptions
    ContentOperations --> ContentOptimizationOptions
```

When text is selected in a textarea, a right-click opens a context menu with optimization options. Each option uses a specific prompt template with the selected text inserted as a variable.

Sources: [README.md:177-209]()</file>, [static/prompt-editor.js:182-228]()

### Menu Configuration

Each context menu has a separate configuration that defines available operations and their corresponding prompts. These configurations are stored in hidden textarea elements in the HTML:

- Outline Menu: `#outline-menu-config`
- Chapter Menu: `#chapter-menu-config`
- Content Menu: `#content-menu-config`

When a menu action is selected, the `handleContextMenuAction()` function is called with the selected item information, which includes the operation name and prompt template.

Sources: [static/prompt-editor.js:233-237]()

### Menu Binding

The system automatically binds context menus to textarea elements in the DOM:

1. Static binding for the outline textarea
2. Dynamic binding for chapter outline and content textareas using a MutationObserver

This ensures that all textareas, including dynamically created ones, have access to the right-click menu functionality.

Sources: [static/prompt-editor.js:182-228]()

## Prompt Editor Interface

The Prompt Editor provides an intermediate UI layer that allows users to view and modify prompts before they are sent to the AI:

```mermaid
classDiagram
    class PromptEditor {
        +static currentTarget
        +static currentOperation
        +static selectedText
        +static modal
        +static initialized
        +static init()
        +static bindEventHandlers()
        +static bindTextAreaContextMenu()
        +static getVariableValues()
        +static show(operationType, promptTemplate, hasSelectedText)
        +static sendToGen()
        +static close()
    }
    
    class GenerationFunctions {
        generateOutline()
        regenerateOutline()
        generateChaptersFromOutline()
        generateContent()
        regenerateContent()
        handleContextMenuAction()
    }
    
    class BackendAPI {
        "/gen POST endpoint"
    }
    
    PromptEditor --> GenerationFunctions : "Overrides"
    PromptEditor --> BackendAPI : "Sends requests to"
```

The Prompt Editor intercepts all content generation requests, allowing users to review and edit prompts before they are sent to the AI.

Sources: [static/prompt-editor.js:1-383]()

### Component Structure

The Prompt Editor consists of:

1. A modal dialog with HTML structure for displaying and editing prompts
2. CSS styles for the modal interface
3. JavaScript functionality for handling events and managing the editor

Sources: [static/prompt-editor.js:11-159]()

### Editor Workflow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant PE as "PromptEditor"
    participant VS as "Variable System"
    participant AI as "AI Backend"
    
    User->>UI: "Click generate button or menu item"
    UI->>PE: "Call show() with operation type and template"
    PE->>VS: "Call getVariableValues()"
    VS-->>PE: "Return variable values"
    PE->>PE: "Substitute variables in template"
    PE->>User: "Display editor with final prompt"
    User->>PE: "Edit prompt if needed"
    User->>PE: "Click 'Send to AI'"
    PE->>AI: "Send POST request to /gen endpoint"
    AI-->>PE: "Stream response"
    PE->>UI: "Update appropriate textarea"
    UI-->>User: "Show generated content"
```

Sources: [static/prompt-editor.js:292-382]()

### Key Functions

1. `init()`: Initializes the editor, adds HTML/CSS to the document, and binds events
2. `bindEventHandlers()`: Overrides default generation functions to intercept prompt requests
3. `show()`: Displays the editor with the current operation and prompt
4. `getVariableValues()`: Retrieves current values for variable substitution
5. `sendToGen()`: Sends the final prompt to the AI and handles the streaming response

Sources: [static/prompt-editor.js:161-377]()

## Variable System

The variable substitution system enables dynamic prompt creation by replacing placeholders with actual content from the novel:

| Variable | Description | Source |
|----------|-------------|--------|
| `${background}` | Novel background setting | `#background` textarea |
| `${characters}` | Character definitions | `#characters` textarea |
| `${relationships}` | Character relationships | `#relationships` textarea |
| `${plot}` | Plot structure | `#plot` textarea |
| `${style}` | Writing style | `#style` textarea |
| `${outline}` | Current outline | `#outline` textarea |
| `${chapter_outline}` | Current chapter outline | Chapter's `.chapter-outline` textarea |
| `${selected_text}` | Text selected for context menu | Selected text in textareas |

Variables are replaced in prompt templates before they are sent to the AI, allowing for context-aware prompts that incorporate information from other parts of the novel.

Sources: [README.md:210-219]()</file>, [static/prompt-editor.js:278-290]()

### Variable Replacement Process

```mermaid
flowchart TD
    PromptTemplate["Prompt Template with Variables"] --> VariableSystem["getVariableValues() Function"]
    VariableSystem --> PromptWithValues["Prompt with Values Substituted"]
    PromptWithValues --> FinalEditing["User Editing in Prompt Editor"]
    FinalEditing --> AIRequest["AI Request"]
    
    subgraph "VariableSources"
        TextAreas["Textarea Elements"]
        KnowledgeBase["Knowledge Base Data"]
        SelectedText["User Selected Text"]
    end
    
    VariableSystem --> VariableSources
```

The `getVariableValues()` function in the PromptEditor class retrieves the current values of all variables from their respective sources, which are then used to replace placeholders in the prompt template.

Sources: [static/prompt-editor.js:278-290](), [static/prompt-editor.js:305-313]()

## Knowledge Base Integration

The Knowledge Base provides structured storage for novel information and integrates with the Prompt Management System through the variable system:

```mermaid
graph TD
    KnowledgeBase["NovelKnowledgeBase Class"] --> KBData["Knowledge Base Data"]
    KBData --> Characters["Characters Array"]
    KBData --> WorldSettings["WorldSettings Array"]
    KBData --> Timeline["Timeline Array"]
    KBData --> PlotLines["PlotLines Array"]
    KBData --> Locations["Locations Array"]
    
    KnowledgeBase --> UpdatePlotTextArea["updatePlotTextArea() Function"]
    UpdatePlotTextArea --> PlotVariable["#plot Textarea"]
    PlotVariable --> VariableSystem["Variable System"]
    VariableSystem --> PromptTemplates["Prompt Templates"]
```

The Knowledge Base system stores structured information about novel elements and makes this information available to the Prompt Management System through the `#plot` textarea, which serves as a bridge between the two systems.

Sources: [static/knowledge-base.js:1-738]()

### Data Flow

1. Users create and edit entries in the Knowledge Base interface
2. The Knowledge Base updates the `#plot` textarea with the serialized data
3. When prompts are generated, the `${plot}` variable is replaced with the contents of the `#plot` textarea
4. This makes all Knowledge Base information available within prompts

Sources: [static/knowledge-base.js:724-733]()

## Usage Workflow

A typical workflow using the Prompt Management System proceeds as follows:

1. Configure base information (background, characters, relationships, etc.)
2. Generate an outline using the outline prompts
3. Create chapters from the outline using chapter prompts
4. Generate detailed content for each chapter using content prompts
5. Use right-click menus to optimize and refine specific sections of text

At each stage, the Prompt Management System handles prompt preparation, variable substitution, and interfacing with the AI backend.

Sources: [README.md:242-269]()

## Technical Implementation

The Prompt Management System is primarily implemented in client-side JavaScript with the following key components:

1. The `PromptEditor` class in [static/prompt-editor.js]() - Handles prompt editing and interaction
2. HTML textarea elements that store prompt templates
3. Context menu configurations for right-click operations
4. Integration with the `NovelKnowledgeBase` class for knowledge management

The system communicates with the backend through fetch requests to the `/gen` endpoint, which processes prompts and streams AI-generated content back to the client.

Sources: [static/prompt-editor.js:1-390]()

---

# Page: Variable System

# Variable System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/knowledge-base.js
- static/prompt-editor.js

</details>



The Variable System is a core component of the AI Novel Writing Assistant that enables dynamic replacement of placeholders in prompts with actual content. This mechanism allows for context-rich AI content generation by injecting novel settings, character information, plot details, and other contextual elements into the prompts sent to the language model.

For information about the Knowledge Base feature that stores information which can be used by the Variable System, see [Knowledge Base](#4.2).

## Overview

The Variable System serves as a bridge between the user-defined novel context and the AI generation prompts. By using a simple syntax (`${variable_name}`), prompt templates can reference different aspects of the novel being created, ensuring consistency across generations and reducing the need for repetitive manual input.

```mermaid
flowchart TD
    User["User"] --> |"Enters novel data"| InputFields["Input Fields"]
    InputFields --> |"Stores in"| VariableStorage["Variable Storage"]
    PromptTemplate["Prompt Template"] --> |"Contains"| Variables["${variable} placeholders"]
    Variables --> |"Replaced by"| VariableSubstitution["Variable Substitution"]
    VariableStorage --> |"Provides values for"| VariableSubstitution
    VariableSubstitution --> |"Creates"| FinalPrompt["Final Prompt"]
    FinalPrompt --> |"Sent to"| AIModel["DeepSeek AI API"]
    AIModel --> |"Returns"| GeneratedContent["Generated Content"]
```

Sources: [README.md:210-219](), [static/prompt-editor.js:279-290]()

## Supported Variables

The Variable System supports a standardized set of variables that capture different aspects of the novel:

| Variable | Description | Input Source | Used In |
|----------|-------------|--------------|---------|
| `${background}` | Novel world background and setting details | Background field | All prompt types |
| `${characters}` | Character profiles and descriptions | Characters field | All prompt types |
| `${relationships}` | Relationships between characters | Relationships field | All prompt types |
| `${plot}` | Plot structure and storyline | Plot field / Knowledge Base | All prompt types |
| `${style}` | Writing style preferences | Style field | All prompt types |
| `${outline}` | Overall novel outline | Outline field (AI-generated) | Chapter & Content prompts |
| `${chapter_outline}` | Individual chapter outline | Chapter outline field | Content prompts |
| `${selected_text}` | User-selected text for contextual operations | Text selection | Right-click menu operations |

Sources: [README.md:210-219](), [static/prompt-editor.js:279-290]()

## Variable Substitution Architecture

The Variable System follows a specific process when preparing prompts for AI generation:

```mermaid
classDiagram
    class PromptEditor {
        +static currentTarget
        +static currentOperation
        +static selectedText
        +static getVariableValues()
        +static show()
        +static sendToGen()
    }
    
    class VariableValues {
        +${background}
        +${characters}
        +${relationships}
        +${plot}
        +${style}
        +${outline}
        +${selected_text}
    }
    
    class PromptTemplate {
        +outlinePrompt
        +chapterPrompt
        +contentPrompt
        +rightClickMenuPrompts
    }
    
    class RegexReplacer {
        +replaceVariables()
    }
    
    class FinalPrompt {
        +text
        +sendToAI()
    }
    
    PromptEditor --> VariableValues : gets
    PromptEditor --> PromptTemplate : uses
    PromptTemplate --> RegexReplacer : processed by
    VariableValues --> RegexReplacer : provides values
    RegexReplacer --> FinalPrompt : creates
```

Sources: [static/prompt-editor.js:278-317]()

## Variable Substitution Process

When a generation operation is triggered, the Variable System performs the following steps:

1. **Value Collection**: The system retrieves current values for all variables from UI input fields
2. **Template Loading**: The appropriate prompt template is loaded based on the operation type
3. **Regex Replacement**: Variable placeholders are replaced with their actual values using regex
4. **Null Handling**: Empty variables are skipped to prevent issues
5. **Final Prompt Creation**: The completed prompt is prepared for sending to the AI API

### Code Implementation

The variable substitution is primarily implemented in the `PromptEditor` class:

```javascript
// Get current values for all variables from UI
static getVariableValues() {
    return {
        '${background}': $('#background').val(),
        '${characters}': $('#characters').val(),
        '${relationships}': $('#relationships').val(),
        '${plot}': $('#plot').val(),
        '${style}': $('#style').val(),
        '${outline}': $('#outline').val(),
        '${selected_text}': this.selectedText
    };
}

// Replace variables in prompt template
let finalPrompt = promptTemplate;
const variables = this.getVariableValues();
for (const [key, value] of Object.entries(variables)) {
    if (value) { // Only replace non-empty values
        finalPrompt = finalPrompt.replace(new RegExp(key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'), value);
    }
}
```

Sources: [static/prompt-editor.js:279-317]()

## Integration with Knowledge Base

The Variable System has a special integration with the Knowledge Base, allowing for structured novel information to be included in prompts:

```mermaid
flowchart TD
    subgraph "Knowledge Base"
        Characters["Characters Profiles"]
        WorldSettings["World Settings"]
        Timeline["Timeline Events"]
        PlotLines["Plot Lines"]
        Locations["Locations"]
    end
    
    subgraph "Variable System"
        Plot["${plot}"]
    end
    
    subgraph "Storage"
        LocalStorage["LocalStorage"]
    end
    
    subgraph "Code Entities"
        KnowledgeBase["NovelKnowledgeBase class"]
        UpdateMethod["updatePlotTextArea()"]
        SaveMethod["saveData()"]
    end
    
    Characters --> KnowledgeBase
    WorldSettings --> KnowledgeBase
    Timeline --> KnowledgeBase
    PlotLines --> KnowledgeBase
    Locations --> KnowledgeBase
    
    KnowledgeBase --> |"JSON.stringify()"| UpdateMethod
    UpdateMethod --> Plot
    KnowledgeBase --> SaveMethod
    SaveMethod --> LocalStorage
```

The Knowledge Base data is automatically serialized and stored in the `${plot}` variable, allowing AI prompts to access structured information about the novel world, characters, and storylines.

Sources: [static/knowledge-base.js:724-732]()

## Usage in Different Generation Contexts

The Variable System behaves differently based on the generation context:

### Outline Generation Process

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant VS as "Variable System"
    participant AI as "DeepSeek API"
    
    User->>UI: Fill background, characters, etc.
    User->>UI: Click "Generate Outline"
    UI->>VS: Call PromptEditor.show('outline')
    Note over VS: Load outline prompt template
    VS->>VS: Replace variables:<br>- ${background}<br>- ${characters}<br>- ${relationships}<br>- ${plot}<br>- ${style}
    VS->>UI: Show final prompt in editor
    User->>UI: Click "Send to AI"
    UI->>AI: Send final prompt
    AI->>UI: Return generated outline
    UI->>User: Display outline in UI
```

### Chapter Generation Process

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant VS as "Variable System"
    participant AI as "DeepSeek API"
    
    User->>UI: Generate/edit outline
    User->>UI: Click "Generate Chapters"
    UI->>VS: Call PromptEditor.show('chapters')
    Note over VS: Load chapter prompt template
    VS->>VS: Replace variables:<br>- ${background}<br>- ${characters}<br>- ${relationships}<br>- ${plot}<br>- ${style}<br>- ${outline}
    VS->>UI: Show final prompt in editor
    User->>UI: Click "Send to AI"
    UI->>AI: Send final prompt
    AI->>UI: Return generated chapters
    UI->>User: Display chapters in UI
```

### Content Generation Process

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant VS as "Variable System"
    participant AI as "DeepSeek API"
    
    User->>UI: Generate/edit chapter outline
    User->>UI: Click "Generate Content"
    UI->>VS: Call PromptEditor.show('content')
    Note over VS: Load content prompt template
    VS->>VS: Replace variables:<br>- ${background}<br>- ${characters}<br>- ${relationships}<br>- ${plot}<br>- ${style}<br>- ${outline}<br>- ${chapter_outline}
    VS->>UI: Show final prompt in editor
    User->>UI: Click "Send to AI"
    UI->>AI: Send final prompt
    AI->>UI: Return generated content
    UI->>User: Display content in UI
```

Sources: [static/prompt-editor.js:231-277]()

## Right-Click Menu Context-Aware Operations

The Variable System provides special handling for right-click menu operations that work on selected text:

1. User selects text in any text area
2. Right-click menu appears with context-specific operations
3. Selected operation's prompt template includes `${selected_text}` variable
4. Variable System replaces `${selected_text}` with actual selected content
5. Final prompt is sent to AI for processing
6. Result appears in preview modal

```mermaid
flowchart TD
    TextSelection["Text Selection"] --> |"Right-click"| ContextMenu["Context Menu"]
    ContextMenu --> |"Select operation"| PromptEditor["PromptEditor.handleContextMenuAction()"]
    PromptEditor --> |"Store selected text"| SelectedTextVar["${selected_text} variable"]
    PromptEditor --> |"Load operation prompt"| OperationPrompt["Operation Prompt Template"]
    SelectedTextVar --> |"Replace in"| VariableSubstitution["Variable Substitution"]
    OperationPrompt --> |"Process through"| VariableSubstitution
    VariableSubstitution --> |"Create"| FinalPrompt["Final Prompt"]
    FinalPrompt --> |"Send to"| AIModel["AI Model"]
    AIModel --> |"Return"| PreviewModal["Preview Modal"]
```

Sources: [static/prompt-editor.js:182-228](), [static/prompt-editor.js:231-237]()

## Best Practices for Variable Usage

1. **Keep Variables Updated**: Ensure all input fields are filled with accurate information before generation
2. **Use Structured Knowledge Base**: Organize complex worldbuilding in the Knowledge Base for better context
3. **Review Final Prompts**: Use the Prompt Editor to review and modify final prompts before sending to AI
4. **Balance Detail Level**: Provide enough detail in variables without overwhelming the AI with too much information
5. **Maintain Consistency**: Ensure variable content remains consistent throughout the novel creation process

## Technical Implementation Notes

The Variable System is implemented primarily through JavaScript classes that handle both the UI interaction and variable substitution logic. The core functionality is contained in:

1. **PromptEditor class**: Handles variable substitution, prompt editing, and communication with the AI API
2. **NovelKnowledgeBase class**: Manages structured knowledge that feeds into the variable system

The system uses a simple string-based regex replacement approach rather than a more complex template engine, which provides good performance while maintaining readability.

Sources: [static/prompt-editor.js:1-383](), [static/knowledge-base.js:1-737]()

---

# Page: Knowledge Base

# Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/knowledge-base.js
- static/prompt-editor.js

</details>



The Knowledge Base is a structured information management system within the AI Novel Writing Assistant that allows authors to organize, store, and retrieve critical novel-related information. This system serves as a centralized repository for tracking characters, world-building elements, timelines, plot lines, and locations. The Knowledge Base integrates with the Prompt Management System to enhance AI-generated content by providing contextual information.

For information about how variables are used in prompts, see [Variable System](#4.1).

## 1. Purpose and Function

The Knowledge Base serves multiple critical functions in the novel writing workflow:

- **Organized Information Storage**: Provides a structured way to document and organize novel elements
- **Contextual Data for AI**: Supplies rich background details that inform AI-generated content
- **Reference System**: Offers quick access to established facts to maintain consistency
- **Prompt Enhancement**: Automatically integrates knowledge into prompts for improved generation quality

The system is designed to help authors avoid inconsistencies in their narratives while providing the AI with detailed context to produce more cohesive and informed content.

Sources: [README.md:22-24](), [static/knowledge-base.js:3-14]()

## 2. Knowledge Base Architecture

The Knowledge Base is implemented as a standalone JavaScript module that integrates with the main application. It provides both data management capabilities and a user interface for interacting with the stored information.

```mermaid
flowchart TD
    subgraph "Knowledge Base System"
        KnowledgeBaseUI["Knowledge Base UI"]
        KnowledgeData[(Knowledge Data)]
        KnowledgeLogic["Knowledge Base Logic"]
    end

    subgraph "AI Novel Writing Assistant"
        PromptSystem["Prompt Management"]
        VariableSystem["Variable System"]
        AIGeneration["AI Generation"]
    end

    User(["User"]) --> KnowledgeBaseUI
    KnowledgeBaseUI <--> KnowledgeLogic
    KnowledgeLogic <--> KnowledgeData
    KnowledgeLogic --> PromptSystem
    PromptSystem <--> VariableSystem
    VariableSystem --> AIGeneration
    
    classDef default stroke-width:2px;
```

Sources: [static/knowledge-base.js:3-14](), [static/knowledge-base.js:724-732]()

### 2.1 Core Components

The Knowledge Base consists of several key components that work together:

```mermaid
classDiagram
    class NovelKnowledgeBase {
        -data
        -currentEditingItem
        -panel
        -editorModal
        -modalOverlay
        +init()
        +createStyles()
        +createFloatingBall()
        +createKnowledgePanel()
        +togglePanel()
        +switchTab()
        +openEditor()
        +saveCurrentEdit()
        +deleteItem()
        +saveData()
        +loadData()
        +exportData()
        +updatePlotTextArea()
    }

    class KnowledgeData {
        characters[]
        worldSettings[]
        timeline[]
        plotLines[]
        locations[]
    }

    class KnowledgeItem {
        name
        description
        tags[]
        type
        customFields
    }

    NovelKnowledgeBase -- KnowledgeData : manages
    KnowledgeData *-- KnowledgeItem : contains
```

Sources: [static/knowledge-base.js:3-14](), [static/knowledge-base.js:401-425]()

## 3. Data Categories and Structure

The Knowledge Base organizes information into five distinct categories, each designed to capture a specific aspect of the novel:

| Category | Purpose | Custom Fields |
|----------|---------|---------------|
| Characters | Store information about characters | Age, Role, Personality |
| World Settings | Document the world's rules and background | Rules, Background |
| Timeline | Track important events chronologically | Date, Importance |
| Plot Lines | Organize main and sub-plots | Main Plot, Sub-plots |
| Locations | Document important places | Coordinates, Features |

Each item in the Knowledge Base shares common properties while also having category-specific fields:

```mermaid
flowchart TD
    KnowledgeItem["Knowledge Item"] --> CommonProps["Common Properties:\n- Name\n- Description\n- Tags"]
    
    CommonProps --> CharacterItem["Character Item\n- Age\n- Role\n- Personality"]
    CommonProps --> WorldItem["World Setting Item\n- Rules\n- Background"]
    CommonProps --> TimelineItem["Timeline Item\n- Date\n- Importance"]
    CommonProps --> PlotItem["Plot Line Item\n- Main Plot\n- Sub Plots"]
    CommonProps --> LocationItem["Location Item\n- Coordinates\n- Features"]
```

Sources: [static/knowledge-base.js:5-11](), [static/knowledge-base.js:401-425]()

## 4. User Interface Components

The Knowledge Base provides a comprehensive UI for managing novel information:

### 4.1 Main Interface Elements

```mermaid
flowchart TD
    FloatingBall["Floating Ball\n(Access Point)"] --> KnowledgePanel["Knowledge Panel"]
    KnowledgePanel --> Header["Panel Header\n- Title\n- Search\n- Export Button"]
    KnowledgePanel --> Content["Panel Content"]
    Content --> Navigation["Category Navigation"]
    Content --> DetailView["Detail View"]
    DetailView --> ItemCards["Item Cards"]
    DetailView --> AddButton["Add Item Button"]
    
    ItemCards --> EditButton["Edit Button"]
    ItemCards --> DeleteButton["Delete Button"]
    
    EditButton --> EditorModal["Editor Modal"]
    AddButton --> EditorModal
    
    EditorModal --> EditorHeader["Editor Header"]
    EditorModal --> EditorContent["Editor Content\n- Common Fields\n- Custom Fields\n- Tag System"]
    EditorModal --> EditorFooter["Editor Footer\n- Save\n- Cancel"]
```

Sources: [static/knowledge-base.js:24-293](), [static/knowledge-base.js:463-496]()

### 4.2 Floating Access Point

The Knowledge Base is accessed through a floating ball UI element positioned in the top-right area of the screen. This provides a non-intrusive way to access the knowledge management system while working on other parts of the novel.

Sources: [static/knowledge-base.js:463-469]()

### 4.3 Main Panel and Navigation

When opened, the Knowledge Base displays a modal panel with navigation tabs for each category of information. The panel includes:

- Header with title and search functionality
- Category navigation sidebar
- Detail view showing items from the selected category
- Add button for creating new items

Sources: [static/knowledge-base.js:471-496](), [static/knowledge-base.js:499-514]()

### 4.4 Item Editor

The item editor provides a form for adding or editing Knowledge Base items:

- Common fields (name, description, tags)
- Category-specific custom fields
- Tag management system with add/remove functionality

Sources: [static/knowledge-base.js:295-348](), [static/knowledge-base.js:361-398]()

## 5. Data Management

### 5.1 Storage Mechanism

The Knowledge Base stores all data in the browser's localStorage, which provides persistent storage between sessions:

```mermaid
sequenceDiagram
    participant User
    participant KnowledgeBase as "Knowledge Base"
    participant LocalStorage as "Browser localStorage"
    participant Plot as "Plot Textarea"
    
    User->>KnowledgeBase: Add/Edit/Delete item
    KnowledgeBase->>LocalStorage: Save data (saveData())
    KnowledgeBase->>Plot: Update plot textarea (updatePlotTextArea())
    
    User->>KnowledgeBase: Open Knowledge Base
    KnowledgeBase->>LocalStorage: Retrieve data (loadData())
    LocalStorage-->>KnowledgeBase: Return stored data
    KnowledgeBase-->>User: Display knowledge items
    
    User->>KnowledgeBase: Export data
    KnowledgeBase->>User: Download JSON file
```

Sources: [static/knowledge-base.js:696-709](), [static/knowledge-base.js:712-723]()

### 5.2 Data Format

The Knowledge Base stores data as a structured JSON object with the following format:

```javascript
{
  "characters": [
    {
      "name": "Character Name",
      "description": "Character description",
      "tags": ["protagonist", "wizard"],
      "age": "30",
      "role": "Main character",
      "personality": "Brave and resourceful"
    }
  ],
  "worldSettings": [...],
  "timeline": [...],
  "plotLines": [...],
  "locations": [...]
}
```

Sources: [static/knowledge-base.js:5-11](), [static/knowledge-base.js:401-425]()

### 5.3 Export and Backup

The Knowledge Base provides an export feature that allows users to download their knowledge data as a JSON file, facilitating backup and transfer between systems.

Sources: [static/knowledge-base.js:712-723]()

## 6. Integration with Prompt System

### 6.1 Data Flow to Prompts

The Knowledge Base information flows into the AI prompting system through the plot textarea, which serves as a bridge:

```mermaid
flowchart LR
    subgraph "Knowledge Base"
        KB["Knowledge Base Data"]
    end
    
    subgraph "Variable System"
        PlotTextArea["Plot TextArea\n${plot}"]
        Variables["Other Variables\n${background}\n${characters}\netc."]
    end
    
    subgraph "Prompt Management"
        PromptTemplates["Prompt Templates"]
        FinalPrompt["Final AI Prompt"]
    end
    
    KB -->|"updatePlotTextArea()"| PlotTextArea
    PlotTextArea -->|"Variable Substitution"| PromptTemplates
    Variables -->|"Variable Substitution"| PromptTemplates
    PromptTemplates --> FinalPrompt
    FinalPrompt -->|"Send to AI"| AIGeneration["AI Generation"]
```

Sources: [static/knowledge-base.js:724-732](), [static/prompt-editor.js:306-313]()

The Knowledge Base updates the plot textarea whenever changes are made, which ensures that the latest knowledge data is always available to the prompt system. The plot variable (`${plot}`) is then substituted into prompt templates when generating content.

### 6.2 Knowledge Base Search Function

The Knowledge Base includes a search function that allows users to quickly find information across all categories, making it easy to retrieve and reference specific details while writing:

1. Search input in the header accepts keyword queries
2. Search results display across all categories
3. Items show their category type and all matching information
4. Results can be edited directly from the search results view

Sources: [static/knowledge-base.js:629-685]()

## 7. Best Practices for Using the Knowledge Base

For optimal results with the AI Novel Writing Assistant, consider these best practices for the Knowledge Base:

1. **Maintain Consistency**: Ensure character details, world rules and timeline events are consistent throughout the knowledge base
2. **Use Tags Effectively**: Tags help organize and find information quickly - use them for important themes, plot elements, and character traits
3. **Update Regularly**: Add new information as your novel develops to keep the AI informed of latest developments
4. **Be Specific**: Provide detailed descriptions rather than general ones to help the AI generate more precise content
5. **Organize by Categories**: Place information in appropriate categories to maintain a clean, organized knowledge base

By effectively using the Knowledge Base, you can significantly improve the quality and consistency of AI-generated content while maintaining a comprehensive reference for your novel's world and characters.

Sources: [README.md:22-24](), [static/knowledge-base.js:3-14]()

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This document explains the core content generation system within the AI Novel Writing Assistant. The system transforms user-provided novel parameters and configurations into AI-generated novel content through a structured process. This page focuses specifically on how content is generated and processed through the AI pipeline.

For information about how prompts are structured and managed, see [Prompt Management System](#4).
For information about variables used in prompts, see [Variable System](#4.1).
For details about AI-based optimization of content, see [AI Optimizer](#7.5).

## Content Generation Architecture

The content generation architecture follows a hierarchical, step-by-step approach, starting with broad outlines and progressively generating more detailed content.

```mermaid
graph TD
    User([User]) --> |"Inputs novel\nparameters"| Settings["Basic Settings"]
    Settings --> |"Configures"| Prompts["Prompt Templates"]
    
    Prompts --> OutlinePrompt["Outline Prompt"]
    Prompts --> ChapterPrompt["Chapter Prompt"]
    Prompts --> ContentPrompt["Content Prompt"]
    
    OutlinePrompt --> |"Used by"| OutlineGen["generateOutline()"]
    ChapterPrompt --> |"Used by"| ChapterGen["generateChaptersFromOutline()"]
    ContentPrompt --> |"Used by"| ContentGen["generateContent()"]
    
    OutlineGen --> |"API Call"| AIService["/gen Endpoint"]
    ChapterGen --> |"API Call"| AIService
    ContentGen --> |"API Call"| AIService
    
    AIService --> |"Returns"| OutlineRes["Novel Outline"]
    AIService --> |"Returns"| ChaptersRes["Chapter Outlines"]
    AIService --> |"Returns"| ContentRes["Chapter Content"]
    
    OutlineRes --> |"Feeds into"| ChapterGen
    ChaptersRes --> |"Feeds into"| ContentGen
```

Sources:
- [README.md:147-209]()
- [templates/index.html:501-629]()

## Generation Types and Flow

The system supports three primary types of content generation:

| Generation Type | Function | Purpose | Input | Output |
|----------------|----------|---------|-------|--------|
| Outline Generation | `generateOutline()` | Creates the high-level novel structure | Basic settings | Novel outline |
| Chapter Generation | `generateChaptersFromOutline()` | Expands outline into detailed chapter plans | Outline + settings | Chapter outlines |
| Content Generation | `generateContent()` | Produces actual narrative content | Chapter outline + novel outline + settings | Chapter content |

### Generation Process Sequence

```mermaid
sequenceDiagram
    participant User
    participant UI as Web Interface
    participant Backend as Flask Backend
    participant AI as DeepSeek AI
    
    User->>UI: Define novel parameters
    User->>UI: Click "Generate Outline"
    
    UI->>UI: Replace variables in outline prompt
    UI->>Backend: POST /gen with outline prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display generated outline
    
    User->>UI: Click "Generate Chapters"
    UI->>UI: Replace variables including outline
    UI->>Backend: POST /gen with chapter prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display chapter outlines
    
    User->>UI: Click "Split Into Chapters"
    UI->>UI: Process and create chapter containers
    
    User->>UI: Click "Generate Content" for chapter
    UI->>UI: Replace variables including chapter outline
    UI->>Backend: POST /gen with content prompt
    Backend->>AI: Forward request
    AI-->>Backend: Stream response
    Backend-->>UI: Stream response
    UI-->>User: Display chapter content
```

Sources:
- [templates/index.html:501-521]() (Generate Outline)
- [templates/index.html:524-560]() (Generate Chapters)
- [templates/index.html:563-602]() (Split Into Chapters)
- [templates/index.html:605-629]() (Generate Content)

## Outline Generation

The outline generation forms the foundation of the novel creation process. It creates the high-level structure that guides subsequent chapter and content generation.

### Implementation

The `generateOutline()` function handles outline creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Outline"]) --> PreparePrompt["Get outline template and replace variables"]
    PreparePrompt --> APICall["fetch('/gen', {prompt: outlinePrompt})"]
    APICall --> StreamResponse["Stream response to outline textarea"]
    StreamResponse --> SaveState["Save state"]
```

The function retrieves the outline prompt template, replaces all variables with user-provided values, and sends it to the AI service:

```javascript
// Variable substitution in outline generation
const prompt = $('#outline-prompt').val()
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val());
```

Sources:
- [templates/index.html:501-521]()

## Chapter Generation

Chapter generation expands the novel outline into detailed chapter outlines with specific scene descriptions, character interactions, and plot developments.

### Implementation

The `generateChaptersFromOutline()` function handles chapter creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Chapters"]) --> PreparePrompt["Get chapter template and replace variables"]
    PreparePrompt --> ShowTemp["Show temporary container"]
    ShowTemp --> APICall["fetch('/gen', {prompt: chapterPrompt})"]
    APICall --> StreamResponse["Stream response to temporary area"]
    StreamResponse --> SaveState["Save state"]
    SaveState --> SplitAction["User clicks 'Split Into Chapters'"]
    SplitAction --> SplitProcess["Process chapter separators (###fenge)"]
    SplitProcess --> CreateChapters["Create chapter UI containers"]
```

The chapter generation adds the outline as a variable:

```javascript
const prompt = $('#chapter-prompt').val()
    .replace('${outline}', outline)
    .replace('${background}', $('#background').val())
    // Other replacements...
```

Sources:
- [templates/index.html:524-560]()
- [templates/index.html:563-602]()

## Content Generation

Content generation produces the final narrative text for each chapter based on the chapter outlines.

### Implementation

The `generateContent()` function handles content creation:

```mermaid
flowchart TD
    Start([User clicks "Generate Content"]) --> GetContainer["Get chapter container"]
    GetContainer --> GetOutline["Get chapter outline"]
    GetOutline --> PreparePrompt["Prepare content prompt with variables"]
    PreparePrompt --> APICall["fetch('/gen', {prompt: contentPrompt})"]
    APICall --> StreamResponse["Stream response to chapter content textarea"]
    StreamResponse --> SaveState["Save state"]
```

The content generation adds both novel outline and chapter outline as variables:

```javascript
const prompt = $('#content-prompt').val()
    .replace('${chapter_outline}', chapterOutline)
    .replace('${outline}', $('#outline').val())
    // Other replacements...
```

Sources:
- [templates/index.html:605-629]()

## Streaming Response Handling

A critical component of the content generation system is the streaming response mechanism, which provides real-time feedback as the AI generates content.

```mermaid
flowchart TD
    APIResponse["API Response"] --> GetReader["response.body.getReader()"]
    GetReader --> CreateDecoder["new TextDecoder()"]
    CreateDecoder --> ReadLoop["Read Loop"]
    ReadLoop --> CheckDone{"done?"}
    CheckDone -->|"Yes"| End([End])
    CheckDone -->|"No"| DecodeValue["Decode value chunk"]
    DecodeValue --> AppendBuffer["Append to buffer"]
    AppendBuffer --> UpdateUI["Update UI with buffer"]
    UpdateUI --> ScrollToBottom["Scroll to bottom"]
    ScrollToBottom --> ReadLoop
```

The `handleStreamResponse()` function implements this pattern:

```javascript
async function handleStreamResponse(response, targetElement) {
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
        const {value, done} = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, {stream: true});
        targetElement.value = buffer;
        targetElement.scrollTop = targetElement.scrollHeight;
    }
}
```

Sources:
- [templates/index.html:632-645]()

## API Integration

The content generation system communicates with the AI through HTTP requests to the backend server.

```mermaid
flowchart LR
    subgraph "Client"
        GenOutline["generateOutline()"]
        GenChapters["generateChaptersFromOutline()"]
        GenContent["generateContent()"]
    end
    
    subgraph "Backend Server"
        GenEndpoint["/gen Endpoint"]
    end
    
    subgraph "AI Service"
        DeepSeekAPI["DeepSeek AI API"]
    end
    
    GenOutline --> |"POST {prompt}"| GenEndpoint
    GenChapters --> |"POST {prompt}"| GenEndpoint
    GenContent --> |"POST {prompt}"| GenEndpoint
    
    GenEndpoint --> |"Forward request"| DeepSeekAPI
    DeepSeekAPI --> |"Stream response"| GenEndpoint
    GenEndpoint --> |"Stream response"| Client
```

All generation functions use the same pattern for API communication:

```javascript
const response = await fetch('/gen', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({prompt})
});
```

Sources:
- [templates/index.html:510-514]() (Outline)
- [templates/index.html:536-540]() (Chapters)
- [templates/index.html:618-622]() (Content)
- [README.md:20-21]() (API Endpoints)

## Right-Click Content Optimization

A powerful feature of the content generation system is the right-click optimization menu that allows contextual refinement of generated content.

```mermaid
flowchart TD
    SelectText["User selects text and right-clicks"] --> DisplayMenu["Show context menu"]
    DisplayMenu --> SelectOption["User selects optimization option"]
    SelectOption --> PreparePrompt["Prepare optimization prompt"]
    PreparePrompt --> APICall["API Call to /gen"]
    APICall --> ShowPreview["Show preview modal"]
    ShowPreview --> ApplyChanges["User clicks 'Apply'"]
    ApplyChanges --> ReplaceText["Replace selected text with optimized version"]
```

The optimization options vary by content type:

| Content Type | Example Optimization Options |
|--------------|------------------------------|
| Outline | AI evaluation, conflict enhancement, character motivation improvement |
| Chapter Outline | Structure refinement, scene development, dialogue enhancement |
| Content | Style improvement, emotional depth, detail addition, AI trait removal |

Sources:
- [templates/index.html:201-312]() (Menu Configuration)
- [templates/index.html:790-891]() (Context Menu Implementation)
- [README.md:177-209]() (Right-click Menu System)

## Complete Generation Flow

The following diagram illustrates the complete content generation flow from user input to finished novel content:

```mermaid
graph TD
    subgraph "User Input"
        Background["background textarea"]
        Characters["characters textarea"]
        Relationships["relationships textarea"]
        Plot["plot textarea"]
        Style["style textarea"]
    end
    
    subgraph "Outline Phase"
        OutlinePrompt["outline-prompt textarea"]
        GenOutlineBtn["Generate Outline button"]
        OutlineGen["generateOutline() function"]
        OutlineResult["outline textarea"]
        OptimizeOutline["Right-click optimization"]
    end
    
    subgraph "Chapter Phase"
        ChapterPrompt["chapter-prompt textarea"]
        GenChaptersBtn["Generate Chapters button"]
        ChaptersGen["generateChaptersFromOutline() function"]
        TempContent["chapter-temp-content textarea"]
        SplitBtn["Split Into Chapters button"]
        SplitFunction["splitIntoChapters() function"]
        ChapterContainers["chapter-container elements"]
        OptimizeChapter["Right-click optimization"]
    end
    
    subgraph "Content Phase"
        ContentPrompt["content-prompt textarea"]
        GenContentBtn["Generate Content button"]
        ContentGen["generateContent() function"]
        ContentResult["chapter-content-text textarea"]
        OptimizeContent["Right-click optimization"]
    end
    
    subgraph "API Communication"
        GenAPI["/gen endpoint"]
        HandlerFunction["handleStreamResponse() function"]
    end
    
    Background --> OutlinePrompt
    Characters --> OutlinePrompt
    Relationships --> OutlinePrompt
    Plot --> OutlinePrompt
    Style --> OutlinePrompt
    
    GenOutlineBtn --> OutlineGen
    OutlinePrompt --> OutlineGen
    OutlineGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> OutlineResult
    OutlineResult --> OptimizeOutline
    OptimizeOutline --> OutlineResult
    
    OutlineResult --> ChapterPrompt
    Background --> ChapterPrompt
    Characters --> ChapterPrompt
    Relationships --> ChapterPrompt
    Plot --> ChapterPrompt
    Style --> ChapterPrompt
    
    GenChaptersBtn --> ChaptersGen
    ChapterPrompt --> ChaptersGen
    ChaptersGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> TempContent
    TempContent --> SplitBtn
    SplitBtn --> SplitFunction
    SplitFunction --> ChapterContainers
    ChapterContainers --> OptimizeChapter
    OptimizeChapter --> ChapterContainers
    
    ChapterContainers --> ContentPrompt
    OutlineResult --> ContentPrompt
    Background --> ContentPrompt
    Characters --> ContentPrompt
    Relationships --> ContentPrompt
    Plot --> ContentPrompt
    Style --> ContentPrompt
    
    GenContentBtn --> ContentGen
    ContentPrompt --> ContentGen
    ContentGen --> GenAPI
    GenAPI --> HandlerFunction
    HandlerFunction --> ContentResult
    ContentResult --> OptimizeContent
    OptimizeContent --> ContentResult
```

Sources:
- [templates/index.html:25-39]() (User Input)
- [templates/index.html:44-195]() (Prompt Templates)
- [templates/index.html:201-312]() (Menu Configurations)
- [templates/index.html:501-629]() (Generation Functions)
- [templates/index.html:632-645]() (Stream Handler)
- [templates/index.html:790-905]() (Optimization System)

## Technical Implementation Details

### Variable Substitution

Before sending prompts to the AI, the system replaces variables with their corresponding values:

```javascript
// Example from generateOutline()
const prompt = $('#outline-prompt').val()
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val());
```

Sources:
- [templates/index.html:502-507]()

### API Request Format

All generation functions use the Fetch API to communicate with the backend:

```javascript
const response = await fetch('/gen', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({prompt})
});
```

Sources:
- [templates/index.html:510-514]()

### Error Handling

The system includes error handling for API requests:

```javascript
try {
    // API request code
} catch (error) {
    alert('生成大纲时出错：' + error.message);
}
```

Sources:
- [templates/index.html:518-520]()

## Integration With Other System Components

The content generation system integrates with several other components of the AI Novel Writing Assistant:

1. **Prompt Management System**: Provides the prompt templates used in generation
2. **Variable System**: Handles variable substitution in prompts
3. **Right-Click Menu System**: Enables contextual content optimization
4. **State Management**: Saves generated content automatically
5. **Mind Map Editor**: An alternative way to generate outlines (added in v5.0)
6. **AI Self-Optimization**: Uses `/gen2` endpoint for iterative improvement (added in v4.0)

Sources:
- [README.md:304-326]() (Version History)
- [templates/index.html:373-423]() (State Management)

This documentation provides a comprehensive overview of the Content Generation system, explaining its architecture, components, and implementation details to help developers understand and extend this critical functionality.

---

# Page: Outline Generation

# Outline Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This page documents the outline generation functionality within the AI Novel Writing Assistant. Outline generation is the first critical step in the novel creation workflow, where the system helps authors craft a structured, comprehensive novel outline using AI technology. This outline then serves as the foundation for subsequent chapter and content generation (for more information on those processes, see [Chapter Generation](#5.2) and [Content Generation](#5.3)).

## Overview of Outline Generation

Outline generation enables authors to create professionally structured novel outlines with minimal effort. The system uses a sophisticated prompt template combined with user-provided background information to generate detailed outlines that include story arcs, character development, plot points, and thematic elements.

```mermaid
flowchart TD
    subgraph "Novel Creation Process"
        direction LR
        input["User Inputs"]
        outline["Outline Generation"]
        chapters["Chapter Generation"]
        content["Content Generation"]
        
        input --> outline
        outline --> chapters
        chapters --> content
    end
    
    subgraph "Outline Generation Components"
        direction TB
        userSettings["User Settings\n(background, characters, etc.)"]
        outlinePrompt["Outline Prompt Template"]
        aiEngine["AI Generation Engine"]
        outlineResult["Generated Outline"]
        optimization["Outline Optimization\n(Right-click Menu)"]
        
        userSettings --> outlinePrompt
        outlinePrompt --> aiEngine
        aiEngine --> outlineResult
        outlineResult --> optimization
    end
    
    input -.-> userSettings
    outline -.-> outlinePrompt
    outline -.-> outlineResult
    chapters -.-> outlineResult
```

**Diagram: Outline Generation in the Novel Creation Workflow**

Sources: [templates/index.html:320-328](), [README.md:147-156]()

## User Interface for Outline Generation

The outline generation interface consists of input fields for novel parameters, a template for the AI prompt, and controls for generating and managing the outline.

```mermaid
graph TD
    subgraph "Outline Generation UI"
        direction LR
        inputFields["Input Fields\n(background, characters, etc.)"]
        outlinePromptArea["Outline Prompt Template\n#outline-prompt"]
        outlineTextArea["Outline Display Area\n#outline"]
        genButtons["Generation Controls\n- generateOutline()\n- regenerateOutline()"]
        rightClickMenu["Right-Click Menu\n#outline-menu-config"]
    end
    
    inputFields --> |"Provide context"| outlinePromptArea
    outlinePromptArea --> |"Forms AI request"| genButtons
    genButtons --> |"Triggers generation"| outlineTextArea
    outlineTextArea --> |"Selection triggers"| rightClickMenu
    rightClickMenu --> |"Optimizes content"| outlineTextArea
```

**Diagram: Outline Generation UI Components and Interactions**

Sources: [templates/index.html:24-39](), [templates/index.html:43-78](), [templates/index.html:201-236](), [templates/index.html:320-328]()

## Outline Generation Process

The outline generation process involves several steps, from collecting user inputs to displaying the AI-generated outline.

### 1. User Input Collection

Before generating an outline, the system collects essential novel parameters from the user, including:

- Background setting
- Character descriptions
- Character relationships
- Plot elements/Knowledge base
- Writing style preferences

These inputs are stored in corresponding text areas in the UI and later integrated into the prompt template.

Sources: [templates/index.html:24-39]()

### 2. Prompt Preparation

When a user initiates outline generation, the system constructs a specialized prompt by:

1. Retrieving the outline prompt template from `#outline-prompt`
2. Replacing template variables with user inputs
3. Formatting the final prompt for submission to the AI engine

```javascript
// Simplified prompt preparation code
const prompt = $('#outline-prompt').val()
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val());
```

Sources: [templates/index.html:501-507]()

### 3. AI Generation Request

The prepared prompt is sent to the AI engine via an HTTP POST request to the `/gen` endpoint, which connects to the DeepSeek AI API (or other configured model).

```javascript
// Simplified AI request code
const response = await fetch('/gen', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({prompt})
});
```

Sources: [templates/index.html:510-514]()

### 4. Response Handling and Display

The AI-generated response is received as a stream and progressively displayed in the outline text area:

```javascript
// Simplified response handling code
async function handleStreamResponse(response, targetElement) {
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
        const {value, done} = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, {stream: true});
        targetElement.value = buffer;
        targetElement.scrollTop = targetElement.scrollHeight;
    }
}
```

Sources: [templates/index.html:632-645]()

## Outline Prompt Structure

The outline prompt is a carefully designed template that instructs the AI on how to generate a professional novel outline. Its structure is critical to producing high-quality results.

### Template Organization

The outline prompt template includes:

| Section | Purpose |
|---------|---------|
| Context Variables | Placeholders for user-provided novel details |
| Professional Context | Establishes the AI's role as a professional novel planner |
| Specific Requirements | Detailed instructions for outline structure and content |
| Output Format | Clear specifications for how the outline should be formatted |

Example of the outline prompt template structure:

```
作为一名专业的网络小说策划，请基于以下信息创建一个富有爆点的小说大纲：

背景设定：
${background}

人物设定：
${characters}

角色关系：
${relationships}

核心剧情：
${plot}

写作风格：
${style}

要求：
1. 提炼核心冲突，设计多重矛盾，确保情节高潮迭起
2. 设计3-5个重大转折点，每个转折都要有强烈的情感冲击
...

输出要求：
1. 故事梗概（500字左右，突出爆点和冲突）
2. 核心主题（100字，点明深层内涵）
...
```

Sources: [templates/index.html:44-78]()

### Variable Substitution

The system uses a simple template variable system with placeholders that are replaced with user inputs before submission to the AI:

| Variable | Description | Source |
|----------|-------------|--------|
| `${background}` | Novel world/setting | `#background` text area |
| `${characters}` | Character descriptions | `#characters` text area |
| `${relationships}` | Character relationships | `#relationships` text area |
| `${plot}` | Core plot elements | `#plot` text area |
| `${style}` | Writing style preferences | `#style` text area |

For more details on the variable substitution system, see [Variable System](#4.1).

Sources: [templates/index.html:44-78](), [templates/index.html:501-507]()

## Outline Optimization

After generating an initial outline, authors can refine and improve it using the AI-powered right-click optimization menu.

### Right-Click Menu System

The outline right-click menu provides specialized optimization options when text is selected in the outline area. This menu is defined in the `#outline-menu-config` element.

```mermaid
sequenceDiagram
    participant User
    participant OutlineArea as "Outline Text Area"
    participant ContextMenu as "Right-Click Menu"
    participant AIService as "AI Service"
    participant Preview as "Preview Modal"
    
    User->>OutlineArea: Select text
    User->>OutlineArea: Right-click
    OutlineArea->>ContextMenu: showContextMenu()
    ContextMenu-->>User: Display optimization options
    User->>ContextMenu: Select option
    ContextMenu->>AIService: handleContextMenuAction()
    Note over AIService: Prepares optimization prompt
    AIService->>Preview: Stream results
    Preview-->>User: Show optimization preview
    User->>Preview: Apply changes
    Preview->>OutlineArea: Update selected text
```

**Diagram: Outline Optimization Flow**

Sources: [templates/index.html:201-236](), [templates/index.html:788-891]()

### Optimization Options

The outline optimization menu includes several specialized options:

| Option | Purpose | Prompt Focus |
|--------|---------|-------------|
| AI评分 (AI Evaluation) | Evaluate outline quality | Structure, conflict, character depth |
| 深化冲突 (Deepen Conflict) | Enhance dramatic tension | Conflict escalation, dramatic effect |
| 增加伏笔 (Add Foreshadowing) | Add subtle plot hooks | Setup for future developments |
| 完善人物动机 (Improve Character Motivation) | Clarify character actions | Character psychology, motivation |
| 强化感情线 (Strengthen Emotional Arc) | Enhance emotional content | Relationship development |
| 优化节奏 (Optimize Rhythm) | Improve pacing | Story flow, tension management |
| 扩充细节 (Expand Details) | Add descriptive richness | Setting details, sensory elements |
| 提升高潮 (Enhance Climax) | Make climactic moments more impactful | Dramatic high points |

Sources: [templates/index.html:201-236]()

### Optimization Process

When a user selects an optimization option:

1. The system prepares a specialized prompt using the selected text and context variables
2. This prompt is sent to the AI engine via the `/gen` endpoint
3. Results are streamed to a preview modal
4. The user can review the optimized text and choose to apply or cancel the changes

```javascript
// Simplified optimization prompt preparation
let prompt = item.prompt
    .replace('${selected_text}', selectedText)
    .replace('${background}', $('#background').val())
    // Additional variable replacements...
```

Sources: [templates/index.html:852-867](), [templates/index.html:869-891]()

## Integration with Novel Development Workflow

Outline generation is the first step in a three-tier novel development process, followed by chapter generation and content generation.

### Flow to Chapter Generation

Once an outline is created and refined, it becomes the foundation for chapter generation:

1. The outline content is automatically incorporated into the chapter prompt template
2. The author can trigger chapter generation using the "根据大纲生成章节" (Generate Chapters from Outline) button
3. The chapter generation process receives the outline via the `${outline}` variable

```javascript
// Simplified chapter generation from outline
const prompt = $('#chapter-prompt').val()
    .replace('${outline}', outline)
    // Additional variable replacements...
```

Sources: [templates/index.html:324](), [templates/index.html:524-532]()

### Data Persistence

The outline and all related generation settings are automatically saved to browser localStorage:

```javascript
// Saving state to localStorage (simplified)
function saveState() {
    const state = {
        // Basic settings, prompt configurations, etc.
        outline: $('#outline').val(),
        // Additional state properties...
    };
    localStorage.setItem('novelState', JSON.stringify(state));
}
```

This ensures that outlines are preserved between sessions and available for subsequent generation steps.

Sources: [templates/index.html:372-423]()

## Summary

Outline generation forms the crucial first step in the AI novel writing process. By combining user inputs with sophisticated prompt engineering, the system guides the AI to produce well-structured, professional novel outlines. These outlines can be further refined through specialized optimization options and then used as the foundation for chapter generation, creating a seamless novel development workflow.

The effectiveness of the outline generation process is largely determined by:
1. The quality of user inputs (background, characters, etc.)
2. The design of the outline prompt template
3. The capabilities of the underlying AI model

For authors, understanding and effectively using the outline generation functionality provides a solid foundation for efficient and high-quality novel creation.

---

# Page: Chapter Generation

# Chapter Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This document describes the chapter generation subsystem of the AI Novel Writing Assistant. The chapter generation process is a critical intermediate step between outline creation and content generation, transforming high-level novel outlines into detailed chapter structures that serve as the foundation for writing chapter content.

For information about creating the initial novel outline, see [Outline Generation](#5.1). For details on generating the actual content of chapters, see [Content Generation](#5.3).

## Overview

The chapter generation system takes a novel outline and expands it into a series of detailed chapter outlines with specific scene breakdowns, character interactions, and narrative goals. These chapter outlines serve as blueprints for the content generation process, ensuring that each chapter has clear direction, purpose, and structure.

```mermaid
flowchart TD
    subgraph "Chapter Generation Flow"
        direction TB
        outline["Novel Outline"] --> chapterGen["Chapter Generation"]
        chapterGen --> tempChapters["Temporary Chapter Collection"]
        tempChapters --> splitting["Chapter Splitting"]
        splitting --> individualChapters["Individual Chapter Outlines"]
        individualChapters --> contentGen["Chapter Content Generation"]
    end
    
    subgraph "Input Variables"
        background["Background Setting"]
        characters["Character Information"]
        relationships["Character Relationships"]
        plot["Core Plot Elements"]
        style["Writing Style"]
    end
    
    background --> chapterGen
    characters --> chapterGen
    relationships --> chapterGen
    plot --> chapterGen
    style --> chapterGen
```

Sources: [templates/index.html:522-560](), [templates/index.html:563-602]()

## Chapter Generation Process

The chapter generation process consists of several stages that transform a high-level outline into detailed chapter outlines ready for content generation.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant AI as "DeepSeek AI"
    
    User->>UI: Creates novel outline
    User->>UI: Clicks "Generate Chapters from Outline"
    UI->>UI: Prepares chapter prompt with variables
    Note over UI: Substitutes outline, background, characters, relationships, plot, style
    UI->>AI: Sends chapter generation prompt
    AI-->>UI: Streams generated chapter outlines
    Note over UI: Chapters separated by "###fenge" markers
    UI-->>User: Displays chapters in temporary container
    User->>UI: Clicks "Split into Chapters"
    UI->>UI: Separates content by "###fenge" markers
    UI->>UI: Creates individual chapter containers
    UI-->>User: Displays individual chapter outlines
    User->>UI: Can now generate content for each chapter
```

Sources: [templates/index.html:524-560](), [templates/index.html:563-602]()

### Key Functions in the Process

The chapter generation process relies on several key JavaScript functions:

1. **generateChaptersFromOutline()**: Sends the novel outline and other variables to the AI to generate detailed chapter outlines
2. **splitIntoChapters()**: Splits the generated content into individual chapters based on the "###fenge" separator
3. **addChapterWithContent()**: Creates UI containers for each chapter with its outline

Sources: [templates/index.html:524-560](), [templates/index.html:563-602](), [templates/index.html:654-697]()

## Chapter Prompt System

The chapter generation process uses a specialized prompt template designed to transform a high-level outline into detailed chapter outlines. This prompt includes context variables and specific formatting instructions.

### Chapter Prompt Template

```
作为专业网文作家，请基于如下信息将大纲展开为详细的章节细纲：

当前小说大纲：
${outline}

背景设定：
${background}

人物设定：
${characters}

角色关系：
${relationships}

核心剧情：
${plot}

写作风格：
${style}

创作要求：
1. 每章字数控制在3000-4000字
2. 每章必须包含以下要素：
   - 新鲜看点或冲突
   - 人物互动与成长
   - 情感渲染与升华
   - 悬念设置与推进
3. 场景转换要自然流畅
4. 确保每章都有独立吸引力
5. 为下章预留引子
6. 注重细节描写和氛围营造
7. 保持剧情节奏变化
8. 设置巧妙的伏笔

请使用 ###fenge 分隔章节，按以下格式输出：

###fenge
第X章：[富有吸引力的章节标题]
- 核心看点：[本章最吸引人的亮点]
- 时间地点：[具体场景设定]
- 出场人物：[主要角色及作用]
- 情节线索：
  1. 开篇引子：[如何吸引读者]
  2. 剧情发展：[详细事件推进]
  3. 高潮转折：[冲突或爆点]
  4. 结尾悬念：[为下章预留引子]
- 感情线发展：[情感变化与渲染]
- 人物刻画重点：[性格特征展现]
- 场景氛围：[环境描写重点]
- 伏笔设置：[后文呼应点]
###fenge
```

Sources: [templates/index.html:80-132]()

### Variable Substitution

The chapter prompt uses several dynamic variables to provide context:

| Variable | Description | Source |
|----------|-------------|--------|
| `${outline}` | The novel's overall outline | Generated in outline phase |
| `${background}` | Setting and world-building details | User input in basic settings |
| `${characters}` | Character profiles and traits | User input in basic settings |
| `${relationships}` | Relationships between characters | User input in basic settings |
| `${plot}` | Core plot elements and arcs | User input in basic settings |
| `${style}` | Desired writing style and tone | User input in basic settings |

Sources: [templates/index.html:524-533]()

### Expected Output Format

The AI is instructed to output chapter outlines in a specific format with clear headers and sections, separated by the "###fenge" marker. This standardized format facilitates automatic splitting of chapters.

```
###fenge
第X章：[Chapter Title]
- 核心看点：[Core attraction]
- 时间地点：[Time and location]
- 出场人物：[Characters]
- 情节线索：[Plot points]
  1. 开篇引子：[Opening hook]
  2. 剧情发展：[Plot development]
  3. 高潮转折：[Climax]
  4. 结尾悬念：[Ending hook]
- 感情线发展：[Emotional development]
- 人物刻画重点：[Character development focus]
- 场景氛围：[Scene atmosphere]
- 伏笔设置：[Foreshadowing elements]
###fenge
```

Sources: [templates/index.html:117-132]()

## Technical Implementation

The chapter generation system is primarily implemented in JavaScript, with the UI framework defined in HTML. Let's look at how the system components interact.

```mermaid
graph TD
    subgraph "Code Organization"
        chapterPromptTemplate["chapter-prompt textarea\n(HTML Element)"]
        generateFunction["generateChaptersFromOutline()\n(JavaScript Function)"]
        splitFunction["splitIntoChapters()\n(JavaScript Function)"]
        addChapterFunction["addChapterWithContent()\n(JavaScript Function)"]
        
        backendEndpoint["/gen Endpoint\n(Flask Backend)"]
        AIService["DeepSeek AI API"]
    end
    
    chapterPromptTemplate --> |"provides template"| generateFunction
    generateFunction --> |"sends request to"| backendEndpoint
    backendEndpoint --> |"forwards to"| AIService
    AIService --> |"returns response to"| backendEndpoint
    backendEndpoint --> |"streams back to"| generateFunction
    generateFunction --> |"populates"| tempContent["chapter-temp-content\n(HTML Element)"]
    tempContent --> |"input for"| splitFunction
    splitFunction --> |"creates chapters using"| addChapterFunction
    addChapterFunction --> |"creates"| chapterContainers["chapter-container\n(HTML Elements)"]
```

Sources: [templates/index.html:524-560](), [templates/index.html:563-602](), [templates/index.html:654-697]()

### Key Code Components

#### Chapter Generation Function

The `generateChaptersFromOutline()` function is responsible for sending the chapter generation request to the AI:

```javascript
async function generateChaptersFromOutline() {
    const outline = $('#outline').val();
    const prompt = $('#chapter-prompt').val()
        .replace('${outline}', outline)
        .replace('${background}', $('#background').val())
        .replace('${characters}', $('#characters').val())
        .replace('${relationships}', $('#relationships').val())
        .replace('${plot}', $('#plot').val())
        .replace('${style}', $('#style').val());

    try {
        showTempContainer();
        const response = await fetch('/gen', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({prompt})
        });

        // Stream processing code...
    } catch (error) {
        alert('生成章节时出错：' + error.message);
    }
}
```

Sources: [templates/index.html:524-560]()

#### Chapter Splitting Function

The `splitIntoChapters()` function splits the generated content into individual chapters:

```javascript
function splitIntoChapters() {
    const content = $('#chapter-temp-content').val();
    // Validation checks...
    
    // Split by separator
    const chapters = content.split('###fenge')
        .map(chapter => chapter.trim())
        .filter(chapter => chapter.length > 0);
    
    // Create chapter UI elements
    chapters.forEach((chapter, index) => {
        addChapterWithContent(chapter, '', false);
    });
    
    saveState();
}
```

Sources: [templates/index.html:563-602]()

## Chapter Management

After chapters are generated and split, they are managed in individual containers that allow for further editing and content generation.

### Chapter Container Structure

Each chapter is represented by a collapsible container with two main sections:
1. Chapter outline - Contains the detailed chapter structure
2. Chapter content - Contains the generated content (initially empty)

```mermaid
graph TD
    subgraph "Chapter Container Structure"
        chapterContainer["chapter-container\n(HTML Element)"]
        chapterHeader["chapter-header\n(Collapsible Header)"]
        chapterContent["chapter-content\n(Content Section)"]
        
        outlineSection["Chapter Outline Section"]
        contentSection["Chapter Content Section"]
        
        chapterOutline["chapter-outline\n(Textarea)"]
        chapterContentText["chapter-content-text\n(Textarea)"]
        
        outlineButtons["Outline Action Buttons"]
        contentButtons["Content Action Buttons"]
        deleteButton["Delete Chapter Button"]
    end
    
    chapterContainer --> chapterHeader
    chapterContainer --> chapterContent
    
    chapterContent --> outlineSection
    chapterContent --> contentSection
    chapterContent --> deleteButton
    
    outlineSection --> chapterOutline
    outlineSection --> outlineButtons
    
    contentSection --> chapterContentText
    contentSection --> contentButtons
```

Sources: [templates/index.html:654-697]()

### Chapter Management Actions

The system provides several actions for managing chapters:

| Action | Description | Function |
|--------|-------------|----------|
| Add new chapter | Creates a new empty chapter | `addChapter()` |
| Reset all chapters | Removes all chapters | `resetChapters()` |
| Delete single chapter | Removes a specific chapter | `deleteChapter(button)` |
| Toggle chapter visibility | Collapses/expands a chapter | `toggleChapter(header)` |
| Copy to generation area | Copies outline to temp area | `copyToTemp(button)` |

Sources: [templates/index.html:647-649](), [templates/index.html:733-741](), [templates/index.html:768-777](), [templates/index.html:779-785](), [templates/index.html:754-765]()

## Chapter Optimization

The system provides a robust right-click menu system for optimizing chapter outlines with AI assistance.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant ContextMenu as "Right-Click Menu"
    participant Preview as "Preview Modal"
    participant AI as "DeepSeek AI"
    
    User->>UI: Right-clicks on chapter outline
    UI->>ContextMenu: Shows context menu options
    Note over ContextMenu: AI evaluation, deepening plot, etc.
    User->>ContextMenu: Selects optimization option
    ContextMenu->>Preview: Shows "generating" message
    ContextMenu->>AI: Sends optimization prompt
    AI-->>Preview: Streams optimized content
    User->>Preview: Reviews optimized content
    User->>Preview: Clicks "Apply"
    Preview->>UI: Updates chapter outline with optimized content
```

Sources: [templates/index.html:788-891](), [templates/index.html:893-905]()

### Chapter Optimization Options

The right-click menu for chapters provides the following optimization options:

| Option | Purpose | Prompt Focus |
|--------|---------|--------------|
| AI评分 (AI Evaluation) | Score chapter structure | Evaluates chapter structure completeness, plot arrangement, character development |
| 深化情节 (Deepen Plot) | Enhance plot development | Improves the narrative progression based on outline and character relationships |
| 强化冲突 (Strengthen Conflict) | Escalate dramatic tension | Increases conflict based on character personalities |
| 优化结构 (Optimize Structure) | Improve chapter organization | Reorganizes chapter elements for better flow |
| 增加细节 (Add Details) | Enhance descriptive elements | Adds more descriptive details based on background setting |
| 完善对话 (Improve Dialogue) | Enhance character interactions | Optimizes dialogue to highlight character personalities |
| 设置伏笔 (Set Foreshadowing) | Add plot hooks | Creates subtle hints for future developments |
| 强化感情 (Strengthen Emotions) | Deepen emotional impact | Enhances emotional descriptions for greater impact |

Sources: [templates/index.html:239-274]()

## Integration with Other System Components

The chapter generation system connects with other components of the novel writing assistant, forming a complete workflow.

```mermaid
graph TD
    subgraph "Novel Creation Workflow"
        outlineGen["Outline Generation\n(Section 5.1)"]
        chapterGen["Chapter Generation\n(Section 5.2)"]
        contentGen["Content Generation\n(Section 5.3)"]
        rightClick["Right-Click Menu System\n(Section 6)"]
        knowledgeBase["Knowledge Base\n(Section 4.2)"]
        variableSystem["Variable System\n(Section 4.1)"]
    end
    
    outlineGen -->|"provides outline"| chapterGen
    chapterGen -->|"provides chapter outlines"| contentGen
    rightClick -->|"optimizes"| chapterGen
    knowledgeBase -->|"provides context"| chapterGen
    variableSystem -->|"substitutes variables"| chapterGen
```

Sources: [templates/index.html:524-533]()

## Conclusion

The chapter generation system serves as a crucial bridge between high-level outlining and detailed content creation. It transforms abstract story concepts into concrete chapter blueprints with specific scenes, character interactions, and narrative goals. Its integration with the variable system and optimization tools enables writers to quickly develop well-structured chapters that serve as strong foundations for content generation.

---

# Page: Content Generation

# Content Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



This document explains the chapter Content Generation system within the AI Novel Writing Assistant, focusing on how detailed narrative content is created for individual chapters after the novel outline and chapter structures have been established. For information about creating novel outlines, see [Outline Generation](#5.1), and for chapter structure generation, see [Chapter Generation](#5.2).

## Overview of Content Generation

Content Generation is the third and most detailed step in the novel creation process, where the system transforms chapter outlines into fully-realized narrative content with descriptive scenes, character dialogue, emotional development, and sensory details.

```mermaid
flowchart TD
    subgraph "Novel Creation Hierarchy"
        Outline["Outline Generation\n(High-level story structure)"]
        ChapterOutlines["Chapter Generation\n(Chapter-by-chapter planning)"]
        Content["Content Generation\n(Detailed narrative text)"]
        
        Outline --> ChapterOutlines --> Content
    end
    
    subgraph "Content Generation Focus"
        ChapterOutline["Chapter Outline\n- Core events\n- Character arcs\n- Scene sequence"]
        ContentPrompt["Content Prompt\n- Writing requirements\n- Style guidance\n- Sensory details"]
        GeneratedContent["Generated Content\n- Vivid descriptions\n- Character dialogue\n- Emotional development"]
        
        ChapterOutline --> ContentPrompt --> GeneratedContent
    end
```

Sources: [templates/index.html:134-195](). [README.md:168-176]()

## Content Generation Process

The content generation process uses carefully crafted prompts to instruct the AI on how to create detailed, engaging narrative text based on the chapter outline and other contextual information about the novel.

### Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Backend as "Flask Backend"
    participant AI as "DeepSeek AI API"
    
    User->>UI: Click "Generate Content" for a chapter
    
    UI->>UI: Build content prompt with variables
    Note over UI: Substitutes variables like<br>#{chapter_outline}, #{background},<br>#{characters}, etc.
    
    UI->>Backend: POST /gen
    Note over UI,Backend: Send complete prompt with<br>substituted variables
    
    Backend->>AI: Forward prompt to AI model
    AI-->>Backend: Stream generated text response
    Backend-->>UI: Stream response to UI
    
    UI-->>User: Display generated content in<br>chapter content text area
```

Sources: [templates/index.html:605-629]()

### Content Prompt Structure

The content prompt is designed to provide comprehensive context and specific writing instructions to the AI model. It includes:

1. **Contextual Information**:
   - Overall novel outline
   - Current chapter outline
   - Background setting
   - Character descriptions
   - Character relationships
   - Core plot elements
   - Writing style preferences

2. **Writing Requirements**:
   - Multi-sensory descriptions (visual, auditory, tactile, psychological)
   - Dialogue specifications
   - Scene description guidelines
   - Narrative pacing instructions
   - Emotional portrayal techniques

3. **Quality Assurance Checks**:
   - Adherence to web novel conventions
   - Avoidance of mechanical language
   - Natural emotional expressions
   - Rich scene details
   - Distinctive character personalities

### Technical Implementation

The content generation function is implemented in JavaScript and communicates with the backend via the `/gen` endpoint:

```mermaid
flowchart LR
    GenerateBtn["Generate Content Button\n.chapter-buttons"]
    GenFunction["generateContent()\nfunction"]
    PromptTemplate["#content-prompt\ntextarea element"]
    VarReplacer["Variable replacement\nlogic"]
    FetchAPI["fetch() API call\nto /gen endpoint"]
    StreamHandler["handleStreamResponse()\nfunction"]
    ContentTextarea[".chapter-content-text\ntextarea element"]
    
    GenerateBtn -->|"onclick"| GenFunction
    GenFunction -->|"gets template from"| PromptTemplate
    GenFunction -->|"calls"| VarReplacer
    VarReplacer -->|"creates complete prompt"| FetchAPI
    FetchAPI -->|"streams response to"| StreamHandler
    StreamHandler -->|"updates"| ContentTextarea
```

Sources: [templates/index.html:605-629](), [templates/index.html:632-645]()

## Content Optimization System

After generating content, users can select text and use a context menu to optimize specific aspects of the writing.

### Optimization Options

The system provides a context-sensitive right-click menu with the following optimization options:

| Option Name | Purpose | Input Variables |
|-------------|---------|----------------|
| AI评分 (AI Rating) | Evaluate content quality on a 100-point scale | selected_text, style |
| 优化文笔 (Improve Writing) | Enhance fluency and remove mechanical patterns | selected_text, style |
| 扩写对话 (Expand Dialogue) | Make dialogue more vivid and character-driven | selected_text, characters, relationships |
| 强化情感 (Enhance Emotion) | Deepen emotional expression | selected_text, relationships |
| 添加细节 (Add Details) | Add sensory details to improve immersion | selected_text, background |
| 改写视角 (Rewrite Perspective) | Change narrative perspective for better engagement | selected_text |
| 去除说教 (Remove Preaching) | Replace didactic text with natural expression | selected_text |
| 润色升华 (Polish & Elevate) | Enhance literary quality | selected_text, plot |

Sources: [templates/index.html:277-312]()

### Optimization Process Flow

```mermaid
sequenceDiagram
    participant User
    participant ContextMenu as "Right-Click Context Menu"
    participant Preview as "Preview Modal"
    participant Backend as "Flask Backend"
    participant AI as "DeepSeek API"
    
    User->>User: Select text in content area
    User->>ContextMenu: Right-click and select optimization option
    
    ContextMenu->>Backend: POST /gen with optimization prompt
    Note over ContextMenu,Backend: Sends prompt with selected text<br>and context variables
    
    Backend->>AI: Forward prompt to AI
    AI-->>Backend: Stream optimized response
    Backend-->>Preview: Stream response to preview modal
    
    Preview-->>User: Show optimized text in preview modal
    
    alt User approves changes
        User->>Preview: Click "Apply"
        Preview->>User: Replace selected text with optimized version
    else User rejects changes
        User->>Preview: Click "Cancel"
        Preview->>User: Close preview without changes
    end
```

Sources: [templates/index.html:790-906]()

## Best Practices for Content Generation

### Effective Content Prompts

The system's effectiveness depends on the quality and specificity of the content prompt. The default prompt template includes detailed instructions for generating high-quality content, focusing on:

1. **Multi-sensory descriptions** - Visual, auditory, tactile, and psychological elements
2. **Character-driven dialogue** - Reflecting personality and advancing the plot
3. **Balanced scene descriptions** - Highlighting key details that enhance the story
4. **Dynamic narrative pacing** - Engaging openings, detailed climaxes, concise transitions
5. **Nuanced emotional portrayal** - Showing rather than telling emotions

### Content Optimization Workflow

For optimal results when generating chapter content:

1. First generate a detailed chapter outline with clear plot points and character arcs
2. Generate the initial content using the default or customized content prompt
3. Review the generated content and identify sections for improvement
4. Use the right-click optimization menu to enhance specific aspects:
   - Start with structural improvements (expanding dialogue, adding details)
   - Then focus on stylistic refinements (improving writing, enhancing emotion)
   - Finally, address any AI-specific issues (removing mechanical language)
5. Consider the chapter in the context of the overall novel to maintain consistency

Sources: [templates/index.html:134-195](), [templates/index.html:277-312](), [README.md:168-176]()

## Variable Substitution System

The content generation process relies on a variable substitution system that injects context from earlier stages of the novel creation process:

```mermaid
flowchart TD
    subgraph "Variable Sources"
        Background["#background\n(World setting)"]
        Characters["#characters\n(Character descriptions)"]
        Relationships["#relationships\n(Character dynamics)"]
        Plot["#plot\n(Core story elements)"]
        Style["#style\n(Writing style preferences)"]
        Outline["#outline\n(Overall story structure)"]
        ChapterOutline["#chapter-outline\n(Current chapter plan)"]
    end
    
    subgraph "Content Prompt Template"
        PromptText["Base prompt text with\nvariable placeholders"]
        
        Variables["Variable Placeholders:\n- ${outline}\n- ${chapter_outline}\n- ${background}\n- ${characters}\n- ${relationships}\n- ${plot}\n- ${style}"]
    end
    
    subgraph "Generated Prompt"
        FinalPrompt["Complete prompt with\nall variables replaced"]
    end
    
    Background -->|"replaces ${background}"| FinalPrompt
    Characters -->|"replaces ${characters}"| FinalPrompt
    Relationships -->|"replaces ${relationships}"| FinalPrompt
    Plot -->|"replaces ${plot}"| FinalPrompt
    Style -->|"replaces ${style}"| FinalPrompt
    Outline -->|"replaces ${outline}"| FinalPrompt
    ChapterOutline -->|"replaces ${chapter_outline}"| FinalPrompt
    
    PromptText --> FinalPrompt
    Variables --> FinalPrompt
```

Sources: [templates/index.html:605-616]()

## Content Generation in the UI

Within the user interface, content generation is accessed through the chapter sections. Each chapter has a dedicated content area with controls for generation and optimization:

```mermaid
flowchart TD
    subgraph "Chapter Container"
        ChapterHeader["Chapter Header\n(Collapsible section)"]
        
        subgraph "Chapter Content Panel"
            OutlineSection["Chapter Outline Section\n- Outline textarea\n- Reset/Copy buttons"]
            
            ContentSection["Chapter Content Section\n- Content textarea\n- Generation buttons"]
        end
    end
    
    subgraph "Content Generation Controls"
        GenerateBtn["Generate Content button\nInitiates content creation"]
        RegenerateBtn["Rewrite Content button\nCreates alternative version"]
        ResetBtn["Reset Content button\nClears current content"]
    end
    
    subgraph "Right-Click Optimization"
        SelectText["Text Selection\nUser highlights text"]
        ContextMenu["Context Menu\nShows optimization options"]
        PreviewModal["Preview Modal\nShows optimized text"]
        ApplyBtn["Apply button\nReplaces selected text"]
    end
    
    ChapterHeader -->|"expands to show"| OutlineSection
    ChapterHeader -->|"expands to show"| ContentSection
    
    ContentSection -->|"contains"| GenerateBtn
    ContentSection -->|"contains"| RegenerateBtn
    ContentSection -->|"contains"| ResetBtn
    
    ContentSection -->|"right-click on"| SelectText
    SelectText -->|"displays"| ContextMenu
    ContextMenu -->|"selected option shows"| PreviewModal
    PreviewModal -->|"contains"| ApplyBtn
```

Sources: [templates/index.html:656-686](), [templates/index.html:790-906]()

## Integration with Other System Components

Content generation is integrated with the overall novel creation workflow and depends on several other system components:

1. **Variable System** - Provides context substitution in prompts (see [Variable System](#4.1))
2. **Prompt Management** - Offers templates and customization for content generation (see [Prompt Management System](#4))
3. **Right-Click Menu System** - Enables content optimization (see [Right-Click Menu System](#6))

The content generation process fits into the broader novel creation workflow as the final step in transforming creative concepts into polished narrative text.

Sources: [README.md:147-176]()

---

# Page: Right-Click Menu System

# Right-Click Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- static/fix.js
- templates/index.html

</details>



The Right-Click Menu System provides context-sensitive optimization options for writers throughout the novel creation process. This system enables users to select text in various areas of the application and access AI-powered enhancement tools through a customizable right-click menu. Each writing context (outline, chapter, and content) has its own specialized set of optimization options that help improve quality and coherence.

For information about overall AI integration, see [Backend System](#3), and for details about prompt management, see [Prompt Management System](#4).

## System Overview

The Right-Click Menu System consists of three primary components:

1. **Menu Configuration**: JSON-based configurations that define available actions for each context
2. **Context Menu Interface**: The UI element that appears on right-click with text selection
3. **Action Processing**: Handling menu selections, generating AI responses, and applying changes

```mermaid
flowchart TB
    subgraph "User Actions"
        TextSelection["Text Selection"]
        RightClick["Right-Click Event"]
        SelectMenuItem["Select Menu Item"]
        PreviewResponse["Preview AI Response"]
        ApplyChanges["Apply or Cancel Changes"]
    end

    subgraph "System Components"
        MenuConfig["Menu Configuration"]
        ContextMenu["Context Menu"]
        AIActionHandler["AI Action Handler"]
        PreviewModal["Preview Modal"]
    end

    subgraph "External Systems"
        AIBackend["AI Backend (/gen endpoint)"]
        StateStorage["Local Storage"]
    end

    TextSelection --> RightClick
    RightClick --> ContextMenu
    MenuConfig --> ContextMenu
    SelectMenuItem --> AIActionHandler
    AIActionHandler --> AIBackend
    AIBackend --> PreviewModal
    PreviewModal --> PreviewResponse
    PreviewResponse --> ApplyChanges
    ApplyChanges --> StateStorage

    class MenuConfig,ContextMenu,AIActionHandler,PreviewModal primary
```

Sources: [templates/index.html:361-369](), [templates/index.html:788-893]()

## Menu Configuration System

The Right-Click Menu System uses three separate JSON configurations for different writing contexts. Each configuration defines a set of menu items that appear when users right-click on selected text in specific areas.

### Configuration Structure

Each menu configuration follows this JSON structure:

```
{
    "menu": [
        {
            "name": "Menu Item Name",
            "prompt": "AI prompt template with ${variables}"
        },
        ...
    ]
}
```

The menu items appear in the order defined, and each item includes:
- A `name` displayed in the context menu
- A `prompt` template that supports variable substitution to communicate with the AI

### Context-Specific Menus

The system defines three separate menu configurations for different writing contexts:

| Context | Element ID | Purpose |
|---------|------------|---------|
| Outline | `outline-menu-config` | Optimize story structure and major plot elements |
| Chapter | `chapter-menu-config` | Enhance chapter-level narrative and scene planning |
| Content | `content-menu-config` | Improve prose quality, dialogue, and descriptions |

Each context has different optimization options tailored to that specific level of writing.

Sources: [templates/index.html:197-313]()

## Menu Configuration Details

### Outline Menu Options

The outline menu provides tools for improving the overall story structure:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate outline quality (100-point scale) | `${selected_text}`, `${background}` |
| 深化冲突 (Deepen Conflict) | Enhance dramatic tension | `${background}`, `${characters}`, `${selected_text}` |
| 增加伏笔 (Add Foreshadowing) | Create subtle plot hints | `${plot}`, `${selected_text}` |
| 完善人物动机 (Improve Character Motivations) | Strengthen character reasoning | `${characters}`, `${relationships}`, `${selected_text}` |
| 强化感情线 (Strengthen Emotional Arcs) | Enhance relationship development | `${relationships}`, `${selected_text}` |
| 优化节奏 (Optimize Pacing) | Balance story rhythm | `${selected_text}` |
| 扩充细节 (Expand Details) | Add rich world-building elements | `${background}`, `${selected_text}` |
| 提升高潮 (Enhance Climax) | Make pivotal moments more impactful | `${selected_text}` |

### Chapter Menu Options

The chapter menu focuses on improving individual chapter structure:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate chapter quality | `${selected_text}`, `${outline}` |
| 深化情节 (Deepen Plot) | Enhance chapter events | `${outline}`, `${relationships}`, `${selected_text}` |
| 强化冲突 (Strengthen Conflict) | Create more dramatic tension | `${characters}`, `${selected_text}` |
| 优化结构 (Optimize Structure) | Improve chapter organization | `${selected_text}` |
| 增加细节 (Add Details) | Enhance scene descriptions | `${background}`, `${selected_text}` |
| 完善对话 (Improve Dialogue) | Make conversations more natural | `${relationships}`, `${selected_text}` |
| 设置伏笔 (Set Foreshadowing) | Add subtle hints for future events | `${plot}`, `${selected_text}` |
| 强化感情 (Strengthen Emotions) | Enhance emotional impact | `${relationships}`, `${selected_text}` |

### Content Menu Options

The content menu provides tools for improving prose quality:

| Option | Purpose | Prompt Variables Used |
|--------|---------|------------------------|
| AI评分 (AI Scoring) | Evaluate writing quality | `${selected_text}`, `${style}` |
| 优化文笔 (Optimize Writing) | Improve prose quality | `${style}`, `${selected_text}` |
| 扩写对话 (Expand Dialogue) | Enhance conversations | `${characters}`, `${relationships}`, `${selected_text}` |
| 强化情感 (Strengthen Emotions) | Make emotions more vivid | `${relationships}`, `${selected_text}` |
| 添加细节 (Add Details) | Enhance sensory descriptions | `${background}`, `${selected_text}` |
| 改写视角 (Rewrite Perspective) | Change narrative viewpoint | `${selected_text}` |
| 去除说教 (Remove Exposition) | Make text more natural | `${selected_text}` |
| 润色升华 (Polish and Elevate) | Improve literary quality | `${plot}`, `${selected_text}` |

Sources: [templates/index.html:200-236](), [templates/index.html:238-274](), [templates/index.html:276-312]()

## Technical Implementation

### Right-Click Event Handling

The right-click menu system is initialized by binding context menu events to the appropriate text areas:

```mermaid
sequenceDiagram
    participant User
    participant DOM as "DOM Elements"
    participant EventHandlers as "Event Handlers"
    participant UIComponents as "UI Components"
    participant AI as "AI Backend"
    
    User->>DOM: Right-click on text with selection
    DOM->>EventHandlers: Trigger contextmenu event
    EventHandlers->>DOM: preventDefault() (block browser menu)
    EventHandlers->>UIComponents: Call showContextMenu()
    UIComponents->>DOM: Position and display context menu
    User->>UIComponents: Click menu item
    UIComponents->>EventHandlers: Trigger handleContextMenuAction()
    EventHandlers->>UIComponents: Show preview modal with loading message
    EventHandlers->>AI: Send request to /gen endpoint
    AI-->>EventHandlers: Stream response
    EventHandlers-->>UIComponents: Update preview content
    User->>UIComponents: Click "Apply" or "Cancel"
    alt Apply Changes
        UIComponents->>DOM: Replace selected text with AI response
    else Cancel
        UIComponents->>DOM: Close preview modal
    end
```

Sources: [templates/index.html:1006-1074]()

### Menu Display Logic

When a user right-clicks with text selected, the system:

1. Prevents default browser context menu
2. Captures the selected text and target element
3. Parses the appropriate menu configuration
4. Creates and positions menu items
5. Sets up event listeners for menu interactions

The `showContextMenu` function handles these operations:

```javascript
function showContextMenu(e, config, target) {
    selectedText = window.getSelection().toString();
    if (!selectedText) return;
    
    currentTarget = target;
    const menu = $('#context-menu');
    menu.empty();
    
    // Parse menu configuration and create menu items
    // Position the menu at mouse location
    // Setup event handlers for menu items
}
```

Sources: [templates/index.html:790-830](), [templates/index.html:1039-1074]()

### AI Action Processing

When a menu item is selected, the system:

1. Constructs an AI prompt using the menu item's template
2. Substitutes variables in the prompt with actual content
3. Sends the prompt to the backend via the `/gen` endpoint
4. Streams the AI response to a preview modal
5. Allows the user to apply or cancel the changes

```mermaid
flowchart LR
    subgraph "Menu Action Processing"
        direction TB
        MenuItemClick["Menu Item Click"] --> PromptConstruction["Prompt Construction"]
        PromptConstruction --> VariableSubstitution["Variable Substitution"]
        VariableSubstitution --> AIRequest["AI Request"]
        AIRequest --> ResponseStreaming["Response Streaming"]
        ResponseStreaming --> PreviewDisplay["Preview Display"]
    end
    
    subgraph "User Decision"
        direction TB
        PreviewDisplay --> ApplyChanges["Apply Changes"]
        PreviewDisplay --> Cancel["Cancel"]
    end
    
    subgraph "Text Replacement"
        ApplyChanges --> ReplaceSelectedText["Replace Selected Text"]
        ReplaceSelectedText --> SaveState["Save State"]
    end
    
    Cancel --> ClosePreview["Close Preview"]
```

Sources: [templates/index.html:852-891](), [templates/index.html:894-900]()

## Variable Substitution System

A key feature of the Right-Click Menu System is its ability to include contextual information in AI prompts through variable substitution. The system replaces variables in the prompt templates with actual content from the writing interface.

### Supported Variables

| Variable | Source | Description |
|----------|--------|-------------|
| `${selected_text}` | User selection | The text selected by the user |
| `${background}` | Background textarea | Novel's background setting |
| `${characters}` | Characters textarea | Character descriptions |
| `${relationships}` | Relationships textarea | Character relationship details |
| `${plot}` | Plot textarea | Core story elements |
| `${style}` | Style textarea | Writing style preferences |
| `${outline}` | Outline textarea | Overall novel outline |

### Implementation

The variable substitution occurs in the `handleContextMenuAction` function:

```javascript
let prompt = item.prompt
    .replace('${selected_text}', selectedText)
    .replace('${background}', $('#background').val())
    .replace('${characters}', $('#characters').val())
    .replace('${relationships}', $('#relationships').val())
    .replace('${plot}', $('#plot').val())
    .replace('${style}', $('#style').val())
    .replace('${outline}', $('#outline').val());
```

This enriches the AI prompt with relevant context from the entire novel project, enabling more targeted and effective optimization suggestions.

Sources: [templates/index.html:860-867]()

## Preview System

The preview system allows users to evaluate AI-generated improvements before applying them:

1. The preview modal displays the AI response in real-time as it streams in
2. Users can see exactly how the selected text will change if applied
3. Apply and Cancel buttons provide clear options for proceeding

### Preview Modal Structure

```html
<div id="preview-modal" class="preview-modal">
    <h3>预览</h3>
    <div id="preview-content"></div>
    <div class="chapter-buttons">
        <button onclick="applyChanges()">应用</button>
        <button onclick="closePreview()">取消</button>
    </div>
</div>
```

### Applying Changes

When the user chooses to apply changes, the `applyChanges` function replaces the selected text with the AI-generated content:

```javascript
function applyChanges() {
    const previewContent = $('#preview-content').text();
    const newContent = currentTarget.value.replace(selectedText, previewContent);
    currentTarget.value = newContent;
    closePreview();
    saveState();
}
```

Sources: [templates/index.html:362-369](), [templates/index.html:894-900]()

## System Integration

The Right-Click Menu System integrates with several other components of the application:

### Backend Communication

The system communicates with the AI backend through the `/gen` endpoint, sending prompts and receiving streamed responses. This uses the same endpoint as other generation features, maintaining consistency across the application.

### State Management

After applying changes, the system calls `saveState()` to persist the updated content to localStorage, ensuring changes are not lost if the page is refreshed or closed.

### Event Binding

The system registers event handlers for right-click events on text areas across the interface:

```javascript
// For the main outline
$('#outline').on('contextmenu', function(e) {
    showContextMenu(e, $('#outline-menu-config').val(), this);
});

// For chapter outlines
$(document).on('contextmenu', '.chapter-outline', function(e) {
    showContextMenu(e, $('#chapter-menu-config').val(), this);
});

// For chapter content
$(document).on('contextmenu', '.chapter-content-text', function(e) {
    showContextMenu(e, $('#content-menu-config').val(), this);
});
```

This event binding occurs during page initialization and after adding new chapters to ensure all text areas have the right-click functionality.

Sources: [templates/index.html:919-921](), [templates/index.html:1006-1024]()

## Customizing the Right-Click Menu

Users can customize the right-click menu options by modifying the JSON configurations in the "Right-Click Menu Configuration" section of the settings panel. This allows for:

1. Adding new optimization options
2. Modifying existing prompts
3. Reordering menu items
4. Customizing prompts to match specific writing styles or needs

To add a new menu item, users simply need to add a new object to the appropriate menu configuration:

```json
{
    "name": "New Option Name",
    "prompt": "Custom prompt with ${variables}"
}
```

Any changes to the menu configurations are automatically saved to localStorage and will persist across sessions.

Sources: [templates/index.html:198-313]()

## Summary

The Right-Click Menu System is a powerful tool that enables writers to leverage AI for targeted content optimization at various stages of the novel writing process. By providing context-sensitive options through an intuitive right-click interface, the system makes it easy to enhance outlines, chapters, and prose content without disrupting the creative flow.

The system's key strengths include:
- Context-aware optimization options
- Live preview of AI suggestions
- Variable substitution for contextually relevant AI responses
- Customizable menu configurations
- Seamless integration with the rest of the application

This combination of features makes the Right-Click Menu System a central component of the AI Novel Writing Assistant's content enhancement capabilities.

---

# Page: Enhancement Tools

# Enhancement Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This page provides an overview of the enhancement tools in the AI Novel Writing Assistant. These tools extend the core functionality of the system, providing additional features that improve the novel writing experience. For detailed information on specific tools, see their dedicated pages: [Book Splitter](#7.1), [Prompt Editor](#7.2), [Mind Map Editor](#7.3), [Book Info Generator](#7.4), and [AI Optimizer](#7.5).

## Overview and Architecture

The enhancement tools are supplementary components that integrate with the core novel writing system to provide specialized functionality. They augment the primary writing workflow while maintaining a cohesive user experience.

### Enhancement Tools Integration Diagram

```mermaid
flowchart TD
    subgraph "Core System"
        PromptMgmt["Prompt Management System"]
        NovelStruct["Novel Structure Management"]
        ContentGen["Content Generation"]
        Backend["Flask Backend"]
    end

    subgraph "Enhancement Tools"
        ThemeSwitcher["Theme Switcher"]
        BookSplitter["Book Splitter"]
        ModeShortcuts["UI Mode & Shortcuts"]
        MindMap["Mind Map Editor"]
        KnowledgeBase["Knowledge Base"]
        PromptEditor["Prompt Editor"]
        BookInfo["Book Info Generator"]
    end

    User(["User"]) <--> UI["Web Interface"]
    UI <--> Backend
    UI <--> ThemeSwitcher
    UI <--> BookSplitter
    UI <--> ModeShortcuts
    UI <--> MindMap
    UI <--> KnowledgeBase
    UI <--> PromptEditor
    UI <--> BookInfo

    ThemeSwitcher -- "UI Appearance" --> UI
    ModeShortcuts -- "Interface Configuration" --> UI
    
    MindMap -- "Visual Structure Creation" --> NovelStruct
    BookInfo -- "Title & Summary Generation" --> NovelStruct
    
    PromptEditor -- "Prompt Preview & Editing" --> PromptMgmt
    KnowledgeBase -- "Reference Data" --> PromptMgmt
    
    BookSplitter -- "Text Analysis & Processing" --> ContentGen
```

Sources: README.md

## Key Enhancement Tools Overview

The system includes several enhancement tools that serve different purposes in the novel writing process:

| Tool | Purpose | Key Features |
|------|---------|--------------|
| Theme Switcher | Customize UI appearance | Light/dark themes, eye protection mode, custom colors |
| Book Splitter | Divide and analyze text | Split by sentence, paragraph, character count; preview |
| UI Mode & Shortcuts | Simplify interface and speed workflow | Professional/simple modes, keyboard shortcuts (Shift+L) |
| Mind Map Editor | Visual outline creation | Draggable mind map for outline/chapter generation |
| Knowledge Base | Store reference information | JSON storage, long text memory support |
| Prompt Editor | Review and modify prompts | Preview and edit all prompts before submission |
| Book Info Generator | Create book metadata | AI-powered title and summary generation |

Sources: README.md (lines 220-235)

## Enhancement Tools Data Flow

This diagram illustrates how data flows between enhancement tools and the core system:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web Interface"
    participant Tools as "Enhancement Tools"
    participant Core as "Core System"
    participant AI as "AI API (DeepSeek)"

    User->>UI: Access enhancement tool
    
    alt Theme Switcher
        User->>Tools: Change theme setting
        Tools->>UI: Update CSS variables
        UI->>Tools: Store preference in localStorage
    else Book Splitter
        User->>Tools: Input text & splitting parameters
        Tools->>Core: Process text chunks
        Core->>AI: Submit for analysis/improvement
        AI->>Core: Return processed text
        Core->>Tools: Display results
        Tools->>User: Show split preview
    else Mind Map Editor
        User->>Tools: Create/modify mind map nodes
        Tools->>Core: Generate novel structure
        Core->>UI: Update outline/chapters
    else Knowledge Base
        User->>Tools: Add/edit knowledge entries
        Tools->>Core: Store in knowledge database
        Core->>Core: Include in prompt context
    else Prompt Editor
        User->>Tools: Modify prompt templates
        Tools->>Core: Update prompt system
        Core->>AI: Use in content generation
    else Book Info Generator
        User->>Tools: Request title/summary
        Tools->>Core: Prepare specialized prompt
        Core->>AI: Submit generation request
        AI->>Core: Return generated metadata
        Core->>Tools: Display results
        Tools->>User: Show title/summary options
    end
```

Sources: README.md

## Detailed Tool Descriptions

### Theme Switcher

The Theme Switcher allows customization of the application's appearance to match user preferences and improve readability during long writing sessions.

**Features:**
- Toggle between light and dark themes
- Eye protection mode with reduced blue light
- Custom theme color selection
- Automatic preference saving using localStorage

Sources: README.md (lines 230-234)

### Book Splitter

The Book Splitter tool provides intelligent text processing capabilities for analyzing and dividing existing content.

**Features:**
- Smart text segmentation by sentence, paragraph, or character count
- Preview functionality showing segment boundaries
- AI-powered analysis of text structure
- Support for batch processing of large documents

The tool is particularly useful for analyzing existing novels or breaking down large sections of generated content for further refinement.

Sources: README.md (lines 122-126)

### UI Mode & Shortcuts

This enhancement provides interface customization and workflow acceleration through different UI modes and keyboard shortcuts.

**Features:**
- Professional mode with all features visible
- Simple mode with reduced interface complexity
- Shift+L shortcut for quick access to frequently used terms
- Customizable keyboard shortcuts for common operations

The Shift+L functionality is especially useful for accessing predefined terms or phrases without interrupting the writing flow.

Sources: README.md (lines 13-14, 228)

### Mind Map Editor

The Mind Map Editor offers a visual approach to novel planning and outlining through an interactive node-based interface.

**Features:**
- Draggable mind map nodes for visual organization
- Hierarchical structure representation
- Direct generation of outlines and chapters from mind map
- Integration with the prompt system for AI-powered expansion

This tool provides an alternative to text-based outlining, making it easier to visualize complex story structures and relationships.

Sources: README.md (lines 8, 118-120)

### Knowledge Base

The Knowledge Base serves as a structured repository for story-related information that can be referenced throughout the writing process.

**Features:**
- JSON-based storage of reference information
- Support for long-text memory across chapters
- Integration with the prompt variable system
- Easy access during any stage of writing

The Knowledge Base helps maintain consistency across complex stories by providing a centralized location for world-building details, character information, and plot elements.

Sources: README.md (lines 10, 23-24)

### Prompt Editor

The Prompt Editor allows fine-grained control over the AI prompting system through template preview and modification.

**Features:**
- Preview of all prompts before submission to AI
- Template editing capabilities
- Integration with variable substitution system
- Version management for prompt templates

The editor gives users visibility into exactly what instructions are being sent to the AI model, allowing for better control and customization of the generation process.

Sources: README.md (lines 130-132)

### Book Info Generator

The Book Info Generator creates professional titles and summaries using AI assistance.

**Features:**
- Intelligent title generation based on novel content
- Summary/blurb creation that captures key selling points
- Multiple options to choose from
- Integration with novel metadata

This tool helps authors market their work by creating compelling book descriptions without requiring specialized copywriting skills.

Sources: README.md (lines 138-142)

## Technical Implementation Details

### Storage and Data Persistence

Enhancement tools store their data primarily using browser localStorage, with key prefixes that identify the specific tool:

```mermaid
graph TD
    subgraph "localStorage Keys"
        themePrefs["theme_preferences"]
        splitterSettings["splitter_settings"]
        uiMode["ui_mode"]
        mindMapData["mind_map_data"]
        knowledgeBase["knowledge_base"]
        promptTemplates["prompt_templates"]
        bookInfoHistory["book_info_history"]
    end

    subgraph "Core System Storage"
        novelData["novel_data"]
        configSettings["config_settings"]
    end

    themePrefs --> UI["UI Rendering"]
    splitterSettings --> BookSplitter["Book Splitter Tool"]
    uiMode --> UI
    mindMapData --> MindMap["Mind Map Editor"]
    knowledgeBase --> PromptSystem["Prompt System"]
    promptTemplates --> PromptSystem
    bookInfoHistory --> MetadataSystem["Metadata System"]
    
    novelData --> ContentSystem["Content Management"]
    configSettings --> SystemConfig["System Configuration"]
```

Sources: README.md (lines 236-240)

### User Workflow Integration

The enhancement tools are designed to integrate smoothly into different stages of the novel writing workflow:

```mermaid
flowchart TD
    Start([Start]) --> Settings["Configure Settings"]
    Settings --> CreateNovel["Create Novel"]
    CreateNovel --> GenerateMetadata["Generate Title/Summary"]
    GenerateMetadata --> CreateOutline["Create Outline"]
    CreateOutline --> CreateChapters["Create Chapters"]
    CreateChapters --> WriteContent["Write Content"]
    WriteContent --> Optimize["Optimize Content"]
    Optimize --> Export["Export Novel"]
    
    ThemeSwitcher["Theme Switcher"] -..-> Settings
    UIMode["UI Mode & Shortcuts"] -..-> Settings
    
    BookInfo["Book Info Generator"] -..-> GenerateMetadata
    
    MindMap["Mind Map Editor"] -..-> CreateOutline
    
    KBase["Knowledge Base"] -..-> CreateOutline
    KBase -..-> CreateChapters
    KBase -..-> WriteContent
    
    PromptEd["Prompt Editor"] -..-> CreateOutline
    PromptEd -..-> CreateChapters
    PromptEd -..-> WriteContent
    
    BookSplit["Book Splitter"] -..-> Optimize
```

Sources: README.md (lines 242-262)

## Best Practices for Enhancement Tools

To maximize the effectiveness of the enhancement tools:

1. **Configure the Knowledge Base** before starting a new novel to ensure consistent reference information is available throughout the writing process.

2. **Customize the UI mode** based on your experience level - professional mode for advanced users, simple mode for beginners.

3. **Use the Mind Map Editor** for initial brainstorming before moving to more structured outline creation.

4. **Configure keyboard shortcuts** (especially Shift+L) for frequently used terms to accelerate writing.

5. **Preview and customize prompts** via the Prompt Editor before generating critical content.

6. **Use the Book Splitter** to analyze existing novels in your genre to understand structural patterns.

7. **Generate multiple title and summary options** with the Book Info Generator and select the most compelling ones.

Sources: README.md

## Conclusion

The enhancement tools significantly extend the capabilities of the AI Novel Writing Assistant, providing specialized functionality for different aspects of the novel creation process. By leveraging these tools, authors can customize their experience, streamline their workflow, and produce higher quality content more efficiently.

For detailed information on specific enhancement tools, see their dedicated pages: [Book Splitter](#7.1), [Prompt Editor](#7.2), [Mind Map Editor](#7.3), [Book Info Generator](#7.4), and [AI Optimizer](#7.5).

Sources: README.md

---

# Page: Book Splitter

# Book Splitter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/book-splitter.js

</details>



The Book Splitter is a specialized tool within the AI Novel Writing Assistant that allows users to split text files (books) into chapters and generate AI-powered analysis for each chapter. This feature helps writers understand the structure and content of existing books, which can inform their own writing process.

## Purpose and Functionality

The Book Splitter serves several key purposes:

- Split large text files into identifiable chapters based on pattern matching
- Provide detailed AI analysis of each chapter's content
- Organize and store chapter analyses for reference
- Export analysis data for external use

Sources: [static/book-splitter.js:4-46]()

## System Architecture

The Book Splitter is implemented as a standalone module that integrates with the main application while maintaining its own interface and state management.

```mermaid
classDiagram
    class "BookSplitter" {
        +CONFIG
        +state
        +chapters[]
        +splitPattern
        +constructor()
        +createFloatingBall()
        +createModal()
        +splitBook()
        +analyzeChapter()
        +analyzeAllChapters()
        +saveToStorage()
    }
    
    class "UI Components" {
        +FloatingBall
        +Modal
        +ChapterElements
        +StatusMessages
    }
    
    class "Storage System" {
        +localStorage
        +STORAGE_KEY
        +saveToStorage()
        +initializeFromStorage()
    }
    
    class "File Handling" {
        +readFileWithEncoding()
        +tryReadFileWithEncodings()
    }
    
    class "AI Integration" {
        +makeRequest()
        +analyzeChapter()
    }
    
    "BookSplitter" --> "UI Components" : creates and manages
    "BookSplitter" --> "Storage System" : uses for persistence
    "BookSplitter" --> "File Handling" : processes input files
    "BookSplitter" --> "AI Integration" : sends analysis requests
```

Sources: [static/book-splitter.js:3-46](), [static/book-splitter.js:824-883](), [static/book-splitter.js:415-474](), [static/book-splitter.js:588-651]()

## User Workflow

The following sequence diagram illustrates the typical user workflow when using the Book Splitter:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "FloatingBall" as Ball
    participant "BookSplitter" as BS
    participant "Modal" as Modal
    participant "FileSystem" as FS
    participant "AI API" as API
    
    User->>Ball: Clicks floating ball
    Ball->>Modal: Opens modal dialog
    User->>Modal: Selects text file
    Modal->>BS: Triggers file import
    BS->>FS: Reads file with encoding
    FS-->>BS: Returns file content
    BS->>BS: Splits content into chapters
    BS-->>Modal: Updates chapter list
    
    User->>Modal: Clicks "Analyze Chapter" or "Analyze All"
    BS->>API: Sends chapter content with prompt
    API-->>BS: Streams analysis response
    BS->>Modal: Updates chapter analysis
    BS->>BS: saveToStorage()
    
    User->>Modal: Clicks "Export Data"
    BS->>User: Downloads JSON file
```

Sources: [static/book-splitter.js:885-986](), [static/book-splitter.js:588-651](), [static/book-splitter.js:654-677](), [static/book-splitter.js:710-735]()

## Core Components

### 1. User Interface

The Book Splitter interface consists of two main components:

1. **Floating Ball**: A draggable button that triggers the Book Splitter modal
2. **Modal Dialog**: Contains all controls and displays for the Book Splitter functionality

#### Floating Ball
- Positioned at the right side of the screen
- Draggable to any position
- When clicked, opens the Book Splitter modal

Sources: [static/book-splitter.js:48-73](), [static/book-splitter.js:782-822]()

#### Modal Dialog
Contains the following elements:
- File import controls (file input and encoding selection)
- Action buttons (Split, Analyze All, Export, Clear)
- Analysis prompt editor
- Chapter list display
- Progress indicators

Sources: [static/book-splitter.js:75-118]()

### 2. Chapter Detection System

The Book Splitter uses a sophisticated regular expression pattern to identify chapter boundaries in the text. This pattern recognizes various chapter heading formats commonly found in different types of books.

```
RegExp pattern: '(?:^|\\n)(?:.*第[0-9一二三四五六七八九十百千万零]+[章节]\\s*[:：]?.*|章节[0-9]+.*|###第[0-9一二三四五六七八九十百千万零]+章.*###|.*第[0-9一二三四五六七八九十百千万零]+章.*|章节[一二三四五六七八九十百千万零]+.*)'
```

This pattern can detect chapter headings in formats like:
- 第一章: 标题
- 章节1: 标题
- ###第1章 标题###
- 第1章 标题
- 章节一: 标题

Sources: [static/book-splitter.js:29-39](), [static/book-splitter.js:475-529]()

### 3. Chapter Analysis System

The chapter analysis functionality sends chapter content to the AI backend for detailed analysis based on a customizable prompt.

#### Default Analysis Prompt
The system comes with a default prompt that guides the AI to analyze:
1. Chapter summary
2. Character analysis
3. Plot analysis
4. Theme discussion
5. Writing technique analysis

Sources: [static/book-splitter.js:385-412](), [static/book-splitter.js:588-651]()

### 4. Data Storage and Management

The Book Splitter implements a persistent storage system using browser localStorage to save:
- Chapter content and analysis
- Custom analysis prompts
- Processing state

This allows users to close the browser and return to their work later.

Sources: [static/book-splitter.js:824-883](), [static/book-splitter.js:8]()

## Technical Implementation Details

### Chapter Data Structure

Each chapter in the system is represented by an object with the following properties:

| Property | Type | Description |
|----------|------|-------------|
| id | String | Unique identifier for the chapter (e.g., "chapter-0") |
| title | String | Chapter title extracted from the text |
| content | String | Full content of the chapter |
| analysis | String | AI-generated analysis of the chapter |
| status | String | Current status ("pending", "processing", "success", or "error") |

Sources: [static/book-splitter.js:509-515]()

### File Processing

The Book Splitter supports multiple text encodings to accommodate different file formats:
- UTF-8 (default)
- GBK
- GB2312
- BIG5

If the selected encoding fails, the system automatically tries other encodings until it successfully reads the file.

Sources: [static/book-splitter.js:9](), [static/book-splitter.js:415-474]()

### AI Integration

The system sends analysis requests to the backend using the following process:

1. Constructs a prompt combining chapter content and the analysis template
2. Sends a POST request to the `/gen` endpoint
3. Processes the streaming response as it arrives
4. Updates the UI with the analysis content in real-time

Sources: [static/book-splitter.js:588-651](), [static/book-splitter.js:679-691]()

## Data Flow Diagram

```mermaid
flowchart TD
    subgraph "Input Processing"
        A["importFile()"] --> B["tryReadFileWithEncodings()"]
        B --> C["splitBook()"]
    end
    
    subgraph "Chapter Management"
        C --> D["createChapterElement()"]
        D --> E["chapters[] array"]
    end
    
    subgraph "Analysis System"
        F["analyzeChapter()"] --> G["makeRequest('/gen')"]
        G --> H["Process stream response"]
        H --> I["Update chapter.analysis"]
    end
    
    subgraph "Persistence"
        E --> J["saveToStorage()"]
        I --> J
        J --> K["localStorage"]
        K --> L["initializeFromStorage()"]
        L --> E
    end
    
    subgraph "Export System"
        E --> M["exportData()"]
        M --> N["Download JSON"]
    end
    
    C --> F
```

Sources: [static/book-splitter.js:446-529](), [static/book-splitter.js:588-651](), [static/book-splitter.js:824-883](), [static/book-splitter.js:710-735]()

## User Interface Components

The Book Splitter interface consists of several key components designed for optimal user experience:

### Progress Tracking

The interface includes a progress bar and status indicators that:
- Display the percentage of chapters processed
- Show counts of pending and completed chapters
- Provide real-time status updates during processing

Sources: [static/book-splitter.js:81-87](), [static/book-splitter.js:693-709]()

### Chapter Display

Each chapter is represented in the UI as a collapsible panel that contains:
- Chapter title
- Status indicator (pending, processing, success, error)
- Chapter content (in a readonly textarea)
- Analysis controls
- Analysis content (when available)

Sources: [static/book-splitter.js:531-569]()

### Status Notifications

The system provides temporary status notifications for various events:
- File reading success/failure
- Analysis completion
- Data export
- Error conditions

These notifications appear in the bottom-right corner and automatically disappear after a few seconds.

Sources: [static/book-splitter.js:768-780]()

## Usage Example

A typical usage flow for the Book Splitter might be:

1. Click the floating "拆书" button to open the Book Splitter modal
2. Select a text file (.txt) using the "导入文本" button
3. Choose the appropriate text encoding (UTF-8, GBK, etc.)
4. Wait for the book to be split into chapters
5. Choose to analyze individual chapters or click "全部拆书" to analyze all chapters
6. Review the AI-generated analysis for each chapter
7. Optionally customize the analysis prompt for different analytical perspectives
8. Export the complete analysis data as a JSON file for reference

Sources: [static/book-splitter.js:885-986]()

## Integration with the Overall System

The Book Splitter is an enhancement tool within the larger AI Novel Writing Assistant ecosystem. It provides valuable analytical capabilities that complement the system's content generation features. While it operates as a somewhat standalone module, it leverages the same AI backend that powers the main application's generation capabilities.

Unlike other components that focus on generating new content, the Book Splitter is designed for analyzing existing content, making it a valuable tool for research and learning about novel structure and techniques.

---

# Page: Prompt Editor

# Prompt Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/knowledge-base.js
- static/prompt-editor.js

</details>



The Prompt Editor is a specialized component that allows users to inspect and modify AI prompts before they are sent to the generation engine. This tool provides transparency into the prompt construction process and enables fine-tuning of prompts to achieve better results from the AI. For information about managing knowledge that can be included in prompts, see [Knowledge Base](#4.2).

## Overview

```mermaid
flowchart TD
    User(["User"]) -->|"Triggers content generation"| WebUI["Web Interface"]
    WebUI -->|"Intercepts generation request"| PromptEditor["Prompt Editor"]
    PromptEditor -->|"Shows prompt for editing"| User
    User -->|"Edits prompt"| PromptEditor
    PromptEditor -->|"Sends modified prompt"| Backend["Flask Backend"]
    Backend -->|"Forwards to AI"| DeepSeekAPI["DeepSeek API"]
    DeepSeekAPI -->|"Returns generated text"| Backend
    Backend -->|"Streams response"| WebUI
    WebUI -->|"Displays content"| User
```

Sources: [static/prompt-editor.js:318-377]()

## Implementation

The Prompt Editor is implemented as a static JavaScript class that:
1. Intercepts standard generation workflows
2. Shows a modal dialog for prompt inspection and editing
3. Handles variable substitution
4. Sends edited prompts to the AI generation endpoint

```mermaid
classDiagram
    class PromptEditor {
        +static currentTarget
        +static currentOperation
        +static selectedText
        +static modal
        +static initialized
        +static editorHtml
        +static editorStyles
        +static init()
        +static bindTextAreaContextMenu()
        +static bindEventHandlers()
        +static getVariableValues()
        +static show(operationType, promptTemplate, hasSelectedText)
        +static sendToGen()
        +static close()
    }
```

Sources: [static/prompt-editor.js:3-9](), [static/prompt-editor.js:162-179]()

## User Interface

When triggered, the Prompt Editor displays a modal dialog with the following components:

```mermaid
flowchart TD
    PromptEditorModal["Prompt Editor Modal"] --> EditorHeader["Editor Header"]
    PromptEditorModal --> EditorBody["Editor Body"]
    PromptEditorModal --> EditorFooter["Editor Footer"]
    
    EditorHeader --> HeaderTitle["Title: 'Edit Prompt'"]
    EditorHeader --> CloseButton["Close Button"]
    
    EditorBody --> OperationSection["Operation Type Section"]
    OperationSection --> OperationType["Operation Type Display"]
    
    EditorBody --> SelectedTextSection["Selected Text Section"]
    SelectedTextSection --> OriginalText["Original Selected Text"]
    
    EditorBody --> TemplateSection["Prompt Template Section"]
    TemplateSection --> PromptTemplate["Prompt Template Display"]
    
    EditorBody --> FinalSection["Final Prompt Section"]
    FinalSection --> FinalPrompt["Editable Prompt Textarea"]
    
    EditorFooter --> SendButton["Send to AI Button"]
    EditorFooter --> CancelButton["Cancel Button"]
```

Sources: [static/prompt-editor.js:11-41]()

## Variable Substitution

A key feature of the Prompt Editor is its variable substitution system, which replaces placeholder variables in prompt templates with actual values:

| Variable | Source | Description |
|----------|--------|-------------|
| `${background}` | Background field | Novel background information |
| `${characters}` | Characters field | Character information |
| `${relationships}` | Relationships field | Character relationships |
| `${plot}` | Plot field | Plot information |
| `${style}` | Style field | Writing style preferences |
| `${outline}` | Outline field | Novel outline |
| `${selected_text}` | Selected text | Text selected for operations |
| `${chapter_outline}` | Chapter outline | Specific chapter outline |

Sources: [static/prompt-editor.js:280-290](), [static/prompt-editor.js:306-313]()

## Integration Points

### Initialization

The Prompt Editor is automatically initialized when the page loads:

```javascript
document.addEventListener('DOMContentLoaded', () => PromptEditor.init());
```

Sources: [static/prompt-editor.js:386]()

### Context Menu Integration

The editor integrates with the right-click context menu system, allowing users to select text and perform various operations on it:

```mermaid
flowchart TD
    User(["User"]) -->|"Right-clicks on text"| TextArea["Text Area"]
    TextArea -->|"Shows context menu"| ContextMenu["Context Menu"]
    User -->|"Selects menu item"| ContextMenu
    ContextMenu -->|"Calls handleContextMenuAction"| PromptEditor["Prompt Editor"]
    PromptEditor -->|"Substitutes selected text"| PromptEditor
    PromptEditor -->|"Shows edited prompt"| User
```

Sources: [static/prompt-editor.js:182-228](), [static/prompt-editor.js:233-237]()

### Generation Function Overrides

The Prompt Editor overrides the following generation functions to integrate with the content generation workflow:

| Original Function | Purpose | Operation Type |
|-------------------|---------|---------------|
| `generateOutline` | Create novel outline | outline |
| `regenerateOutline` | Recreate novel outline | outline |
| `generateChaptersFromOutline` | Create chapters from outline | chapters |
| `generateContent` | Create chapter content | content |
| `regenerateContent` | Recreate chapter content | content |

Sources: [static/prompt-editor.js:240-276]()

## Content Generation Process

When a user edits and submits a prompt through the editor:

1. The editor captures the final prompt from the textarea
2. It sends the prompt to the `/gen` endpoint via a POST request
3. It establishes a stream connection to receive the response
4. It identifies the appropriate target element based on the operation type
5. It updates the target element as response chunks arrive
6. Once complete, it saves the application state

Sources: [static/prompt-editor.js:318-377]()

## Technical Implementation Details

### HTML Structure

The editor's HTML structure is defined as a static string and injected into the document body during initialization. The modal includes sections for displaying the operation type, selected text (if applicable), prompt template, and the editable final prompt.

Sources: [static/prompt-editor.js:11-41]()

### CSS Styling

Styles for the editor are defined as a static string and injected into the document head during initialization. The styles define the appearance of the modal, including positioning, colors, and responsive behavior.

Sources: [static/prompt-editor.js:43-159]()

### Event Binding

The editor binds event handlers to intercept standard generation functions and integrates with the context menu system. It also uses a MutationObserver to dynamically bind the context menu to newly added text areas.

Sources: [static/prompt-editor.js:230-238](), [static/prompt-editor.js:204-227]()

## Usage

The Prompt Editor is designed to be transparent to users while providing significant control over the prompt generation process. Users can:

1. Use standard generation buttons, which will now show the Prompt Editor
2. Right-click on text in various fields to access context-specific operations
3. Edit the final prompt directly before sending to the AI
4. Cancel the operation if needed

This tool is particularly useful for:
- Understanding how the system constructs prompts
- Modifying prompts to guide the AI generation in specific directions
- Fixing or enhancing prompts when default generation produces suboptimal results
- Learning effective prompt engineering techniques

---

# Page: Mind Map Editor

# Mind Map Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/mind.js

</details>



The Mind Map Editor is a specialized tool in the AI Novel Writing Assistant that enables writers to visually structure their ideas before generating narrative content. This component allows users to create hierarchical mind maps representing novel outlines or chapter structures, which serve as the basis for AI-generated content.

This document covers the technical implementation and usage of the Mind Map Editor. For information about managing prompts used with the mind maps, see [Prompt Editor](#7.2). For AI-assisted content optimization, see [AI Optimizer](#7.5).

## System Overview

The Mind Map Editor integrates with the main novel writing interface, providing visual mind mapping capabilities that feed into the AI content generation pipeline. It leverages the third-party jsMind library for rendering interactive mind maps while adding novel-specific functionality.

```mermaid
graph TD
    subgraph "User Interface"
        WebInterface["Web Interface"]
        OutlineSection["Outline Section"]
        ChapterSections["Chapter Sections"]
        MindMapEditor["Mind Map Editor"]
    end
    
    subgraph "Mind Map Components"
        JsMindWriter["JsMindWriter Class"]
        JsMindWriterConfig["JsMindWriterConfig Class"]
        jsMind["jsMind Library"]
        LocalStorage["Local Storage"]
    end
    
    subgraph "AI Generation"
        PromptBuilder["Prompt Builder"]
        AIBackend["Flask Backend"]
        DeepSeek["DeepSeek AI API"]
    end
    
    WebInterface --> OutlineSection
    WebInterface --> ChapterSections
    
    OutlineSection --> |"Mind Map button"| MindMapEditor
    ChapterSections --> |"Mind Map button"| MindMapEditor
    
    MindMapEditor --> JsMindWriter
    JsMindWriter --> JsMindWriterConfig
    JsMindWriter --> jsMind
    JsMindWriter <--> LocalStorage
    
    JsMindWriter --> PromptBuilder
    PromptBuilder --> AIBackend
    AIBackend --> DeepSeek
    DeepSeek --> |"Generated content"| WebInterface
```

Sources: [static/mind.js:5-312](), [static/mind.js:321-358]()

## Core Components

The Mind Map Editor consists of two main classes:

1. **JsMindWriterConfig**: A static configuration class containing default settings, templates, and styles
2. **JsMindWriter**: The primary implementation class that handles UI, data management, and interactions

### JsMindWriterConfig

This class stores configuration constants including:

- Default mind map options (theme, layout, direction)
- Default prompt templates for outline and chapter generation
- CSS styles for the editor interface
- HTML templates for the editor component

```mermaid
classDiagram
    class JsMindWriterConfig {
        +static DEBUG: boolean
        +static STORAGE_PREFIX: string
        +static DEFAULT_MIND_OPTIONS: object
        +static DEFAULT_PROMPTS: object
        +static STYLES: string
        +static EDITOR_TEMPLATE: string
    }
    
    note for JsMindWriterConfig "Stores default configurations\nand templates for the\nmind map editor"
```

Sources: [static/mind.js:6-312]()

### JsMindWriter

This class implements the core functionality of the Mind Map Editor:

```mermaid
classDiagram
    class JsMindWriter {
        -mindMap: object
        -currentChapter: number
        -currentElement: Element
        -isEditorOpen: boolean
        -lastSavedData: string
        +constructor()
        +init()
        +injectStyles()
        +initButtons()
        +addChapterButtons()
        +getDefaultMindData(type)
        +hasButton(element)
        +addButtonToElement(element, type, text)
        +initJsMind(editor, data)
        +saveMindMapData(type, chapter, data)
        +loadMindMapData(type, chapter)
        +savePromptTemplate(type, template)
        +loadPromptTemplate(type)
        +loadPromptTemplates()
        +hasUnsavedChanges()
        +showSaveIndicator(message)
        +getChapterNumber(element)
        +initNodeEventHandlers(container)
        +openEditor(element, type)
        +closeEditor()
        +bindEditorEvents(editor, element, type)
        +generateContent(element, type)
        +buildPrompt(template, mindData, type)
        +updateTargetContent(element, content)
    }
    
    note for JsMindWriter "Main class that handles\nthe editor functionality\nand AI content generation"
```

Sources: [static/mind.js:321-1286]()

## User Interface Integration

The Mind Map Editor integrates with the main novel writing interface by adding buttons to the outline and chapter sections. When clicked, these buttons open the mind map editor in a modal overlay.

### Button Initialization

The system automatically adds "Mind Map" buttons to:
- The main outline section
- Each chapter section (including dynamically added chapters)

These buttons trigger the opening of the mind map editor for the corresponding section.

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Web Interface"
    participant JsMindWriter as "JsMindWriter"
    participant MindMapEditor as "Mind Map Editor"
    
    Note over WebUI, JsMindWriter: Initialization Phase
    
    WebUI->>JsMindWriter: DOMContentLoaded event
    JsMindWriter->>JsMindWriter: init()
    JsMindWriter->>JsMindWriter: injectStyles()
    JsMindWriter->>JsMindWriter: initButtons()
    JsMindWriter->>WebUI: Add buttons to outline and chapters
    JsMindWriter->>WebUI: Set up MutationObserver for new chapters
    
    Note over WebUI, MindMapEditor: Usage Phase
    
    User->>WebUI: Click "Mind Map" button
    WebUI->>JsMindWriter: openEditor(element, type)
    JsMindWriter->>MindMapEditor: Create editor overlay
    JsMindWriter->>MindMapEditor: Load saved mind map or create default
    JsMindWriter->>MindMapEditor: Initialize jsMind instance
    JsMindWriter->>MindMapEditor: Bind event handlers
```

Sources: [static/mind.js:354-378](), [static/mind.js:416-455]()

## Mind Map Editor Interface

The editor provides a modal interface with the following components:

```mermaid
graph TD
    subgraph "Mind Map Editor Modal"
        EditorHeader["Editor Header:\n- Title\n- Close Button"]
        EditorBody["Editor Body"]
        EditorFooter["Editor Footer:\n- Import/Export Buttons\n- Save Button\n- Generate Content Button"]
        
        EditorBody --> MindContainer["Mind Map Container:\n- Interactive Mind Map"]
        EditorBody --> ControlPanel["Control Panel"]
        
        ControlPanel --> PromptContainer["Prompt Template:\n- Editable Text Area"]
        ControlPanel --> ButtonGroup["Node Controls:\n- Add Node\n- Delete Node\n- Edit Node"]
    end
```

Sources: [static/mind.js:287-311](), [static/mind.js:69-284]()

## Data Flow and Storage

### Local Storage

The Mind Map Editor uses browser local storage to persist:
1. Mind map data for outlines and chapters
2. Customized prompt templates

```mermaid
sequenceDiagram
    participant Editor as "Mind Map Editor"
    participant Storage as "Local Storage"
    
    Note over Editor, Storage: Storage Keys
    Note over Storage: jsmind_writer_mind_outline
    Note over Storage: jsmind_writer_mind_chapter_1, chapter_2, etc.
    Note over Storage: jsmind_writer_prompt_outline
    Note over Storage: jsmind_writer_prompt_chapter
    
    Editor->>Storage: saveMindMapData(type, chapter, data)
    Editor->>Storage: savePromptTemplate(type, template)
    Editor->>Storage: loadMindMapData(type, chapter)
    Editor->>Storage: loadPromptTemplate(type)
```

Sources: [static/mind.js:609-652]()

### Default Data Structure

When creating a new mind map, the system provides a default structure:

```mermaid
graph TD
    Root["Root Node:\nNovel Outline/Chapter Title"] --> PlotStructure["Plot Structure"]
    
    PlotStructure --> Opening["Opening"]
    PlotStructure --> Middle["Middle"]
    PlotStructure --> Ending["Ending"]
```

Sources: [static/mind.js:394-414]()

## Content Generation Process

The Mind Map Editor integrates with the AI generation pipeline to produce novel content based on the mind map structure.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Mind Map Editor"
    participant JsMindWriter as "JsMindWriter"
    participant AIBackend as "Flask Backend"
    participant AIModel as "DeepSeek AI"
    
    User->>Editor: Click "Generate Content"
    Editor->>JsMindWriter: generateContent(element, type)
    JsMindWriter->>JsMindWriter: buildPrompt(template, mindData, type)
    
    Note over JsMindWriter: Combines mind map with prompt template
    
    JsMindWriter->>AIBackend: POST /gen request
    AIBackend->>AIModel: Forward prompt
    AIModel-->>AIBackend: Stream response
    AIBackend-->>JsMindWriter: Stream response
    JsMindWriter->>JsMindWriter: updateTargetContent(element, content)
    
    Note over User: Content appears in outline/chapter textarea
    
    JsMindWriter->>Editor: closeEditor()
```

Sources: [static/mind.js:1161-1229](), [static/mind.js:1237-1266]()

### Prompt Construction

The editor builds prompts by combining:
1. The mind map structure (serialized as JSON)
2. Context variables from the UI (background, characters, etc.)
3. A customizable prompt template

```
+------------------------------+
| Example Prompt Construction  |
+------------------------------+
| Template with Variables:     |
| ${mind_data}                 |
| ${background}                |
| ${characters}                |
| ${chapter_number}            |
+------------------------------+
|          ↓                   |
+------------------------------+
| Variable Replacement:        |
| 1. Serialize mind map to JSON|
| 2. Get content from textareas|
| 3. Replace variables in      |
|    template                  |
+------------------------------+
|          ↓                   |
+------------------------------+
| Complete Prompt              |
+------------------------------+
```

Sources: [static/mind.js:1237-1266](), [static/mind.js:23-65]()

## Advanced Features

### Import/Export

The Mind Map Editor supports exporting mind maps to JSON files and importing them back, allowing users to:
- Share mind maps between projects
- Create backups
- Transfer mind maps between browsers/devices

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Mind Map Editor"
    participant FileSystem as "File System"
    
    Note over User, Editor: Export Flow
    
    User->>Editor: Click "Export" button
    Editor->>Editor: Serialize mind map and prompt
    Editor->>FileSystem: Download JSON file
    
    Note over User, Editor: Import Flow
    
    User->>Editor: Click "Import" button
    User->>FileSystem: Select JSON file
    FileSystem->>Editor: Load file content
    Editor->>Editor: Parse JSON
    Editor->>Editor: Update mind map display
    Editor->>Editor: Update prompt template
```

Sources: [static/mind.js:908-962]()

### Mind Map Interaction

The editor supports a variety of interactions with the mind map:

| Interaction | Action | Description |
|-------------|--------|-------------|
| Click | Select Node | Selects a node for editing or as parent for new nodes |
| Double-click | Edit Node | Opens prompt to edit node content |
| Tab | Add Child | Adds a child node to the selected node |
| Enter | Add Sibling | Adds a sibling node at the same level |
| Delete | Remove Node | Deletes the selected node and its children |
| Drag | Move Node | Repositions the node within the mind map |

Sources: [static/mind.js:694-733](), [static/mind.js:1063-1126]()

## Implementation Details

### Mind Map Initialization

The mind map is initialized using the jsMind library with custom configuration:

1. The system first creates a container with a unique ID
2. It then initializes the jsMind instance with configuration options
3. Finally, it binds event handlers to enable interactions

```javascript
// Configuration options for jsMind
const options = {
    container: containerId,
    theme: 'primary',
    editable: true,
    mode: 'side',
    view: {
        engine: 'svg',
        draggable: true,
        hide_scrollbars_when_draggable: false
    },
    layout: {
        hspace: 30,
        vspace: 20,
        pspace: 13
    },
    format: 'node_tree',
    support_html: true,
    shortcut: {
        enable: true
        // Shortcut mappings...
    }
};
```

Sources: [static/mind.js:459-605]()

### Event Handling

The Mind Map Editor implements several event handlers to manage user interactions:

1. **Button events** for adding, editing, and deleting nodes
2. **Keyboard shortcuts** for common operations
3. **Editor control events** for saving, importing, exporting, and content generation
4. **Auto-save functionality** to prevent data loss

Sources: [static/mind.js:836-1154]()

## Troubleshooting

Common issues with the Mind Map Editor include:

1. **jsMind Library Not Loaded**: The editor checks for the presence of the jsMind library and provides appropriate error messages if it's missing.

2. **Node Manipulation Failures**: The code includes fallback methods for node operations in case the primary methods fail.

3. **Data Import Errors**: When importing mind maps, the system validates the data structure and provides error messages for invalid formats.

Sources: [static/mind.js:451-454](), [static/mind.js:593-604](), [static/mind.js:952-958]()

## Integration with the AI Novel Writing System

The Mind Map Editor is one of several enhancement tools in the AI Novel Writing Assistant. It provides a visual approach to novel structure planning that complements the text-based outline and chapter editors.

```mermaid
graph TD
    subgraph "AI Novel Writing System"
        CoreUI["Core UI Components"]
        AIGeneration["AI Generation System"]
        EnhancementTools["Enhancement Tools"]
    end
    
    subgraph "Enhancement Tools"
        MindMapEditor["Mind Map Editor"]
        PromptEditor["Prompt Editor"]
        BookSplitter["Book Splitter"]
        KnowledgeBase["Knowledge Base"]
        BookInfoGen["Book Info Generator"]
        AIOptimizer["AI Optimizer"]
    end
    
    CoreUI --> OutlineEditor["Outline Editor"]
    CoreUI --> ChapterEditor["Chapter Editor"]
    CoreUI --> ContentEditor["Content Editor"]
    
    EnhancementTools --> CoreUI
    MindMapEditor --> OutlineEditor
    MindMapEditor --> ChapterEditor
    MindMapEditor --> AIGeneration
    
    AIGeneration --> CoreUI
```

Sources: [static/mind.js:1-4](), [static/mind.js:1287-1291]()

---

# Page: Book Info Generator

# Book Info Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/bookinfo.js
- static/config.js

</details>



The Book Info Generator is a specialized tool within the AI Novel Writing Assistant that helps authors create compelling book titles and summaries based on their story parameters. This tool leverages AI to generate market-appropriate book titles and engaging summaries that match the genre, style, and content of the user's novel.

## Overview

The Book Info Generator provides a streamlined interface for authors to specify the characteristics of their novel and generate professional-quality book titles and summaries without manually crafting them.

```mermaid
graph TD
    subgraph "Book Info Generator"
        TopBar["Top Bar Controls"]
        ConfigPanel["Configuration Panel"]
        GenPanel["Generation Panel"]
        HistPanel["History Panel"]
    end
    
    User(("User")) -->|"Access"| TopBar
    TopBar -->|"Open"| ConfigPanel
    TopBar -->|"Open"| GenPanel
    TopBar -->|"Open"| HistPanel
    
    ConfigPanel -->|"Configure"| DataStore[("Local Storage\nConfigurations")]
    GenPanel -->|"Read"| DataStore
    GenPanel -->|"Call"| API["gen Endpoint"]
    GenPanel -->|"Save Results"| HistStore[("Local Storage\nHistory")]
    HistPanel -->|"Read/Manage"| HistStore
    HistPanel -->|"Load Settings"| GenPanel
    
    API -->|"Generate"| Results["Title/Summary Results"]
    Results -->|"Display in"| GenPanel
```

Sources: [static/bookinfo.js:3-17]()

## Key Components

The Book Info Generator consists of three main functional areas, accessible via the top bar buttons:

1. **Configuration Panel** - For customizing reference data and prompt templates
2. **Generation Panel** - For specifying story parameters and generating titles/summaries
3. **History Panel** - For saving and reusing previously generated results

Sources: [static/bookinfo.js:4-9](), [static/bookinfo.js:20-58](), [static/bookinfo.js:62-124](), [static/bookinfo.js:128-135]()

## Component Architecture

```mermaid
sequenceDiagram
    participant User
    participant UI as "Book Info Generator UI"
    participant Storage as "LocalStorage"
    participant Backend as "Flask Backend"
    participant AI as "AI Model"
    
    User->>UI: Select genre, style, plot type
    User->>UI: Enter story parameters
    User->>UI: Click "Generate Title"
    UI->>Storage: Retrieve configuration
    Storage-->>UI: Return settings
    UI->>UI: Build title prompt
    UI->>Backend: POST /gen endpoint
    Backend->>AI: Process prompt
    AI-->>Backend: Stream generated title
    Backend-->>UI: Stream response
    UI-->>User: Display generated title
    UI->>Storage: Save to history
    
    User->>UI: Click "Generate Summary"
    UI->>Storage: Retrieve configuration
    UI->>UI: Build summary prompt with title
    UI->>Backend: POST /gen endpoint
    Backend->>AI: Process prompt
    AI-->>Backend: Stream generated summary
    Backend-->>UI: Stream response
    UI-->>User: Display generated summary
    UI->>Storage: Update history with summary
```

Sources: [static/bookinfo.js:449-468](), [static/bookinfo.js:470-495](), [static/bookinfo.js:632-647]()

## Configuration System

The Book Info Generator uses a comprehensive configuration system stored in the browser's localStorage.

### Default Configuration

The system includes extensive default settings:

| Configuration Category | Description |
|------------------------|-------------|
| Titles | Sample book titles for different genres (urban, xianxia, fantasy, etc.) |
| Summaries | Example book summaries for reference |
| Subtypes | Genre and subgenre classifications |
| Writing Styles | Different writing style options (traditional, humorous, dark, etc.) |
| Plot Types | Different plot category options (rise, return, revenge, etc.) |
| Prompt Templates | Templates for title and summary generation |

Sources: [static/bookinfo.js:139-334]()

### Configuration Panel

The configuration panel allows users to customize:

- Reference book titles (JSON format)
- Reference book summaries (JSON format)
- Novel types/genres (JSON format)
- Type keywords (JSON format)
- Title generation prompt template
- Summary generation prompt template

```mermaid
graph TD
    ConfigPanel["Configuration Panel"]
    ConfigPanel -->|"Edit"| RefTitles["Reference Titles"]
    ConfigPanel -->|"Edit"| RefSummaries["Reference Summaries"]
    ConfigPanel -->|"Edit"| NovelTypes["Novel Types"]
    ConfigPanel -->|"Edit"| TypeKeywords["Type Keywords"]
    ConfigPanel -->|"Edit"| TitlePrompt["Title Generation Prompt"]
    ConfigPanel -->|"Edit"| SummaryPrompt["Summary Generation Prompt"]
    
    ConfigPanel -->|"Save"| LocalStorage[("LocalStorage")]
    ConfigPanel -->|"Reset"| DefaultConfig["Default Configuration"]
    DefaultConfig -->|"Restore"| ConfigPanel
```

Sources: [static/bookinfo.js:20-58](), [static/bookinfo.js:347-370](), [static/bookinfo.js:419-446]()

## Generation Interface

The generation panel provides an intuitive interface for specifying novel parameters and generating book information.

### Input Parameters

Users can specify:

1. **Main Type** - Primary genre (urban, xianxia, fantasy, game, history, romance, apocalypse, fanfic)
2. **Subtype** - Specific subgenre (dynamically updated based on main type)
3. **Writing Style** - Tone and style approach
4. **Plot Type** - Story development pattern
5. **Background Setting** - World and setting description
6. **Protagonist Setting** - Main character details
7. **Story Content** - Brief description of the plot

Sources: [static/bookinfo.js:62-106](), [static/bookinfo.js:498-506]()

### Generation Process

The system builds prompts by combining user inputs with templates:

1. **Title Generation**:
   - Collects user settings
   - Builds title prompt using template and settings
   - Sends to `/gen` endpoint
   - Streams results back to UI
   - Saves to history

2. **Summary Generation**:
   - Uses generated title plus settings
   - Builds summary prompt using template
   - Sends to `/gen` endpoint
   - Streams results back to UI
   - Updates history with summary

Sources: [static/bookinfo.js:449-468](), [static/bookinfo.js:470-495](), [static/bookinfo.js:507-535]()

## Prompt Building

The system uses template-based prompt construction for both title and summary generation:

### Title Prompt

```
请基于以下要求生成一个引人入胜的小说书名：
主要类型：{mainType}
细分类型：{subType}
写作风格：{style}
剧情类型：{plotType}
背景设定：{background}
主角设定：{protagonist}
故事内容：{storyContent}

要求：
1. 书名要突出特色，朗朗上口
2. 符合类型和市场定位
3. 体现核心卖点和爽点
4. 具有新意和记忆点
5. 要能引起读者好奇
6. 突出主角特点或故事特色
7. 符合当下网文市场趋势
8. 避免过于俗套的表达

参考同类书名：{refTitles}
```

### Summary Prompt

```
请基于以下信息生成一个吸引读者的小说简介：
书名：{title}
主要类型：{mainType}
细分类型：{subType}
写作风格：{style}
剧情类型：{plotType}
背景设定：{background}
主角设定：{protagonist}
故事内容：{storyContent}

要求：
1. 开篇要有冲击力
2. 清晰展现故事主线
3. 突出主角特点
4. 设置悬念和期待
5. 体现独特卖点
6. 符合类型特征
7. 控制篇幅精炼
8. 突出爽点
9. 展现世界观特色
10. 埋下阅读引子

参考同类简介：{refSummary}
```

Sources: [static/bookinfo.js:289-332](), [static/bookinfo.js:507-535]()

## History System

The History Panel maintains a record of previously generated titles and summaries:

```mermaid
graph TD
    HistoryPanel["History Panel"]
    HistoryItems["History Items List"]
    HistoryStorage[("LocalStorage\nhistory data")]
    
    HistoryPanel -->|"Display"| HistoryItems
    HistoryItems -->|"Load"| GenerationPanel["Generation Panel"]
    HistoryItems -->|"Delete"| RemoveItem["Remove Item Function"]
    HistoryPanel -->|"Clear All"| ClearHistory["Clear History Function"]
    
    HistoryItems -->|"Read from"| HistoryStorage
    RemoveItem -->|"Update"| HistoryStorage
    ClearHistory -->|"Reset"| HistoryStorage
    
    GenerationPanel -->|"Save new"| HistoryStorage
```

### History Features

1. **Display History** - Shows chronological list of generated items with timestamps
2. **Load History** - Populates the generation form with saved settings
3. **Delete History** - Removes individual history items
4. **Clear History** - Removes all history items

Sources: [static/bookinfo.js:128-135](), [static/bookinfo.js:537-629]()

## Technical Implementation

### Core Functions

| Function | Purpose |
|----------|---------|
| `showNovelGenConfig()` | Displays configuration panel |
| `showNovelGen()` | Displays generation panel |
| `showHistory()` | Displays history panel |
| `updateSubTypeSelector()` | Updates subtype options based on selected main type |
| `saveConfig()` | Saves configuration to localStorage |
| `resetConfig()` | Restores default configuration |
| `generateTitle()` | Generates a book title using AI |
| `generateSummary()` | Generates a book summary using AI |
| `buildTitlePrompt()` | Constructs prompt for title generation |
| `buildSummaryPrompt()` | Constructs prompt for summary generation |
| `saveHistory()` | Saves generation results to history |
| `displayHistory()` | Renders history list |
| `handleStreamResponse()` | Processes streaming responses from the AI |

Sources: [static/bookinfo.js:337-674]()

### Data Structures

1. **Configuration Structure**:
```javascript
{
    titles: {[genre]: [string]},      // Example titles by genre
    summaries: [string],              // Example summaries
    subtypes: {[genre]: {[key]: string}}, // Subgenres by genre
    writingStyles: {[key]: string},   // Writing styles
    plotTypes: {[key]: string},       // Plot types
    prompts: {                        // Prompt templates
        title: string,
        summary: string
    }
}
```

2. **Generation Settings**:
```javascript
{
    mainType: string,      // Main genre
    subType: string,       // Subgenre
    style: string,         // Writing style
    plotType: string,      // Plot type
    background: string,    // Story background
    protagonist: string,   // Protagonist details
    storyContent: string   // Story content
}
```

3. **History Item**:
```javascript
{
    title: string,         // Generated title
    summary: string,       // Generated summary
    settings: object,      // Generation settings
    timestamp: string      // Generation time
}
```

Sources: [static/bookinfo.js:139-334](), [static/bookinfo.js:498-506](), [static/bookinfo.js:538-548]()

## Integration

The Book Info Generator integrates with the main AI Novel Writing Assistant system:

1. **UI Integration** - Adds a top bar to the main interface
2. **Backend Integration** - Uses the existing `/gen` endpoint for AI generation
3. **Storage Integration** - Uses browser's localStorage for persistent data

```mermaid
graph TD
    subgraph "AI Novel Writing Assistant"
        MainUI["Main Web Interface"]
        Flask["Flask Backend"]
        AI["DeepSeek AI API"]
    end
    
    subgraph "Book Info Generator"
        BookInfoUI["Book Info UI"]
        BookInfoConfig["Config System"]
        BookInfoHistory["History System"]
    end
    
    MainUI -->|"Embeds"| BookInfoUI
    BookInfoUI -->|"POST /gen"| Flask
    Flask -->|"Forward prompt"| AI
    AI -->|"Return results"| Flask
    Flask -->|"Stream response"| BookInfoUI
    
    BookInfoUI -->|"Store/Retrieve"| localStorage[("LocalStorage")]
    BookInfoConfig -->|"Use"| localStorage
    BookInfoHistory -->|"Use"| localStorage
```

Sources: [static/bookinfo.js:3-17](), [static/bookinfo.js:454-459](), [static/bookinfo.js:482-486](), [static/bookinfo.js:433-437](), [static/bookinfo.js:547-549]()

## Usage Flow

1. **Configuration (Optional)**
   - Open configuration panel
   - Customize reference data and prompts
   - Save configuration

2. **Title Generation**
   - Select genre, subgenre, style, and plot type
   - Enter background, protagonist, and story content
   - Click "Generate Title"
   - Review generated title

3. **Summary Generation**
   - After generating a title, click "Generate Summary"
   - Review generated summary
   - Optionally regenerate or reset

4. **History Management**
   - View history of generated items
   - Load previous settings
   - Delete unwanted history items
   - Clear history if needed

Sources: [static/bookinfo.js:347-370](), [static/bookinfo.js:449-468](), [static/bookinfo.js:470-495](), [static/bookinfo.js:567-593]()

## Conclusion

The Book Info Generator is a powerful tool that helps authors quickly create professional book titles and summaries tailored to their specific novel parameters. By leveraging AI and providing a user-friendly interface with extensive customization options, it streamlines an important aspect of the novel creation process.

---

# Page: AI Optimizer

# AI Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- static/ai-update.js

</details>



The AI Optimizer is a sophisticated component of the AI Novel Writing Assistant that provides intelligent content enhancement capabilities. It allows users to optimize novel content at different levels (outline, chapter, content) through an AI-driven refinement process that analyzes and improves text quality, readability, and narrative flow.

## 1. Overview and Purpose

The AI Optimizer enables authors to:
- Split novel text into manageable segments for targeted optimization
- Apply AI-powered analysis and enhancement to specific portions of text
- View side-by-side comparisons of original and optimized content
- Track optimization history and improvement metrics
- Apply batched optimizations across multiple segments

This tool specializes in refining content rather than initial generation. For content generation, see [Content Generation](#5).

Sources: [static/ai-update.js:699-764]()

## 2. System Architecture

The AI Optimizer integrates with the core novel writing system as an enhancement tool that operates on existing content. It connects to the DeepSeek AI API through the backend system.

```mermaid
flowchart TD
    subgraph "Client Browser"
        UserInterface["User Interface"]
        OptimizerPanel["Optimizer Panel"]
        ResultPanel["Result Panel"]
        PreviewPanel["Preview Panel"]
        TextSegments["Text Segments"]
        
        UserInterface --> OptimizerPanel
        OptimizerPanel --> TextSegments
        OptimizerPanel --> ResultPanel
        TextSegments --> PreviewPanel
    end
    
    subgraph "Server"
        FlaskBackend["Flask Backend"]
        Gen2Endpoint["/gen2 Endpoint"]
        
        FlaskBackend --> Gen2Endpoint
    end
    
    subgraph "External Services"
        DeepSeekAPI["DeepSeek AI API"]
    end
    
    OptimizerPanel --> FlaskBackend
    Gen2Endpoint --> DeepSeekAPI
    DeepSeekAPI --> ResultPanel
```

### Optimizer Components

```mermaid
classDiagram
    class OptimizerConfig {
        +ui: UISettings
        +splitRules: SplitRules
        +scoring: ScoringSettings
        +context: ContextSettings
    }
    
    class UIState {
        +panel: HTMLElement
        +resultPanel: HTMLElement
        +previewPanel: HTMLElement
        +currentSegment: number
        +segments: string[]
        +optimizationHistory: array
        +isPaused: boolean
        +isLoading: boolean
    }
    
    class EventState {
        +targetTextArea: HTMLTextAreaElement
        +optimizationType: string
        +batchMode: boolean
        +optimizationQueue: number[]
        +currentOptimization: object
        +lastUpdateTime: number
    }
    
    OptimizerConfig -- UIState: configures
    UIState -- EventState: coordinates with
```

Sources: [static/ai-update.js:699-785]()

## 3. User Interface

The AI Optimizer provides three main UI components:

### 3.1 Optimizer Panel

The primary interface for configuring and controlling the optimization process.

```mermaid
flowchart TB
    OptimizerPanel["Optimizer Panel"]
    
    subgraph "Configuration Tabs"
        SplitTab["Split Settings"]
        ScoringTab["Scoring Settings"]
        ContextTab["Context Settings"]
    end
    
    subgraph "Segments Preview"
        SegmentsList["Segments List"]
        ProgressBar["Progress Bar"]
    end
    
    subgraph "Control Buttons"
        BatchOptimize["Batch Optimize"]
        StartOptimize["Start Optimize"]
        PauseOptimize["Pause"]
        ApplyChanges["Apply Changes"]
    end
    
    OptimizerPanel --> SplitTab
    OptimizerPanel --> ScoringTab
    OptimizerPanel --> ContextTab
    OptimizerPanel --> SegmentsList
    OptimizerPanel --> ProgressBar
    OptimizerPanel --> BatchOptimize
    OptimizerPanel --> StartOptimize
    OptimizerPanel --> PauseOptimize
    OptimizerPanel --> ApplyChanges
```

Sources: [static/ai-update.js:423-534](), [static/ai-update.js:540-696]()

### 3.2 Result Panel

Displays the results of optimization with comparisons and scores.

```mermaid
flowchart TB
    ResultPanel["Result Panel"]
    
    subgraph "Results Display"
        ScoreSection["Score Section"]
        ContentSection["Content Comparison"]
        ChangesSection["Changes Explanation"]
        IterationInfo["Iteration Information"]
    end
    
    subgraph "Action Buttons"
        AcceptBtn["Accept Changes"]
        RejectBtn["Reject/Regenerate"]
    end
    
    ResultPanel --> ScoreSection
    ResultPanel --> ContentSection
    ResultPanel --> ChangesSection
    ResultPanel --> IterationInfo
    ResultPanel --> AcceptBtn
    ResultPanel --> RejectBtn
```

Sources: [static/ai-update.js:253-422]()

### 3.3 Preview Panel

A floating panel that shows the full text of a segment when hovering over it.

```mermaid
flowchart TB
    PreviewPanel["Preview Panel"]
    
    subgraph "Preview Elements"
        Header["Preview Header"]
        Content["Content Display"]
        Footer["Preview Footer"]
        WordCount["Word Count"]
    end
    
    PreviewPanel --> Header
    PreviewPanel --> Content
    PreviewPanel --> Footer
    Footer --> WordCount
```

Sources: [static/ai-update.js:2-151]()

## 4. Configuration Options

The AI Optimizer offers extensive configuration options across three main categories:

### 4.1 Split Settings

Controls how text is segmented for optimization:

| Mode | Description | Parameters |
|------|-------------|------------|
| Sentence | Splits text by sentences | Count, Min Length, Max Length, Smart Buffer |
| Paragraph | Splits text by paragraphs | Count, Min Length, Max Length, Smart Buffer |
| Character | Splits text by character count | Count, Buffer Size |

Sources: [static/ai-update.js:708-727](), [static/ai-update.js:961-1042]()

### 4.2 Scoring Settings

Configures the AI evaluation and iteration process:

| Setting | Description | Default |
|---------|-------------|---------|
| Minimum Acceptable Score | Score threshold for accepting results | 80 |
| Maximum Iterations | Number of optimization attempts | 3 |
| Minimum Improvement | Required improvement between iterations | 5% |
| Score-based Prompts | Different optimization prompts based on score ranges | Varies |

Sources: [static/ai-update.js:730-754]()

### 4.3 Context Settings

Determines how much surrounding context is included for optimization:

| Setting | Description | Default |
|---------|-------------|---------|
| Previous Segments | Number of preceding segments to include | 2 |
| Next Segments | Number of following segments to include | 2 |
| Smart Mode | Automatically adjust context based on content | Enabled |
| Max Context Length | Maximum characters of context to include | 1000 |

Sources: [static/ai-update.js:756-762](), [static/ai-update.js:1044-1084]()

## 5. Optimization Process

The AI Optimizer follows a systematic process to enhance text:

### 5.1 Text Segmentation Flow

```mermaid
flowchart TD
    Start["Start Optimization"] --> SelectMode["Select Segmentation Mode"]
    SelectMode --> SplitText["Split Text into Segments"]
    SplitText --> DisplaySegments["Display Segments List"]
    DisplaySegments --> SelectSegment["Select Segment to Optimize"]
    SelectSegment --> GetContext["Get Surrounding Context"]
    GetContext --> BuildPrompt["Build AI Prompt"]
    BuildPrompt --> CallAI["Call AI API"]
    CallAI --> ParseResponse["Parse AI Response"]
    ParseResponse --> DisplayResult["Display Optimization Result"]
    DisplayResult --> Decision{"Accept Result?"}
    Decision -->|"Yes"| UpdateSegment["Update Segment"]
    Decision -->|"No"| Regenerate["Regenerate/Iterate"]
    Regenerate --> BuildPrompt
    UpdateSegment --> NextSegment{"More Segments?"}
    NextSegment -->|"Yes"| SelectSegment
    NextSegment -->|"No"| ApplyChanges["Apply All Changes"]
    ApplyChanges --> End["End Optimization"]
```

Sources: [static/ai-update.js:961-1042](), [static/ai-update.js:1236-1405]()

### 5.2 AI Prompt Construction

The system builds structured prompts for the AI that include:

1. Original content to be optimized
2. Surrounding context (previous and next segments)
3. Background information and character details (from novel settings)
4. Style guidance and optimization requirements
5. Format instructions for the response

The AI is instructed to return:
- A numerical score (0-100) for the content
- An explanation of the score
- The optimized content
- An explanation of the changes made

Sources: [static/ai-update.js:1086-1135](), [static/ai-update.js:1198-1233]()

### 5.3 Iteration and Improvement

The optimizer can perform multiple iterations on the same segment to achieve the target quality:

1. Initial optimization attempt
2. Score evaluation against minimum threshold
3. If score is too low, additional iterations with refined prompts
4. Each iteration builds on feedback from previous attempts
5. Process continues until acceptable score or max iterations reached

Sources: [static/ai-update.js:1236-1370]()

## 6. Technical Implementation

### 6.1 Core Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `splitText()` | Divides text into manageable segments | Uses regex patterns and buffer zones for natural breaks |
| `buildPrompt()` | Creates the prompt for the AI API | Templates with context, requirements, and formatting instructions |
| `optimizeSegment()` | Main optimization function | Handles API calls, response parsing, and iteration logic |
| `parseAIResponse()` | Extracts structured data from AI output | Uses regex to identify score, content, and explanations |
| `getContext()` | Retrieves surrounding text for context | Can use fixed segments or smart context based on length |

Sources: [static/ai-update.js:961-1042](), [static/ai-update.js:1086-1135](), [static/ai-update.js:1198-1233](), [static/ai-update.js:1236-1405](), [static/ai-update.js:1044-1084]()

### 6.2 State Management

The optimizer uses three main state objects:

1. `optimizerConfig`: Stores all configuration settings
2. `uiState`: Manages UI components and optimization progress
3. `eventState`: Handles event coordination and processing queues

These state objects are persisted to localStorage for configuration continuity between sessions.

Sources: [static/ai-update.js:699-785](), [static/ai-update.js:2020-2046]()

### 6.3 API Communication

```mermaid
sequenceDiagram
    participant UI as "Optimizer UI"
    participant Backend as "Flask Backend"
    participant API as "DeepSeek API"
    
    UI->>Backend: POST /gen2 with optimization prompt
    Backend->>API: Forward request to AI
    
    API-->>Backend: Stream response
    Backend-->>UI: Stream back to client
    
    Note over UI: Parse response in real-time
    Note over UI: Update interface as chunks arrive
    
    UI->>UI: Extract score, content, and explanations
    UI->>UI: Update optimization history
    UI->>UI: Display results to user
```

Sources: [static/ai-update.js:1144-1170](), [static/ai-update.js:1278-1347]()

## 7. Integration with Novel Writing System

### 7.1 Entry Points

The AI Optimizer integrates with the main system through:

1. **Optimization Buttons**: Added to outline, chapter, and content editors
2. **Context Menu**: Right-click options to optimize selected text
3. **Toolbar Actions**: Batch optimization commands for multiple sections

Sources: [static/ai-update.js:1491-1518](), [static/ai-update.js:2837-2910]()

### 7.2 Content Type Adaptations

The optimizer adjusts its settings based on the content type being optimized:

| Content Type | Specialized Configuration | Focus Areas |
|--------------|---------------------------|------------|
| Outline | Paragraph-based segmentation, higher score threshold | Structure, coherence, plot flow |
| Chapter | Paragraph-based with medium thresholds | Chapter flow, scene transitions |
| Content | Sentence-based segmentation, emphasis on readability | Prose quality, dialogue, description |

Sources: [static/ai-update.js:1520-1569]()

### 7.3 Novel State Integration

```mermaid
flowchart TD
    NovelSystem["Novel Writing System"] <--> Optimizer["AI Optimizer"]
    
    NovelSystem -- "Provides" --> TextContent["Text Content"]
    NovelSystem -- "Provides" --> Background["Novel Background"]
    NovelSystem -- "Provides" --> Characters["Character Information"]
    NovelSystem -- "Provides" --> Style["Writing Style"]
    
    Optimizer -- "Updates" --> OptimizedContent["Optimized Content"]
    Optimizer -- "Provides" --> ScoreMetrics["Quality Metrics"]
    Optimizer -- "Provides" --> ImprovementHistory["Improvement History"]
    
    TextContent --> Optimizer
    Background --> Optimizer
    Characters --> Optimizer
    Style --> Optimizer
    
    OptimizedContent --> NovelSystem
    ScoreMetrics --> NovelSystem
    ImprovementHistory --> NovelSystem
```

Sources: [static/ai-update.js:1086-1135](), [static/ai-update.js:2837-2910](), [static/ai-update.js:3025-3042]()

## 8. Usage Examples

### 8.1 Single Segment Optimization

1. Click the "AI Optimize" button next to a text area
2. Select a segment from the segments list
3. Click "Start Optimize" to begin the process
4. Review the optimization results (score, content, changes)
5. Accept the changes or request regeneration
6. Apply changes to update the original text

Sources: [static/ai-update.js:1471-2546]()

### 8.2 Batch Optimization

1. Click the "AI Optimize" button next to a text area
2. Click "Batch Optimize" to process all segments
3. Monitor progress in the progress bar
4. Review final results in the preview window
5. Apply all changes to update the original text

Sources: [static/ai-update.js:1721-1856]()

## 9. Conclusion

The AI Optimizer is a powerful tool that leverages AI to enhance novel content quality through iterative refinement. It provides authors with detailed feedback and improvements while maintaining creative control through its configurable settings and acceptance workflow. The system's ability to work with different content types and its integration with the broader novel writing environment makes it a versatile tool for improving writing quality throughout the novel creation process.