<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 2 Core Architecture · fetched 2026-11-12 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/main/main.js
- bibisco/app/components/menu/menu.js
- bibisco/app/components/start/start.js
- bibisco/app/components/welcome/welcome.html
- bibisco/app/components/welcome/welcome.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html
- bibisco/app/index.js
- bibisco/app/services/ContextService.js
- bibisco/app/services/FileSystemService.js
- bibisco/app/services/ProjectService.js

</details>



The Core Architecture of bibisco defines the fundamental structure and organization of the application, including the technology stack, application bootstrap process, data storage mechanisms, and communication between different parts of the system. This document provides an overview of how the application is architected at a technical level.

For information about the UI components, see [User Interface Components](#3). For details about novel management functionality, see [Novel Management Features](#4). For more about inter-process communication, see [Inter-Process Communication](#2.3).

## Overview

Bibisco is built on a hybrid architecture that combines Electron for desktop capabilities with Angular for the user interface framework. This structure allows the application to operate as a desktop application with a modern web-based UI.

```mermaid
graph TD
    A["Electron Application"] --> B["Main Process (index.js)"]
    A --> C["Renderer Process (Angular)"]
    
    B -- "IPC Communication" --> C
    C -- "User Interface" --> D["Components"]
    C -- "Business Logic" --> E["Services"]
    C -- "Data Access" --> F["LokiJS Database"]
    F -- "Persistence" --> G["File System"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
```

Sources: [app/index.js:15-44](), [app/app.module.js:16-32](), [app/index.html:1-30]()

## Application Bootstrap

When bibisco starts, the following bootstrap sequence occurs:

```mermaid
sequenceDiagram
    participant Main as "Electron Main Process"
    participant Renderer as "Renderer Process"
    participant Angular as "Angular Application"
    participant Services as "Services"
    
    Main->>Main: Initialize logger
    Main->>Main: Set up temp and dictionary directories
    Main->>Main: Register IPC handlers
    Main->>Main: Create main window
    Main->>Renderer: Load index.html
    Renderer->>Angular: Bootstrap Angular app (bibiscoApp)
    Angular->>Angular: Load module dependencies
    Angular->>Angular: Register routes
    Angular->>Services: Initialize core services
    Angular->>Angular: Route to /main
    Note over Angular,Services: MainController checks configuration
    Angular->>Angular: Route to appropriate start page (welcome or start)
```

The bootstrap process begins in the Electron main process (`index.js`), which initializes the environment, creates the main window, and loads the Angular application. The Angular application then initializes its modules, services, and routes before directing the user to the appropriate starting screen.

The key stages of the bootstrap process are:

1. **Electron Initialization**: Sets up the main process, file system access, and window management
2. **Angular Bootstrapping**: Loads the Angular application and its dependencies
3. **Application Configuration Check**: Determines if the application needs setup or can proceed to the start screen

Sources: [app/index.js:240-267](), [app/index.html:1-15](), [app/components/main/main.js:23-94]()

## Module Structure

Bibisco's Angular application is organized into modules defined in `app.module.js`:

```javascript
angular.module('bibiscoApp', ['ngRoute',
  'cfp.hotkeys',
  'chart.js',
  'Chronicle',
  'focus-if',
  'mwl.confirm',
  'ngSanitize',
  'ngMessages',
  'pascalprecht.translate',
  'tmh.dynamicLocale',
  'ui.bootstrap',
  'ui.bootstrap.datetimepicker',
  'ui.select'
])
```

The application uses several key Angular modules:
- `ngRoute`: For routing between different views
- `pascalprecht.translate`: For internationalization
- `ui.bootstrap`: For UI components and styling
- Various other modules for specific functionality

Sources: [app/app.module.js:17-29]()

## Data Model and Storage

Bibisco uses LokiJS, an in-memory document-oriented database with persistence to disk. The application maintains two main database types:

1. **Global Database** (BibiscoDb): Tracks application-wide data
2. **Project Database** (ProjectDb): Contains data specific to each novel project

```mermaid
graph TD
    A["BibiscoDb"] --> B["Projects Collection"]
    A --> C["Properties Collection"]
    
    D["ProjectDb"] --> E["Project Collection (Metadata)"]
    D --> F["Chapters Collection"]
    D --> G["Scenes Collection"]
    D --> H["Characters Collections"]
    D --> I["Locations Collection"]
    D --> J["Architecture Collection"]
    D --> K["Notes Collection"]
    D --> L["Other Domain Collections"]
    
    H --> H1["MainCharacters Collection"]
    H --> H2["SecondaryCharacters Collection"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
    style J fill:#f5f5f5
    style K fill:#f5f5f5
    style L fill:#f5f5f5
    style H1 fill:#f5f5f5
    style H2 fill:#f5f5f5
```

The database structure reflects the domain model of a novel, with collections for various elements like chapters, characters, locations, and notes. Each collection contains documents with properties specific to that entity type.

Project creation and management is handled by `ProjectService`, which creates the necessary collections and manages the lifecycle of project databases:

```javascript
projectdb.addCollection('project').insert({
  id: projectId,
  name: name,
  language: language,
  author: author,
  bibiscoVersion: BibiscoPropertiesService.getProperty('version').split('-')[0],
  lastScenetimeTag: '',
  wordCountMode: 'hyphenated-contracted-possessive-1-word',
});
```

The service also handles database version upgrades when newer versions of bibisco are used with existing project databases.

Sources: [app/services/ProjectService.js:276-324](), [app/services/ProjectService.js:84-268]()

## Inter-Process Communication

As an Electron application, bibisco uses IPC (Inter-Process Communication) to facilitate communication between the main process and renderer process:

```mermaid
graph TD
    A["Angular Services"] -- "IPC Send" --> B["Main Process IPC Handlers"]
    B -- "Execute Native Operations" --> C["File System"]
    B -- "Execute Native Operations" --> D["Dialog Windows"]
    B -- "Execute Native Operations" --> E["Spell Checking"]
    B -- "Execute Native Operations" --> F["Zip/Unzip"]
    
    B -- "IPC Return Events" --> G["Angular Event Listeners"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
```

Key IPC operations include:

1. **File System Operations**: 
   - Reading and writing files
   - Creating and managing directories
   - Zipping and unzipping for project backup/import

2. **Dialog Operations**:
   - File selection dialogs
   - Directory selection dialogs
   - Message dialogs

3. **System Information**:
   - Getting OS information
   - Determining application paths
   - Accessing user data directories

4. **Rich Text Editor Support**:
   - Spell checking
   - Dictionary management
   - Context menus

The main process IPC handlers are defined in `index.js`, while Angular services use the `ipc` module to send requests:

```javascript
ipc.on('selectdirectory', function (event, arg) {
  let options = {
    properties: ['openDirectory', 'createDirectory']
  };
  if (arg.defaultPath) {
    options.defaultPath = arg.defaultPath;
  }
  dialog.showOpenDialog(options).then(function (result) {
    if (!result.canceled) {
      let params = [];
      params.push({directory: result.filePaths[0]});
      mainWindow.webContents.send('master-process-callback', 
        { 
          callbackId: arg.callbackId,
          params: params
        });
    }
  }).catch(err => {
    logger.error(err);
  });
  mainWindow.webContents.send('SYSTEM_DIALOG_OPEN');
});
```

Services like `FileSystemService` wrap these IPC calls to provide a clean API for the rest of the application.

Sources: [app/index.js:68-77](), [app/index.js:180-237](), [app/services/FileSystemService.js:114-138]()

## Core Services

The application's functionality is implemented through a set of core Angular services:

```mermaid
graph TD
    A["Angular Components"] --> B["Core Services"]
    
    B --> C1["ProjectService"]
    B --> C2["FileSystemService"]
    B --> C3["BibiscoDbConnectionService"]
    B --> C4["ProjectDbConnectionService"]
    B --> C5["ContextService"]
    B --> C6["LocaleService"]
    B --> C7["RichTextEditorService"]
    B --> C8["Other Domain Services"]
    
    C1 --> D1["Project Management"]
    C2 --> D2["File System Access"]
    C3 --> D3["Global Database Access"]
    C4 --> D4["Project Database Access"]
    C5 --> D5["Application Context"]
    C6 --> D6["Internationalization"]
    C7 --> D7["Editor Functionality"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C1 fill:#f5f5f5
    style C2 fill:#f5f5f5
    style C3 fill:#f5f5f5
    style C4 fill:#f5f5f5
    style C5 fill:#f5f5f5
    style C6 fill:#f5f5f5
    style C7 fill:#f5f5f5
    style C8 fill:#f5f5f5
    style D1 fill:#f5f5f5
    style D2 fill:#f5f5f5
    style D3 fill:#f5f5f5
    style D4 fill:#f5f5f5
    style D5 fill:#f5f5f5
    style D6 fill:#f5f5f5
    style D7 fill:#f5f5f5
```

Key services include:

1. **ProjectService**: Manages project lifecycle including creation, opening, closing, backup, and versioning
2. **FileSystemService**: Provides a clean API for file system operations, wrapping IPC calls when necessary
3. **BibiscoDbConnectionService**: Manages access to the global database
4. **ProjectDbConnectionService**: Manages access to the current project's database
5. **ContextService**: Provides application context information such as paths and OS details
6. **LocaleService**: Handles internationalization and localization
7. **RichTextEditorService**: Provides rich text editing functionality

These services form the backbone of the application, providing the core functionality that components use to implement the user interface.

Sources: [app/services/ProjectService.js:16-38](), [app/services/FileSystemService.js:16-25](), [app/services/ContextService.js:16-59](), [app/components/common/uielements/richtexteditor/richtexteditor.js:37-47]()

## Component Architecture

Bibisco's user interface is constructed from Angular components arranged in a hierarchical structure:

```mermaid
graph TD
    A["Route Components"] --> B["Page-Level Components"]
    B --> C["UI Elements"]
    C --> D["Common Components"]
    
    A --> A1["ProjectHome"]
    A --> A2["Chapters"]
    A --> A3["Characters"]
    A --> A4["Settings"]
    
    B --> B1["Chapter Detail"]
    B --> B2["Character Detail"]
    B --> B3["Scene Detail"]
    
    C --> C1["RichTextEditor"]
    C --> C2["Card"]
    C --> C3["Breadcrumb"]
    
    D --> D1["FormButtons"]
    D --> D2["PageHeader"]
    D --> D3["DialogBox"]
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style A1 fill:#f5f5f5
    style A2 fill:#f5f5f5
    style A3 fill:#f5f5f5
    style A4 fill:#f5f5f5
    style B1 fill:#f5f5f5
    style B2 fill:#f5f5f5
    style B3 fill:#f5f5f5
    style C1 fill:#f5f5f5
    style C2 fill:#f5f5f5
    style C3 fill:#f5f5f5
    style D1 fill:#f5f5f5
    style D2 fill:#f5f5f5
    style D3 fill:#f5f5f5
```

Components are organized into:

1. **Route Components**: Components mapped directly to routes, providing the entry point for each major section
2. **Page-Level Components**: Components that represent complete pages or major sections of functionality
3. **UI Elements**: Reusable components for specific UI patterns
4. **Common Components**: Simple, highly reusable components for frequent UI patterns

The Rich Text Editor component (`richtexteditor.js`) is a particularly complex and important component, providing a full-featured editing experience with support for formatting, images, comments, and more.

Sources: [app/index.html:28-294](), [app/components/common/uielements/richtexteditor/richtexteditor.js:16-34](), [app/components/common/uielements/richtexteditor/richtexteditor.html:1-50]()

## Application Configuration and Initialization

When bibisco is first run or when configuration is missing, the application goes through an initialization process to set up required directories and configuration:

```mermaid
flowchart TD
    A["Start Application"] --> B{"Is Current Version Initialized?"}
    B -- "No" --> C["Show Welcome Page"]
    C --> D["Accept License"]
    D --> E["Select Language"]
    E --> F["Select Projects Directory"]
    F --> G["Select Backup Directory"]
    G --> H["Initialize Application"]
    H --> I["Navigate to Start Page"]
    
    B -- "Yes" --> J{"Do Directories Exist?"}
    J -- "No" --> K["Show Welcome Page for Repair"]
    K --> L["Repair Missing Directories"]
    L --> I
    
    J -- "Yes" --> I
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
    style F fill:#f5f5f5
    style G fill:#f5f5f5
    style H fill:#f5f5f5
    style I fill:#f5f5f5
    style J fill:#f5f5f5
    style K fill:#f5f5f5
    style L fill:#f5f5f5
```

The initialization process:
1. Checks if the current version is initialized
2. If not, guides the user through the setup process
3. Verifies that required directories exist
4. If not, allows the user to repair the configuration
5. Saves the configuration and initializes the application

This logic is primarily implemented in the `MainController` and `WelcomeController`.

Sources: [app/components/main/main.js:23-94](), [app/components/welcome/welcome.js:23-136](), [app/components/welcome/welcome.html:1-85]()

## Menu System

The application's menu system is managed by the `MenuService` and displayed through the `menu` component:

```mermaid
graph TD
    A["MenuService"] -- "Creates" --> B["Menu Data Structure"]
    C["Menu Component"] -- "Requests" --> A
    C -- "Renders" --> B
    D["Angular Events"] -- "Trigger" --> E["Menu Updates"]
    E -- "Update" --> B
    
    style A fill:#f5f5f5
    style B fill:#f5f5f5
    style C fill:#f5f5f5
    style D fill:#f5f5f5
    style E fill:#f5f5f5
```

The menu system responds to events in the application, updating dynamically as the user navigates between different parts of the application or modifies the project structure.

Sources: [app/components/menu/menu.js:22-79]()

## Summary

Bibisco's core architecture provides a solid foundation for a complex novel-writing application. By combining Electron's desktop capabilities with Angular's component-based architecture and LokiJS's flexible data storage, bibisco achieves a balance of power and usability.

The architecture is organized around:
- A clear separation between main and renderer processes
- Well-defined services that provide core functionality
- A component-based UI approach
- A document-oriented data model that maps well to the domain
- Inter-process communication for accessing native capabilities

This architecture allows bibisco to deliver a rich, responsive experience for novel writers while maintaining extensibility and maintainability.

---

