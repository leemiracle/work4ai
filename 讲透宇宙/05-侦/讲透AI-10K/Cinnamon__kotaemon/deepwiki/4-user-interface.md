<!-- source: DeepWiki mcp.deepwiki.com · repo Cinnamon/kotaemon · page 4 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/ktem/ktem/app.py](libs/ktem/ktem/app.py)
- [libs/ktem/ktem/assets/css/main.css](libs/ktem/ktem/assets/css/main.css)
- [libs/ktem/ktem/assets/js/main.js](libs/ktem/ktem/assets/js/main.js)
- [libs/ktem/ktem/db/base_models.py](libs/ktem/ktem/db/base_models.py)
- [libs/ktem/ktem/main.py](libs/ktem/ktem/main.py)
- [libs/ktem/ktem/pages/chat/__init__.py](libs/ktem/ktem/pages/chat/__init__.py)
- [libs/ktem/ktem/pages/chat/chat_panel.py](libs/ktem/ktem/pages/chat/chat_panel.py)
- [libs/ktem/ktem/pages/chat/control.py](libs/ktem/ktem/pages/chat/control.py)
- [libs/ktem/ktem/pages/settings.py](libs/ktem/ktem/pages/settings.py)
- [libs/ktem/ktem/reasoning/simple.py](libs/ktem/ktem/reasoning/simple.py)
- [libs/ktem/pyproject.toml](libs/ktem/pyproject.toml)

</details>



This document provides an overview of kotaemon's Gradio-based web interface, covering the page component system, tab navigation structure, and UI customization layer. It explains how the frontend is organized and how different UI components interact with each other and the backend systems.

