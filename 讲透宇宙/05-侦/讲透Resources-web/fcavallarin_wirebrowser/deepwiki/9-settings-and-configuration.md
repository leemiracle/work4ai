<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 9 Settings and Configuration · fetched 2026-11-16 -->

# Settings and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/pages-manager.js](src/app/pages-manager.js)
- [src/app/settings/defaults.js](src/app/settings/defaults.js)
- [src/gui/components/settings-modal.jsx](src/gui/components/settings-modal.jsx)

</details>



This page documents the settings and configuration system in Wirebrowser, including the settings architecture, data structure, persistence model, and how settings are accessed and modified throughout the application. It provides an overview of how configuration flows from storage through the Settings Manager to various consumers.

For details on specific browser launch options and DevTools configuration, see [Global Browser Settings](#9.1). For module-specific configuration options, see [Module Settings](#9.2). For the graphical interface used to modify settings, see [Settings UI](#9.3).

---

## Purpose and Scope

The settings system in Wirebrowser controls:

- Browser launch configuration (data directory, cache, DevTools, proxy)
- Network interception rules (scope, block filters)
- Module visibility and behavior (Memory, Automation, API Collection)
- Global variables used for substitution in requests and scripts

Settings are hierarchical, persisted to disk, and accessible both from the UI and programmatically from within the codebase. Some settings require a browser restart to take effect, while others apply immediately.

---

## Settings Architecture

The settings system follows a centralized architecture where all configuration is managed by a Settings Manager and distributed to consumers throughout the application.

### Settings Flow Diagram

```mermaid
graph TB
    Defaults["defaults.js<br/>Default Configuration"]
    Storage["lowdb<br/>Persistent Storage"]
    Manager["Settings Manager"]
    GlobalSettings["Global Settings<br/>browser, variables"]
    ModuleSettings["Module Settings<br/>network, memory, automation"]
    
    UI["Settings Modal UI<br/>settings-modal.jsx"]
    UIEvents["UI Events Bus"]
    
    MainProcess["main.js<br/>Browser Launch"]
    NetworkMod["Network Module<br/>Interception Rules"]
    MemoryMod["Memory Module<br/>Help Visibility"]
    AutoMod["Automation Module<br/>Script Config"]
    
    Defaults --> Manager
    Storage --> Manager
    Manager --> GlobalSettings
    Manager --> ModuleSettings
    
    UI --> UIEvents
    UIEvents --> Manager
    Manager --> Storage
    
    GlobalSettings --> MainProcess
    GlobalSettings --> AutoMod
    ModuleSettings --> NetworkMod
    ModuleSettings --> MemoryMod
    ModuleSettings --> AutoMod
    
    Manager -.read.-> UI
```

**Sources:** [src/app/settings/defaults.js:1-60](), [src/gui/components/settings-modal.jsx:1-227]()

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| `defaults.js` | Defines default configuration values | [src/app/settings/defaults.js:1-60]() |
| Settings Manager | Manages settings persistence and distribution | Referenced in architecture diagrams |
| lowdb | Provides persistent storage for settings | External dependency |
| Settings Modal UI | Graphical interface for configuration | [src/gui/components/settings-modal.jsx:163-225]() |
| UI Events Bus | Mediates settings updates between UI and backend | Core infrastructure |

---

## Settings Data Structure

Settings are organized hierarchically under a root `settings` object with two main branches: `global` and module-specific settings.

### Hierarchical Structure

```mermaid
graph TB
    Root["settings"]
    
    Global["global"]
    Network["network"]
    Memory["memory"]
    Automation["automation"]
    APICollection["apicollection"]
    
    Browser["browser<br/>openDevTools<br/>dataDir<br/>disableCache<br/>proxyServer"]
    Variables["variables<br/>{'{'}name: value{'}'}"]
    
    Interceptor["interceptor"]
    BlockFilters["blockFilters<br/>enabled<br/>reqType<br/>pageId<br/>actions<br/>urlFilter"]
    Scope["scope<br/>prefixes<br/>reqType"]
    
    MemHelp["visibleHelpTabs<br/>['search-snapshot',<br/>'live-objects',<br/>'origin-trace']"]
    
    AutoHelp["visibleHelpTabs<br/>['scripts',<br/>'pptrscripts']"]
    
    APIHelp["visibleHelpTabs<br/>['apicollection']"]
    
    Root --> Global
    Root --> Network
    Root --> Memory
    Root --> Automation
    Root --> APICollection
    
    Global --> Browser
    Global --> Variables
    
    Network --> Interceptor
    Interceptor --> BlockFilters
    Interceptor --> Scope
    
    Memory --> MemHelp
    Automation --> AutoHelp
    APICollection --> APIHelp
```

**Sources:** [src/app/settings/defaults.js:1-60]()

### Default Configuration Values

The complete default configuration is defined in [src/app/settings/defaults.js:1-60](). Key defaults include:

**Global Settings:**
- `openDevTools`: `false` - DevTools are closed by default
- `dataDir`: `""` - Empty string means ephemeral browser session
- `disableCache`: `true` - Cache disabled to prevent interception issues

**Network Settings:**
- Block filters enabled by default for `script`, `xhr`, `fetch` types
- Scope includes all request types: `image`, `script`, `xhr`, `stylesheet`, `media`, `font`, `texttrack`, `document`, `fetch`, `eventsource`, `websocket`, `manifest`, `other`

**Module Settings:**
- Each module has `visibleHelpTabs` controlling which help panels appear in the UI

---

## Settings Persistence and Lifecycle

### Storage Mechanism

Settings are persisted using `lowdb`, a lightweight JSON database. The Settings Manager handles:

1. **Initialization** - Loading settings from disk or falling back to defaults
2. **Updates** - Writing changes to disk when settings are modified
3. **Validation** - Ensuring settings conform to expected structure

### Update Flow

```mermaid
sequenceDiagram
    participant User
    participant SettingsUI as "Settings Modal UI"
    participant Form as "Ant Design Form"
    participant UIEvents as "UI Events Bus"
    participant Manager as "Settings Manager"
    participant Storage as "lowdb Storage"
    participant Consumers as "Module Consumers"
    
    User->>SettingsUI: Open settings modal
    SettingsUI->>Manager: Request current settings
    Manager->>SettingsUI: Return settings object
    SettingsUI->>Form: Populate form fields
    
    User->>Form: Modify settings
    User->>SettingsUI: Click "Save"
    
    SettingsUI->>SettingsUI: Validate form data
    
    alt Validation fails
        SettingsUI->>User: Show error notification
    else Validation succeeds
        SettingsUI->>UIEvents: Dispatch settings update
        UIEvents->>Manager: Update settings
        Manager->>Storage: Persist to disk
        Manager->>Consumers: Notify of changes
        SettingsUI->>User: Close modal
    end
```

**Sources:** [src/gui/components/settings-modal.jsx:184-195]()

### Runtime vs Restart-Required Settings

| Setting Type | Application Timing | Example |
|--------------|-------------------|---------|
| Runtime | Applied immediately | Variable definitions, block filters |
| Restart-Required | Require browser restart | `dataDir`, `proxyServer`, `disableCache` |

Browser-related settings that control Chromium launch parameters require a restart because they are passed to Puppeteer during browser initialization. The Settings UI displays a warning for restart-required settings and provides a "Save and Restart Browser" button [src/gui/components/settings-modal.jsx:115-118]().

---

## Accessing Settings in Code

### Settings Manager API

The Settings Manager (not directly visible in provided files but referenced in diagrams) provides methods for:

- **Reading settings**: Retrieve current configuration values
- **Updating settings**: Modify specific settings paths
- **Subscribing to changes**: React to settings updates

### Settings in React Components

React components access settings through the `useGlobal()` context hook [src/gui/components/settings-modal.jsx:4]():

```javascript
const { settings, updateSettings } = useGlobal();
```

The `updateSettings` function accepts a path and value:

```javascript
updateSettings("global.browser", form.getFieldsValue());
```

**Sources:** [src/gui/components/settings-modal.jsx:96-118]()

### Settings in Backend Modules

Backend modules receive settings through the Settings Manager. Each module queries the settings it needs:

- **Network Module**: Reads `settings.network.interceptor` for scope and block filters
- **Memory Module**: Reads `settings.memory.visibleHelpTabs` for UI configuration
- **Automation Module**: Reads `settings.automation` and `settings.global.variables`

---

## Global Variables

Global variables are user-defined key-value pairs stored in `settings.global.variables`. They serve two purposes:

1. **Template substitution** in network requests and headers (see [Variable Substitution System](#13.3))
2. **Programmatic access** in automation scripts via `Utils.getVar(name)`

### Variables Editor

The Variables Editor in the Settings Modal [src/gui/components/settings-modal.jsx:9-91]() provides a table-based interface for managing variables:

**Features:**
- Add/edit/delete variable entries
- Duplicate name validation
- Inline editing with Ant Design table component

**Variable Syntax:**
- Variables in templates: `{{variableName}}`
- Literal display (escaping): `{{=variableName}}`

### Variables Data Flow

```mermaid
graph LR
    User["User Input"]
    VarEditor["VariablesEditor<br/>Component"]
    TableRef["tableRef.current<br/>AG Grid Table"]
    SettingsModal["SettingsModal<br/>saveSettings()"]
    GlobalContext["useGlobal()<br/>updateSettings()"]
    SettingsManager["Settings Manager"]
    
    User --> VarEditor
    VarEditor --> TableRef
    TableRef --> SettingsModal
    SettingsModal --> GlobalContext
    GlobalContext --> SettingsManager
    
    SettingsManager -.read by.-> NetworkMod["Network Requests"]
    SettingsManager -.read by.-> AutoScripts["Automation Scripts<br/>Utils.getVar()"]
```

**Sources:** [src/gui/components/settings-modal.jsx:9-91]()

The Variables Editor uses an imperative handle pattern [src/gui/components/settings-modal.jsx:40-57]() to extract data from the table when saving. It validates that variable names are unique before returning the data.

---

## Browser Configuration

Browser settings control Chromium launch parameters and behavior. These are managed in the `settings.global.browser` object.

### Browser Settings Form

The `GeneralSettings` component [src/gui/components/settings-modal.jsx:94-161]() provides form fields for:

| Field | Type | Purpose |
|-------|------|---------|
| `openDevTools` | Boolean Switch | Opens DevTools on each browser window |
| `proxyServer` | Text Input | HTTP proxy server address (e.g., `localhost:8080`) |
| `dataDir` | File Path | Persistent data folder for browser session |
| `disableCache` | Boolean Switch | Disables browser cache (recommended for interception) |

**Cache Recommendation:**  
The UI includes a warning [src/gui/components/settings-modal.jsx:149-151]() recommending that cache be disabled because some intercepted requests may fail when caching is enabled.

### Browser Restart Flow

```mermaid
sequenceDiagram
    participant User
    participant Form as "Browser Settings Form"
    participant Context as "Global Context"
    participant UIEvents as "UI Events Bus"
    participant Main as "main.js"
    participant Browser as "Puppeteer Browser"
    
    User->>Form: Modify browser settings
    User->>Form: Click "Save and Restart"
    
    Form->>Context: updateSettings("global.browser", values)
    Form->>UIEvents: dispatchGlobalApiEvent("restartBrowser")
    
    UIEvents->>Main: Receive restart event
    Main->>Browser: Close current browser
    Main->>Browser: Launch with new settings
    
    Browser->>Main: Browser ready
    Main->>UIEvents: Notify UI
```

**Sources:** [src/gui/components/settings-modal.jsx:115-118]()

The restart flow updates settings first, then dispatches a `restartBrowser` event to the main process, which handles the browser lifecycle.

---

## Module-Specific Settings

Each functional module (Network, Memory, Automation, API Collection) has its own configuration namespace under the root `settings` object.

### Network Module Settings

Located at `settings.network.interceptor`, these control request interception behavior:

**Block Filters** (`blockFilters`):
- `enabled`: Boolean - Whether blocking is active
- `reqType`: Array - Request types to block (`script`, `xhr`, `fetch`, etc.)
- `pageId`: Array - Specific page IDs to target (empty = all pages)
- `actions`: Array - Actions to perform (e.g., `"block-requests"`)
- `urlFilter`: String - URL pattern filter

**Scope** (`scope`):
- `prefixes`: String - URL prefix filter for interception
- `reqType`: Array - Request types to intercept

See [Interception Rules](#4.2) for detailed usage.

### Memory Module Settings

Located at `settings.memory`:

**Visible Help Tabs** (`visibleHelpTabs`):
Array of strings controlling which help panels are shown:
- `"search-snapshot"` - Static heap snapshot help
- `"live-objects"` - Live object search help
- `"origin-trace"` - BDHS/Origin Trace help

### Automation Module Settings

Located at `settings.automation`:

**Visible Help Tabs** (`visibleHelpTabs`):
- `"scripts"` - Browser-side scripts help
- `"pptrscripts"` - Puppeteer scripts help

The Automation module also reads `settings.global.variables` for script variable substitution.

### API Collection Settings

Located at `settings.apicollection`:

**Visible Help Tabs** (`visibleHelpTabs`):
- `"apicollection"` - API collection help

---

## Settings Modal UI Architecture

The Settings Modal is implemented as a React component with tab-based navigation [src/gui/components/settings-modal.jsx:163-225]().

### Component Structure

```mermaid
graph TB
    SettingsModal["SettingsModal<br/>Main Container"]
    Tabs["Ant Design Tabs"]
    VarTab["Variables Tab"]
    BrowserTab["Browser Tab"]
    
    VarEditor["VariablesEditor<br/>Component"]
    VarTable["AG Grid Table<br/>Editable Cells"]
    VarActions["Add/Delete Actions"]
    
    GeneralSettings["GeneralSettings<br/>Component"]
    BrowserForm["Ant Design Form"]
    FormItems["Form.Item<br/>Components"]
    RestartBtn["Save & Restart Button"]
    
    SettingsModal --> Tabs
    Tabs --> VarTab
    Tabs --> BrowserTab
    
    VarTab --> VarEditor
    VarEditor --> VarTable
    VarEditor --> VarActions
    
    BrowserTab --> GeneralSettings
    GeneralSettings --> BrowserForm
    BrowserForm --> FormItems
    BrowserForm --> RestartBtn
```

**Sources:** [src/gui/components/settings-modal.jsx:163-225]()

### Tab Items Configuration

The modal defines tab items [src/gui/components/settings-modal.jsx:169-182]() with:

- `key`: Unique identifier
- `label`: Display name
- `forceRender`: `true` to maintain state when switching tabs
- `children`: React component for tab content

### Validation and Error Handling

The Variables Editor implements validation to prevent duplicate variable names [src/gui/components/settings-modal.jsx:44-51](). When a duplicate is detected, it shows an error notification and returns `null` to prevent saving.

---

## Settings and Browser Page Management

The Pages Manager tracks browser pages and their associated metadata. While not directly part of settings, it's affected by browser configuration settings.

### Pages Manager Structure

The Pages Manager [src/app/pages-manager.js:1-56]() maintains a Map of page objects:

```javascript
{
  targetId,    // Chromium target ID
  page,        // Puppeteer Page object
  pageId,      // Wirebrowser internal page ID
  debugger     // Debugger instance
}
```

When browser settings change and a restart occurs, the Pages Manager must be flushed and repopulated. The `resetPages` method [src/app/pages-manager.js:47-53]() re-establishes page references after a browser restart.

---

## Configuration Best Practices

### Recommended Settings for Development

1. **Disable Cache**: Keep `disableCache: true` to ensure interception works reliably
2. **Persistent Data Directory**: Use a fixed `dataDir` to maintain session state between restarts
3. **Proxy Configuration**: Configure `proxyServer` when routing traffic through other tools

### Recommended Settings for Testing

1. **Enable DevTools**: Set `openDevTools: true` for debugging during test development
2. **Minimal Block Filters**: Start with block filters disabled, then add as needed
3. **Wide Scope**: Use broad request type scope initially, then narrow for performance

### Variable Naming Conventions

- Use descriptive names: `apiToken` not `t1`
- Prefix related variables: `user_id`, `user_name`, `user_email`
- Avoid special characters that might conflict with template syntax

**Sources:** [README.md:79-106](), [src/app/settings/defaults.js:1-60](), [src/gui/components/settings-modal.jsx:1-227](), [src/app/pages-manager.js:1-56]()

---

