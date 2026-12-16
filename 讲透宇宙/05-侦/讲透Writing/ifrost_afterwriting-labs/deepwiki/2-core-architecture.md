<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/bootstrap.js
- js/plugin/editor/controller/editor-controller.js
- js/plugin/editor/editor-plugin.js
- js/plugin/editor/view/editor-view-presenter.js
- js/plugin/io/io-plugin.js
- js/plugin/preview/preview-plugin.js
- js/plugin/settings/controller/settings-controller.js
- js/plugin/settings/settings-plugin.js
- js/plugin/stats/stats-plugin.js
- js/view/app-view.js
- test/acceptance/setup.js

</details>



## Introduction

This document explains the fundamental architectural patterns and design of the afterwriting-labs application. It describes the key components, their interactions, and the core design principles that form the foundation of the system. For information about specific features like the Fountain Parser or PDF generation, see [Features](#3).

## Architectural Overview

AfterWriting Labs is built using a modular, plugin-based architecture centered around the Protoplast framework, which provides dependency injection and component management capabilities. The system follows the Model-View-Presenter (MVP) pattern for UI components and uses a publish-subscribe pattern for communication between components.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "Application Initialization"
        Bootstrap["Bootstrap"]
        Config["Config"]
    end

    subgraph "Foundation Layer"
        Context["Protoplast Context"]
        EventBus["Event Bus (pub/sub)"]
    end

    subgraph "Core System"
        Plugin["Plugin System"]
        AppView["App View"]
    end

    subgraph "Plugins"
        EditorPlugin["Editor Plugin"]
        IoPlugin["IO Plugin"]
        PreviewPlugin["Preview Plugin"]
        StatsPlugin["Stats Plugin"]
        SettingsPlugin["Settings Plugin"]
    end

    Bootstrap --> Context
    Bootstrap --> AppView
    Bootstrap --> EventBus
    Context --> Plugin
    Config --> Context
    Plugin --> EditorPlugin
    Plugin --> IoPlugin
    Plugin --> PreviewPlugin
    Plugin --> StatsPlugin
    Plugin --> SettingsPlugin
    AppView --> BubbleTheme["Bubble Theme"]
```

Sources: [js/bootstrap.js](), [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js](), [js/view/app-view.js]()

## Bootstrap System

The Bootstrap system initializes the application, sets up the dependency injection context, and renders the main view. It's implemented in [js/bootstrap.js]() and follows a specific sequence of operations:

1. Create and configure a Protoplast Context for dependency injection
2. Register components with the Context
3. Build the Context to resolve dependencies
4. Create and render the main view
5. Publish the 'app/init' event to trigger plugin initialization

### Bootstrap Sequence Diagram

```mermaid
sequenceDiagram
    participant App as "Application Entry"
    participant Bootstrap as "Bootstrap"
    participant Context as "Protoplast Context"
    participant Config as "Config"
    participant MainView as "Main View"
    participant Plugins as "Plugins"

    App->>Bootstrap: init(Config)
    Bootstrap->>Bootstrap: _bootstrap(Config)
    Bootstrap->>Context: create()
    Bootstrap->>Config: init(context)
    Bootstrap->>Context: register(this)
    Bootstrap->>Context: build()
    Context-->>Bootstrap: _onContextReady()
    Bootstrap->>MainView: create()
    Bootstrap->>App: pub('app/init')
    App->>Plugins: initialize
```

Sources: [js/bootstrap.js:19-53](), [test/acceptance/setup.js:5-14]()

Key aspects of the Bootstrap implementation:

1. The `init` method receives a `Config` object that specifies what components to register with the context
2. The `_bootstrap` method creates the Protoplast Context and initializes it
3. The `_onContextReady` handler creates the main view when dependencies are resolved
4. Finally, it publishes the 'app/init' event to trigger initialization of other components

## Plugin Architecture

The application's functionality is organized into plugins that encapsulate specific features. Each plugin is responsible for registering its components (controllers, models, views) with the Protoplast Context.

### Plugin System Diagram

```mermaid
graph TD
    subgraph "Core Plugin Infrastructure"
        Plugin["Core Plugin Base Class"]
    end

    subgraph "Feature Plugins"
        EditorPlugin["Editor Plugin"]
        IoPlugin["IO Plugin"]
        PreviewPlugin["Preview Plugin"]
        StatsPlugin["Stats Plugin"]
        SettingsPlugin["Settings Plugin"]
    end

    subgraph "Plugin Components (Example: Editor)"
        EditorPlugin --> EditorModel["Editor Model"]
        EditorPlugin --> EditorController["Editor Controller"]
        EditorPlugin --> InitEditorController["Init Editor Controller"]
    end

    Plugin --> EditorPlugin
    Plugin --> IoPlugin
    Plugin --> PreviewPlugin
    Plugin --> StatsPlugin
    Plugin --> SettingsPlugin
```

Sources: [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js]()

Each plugin typically consists of:

1. A main plugin class that extends the core `Plugin` class
2. An initialization controller that sets up the plugin
3. Domain-specific controllers that implement the plugin's functionality
4. Models that store the plugin's data

For example, the Editor Plugin [js/plugin/editor/editor-plugin.js:8-19]() registers:
- `InitEditorController` - handles plugin initialization
- `EditorModel` - stores editor state (cursor position, settings)
- `EditorController` - implements editor operations (auto-save, sync)

## Dependency Injection

The application uses Protoplast's Context for dependency injection. Components declare their dependencies using the `inject` property, and the Context resolves and injects these dependencies at runtime.

### Dependency Injection Diagram

```mermaid
graph TD
    subgraph "Protoplast Context"
        Registration["Component Registration"]
        Resolution["Dependency Resolution"]
        Injection["Dependency Injection"]
    end

    subgraph "Component"
        DependencyDeclaration["Dependency Declaration"]
        ComponentMethods["Component Methods"]
    end

    subgraph "Dependency Types"
        NamedDependency["Named Dependency: inject: 'name'"]
        TypeDependency["Type Dependency: inject: Type"]
    end

    Registration --> NamedRegistration["context.register('name', instance)"]
    Registration --> TypeRegistration["context.register(instance)"]

    DependencyDeclaration --> NamedDependency
    DependencyDeclaration --> TypeDependency

    Resolution --> DependencyDeclaration
    Injection --> ComponentMethods
```

Sources: [js/plugin/editor/controller/editor-controller.js:14-34](), [js/plugin/settings/controller/settings-controller.js:8-26]()

Example of dependency declaration from `EditorController` [js/plugin/editor/controller/editor-controller.js:14-34]():

```
pub: {
    inject: 'pub'
},
scriptModel: {
    inject: 'script'
},
ioModel: {
    inject: IoModel
},
editorModel: {
    inject: EditorModel
},
themeController: {
    inject: ThemeController
}
```

The Context supports two types of dependency injection:
1. **Named dependencies** - injected by name (e.g., 'pub', 'script')
2. **Type dependencies** - injected by type (e.g., IoModel, EditorModel)

## Model-View-Presenter Pattern

The UI components follow the Model-View-Presenter (MVP) pattern, which separates the UI (View) from the data (Model) with a Presenter that handles the interaction logic.

### Model-View-Presenter Diagram

```mermaid
graph TD
    subgraph "MVP Components"
        Model["Model (Data)"]
        View["View (UI)"]
        Presenter["Presenter (Logic)"]
    end

    subgraph "Communication"
        ViewEvents["View Events"]
        ModelEvents["Model Events"]
        ViewUpdate["View Updates"]
        ModelUpdate["Model Updates"]
    end

    View -- "Triggers" --> ViewEvents
    ViewEvents -- "Handled by" --> Presenter
    Presenter -- "Updates" --> Model
    Model -- "Triggers" --> ModelEvents
    ModelEvents -- "Handled by" --> Presenter
    Presenter -- "Updates" --> View

    View -- "Declares presenter in $meta" --> Presenter
    Presenter -- "Injected with" --> Model
    Presenter -- "References" --> View
```

Sources: [js/plugin/editor/view/editor-view-presenter.js](), [js/view/app-view.js]()

The MVP pattern in the application works as follows:

1. **View** - Renders the UI and captures user interactions
   - Declares its presenter in the `$meta` property
   - Triggers events when the user interacts with it

2. **Presenter** - Contains the interaction logic
   - Is injected with the model and references the view
   - Handles view events and updates the model
   - Observes model changes and updates the view

3. **Model** - Contains the application data
   - Stores the state and business logic
   - Triggers events when its data changes

Example MVP implementation from `EditorViewPresenter` [js/plugin/editor/view/editor-view-presenter.js:27-68]():

```
init: function() {
    BaseSectionViewPresenter.init.call(this);
    // Handle view events
    this.view.on('editorContentChanged', this._editorContentChanged, this);
    // Bind model to view
    Protoplast.utils.bindProperty(this.editorModel, 'isSyncEnabled', this.view, 'isSyncEnabled');
    // Observe model changes
    Protoplast.utils.bind(this.scriptModel, 'script', function() {
        this.view.content = this.scriptModel.script;
    }.bind(this));
}
```

## Event System

The application uses a publish-subscribe (pub/sub) pattern for communication between components. This enables loose coupling and modular design.

### Event System Diagram

```mermaid
graph LR
    subgraph "Components"
        Publisher["Publisher Component"]
        Subscriber1["Subscriber Component 1"]
        Subscriber2["Subscriber Component 2"]
    end

    subgraph "Event Bus"
        Events["Event Registry"]
        Dispatch["Event Dispatcher"]
    end

    Publisher -- "pub('event/name', data)" --> Dispatch
    Dispatch -- "Notify" --> Events
    Events -- "Trigger handlers" --> Subscriber1
    Events -- "Trigger handlers" --> Subscriber2

    Subscriber1 -- "sub: 'event/name'" --> Events
    Subscriber2 -- "subscribe('event/name', handler)" --> Events
```

Sources: [js/bootstrap.js:47](), [js/plugin/settings/controller/settings-controller.js:37-50](), [js/plugin/editor/controller/editor-controller.js:97-102]()

Components can interact with the event system in several ways:

1. **Publishing events** - Components can publish events using the `pub` function:
   ```
   this.pub('app/init');
   ```

2. **Subscribing to events** - Components can subscribe to events using a declaration:
   ```
   _loadSettings: {
       sub: 'app/init',
       value: function() {
           // Handle event
       }
   }
   ```

Common events in the system include:
- `app/init` - Published by Bootstrap when the application initializes
- `plugin/editor/auto-save/enabled` - Published when auto-save is enabled
- `plugin/editor/auto-reload/enabled` - Published when auto-reload is enabled

## Component System

The UI is built using Protoplast's component system. Components are self-contained UI elements with their own HTML template, lifecycle methods, and child components.

### Component System Diagram

```mermaid
graph TD
    subgraph "Component Hierarchy"
        ProtoplastComponent["Protoplast.Component"]
        AppView["App View"]
        Theme["Bubble Theme"]
        Section1["Editor Section"]
        Section2["Preview Section"]
        Section3["Stats Section"]
    end

    subgraph "Component Structure"
        HTMLTemplate["HTML Template"]
        ChildComponents["Child Components"]
        Lifecycle["Lifecycle Methods"]
    end

    ProtoplastComponent --> AppView
    AppView --> Theme
    Theme --> Section1
    Theme --> Section2
    Theme --> Section3

    HTMLTemplate -- "Defines" --> ProtoplastComponent
    ChildComponents -- "Contained in" --> ProtoplastComponent
    Lifecycle -- "Manages" --> ProtoplastComponent
    Lifecycle --> Init["init()"]
    Lifecycle --> Destroy["destroy()"]
```

Sources: [js/view/app-view.js:12-53]()

Components in the application are defined using Protoplast's component system:

1. **HTML Template** - Each component defines its HTML structure using the `html` property
2. **Child Components** - Components can contain child components declared as properties
3. **Lifecycle Methods** - Components have lifecycle methods like `init` and `destroy`

Example component definition from `AppView` [js/view/app-view.js:12-53]():

```
var AppView = Protoplast.Component.extend({
    $meta: {
        presenter: AppViewPresenter
    },
    html: '<div class="app"><div data-comp="theme"></div></div>',
    theme: {
        component: BubbleTheme
    },
    init: function() {
        $('.loader').remove();
    },
    destroy: function() {
        Protoplast.Component.destroy.call(this);
        $.jstree.destroy();
        this._cleanUpJsTree();
        $.prompt.close();
    }
});
```

## Code Organization

The codebase is organized hierarchically by feature, using AMD modules with RequireJS.

### Code Structure Diagram

```mermaid
graph TD
    subgraph "Core Framework"
        Bootstrap["bootstrap.js"]
        Core["core/*.js"]
        Utils["utils/*.js"]
    end

    subgraph "Plugins"
        PluginEditor["plugin/editor/*.js"]
        PluginIO["plugin/io/*.js"]
        PluginPreview["plugin/preview/*.js"]
        PluginStats["plugin/stats/*.js"]
        PluginSettings["plugin/settings/*.js"]
    end

    subgraph "Plugin Structure"
        PluginMain["plugin/feature/feature-plugin.js"]
        Controllers["plugin/feature/controller/*.js"]
        Models["plugin/feature/model/*.js"]
        Views["plugin/feature/view/*.js"]
    end

    subgraph "UI Theme"
        ThemeMain["theme/aw-bubble/view/main.js"]
        ThemeControllers["theme/aw-bubble/controller/*.js"]
        ThemeViews["theme/aw-bubble/view/*.js"]
    end

    Core --> PluginEditor
    Core --> PluginIO
    Core --> PluginPreview
    Core --> PluginStats
    Core --> PluginSettings

    PluginEditor --> PluginMain
    PluginMain --> Controllers
    PluginMain --> Models
    PluginMain --> Views
```

Sources: [js/bootstrap.js](), [js/plugin/editor/editor-plugin.js](), [js/plugin/io/io-plugin.js](), [js/plugin/preview/preview-plugin.js](), [js/plugin/stats/stats-plugin.js](), [js/plugin/settings/settings-plugin.js]()

The codebase follows these organizational principles:

1. **AMD Modules** - Each file is an AMD module, loaded using RequireJS
2. **Feature-Based Organization** - Code is organized by feature (plugins)
3. **Consistent Structure** - Plugins follow a consistent structure:
   - Main plugin file that registers components
   - Controllers that implement plugin logic
   - Models that store plugin data
   - Views that render the UI

This organization promotes modularity and makes the code easier to understand and maintain.

## Summary

The afterwriting-labs architecture is built around several key principles:

1. **Modular Plugin-Based Design** - Functionality is encapsulated in plugins
2. **Dependency Injection** - Components declare dependencies that are injected at runtime
3. **Model-View-Presenter Pattern** - UI components follow the MVP pattern for separation of concerns
4. **Event-Based Communication** - Components communicate through events for loose coupling
5. **Component-Based UI** - The UI is composed of self-contained components

These architectural choices promote maintainability, testability, and extensibility, making the application robust and flexible. For more details on the plugin architecture, see [Plugin Architecture](#2.2).

---