For detailed information about specific interface components, see [Chat Interface](#4.1), [File Management UI](#4.2), [Resource Management](#4.3), and [Frontend Components](#4.4). For backend integration details, see [Application Framework](#2.2).

## UI Architecture Overview

**Overall UI System Architecture**

```mermaid
graph TB
    subgraph "Application Layer"
        BaseApp["BaseApp<br/>libs/ktem/ktem/app.py"]
        App["App<br/>libs/ktem/ktem/main.py"]
    end
    
    subgraph "Page Components"
        BasePage["BasePage<br/>Base Component Class"]
        ChatPage["ChatPage<br/>libs/ktem/ktem/pages/chat/__init__.py"]
        SettingsPage["SettingsPage<br/>libs/ktem/ktem/pages/settings.py"]
        ResourcesTab["ResourcesTab<br/>libs/ktem/ktem/pages/resources"]
        HelpPage["HelpPage<br/>libs/ktem/ktem/pages/help.py"]
    end
    
    subgraph "Chat Sub-Components"
        ChatPanel["ChatPanel<br/>libs/ktem/ktem/pages/chat/chat_panel.py"]
        ConversationControl["ConversationControl<br/>libs/ktem/ktem/pages/chat/control.py"]
        ChatSuggestion["ChatSuggestion<br/>libs/ktem/ktem/pages/chat/chat_suggestion.py"]
    end
    
    subgraph "UI Framework"
        GradioTabs["gr.Tabs<br/>Tab Navigation"]
        GradioComponents["gr.Components<br/>UI Elements"]
        StateManagement["gr.State<br/>State Variables"]
    end
    
    subgraph "Customization Layer"
        CSS["main.css<br/>Custom Styling"]
        JS["main.js<br/>UI Enhancement"]
        PDFViewer["pdf_viewer.js<br/>Document Display"]
    end
    
    BaseApp --> App
    App --> BasePage
    BasePage --> ChatPage
    BasePage --> SettingsPage
    BasePage --> ResourcesTab
    BasePage --> HelpPage
    
    ChatPage --> ChatPanel
    ChatPage --> ConversationControl
    ChatPage --> ChatSuggestion
    
    App --> GradioTabs
    GradioTabs --> GradioComponents
    GradioComponents --> StateManagement
    
    App --> CSS
    App --> JS
    App --> PDFViewer
```

Sources: [libs/ktem/ktem/app.py:19-325](), [libs/ktem/ktem/main.py:28-211](), [libs/ktem/ktem/pages/chat/__init__.py:200-1485]()

The kotaemon UI is built on a hierarchical component system using Gradio as the underlying web framework. The `BaseApp` class provides the foundation for application-level functionality, while `BasePage` serves as the base class for all page components.

## Page Component System

**Page Component Hierarchy and Event Flow**

```mermaid
graph TB
    subgraph "BaseApp Responsibilities"
        EventSystem["Event Declaration & Subscription<br/>declare_event(), subscribe_event()"]
        SettingsManagement["Settings State Management<br/>SettingGroup, gr.State"]
        IndexManager["Index Manager Integration<br/>IndexManager"]
        ExtensionSystem["Extension Registration<br/>pluggy.PluginManager"]
    end
    
    subgraph "BasePage Lifecycle"
        BuildUI["on_building_ui()<br/>Construct Gradio Components"]
        DeclareEvents["declare_public_events()<br/>Register Events"]
        SubscribeEvents["subscribe_public_events()<br/>Listen to Events"]
        RegisterEvents["on_register_events()<br/>Wire Event Handlers"]
        AppCreated["on_app_created()<br/>Final Initialization"]
    end
    
    subgraph "Component Communication"
        PublicEvents["Public Events<br/>Cross-Component Communication"]
        StateSharing["Shared State<br/>settings_state, user_id"]
        EventChaining["Event Chaining<br/>.then(), .success()"]
    end
    
    EventSystem --> PublicEvents
    SettingsManagement --> StateSharing
    
    BuildUI --> DeclareEvents
    DeclareEvents --> SubscribeEvents
    SubscribeEvents --> RegisterEvents
    RegisterEvents --> AppCreated
    
    PublicEvents --> EventChaining
    StateSharing --> EventChaining
```

Sources: [libs/ktem/ktem/app.py:136-162](), [libs/ktem/ktem/app.py:253-325]()

The page component system follows a structured lifecycle pattern. Each `BasePage` subclass implements specific lifecycle methods that are called in sequence during application initialization. This ensures proper component registration, event wiring, and state management.

| Lifecycle Method | Purpose | Timing |
|-----------------|---------|---------|
| `on_building_ui()` | Construct Gradio UI components | During page initialization |
| `declare_public_events()` | Register events for other components | After UI construction |
| `subscribe_public_events()` | Listen to events from other components | After event declaration |
| `on_register_events()` | Wire internal event handlers | After subscription |
| `on_app_created()` | Final initialization tasks | After app is fully constructed |

## Tab Navigation Structure

**Main Application Tab Layout**

```mermaid
graph LR
    subgraph "Core Tabs"
        LoginTab["login-tab<br/>LoginPage<br/>User Authentication"]
        ChatTab["chat-tab<br/>ChatPage<br/>Main Chat Interface"]
    end
    
    subgraph "Content Management"
        IndicesTab["indices-tab<br/>Index Pages<br/>File Management"]
        MultiIndex["Multiple Index Tabs<br/>Per-Index Management"]
    end
    
    subgraph "Configuration"
        ResourcesTab["resources-tab<br/>ResourcesTab<br/>Model Management"]
        SettingsTab["settings-tab<br/>SettingsPage<br/>User Preferences"]
    end
    
    subgraph "Support"
        HelpTab["help-tab<br/>HelpPage<br/>Documentation"]
    end
    
    subgraph "Conditional Logic"
        UserMgmt["f_user_management<br/>Show/Hide Login"]
        DemoMode["KH_DEMO_MODE<br/>Simplified Interface"]
        SSOEnabled["KH_SSO_ENABLED<br/>External Auth"]
    end
    
    UserMgmt --> LoginTab
    UserMgmt --> ChatTab
    DemoMode --> IndicesTab
    SSOEnabled --> ResourcesTab
    
    LoginTab --> ChatTab
    ChatTab --> IndicesTab
    IndicesTab --> ResourcesTab
    ResourcesTab --> SettingsTab
    SettingsTab --> HelpTab
```

Sources: [libs/ktem/ktem/main.py:42-122](), [libs/ktem/ktem/main.py:127-201]()

The application uses a tab-based navigation system implemented through Gradio's `gr.Tabs` component. Tab visibility is controlled by configuration flags and user authentication state. The tab structure adapts based on:

- **User Management**: When enabled, shows login tab initially and reveals other tabs after authentication
- **Demo Mode**: Simplifies interface by hiding file management and administrative features  
- **SSO Integration**: Modifies authentication flow and removes certain configuration options
- **Index Count**: Single index shows dedicated tab, multiple indices group under "Files" tab

## UI Customization Layer

**Frontend Enhancement Architecture**

```mermaid
graph TB
    subgraph "CSS Customization"
        MainCSS["main.css<br/>Core Styling"]
        GradioOverrides["Gradio Component Overrides<br/>Custom Appearance"]
        ResponsiveLayout["Responsive Layout<br/>Mobile & Desktop"]
        ThemeSupport["Dark/Light Theme<br/>CSS Variables"]
    end
    
    subgraph "JavaScript Enhancements"
        MainJS["main.js<br/>UI Interactions"]
        PDFViewerJS["pdf_viewer.js<br/>Document Display"]
        SVGPanZoom["svg-pan-zoom.min.js<br/>Chart Interaction"]
        ExternalLibs["External Libraries<br/>Tribute.js, MiniSearch, Markmap"]
    end
    
    subgraph "Dynamic Features"
        FileSearch["fullTextSearch()<br/>Evidence Highlighting"]
        ChatEnhancements["Chat Input Enhancements<br/>File Tagging, Auto-focus"]
        ModalSystem["PDF Modal System<br/>Document Preview"]
        LocalStorage["Browser Storage<br/>User Preferences"]
    end
    
    MainCSS --> GradioOverrides
    MainCSS --> ResponsiveLayout
    MainCSS --> ThemeSupport
    
    MainJS --> FileSearch
    MainJS --> ChatEnhancements
    MainJS --> ModalSystem
    MainJS --> LocalStorage
    
    PDFViewerJS --> ModalSystem
    ExternalLibs --> FileSearch
    ExternalLibs --> ChatEnhancements
```

Sources: [libs/ktem/ktem/assets/css/main.css:1-459](), [libs/ktem/ktem/assets/js/main.js:1-287](), [libs/ktem/ktem/assets/js/pdf_viewer.js]()

The UI customization layer enhances the base Gradio interface with custom styling and interactive features. Key enhancements include:

### CSS Customizations
- **Layout Control**: Custom height calculations using CSS variables (`--main-area-height`)
- **Component Overrides**: Hiding default Gradio elements (footer, sort buttons) and styling custom ones
- **Responsive Design**: Viewport-based sizing and mobile-friendly layouts
- **Theme Integration**: CSS variable-based theming for dark/light modes

### JavaScript Enhancements
- **Text Search**: Real-time evidence highlighting with `MiniSearch` integration
- **File Tagging**: Auto-complete file references in chat input using `Tribute.js`
- **PDF Integration**: Modal-based document viewing with `pdfjs-viewer-element`
- **UI State Management**: Browser localStorage for persistent user preferences

## Event Handling and State Management

**State Management and Event Flow**

```mermaid
graph TB
    subgraph "Application State"
        SettingsState["settings_state<br/>gr.State<br/>Global Configuration"]
        UserID["user_id<br/>gr.State<br/>Authentication State"]
        ConversationState["conversation_id<br/>gr.State<br/>Active Chat Session"]
    end
    
    subgraph "Page-Level State"
        ChatState["state_chat<br/>Chat Context"]
        RetrievalHistory["state_retrieval_history<br/>Evidence History"]
        PlotHistory["state_plot_history<br/>Visualization Data"]
        IndexInputs["_indices_input<br/>File Selection State"]
    end
    
    subgraph "Event Patterns"
        ChainedEvents["Event Chaining<br/>.then().success()"]
        ConditionalEvents["Conditional Logic<br/>if/else in handlers"]
        StreamingEvents["Streaming Updates<br/>Real-time Response"]
        ConcurrencyControl["Concurrency Limits<br/>concurrency_limit=20"]
    end
    
    subgraph "Cross-Component Events"
        PublicEventSystem["Public Event Declaration<br/>declare_event()"]
        EventSubscription["Event Subscription<br/>subscribe_event()"]
        EventExecution["Event Execution<br/>get_event()"]
    end
    
    SettingsState --> ChatState
    UserID --> ConversationState
    ConversationState --> RetrievalHistory
    
    ChainedEvents --> StreamingEvents
    ConditionalEvents --> ConcurrencyControl
    
    PublicEventSystem --> EventSubscription
    EventSubscription --> EventExecution
    EventExecution --> ChainedEvents
```

Sources: [libs/ktem/ktem/pages/chat/__init__.py:410-547](), [libs/ktem/ktem/app.py:136-162]()

State management in kotaemon follows a multi-layered approach:

### Application-Level State
- **Global Settings**: Managed through `settings_state` containing flattened configuration
- **User Authentication**: Tracked via `user_id` state for session management
- **Cross-Page Communication**: Public event system for component interaction

### Component-Level State  
- **Chat Context**: Conversation history, reasoning state, and UI preferences
- **File Management**: Selected indices, upload status, and file metadata
- **Evidence Tracking**: Retrieval history for citation display and plot data

### Event Handling Patterns
- **Event Chaining**: Sequential execution using `.then()` and `.success()` methods
- **Streaming Support**: Real-time updates for chat responses and file processing
- **Concurrency Control**: Limits on simultaneous operations to prevent UI blocking
- **Conditional Logic**: Dynamic event routing based on user permissions and configuration

The event system enables loose coupling between components while maintaining consistent state across the application. Components can subscribe to public events without direct dependencies, facilitating modular development and extension.

---

