<!-- source: DeepWiki mcp.deepwiki.com · repo fcavallarin/wirebrowser · page 11 Browser Control · fetched 2026-11-16 -->

# Browser Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/main.js](src/app/main.js)
- [src/app/utils.js](src/app/utils.js)

</details>



This document covers the technical implementation of browser control in Wirebrowser, including Puppeteer integration, Chrome DevTools Protocol (CDP) usage, browser lifecycle management, and target tracking. It focuses on the core orchestration logic that launches the browser, manages its lifecycle, and coordinates with the Chrome extension.

For information about the Pages Manager system that tracks tabIds and CDP sessions, see [Pages Manager](#11.1). For details about the Chrome extension coordination, see [Chrome Extension](#11.2).

---

## Overview

Wirebrowser uses Puppeteer to launch and control a Chromium browser instance with specialized configuration flags and a custom extension. The browser control system handles:

- Browser launch with security-relaxed flags for debugging
- Target creation/destruction tracking
- Automatic reconnection on disconnection
- CDP session management for modules
- Extension coordination for page tracking
- Auto-exec script injection at page creation

The core browser control logic resides in [src/app/main.js:1-243]() and utilizes helper functions from [src/app/utils.js:1-298]().

---

## Browser Launch Configuration

### Launch Function

The `newBrowser()` function in [src/app/main.js:28-85]() launches a Chromium instance with extensive configuration:

```mermaid
graph TB
    newBrowser["newBrowser()"]
    loadExtension["Load Chrome Extension<br/>from chrome-extension/"]
    buildArgs["Build chromeArgs Array"]
    applySettings["Apply Settings<br/>- openDevTools<br/>- proxyServer<br/>- disableCache"]
    launchPuppeteer["puppeteer.launch()"]
    initBrowser["initBrowser()"]
    returnBrowser["Return browser"]
    
    newBrowser --> loadExtension
    loadExtension --> buildArgs
    buildArgs --> applySettings
    applySettings --> launchPuppeteer
    launchPuppeteer --> initBrowser
    initBrowser --> returnBrowser
    
    style newBrowser fill:#f9f9f9
    style launchPuppeteer fill:#f9f9f9
    style initBrowser fill:#f9f9f9
```

**Sources:** [src/app/main.js:28-85]()

### Chrome Arguments

The browser is launched with specialized arguments configured in [src/app/main.js:30-54]():

| Argument | Purpose |
|----------|---------|
| `--disable-features=OutOfBlinkCors,IsolateOrigins,SitePerProcess` | Disable security features for interception |
| `--no-sandbox`, `--disable-setuid-sandbox` | Disable sandboxing for debugging |
| `--disable-web-security`, `--allow-running-insecure-content` | Allow cross-origin requests |
| `--ignore-certificate-errors` | Accept invalid SSL certificates |
| `--disable-http2` | Force HTTP/1.1 for simpler debugging |
| `--disable-extensions-except`, `--load-extension` | Load only the Wirebrowser extension |
| `--silent-debugger-extension-api` | Suppress extension debugging messages |
| `--disable-background-timer-throttling`, `--disable-renderer-backgrounding` | Prevent performance throttling |

Settings-based arguments are added conditionally in [src/app/main.js:56-66]():

```javascript
// Auto-open DevTools
if (settings.global.browser.openDevTools) {
  chromeArgs.push('--auto-open-devtools-for-tabs');
}

// Proxy configuration
if (settings.global.browser.proxyServer) {
  chromeArgs.push(`--proxy-server=${settings.global.browser.proxyServer}`);
}

// Disable HTTP cache
if (settings.global.browser.disableCache) {
  chromeArgs.push('--disable-http-cache');
}
```

**Sources:** [src/app/main.js:30-66]()

### Puppeteer Launch Options

The browser is launched with [src/app/main.js:68-74]():

```javascript
browser = await puppeteer.launch({
  headless: false,              // Always visible
  defaultViewport: null,        // Use full window
  ignoreHTTPSErrors: true,      // Accept invalid SSL
  userDataDir: settings.global.browser.dataDir || undefined,
  args: chromeArgs
});
```

The `userDataDir` setting persists browser state (cookies, cache, localStorage) between sessions when specified.

**Sources:** [src/app/main.js:68-74]()

---

## Browser Initialization Flow

### Initialization Sequence

The `initBrowser()` function in [src/app/main.js:87-217]() sets up event handlers and initializes modules:

```mermaid
sequenceDiagram
    participant main as main.js
    participant browser as Browser
    participant ext as Extension
    participant pm as pagesManager
    participant modules as Modules
    
    main->>browser: initBrowser(browser, settings, isReconnect)
    main->>main: Store browser.wsEndpoint()
    main->>browser: Register 'targetcreated' handler
    
    main->>modules: Stop existing modules
    main->>modules: Create new Network, Heap, Automation
    main->>modules: Call module.run()
    
    alt Not reconnecting
        main->>ext: Wait for getExtWorker(browser)
        main->>browser: Close initial blank page
        main->>browser: Open new page
    end
    
    main->>browser: Register 'targetdestroyed' handler
    main->>browser: Register 'disconnected' handler
```

**Sources:** [src/app/main.js:87-217]()

### CDP Endpoint Storage

The browser's WebSocket endpoint is stored in [src/app/main.js:88]() for reconnection:

```javascript
cdpWsEndpoint = browser.wsEndpoint();
```

This endpoint allows reconnecting to the same browser instance if the connection is lost.

**Sources:** [src/app/main.js:88]()

### Module Initialization

Modules are initialized in [src/app/main.js:161-169]():

```javascript
// Stop existing modules
for (const m of loadedModules) {
  m.stop();
}
loadedModules = [];

// Initialize new module instances
for (const module of [Network, Heap, Automation]) {
  const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
  m.run();
  loadedModules.push(m);
}
```

Each module receives:
- `uiEvents`: For dispatching events to the renderer
- `pagesManager`: For accessing tracked pages
- `settingsManager`: For reading configuration
- `idManager`: For generating unique IDs
- `browser`: The Puppeteer browser instance

**Sources:** [src/app/main.js:161-169]()

---

## Target Management

### Target Types

Puppeteer tracks multiple target types. Wirebrowser only manages `page` targets, filtering in [src/app/main.js:90-92]():

```javascript
if (target.type() != 'page') {
  return;
}
```

Other target types (`service_worker`, `browser`, etc.) are ignored.

**Sources:** [src/app/main.js:90-92]()

### Target Creation Flow

When a new page is created, the `targetcreated` event fires and `handleNewTarget()` executes:

```mermaid
graph TB
    targetCreated["Browser fires 'targetcreated'"]
    checkType["Check target.type() == 'page'"]
    getPage["target.page()"]
    getTargetId["getTargetId(target)"]
    checkExists["Check if targetId exists<br/>in pagesManager"]
    generateTabId["idManager.nextPageId()"]
    sendToExt["extSendTabId(browser, targetId, tabId)"]
    addToManager["pagesManager.add(tabId, targetId, page)"]
    registerConsole["Register page.on('console')"]
    dispatchNewPage["uiEvents.dispatch('newPage', tabId)"]
    injectAutoexec["Inject autoexec scripts<br/>- created<br/>- before-load<br/>- after-load"]
    
    targetCreated --> checkType
    checkType -->|"page"| getPage
    checkType -->|"other"| return["Return"]
    getPage --> getTargetId
    getTargetId --> checkExists
    checkExists -->|"exists"| return
    checkExists -->|"new"| generateTabId
    generateTabId --> sendToExt
    sendToExt --> addToManager
    addToManager --> registerConsole
    registerConsole --> dispatchNewPage
    dispatchNewPage --> injectAutoexec
    
    style targetCreated fill:#f9f9f9
    style addToManager fill:#f9f9f9
```

**Sources:** [src/app/main.js:89-157]()

### Target ID Resolution

The `getTargetId()` function in [src/app/utils.js:7-15]() retrieves the CDP target ID:

```javascript
export const getTargetId = async (target) => {
  try {
    const cdpSession = await target.createCDPSession();
    const { targetInfo } = await cdpSession.send('Target.getTargetInfo');
    return targetInfo.targetId;
  } catch (e) {
    return null;
  }
};
```

This creates a temporary CDP session to query the target's metadata.

**Sources:** [src/app/utils.js:7-15]()

### Extension Coordination

After generating a `tabId`, it's sent to the Chrome extension via [src/app/main.js:101]() and [src/app/utils.js:50-56]():

```javascript
// In main.js
extSendTabId(browser, targetId, tabId);

// In utils.js
export const extSendTabId = async (browser, targetId, tabId) => {
  const w = await getExtWorker(browser);
  w.evaluate((targetId, tabId) => {
    setNodeTabId(targetId, tabId);  // Executed in extension context
  }, targetId, tabId);
};
```

This allows the extension to associate its internal target IDs with Wirebrowser's `tabId` scheme.

**Sources:** [src/app/main.js:101](), [src/app/utils.js:50-56]()

### Console Message Forwarding

Console messages from each page are forwarded to the UI in [src/app/main.js:104-127]():

```javascript
page.on("console", async (msg) => {
  const evtData = {
    type: msg.type(),
    text: []
  };

  for (const arg of msg.args()) {
    try {
      evtData.text.push(await arg.jsonValue());
    } catch {
      // Fallback for DOM nodes
      try {
        evtData.text.push(await arg.evaluate(el => el.outerHTML));
      } catch {
        evtData.text.push(msg.text());
      }
    }
  }

  uiEvents.dispatch('consoleAddData', {
    pageId: tabId,
    data: evtData
  });
});
```

The handler attempts to serialize console arguments as JSON, falling back to HTML for DOM nodes.

**Sources:** [src/app/main.js:104-127]()

---

## Auto-Exec Script Injection

### Injection Points

Auto-exec scripts are injected at three lifecycle stages, configured in [src/app/main.js:131-156]():

```mermaid
graph LR
    settings["Settings Manager<br/>automation.scripts.files"]
    
    created["'created' scripts"]
    beforeLoad["'before-load' scripts"]
    afterLoad["'after-load' scripts"]
    
    evaluateCreated["page.evaluate()"]
    evaluateOnNewDoc["page.evaluateOnNewDocument()"]
    loadHandler["page.on('load') handler"]
    
    settings --> created
    settings --> beforeLoad
    settings --> afterLoad
    
    created --> evaluateCreated
    beforeLoad --> evaluateOnNewDoc
    afterLoad --> loadHandler
    
    evaluateCreated -.->|"Immediate"| pageContext["Page Context"]
    evaluateOnNewDoc -.->|"Before any script"| pageContext
    loadHandler -.->|"After page load"| pageContext
    
    style settings fill:#f9f9f9
    style pageContext fill:#f9f9f9
```

**Sources:** [src/app/main.js:131-156]()

### Script Preparation

Scripts are prepared with `getPageScriptContent()` from [src/app/utils.js:290-297]():

```javascript
export const getPageScriptContent = (script, browserUtils, vars) => {
  const utils = [`getVar: function(name){return ${JSON.stringify(vars)}[name];},`];
  for (const u in browserUtils) {
    utils.push(`${u}: ${browserUtils[u].toString()},`);
  }
  const utilsContent = `const Utils = {${utils.join("\n")}};`;
  return `(async () => {${utilsContent};\n${script};\n})();`;
};
```

This wraps the user script with a `Utils` object containing:
- `getVar(name)`: Access to global variables
- Functions from `BrowserUtils`: DOM helpers and utilities

**Sources:** [src/app/utils.js:290-297]()

### Injection Execution

The three injection points execute as follows in [src/app/main.js:142-156]():

| Injection Point | Code | Timing |
|-----------------|------|--------|
| `created` | `page.evaluate(script)` | Immediately after page creation |
| `before-load` | `page.evaluateOnNewDocument(script)` | Before any page script executes |
| `after-load` | `page.on("load", () => page.evaluate(script))` | After page `load` event |

The `evaluateOnNewDocument()` method ensures scripts run before the page's own JavaScript, useful for hooking or patching.

**Sources:** [src/app/main.js:142-156]()

---

## Target Destruction

### Cleanup Flow

When a page closes, the `targetdestroyed` event fires in [src/app/main.js:185-201]():

```mermaid
sequenceDiagram
    participant browser as Browser
    participant handler as targetdestroyed handler
    participant pm as pagesManager
    participant ui as UIEvents
    
    browser->>handler: Target destroyed
    handler->>browser: target.page()
    handler->>pm: getByPage(page)
    
    alt Page exists in manager
        handler->>pm: delete(pageId)
        handler->>ui: dispatch('pageClosed', pageId)
    end
    
    handler->>browser: Check pages().length
    
    alt No pages remaining
        handler->>browser: browser.close()
    end
```

**Sources:** [src/app/main.js:185-201]()

### Automatic Browser Closure

If all pages are closed, the browser automatically shuts down in [src/app/main.js:196-200]():

```javascript
if ((await browser.pages()).length == 0) {
  try {
    await browser.close();
  } catch { }
}
```

This triggers the `disconnected` event, which may initiate reconnection logic.

**Sources:** [src/app/main.js:196-200]()

---

## Reconnection Handling

### Disconnection Strategy

The `disconnected` event handler in [src/app/main.js:203-216]() implements automatic reconnection:

```mermaid
graph TB
    disconnected["Browser 'disconnected' event"]
    checkRelaunch["Check relaunchBrowser flag"]
    tryReconnect["Try puppeteer.connect()<br/>to cdpWsEndpoint"]
    resetPages["pagesManager.resetPages(browser)"]
    reinit["initBrowser(browser, settings, true)"]
    
    newBrowser["Launch newBrowser()"]
    flush["pagesManager.flush()"]
    
    disconnected --> checkRelaunch
    checkRelaunch -->|"true"| tryReconnect
    checkRelaunch -->|"false"| exit["Exit"]
    
    tryReconnect -->|"success"| resetPages
    tryReconnect -->|"failure"| flush
    
    resetPages --> reinit
    flush --> newBrowser
    
    style disconnected fill:#f9f9f9
    style tryReconnect fill:#f9f9f9
    style newBrowser fill:#f9f9f9
```

**Sources:** [src/app/main.js:203-216]()

### Reconnection vs. Relaunch

Two reconnection strategies are attempted:

1. **Reconnect** (preferred): Reuse the existing browser process via [src/app/main.js:207-209]()
   ```javascript
   browser = await puppeteer.connect({ 
     browserWSEndpoint: cdpWsEndpoint, 
     defaultViewport: null 
   });
   await pagesManager.resetPages(browser);
   await initBrowser(browser, settingsManager, true);
   ```

2. **Relaunch** (fallback): Launch a new browser process via [src/app/main.js:211-213]()
   ```javascript
   pagesManager.flush();
   browser = await newBrowser(settingsManager);
   ```

The reconnect strategy preserves the browser's state (cookies, localStorage), while relaunch starts fresh.

**Sources:** [src/app/main.js:207-213]()

### Graceful Shutdown

The `quit()` function in [src/app/main.js:237-242]() disables reconnection before closing:

```javascript
export const quit = async () => {
  relaunchBrowser = false;  // Prevent reconnection
  try {
    await browser.close();
  } catch { }
};
```

This prevents reconnection loops when the application is intentionally shutting down.

**Sources:** [src/app/main.js:237-242]()

---

## Extension Integration

### Extension Loading

The Chrome extension is loaded via arguments in [src/app/main.js:29]() and [src/app/main.js:43-44]():

```javascript
const extpath = path.join(`${getCurrentDir(import.meta.url)}`, "..", "chrome-extension");

chromeArgs.push(
  `--disable-extensions-except=${extpath}`,
  `--load-extension=${extpath}`
);
```

This ensures only the Wirebrowser extension runs, avoiding interference from other extensions.

**Sources:** [src/app/main.js:29](), [src/app/main.js:43-44]()

### Extension Worker Access

The `getExtWorker()` function in [src/app/utils.js:36-47]() waits for the extension's service worker:

```javascript
export const getExtWorker = async (browser) => {
  let serviceWorker;
  try {
    serviceWorker = await browser.waitForTarget(
      target => target.type() === 'service_worker' 
        && target.url().endsWith("/wirebrowser_background.js"),
      { timeout: 3000 }
    );
  } catch (e) {
    console.log("Warning: cannot send message to UI, service worker not running");
    return;
  }
  return await serviceWorker.worker();
};
```

The function searches for a `service_worker` target with the specific extension file name.

**Sources:** [src/app/utils.js:36-47]()

### Initial Page Handling

After the extension is ready, the initial blank page is closed in [src/app/main.js:172-183]():

```javascript
if (!isReconnect) {
  // Wait for extension
  await getExtWorker(browser);
  
  // Close initial page before browser.on("targetdestroyed")
  for (let t of browser.targets()) {
    if (t.type() === 'page') {
      const initialPage = await t.page();
      await browser.newPage();
      await initialPage.close();
      break;
    }
  }
}
```

A new page is opened before closing the initial one to prevent the browser from shutting down due to zero pages.

**Sources:** [src/app/main.js:172-183]()

---

## UI Event Integration

### Browser Control Events

The main process listens for UI events to control the browser lifecycle in [src/app/main.js:224-233]():

```mermaid
graph LR
    ui["Renderer Process"]
    runBrowser["'runBrowser' event"]
    restartBrowser["'restartBrowser' event"]
    
    newBrowserFunc["newBrowser(settingsManager)"]
    browserClose["browser.close()"]
    
    browserRunning["dispatch('browserRunning')"]
    
    ui --> runBrowser
    ui --> restartBrowser
    
    runBrowser --> newBrowserFunc
    newBrowserFunc --> browserRunning
    browserRunning --> ui
    
    restartBrowser --> browserClose
    browserClose -.triggers.-> disconnectedEvent["'disconnected' event<br/>(reconnection logic)"]
    
    style runBrowser fill:#f9f9f9
    style restartBrowser fill:#f9f9f9
    style newBrowserFunc fill:#f9f9f9
```

**Sources:** [src/app/main.js:224-233]()

### Event Handlers

Two UI events control the browser:

1. **`runBrowser`**: Launches the browser [src/app/main.js:224-230]()
   ```javascript
   uiEvents.on("runBrowser", async (data) => {
     browser = await newBrowser(settingsManager);
     if (!browser) {
       return;
     }
     uiEvents.dispatch("browserRunning");
   });
   ```

2. **`restartBrowser`**: Closes the browser, triggering reconnection [src/app/main.js:231-233]()
   ```javascript
   uiEvents.on("restartBrowser", async (data) => {
     await browser.close();
   });
   ```

The restart event relies on the `disconnected` handler to automatically relaunch the browser.

**Sources:** [src/app/main.js:224-233]()

---

## CDP Session Management

### Session Creation

CDP sessions are created on-demand by modules. The `getTargetId()` function demonstrates session creation in [src/app/utils.js:9-10]():

```javascript
const cdpSession = await target.createCDPSession();
const { targetInfo } = await cdpSession.send('Target.getTargetInfo');
```

Each module maintains its own CDP sessions for the specific pages it needs to interact with.

**Sources:** [src/app/utils.js:9-10]()

### CDP in Modules

Modules receive the browser instance and pagesManager in their constructors [src/app/main.js:166]():

```javascript
const m = new module(uiEvents, pagesManager, settingsManager, idManager, browser);
```

This allows modules to:
1. Access pages via `pagesManager.getByPageId(pageId).page`
2. Create CDP sessions via `page.createCDPSession()`
3. Send CDP commands via `cdpSession.send(command, params)`

For detailed CDP session usage in modules, see [Network Interceptor](#4), [Memory Analysis](#5), and [Automation](#6).

**Sources:** [src/app/main.js:166]()

---

## Error Handling

### Launch Failures

Browser launch failures are caught in [src/app/main.js:75-82]():

```javascript
try {
  browser = await puppeteer.launch({ /* ... */ });
} catch (e) {
  console.log("\n\nPuppeteer failed to launch.");
  console.log("If you are on ARM Linux, Puppeteer doesn't provide a bundled Chromium.");
  console.log("Install a compatible version of Chromium manually (e.g. `sudo apt install chromium-browser`), then set:");
  console.log("  export PUPPETEER_EXECUTABLE_PATH=$(which chromium-browser)");
  uiEvents.dispatch("Error", `Puppeteer failed to launch, see the console for detailed error messages`);
  return null;
}
```

This provides user-friendly guidance for common issues like ARM Linux compatibility.

**Sources:** [src/app/main.js:75-82]()

### Reconnection Failures

Both reconnection strategies are wrapped in try-catch in [src/app/main.js:205-214]():

```javascript
try {
  console.log("Reconnecting to browser");
  browser = await puppeteer.connect({ browserWSEndpoint: cdpWsEndpoint, defaultViewport: null });
  await pagesManager.resetPages(browser);
  await initBrowser(browser, settingsManager, true);
} catch (e) {
  console.log("Reloading browser");
  pagesManager.flush();
  browser = await newBrowser(settingsManager);
}
```

If reconnection fails (e.g., browser process died), it falls back to launching a new browser.

**Sources:** [src/app/main.js:205-214]()

---

## Summary

The browser control system provides a robust foundation for Wirebrowser's capabilities:

- **Puppeteer Integration**: Launches Chromium with debugging-optimized flags
- **Target Tracking**: Monitors page creation/destruction via Puppeteer events
- **CDP Management**: Provides CDP access to modules for protocol-level control
- **Extension Coordination**: Syncs tabIds between Node.js and Chrome extension
- **Auto-Exec Injection**: Injects scripts at three page lifecycle points
- **Automatic Reconnection**: Recovers from disconnections by reconnecting or relaunching
- **Event-Driven Control**: Integrates with UI via event bus for lifecycle commands

The Pages Manager ([#11.1](#11.1)) builds on this foundation to provide a centralized page tracking system, while the Chrome Extension ([#11.2](#11.2)) assists with page coordination and messaging.

---

