<!-- source: DeepWiki mcp.deepwiki.com · repo mickael-kerjean/filestash · page 4 File Viewers and Editors · fetched 2026-11-19 -->

# File Viewers and Editors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/assets/components/loader.js](public/assets/components/loader.js)
- [public/assets/lib/animate.js](public/assets/lib/animate.js)
- [public/assets/lib/chromecast.js](public/assets/lib/chromecast.js)
- [public/assets/pages/ctrl_viewerpage.js](public/assets/pages/ctrl_viewerpage.js)
- [public/assets/pages/viewerpage/application_audio.js](public/assets/pages/viewerpage/application_audio.js)
- [public/assets/pages/viewerpage/application_downloader.js](public/assets/pages/viewerpage/application_downloader.js)
- [public/assets/pages/viewerpage/application_ebook.js](public/assets/pages/viewerpage/application_ebook.js)
- [public/assets/pages/viewerpage/application_editor.js](public/assets/pages/viewerpage/application_editor.js)
- [public/assets/pages/viewerpage/application_image.css](public/assets/pages/viewerpage/application_image.css)
- [public/assets/pages/viewerpage/application_image.js](public/assets/pages/viewerpage/application_image.js)
- [public/assets/pages/viewerpage/application_video.js](public/assets/pages/viewerpage/application_video.js)
- [public/assets/pages/viewerpage/component_menubar.js](public/assets/pages/viewerpage/component_menubar.js)
- [public/assets/pages/viewerpage/mimetype.js](public/assets/pages/viewerpage/mimetype.js)

</details>



## Purpose and Scope

This document details Filestash's file viewing and editing system, which allows users to view, edit, and interact with various file types directly in the browser. This system encompasses MIME type detection, viewer selection, and specialized viewers for different file formats including text/code, images, PDFs, videos, audio, and more.

For information about file management and navigation interfaces, see [File Management](#3) and [File Browser Interface](#3.1). For details on uploading files, see [File Upload System](#3.2).

## Viewer System Architecture

The Filestash file viewer system is built around dynamically selecting and loading the appropriate viewer component based on the file's MIME type. The `ctrl_viewerpage.js` controller acts as the main entry point for the viewer SPA, orchestrating the loading of specific application modules via a module memory cache [public/assets/pages/ctrl_viewerpage.js:19-62]().

### System Flow Diagram
The following diagram maps the high-level request to the specific code entities responsible for rendering the viewer.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["User clicks a file"]
        FileDetection["Determine File Type"]
        ModuleLoading["Load Specialized UI"]
    end

    subgraph "Code Entity Space"
        UserRequest --> ctrl_viewerpage["ctrl_viewerpage.js: WithShell"]
        ctrl_viewerpage --> opener["mimetype.js: opener()"]
        opener --> getMimeType["mimetype.js: getMimeType()"]
        getMimeType --> mime_json["config/mime.json"]
        
        opener --> loadModule["ctrl_viewerpage.js: loadModuleWithMemory()"]
        
        loadModule --> app_editor["application_editor.js"]
        loadModule --> app_image["application_image.js"]
        loadModule --> app_video["application_video.js"]
        loadModule --> app_table["application_table.js"]
        loadModule --> app_pdf["application_pdf.js"]
    end
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:19-52]()
- [public/assets/pages/ctrl_viewerpage.js:64-86]()
- [public/assets/pages/viewerpage/mimetype.js:3-42]()
- [public/assets/pages/viewerpage/application_editor.js:27-41]()

## MIME Type System and Viewer Selection

### MIME Type Detection

The viewer selection begins with determining the file's MIME type based on its extension. This mapping is defined in `config/mime.json` and is utilized by the client-side `getMimeType` helper [public/assets/pages/viewerpage/mimetype.js:44-46]().

### Opener Dispatch System

The `opener` function follows a hierarchical approach to determine the appropriate viewer application:
1. **Plugin Overrides**: Check for high-priority overrides via `window.overrides["xdg-open"]` [public/assets/pages/viewerpage/mimetype.js:7-12]().
2. **Registered Plugins**: Check for installed plugins registered for the specific MIME type [public/assets/pages/viewerpage/mimetype.js:14-15]().
3. **Hardcoded Defaults**: Fall back to built-in handlers based on MIME category (e.g., `text/*` or `application/json` defaults to the editor) [public/assets/pages/viewerpage/mimetype.js:17-41]().

For details, see [MIME Type System](#4.1).

Sources:
- [public/assets/pages/viewerpage/mimetype.js:1-46]()

## Core Viewer Types

### Text and Code Editor
The code editor uses CodeMirror and supports advanced features like Vim/Emacs keybindings [public/assets/pages/viewerpage/application_editor.js:81-102](). It implements a `MAX_EDIT_SIZE` limit of 100MB [public/assets/pages/viewerpage/application_editor.js:23]() and a specialized save pipeline that uses a Floating Action Button (FAB) to trigger the `save` command [public/assets/pages/viewerpage/application_editor.js:145-162]().

For details, see [Text and Code Editor](#4.2).

### Media Viewers
Dedicated viewers handle media content with specialized libraries:
- **Images**: Features EXIF information panels, zoom capabilities, and Chromecast support for JPEGs and PNGs [public/assets/pages/viewerpage/application_image.js:59-123]().
- **Video**: Uses `hls.js` for streaming and custom playback controls [public/assets/pages/viewerpage/application_video.js:8-91]().
- **Audio**: Integrates `WaveSurfer` for visual waveform rendering and playback [public/assets/pages/viewerpage/application_audio.js:44-74]().

For details, see [Media Viewers](#4.3).

### Table Viewer
The table viewer (`application_table.js`) provides a high-interface for tabular data (CSV, Excel).
- **Infinite Scroll**: Loads rows in chunks to maintain performance.
- **In-memory Search**: Real-time filtering of the table body.

### PDF Viewer
Filestash employs a dual-strategy for PDFs:
1. **Native**: Uses the browser's built-in `<embed>` tag if available.
2. **PDF.js**: Falls back to canvas-based rendering using the `pdfjsLib` for browsers without native support.

### Map Viewer
Geospatial data (GeoJSON, KML, etc.) is rendered using the Leaflet library. It supports popup content and automatic map centering based on the data bounds.

### Office Document Integration
Filestash integrates with external office suites (OnlyOffice, Collabora) and provides client-side viewing capabilities for documents.

For details, see [Office Document Integration](#4.4).

## Component Lifecycle and UI Patterns

Viewers generally follow a common lifecycle pattern managed by the `viewerpage` controller:

```mermaid
sequenceDiagram
    participant Ctrl as ctrl_viewerpage.js
    participant App as application_*.js
    participant Menu as component_menubar.js
    participant Loader as components/loader.js

    Ctrl->>App: default(render, opts)
    App->>Loader: createLoader($page)
    App->>Menu: renderMenubar($menubar, buttons)
    Note over App: Fetch content (ajax/cat)
    App->>Loader: removeLoader()
    App->>App: Render content to DOM
```

Sources:
- [public/assets/pages/ctrl_viewerpage.js:64-75]()
- [public/assets/pages/viewerpage/application_editor.js:27-46]()
- [public/assets/pages/viewerpage/component_menubar.js:41-47]()
- [public/assets/components/loader.js:47-79]()

---

