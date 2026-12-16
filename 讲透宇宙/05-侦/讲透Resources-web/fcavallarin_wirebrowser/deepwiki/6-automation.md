<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 6 Automation · fetched 2026-11-16 -->

# Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/app/main.js](src/app/main.js)
- [src/app/modules/automation/automation.js](src/app/modules/automation/automation.js)

</details>



The Automation module enables execution of custom JavaScript code in two distinct contexts: **browser-side scripts** that run within page contexts using `page.evaluate()`, and **Node-side Puppeteer scripts** that control the browser from the Node.js backend. Scripts can be executed manually on-demand or automatically triggered at specific page lifecycle events.

This page provides an overview of the automation system architecture, script lifecycle, and execution contexts. For detailed information about specific script types, see:
- [Browser-Side Scripts](#6.1) - DOM manipulation, page instrumentation, and runtime patching
- [Puppeteer Scripts](#6.2) - Browser control, multi-page automation, and CDP access
- [Variables and Utilities](#6.3) - Global variables, helper functions, and API reference

## Dual Execution Contexts

The automation system supports two fundamentally different execution environments:

| Execution Context | Runtime Environment | Access | Primary Use Cases |
|------------------|---------------------|---------|-------------------|
| **Browser-Side** | Page JavaScript context | DOM, window, page objects | DOM manipulation, event interception, runtime patching |
| **Node-Side** | Node.js backend | Puppeteer API, CDP, filesystem | Browser control, multi-page workflows, external APIs |

Browser-side scripts execute via `page.evaluate()`, running in the same JavaScript context as the web application. Node-side scripts run as async functions in the Node.js process with full access to Puppeteer and Node APIs.

**Sources:** [README.md:116-125](), [src/app/modules/automation/automation.js:1-89]()

## Script Storage and Management

Scripts are stored in the settings manager under two distinct configurations:

```javascript
settings.automation.scripts.files[]        // Browser-side scripts
settings.automation.pptrscripts.files[]    // Puppeteer scripts
```

Each script file object contains:
- `id` - Unique identifier
- `content` - Script source code
- `meta.autoexec` - Auto-execution trigger point (browser-side only)

Scripts are persisted to disk via the settings manager's lowdb backend and loaded on application start.

**Sources:** [src/app/modules/automation/automation.js:11-28](), [src/app/modules/automation/automation.js:53-64]()

## Auto-Execution System

Browser-side scripts support three auto-execution injection points tied to page lifecycle events:

```mermaid
graph LR
    Target["target.create<br/>(new page)"]
    Created["'created'<br/>immediate"]
    BeforeLoad["'before-load'<br/>evaluateOnNewDocument"]
    Load["page.load event"]
    AfterLoad["'after-load'<br/>on load"]
    
    Target --> Created
    Target --> BeforeLoad
    Load --> AfterLoad
    
    Created --> Exec1["page.evaluate()"]
    BeforeLoad --> Exec2["page.evaluateOnNewDocument()"]
    AfterLoad --> Exec3["page.evaluate()"]
```

### Injection Points

**`created`** - Executes immediately when a new page target is created, before any navigation:
- Runs via `page.evaluate()` 
- Executes before page load begins
- Suitable for early instrumentation

**`before-load`** - Injects into every new document context before scripts execute:
- Uses `page.evaluateOnNewDocument()` 
- Guaranteed to run before any page JavaScript
- Persists across navigations
- Ideal for modifying global objects or intercepting early page behavior

**`after-load`** - Executes after page load event fires:
- Runs via `page.evaluate()` on `load` event
- DOM is fully parsed and ready
- Suitable for post-load manipulation

**Sources:** [src/app/main.js:131-156]()

## Script Execution Flow

### Browser-Side Script Execution

```mermaid
sequenceDiagram
    participant UI as "Automation UI"
    participant Events as "UIEvents Bus"
    participant Module as "Automation Module"
    participant PM as "PagesManager"
    participant Page as "Puppeteer Page"
    
    UI->>Events: "automation.runScript"
    Events->>Module: "data: {pageIds, fileId, content}"
    Module->>PM: "Iterate pages"
    
    loop For each target page
        PM->>Module: "page object"
        Module->>Module: "getPageScriptContent()"
        Module->>Page: "page.evaluate(scriptContent)"
        Page-->>Module: "result or exception"
        Module->>Events: "consoleAddData (on error)"
    end
    
    Module-->>Events: "automation.runScriptResult"
    Events-->>UI: "results[]"
```

The execution process:
1. UI dispatches `automation.runScript` event with script content or file ID
2. Automation module resolves script content from settings if file ID provided
3. Script wrapped with `BrowserUtils` and global variables via `getPageScriptContent()`
4. Executes on specified pages (or all pages if no `pageIds` specified)
5. Results collected per page and returned to UI
6. Errors logged to console with `execerror` type

**Sources:** [src/app/modules/automation/automation.js:8-49]()

### Puppeteer Script Execution

```mermaid
sequenceDiagram
    participant UI as "Automation UI"
    participant Events as "UIEvents Bus"
    participant Module as "Automation Module"
    participant PM as "PagesManager"
    participant Script as "User Script (AsyncFunction)"
    participant Utils as "PptrUtils"
    
    UI->>Events: "automation.runPptrScript"
    Events->>Module: "data: {fileId}"
    Module->>Module: "Load script from settings"
    Module->>Module: "new AsyncFunction('Utils', script)"
    Module->>Utils: "new PptrUtils(pagesManager, settingsManager)"
    Module->>Script: "fn(Utils)"
    
    Script->>Utils: "Utils.getPage()"
    Script->>Utils: "Utils.getVar()"
    Utils-->>Script: "resources"
    
    Script-->>Module: "result"
    Module->>Module: "JSON.stringify(result)"
    Module-->>Events: "automation.runPptrScriptResult"
    Events-->>UI: "result"
```

Node-side execution differs significantly:
1. Script loaded from settings by file ID
2. Script wrapped as `AsyncFunction` with `Utils` parameter
3. `PptrUtils` instance created with access to `pagesManager` and `settingsManager`
4. Script executes asynchronously with full Node.js capabilities
5. Result serialized to JSON to validate serializability
6. Non-serializable results trigger error dispatch to UI

**Sources:** [src/app/modules/automation/automation.js:51-77]()

## Script Context Injection

Browser-side scripts receive an augmented execution context through `getPageScriptContent()`:

```javascript
// Conceptual representation of injected context
(function() {
  const Utils = {
    ...BrowserUtils,    // DOM utilities, helpers
    getVar: (name) => { /* access to global variables */ }
  };
  
  // User script executes here
  ${userScriptContent}
})();
```

The script is wrapped in a closure with:
- `Utils` object containing `BrowserUtils` methods
- `Utils.getVar()` function for accessing global variables from settings
- Variables from `settings.global.variables` available by name

Puppeteer scripts receive `PptrUtils` instance directly as the `Utils` parameter, providing access to browser control, pages, and variables.

**Sources:** [src/app/main.js:143-147](), [src/app/modules/automation/automation.js:33-35](), [src/app/modules/automation/automation.js:66-68]()

## Module Architecture

```mermaid
graph TB
    subgraph "Automation Module"
        Module["Automation<br/>(BaseModule)"]
        Events["UIEvents"]
    end
    
    subgraph "Script Storage"
        Settings["SettingsManager"]
        BrowserScripts["settings.automation.scripts.files[]"]
        PptrScripts["settings.automation.pptrscripts.files[]"]
        GlobalVars["settings.global.variables{}"]
    end
    
    subgraph "Execution Context Providers"
        BrowserUtils["BrowserUtils<br/>(browser-side helpers)"]
        PptrUtils["PptrUtils<br/>(puppeteer control)"]
        ScriptWrapper["getPageScriptContent()"]
    end
    
    subgraph "Browser Control"
        PM["PagesManager"]
        Pages["Puppeteer Page instances"]
    end
    
    Module --> Events
    Module --> Settings
    Module --> PM
    
    Settings --> BrowserScripts
    Settings --> PptrScripts
    Settings --> GlobalVars
    
    Module --> ScriptWrapper
    ScriptWrapper --> BrowserUtils
    ScriptWrapper --> GlobalVars
    
    Module --> PptrUtils
    PptrUtils --> PM
    PptrUtils --> Settings
    
    PM --> Pages
    
    Module -->|"page.evaluate()"| Pages
    Module -->|"AsyncFunction"| PptrUtils
```

The Automation module extends `BaseModule` and integrates with:
- **UIEvents** - Event bus for script execution commands
- **SettingsManager** - Script storage and global variables
- **PagesManager** - Access to browser pages for execution
- **BrowserUtils** - Browser-side utility functions
- **PptrUtils** - Node-side Puppeteer utilities

**Sources:** [src/app/modules/automation/automation.js:1-89](), [src/app/main.js:131-156]()

## Event System Integration

```mermaid
graph TB
    subgraph "UI Layer"
        AutoUI["Automation UI Component"]
    end
    
    subgraph "Event Bus"
        UIEvents["UIEvents"]
    end
    
    subgraph "Automation Module"
        Module["Automation Module"]
        RunScript["automation.runScript handler"]
        RunPptr["automation.runPptrScript handler"]
    end
    
    subgraph "Execution"
        BrowserExec["Browser-side execution"]
        NodeExec["Node-side execution"]
    end
    
    AutoUI -->|"automation.runScript"| UIEvents
    AutoUI -->|"automation.runPptrScript"| UIEvents
    
    UIEvents --> RunScript
    UIEvents --> RunPptr
    
    RunScript --> BrowserExec
    RunPptr --> NodeExec
    
    BrowserExec -.->|"automation.runScriptResult"| UIEvents
    NodeExec -.->|"automation.runPptrScriptResult"| UIEvents
    BrowserExec -.->|"consoleAddData (errors)"| UIEvents
    
    UIEvents -.-> AutoUI
```

The module registers two primary event handlers:

**`automation.runScript`** - Browser-side script execution
- Accepts: `{pageIds, fileId, content}`
- Responds: `automation.runScriptResult` with `[[pageId, result], ...]`
- Emits: `consoleAddData` for execution errors

**`automation.runPptrScript`** - Puppeteer script execution  
- Accepts: `{fileId}`
- Responds: `automation.runPptrScriptResult` with serialized result
- Emits: `Error` event for exceptions

Module cleanup handled by `stop()` method which unregisters all `automation.*` events.

**Sources:** [src/app/modules/automation/automation.js:8-49](), [src/app/modules/automation/automation.js:51-77](), [src/app/modules/automation/automation.js:80-86]()

## Error Handling

Execution failures are handled differently by context:

**Browser-Side Errors:**
- Caught via try/catch around `page.evaluate()`
- Error converted to string and included in results array
- Error dispatched to console via `consoleAddData` with type `execerror`
- Per-page error tracking allows partial success

**Node-Side Errors:**
- Caught during `AsyncFunction` execution
- Result serialization test via `JSON.stringify()` catches non-serializable returns
- Error dispatched to UI via `Error` event
- Execution halts on error (no partial results)

**Sources:** [src/app/modules/automation/automation.js:34-45](), [src/app/modules/automation/automation.js:67-74]()

## Scope and Targeting

Browser-side scripts support targeted execution via the `pageIds` parameter:

```javascript
// Execute on all pages
uiEvents.dispatch("automation.runScript", { content: "..." });

// Execute on specific pages only
uiEvents.dispatch("automation.runScript", { 
  pageIds: [1, 3, 5], 
  content: "..." 
});
```

Puppeteer scripts operate globally without page targeting - they control the browser and pages through the `Utils` object's methods.

Auto-executed browser-side scripts run on every new page automatically according to their configured injection point.

**Sources:** [src/app/modules/automation/automation.js:17-20](), [src/app/main.js:131-156]()

## Integration with Main Application

The Automation module is instantiated in the main application lifecycle:

```mermaid
graph LR
    Main["main.js"]
    Init["initBrowser()"]
    Module["new Automation()"]
    Run["module.run()"]
    
    Main --> Init
    Init --> Module
    Module --> Run
    
    Init -->|"passes"| UIEvents["uiEvents"]
    Init -->|"passes"| PM["pagesManager"]
    Init -->|"passes"| Settings["settingsManager"]
    Init -->|"passes"| ID["idManager"]
    Init -->|"passes"| Browser["browser"]
```

The module receives all core infrastructure dependencies on construction:
- `uiEvents` - Event communication
- `pagesManager` - Page tracking
- `settingsManager` - Configuration and scripts
- `idManager` - ID generation
- `browser` - Puppeteer browser instance

When browser reconnects, modules are stopped and reinitialized to maintain consistency.

**Sources:** [src/app/main.js:165-169](), [src/app/main.js:161-164]()

---

