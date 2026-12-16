<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 4 Frontend Architecture · fetched 2026-11-16 -->

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/colour.ts](static/colour.ts)
- [static/compiler-service.interfaces.ts](static/compiler-service.interfaces.ts)
- [static/event-hub.ts](static/event-hub.ts)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [static/settings.ts](static/settings.ts)
- [static/sharing.ts](static/sharing.ts)
- [static/themes.ts](static/themes.ts)
- [static/utils.ts](static/utils.ts)
- [static/widgets/alert.ts](static/widgets/alert.ts)
- [static/widgets/site-templates-widget.ts](static/widgets/site-templates-widget.ts)
- [test/static/utils-tests.ts](test/static/utils-tests.ts)
- [views/index.pug](views/index.pug)
- [views/popups/settings.pug](views/popups/settings.pug)
- [views/templates/panes/executor.pug](views/templates/panes/executor.pug)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This document details the client-side architecture of Compiler Explorer, focusing on the structure and interaction of UI components, the event system, and other frontend concerns. For information about server-side compilation processes, see [Compilation Pipeline](#3) and [BaseCompiler](#3.1).

## Core Technologies

The frontend relies on several key technologies, as defined in `package.json`:

- **Golden Layout (1.5.9)**: Manages UI layout and component containers
- **Monaco Editor (0.49.0)**: Provides code editing capabilities 
- **jQuery (3.7.1)**: Handles DOM manipulation
- **Bootstrap (4.6.2)**: Provides UI components and styling

## Frontend Architecture Overview

```mermaid
flowchart TD
    subgraph "Application Initialization"
        Main["main.ts"]
        Hub["Hub Class"]
        EventHub["EventHub Class"]
        Layout["GoldenLayout"]
    end
    
    subgraph "Core Components"
        Editor["Editor Panes"]
        Compiler["Compiler Panes"]
        Output["Output Views"]
        Settings["Settings"]
        Sharing["Sharing"]
    end
    
    Main --> Hub
    Hub --> EventHub
    Hub --> Layout
    Layout --> |"creates"| Editor
    Layout --> |"creates"| Compiler
    Layout --> |"creates"| Output
    EventHub <--> |"editorChange<br>compileResult"| Editor
    EventHub <--> |"compile<br>compileResult"| Compiler
    EventHub <--> |"compileResult"| Output
    EventHub <--> |"settingsChange"| Settings
    EventHub <--> |"displaySharingPopover"| Sharing
```

Sources: [static/main.ts](), [static/hub.ts](), [static/event-hub.ts]()

## Component System

### Golden Layout Integration

The application is built around Golden Layout, which provides a flexible, resizable grid of components. Each component (editors, compilers, etc.) is registered with Golden Layout and instantiated when needed.

```mermaid
classDiagram
    direction TB
    class Hub {
        +createEventHub()
        +setup(layout)
        +initialise()
        -deferredEmissions
        -deferred: boolean
    }
    
    class EventHub {
        +emit(event, args)
        +on(event, callback)
        +unsubscribe()
        -subscriptions
    }
    
    class GoldenLayout {
        +registerComponent(name, factory)
        +createDragSource(element, config)
        +on(event, callback)
        +root
    }
    
    class EditorPane {
        +monaco: MonacoEditor
        +getCurrentSource()
        +onCompileResult()
    }
    
    class CompilerPane {
        +compiler
        +onCompileResult()
        +setSource()
    }
    
    class Settings {
        +getStoredSettings()
        +setStoredSettings()
        +setSettings()
    }
    
    Hub *-- EventHub : creates
    Hub *-- GoldenLayout : initializes
    GoldenLayout *-- EditorPane : creates
    GoldenLayout *-- CompilerPane : creates
    EventHub -- EditorPane : communicates
    EventHub -- CompilerPane : communicates
    EventHub -- Settings : communicates
```

Sources: [static/hub.ts](), [static/event-hub.ts]()

### Component Types

Compiler Explorer uses several component types:

1. **Editor Panes**: Monaco-powered code editors
2. **Compiler Panes**: Display compilation results
3. **Executor Panes**: Run code and show output
4. **Tree/Multi-file Panes**: Manage multiple files
5. **Specialized Views**: AST, CFG, IR, optimization views

## Event System

The event system is central to Compiler Explorer's architecture, allowing components to communicate without tight coupling.

### EventHub

The `EventHub` class, defined in [static/event-hub.ts:49-92](), facilitates communication:

```typescript
export class EventHub {
    public emit<E extends keyof EventMap>(event: E, ...args: Parameters<EventMap[E]>): void {
        if (this.hub.deferred) {
            this.hub.deferredEmissions.push([event, ...args] as unknown as EventDescriptor);
        } else {
            this.layoutEventHub.emit(event, ...args);
        }
    }

    public on<T extends keyof EventMap, C = any>(event: T, callback: EventMap[T], context?: C): void {
        this.layoutEventHub.on(event, callback, context);
        this.subscriptions.push({evt: event, fn: callback, ctx: context});
    }

    public unsubscribe(): void {
        for (const subscription of this.subscriptions) {
            try {
                this.layoutEventHub.off(subscription.evt, subscription.fn, subscription.ctx);
            } catch (e) {
                // Error handling
            }
        }
        this.subscriptions = [];
    }
}
```

### Common Events

Key events include:

- `editorChange`: Triggered when editor content changes
- `compileResult`: When compilation completes
- `settingsChange`: When user settings are updated
- `themeChange`: When the theme is changed

### Event Flow Example

```mermaid
sequenceDiagram
    participant Editor as "EditorPane"
    participant Hub as "EventHub"
    participant CompSvc as "CompilerService"
    participant CompPane as "CompilerPane"
    
    Editor->>Hub: emit("editorChange", source)
    Hub->>CompSvc: on("editorChange", callback)
    Note over CompSvc: Check if autoCompile enabled
    CompSvc->>CompSvc: compile(source)
    CompSvc->>Hub: emit("compileResult", result)
    Hub->>CompPane: on("compileResult", callback)
    CompPane->>CompPane: updateDisplay(result)
    Hub->>Editor: on("compileResult", callback)
    Editor->>Editor: highlightLines(result)
```

Sources: [static/event-hub.ts]()

## Core UI Components

### Editor Pane

The Editor Pane uses Monaco Editor with features like:

- Syntax highlighting for 50+ languages
- Code completion
- Error highlighting
- Line numbering
- Code folding

### Compiler Pane

The Compiler Pane displays compilation output:

- Assembly code with syntax highlighting
- Compiler warnings and errors
- Source-to-assembly line mappings

### Specialized Panes

Specialized panes include:

- **AST View**: Abstract Syntax Tree visualization
- **CFG View**: Control Flow Graph visualization
- **IR View**: Intermediate Representation display
- **Optimization View**: Shows compiler optimizations

## Settings Management

### Settings System

The Settings system ([static/settings.ts:40-80]()) handles user preferences:

```typescript
export interface SiteSettings {
    autoCloseBrackets: boolean;
    autoCloseQuotes: boolean;
    autoSurround: boolean;
    // Many more settings...
    theme: Themes | undefined;
    useVim: boolean;
    wordWrap: boolean;
}
```

Settings are persisted in local storage:

```typescript
public static getStoredSettings(): SiteSettings {
    return JSON.parse(localStorage.get('settings', '{}'));
}

public static setStoredSettings(newSettings: SiteSettings) {
    localStorage.set('settings', JSON.stringify(newSettings));
}
```

### Settings UI

The settings UI ([views/popups/settings.pug]()) organizes options into categories:

- Colouring
- Site behaviour
- Keybindings
- Editor
- Compilation

## Theming System

### Theme Configuration

The theme system ([static/themes.ts:42-92]()) supports multiple themes:

```typescript
export const themes: Record<Themes, Theme> = {
    default: {
        path: 'default', id: 'default', name: 'Light',
        mainColor: '#f2f2f2', monaco: 'ce',
    },
    dark: {
        path: 'dark', id: 'dark', name: 'Dark',
        mainColor: '#333333', monaco: 'ce-dark',
    },
    // Additional themes...
};
```

### Color Schemes

Color schemes ([static/colour.ts:48-86]()) are used for highlighting related code:

```typescript
export const schemes: ColourSchemeInfo[] = [
    {name: 'rainbow', desc: 'Rainbow 1', count: 12, themes: ['default']},
    {name: 'earth', desc: 'Earth tones (colourblind safe)', 
     count: 9, themes: ['default']},
    // Additional schemes...
];
```

## Sharing Functionality

### URL Serialization

The Sharing system ([static/sharing.ts:346-367]()) serializes the application state into URLs:

```typescript
private static getLinks(config: any, currentBind: LinkType, done: CallableFunction): void {
    const root = window.httpRoot;
    switch (currentBind) {
        case LinkType.Short:
            Sharing.getShortLink(config, root, done);
            return;
        case LinkType.Full:
            done(null, window.location.origin + root + '#' + url.serialiseState(config), false);
            return;
        case LinkType.Embed:
            // Embedding code...
            return;
    }
}
```

### Short Links

Short links are generated by sending the state to the server:

```typescript
private static getShortLink(config: any, root: string, done: CallableFunction): void {
    const useExternalShortener = options.urlShortenService !== 'default';
    const data = JSON.stringify({
        config: useExternalShortener ? url.serialiseState(config) : config,
    });
    $.ajax({
        type: 'POST',
        url: window.location.origin + root + 'api/shortener',
        // ...
        success: (result: any) => {
            done(null, result.url, pushState, true);
        },
        // ...
    });
}
```

## Templates System

The Templates system allows users to save and load predefined layouts.

### Site Templates

Site templates are predefined configurations that users can load:

```typescript
async populateSiteTemplates() {
    const templatesConfig = await this.getTemplates();
    const siteTemplatesList = $('#site-templates-list');
    siteTemplatesList.empty();
    for (const [name, data] of Object.entries(templatesConfig.templates)) {
        siteTemplatesList.append(
            '<li>' +
            `<div class="title" data-data="${data}" data-name="${name}">${escapeHTML(name)}</div>` +
            '</li>',
        );
    }
    // Additional setup...
}
```

### User Templates

Users can save their current layout as a template:

```typescript
saveCurrentAsTemplate() {
    const config = this.layout.toConfig();
    const data = url.serialiseState(config);
    this.alertSystem.enterSomething('Template Name', '', '', {
        yes: name => {
            const userTemplates = JSON.parse(
                localStorage.get('userSiteTemplates', '{}')
            );
            // Save template
            userTemplates[`t${timestamp}`] = {
                title: unwrapString(name),
                data,
            };
            localStorage.set('userSiteTemplates', JSON.stringify(userTemplates));
            this.populateUserTemplates();
        },
    });
}
```

Sources: [static/widgets/site-templates-widget.ts:59-76]()

## Monaco Editor Integration

Monaco Editor is deeply integrated into Compiler Explorer:

### Editor Configuration

Monaco Editor instances are configured with:
- Custom themes matching the site theme
- Language-specific settings
- Syntax highlighting rules
- Key bindings

### Quick Fixes and Code Actions

The system supports quick fixes through Monaco's Code Actions API:

```typescript
export function registerQuickFixesForCompiler(
    compilerId: number,
    editorModel: monaco.editor.ITextModel,
    fixes: monaco.languages.CodeAction[],
): void {
    const item = _.find(registeredQuickFixes, (item: RegisteredQuickFixes): boolean => {
        return item.compilerId === compilerId;
    });

    if (item) {
        item.fixes = fixes;
    } else {
        registeredQuickFixes.push({
            compilerId: compilerId,
            editorModel: editorModel,
            fixes: fixes,
        });
    }
}
```

Sources: [static/quick-fixes-handler.ts:37-55]()

## Navigation and UI Structure

The main UI is structured as follows:

```mermaid
flowchart TD
    Navbar["Navbar (Logo, Menus)"]
    MainContent["Main Content Area (GoldenLayout)"]
    Settings["Settings Dialog"]
    SharingDialog["Sharing Dialog"]
    Templates["Templates Dialog"]
    
    Navbar -->|"Add..." button| MainContent
    Navbar -->|"Settings" button| Settings
    Navbar -->|"Share" button| SharingDialog
    Navbar -->|"Templates" button| Templates
    
    subgraph "MainContent"
        Editor["Editor Panes"]
        Compiler["Compiler Panes"]
        Executor["Executor Panes"]
        SpecializedViews["Specialized Views"]
    end
    
    Settings -->|"Apply settings"| MainContent
```

Sources: [views/index.pug]()

## Bootstrap Process

The application initialization follows these steps:

1. Load the HTML page from the server
2. Execute `main.ts`, which:
   - Loads settings from local storage
   - Initializes the `Hub` object
   - Creates the Golden Layout instance
   - Registers component types
   - Sets up event listeners
   - Either loads a saved state from the URL or creates a default layout
3. Components are created and initialized
4. The application becomes interactive

Sources: [webpack.config.esm.ts:104-105]()

## Conclusion

The Compiler Explorer frontend architecture provides a flexible, component-based system built around Golden Layout, Monaco Editor, and an event-driven communication model. This design enables a rich environment for exploring compilation across many languages.

For information about backend systems, see the related wiki pages on [Compilation Pipeline](#3) and [BaseCompiler](#3.1).

---

