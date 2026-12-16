<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · extra page Local Storage · fetched 2026-11-12 -->

# Local Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- js/core/view/base-component.js
- js/plugin/io/controller/open-controller.js
- js/plugin/io/view/open-view-presenter.js
- js/plugin/io/view/open-view.js
- js/plugin/io/view/open.hbs
- js/plugin/io/view/save-view-presenter.js
- js/plugin/io/view/save-view.js

</details>



## Purpose and Scope

This document describes the local storage system in the 'afterwriting-labs' application, which provides functionality for storing and retrieving screenplay data within the browser's local storage. This allows users to automatically save their work and restore it between sessions without requiring external services. For information about cloud storage options, see [Dropbox Integration](#3.3.2) and [Google Drive Integration](#3.3.3).

## Overview of Local Storage System

The local storage system is part of the larger I/O subsystem that provides file management capabilities for the application. It uses the browser's localStorage API to persist screenplay data, which ensures that users don't lose their work if they close the browser.

```mermaid
flowchart TB
    subgraph "User Actions"
        createNew["Create New Script"]
        openLastUsed["Open Last Used"]
        editScript["Edit Script"]
    end

    subgraph "Controllers"
        openController["OpenController"]
        saveController["SaveController"]
        editorController["EditorController"]
    end

    subgraph "Models"
        scriptModel["ScriptModel"]
        ioModel["IoModel"]
        lastUsedInfo["LastUsedInfo"]
    end

    subgraph "Browser Storage"
        localStorage["Browser localStorage API"]
    end

    createNew --> openController
    openLastUsed --> openController
    editScript --> editorController
    
    openController --> scriptModel
    saveController --> scriptModel
    editorController --> scriptModel
    
    openController -- "store/retrieve" --> localStorage
    openController -- "populates" --> lastUsedInfo
    lastUsedInfo -- "referenced by" --> ioModel

    scriptModel -- "script content changes" --> localStorage
```

Sources: [js/plugin/io/controller/open-controller.js:54-93](), [js/plugin/io/controller/open-controller.js:148-153]()

## Key Components and Responsibilities

The Local Storage system consists of several key components that work together to provide a seamless experience for the user.

### Storage Interface

The application interacts with the browser's localStorage API through a `storage` object injected into the OpenController. This object provides methods for storing and retrieving data.

```mermaid
classDiagram
    class "OpenController" {
        +storage: Storage
        +scriptModel: ScriptModel
        +ioModel: IoModel
        +init()
        +createNew()
        +openLastUsed()
        +openFile()
    }
    
    class "Storage" {
        +setItem(key, value)
        +getItem(key)
    }
    
    class "LastUsedInfo" {
        +script: String
        +date: String
        +title: String
    }
    
    class "IoModel" {
        +lastUsedInfo: LastUsedInfo
        +fileName: String
    }
    
    "OpenController" --> "Storage" : uses
    "OpenController" --> "IoModel" : updates
    "OpenController" --> "LastUsedInfo" : creates
    "IoModel" --> "LastUsedInfo" : contains
```

Sources: [js/plugin/io/controller/open-controller.js:26-28](), [js/plugin/io/controller/open-controller.js:64-83](), [js/plugin/io/controller/open-controller.js:85-93]()

### OpenController

The `OpenController` is responsible for loading content from various sources, including local storage. It handles:

1. Initializing the storage system
2. Saving the current script to local storage when it changes
3. Loading the last used script from local storage
4. Creating a `LastUsedInfo` object with metadata about the last used script

Key methods include:
- `init()`: Sets up event listeners and loads last used script information
- `openLastUsed()`: Loads the last used script from local storage
- `_setScript()`: Updates the script model and clears previous file information
- `_openLastUsedOnStartup()`: Automatically loads the last used script if the setting is enabled

Sources: [js/plugin/io/controller/open-controller.js:54-93](), [js/plugin/io/controller/open-controller.js:108-112](), [js/plugin/io/controller/open-controller.js:148-153](), [js/plugin/io/controller/open-controller.js:203-211]()

### SaveController

While not fully provided in the sources, the `SaveController` is referenced and handles saving content to various destinations. For local storage, the automatic saving happens in the `OpenController` when the script content changes.

### User Interface Components

The UI components related to local storage include:

1. **OpenView**: Provides UI elements for opening the last used script
   - Includes a "Last editor's content" link showing the title and date
   - Handles click events to trigger opening the last used script

2. **OpenViewPresenter**: Connects the OpenView to the underlying controllers
   - Binds the lastUsedInfo from IoModel to the view
   - Handles events from the view and delegates to the appropriate controller methods

Sources: [js/plugin/io/view/open-view.js:10-115](), [js/plugin/io/view/open-view-presenter.js:11-79](), [js/plugin/io/view/open.hbs:18-20]()

