<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 5 Frontend Components · fetched 2026-11-16 -->

# Frontend Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wwwroot/files/index.html](wwwroot/files/index.html)
- [wwwroot/js/modelviewer.js](wwwroot/js/modelviewer.js)
- [wwwroot/mv/index.html](wwwroot/mv/index.html)

</details>



This document covers the web-based frontend interfaces that provide user interaction with wow.tools.local. These components handle file browsing, 3D model viewing, and various specialized data exploration interfaces.

For information about the backend API endpoints that power these interfaces, see [API Reference](#4). For database browsing components specifically, see [Database Browser](#5.3).

## Architecture Overview

The frontend architecture consists of several specialized single-page applications, each serving different data exploration needs. All interfaces share common libraries and styling but implement distinct interaction patterns optimized for their specific use cases.

### Frontend Component Structure

```mermaid
graph TB
    subgraph "Common Frontend Infrastructure"
        Bootstrap["Bootstrap CSS/JS<br/>UI Framework"]
        jQuery["jQuery<br/>DOM Manipulation"]
        DataTables["DataTables<br/>Table Management"]
        FontAwesome["Font Awesome<br/>Icons"]
    end
    
    subgraph "Main Interface Components"
        FileBrowser["index.html<br/>File Browser"]
        ModelViewer["mv/index.html<br/>3D Model Viewer"]
        DBCBrowser["dbc/index.html<br/>Database Browser"]
        BuildsPage["builds/index.html<br/>Build Management"]
        NamingTool["naming.html<br/>Naming Interface"]
        MapViewer["maps/index.html<br/>Map Viewer"]
    end
    
    subgraph "JavaScript Modules"
        FilesJS["files.js<br/>File Operations"]
        ModelViewerJS["modelviewer.js<br/>3D Rendering"]
        MainJS["main.js<br/>Shared Utilities"]
        AnimsJS["anims.js<br/>Animation Data"]
        BufoJS["bufo.js<br/>Buffer Operations"]
    end
    
    Bootstrap --> FileBrowser
    Bootstrap --> ModelViewer
    Bootstrap --> DBCBrowser
    jQuery --> FilesJS
    jQuery --> ModelViewerJS
    DataTables --> FileBrowser
    DataTables --> ModelViewer
    
    FileBrowser --> FilesJS
    ModelViewer --> ModelViewerJS
    ModelViewer --> AnimsJS
    FileBrowser --> MainJS
    ModelViewer --> MainJS
```

Sources: [wwwroot/files/index.html:20-40](), [wwwroot/mv/index.html:20-40](), [wwwroot/js/modelviewer.js:1-50]()

### Client-Side Data Flow

```mermaid
flowchart LR
    subgraph "User Interactions"
        Search["Search Input<br/>#dt-search-0"]
        FileSelect["File Selection<br/>DataTable Rows"]
        ModelLoad["Model Loading<br/>loadModel()"]
        Settings["Settings Forms<br/>localStorage"]
    end
    
    subgraph "Data Processing"
        DataTable["DataTable AJAX<br/>/listfile/files"]
        FileInfo["File Metadata<br/>/listfile/info"]
        ModelData["Model Loading<br/>/casc/fdid"]
        DisplayInfo["Display Data<br/>/dbc/peek/*"]
    end
    
    subgraph "Rendering & Output"
        TableView["File Listing<br/>DataTable render"]
        ModelRender["3D Rendering<br/>WebAssembly Module"]
        PreviewModal["File Preview<br/>#previewModal"]
        Downloads["File Downloads<br/>Direct Links"]
    end
    
    Search --> DataTable
    FileSelect --> FileInfo
    FileSelect --> PreviewModal
    ModelLoad --> ModelData
    ModelLoad --> DisplayInfo
    
    DataTable --> TableView
    ModelData --> ModelRender
    DisplayInfo --> ModelRender
    FileInfo --> Downloads
    
    Settings --> DataTable
    Settings --> ModelRender
```

Sources: [wwwroot/files/index.html:345-370](), [wwwroot/js/modelviewer.js:578-660](), [wwwroot/js/modelviewer.js:231-255]()

## File Browser Interface

The file browser serves as the primary interface for exploring WoW game files, implemented in `index.html` with supporting JavaScript in `files.js`.

### Core Functionality

The interface centers around a DataTables-powered file listing with server-side processing:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| DataTable | File listing with pagination | Server-side processing via `/listfile/files` |
| Search System | Advanced filtering syntax | Client-side parsing with special operators |
| Preview System | In-browser file preview | Modal-based with type detection |
| Download Queue | Bulk file operations | Client-side queue management |

### Search Functionality

The search system supports specialized operators for filtering files:

- `type:extension` - Filter by file type
- `unnamed` - Files without known names
- `encrypted` - Files requiring decryption keys
- `range:start-end` - FileDataID ranges
- `haslookup` - Files with filename hashes

Sources: [wwwroot/files/index.html:115-127]()

### DataTable Configuration

```mermaid
graph TB
    subgraph "DataTable Setup"
        ServerSide["serverSide: true<br/>AJAX Processing"]
        Columns["Column Definitions<br/>FDID, Filename, Lookup, Versions"]
        Rendering["Custom Renderers<br/>Icons, Links, Tooltips"]
        Pagination["Pagination<br/>inputPaging layout"]
    end
    
    subgraph "AJAX Integration"
        Endpoint["/listfile/files<br/>Server Endpoint"]
        Parameters["Request Parameters<br/>search, page, sort"]
        Response["JSON Response<br/>File Data Arrays"]
    end
    
    subgraph "UI Updates"
        URLHash["URL Hash Updates<br/>locationHashChanged()"]
        Popovers["Bootstrap Popovers<br/>Metadata Display"]
        Icons["Status Icons<br/>Encryption, Locale, Usage"]
    end
    
    ServerSide --> Endpoint
    Parameters --> Response
    Response --> Rendering
    Rendering --> URLHash
    Rendering --> Popovers
    Columns --> Icons
```

Sources: [wwwroot/files/index.html:345-569](), [wwwroot/files/index.html:571-593]()

### Modal System

The interface uses Bootstrap modals for various functions:

- **Settings Modal** (`#settingsModal`) - User preferences stored in localStorage
- **Help Modal** (`#helpModal`) - Search syntax documentation  
- **Preview Modal** (`#previewModal`) - File content preview
- **More Info Modal** (`#moreInfoModal`) - Detailed file metadata
- **Content Hash Modal** (`#chashModal`) - Hash-based file lookup

Sources: [wwwroot/files/index.html:85-179]()

## 3D Model Viewer

The model viewer provides WebGL-based 3D rendering of WoW assets, implemented across `mv/index.html` and `modelviewer.js`.

### WebAssembly Integration

The viewer relies on a WebAssembly module for 3D rendering:

```mermaid
graph TB
    subgraph "Module Initialization"
        ModuleSetup["Module Configuration<br/>onRuntimeInitialized"]
        CanvasSetup["Canvas Element<br/>#wowcanvas"]
        URLSetup["URL Configuration<br/>allocateUTF8()"]
        SceneInit["Scene Creation<br/>Module._createWebJsScene()"]
    end
    
    subgraph "Rendering Loop"
        RequestFrame["requestAnimationFrame<br/>renderfunc()"]
        GameLoop["Module._gameloop()<br/>Delta Time Processing"]
        StatsUpdate["Performance Stats<br/>stats.begin/end()"]
    end
    
    subgraph "Asset Loading"
        ModelLoad["Model Loading<br/>Module._setScene()"]
        TextureLoad["Texture Loading<br/>Module._setTextures()"]
        AnimationLoad["Animation Control<br/>Module._setAnimationId()"]
    end
    
    ModuleSetup --> CanvasSetup
    CanvasSetup --> URLSetup
    URLSetup --> SceneInit
    SceneInit --> RequestFrame
    RequestFrame --> GameLoop
    GameLoop --> StatsUpdate
    StatsUpdate --> RequestFrame
    
    ModelLoad --> GameLoop
    TextureLoad --> GameLoop
    AnimationLoad --> GameLoop
```

Sources: [wwwroot/js/modelviewer.js:3-10](), [wwwroot/js/modelviewer.js:231-255](), [wwwroot/js/modelviewer.js:443-465]()

### Model Loading System

The model loading system handles different asset types:

```javascript
// M2 Models (creatures, props)
Module._setScene(0, ptrName, -1);
Module._setSceneFileDataId(0, Current.fileDataID, -1);

// WMO Models (buildings, dungeons)  
Module._setScene(1, ptrName, -1);
Module._setSceneFileDataId(1, Current.fileDataID, -1);

// ADT Terrain
Module._setScene(2, ptrName, -1);
Module._setSceneFileDataId(2, Current.fileDataID, -1);
```

Sources: [wwwroot/js/modelviewer.js:618-658]()

### Display ID Management

The viewer supports both legacy texture arrays and modern DisplayID-based appearance systems:

```mermaid
flowchart LR
    subgraph "Display ID Resolution"
        CreatureDisplayInfo["/dbc/peek/CreatureDisplayInfo<br/>CDI Lookup"]
        ItemDisplayInfo["/dbc/peek/ItemDisplayInfo<br/>IDI Lookup"]
        ModelFileData["/dbc/peek/ModelFileData<br/>Resource Mapping"]
    end
    
    subgraph "Asset Resolution"
        TextureFileData["/dbc/peek/TextureFileData<br/>Material Resources"]
        ParticleColor["/dbc/peek/ParticleColor<br/>Effect Colors"]
        GeosetData["/dbc/find/CreatureDisplayInfoGeosetData<br/>Mesh Visibility"]
    end
    
    subgraph "Rendering Application"
        SetTextures["setModelTextures()<br/>Texture Array"]
        SetGeosets["updateEnabledGeosets()<br/>Mesh Array"]
        SetParticles["Module._setReplaceParticleColors()<br/>Effect Colors"]
    end
    
    CreatureDisplayInfo --> TextureFileData
    ItemDisplayInfo --> TextureFileData
    ModelFileData --> TextureFileData
    CreatureDisplayInfo --> ParticleColor
    CreatureDisplayInfo --> GeosetData
    
    TextureFileData --> SetTextures
    ParticleColor --> SetParticles  
    GeosetData --> SetGeosets
```

Sources: [wwwroot/js/modelviewer.js:668-789](), [wwwroot/js/modelviewer.js:1077-1199]()

### Control Interface

The model viewer provides several control interfaces:

| Control Type | Purpose | Implementation |
|--------------|---------|----------------|
| Animation Select | Animation playback | `#animationSelect` with animation IDs |
| Skin Select | Texture/Display selection | `#skinSelect` with DisplayID options |
| Geoset Controls | Mesh visibility | Dynamic form generation |
| Texture Override | Manual texture assignment | Form inputs for each texture slot |
| Screenshot Combos | Batch screenshot generation | Automated texture/geoset combinations |

Sources: [wwwroot/mv/index.html:109-151](), [wwwroot/js/modelviewer.js:336-441]()

## Common Frontend Patterns

### Settings Management

Both interfaces use localStorage for persistent settings:

```javascript
// Settings loading pattern
function loadSettings() {
    var storedValue = localStorage.getItem('settings[key]');
    if (storedValue) {
        Settings.key = (storedValue == "1");
    }
    document.getElementById("checkboxId").checked = Settings.key;
}

// Settings saving pattern  
function saveSettings() {
    if (document.getElementById("checkboxId").checked) {
        localStorage.setItem('settings[key]', '1');
    } else {
        localStorage.setItem('settings[key]', '0');
    }
}
```

Sources: [wwwroot/files/index.html:235-318](), [wwwroot/js/modelviewer.js:66-170]()

### AJAX Error Handling

Standard error handling pattern across interfaces:

```javascript
$.ajax({
    url: endpoint,
    data: parameters
})
.done(function(data) {
    // Success handling
})
.fail(function(xhr, status, error) {
    // Error handling
});
```

Sources: [wwwroot/js/modelviewer.js:591-659](), [wwwroot/js/modelviewer.js:872-934]()

### URL State Management

Both main interfaces maintain URL state for bookmarking and navigation:

```javascript
// URL hash updates
var url = "search=" + searchString + "&page=" + pageNumber;
window.location.hash = url;

// Hash change handling
window.onhashchange = function() {
    var params = parseHashParameters();
    updateInterfaceState(params);
};
```

Sources: [wwwroot/files/index.html:580-587](), [wwwroot/files/index.html:604-641]()

### Performance Monitoring

The model viewer includes performance monitoring via the Stats library:

```javascript
var stats = new Stats();
stats.showPanel(1); // FPS panel

// In render loop
function renderfunc(now) {
    stats.begin();
    // Rendering operations
    stats.end();
    requestAnimationFrame(renderfunc);
}
```

Sources: [wwwroot/js/modelviewer.js:59-80](), [wwwroot/js/modelviewer.js:443-465]()

---

