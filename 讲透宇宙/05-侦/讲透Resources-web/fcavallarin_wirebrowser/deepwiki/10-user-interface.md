<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 10 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/tests/html/heap-search-snapshot.html](src/app/tests/html/heap-search-snapshot.html)
- [src/app/tests/test-utils.js](src/app/tests/test-utils.js)
- [src/gui/App.jsx](src/gui/App.jsx)
- [src/gui/index.css](src/gui/index.css)

</details>



## Purpose and Scope

This page documents the React-based graphical user interface (GUI) that runs in Wirebrowser's Electron renderer process. It covers the main application component structure, layout system, IPC communication mechanisms, and styling architecture. For information about specific module UIs (Network, Memory, Automation, etc.), see their respective sections. For backend architecture and main process components, see [Architecture](#3).

---

## React Application Architecture

Wirebrowser's UI is built using React 19 with Ant Design v5 components and Tailwind CSS for styling. The application runs entirely in the Electron renderer process and communicates with the Node.js backend (main process) through Electron's IPC mechanism.

### Component Hierarchy

The UI follows a hierarchical structure with `App.jsx` as the root component:

```mermaid
graph TB
    App["App.jsx<br/>(Root Component)"]
    GlobalContext["GlobalContext.Provider<br/>(State Provider)"]
    StartPage["StartPage<br/>(Pre-launch Screen)"]
    Layout["Layout<br/>(Ant Design)"]
    MainTabs["MainTabs<br/>(Tab Container)"]
    PanelGroup["PanelGroup<br/>(Resizable Layout)"]
    Console["Console<br/>(Output Display)"]
    
    subgraph "Module Tabs"
        Network["Network<br/>(modules/network)"]
        Memory["Memory<br/>(modules/memory)"]
        Automation["Automation<br/>(modules/automation)"]
        ApiCollection["ApiCollection<br/>(modules/api-collection)"]
        Tools["Tools<br/>(modules/tools)"]
    end
    
    subgraph "Modal Components"
        SettingsModal["SettingsModal<br/>(components/settings-modal)"]
        ScratchpadModal["ScratchpadModal<br/>(components/scratchpad-modal)"]
    end
    
    App --> GlobalContext
    GlobalContext --> StartPage
    GlobalContext --> Layout
    Layout --> PanelGroup
    PanelGroup --> MainTabs
    PanelGroup --> Console
    MainTabs --> Network
    MainTabs --> Memory
    MainTabs --> Automation
    MainTabs --> ApiCollection
    MainTabs --> Tools
    GlobalContext --> SettingsModal
    GlobalContext --> ScratchpadModal
```

**Sources:** [src/gui/App.jsx:1-201]()

---

## Main Application Component

The `App` component [src/gui/App.jsx:19-200]() serves as the orchestrator for the entire UI. It manages global state, routes IPC messages to appropriate handlers, and provides context to child components.

### State Management

The App component maintains several pieces of critical state:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `isBrowserRunning` | boolean | Controls display of StartPage vs main interface |
| `pages` | array | List of active browser page IDs (tabIds) |
| `settings` | object | Application settings synchronized with backend |
| `isConsoleOpen` | boolean | Console panel visibility toggle |
| `isSettingsOpen` | boolean | Settings modal visibility |
| `isScratchpadOpen` | boolean | Scratchpad modal visibility |
| `showNotification` | object | Notification state for Ant Design notification API |

**Sources:** [src/gui/App.jsx:20-28]()

### Global Context Provider

The `GlobalContext` [src/gui/global-context.js:1-3]() provides shared state and utilities to all child components:

```javascript
// Available in GlobalContext
{
  pages,           // Array of active page IDs
  settings,        // Current settings object
  updateSettings,  // Function to update settings
  modal           // Ant Design modal API
}
```

The context is provided at the root level [src/gui/App.jsx:146]() and consumed by child components using the `useContext` hook.

**Sources:** [src/gui/App.jsx:4, 146-196]()

---

## IPC Communication Architecture

The UI communicates with the backend main process through Electron's IPC bridge exposed as `window.electronAPI`. All messages flow through a centralized event system.

