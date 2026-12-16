<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [flowsettings.py](flowsettings.py)
- [libs/kotaemon/kotaemon/embeddings/__init__.py](libs/kotaemon/kotaemon/embeddings/__init__.py)
- [libs/kotaemon/kotaemon/embeddings/langchain_based.py](libs/kotaemon/kotaemon/embeddings/langchain_based.py)
- [libs/kotaemon/pyproject.toml](libs/kotaemon/pyproject.toml)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/embeddings/manager.py](libs/ktem/ktem/embeddings/manager.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/pages/setup.py](libs/ktem/ktem/pages/setup.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)
- [sso_app.py](sso_app.py)

</details>



This document describes the overall system architecture of kotaemon, covering the core application framework, component organization, and key design patterns. This focuses on the structural aspects of the system and how major components interact.

For specific implementation details of individual subsystems, see [Configuration System](#2.1), [Application Framework](#2.2), and [LLM & Embedding Integration](#2.3). For the RAG pipeline architecture, see [RAG Pipeline](#3).

## System Overview

Kotaemon is built as a modular RAG-based Question Answering application using a layered architecture. The system follows a component-based design where functionality is organized into distinct layers with clear separation of concerns.

```mermaid
graph TB
    subgraph "Presentation Layer"
        GradioUI["Gradio Web Interface"]
        Pages["Page Components<br/>(Chat, Settings, Resources)"]
    end
    
    subgraph "Application Layer"
        BaseApp["BaseApp<br/>libs/ktem/ktem/app.py"]
        App["App<br/>libs/ktem/ktem/main.py"]
        BasePage["BasePage<br/>libs/ktem/ktem/app.py"]
    end
    
    subgraph "Service Layer"
        IndexManager["IndexManager<br/>Document Indexing"]
        LLMManager["LLM Management"]
        EmbeddingManager["Embedding Management"]
        ReasoningComponents["Reasoning Components"]
    end
    
    subgraph "Data Layer"
        SQLiteDB["SQLite Database<br/>engine"]
        VectorStore["Vector Store<br/>(ChromaDB/LanceDB)"]
        FileStorage["File Storage"]
    end
    
    subgraph "Configuration"
        FlowSettings["flowsettings.py<br/>Global Configuration"]
        SettingsState["settings_state<br/>Runtime Settings"]
    end
    
    GradioUI --> Pages
    Pages --> BasePage
    BasePage --> BaseApp
    App --> BaseApp
    BaseApp --> IndexManager
    BaseApp --> FlowSettings
    BaseApp --> SettingsState
    
    IndexManager --> VectorStore
    IndexManager --> FileStorage
    ReasoningComponents --> LLMManager
    ReasoningComponents --> EmbeddingManager
    
    App --> SQLiteDB
    
    style BaseApp fill:#f9f9f9
    style App fill:#f9f9f9
    style FlowSettings fill:#e6f3ff
```

**Core Application Framework**

Sources: [libs/ktem/ktem/app.py:19-252](), [libs/ktem/ktem/main.py:28-211]()

## Component Hierarchy

The application uses a hierarchical component structure where the main `App` class inherits from `BaseApp` and manages multiple `BasePage` instances.

```mermaid
graph TD
    BaseApp["BaseApp<br/>Base application framework"]
    App["App<br/>Main application instance"]
    
    BasePage["BasePage<br/>Base page component"]
    ChatPage["ChatPage<br/>libs/ktem/ktem/pages/chat/"]
    SettingsPage["SettingsPage<br/>libs/ktem/ktem/pages/settings.py"]
    ResourcesTab["ResourcesTab<br/>libs/ktem/ktem/pages/resources/"]
    HelpPage["HelpPage<br/>libs/ktem/ktem/pages/help.py"]
    SetupPage["SetupPage<br/>libs/ktem/ktem/pages/setup.py"]
    LoginPage["LoginPage<br/>libs/ktem/ktem/pages/login.py"]
    
    ConversationControl["ConversationControl<br/>libs/ktem/ktem/pages/chat/control.py"]
    
    App --> BaseApp
    ChatPage --> BasePage
    SettingsPage --> BasePage
    ResourcesTab --> BasePage
    HelpPage --> BasePage
    SetupPage --> BasePage
    LoginPage --> BasePage
    
    App --> ChatPage
    App --> SettingsPage
    App --> ResourcesTab
    App --> HelpPage
    App --> SetupPage
    App --> LoginPage
    
    ChatPage --> ConversationControl
    
    style BaseApp fill:#e6f3ff
    style BasePage fill:#e6f3ff
```

**Application Component Structure**

Sources: [libs/ktem/ktem/app.py:253-325](), [libs/ktem/ktem/main.py:42-122](), [libs/ktem/ktem/pages/chat/control.py:44-472]()

## Event System Architecture

Kotaemon implements a sophisticated event-driven architecture for component communication. The system uses a declarative event pattern where components can declare public events, subscribe to events, and register event handlers.

| Event Lifecycle Phase | Method | Purpose |
|----------------------|---------|----------|
| Declaration | `declare_public_events()` | Components declare events they will emit |
| Subscription | `subscribe_public_events()` | Components register to listen for events |
| Registration | `register_events()` | Event handlers are bound to UI components |
| Execution | `on_app_created()` | Final initialization after all events are wired |

```mermaid
sequenceDiagram
    participant App as "App"
    participant BaseApp as "BaseApp"
    participant Page as "BasePage"
    participant UI as "Gradio Components"
    
    Note over App,UI: Application Initialization
    App->>BaseApp: make()
    BaseApp->>BaseApp: ui()
    BaseApp->>Page: render()
    
    Note over App,UI: Event System Setup
    BaseApp->>Page: declare_public_events()
    Page->>BaseApp: declare_event(name)
    BaseApp->>Page: subscribe_public_events()
    Page->>BaseApp: subscribe_event(name, definition)
    BaseApp->>Page: register_events()
    Page->>UI: bind event handlers
    BaseApp->>Page: on_app_created()
    
    Note over App,UI: Runtime Event Flow
    UI->>Page: user interaction
    Page->>BaseApp: trigger event
    BaseApp->>Page: execute subscribed handlers
```

**Event System Flow**

Sources: [libs/ktem/ktem/app.py:136-162](), [libs/ktem/ktem/app.py:222-251](), [libs/ktem/ktem/app.py:296-325]()

## Data Management Architecture

The system uses a multi-layered data architecture combining relational data for user management and conversation history with specialized storage for document processing and vector embeddings.

```mermaid
erDiagram
    BaseConversation {
        string id PK
        string name
        string user FK
        bool is_public
        dict data_source
        datetime date_created
        datetime date_updated
    }
    
    BaseUser {
        string id PK
        string username
        string username_lower
        string password
        bool admin
    }
    
    BaseSettings {
        string id PK
        string user FK
        dict setting
    }
    
    BaseIssueReport {
        int id PK
        dict issues
        dict chat
        dict settings
        string user FK
    }
    
    BaseUser ||--o{ BaseConversation : owns
    BaseUser ||--o{ BaseSettings : has
    BaseUser ||--o{ BaseIssueReport : reports
```

**Database Schema**

The `data_source` field in `BaseConversation` contains:
- `messages`: Chat message history
- `selected`: Selected document indices
- `chat_suggestions`: AI-generated conversation starters
- `retrieval_messages`: Document retrieval history
- `plot_history`: Visualization data
- `state`: Runtime conversation state

Sources: [libs/ktem/ktem/db/base_models.py:10-103]()

## Configuration System

Kotaemon uses a hierarchical configuration system that combines compile-time settings from `flowsettings.py` with runtime user preferences stored in the database.

| Configuration Layer | Source | Scope | Persistence |
|-------------------|---------|-------|-------------|
| Global Settings | `flowsettings.py` | Application-wide | File-based |
| Default Settings | `app.default_settings` | Component defaults | Memory |
| User Settings | Database `Settings` table | Per-user overrides | Database |
| Runtime Settings | `settings_state` | Current session | Gradio State |

The configuration flows through the application via the `SettingGroup` hierarchy:

```mermaid
graph LR
    FlowSettings["flowsettings.py<br/>Global Config"]
    DefaultSettings["default_settings<br/>SettingGroup"]
    UserSettings["Database Settings<br/>per user"]
    RuntimeState["settings_state<br/>gr.State"]
    
    ApplicationSettings["application<br/>BaseSettingGroup"]
    ReasoningSettings["reasoning<br/>SettingReasoningGroup"]
    IndexSettings["index<br/>BaseSettingGroup"]
    
    FlowSettings --> DefaultSettings
    DefaultSettings --> ApplicationSettings
    DefaultSettings --> ReasoningSettings
    DefaultSettings --> IndexSettings
    
    UserSettings --> RuntimeState
    DefaultSettings --> RuntimeState
    
    style FlowSettings fill:#fff2cc
    style RuntimeState fill:#d4e1f5
```

**Configuration Architecture**

Sources: [libs/ktem/ktem/app.py:66-80](), [libs/ktem/ktem/pages/settings.py:59-413]()

## Extension and Plugin System

Kotaemon implements a plugin architecture using the `pluggy` framework to support extensibility. The system discovers and loads extensions at runtime, allowing for modular functionality expansion.

```mermaid
graph TB
    PluginManager["pluggy.PluginManager<br/>Extension Discovery"]
    ExtensionProtocol["extension_protocol<br/>Hook Specifications"]
    
    Reasoning["Reasoning Extensions<br/>KH_REASONINGS"]
    Indexing["Index Extensions<br/>index_manager"]
    
    PluginManager --> ExtensionProtocol
    PluginManager --> Reasoning
    PluginManager --> Indexing
    
    Reasoning --> ReasoningComponents["reasoning components"]
    Indexing --> IndexManager["IndexManager"]
    
    ExtensionProtocol --> HookSpecs["ktem_declare_extensions()<br/>Hook Implementation"]
```

**Plugin Architecture**

The extension system supports:
- **Reasoning Extensions**: Custom QA pipeline implementations
- **Index Extensions**: Document processing and retrieval systems
- **UI Extensions**: Additional page components and interfaces

Sources: [libs/ktem/ktem/app.py:109-135](), [libs/ktem/ktem/app.py:95-108]()

## Application Lifecycle

The kotaemon application follows a structured initialization sequence that ensures proper component setup and event wiring.

| Phase | Methods Called | Purpose |
|-------|---------------|---------|
| Construction | `__init__()` | Initialize core components and settings |
| UI Building | `ui()` | Create Gradio interface components |
| Event Declaration | `declare_public_events()` | Register available events |
| Event Subscription | `subscribe_public_events()` | Wire event listeners |
| Event Registration | `register_events()` | Bind events to UI components |
| Finalization | `on_app_created()` | Complete initialization |

This lifecycle ensures that all components are properly initialized before event handling begins, preventing race conditions and ensuring consistent application state.

Sources: [libs/ktem/ktem/app.py:31-36](), [libs/ktem/ktem/app.py:175-221]()

---

