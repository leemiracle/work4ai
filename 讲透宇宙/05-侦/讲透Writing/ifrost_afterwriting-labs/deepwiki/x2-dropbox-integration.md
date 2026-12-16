<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Dropbox Integration · fetched 2026-11-12 -->

# Dropbox Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/utils/dropbox.js
- test/acceptance/spec/app.js
- test/acceptance/spec/open.js
- test/acceptance/spec/preview.js
- test/acceptance/spec/save.js
- test/acceptance/spec/settings.js
- test/acceptance/spec/smoke.js

</details>



This document details the Dropbox integration within the afterwriting-labs application, explaining how users can load from and save files to their Dropbox accounts. For information about other storage options, see [Local Storage](#3.3.1) and [Google Drive Integration](#3.3.3).

## Overview

The Dropbox integration enables users to:
- Authenticate with their Dropbox account
- Browse and open Fountain screenplay files from Dropbox
- Save Fountain screenplay files to Dropbox
- Save generated PDF files to Dropbox

The integration is implemented using the Dropbox JavaScript SDK and operates entirely client-side.

Sources: [js/utils/dropbox.js:1-276]()

## Authentication Flow

The application uses the Dropbox OAuth 2.0 flow to authorize access to user files.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "AfterWriting App" as A
    participant "Auth Popup" as P
    participant "Dropbox API" as D
    
    U->>A: "Click Open/Save to Dropbox"
    A->>A: "Check if already authenticated"
    alt Not authenticated
        A->>P: "Open popup with Dropbox auth URL"
        P->>D: "Request authorization"
        D->>P: "Authorization page"
        U->>P: "Authorize app"
        D->>P: "Redirect with access token"
        P->>A: "Post message with token"
        A->>A: "Store token in cookie"
    end
    A->>D: "Make API request with token"
    D->>A: "Return requested data"
    A->>U: "Display files/confirmation"
```

The authentication process is triggered when a user attempts to open or save a file to Dropbox. If not already authenticated, the application creates a popup window where the user can authorize access. Upon successful authorization, the token is stored in a cookie for future use.

Sources: [js/utils/dropbox.js:23-67]()

## Core Components

```mermaid
graph TD
    subgraph "Dropbox Integration"
        DropboxUtil["dropbox.js Utility Module"]
        DropboxSDK["Dropbox JavaScript SDK"]
        AuthModule["Authentication Handler"]
        FileOperations["File Operations"]
    end
    
    subgraph "App Components"
        IoModel["IO Model"]
        OpenController["Open Controller"]
        SaveController["Save Controller"]
        UIComponents["UI Components"]
    end
    
    IoModel --> DropboxUtil
    OpenController --> DropboxUtil
    SaveController --> DropboxUtil
    
    DropboxUtil --> AuthModule
    DropboxUtil --> FileOperations
    DropboxUtil --> DropboxSDK
    
    DropboxSDK --> "filesListFolder()"
    DropboxSDK --> "filesListFolderContinue()"
    DropboxSDK --> "filesDownload()"
    DropboxSDK --> "filesUpload()"
    
    UIComponents --> "Tree View"
    UIComponents --> "File Browser"
```

The Dropbox integration is primarily implemented in the `dropbox.js` utility module, which interfaces with the Dropbox JavaScript SDK. This module provides authentication, file listing, file loading, and file saving functionality to the application's Open and Save controllers.

Sources: [js/utils/dropbox.js:1-276]()

## Key Functions

### Initialization and Availability Check

The Dropbox module must be initialized before use, and it checks if it's available (not being used from a local file system).

```javascript
module.init = function() {
    this.initialised = true;
};

module.is_available = function() {
    return this.initialised && window.location.protocol !== 'file:';
};
```

Sources: [js/utils/dropbox.js:15-21]()

### File Operations

The module provides three main file operations:

1. **Listing files** - Retrieves a list of files and folders from Dropbox
2. **Loading files** - Downloads a file from Dropbox and loads its content into the editor
3. **Saving files** - Uploads a file to Dropbox, either a Fountain screenplay or a PDF

All operations are wrapped in an authentication method that ensures the user is authenticated before proceeding.

Sources: [js/utils/dropbox.js:90-269]()

## File Listing Process

```mermaid
flowchart TD
    start["list() Function Call"] --> auth["Authenticate with Dropbox"]
    auth --> isLazy{"Lazy Loading Enabled?"}
    
    isLazy -- "Yes" --> lazyList["Return a callback function\nfor on-demand loading"]
    isLazy -- "No" --> listAll["List all files recursively"]
    
    listAll --> pagination["Handle Pagination with conflate()"]
    pagination --> processResults["Process API Response"]
    processResults --> buildTree["Build File/Folder Tree"]
    buildTree --> returnTree["Return Tree to Callback"]
    
    lazyList --> callback["Return to Callback"]
```

The file listing process supports both eager loading (loading all files at once) and lazy loading (loading folders only when expanded). The implementation uses the Dropbox API's pagination support to handle large directories.

Sources: [js/utils/dropbox.js:90-192](), [js/utils/dropbox.js:194-206]()

## Loading and Saving Files

### Loading Files

```javascript
var load_file = function(path, callback) {
    client.filesDownload({
        path: path
    }).then(function(data) {
        var fileReader = new FileReader();
        fileReader.onload = function() {
            callback(this.result);
        };
        fileReader.readAsText(data.fileBlob);
    }).catch(function() {
        $.prompt('Cannot open the file');
        callback(undefined);
    });
};
```

When loading a file, the module:
1. Calls the Dropbox SDK's `filesDownload` method
2. Uses a `FileReader` to read the file content as text
3. Passes the content to the callback function

Sources: [js/utils/dropbox.js:208-222]()

### Saving Files

```javascript
var save = function(path, data, callback) {
    client.filesUpload({
        path: path,
        contents: data,
        mode: {
            '.tag': 'overwrite'
        }
    }).then(function(response) {
        callback();
    }).catch(function(error) {
        callback(error);
    });
};
```

When saving a file, the module:
1. Calls the Dropbox SDK's `filesUpload` method with the file path and content
2. Uses the 'overwrite' mode to replace existing files
3. Calls the callback function with the result

Sources: [js/utils/dropbox.js:256-269]()

## User Interface Integration

The Dropbox integration appears in two main areas of the application:

1. **Open Plugin** - Allows users to browse and open files from Dropbox
2. **Save Plugin** - Allows users to save Fountain or PDF files to Dropbox
3. **Preview Plugin** - Provides an option to save the generated PDF directly to Dropbox

```mermaid
graph TD
    subgraph "User Interface"
        OpenPlugin["Open Plugin"]
        SavePlugin["Save Plugin"]
        PreviewPlugin["Preview Plugin"]
        FileBrowser["File Browser Dialog"]
    end
    
    subgraph "Dropbox Integration"
        DropboxModule["dropbox.js Module"]
        Authentication["Authentication"]
        ListFiles["List Files"]
        LoadFile["Load File"]
        SaveFile["Save File"]
    end
    
    OpenPlugin -- "Open from Dropbox" --> Authentication
    OpenPlugin -- "Browse Files" --> ListFiles
    OpenPlugin -- "Select File" --> LoadFile
    
    SavePlugin -- "Save to Dropbox" --> Authentication
    SavePlugin -- "Browse Save Location" --> ListFiles
    SavePlugin -- "Save File" --> SaveFile
    
    PreviewPlugin -- "Save PDF to Dropbox" --> Authentication
    PreviewPlugin -- "Browse Save Location" --> ListFiles
    PreviewPlugin -- "Save PDF" --> SaveFile
    
    ListFiles --> FileBrowser
    FileBrowser -- "Selected File/Location" --> LoadFile
    FileBrowser -- "Selected File/Location" --> SaveFile
```

Sources: [test/acceptance/spec/open.js:66-89](), [test/acceptance/spec/save.js:37-116](), [test/acceptance/spec/preview.js:65-81]()

## Feature Availability

The Dropbox integration is conditionally available based on:

1. Whether the module has been initialized
2. Whether the application is running from a file:// URL (integration is disabled in this case)

The UI dynamically adjusts to show or hide Dropbox-related options based on availability.

Sources: [js/utils/dropbox.js:19-21](), [test/acceptance/spec/open.js:132-149](), [test/acceptance/spec/save.js:118-131](), [test/acceptance/spec/preview.js:108-119]()

## Implementation Details

### Configuration

The Dropbox integration uses:
- A client ID (`p5kky1t8t9c5pqy`)
- A redirect URI that differs between production and development environments

Sources: [js/utils/dropbox.js:3-11]()

### File Representation

Files and folders from Dropbox are represented with a consistent data structure:

```javascript
{
    isFolder: true/false,
    content: [], // For folders
    folder: "/parent/path",
    name: "filename.ext",
    path: "/full/path/to/file",
    entry: {} // Original Dropbox API entry
}
```

This structure is used throughout the application to represent Dropbox files and folders.

Sources: [js/utils/dropbox.js:79-88]()

### JSTree Conversion

For display in the file browser UI, the Dropbox files are converted to a format compatible with JSTree:

```javascript
module.convert_to_jstree = function(item) {
    var children = item.content.map(module.convert_to_jstree);
    var result = {
        text: item.name,
        id: item.path,
        data: item,
        type: item.isFolder ? 'default' : 'file',
        state: {
            opened: item.isRoot
        }
    };
    if (children.length) {
        result.children = children;
    }
    else if (is_lazy) {
        result.children = item.isFolder;
    }
    return result;
};
```

Sources: [js/utils/dropbox.js:236-254]()

## Error Handling

The Dropbox integration includes error handling for:

1. Authentication failures - Displaying appropriate messages if the user denies access
2. File operation failures - Notifying the user if a file cannot be opened or saved
3. Network issues - Gracefully handling connection problems

For example, when a file cannot be opened:

```javascript
.catch(function() {
    $.prompt('Cannot open the file');
    callback(undefined);
});
```

Sources: [js/utils/dropbox.js:217-220](), [test/acceptance/spec/save.js:98-114]()

## File Synchronization

The Dropbox module includes a sync mechanism that can periodically check for file updates:

```javascript
module.sync = function(path, timeout, sync_callback) {
    module.sync_timeout = setInterval(function() {
        module.load_file(path, function(content) {
            sync_callback(content);
        });
    }, timeout);
};

module.unsync = function() {
    clearInterval(module.sync_timeout);
};
```

This allows the application to keep its local content in sync with changes made to the Dropbox file.

Sources: [js/utils/dropbox.js:224-234]()

---