### IPC Message Flow

```mermaid
sequenceDiagram
    participant UI as "React UI<br/>(Renderer Process)"
    participant API as "window.electronAPI<br/>(IPC Bridge)"
    participant Main as "Main Process<br/>(main.js)"
    participant UIEvents as "UIEvents Bus"
    
    Note over UI,Main: Initialization
    UI->>API: electronAPI.ready()
    Main->>UI: "loadSettings" event
    Main->>UI: "browserRunning" event
    
    Note over UI,Main: Runtime Communication
    Main->>UI: electronAPI.onMessage({event, data})
    UI->>UI: window.dispatchEvent("api.{event}")
    
    Note over UI,Main: Bidirectional Events
    UI->>API: dispatchGlobalApiEvent(event, data)
    API->>Main: IPC send
    Main->>UIEvents: Process event
    UIEvents->>Main: Response/Update
    Main->>UI: electronAPI.onMessage()
```

**Sources:** [src/gui/App.jsx:111-136]()

### Event Types

The IPC layer handles several event categories:

| Event | Direction | Purpose |
|-------|-----------|---------|
| `newPage` | Main → UI | Notify UI of new browser page creation |
| `pageClosed` | Main → UI | Notify UI when page closes |
| `browserRunning` | Main → UI | Signal browser launch completion |
| `loadSettings` | Main → UI | Provide initial/updated settings |
| `Error` | Main → UI | Backend error notifications |
| `api.*` | Main → UI | Module-specific events (network, memory, etc.) |
| `settings.set` | UI → Main | Settings update requests |

The main message handler [src/gui/App.jsx:111-135]() processes incoming events and routes them appropriately:

```javascript
window.electronAPI.onMessage((msg) => {
  switch (msg.event) {
    case "newPage":
      addPage(`${msg.data}`);
      break;
    case "pageClosed":
      removePage(`${msg.data}`);
      break;
    // ... other cases
    default:
      window.dispatchEvent(new CustomEvent(`api.${msg.event}`, { detail: msg }));
  }
});
```

**Sources:** [src/gui/App.jsx:111-135](), [src/gui/utils.js:1-50]()

---

## Module Tabs System

The main interface uses a tab-based layout provided by `MainTabs` component, which wraps Ant Design's `Tabs` component with custom styling.

### Tab Configuration

Tabs are defined as an array of objects [src/gui/App.jsx:59-86]():

```javascript
const tabItems = [
  { key: "network", label: "Network", children: <Network /> },
  { key: "memory", label: "Memory", children: <Memory /> },
  { key: "automation", label: "Automation", children: <Automation /> },
  { key: "apicollection", label: "API Collection", children: <ApiCollection /> },
  { key: "tools", label: "Tools", children: <Tools /> }
]
```

### Tab Bar Controls

The tab bar includes utility icons in the extra content area [src/gui/App.jsx:160-184]():

- **Console Toggle** (`CodeOutlined`): Shows/hides the Console panel
- **Scratchpad** (`SignatureOutlined`): Opens the scratchpad modal
- **Settings** (`SettingOutlined`): Opens the settings modal

**Sources:** [src/gui/App.jsx:59-86, 158-186]()

---

## Layout and Panel System

The application uses a resizable panel layout system provided by the `react-resizable-panels` library, wrapped in custom components.

### Panel Structure

```mermaid
graph TB
    PanelGroup["PanelGroup<br/>(direction='vertical')"]
    Panel1["Panel<br/>(Main Content)"]
    Handle["PanelResizeHandle<br/>(2px border)"]
    Panel2["Panel<br/>(Console)"]
    
    PanelGroup --> Panel1
    PanelGroup --> Handle
    PanelGroup --> Panel2
    
    Panel1 --> MainTabs["MainTabs<br/>(Module Tabs)"]
    Panel2 --> Console["Console<br/>(Output)"]
    
    style Handle fill:#f0f0f0
```

The layout is configured [src/gui/App.jsx:156-192]() to allow the Console panel to:
- Collapse to 0% when closed (`isConsoleOpen = false`)
- Resize between 25-80% when open (`minSize={25} maxSize={80}`)

