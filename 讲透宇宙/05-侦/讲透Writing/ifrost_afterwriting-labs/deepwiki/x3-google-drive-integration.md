<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Google Drive Integration · fetched 2026-11-12 -->

# Google Drive Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/utils/googledrive.js

</details>



This document describes the Google Drive integration functionality in afterwriting-labs, which enables users to save, open, and synchronize screenplay files with Google Drive. For information about other file storage systems, see [File Storage](#3.3) or specific implementations like [Local Storage](#3.3.1) and [Dropbox Integration](#3.3.2).

## Overview

The Google Drive integration module provides a client-side JavaScript API for interacting with Google Drive, allowing users to:

- Authenticate with Google Drive
- List files and folders
- Load files from Google Drive
- Upload files to Google Drive
- Synchronize with files stored on Google Drive

Sources: [js/utils/googledrive.js:1-365]()

## Architecture

The Google Drive module follows a similar architecture to other storage systems in afterwriting-labs. It provides a standardized interface for the application to interact with Google Drive, abstracting away the complexities of the Google Drive API.

```mermaid
graph TD
    subgraph "User Interface"
        OpenView["Open View"]
        SaveView["Save View"]
    end

    subgraph "Controllers"
        OpenController["OpenController"]
        SaveController["SaveController"]
    end

    subgraph "Google Drive Module"
        Auth["auth()"]
        LoadFile["load_file()"]
        Upload["upload()"]
        List["list()"]
        Sync["sync()"]
    end

    subgraph "Google Services"
        GAPI["Google API Client"]
        GDrive["Google Drive API"]
    end

    OpenView --> OpenController
    SaveView --> SaveController
    
    OpenController --> LoadFile
    OpenController --> List
    SaveController --> Upload
    
    Auth --> GAPI
    LoadFile --> Auth
    Upload --> Auth
    List --> Auth
    Sync --> LoadFile
    
    GAPI --> GDrive
```

Sources: [js/utils/googledrive.js:9-365]()

## Authentication Flow

The Google Drive module uses OAuth 2.0 for authentication. The module handles the authentication flow and stores the access token for subsequent API calls.

```mermaid
sequenceDiagram
    participant App as "afterwriting-labs"
    participant Module as "googledrive.js"
    participant GAPI as "gapi.auth"
    participant GDrive as "Google Drive API"
    
    App->>Module: call method (load_file, upload, list)
    Module->>Module: auth_method wrapper
    Module->>Module: auth(callback)
    Module->>GAPI: authorize(true, handle_auth)
    
    alt Immediate auth successful
        GAPI->>Module: result with access_token
        Module->>Module: store access_token
        Module->>Module: execute original callback
    else Immediate auth failed
        GAPI->>Module: error result
        Module->>GAPI: authorize(false, handle_auth_fallback)
        
        alt Interactive auth successful
            GAPI->>Module: result with access_token
            Module->>Module: store access_token
            Module->>Module: execute original callback
        else Interactive auth failed
            GAPI->>Module: error result
            Module->>App: Display "Google Drive authorization failed"
        end
    end
    
    App->>GDrive: API calls with access_token
```

Sources: [js/utils/googledrive.js:26-78]()

## Key Components and Functions

### Initialization

The module initializes by loading the Google API client library and the auth module when the application starts.

```javascript
module.init = function() {
    if (window.location.protocol !== 'file:') {
        var tag = document.createElement('script'),
            script_tag = document.getElementsByTagName('script')[0];
        tag.async = 1;
        tag.src = 'https://apis.google.com/js/client.js';
        tag.onload = function() {
            gapi.load('auth');
        };
        script_tag.parentNode.insertBefore(tag, script_tag);
    }
};
```

Sources: [js/utils/googledrive.js:9-20]()

### Authentication Handler

The `auth_method` decorator function ensures that all API methods are authenticated before execution:

```javascript
var auth_method = function(method) {
    return function() {
        var method_args = arguments;
        module.auth(function() {
            method.apply(null, method_args);
        });
    };
};
```

Sources: [js/utils/googledrive.js:38-45]()

### File Operations

#### Loading Files

The module provides a `load_file` function to download content from Google Drive by file ID:

```mermaid
flowchart TD
    A["load_file(id, content_callback)"] --> B{"Authenticate"}
    B --> C["gapi.client.request\n(/drive/v2/files/id)"]
    C --> D{"Request successful?"}
    
    D -->|Yes| E["Get download URL"]
    D -->|No| F["Display error"]
    
    E --> G["download(url, callback)"]
    F --> H["Callback(undefined)"]
    
    G --> I["Process content"]
    I --> J["content_callback(content, link, id)"]
```

Sources: [js/utils/googledrive.js:101-122](), [js/utils/googledrive.js:127-136]()

#### Uploading Files

The `upload` function handles both creating new files and updating existing ones:

```mermaid
flowchart TD
    A["upload(options)"] --> B{"Authenticate"}
    B --> C["Read file as binary"]
    C --> D["Prepare multipart request"]
    
    D --> E{"Is update?"}
    E -->|Yes| F["PUT /upload/drive/v2/files/fileid"]
    E -->|No| G["POST /upload/drive/v2/files/"]
    
    F --> H{"Success?"}
    G --> H
    
    H -->|Yes| I["callback(response.result)"]
    H -->|No| J["Display error message"]
```

Sources: [js/utils/googledrive.js:141-209]()

#### Listing Files and Folders

The `list` function retrieves files and folders from Google Drive and organizes them into a tree structure:

```mermaid
flowchart TD
    A["list(callback, options)"] --> B{"Authenticate"}
    B --> C{"options.lazy?"}
    
    C -->|Yes| D["Return lazy loading function"]
    C -->|No| E["options.before?"]
    
    E -->|Yes| F["Execute options.before()"]
    E -->|No| G["Start listing files"]
    F --> G
    
    G --> H["conflate API calls\nto list all pages"]
    H --> I["Process items"]
    I --> J["Build file tree"]
    J --> K["options.after?"]
    
    K -->|Yes| L["Execute options.after()"]
    K -->|No| M["callback(root)"]
    L --> M
```

Sources: [js/utils/googledrive.js:214-319]()

#### File Synchronization

The module provides `sync` and `unsync` functions to periodically poll for file changes:

```javascript
module.sync = function(fileid, timeout, sync_callback) {
    module.sync_timeout = setInterval(function() {
        module.load_file(fileid, function(content) {
            sync_callback(content);
        });
    }, timeout);
};

module.unsync = function() {
    clearInterval(module.sync_timeout);
};
```

Sources: [js/utils/googledrive.js:83-96]()

## Integration with UI Components

The Google Drive module is used by the Open and Save controllers to provide Google Drive functionality in the user interface:

```mermaid
graph TD
    subgraph "User Interface"
        OpenDialog["Open Dialog"]
        SaveDialog["Save Dialog"]
    end
    
    subgraph "Controllers"
        OpenCtrl["Open Controller"]
        SaveCtrl["Save Controller"]
    end
    
    subgraph "Google Drive Module"
        GDrive["googledrive.js"]
        Auth["auth()"]
        LoadFile["load_file()"]
        Upload["upload()"]
        List["list()"]
        ConvertToJSTree["convert_to_jstree()"]
    end
    
    OpenDialog --> OpenCtrl
    SaveDialog --> SaveCtrl
    
    OpenCtrl --> List
    OpenCtrl --> LoadFile
    SaveCtrl --> Upload
    
    List --> Auth
    LoadFile --> Auth
    Upload --> Auth
    
    List --> ConvertToJSTree
```

Sources: [js/utils/googledrive.js:214-361]()

## JSTree Integration

The Google Drive module includes functionality to convert Google Drive files and folders into a format compatible with the JSTree library, which is used for displaying folder trees in the UI:

```javascript
module.convert_to_jstree = function(item) {
    var children = item.children.map(module.convert_to_jstree);
    var result = {
        text: item.title + (item.disabled ? ' (no permissions)' : ''),
        id: item.id,
        data: item,
        type: item.isFolder ? 'default' : (item.shared ? 'shared-file' : 'file'),
        state: {
            opened: item.isRoot,
            disabled: item.disabled
        }
    };
    if (children.length) {
        result.children = children;
    }
    else {
        result.children = item.isFolder;
    }
    return result;
};
```

Sources: [js/utils/googledrive.js:342-361]()

## Limitations and Considerations

- The Google Drive integration is only available when running the application in a browser (not in the file:// protocol)
- It requires internet connectivity
- Authentication may require user interaction
- The module handles Google Docs (.gdoc) files specially, performing additional content formatting

Sources: [js/utils/googledrive.js:22-24](), [js/utils/googledrive.js:111-113]()

## File Types and Special Handling

The module provides special handling for different file types:

| File Type | MIME Type | Special Handling |
|-----------|-----------|------------------|
| Regular files | application/octet-stream | Standard download |
| Google Docs | application/vnd.google-apps.document | Content formatting to fix line breaks |
| Folders | application/vnd.google-apps.folder | Special treatment in file listings |

Sources: [js/utils/googledrive.js:107-113](), [js/utils/googledrive.js:285-286]()

---

