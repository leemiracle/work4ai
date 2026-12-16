<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 7 Browser Extension · fetched 2026-11-16 -->

# Browser Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [userscript/de4js_helper.meta.js](userscript/de4js_helper.meta.js)
- [userscript/de4js_helper.user.js](userscript/de4js_helper.user.js)

</details>



## Purpose and Scope

This document covers the de4js browser extension (userscript) that enhances the core deobfuscation functionality by integrating with JSNice.org for advanced variable renaming and code beautification. The extension provides an additional "Unreadable" option in the de4js web interface that leverages external services for improved deobfuscation results.

For information about the core deobfuscation algorithms, see [Deobfuscation Engine](#4.2). For details about the main web interface, see [Web Interface](#4.1).

## Overview

The de4js helper is a Greasemonkey/Tampermonkey userscript that extends the functionality of the de4js web application. It enables cross-origin requests to JSNice.org, providing users with enhanced deobfuscation capabilities through variable renaming and advanced code analysis.

**Key Features:**
- Integration with JSNice.org API for variable renaming
- Automatic online/offline detection and UI adaptation  
- Real-time processing triggered by user interactions
- Seamless integration with existing de4js interface elements

## UserScript Architecture

```mermaid
graph TB
    subgraph "Browser Environment"
        TM["Tampermonkey/Greasemonkey<br/>Extension Manager"]
        DE4JS["de4js Web Application<br/>Main Interface"]
    end
    
    subgraph "UserScript Components"
        META["de4js_helper.meta.js<br/>Metadata & Version Info"]
        MAIN["de4js_helper.user.js<br/>Core Logic & Integration"]
    end
    
    subgraph "DOM Integration Points"
        NICIFY["nicify checkbox<br/>('#nicify')"]
        INPUT["input textarea<br/>('#input')"] 
        OUTPUT["output textarea<br/>('#readable')"]
        VIEW["view element<br/>('#view')"]
        NONE["none checkbox<br/>('#none')"]
    end
    
    subgraph "External Services"
        JSNICE["jsnice.org API<br/>/beautify endpoint"]
    end
    
    TM --> META
    TM --> MAIN
    MAIN --> DE4JS
    
    MAIN --> NICIFY
    MAIN --> INPUT
    MAIN --> OUTPUT  
    MAIN --> VIEW
    MAIN --> NONE
    
    MAIN --> JSNICE
```

Sources: [userscript/de4js_helper.user.js:1-89](), [userscript/de4js_helper.meta.js:1-7]()

## Installation and Configuration

### UserScript Metadata

The userscript is configured with specific metadata that defines its execution parameters:

| Property | Value | Purpose |
|----------|--------|---------|
| `@name` | de4js helper | Display name in extension managers |
| `@namespace` | https://baivong.github.io/de4js/ | Unique identifier namespace |
| `@match` | {{ site.url }}/de4js/ | Target URL pattern for execution |
| `@include` | localhost:4000/de4js/ | Local development environment |
| `@connect` | jsnice.org | Allowed cross-origin domain |
| `@grant` | GM_xmlhttpRequest | Required permissions for API calls |
| `@run-at` | document-idle | Execution timing |

Sources: [userscript/de4js_helper.user.js:3-21]()

### Required Permissions

The userscript requires specific browser permissions:
- `GM_xmlhttpRequest` / `GM.xmlHttpRequest` for cross-origin requests to JSNice.org
- Access to the de4js domain and localhost for development

## Core Functionality

### JSNice Integration Logic

```mermaid
flowchart TD
    START["User Input or Checkbox Change"]
    ONLINE{"isOnine() Check<br/>navigator.onLine"}
    GETTXT["Extract Text from<br/>view.textContent or input.value"]
    HASTXT{"Text Available?"}
    ADDWAIT["Add 'waiting' class<br/>to view element"]
    GMREQ["GM.xmlHttpRequest<br/>POST to jsnice.org/beautify"]
    RESPONSE{"Response Contains<br/>response.js?"}
    SUCCESS["Update output.value<br/>Trigger output.onchange()"]
    ERROR["Display 'Unknown error'<br/>in view.textContent"]
    RESET["Reset nicify.checked = false<br/>Set none.checked = true"]
    
    START --> ONLINE
    ONLINE -->|false| END["Exit - Offline"]
    ONLINE -->|true| GETTXT
    GETTXT --> HASTXT
    HASTXT -->|false| END
    HASTXT -->|true| ADDWAIT
    ADDWAIT --> GMREQ
    GMREQ --> RESPONSE
    RESPONSE -->|true| SUCCESS
    RESPONSE -->|false| ERROR
    SUCCESS --> RESET
    ERROR --> RESET
    RESET --> END
```

Sources: [userscript/de4js_helper.user.js:32-64]()

### DOM Element Integration

The userscript integrates with specific DOM elements in the de4js interface:

| Element | ID | Purpose | Usage |
|---------|----|---------| ------|
| `nicify` | #nicify | Checkbox to trigger JSNice | Event listener target |
| `input` | #input | Source code input area | Fallback text source |
| `output` | #readable | Processed output area | Result destination |
| `view` | #view | Display/preview area | Primary text source |
| `none` | #none | Default option checkbox | Reset state after processing |

Sources: [userscript/de4js_helper.user.js:25-30]()

## Event Handling System

### Event Listener Configuration

```mermaid
graph LR
    subgraph "Input Events"
        INPUTEV["input.addEventListener<br/>('input', jsnice)"]
    end
    
    subgraph "Checkbox Events"  
        CLICKEV["nicify.addEventListener<br/>('click', jsnice)"]
        CHANGEEV["nicify.addEventListener<br/>('onchange', jsnice)"]
    end
    
    subgraph "Network Events"
        ONLINEEV["window.addEventListener<br/>('online', isOnine)"]
        OFFLINEEV["window.addEventListener<br/>('offline', isOnine)"]
    end
    
    subgraph "Handler Functions"
        JSNICE["jsnice()<br/>Main processing function"]
        ISONLINE["isOnine()<br/>Status check & UI update"]
    end
    
    INPUTEV --> JSNICE
    CLICKEV --> JSNICE
    CHANGEEV --> JSNICE
    
    ONLINEEV --> ISONLINE
    OFFLINEEV --> ISONLINE
```

Sources: [userscript/de4js_helper.user.js:74-88]()

## API Integration

### JSNice.org Request Configuration

The userscript makes POST requests to the JSNice.org API with specific parameters:

```
URL: http://jsnice.org/beautify
Method: POST
Parameters:
  - pretty=0 (disable pretty printing)
  - rename=1 (enable variable renaming)  
  - types=0 (disable type inference)
  - packers=0 (disable packer detection)
  - transpile=0 (disable transpilation)
  - suggest=0 (disable suggestions)
Data: Raw JavaScript source code
```

The API response is expected in JSON format with the processed JavaScript in the `response.js` field.

Sources: [userscript/de4js_helper.user.js:38-48]()

### Online/Offline State Management

The `isOnine()` function manages the availability of JSNice integration based on network connectivity:

- Monitors `navigator.onLine` status
- Disables/enables the `nicify` checkbox based on connectivity
- Automatically updates UI state when network status changes
- Prevents API calls when offline

Sources: [userscript/de4js_helper.user.js:66-69](), [userscript/de4js_helper.user.js:86-88]()

## Error Handling

The userscript implements error handling at multiple levels:

1. **Network Connectivity**: Prevents execution when offline
2. **Input Validation**: Checks for empty or missing input text  
3. **API Response Validation**: Verifies JSNice response structure
4. **Error Display**: Shows "Unknown error" message for failed requests
5. **State Reset**: Ensures UI returns to consistent state after operations

Sources: [userscript/de4js_helper.user.js:32-64]()

---