The resize handle visibility is controlled dynamically:
```javascript
<PanelResizeHandle className={`h-${isConsoleOpen ? "2" : "0"} border-b-2 border-border-600`} />
```

**Sources:** [src/gui/App.jsx:156-192](), [src/gui/components/panels.jsx:1-50]()

---

## Styling Architecture

Wirebrowser uses a hybrid styling approach combining Tailwind CSS utility classes, Ant Design theme customization, and custom CSS.

### CSS Structure

```mermaid
graph LR
    IndexCSS["index.css<br/>(Entry Point)"]
    TailwindBase["@tailwindcss<br/>(Utility Framework)"]
    DarkTheme["themes/dark/tailwind.css<br/>(Theme Variables)"]
    GlobalStyles["Global Styles<br/>(Resets & Overrides)"]
    AntCustom["Ant Design<br/>Customizations"]
    
    IndexCSS --> TailwindBase
    IndexCSS --> DarkTheme
    IndexCSS --> GlobalStyles
    IndexCSS --> AntCustom
```

**Sources:** [src/gui/index.css:1-133]()

### Global Style Rules

The global stylesheet [src/gui/index.css:1-133]() establishes several foundational patterns:

**User Selection Control**
```css
* {
  user-select: none !important;
  cursor: default !important;
}
```
Prevents text selection by default, with exceptions for input fields and text areas [src/gui/index.css:8-22]().

**Focus Management**
```css
*:focus {
  outline: none !important;
}
```
Removes default browser outlines for a cleaner appearance [src/gui/index.css:28-30]().

**Flex Layout Fix**
```css
.flex, .flex-col, .flex-row, [class*="flex"] {
  > * {
    min-height: 0;
    min-width: 0;
  }
}
```
Critical for preventing Chromium/Electron from blocking flex item shrink on resize [src/gui/index.css:109-117]().

**Sources:** [src/gui/index.css:1-133]()

### Ant Design Customizations

Several Ant Design components are customized globally:

| Component | Customization | Purpose |
|-----------|---------------|---------|
| `ant-tree-switcher` | `display: none` | Hides tree expand/collapse icons |
| `ant-tabs` | `height: 100%`, flex layout | Full-height tab containers |
| `ant-tabs-content-holder` | `flex: 1`, `min-height: 0` | Enables internal scrolling |
| `ant-tree-drop-indicator` | Custom styling | Styled drag-and-drop visual |

**Sources:** [src/gui/index.css:49-81]()

### Custom Scrollbars

Webkit scrollbar styling provides a consistent dark theme appearance [src/gui/index.css:86-106]():

```css
::-webkit-scrollbar {
  width: 12px;
}
::-webkit-scrollbar-track {
  background: var(--color-bg-container);
}
::-webkit-scrollbar-thumb {
  background-color: var(--color-bg-container-200);
  border-radius: 10px;
  border: 3px solid var(--color-bg-container);
}
```

### Theme Variables

The dark theme is defined through CSS custom properties loaded from [src/gui/themes/dark/tailwind.css:1-100]() and integrated via Tailwind configuration. Variables follow the pattern `--color-{semantic-name}` and are accessible in both Tailwind utilities and custom CSS.

**Sources:** [src/gui/index.css:82-106](), [src/gui/themes/dark/tailwind.css:1-100]()

### Console Log Styling

Special classes for console output [src/gui/index.css:119-129]():

```css
.console-log-warning { color: var(--color-warning) !important; }
.console-log-error { color: var(--color-error) !important; }
.console-log-success { color: var(--color-success) !important; }
```

**Sources:** [src/gui/index.css:119-129]()

---

## Modal System

Wirebrowser uses Ant Design's modal system with two persistent modals managed by App state:

### Modal Components

| Modal | Component | Trigger | Purpose |
|-------|-----------|---------|---------|
| Settings | `SettingsModal` | Settings icon in tab bar | Configure application and module settings |
| Scratchpad | `ScratchpadModal` | Scratchpad icon in tab bar | Quick code/text editing workspace |