## Storage Operations

### Saving to Local Storage

The application automatically saves the current script to local storage whenever the script content changes. This is implemented through a property binding in the `OpenController`:

```mermaid
sequenceDiagram
    participant User
    participant EditorController
    participant ScriptModel
    participant OpenController
    participant LocalStorage

    User->>EditorController: Edit script
    EditorController->>ScriptModel: Update script content
    ScriptModel-->>OpenController: script property changed (binding)
    OpenController->>OpenController: Extract title from script
    OpenController->>LocalStorage: setItem('last-used-script', script)
    OpenController->>LocalStorage: setItem('last-used-date', current date)
    OpenController->>LocalStorage: setItem('last-used-title', extracted title)
```

The OpenController binds to the `script` property of the ScriptModel and stores the following information:
- `last-used-script`: The actual script content
- `last-used-date`: The date when the script was last modified
- `last-used-title`: The title extracted from the script content

Sources: [js/plugin/io/controller/open-controller.js:62-83]()

### Loading from Local Storage

Loading from local storage happens in two ways:

1. **Manual loading**: When the user clicks on the "Last editor's content" link
2. **Automatic loading**: When the application starts (if enabled in settings)

The loading process:

```mermaid
sequenceDiagram
    participant User
    participant OpenView
    participant OpenViewPresenter
    participant OpenController
    participant LocalStorage
    participant ScriptModel

    alt Manual Loading
        User->>OpenView: Click "Last editor's content"
        OpenView->>OpenViewPresenter: open-last-used event
        OpenViewPresenter->>OpenController: openLastUsed()
    else Automatic Loading
        OpenController->>OpenController: _openLastUsedOnStartup()
        Note over OpenController: Checks settings.load_last_opened
    end
    
    OpenController->>ScriptModel: script = localStorage.getItem('last-used-script')
    ScriptModel-->>User: Display loaded script
```

When the application initializes, it checks if there is a last used script in local storage and creates a `LastUsedInfo` object with the script content, date, and title. This information is then displayed in the UI.

Sources: [js/plugin/io/controller/open-controller.js:85-93](), [js/plugin/io/controller/open-controller.js:108-112](), [js/plugin/io/controller/open-controller.js:148-153]()

### Auto-loading Last Used Script

The application includes a setting to automatically load the last used script when starting up. This is implemented in the `_openLastUsedOnStartup` method of the `OpenController`:

```javascript
if (this.settings.load_last_opened) {
    this.openLastUsed();
    this.pub('plugin/io/startup/opened-last-used');
}
```

This method is called when the user settings are loaded, ensuring that the script is loaded only after all settings are applied.

Sources: [js/plugin/io/controller/open-controller.js:148-153]()

## Integration with Other Systems

The local storage system integrates with other parts of the application:

1. **Script Model**: The script content is stored in and retrieved from the ScriptModel
2. **Settings**: The auto-load behavior is controlled by user settings
3. **Editor Controller**: Used to clean up the editor when loading a new script
4. **Theme Controller**: Used to clear the selected section when loading a new script
5. **Other Storage Systems**: Local storage is one of several storage options, alongside Dropbox and Google Drive

When a user switches between different storage sources (e.g., from Dropbox to local storage), the `_clearLastOpened` method ensures that all file references are properly reset.

```mermaid
graph TD
    subgraph "Storage Options"
        localStorage["Local Storage"]
        dropbox["Dropbox"]
        googleDrive["Google Drive"]
    end

    subgraph "Controllers"
        openController["OpenController"]
        saveController["SaveController"]
    end

    subgraph "User Interface"
        openView["OpenView"]
        saveView["SaveView"]
    end

    subgraph "Core Models"
        scriptModel["ScriptModel"]
        settings["Settings"]
    end

    openView --> openController
    saveView --> saveController
    
    openController --> localStorage
    openController --> dropbox
    openController --> googleDrive
    saveController --> localStorage
    saveController --> dropbox
    saveController --> googleDrive
    
    openController --> scriptModel
    saveController --> scriptModel
    settings --> openController
```

Sources: [js/plugin/io/controller/open-controller.js:214-224](), [js/plugin/io/controller/open-controller.js:203-211]()

## Summary

The Local Storage system in afterwriting-labs provides a reliable way to automatically save and restore user content between browser sessions. It works by:

1. Automatically saving the script content to localStorage whenever it changes
2. Extracting and storing metadata like the title and last modified date
3. Providing a user interface to view and load the last used script
4. Supporting automatic loading of the last used script at startup (configurable)

This functionality ensures that users don't lose their work unexpectedly and can easily continue from where they left off, even if they didn't explicitly save their screenplay to a file.

---

