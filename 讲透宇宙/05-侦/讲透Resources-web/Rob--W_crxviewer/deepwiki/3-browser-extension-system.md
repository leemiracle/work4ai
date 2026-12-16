<!-- source: DeepWiki mcp.deepwiki.com · repo Rob--W/crxviewer · page 3 Browser Extension System · fetched 2026-11-16 -->

# Browser Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/background.js](src/background.js)
- [src/manifest.json](src/manifest.json)

</details>



This document explains how CRX Viewer operates as a cross-browser extension, detailing the platform-specific features, background processes, and browser integration mechanisms that enable the extension to function across Chrome, Firefox, and Opera with their different APIs and permission models.

For information about the core application logic that processes extension files, see [Core Application Architecture](#2). For details about the build system that generates platform-specific packages, see [Build and Development System](#5).

## Extension Architecture Overview

CRX Viewer implements a multi-browser extension architecture that adapts to different browser APIs while maintaining shared core functionality. The system uses platform-specific manifest files and conditional compilation to handle browser differences [src/manifest.json:1-43]().

```mermaid
graph TB
    subgraph "Browser Integration Layer"
        Chrome["Chrome/Edge Browser<br/>Manifest V3"]
        Firefox["Firefox Browser<br/>Manifest V2"]
        Opera["Opera Browser<br/>Manifest V3"]
    end
    
    subgraph "Extension Runtime Components"
        BackgroundScript["background.js<br/>Page Action Controller"]
        ServiceWorker["service_worker.js<br/>Chrome/Opera Runtime"]
        ContextMenu["bg-contextmenu.js<br/>Context Menu Handler"]
    end
    
    subgraph "Manifest Configuration System"
        ChromeManifest["manifest.json<br/>Chrome/Edge Config"]
        FirefoxManifest["manifest_firefox.json<br/>Firefox Config"]
        OperaManifest["manifest_opera.json<br/>Opera Config"]
    end
    
    Chrome --> ChromeManifest
    Firefox --> FirefoxManifest
    Opera --> OperaManifest
    
    ChromeManifest --> ServiceWorker
    FirefoxManifest --> BackgroundScript
    OperaManifest --> ServiceWorker
    
    BackgroundScript --> ContextMenu
    ServiceWorker --> ContextMenu
```

**Extension Runtime Architecture**

This diagram shows how CRX Viewer adapts to different browser environments through manifest-driven configuration and platform-specific runtime components.

Sources: [src/background.js:1-168](), [src/manifest.json:1-43]()

## 3.1. Multi-Browser Support

CRX Viewer maintains distinct manifest files and configuration strategies to support Chrome, Firefox, and Opera. Each platform configuration accommodates specific manifest versions (Manifest V3 for Chrome/Opera and Manifest V2 for Firefox) and varying permission requirements [src/manifest.json:1-43]().

For detailed information on manifest files, browser-specific configurations, permission models, and API differences, see [Multi-Browser Support](#3.1).

Sources: [src/manifest.json:1-43]()

## 3.2. Background Scripts and Extension Runtime

The extension runtime relies on background scripts and service workers to manage browser actions, context menus, and lifecycle events. In Chrome and Opera, a service worker (`service_worker.js`) handles background processes [src/manifest.json:8-10](), while Firefox utilizes background scripts and event pages [src/background.js:15-168]().

For detailed explanations of `background.js`, `service_worker.js`, and `bg-contextmenu.js` for managing page actions and context menus, see [Background Scripts and Extension Runtime](#3.2).

Sources: [src/background.js:1-168](), [src/manifest.json:8-10]()

## 3.3. Extension Popup Interface

User interactions with the browser toolbar trigger popup interfaces that allow users to download extensions and launch the viewer directly from browser action icons [src/manifest.json:11-18](). 

For detailed documentation on `popup.js` and `popup.html` functionality, see [Extension Popup Interface](#3.3).

Sources: [src/manifest.json:11-18]()

## 3.4. User Configuration System

CRX Viewer provides options pages (`options.html` and `options.js`) for users to customize extension behavior, such as controlling context menu visibility, action click behaviors, and storage preferences [src/background.js:32-33]().

For explanations of the options interface and preference management logic, see [User Configuration System](#3.4).

Sources: [src/background.js:32-33](), [src/manifest.json:24-27]()

---