Both modals are rendered conditionally based on state flags [src/gui/App.jsx:149-150]():

```javascript
<SettingsModal open={isSettingsOpen} onClose={() => setIsSettingsOpen(false)} />
<ScratchpadModal open={isScratchpadOpen} onClose={() => setIsScratchpadOpen(false)} />
```

Additionally, the `modal` context from `Modal.useModal()` [src/gui/App.jsx:25]() is provided through `GlobalContext`, allowing child components to spawn dynamic modals programmatically.

**Sources:** [src/gui/App.jsx:25, 149-150, 176-182]()

---

## Notification System

The UI implements a notification system using Ant Design's notification API with stacking support [src/gui/App.jsx:23]().

### Notification Flow

```mermaid
sequenceDiagram
    participant Backend as "Main Process"
    participant IPC as "electronAPI"
    participant App as "App Component"
    participant AntNotif as "Ant Design<br/>Notification API"
    participant LocalEvent as "window event:<br/>'notification'"
    
    Note over Backend,AntNotif: Backend-Triggered Notifications
    Backend->>IPC: onMessage({ event: "Error", data: "..." })
    IPC->>App: Message handler
    App->>App: setShowNotification({ type, message, description })
    App->>AntNotif: notificationApi[type]({ message, description })
    
    Note over Backend,AntNotif: Component-Triggered Notifications
    LocalEvent->>App: CustomEvent with notification data
    App->>App: setShowNotification(e.detail.data)
    App->>AntNotif: notificationApi[type]({ message, description })
```

The notification effect [src/gui/App.jsx:88-95]() triggers whenever `showNotification` state changes:

```javascript
useEffect(() => {
  if (showNotification) {
    notificationApi[showNotification.type || "info"]({
      message: showNotification.message,
      description: showNotification.description
    });
  }
}, [showNotification]);
```

**Sources:** [src/gui/App.jsx:22-23, 88-95, 98-100, 126-130]()

---

## Start Page

Before the browser launches, the UI displays a `StartPage` component [src/gui/App.jsx:151-152]():

```javascript
{!isBrowserRunning && true ? (
  <StartPage />
) : (
  <Layout className="h-screen bg-gray-200 flex flex-col">
    {/* Main interface */}
  </Layout>
)}
```

The `isBrowserRunning` flag is set to `true` when the backend emits the `"browserRunning"` event [src/gui/App.jsx:119-121](), triggering the transition to the main interface.

**Sources:** [src/gui/App.jsx:20, 119-121, 151-195]()

---

## Event Dispatching Utilities

The UI provides helper functions for consistent event dispatching across components:

### dispatchGlobalApiEvent

Sends events from the UI to the backend [src/gui/utils.js:1-10]():

```javascript
export const dispatchGlobalApiEvent = (event, data) => {
  window.electronAPI.sendMessage({ event, data });
};
```

This function is used primarily for settings updates and global actions that require backend processing.

### dispatchEvent

Dispatches local CustomEvents within the renderer process [src/gui/utils.js:12-15]():

```javascript
export const dispatchEvent = (event, data) => {
  window.dispatchEvent(new CustomEvent(event, { detail: { data } }));
};
```

This enables component-to-component communication without involving the backend, useful for UI state coordination.

**Sources:** [src/gui/utils.js:1-50](), [src/gui/App.jsx:5, 46, 105]()

---

## Testing Support

The UI integrates with Wirebrowser's testing infrastructure through test utilities that mock the IPC layer and provide a headless Puppeteer browser instance.

### TestUIEvents

The test utilities [src/app/tests/test-utils.js:42-60]() provide a `TestUIEvents` class that simulates the UI event bus:

```javascript
class TestUIEvents {
  listeners = {}
  
  on = (event, callback) => {
    this.listeners[event] = callback;
  }
  
  dispatch = (event, data) => {
    this.uiEventListeners[event](data)
  }
}
```

This allows modules to be tested in isolation without launching the full Electron renderer process.

**Sources:** [src/app/tests/test-utils.js:42-67]()

---

