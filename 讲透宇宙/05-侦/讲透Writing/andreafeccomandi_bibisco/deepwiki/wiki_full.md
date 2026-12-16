# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/analysis/analysis.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/main/main.js
- bibisco/app/components/menu/menu.html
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



Bibisco is a novel writing software designed to help authors create, organize, and analyze their literary works. This open-source application provides comprehensive writing tools, character development features, plot management, and analytical capabilities to support the creative writing process from initial concept to final manuscript.

This wiki documents the technical architecture and implementation of bibisco, serving as a reference for developers working on the codebase. For information about novel writing features, see [Novel Management Features](#4). For advanced features like export and analysis, see [Advanced Features](#5).

## Application Architecture

Bibisco is built as an Electron desktop application with an Angular frontend. This architecture allows it to function as a cross-platform application while maintaining a rich user interface.

```mermaid
flowchart TD
    A["Electron Application"] --> B["Main Process"]
    A --> C["Renderer Process"]
    
    B --> D["File System Access"]
    B --> E["Dictionary Management"]
    B --> F["Window Management"]
    B --> G["ZIP/Unzip Operations"]
    
    C --> H["Angular Application"]
    
    H --> I["Components"]
    H --> J["Services"]
    H --> K["Routes"]
    
    I --> I1["UI Elements"]
    I --> I2["Rich Text Editor"]
    I --> I3["Novel Elements"]
    
    J --> J1["ProjectService"]
    J --> J2["FileSystemService"]
    J --> J3["BibiscoDbConnectionService"]
    J --> J4["LocaleService"]
    
    B <--> C["IPC Communication"]
```

Sources: [bibisco/app/index.js:14-554](), [bibisco/app/app.module.js:1-40](), [bibisco/app/index.html:1-314]()

### Electron Integration

The application uses Electron to create a desktop application that can access the filesystem and provide native features while using web technologies for the user interface.

- **Main Process**: Handles system-level operations like file access, window management, and dictionary features
- **Renderer Process**: Contains the Angular application and user interface
- **IPC Communication**: Facilitates communication between the main and renderer processes

The Main Process is initialized in `index.js`, which sets up the application window, handles system dialogs, manages dictionaries, and configures context menus.

Sources: [bibisco/app/index.js:240-500](), [bibisco/app/index.js:68-137]()

### Angular Framework

The front-end is built with Angular and organized into components, services, and routes. The application uses Angular's modular architecture to maintain separation of concerns.

- **Components**: Represent UI elements and their behavior
- **Services**: Provide data access and business logic
- **Routes**: Handle navigation between different views

The main Angular module is defined in `app.module.js`, which includes dependencies, routes, and controller initialization:

```mermaid
flowchart LR
    A["bibiscoApp Module"] --> B["Angular Components"]
    A --> C["Angular Services"] 
    A --> D["Route Configuration"]
    
    B --> B1["UI Components"]
    B --> B2["Feature Components"]
    
    C --> C1["Data Services"]
    C --> C2["Utility Services"]
    
    D --> D1["Project Routes"]
    D --> D2["Character Routes"]
    D --> D3["Chapter Routes"]
    D --> D4["Analysis Routes"]
```

Sources: [bibisco/app/app.module.js:16-29](), [bibisco/app/app.module.js:199-673](), [bibisco/app/index.html:28-294]()

## Data Storage

Bibisco uses LokiJS, an in-memory document-oriented database, for data storage and management.

```mermaid
flowchart TD
    A["ProjectService"] --> B["ProjectDbConnectionService"]
    A --> C["BibiscoDbConnectionService"]
    
    B --> D["Project Database"]
    C --> E["Bibisco Database"]
    
    D --> D1["chapters"]
    D --> D2["scenes"]
    D --> D3["maincharacters"]
    D --> D4["secondarycharacters"]
    D --> D5["locations"]
    D --> D6["architecture"]
    D --> D7["strands"]
    D --> D8["notes"]
    D --> D9["groups"]
    D --> D10["wordswrittenperday"]
    
    E --> E1["projects"]
    E --> E2["properties"]
```

Sources: [bibisco/app/services/ProjectService.js:274-322](), [bibisco/app/services/ProjectService.js:38-50]()

The application maintains two primary databases:
- **Bibisco Database**: Stores application-level data including the list of projects and application properties
- **Project Database**: Created for each project, containing all novel elements (chapters, characters, locations, etc.)

When a user creates a new project, the `ProjectService` initializes a new project database with collections for each novel element:

Sources: [bibisco/app/services/ProjectService.js:276-323]()

## Application Lifecycle

The application follows a specific lifecycle from initialization to project management.

```mermaid
stateDiagram-v2
    [*] --> Welcome: First Launch
    [*] --> Start: Returning User
    
    Welcome --> LicenseAcceptance
    LicenseAcceptance --> DirectorySetup
    DirectorySetup --> DictionaryInstallation
    DictionaryInstallation --> Start
    
    Start --> CreateProject
    Start --> OpenProject
    Start --> ImportProject
    Start --> Settings
    
    CreateProject --> ProjectHome
    OpenProject --> ProjectHome
    ImportProject --> ProjectHome
    
    ProjectHome --> Chapters
    ProjectHome --> Characters
    ProjectHome --> Analysis
    ProjectHome --> Export
    
    ProjectHome --> [*]: Exit Project
```

Sources: [bibisco/app/components/welcome/welcome.js:23-230](), [bibisco/app/components/main/main.js:23-94](), [bibisco/app/components/start/start.js:15-64]()

The application's lifecycle begins with:

1. **Initialization**: The application checks if it's a first-time launch
   - For new users, shows the welcome screen for setup
   - For returning users, proceeds to the start screen

2. **Welcome Process**: (First-time users)
   - License acceptance
   - Directory setup for projects and backups
   - Dictionary installation

3. **Start Screen**: Entry point for project management
   - Create new project
   - Open existing project
   - Import project
   - Access settings

4. **Project Management**: Once in a project
   - Navigate between chapters, characters, locations, etc.
   - Use writing and analysis tools
   - Export project in various formats

Sources: [bibisco/app/components/welcome/welcome.js:136-173](), [bibisco/app/components/main/main.js:85-91](), [bibisco/app/components/start/start.js:35-63]()

## Novel Data Model

The data model represents the structure of a novel with its components and relationships.

```mermaid
erDiagram
    PROJECT ||--o{ CHAPTER : contains
    PROJECT ||--o{ CHARACTER : has
    PROJECT ||--o{ LOCATION : includes
    PROJECT ||--o{ STRAND : includes
    PROJECT ||--o{ NOTE : has
    PROJECT ||--o{ GROUP : has
    
    CHAPTER ||--o{ SCENE : contains
    CHAPTER {
        string id
        string title
        string type "regular, prologue, epilogue"
        number position
    }
    
    CHARACTER {
        string id
        string name
        string type "main, secondary"
        object personaldata
        object physionomy
        object psychology
        object sociology
    }
    
    SCENE {
        string id
        string title
        string content
        string pov "point of view character"
        array tags
        number words
        number characters
    }
    
    LOCATION {
        string id
        string name
        string description
        array images
    }
    
    STRAND {
        string id
        string name
        string color
    }
    
    GROUP {
        string id
        string name
        string color
        array members
    }
    
    NOTE {
        string id
        string title
        string content
    }
```

Sources: [bibisco/app/services/ProjectService.js:276-323](), [bibisco/app/index.html:28-242]()

The novel structure revolves around several key entities:

- **Project**: The container for the entire novel
- **Chapters**: Major divisions of the story (prologue, regular chapters, epilogue)
- **Scenes**: Individual story segments within chapters
- **Characters**: Divided into main and secondary, with detailed attributes
- **Locations**: Places where scenes occur
- **Strands**: Story threads or themes
- **Groups**: Collections of characters, locations, or objects
- **Notes**: Free-form content for story ideas and research

Each entity has specific properties and relationships with other entities, enabling complex novel structures to be represented in the data model.

Sources: [bibisco/app/services/ProjectService.js:274-322](), [bibisco/app/app.module.js:202-673]()

## Core Features

### Rich Text Editor

At the heart of bibisco is the rich text editor, providing a comprehensive writing environment.

```mermaid
flowchart TD
    A["RichTextEditor Component"] --> B["Text Formatting"]
    A --> C["Find/Replace"]
    A --> D["Comments/Notes"]
    A --> E["Image Insertion"]
    A --> F["Special Characters"]
    A --> G["Word Counting"]
    
    B --> B1["Bold/Italic/Underline"]
    B --> B2["Lists"]
    B --> B3["Alignment"]
    B --> B4["Highlighting"]
    
    C --> C1["Case Sensitive Search"]
    C --> C2["Whole Word Search"]
    
    D --> D1["Comment Creation"]
    D --> D2["Note Creation"]
    
    G --> G1["Words Written Today"]
    G --> G2["Total Words"]
```

Sources: [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js:37-785](), [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html:1-258]()

The Rich Text Editor is implemented as an Angular component with extensive features:

- **Text Formatting**: Standard formatting options (bold, italic, underline, strikethrough)
- **Paragraph Formatting**: Alignment (left, center, right, justify), lists, indentation
- **Advanced Features**: Comments, notes, links, images
- **Search and Replace**: Find text with options for case sensitivity and whole words
- **Special Characters**: Insert literary characters like guillemets, em-dashes, etc.
- **Word Counting**: Track words written and characters used

The editor uses the browser's contenteditable feature enhanced with custom functionality for writing-specific needs. It includes keyboard shortcuts for common operations and supports pasting with or without formatting.

Sources: [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js:37-446](), [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html:1-258]()

### Menu System and Navigation

The menu system provides access to all parts of the novel and application features.

```mermaid
flowchart TD
    A["Menu Component"] --> B["TreeView"]
    A --> C["Navigation"]
    
    B --> B1["Project Home"]
    B --> B2["Chapters"]
    B --> B3["Characters"]
    B --> B4["Locations"]
    B --> B5["Analysis"]
    B --> B6["Export"]
    
    C --> C1["Route Navigation"]
    C --> C2["Dynamic Menu Updates"]
```

Sources: [bibisco/app/components/menu/menu.js:15-317](), [bibisco/app/components/menu/menu.html:1-20]()

The menu system provides:
- Hierarchical access to all novel elements
- Dynamic updates when elements are added, updated, or deleted
- Integration with the Angular routing system
- Support for community edition versus supporter edition features

The navigation is driven by Angular's routing system, which maps URLs to components and manages navigation between different views of the application.

Sources: [bibisco/app/components/menu/menu.js:199-255](), [bibisco/app/app.module.js:199-673]()

## Project Management

The `ProjectService` is central to managing project creation, loading, and operations.

```mermaid
flowchart LR
    A["ProjectService"] --> B["Project Creation"]
    A --> C["Project Loading"]
    A --> D["Project Backup"]
    A --> E["Project Update"]
    A --> F["Project Export"]
    
    B --> B1["Initialize Database"]
    B --> B2["Create Collections"]
    
    C --> C1["Load Project Data"]
    C --> C2["Check Version"]
    
    D --> D1["Auto Backup"]
    D --> D2["Manual Backup"]
    
    E --> E1["Update Data Model"]
    E --> E2["Migrate Projects"]
    
    F --> F1["Export Formats"]
```

Sources: [bibisco/app/services/ProjectService.js:38-547]()

Key project management functions include:

- **Project Creation**: Initialize a new project with all required collections
- **Project Loading**: Load an existing project and check for version compatibility
- **Project Backup**: Automatic and manual backup capabilities
- **Project Updates**: Manage project version upgrades and data migrations
- **Project Export**: Export to various formats (PDF, DOCX, etc.)

The service also maintains project metadata, manages synchronization between the filesystem and database, and handles version compatibility across bibisco updates.

Sources: [bibisco/app/services/ProjectService.js:276-323](), [bibisco/app/services/ProjectService.js:84-268]()

## File System Integration

Bibisco uses Electron's capabilities to interact with the file system through the `FileSystemService`.

```mermaid
flowchart TD
    A["FileSystemService"] --> B["Directory Operations"]
    A --> C["File Operations"]
    A --> D["ZIP Operations"]
    
    B --> B1["Create Directory"]
    B --> B2["Delete Directory"]
    B --> B3["Copy Directory"]
    
    C --> C1["Read File"]
    C --> C2["Write File"]
    C --> C3["Delete File"]
    
    D --> D1["Zip Folder"]
    D --> D2["Unzip File"]
```

Sources: [bibisco/app/services/FileSystemService.js:16-140]()

The `FileSystemService` provides methods for:

- **Directory Management**: Create, delete, and copy directories
- **File Operations**: Read, write, and delete files
- **Path Handling**: Manipulate file paths in a cross-platform way
- **Compression**: Zip and unzip files and folders

Operations that require main process privileges (like zip/unzip) communicate via IPC with the Electron main process.

Sources: [bibisco/app/services/FileSystemService.js:114-138](), [bibisco/app/index.js:66-77]()

## Internationalization

Bibisco supports multiple languages through its internationalization system.

```mermaid
flowchart TD
    A["LocaleService"] --> B["Angular Translate"]
    A --> C["Language Selection"]
    
    B --> B1["Translation Resources"]
    B --> B2["Dynamic Translation"]
    
    C --> C1["User Preference"]
    C --> C2["Dictionary Selection"]
    
    B1 --> D1["English"]
    B1 --> D2["French"]
    B1 --> D3["Spanish"]
    B1 --> D4["German"]
    B1 --> D5["Italian"]
    B1 --> D6["Other Languages"]
```

Sources: [bibisco/app/app.module.js:25-26](), [bibisco/app/components/welcome/welcome.js:154-170]()

The internationalization system includes:

- **Language Selection**: Users can choose their preferred language
- **Translation Resources**: JSON files containing localized strings for each supported language
- **Dynamic Translation**: Angular-translate integration for runtime translation
- **Dictionary Integration**: Spelling dictionaries for each supported language

The application handles both UI translation and spell checking in the selected language, making it accessible to writers working in different languages.

Sources: [bibisco/app/components/welcome/welcome.js:154-170](), [bibisco/app/index.js:98-144]()

## Community and Supporter Editions

Bibisco offers both Community Edition (free) and Supporter Edition (paid) versions with different feature sets.

```mermaid
flowchart TD
    A["Application"] --> B["Feature Access Control"]
    
    B --> C["SupporterEditionChecker"]
    
    C --> D["Community Edition Features"]
    C --> E["Supporter Edition Features"]
    
    E --> F["Trial Period Check"]
    
    D --> D1["Core Writing Features"]
    D --> D2["Basic Organization"]
    
    E --> E1["Advanced Analysis"]
    E --> E2["Timeline View"]
    E --> E3["Rich Export Options"]
    E --> E4["Dark Theme"]
```

Sources: [bibisco/app/app.module.js:107-149](), [bibisco/app/components/menu/menu.js:169-200]()

The edition system includes:

- **Feature Access Control**: Checks if user has access to supporter-only features
- **Trial Period**: Allows temporary access to supporter features
- **UI Indicators**: Marks premium features in the interface
- **Upgrade Path**: Provides information about upgrading to Supporter Edition

The application manages the difference between editions through the `SupporterEditionChecker` service, which controls access to premium features and manages trial period functionality.

Sources: [bibisco/app/components/analysis/analysis.js:32-33](), [bibisco/app/components/menu/menu.js:169-200](), [bibisco/app/app.module.js:138-149]()

## Summary

Bibisco is a comprehensive novel writing application that combines rich text editing, structured novel organization, and analytical tools. Its architecture leverages Electron and Angular to provide a cross-platform desktop experience with a robust web-based user interface.

The application is designed around a writer-centric data model that represents the complex elements of novel writing, from character development to plot structuring. Its modular approach allows for separation of concerns while maintaining a cohesive user experience.

For developers, understanding the core architecture and interactions between the Electron main process, Angular framework, and data storage systems is key to working with the codebase effectively.

---

# Page: Core Architecture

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

# Page: Application Bootstrap

# Application Bootstrap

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



This document explains how the bibisco application initializes, covering both the Electron main process startup and the Angular application bootstrap process. It details the flow from application launch to the rendering of the initial user interface, showing how the various components and services are initialized and connected.

For information about the data model and storage, see [Data Model and Storage](#2.2). For inter-process communication details, see [Inter-Process Communication](#2.3).

## Electron Main Process Initialization

The bootstrap process begins with the Electron main process, which is the entry point of the application. When the application is launched, the main process script (`index.js`) is executed.

### Main Process Setup

```mermaid
flowchart TB
    A["app.on('ready')"] --> B["createMainWindow()"]
    B --> C["Configure Window Properties"]
    C --> D["Load index.html"]
    D --> E["Set up IPC Handlers"]
    E --> F["Create Application Menu"]
    
    G["app.on('window-all-closed')"] --> H["Quit Application"]
    I["window.on('close')"] --> J["Confirm Close"]
    J --> K["Send APP_CLOSING Event"]
    K --> H
```

The Electron main process initializes the application window and sets up event handlers:

1. The `app.on('ready')` event triggers the creation of the main application window.
2. The `createMainWindow()` function configures the window properties, including dimensions and web preferences.
3. The main window loads the `index.html` file, which contains the Angular application.
4. Various IPC (Inter-Process Communication) handlers are registered to facilitate communication between the main process and renderer process.
5. An application menu is created (for macOS) or removed (for other platforms).

Sources: [bibisco/app/index.js:240-556]()

### Context Information Setup

The main process provides essential context information to the renderer process, including:

- Operating system information
- Application path
- User data path
- Documents and downloads directories

This context information is used throughout the application to determine platform-specific behavior and file locations.

Sources: [bibisco/app/index.js:80-91](), [bibisco/app/services/ContextService.js:16-59]()

## Angular Application Bootstrap

When the main window loads `index.html`, the Angular application is bootstrapped using the `ng-app` directive.

### Angular Module Definition

```mermaid
flowchart LR
    A["index.html"] --> B["ng-app='bibiscoApp'"]
    B --> C["app.module.js"]
    C --> D["Angular Module Definition"]
    D --> E["Controller Initialization"]
    E --> F["Route Configuration"]
    F --> G["Application Services"]
```

The Angular application is bootstrapped through:

1. The `ng-app="bibiscoApp"` directive in `index.html` that references the main Angular module.
2. The module definition in `app.module.js` that declares module dependencies and configurations.
3. The `indexController` function that initializes global application state.
4. The route configuration that defines all available routes in the application.

Sources: [bibisco/app/index.html:1-13](), [bibisco/app/app.module.js:16-199]()

### Module Dependencies

The bibiscoApp module depends on several Angular modules:

| Module | Purpose |
|--------|---------|
| ngRoute | URL routing and deep linking |
| cfp.hotkeys | Keyboard shortcuts handling |
| chart.js | Chart visualization |
| Chronicle | Change tracking |
| focus-if | Conditional focus directive |
| mwl.confirm | Confirmation dialogs |
| ngSanitize | Sanitize HTML content |
| ngMessages | Form validation messages |
| pascalprecht.translate | Internationalization |
| tmh.dynamicLocale | Dynamic locale switching |
| ui.bootstrap | UI components |
| ui.bootstrap.datetimepicker | Date and time picker |
| ui.select | Enhanced select controls |

Sources: [bibisco/app/app.module.js:17-29]()

## Application Startup Flow

The application follows a specific flow during startup to determine the appropriate initial view.

```mermaid
sequenceDiagram
    participant E as "Electron Main Process"
    participant A as "Angular Application"
    participant M as "Main Controller"
    participant W as "Welcome Component"
    participant S as "Start Component"
    participant P as "Project Service"
    
    E->>A: "Launch Application"
    A->>M: "Initialize Main Controller"
    M->>A: "Navigate to /loading"
    M->>A: "Check Initialization State"
    
    alt Not Initialized or Missing Directories
        M->>W: "Navigate to /welcome"
        W->>W: "Show License Agreement"
        W->>W: "Configure Directories"
        W->>P: "Initialize Projects Directory"
    else Initialized
        M->>S: "Navigate to /start"
        S->>S: "Show Projects Dashboard"
    end
```

The startup flow includes:

1. The application first loads with a temporary loading screen.
2. The `MainController` checks if the application has been initialized and if required directories exist.
3. If the application has not been initialized or required directories are missing, it navigates to the welcome page.
4. The welcome page guides the user through initial setup, including license acceptance and directory configuration.
5. If the application is already initialized, it navigates to the start page where the user can create or open projects.

Sources: [bibisco/app/components/main/main.js:23-94](), [bibisco/app/components/welcome/welcome.js:23-244](), [bibisco/app/components/start/start.js:15-64]()

## Service Initialization

During the bootstrap process, several critical services are initialized to support the application.

### Core Services Initialization

```mermaid
flowchart TB
    A["indexController"] --> B["BibiscoDbConnectionService"]
    A --> C["BibiscoPropertiesService"]
    A --> D["LoggerService"]
    A --> E["ProjectService"]
    A --> F["NavigationService"]
    A --> G["SupporterEditionChecker"]
    
    B --> H["Load Database"]
    C --> I["Load Properties"]
    D --> J["Initialize Logger"]
    E --> K["Sync Project Directory"]
    F --> L["Setup Navigation Cache"]
    G --> M["Check Edition Status"]
```

Key services initialized during bootstrap include:

1. **BibiscoDbConnectionService**: Manages connections to the application database.
2. **BibiscoPropertiesService**: Handles application properties and settings.
3. **LoggerService**: Provides logging functionality.
4. **ProjectService**: Manages project creation, loading, and management.
5. **NavigationService**: Handles application navigation.
6. **SupporterEditionChecker**: Validates the application edition (community vs. supporter).

Sources: [bibisco/app/app.module.js:30-39](), [bibisco/app/services/ProjectService.js:16-22]()

### File System and Context Services

The application initializes file system and context services that provide platform-specific functionality:

1. **ContextService**: Provides context information about the operating system, application paths, and user directories.
2. **FileSystemService**: Handles file system operations including reading, writing, and managing directories.

These services are critical for operations such as project creation, backup, and management of application resources.

Sources: [bibisco/app/services/FileSystemService.js:16-140](), [bibisco/app/services/ContextService.js:16-59]()

## User Interface Bootstrap

The application's user interface bootstraps through a combination of Angular components and services.

### Menu Initialization

```mermaid
flowchart TB
    A["index.html"] --> B["<menu></menu> Component"]
    B --> C["MenuController"]
    C --> D["MenuService.getMenu()"]
    D --> E["Load Menu Structure"]
    
    F["$rootScope Events"] --> G["Update Menu"]
    G --> H["Element Insert/Update/Delete"]
    H --> I["Menu Structure Modification"]
```

The application menu is initialized through:

1. The `<menu></menu>` directive in `index.html`.
2. The `MenuController` that manages menu state and updates.
3. The `MenuService` that provides the menu structure.
4. Event listeners that update the menu when elements are inserted, updated, or deleted.

Sources: [bibisco/app/index.html:307](), [bibisco/app/components/menu/menu.js:15-316]()

### Initial Route Setup

The Angular application uses `ngRoute` for routing, with the main view container defined in `index.html`:

```html
<div ng-view style="width: 95%; height: 100%;"></div>
```

The route configuration in `app.module.js` defines all available routes, with the initial route determined by the application state:

1. `/loading`: Temporary loading screen during initialization.
2. `/welcome`: First-time setup or repair of missing directories.
3. `/start`: Main project selection screen.

Each route loads its corresponding component, which manages the UI for that section of the application.

Sources: [bibisco/app/index.html:309](), [bibisco/app/app.module.js:199-678]()

## Initialization Sequence

The complete initialization sequence combines both the Electron main process and Angular application bootstrap:

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant EMP as "Electron Main Process"
    participant MW as "Main Window"
    participant ANG as "Angular Framework"
    participant APP as "bibiscoApp Module"
    participant CTRL as "indexController"
    participant ROUTE as "ngRoute"
    participant VIEW as "Initial View"
    
    OS->>EMP: "Launch Application"
    EMP->>EMP: "Initialize Logger"
    EMP->>EMP: "Initialize Temp Directory"
    EMP->>EMP: "Initialize Dictionary Directory"
    EMP->>MW: "Create Window"
    MW->>ANG: "Load index.html"
    ANG->>APP: "Bootstrap Angular Module"
    APP->>CTRL: "Initialize Controller"
    CTRL->>CTRL: "Initialize Properties"
    CTRL->>CTRL: "Setup Event Listeners"
    APP->>ROUTE: "Configure Routes"
    ROUTE->>VIEW: "Load Initial View"
    VIEW->>VIEW: "Initialize Component"
    VIEW->>APP: "Emit Component Ready Event"
```

This sequence shows how the application starts from the operating system level, through the Electron main process, into the Angular application bootstrap, and finally to the initial view component.

Sources: [bibisco/app/index.js:514-556](), [bibisco/app/index.html:1-314](), [bibisco/app/app.module.js:16-199](), [bibisco/app/components/main/main.js:23-94]()

## Global State Initialization

During bootstrap, the application initializes global state variables on the `$rootScope`:

| Variable | Purpose |
|----------|---------|
| actualPath | Current application path |
| bibiscoStarted | Flag indicating if bibisco has completed startup |
| cursorPositionCache | Cache for editor cursor positions |
| dirty | Flag indicating unsaved changes |
| keyDownFunction | Current keyboard down handler |
| keyUpFunction | Current keyboard up handler |
| os | Operating system identifier |
| popupBoxOpen | Flag indicating if a popup box is open |
| showprojectexplorer | Flag controlling project explorer visibility |

These global state variables are used throughout the application to maintain application state and coordinate between components.

Sources: [bibisco/app/app.module.js:102-129]()

The Application Bootstrap process establishes the foundation for all other components and features of the bibisco application, setting up the necessary environment, services, and user interface elements for the novel writing tool.

---

# Page: Data Model and Storage

# Data Model and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/contextual-tip/tips/analysisTip.html
- bibisco/app/components/contextual-tip/tips/timelineTip.html
- bibisco/app/components/loading/loading.html
- bibisco/app/db/bibisco.json
- bibisco/app/services/BibiscoDbConnectionService.js
- bibisco/app/services/DocxExporterService.js
- bibisco/app/services/ExportService.js
- bibisco/app/services/PdfExporterService.js
- bibisco/app/services/ProjectDbConnectionService.js

</details>



This document details the data model and storage mechanisms in bibisco, covering how the application stores its settings, novel projects, and their components. It explains the database technology used, the structure of database files, and the services responsible for data persistence.

## 1. Database Technology

Bibisco uses LokiJS as its database engine, a JavaScript document-oriented database with persistence capabilities.

### 1.1 LokiJS Overview

LokiJS is an in-memory NoSQL database that stores data as collections of JSON documents. It provides:

- Document-oriented storage with collections
- JavaScript object querying 
- Secondary indexing for faster querying
- Database persistence through adapters

```mermaid
graph TD
    subgraph "LokiJS Architecture"
        A["In-Memory Database"] --> B["Collections"]
        B --> C["Documents"]
        A --> D["Persistence<br>Adapter"]
        D --> E["File System"]
    end
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:20-21](), [bibisco/app/services/BibiscoDbConnectionService.js:21-22]()

## 2. Database Structure

Bibisco employs a dual-database structure: one application-level database and separate databases for each project.

```mermaid
graph TD
    A["Application"] --> B["BibiscoDbConnectionService"]
    A --> C["ProjectDbConnectionService"]
    
    B --> D["bibisco.json<br>(Application Database)"]
    C --> E["project_id.json<br>(Project Database)"]
    
    D --> F["Properties<br>Collection"]
    D --> G["Projects<br>Collection"]
    
    E --> H["Project<br>Collection"]
    E --> I["Chapters<br>Collection"]
    E --> J["Characters<br>Collection"]
    E --> K["Locations<br>Collection"]
    E --> L["Other Project<br>Collections"]
```

Sources: [bibisco/app/services/BibiscoDbConnectionService.js:16-61](), [bibisco/app/services/ProjectDbConnectionService.js:16-106]()

### 2.1 Application Database (bibisco.json)

The application database maintains application-wide settings and project metadata.

#### 2.1.1 Properties Collection

This collection stores application configuration settings such as:
- Font preferences
- UI settings
- Auto-save options
- Theme settings
- Locale preferences

```mermaid
classDiagram
    class "Property Document" {
        String name
        String/Number value
        Object meta
        Number $loki
    }
```

Sources: [bibisco/app/db/bibisco.json:3-627]()

#### 2.1.2 Projects Collection

The projects collection stores metadata about all user projects:

```mermaid
classDiagram
    class "Projects Collection" {
        Array data
        Array idIndex
        Object binaryIndices
    }
```

Sources: [bibisco/app/db/bibisco.json:732-774]()

### 2.2 Project Database

Each project has its own database file (`project_id.json`) with collections for novel elements.

```mermaid
classDiagram
    class "Project Database" {
        Collection project
        Collection chapters
        Collection mainCharacters
        Collection secondaryCharacters
        Collection locations
        Collection architecture
        Collection strands
        Collection notes
        Collection groups
        Collection objects
    }

    class "Document" {
        Various properties
        Object meta
        Number $loki
    }

    "Project Database" --> "Document" : contains
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:73-103](), [bibisco/app/services/ExportService.js:126-331]()

## 3. Database Connection Services

Two primary services manage database connections in bibisco:

### 3.1 BibiscoDbConnectionService

Responsible for initializing and managing the application database (bibisco.json).

```mermaid
sequenceDiagram
    participant App as "Application"
    participant BDCS as "BibiscoDbConnectionService"
    participant FS as "FileSystem"
    participant DB as "bibisco.json"
    
    App->>BDCS: getBibiscoDb()
    alt database doesn't exist
        BDCS->>FS: Check if bibisco.json exists
        FS-->>BDCS: Does not exist
        BDCS->>FS: Copy template from ./db/bibisco.json
    else database exists
        BDCS->>FS: Check if bibisco.json exists
        FS-->>BDCS: Exists
    end
    BDCS->>DB: Load database
    DB-->>BDCS: Database loaded
    BDCS-->>App: Return database instance
```

Sources: [bibisco/app/services/BibiscoDbConnectionService.js:16-61]()

### 3.2 ProjectDbConnectionService

Manages connections to individual project databases.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PDCS as "ProjectDbConnectionService"
    participant FS as "FileSystem"
    participant DB as "project_id.json"
    
    alt creating new project
        App->>PDCS: create(projectId)
        PDCS->>FS: Create project directory
        PDCS->>FS: Create images directory
        PDCS->>DB: Initialize empty database
        PDCS->>DB: Save database
    else loading existing project
        App->>PDCS: load(projectId)
        PDCS->>DB: Load database
    end
    DB-->>PDCS: Database loaded
    PDCS-->>App: Return database instance
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:16-106]()

## 4. Data Persistence

Bibisco implements a persistence mechanism via LokiJS's adapter system.

### 4.1 Custom File System Adapter

Bibisco uses a custom file system adapter (`LokiFsSyncAdapter`) for database persistence.

```mermaid
graph TD
    A["LokiJS Database"] --> B["LokiFsSyncAdapter"]
    B --> C["Node.js fs Module"]
    C --> D["File System"]
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:21](), [bibisco/app/services/BibiscoDbConnectionService.js:22]()

### 4.2 Save Operations

The application saves database changes:
- On explicit user actions
- When auto-save is enabled
- Before exporting content

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PDCS as "ProjectDbConnectionService"
    participant DB as "project_id.json"
    
    App->>PDCS: saveDatabase()
    PDCS->>DB: Update project.lastsave timestamp
    PDCS->>DB: Save database to disk
    DB-->>PDCS: Database saved
    PDCS-->>App: Callback()
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:60-69](), [bibisco/app/services/BibiscoDbConnectionService.js:57-59]()

## 5. Project Data Model

Bibisco's project data model represents various novel-writing components.

### 5.1 Core Project Elements

```mermaid
graph TD
    A["Project"] --> B["Chapters"]
    A --> C["Main Characters"]
    A --> D["Secondary Characters"]
    A --> E["Locations"]
    A --> F["Architecture"]
    A --> G["Strands"]
    
    B --> B1["Scenes"]
    C --> C1["Character Info"]
    F --> F1["Premise"]
    F --> F2["Fabula"]
    F --> F3["Setting"]
    F --> F4["Global Notes"]
```

Sources: [bibisco/app/services/ExportService.js:127-140](), [bibisco/app/services/ExportService.js:380-408]()

### 5.2 Additional Elements (Supporter Edition)

```mermaid
graph TD
    A["Project"] --> B["Objects"]
    A --> C["Groups"]
    A --> D["Notes"]
    A --> E["Timeline"]
```

Sources: [bibisco/app/services/ExportService.js:396-404]()

## 6. Data Export Process

Bibisco can export data to various formats (PDF, DOCX, TXT) using specialized exporter services.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant EXS as "ExportService"
    participant PES as "PdfExporterService/DocxExporterService/TxtExporterService"
    participant FS as "FileSystem"
    
    App->>EXS: export(filter, path, exporter, fileext, callback)
    EXS->>EXS: Calculate export file path
    EXS->>EXS: Create HTML content
    EXS->>PES: export(params, callback)
    PES->>PES: Parse HTML
    PES->>PES: Create document in target format
    PES->>FS: Write file to disk
    PES-->>EXS: callback()
    EXS-->>App: callback()
```

Sources: [bibisco/app/services/ExportService.js:93-346](), [bibisco/app/services/DocxExporterService.js:27-729](), [bibisco/app/services/PdfExporterService.js:68-618]()

## 7. Project File Storage Structure

When a new project is created, bibisco organizes the data files as follows:

```mermaid
graph TD
    A["projects_directory/"] --> B["project_id/"]
    B --> C["project_id.json<br>(Main Project Database)"]
    B --> D["images/<br>(Project Images Directory)"]
```

Sources: [bibisco/app/services/ProjectDbConnectionService.js:78-81]()

## 8. Database Initialization

The database's initialization process differs between the application database and project databases:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant BDB as "BibiscoDbConnectionService"
    participant PDB as "ProjectDbConnectionService"
    participant FS as "FileSystem"
    
    App->>BDB: getBibiscoDb()
    BDB->>FS: Check if bibisco.json exists
    alt database doesn't exist
        BDB->>FS: Copy template from ./db/bibisco.json
    end
    BDB->>BDB: Load database
    BDB-->>App: Return database instance
    
    App->>PDB: create(projectId)
    PDB->>FS: Create project directory structure
    PDB->>FS: Create empty project_id.json
    PDB-->>App: Return database instance
```

Sources: [bibisco/app/services/BibiscoDbConnectionService.js:25-36](), [bibisco/app/services/ProjectDbConnectionService.js:41-46]()

## 9. Data Model Structure for Novel Elements

Each novel element follows a specific data model pattern with metadata:

```mermaid
classDiagram
    class "Base Document" {
        Number $loki (database ID)
        Object meta {
            Number revision
            Number created
            Number version
        }
    }
    
    class "Chapter" {
        String title
        Number position
        Array scenes
        Object reason
    }
    
    class "Character" {
        String name
        Object description
        Array images
        Various character info objects
    }
    
    class "Location" {
        String name
        Object description
        Array images
    }
    
    "Base Document" <|-- "Chapter"
    "Base Document" <|-- "Character"
    "Base Document" <|-- "Location"
```

Sources: [bibisco/app/db/bibisco.json:9-14](), [bibisco/app/services/ExportService.js:577-616]()

This database model and storage system enables bibisco to efficiently store and retrieve the complex data structures needed for novel writing while maintaining performance and data integrity.

---

# Page: Inter-Process Communication

# Inter-Process Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/main/main.js
- bibisco/app/components/start/start.js
- bibisco/app/components/welcome/welcome.html
- bibisco/app/components/welcome/welcome.js
- bibisco/app/index.js
- bibisco/app/services/ContextService.js
- bibisco/app/services/FileSystemService.js
- bibisco/app/services/ProjectService.js

</details>



This document explains how bibisco implements communication between the Electron main process and renderer process. Inter-Process Communication (IPC) is essential in Electron applications to enable secure operations that require system-level access (file system, OS features, etc.) from the renderer process that runs the UI.

For information about application bootstrap, see [Application Bootstrap](#2.1). For details on data storage, see [Data Model and Storage](#2.2).

## Overview of IPC in bibisco

In bibisco, the main process handles operations requiring system privileges (file access, native dialogs, etc.), while the renderer process manages the UI. They communicate through Electron's IPC channels.

```mermaid
flowchart TD
    subgraph "Main Process"
        MP["Electron Main Process"]
        MP --> FS["File System Operations"]
        MP --> OS["OS Operations"]
        MP --> ZIP["ZIP/Unzip Operations"]
        MP --> DIAL["System Dialogs"]
        MP --> DICT["Dictionary Management"]
    end
    
    subgraph "Renderer Process"
        RP["Angular Application"]
        RP --> COMP["UI Components"]
        RP --> SERV["Services"]
        
        SERV --> FS_SRV["FileSystemService"]
        SERV --> CTX_SRV["ContextService"]
        SERV --> PROJ_SRV["ProjectService"]
        SERV --> DICT_SRV["DictionaryService"]

        COMP --> WELCOME["Welcome Component"]
        COMP --> START["Start Component"]
    end
    
    RP <--> IPC["IPC Channel"] <--> MP
```

Sources: [bibisco/app/index.js:16-22](), [bibisco/app/services/FileSystemService.js:20](), [bibisco/app/services/ContextService.js:19]()

## IPC Communication Patterns

bibisco employs several patterns for IPC communication:

### 1. Synchronous Requests

Used for immediate, blocking operations where the renderer process needs a response before continuing execution.

```mermaid
sequenceDiagram
    participant RP as Renderer Process
    participant MP as Main Process
    
    RP->>MP: ipc.sendSync("channelName", data)
    Note right of MP: Process request
    MP->>RP: event.returnValue = result
```

Example: Context information retrieval in ContextService

Sources: [bibisco/app/services/ContextService.js:21](), [bibisco/app/index.js:79-91]()

### 2. Asynchronous Requests with Callbacks

Used for operations that take time to complete, allowing the renderer process to continue execution.

```mermaid
sequenceDiagram
    participant RP as Renderer Process
    participant MP as Main Process
    
    RP->>MP: ipc.send("channelName", {data, callbackId})
    Note right of MP: Process request
    MP->>RP: mainWindow.webContents.send("master-process-callback", {callbackId, params})
    Note left of RP: Execute registered callback
```

Example: Zip/unzip operations in FileSystemService

Sources: [bibisco/app/services/FileSystemService.js:114-138](), [bibisco/app/index.js:68-77]()

### 3. Event-Based Communication

Used for notifications from the main process to the renderer process, typically for operations that complete asynchronously.

```mermaid
sequenceDiagram
    participant RP as Renderer Process
    participant MP as Main Process
    
    RP->>MP: ipc.send("operation", data)
    Note right of MP: Process operation
    MP->>RP: mainWindow.webContents.send("EVENT_NAME", result)
    Note left of RP: Handle event
```

Example: Dictionary loading notification

Sources: [bibisco/app/components/welcome/welcome.js:57-61](), [bibisco/app/index.js:104]()

## Main IPC Channels

bibisco uses numerous IPC channels for different purposes. The main channels are:

### File System Operations

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `zipFolder` | Renderer → Main | Compress a folder |
| `unzip` | Renderer → Main | Extract a zip file |
| `selectdirectory` | Renderer → Main | Open directory selection dialog |
| `selectfile` | Renderer → Main | Open file selection dialog |
| `showItemInFolder` | Renderer → Main | Show an item in system file explorer |

Example implementation of zipFolder:

```mermaid
sequenceDiagram
    participant FS as FileSystemService
    participant IPC as IpcRenderer
    participant MPCE as MainProcessCallbackExecutor
    participant MP as Main Process
    
    FS->>MPCE: register(callback)
    MPCE-->>FS: callbackId
    FS->>IPC: send("zipFolder", {folderToZip, zippedFilePath, callbackId})
    IPC->>MP: receive request
    MP->>MP: execute zip operation
    MP->>IPC: send("master-process-callback", {callbackId, params})
    IPC->>MPCE: execute callback(params)
```

Sources: [bibisco/app/services/FileSystemService.js:131-138](), [bibisco/app/index.js:68-72]()

### Dictionary Operations

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `loadDictionary` | Renderer → Main | Load a dictionary |
| `loadProjectDictionary` | Renderer → Main | Load a project-specific dictionary |
| `isMisspelled` | Renderer → Main | Check if a word is misspelled |
| `unpackAndLoadDictionary` | Renderer → Main | Unpack and load a dictionary |
| `DICTIONARY_LOADED` | Main → Renderer | Notify that dictionary is loaded |
| `PROJECT_DICTIONARY_LOADED` | Main → Renderer | Notify that project dictionary is loaded |

Sources: [bibisco/app/index.js:99-141](), [bibisco/app/components/welcome/welcome.js:57-61]()

### Context Information

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `getcontextinfo` | Renderer → Main | Get OS, paths, and other context information |

Sources: [bibisco/app/services/ContextService.js:21](), [bibisco/app/index.js:79-91]()

### Application Control

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `closeApp` | Renderer → Main | Close the application |
| `isFullScreenEnabled` | Renderer → Main | Check full screen status |
| `enableFullScreen` | Renderer → Main | Enable full screen |
| `exitFullScreen` | Renderer → Main | Exit full screen |
| `APP_CLOSING` | Main → Renderer | Notify that app is closing |

Sources: [bibisco/app/index.js:154-170](), [bibisco/app/index.js:271-276]()

### Logging

| Channel | Direction | Purpose |
|---------|-----------|---------|
| `logger-debug` | Renderer → Main | Log debug message |
| `logger-info` | Renderer → Main | Log info message |
| `logger-error` | Renderer → Main | Log error message |

Sources: [bibisco/app/index.js:38-46]()

## Key Components in the IPC System

### Main Process Side (index.js)

The main process initializes IPC listeners in the main entry point and handles requests from the renderer process.

```mermaid
classDiagram
    class ElectronMainProcess {
        +ipcMain
        +BrowserWindow mainWindow
        +initIpcListeners()
        +handleFileOperations()
        +handleDictionaryOperations()
        +handleContextMenu()
        +handleAppControl()
    }
    
    class ZipUtility {
        +zipFolder()
        +unzip()
    }
    
    class SpellChecker {
        +loadDictionary()
        +isMisspelled()
        +getSuggestions()
    }
    
    class DialogManager {
        +showOpenDialog()
        +showSaveDialog()
    }
    
    ElectronMainProcess --> ZipUtility
    ElectronMainProcess --> SpellChecker
    ElectronMainProcess --> DialogManager
```

Sources: [bibisco/app/index.js:16-22](), [bibisco/app/index.js:68-77](), [bibisco/app/index.js:99-141](), [bibisco/app/index.js:200-232]()

### Renderer Process Side

The renderer process includes several services that use IPC to communicate with the main process:

```mermaid
classDiagram
    class FileSystemService {
        +zipFolder()
        +unzip()
        +selectDirectory()
        +selectFile()
        +showItemInFolder()
    }
    
    class ContextService {
        +getContextInfo()
        +getOs()
        +getAppPath()
        +getUserDataPath()
        +getDictionaryDirectoryPath()
        +getDocumentsDirectoryPath()
    }
    
    class DictionaryService {
        +loadDictionary()
        +unpackAndLoadDictionary()
        +isMisspelled()
    }
    
    class MainProcessCallbackExecutorService {
        +register(callback)
        +execute(callbackId, params)
    }
    
    FileSystemService --> "uses" MainProcessCallbackExecutorService
    FileSystemService --> "sends to" IpcRenderer
    ContextService --> "uses" IpcRenderer
    DictionaryService --> "uses" IpcRenderer
```

Sources: [bibisco/app/services/FileSystemService.js:16-21](), [bibisco/app/services/ContextService.js:16-21](), [bibisco/app/services/FileSystemService.js:114-138]()

## Callback Handling Mechanism

bibisco implements a callback registration system to handle asynchronous responses from the main process:

1. The renderer service registers a callback and gets a unique callback ID
2. The callback ID is sent with the IPC request
3. The main process includes the callback ID in its response
4. The renderer process executes the registered callback with the received parameters

```mermaid
flowchart LR
    subgraph "Renderer Process"
        FS["FileSystemService"]
        MPCE["MainProcessCallbackExecutorService"]
        IPC_R["IpcRenderer"]
        
        FS -->|"1. register(callback)"| MPCE
        MPCE -->|"2. return callbackId"| FS
        FS -->|"3. send(channel, {callbackId, ...})"| IPC_R
    end
    
    subgraph "Main Process"
        IPC_M["IpcMain"]
        HANDLER["Operation Handler"]
        
        IPC_M -->|"4. receive request"| HANDLER
        HANDLER -->|"5. process operation"| HANDLER
        HANDLER -->|"6. send('master-process-callback', {callbackId, ...})"| IPC_R
    end
    
    IPC_R <-->|"IPC Channel"| IPC_M
    
    IPC_R -->|"7. receive response"| MPCE
    MPCE -->|"8. execute callback"| FS
```

Sources: [bibisco/app/services/FileSystemService.js:114-138](), [bibisco/app/index.js:68-77]()

## Common IPC Patterns in bibisco Components

### Project Management

The ProjectService uses IPC indirectly through FileSystemService for project export, import, and backup operations.

```mermaid
sequenceDiagram
    participant PROJ as ProjectService
    participant FS as FileSystemService
    participant MP as Main Process
    
    PROJ->>FS: zipFolder(projectPath, exportPath, callback)
    FS->>MP: ipc.send("zipFolder", {folderToZip, zippedFilePath, callbackId})
    MP->>FS: mainWindow.webContents.send("master-process-callback", {callbackId})
    FS->>PROJ: execute callback()
```

Sources: [bibisco/app/services/ProjectService.js:459-466](), [bibisco/app/services/FileSystemService.js:131-138]()

### Application Initialization

The Welcome component uses IPC to initialize the application, load dictionaries, and set up the workspace.

```mermaid
sequenceDiagram
    participant WELCOME as Welcome Component
    participant DICT as DictionaryService
    participant MP as Main Process
    
    WELCOME->>MP: ipc.once("DICTIONARY_LOADED", listener)
    WELCOME->>DICT: unpackAndLoadDictionary(language)
    DICT->>MP: ipc.send("unpackAndLoadDictionary", language)
    MP->>MP: unpack and load dictionary
    MP->>WELCOME: mainWindow.webContents.send("DICTIONARY_LOADED", language)
    WELCOME->>WELCOME: Navigate to start page
```

Sources: [bibisco/app/components/welcome/welcome.js:57-61](), [bibisco/app/components/welcome/welcome.js:166-171]()

## Security Considerations

The main security benefit of Electron's IPC design is that it lets the renderer process (which loads potentially untrusted web content) request privileged operations through a controlled interface rather than having direct access to Node.js APIs. In bibisco:

1. The main process only exposes specific, necessary operations to the renderer process
2. Input validation is performed before executing operations
3. File system access is restricted to specific directories
4. Dialog operations are controlled and limited

Sources: [bibisco/app/index.js:200-232](), [bibisco/app/services/FileSystemService.js:29-44]()

## Error Handling in IPC

Error handling in bibisco's IPC implementation typically follows these patterns:

1. For synchronous calls, errors are returned as part of the response
2. For asynchronous calls, errors are logged and may be passed back to the callback
3. For critical errors, they are logged both in the main process and potentially in the renderer process

Example of error handling in file system operations:

```mermaid
sequenceDiagram
    participant RP as Renderer Process
    participant MP as Main Process
    
    RP->>MP: ipc.send("operation", data)
    Note right of MP: Try operation
    alt Operation succeeds
        MP->>RP: Send success response
    else Operation fails
        MP->>MP: Log error
        MP->>RP: Send error response or notification
    end
    RP->>RP: Handle response/error
```

Sources: [bibisco/app/index.js:654-698](), [bibisco/app/services/FileSystemService.js:75-86]()

## Summary

The Inter-Process Communication system in bibisco effectively bridges the gap between the main process (with system privileges) and the renderer process (handling the UI). This approach follows Electron's security model while providing robust mechanisms for file operations, dictionary management, and other system-level functionality required by the novel-writing application.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/common/uielements/detail-content/detail-content.html
- bibisco/app/components/common/uielements/detail-content/detail-content.js
- bibisco/app/components/common/uielements/detail-header/detail-header.html
- bibisco/app/components/common/uielements/detail-header/detail-header.js
- bibisco/app/components/common/uielements/page-header/page-header.html
- bibisco/app/components/common/uielements/page-header/page-header.js
- bibisco/app/components/common/uielements/task-status/task-status-selector.html
- bibisco/app/components/common/uielements/task-status/task-status-selector.js

</details>



## Purpose and Scope

This document describes the key user interface components used in bibisco, their architecture, interaction patterns, and implementation details. These components form the foundation of the application's user interface and are reused throughout the codebase. For information about specific novel management features built using these components, see [Novel Management Features](#4). For details on the application's core architecture, see [Core Architecture](#2).

## UI Component Architecture

The bibisco application follows a component-based architecture using AngularJS. UI components are organized hierarchically, with higher-level components composing and configuring lower-level ones.

### UI Component Hierarchy

```mermaid
graph TD
    A["Application Pages"] --> B["detailheader"]
    A --> C["detailcontent"]
    B --> D["pageheader"]
    B --> E["breadcrumb"]
    D --> F["taskstatusselector"]
    D --> G["wordscharacterscounter"]
    D --> H["wordsgoalcounter"]
    D --> I["groupfilter"]
    C --> J["richtextviewer"]
    C --> K["richtexteditor"]
    C --> L["jumbotronbutton"]
    C --> M["projectexplorer"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()

### Component Communication Pattern

```mermaid
graph LR
    A["Parent Component"] -->|"Property Binding"| B["Child Component"]
    B -->|"Function Binding"| A
    A -->|"& function()"| B
    B -->|"< input property"| A

    style A stroke-width:2px
    style B stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:16-39]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-42]()

## Core UI Components

The application's UI is built from several key components that are used throughout the various pages.

### Detail Header Component

The `detailheader` component serves as a container for page headers, combining breadcrumb navigation and page title information. It provides a consistent header structure across different pages of the application.

```mermaid
classDiagram
    class detailheader {
        +breadcrumbitems: array
        +headertitle: string
        +headersubtitle: string
        +image: string
        +imageenabled: boolean
        +tags: array
        +taskstatus: string
        +words: number
        +characters: number
        +dblclickfunction(): void
        +groupseditfunction(): void
        +imageaddfunction(): void
        +imageseditfunction(): void
        +taskstatuschangefunction(): void
    }
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:15-50]()
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()

### Page Header Component

The `pageheader` component implements the actual header presentation, displaying the title, subtitle, task status, word counts, and other metadata.

```mermaid
classDiagram
    class pageheader {
        +headertitle: string
        +headersubtitle: string
        +image: string
        +imageenabled: boolean
        +imageaddenabled: boolean
        +noimageicon: string
        +tags: array
        +taskstatus: string
        +taskstatusreadonly: boolean
        +words: number
        +characters: number
        +showgroupfilter: boolean
        +showwordsgoalcounter: boolean
        +dblclickfunction(): void
        +groupseditfunction(): void
        +imageaddfunction(): void
        +imageseditfunction(): void
        +taskstatuschangefunction(): void
        +changegroupfilterfunction(): void
        -calculateStatusAndButtonsSpace(): number
        -calculateTagsCluster(): string
        -executeimageaddfunction(): void
        -executeimageseditfunction(): void
    }
```

The `pageheader` component provides a flexible layout that adapts based on the content it needs to display:

1. It can show a profile image or a placeholder with an icon
2. It displays tags associated with the content using color coding
3. It provides task status indicators and selectors
4. It shows word and character counts when relevant

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-123]()
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()

### Detail Content Component

The `detailcontent` component is responsible for displaying the main content area on detail pages. It supports both viewing and editing modes through integration with rich text viewer and editor components.

```mermaid
classDiagram
    class detailcontent {
        +content: string
        +autosaveenabled: boolean
        +characters: number
        +disableemptymessage: boolean
        +editfunction(): void
        +editmode: boolean
        +headersubtitle: string
        +nextelementlabel: string
        +nextelementlink: object
        +nextelementtooltip: string
        +previouselementlabel: string
        +previouselementlink: object
        +previouselementtooltip: string
        +showprojectexplorer: boolean
        +todaywords: number
        +totalwords: number
        +words: number
        -emptyContent: boolean
        +dblclickontext(event): void
    }
```

Key features of the `detailcontent` component:

1. Toggles between viewing and editing modes
2. Provides keyboard shortcuts for scrolling when in viewing mode
3. Shows a project explorer sidebar when enabled
4. Displays a jumbotron message when content is empty
5. Handles navigation between elements through previous/next links

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:15-77]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()

### Task Status Selector Component

The `taskstatusselector` provides a UI for setting and displaying task status, with three possible states: "done", "tocomplete", and "todo".

```mermaid
classDiagram
    class taskstatusselector {
        +status: string
        +readonly: boolean
        +changefunction(): void
        -disableselection: boolean
    }
```

The component displays task status in two modes:
1. **Interactive Mode**: A button group allowing status selection
2. **Read-Only Mode**: A colored label displaying the current status

Sources:
- [bibisco/app/components/common/uielements/task-status/task-status-selector.js:15-38]()
- [bibisco/app/components/common/uielements/task-status/task-status-selector.html:1-54]()

## Component Composition Patterns

The UI components in bibisco follow consistent composition patterns to create complete UI experiences.

### Page Layout Pattern

```mermaid
graph TD
    A["Application Page"] --> B["detailheader"]
    A --> C["detailcontent"]
    A --> D["Footer Controls"]

    B --> B1["breadcrumb"]
    B --> B2["pageheader"]
    
    C --> C1["richtextviewer/richtexteditor"]
    C --> C2["projectexplorer (conditional)"]
    C --> C3["jumbotronbutton (if empty)"]

    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()

### Component Data Flow

```mermaid
sequenceDiagram
    participant P as "Parent Component"
    participant DH as "detailheader"
    participant PH as "pageheader"
    participant DC as "detailcontent"
    participant RT as "richtextviewer/richtexteditor"
    participant TS as "taskstatusselector"
    
    P->>DH: Configure with properties
    P->>DC: Configure with properties
    
    DH->>PH: Forward properties
    PH->>TS: Configure task status
    
    DC->>RT: Provide content and editing mode
    
    RT-->>DC: Update content/word counts
    TS-->>PH: Status change event
    PH-->>DH: Event propagation
    DH-->>P: Event handling
    
    DC-->>P: Content updates
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:15-50]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:15-77]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:15-123]()

## Common UI Elements and Properties

The components share many common properties and patterns that provide consistency throughout the application.

### Shared Component Properties

| Property Category | Common Properties | Used By Components |
|-------------------|-------------------|-------------------|
| Navigation | `nextelementlink`, `nextelementlabel`, `previouselementlink`, `previouselementlabel` | `detailcontent`, `richtextviewer`, `richtexteditor` |
| Content | `content`, `words`, `characters`, `headertitle`, `headersubtitle` | `detailcontent`, `pageheader`, `detailheader` |
| Images | `image`, `imageenabled`, `imageaddfunction`, `imageseditfunction` | `pageheader`, `detailheader` |
| Task Status | `taskstatus`, `taskstatusreadonly`, `taskstatuschangefunction` | `pageheader`, `detailheader`, `taskstatusselector` |
| User Interaction | `dblclickfunction`, `editfunction`, `editmode` | `detailcontent`, `pageheader`, `detailheader` |

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.js:20-46]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:20-38]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:20-41]()

### Layout Patterns

The components use several common layout patterns:

1. **Scrollable Box Pattern** - Used in detail content to provide scrollable content areas with fixed headers and footers
   ```
   'scrollable-box-full-height-page-with-breadcrumb-header-subtitle-footer'
   'scrollable-box-full-height-page-with-breadcrumb-header-footer'
   ```

2. **Full Height Pattern** - Used to ensure components fill available vertical space
   ```
   'full-height'
   'detail-content full-height'
   ```

3. **Offset Pattern** - Used to adjust layout when the project explorer is shown
   ```
   'detail-content-offset'
   'jumbotron-offset'
   ```

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-10]()

## Responsive Design Considerations

The UI components adapt to different screen sizes and content through several techniques:

1. **Dynamic Space Calculation** - The `pageheader` component calculates the space needed for status and buttons
   ```javascript
   calculateStatusAndButtonsSpace()
   ```

2. **Tag Clustering** - Tags are grouped into clusters based on quantity to optimize display
   ```javascript
   calculateTagsCluster()
   ```

3. **Conditional Display** - Components like `projectexplorer` and empty content messages are conditionally shown based on state

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.js:75-102]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:65-74]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:4-47]()

## UI Component Internationalization

The UI components support internationalization through Angular's translate service. Text elements use the `translate` filter to display localized content:

```html
<span>{{$ctrl.headertitle | translate}}</span>
<jumbotronbutton text="{{'common_empty_section' | translate}}"></jumbotronbutton>
```

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.html:28]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:38]()

---

# Page: Rich Text Editor

# Rich Text Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/menu/menu.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html

</details>



The Rich Text Editor is a core component of bibisco that provides comprehensive text editing capabilities to users throughout the application. It offers a wide range of formatting tools, special character insertion, and advanced features such as comments, notes, find/replace functionality, and full-screen editing. This document describes the architecture, features, implementation, and integration points of the Rich Text Editor component.

## Overview

The Rich Text Editor serves as the primary text input and editing interface across multiple features of bibisco, including chapter writing, scene editing, character descriptions, notes, and other text-based content. It provides a WYSIWYG (What You See Is What You Get) interface similar to modern word processors while being specifically designed for novel writing.

```mermaid
graph TD
    subgraph "Rich Text Editor Component"
        RTE["richtexteditor Component"]
        RTE_UI["richtexteditor.html\n(User Interface)"]
        RTE_CTRL["RichTextEditorController\n(Logic)"]
        RTE --> RTE_UI
        RTE --> RTE_CTRL
    end

    subgraph "Used in"
        CHAPTERS["Chapter Editing"]
        SCENES["Scene Editing"]
        CHARACTERS["Character Details"]
        NOTES["Notes"]
        ARCH["Architecture Elements"]
    end

    subgraph "Dependencies"
        CHRONICLE["Chronicle\n(Undo/Redo)"]
        SERVICES["Support Services"]
        DOM["DOM APIs\n(execCommand)"]
        ELECTRON["Electron\n(Spell check, IPC)"]
    end

    RTE --> CHAPTERS
    RTE --> SCENES
    RTE --> CHARACTERS
    RTE --> NOTES
    RTE --> ARCH
    
    CHRONICLE --> RTE_CTRL
    SERVICES --> RTE_CTRL
    DOM --> RTE_CTRL
    ELECTRON --> RTE_CTRL
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:15-34](), [app/index.html:138-142]()

## Component Architecture

The Rich Text Editor is implemented as an Angular component named `richtexteditor`. It consists of a template file defining the UI and a controller handling the behavior and functionality.

```mermaid
classDiagram
    class richtexteditor {
        +templateUrl: components/common/uielements/richtexteditor/richtexteditor.html
        +controller: RichTextEditorController
        +bindings
    }
    
    class RichTextEditorController {
        -content: String
        -words: Number
        -characters: Number
        -autosaveenabled: Boolean
        -chronicle: Object
        +focus()
        +bold()
        +italic()
        +underline()
        +strikethrough()
        +highlight()
        +alignleft()
        +aligncenter()
        +alignright()
        +justify()
        +addLink()
        +addImage()
        +comment()
        +note()
        +findReplace()
        +fullscreen()
    }
    
    class richtexteditor_html {
        +toolbar
        +contenteditable_div
        +find_replace_toolbar
        +metatext_component
    }
    
    richtexteditor --> RichTextEditorController
    richtexteditor --> richtexteditor_html
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:15-37](), [app/components/common/uielements/richtexteditor/richtexteditor.html:1-372]()

### Component Bindings

The Rich Text Editor component exposes several bindings that allow parent components to interact with it:

| Binding | Type | Purpose |
|---------|------|---------|
| `autosaveenabled` | Boolean | Controls whether content is automatically saved |
| `characters` | Number | Count of characters in the editor |
| `content` | String | The HTML content of the editor |
| `nextelementlabel` | String | Label for navigation to next element |
| `nextelementlink` | Function | Function to navigate to next element |
| `nextelementtooltip` | String | Tooltip for next element navigation |
| `previouselementlabel` | String | Label for navigation to previous element |
| `previouselementlink` | Function | Function to navigate to previous element |
| `previouselementtooltip` | String | Tooltip for previous element navigation |
| `todaywords` | Number | Word count for today's writing |
| `totalwords` | Number | Total word count |
| `words` | Number | Current word count in the editor |

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:20-33]()

## UI Structure

The Rich Text Editor's user interface consists of three main sections:

1. **Toolbar**: Contains buttons for all formatting and editing operations
2. **Editing Area**: A contenteditable div where text is entered and formatted
3. **Find/Replace Toolbar**: An optional toolbar that appears when search functionality is activated

```mermaid
graph TD
    subgraph "Rich Text Editor UI"
        TOOLBAR["Formatting Toolbar"]
        EDITOR["Editing Area (contenteditable div)"]
        FIND_REPLACE["Find/Replace Toolbar (optional)"]
        NAVIGATION["Navigation Controls"]
        METATEXT["Metatext Component (for comments/notes)"]
    end

    subgraph "Toolbar Sections"
        FORMAT["Text Formatting\n(Bold, Italic, etc.)"]
        CLIPBOARD["Clipboard Operations\n(Copy, Cut, Paste)"]
        ALIGN["Alignment Controls"]
        SPECIAL["Special Characters"]
        LISTS["List Controls"]
        ADVANCED["Advanced Features\n(Links, Images, etc.)"]
        UTILS["Utilities\n(Find/Replace, Full Screen)"]
        META["Meta Controls\n(Comments, Notes)"]
    end

    TOOLBAR --> FORMAT
    TOOLBAR --> CLIPBOARD
    TOOLBAR --> ALIGN
    TOOLBAR --> SPECIAL
    TOOLBAR --> LISTS
    TOOLBAR --> ADVANCED
    TOOLBAR --> UTILS
    TOOLBAR --> META
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.html:1-342](), [app/css/bibisco.css:410-426]()

## Key Features

### Text Formatting

The editor supports a comprehensive set of text formatting options:

- Basic formatting: **Bold**, *Italic*, Underline, ~~Strikethrough~~
- Text alignment: Left, Center, Right, Justify
- Lists: Ordered (numbered) and unordered (bulleted)
- Text highlighting with multiple color options
- Subscript and superscript
- Small text
- Special typography characters (em dash, en dash, quotes, etc.)

These formatting options are implemented using the browser's `execCommand` API, with fallbacks and custom implementations for features not well-supported by `execCommand`.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:989-1002](), [app/components/common/uielements/richtexteditor/richtexteditor.html:43-64]()

### Comment and Note System

The editor supports two types of annotations:

1. **Comments**: In-line annotations for feedback or reminders that don't appear in exports
2. **Notes**: Similar to footnotes in traditional word processors

These features use a custom implementation built on top of the contenteditable div, with special handling to maintain the annotations across editing operations.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Rich Text Editor"
    participant Content as "Content div"
    participant MetaText as "Metatext Component"
    
    User->>Editor: Select text
    User->>Editor: Click comment button
    Editor->>Content: Apply comment markup to selection
    Editor->>MetaText: Show comment box
    User->>MetaText: Enter comment text
    MetaText->>Editor: Save comment
    Editor->>Content: Update content with comment data
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:694-737](), [app/components/common/uielements/richtexteditor/richtexteditor.js:914-923]()

### Find and Replace

The editor includes a powerful find and replace system that allows:

- Finding text with case sensitivity and whole word options
- Navigating between matches
- Replacing individual matches or all matches
- Keyboard shortcuts for frequent operations

The find and replace functionality is implemented using a custom search algorithm that works with the HTML content while preserving formatting.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:373-383](), [app/components/common/uielements/richtexteditor/richtexteditor.html:259-322]()

### Undo/Redo System

The editor uses the Chronicle library to implement undo/redo functionality, which tracks changes to the content and allows reverting or reapplying them.

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Rich Text Editor"
    participant Chronicle as "Chronicle Library"
    participant Content as "Content Model"
    
    User->>Editor: Edit text
    Editor->>Content: Update content
    Editor->>Chronicle: Record change
    
    User->>Editor: Press Ctrl+Z
    Editor->>Chronicle: Request undo
    Chronicle->>Content: Revert to previous state
    Editor->>User: Show updated content
    
    User->>Editor: Press Ctrl+Y
    Editor->>Chronicle: Request redo
    Chronicle->>Content: Apply previously undone change
    Editor->>User: Show updated content
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:139](), [app/components/common/uielements/richtexteditor/richtexteditor.js:925-937]()

### Image and Link Integration

The editor supports inserting and managing:

- **Links**: URLs that can be clicked to open in an external browser
- **Images**: Inline images with configurable properties

These features are implemented using modal dialogs for configuring links and images, with special handling for image selection from the file system through Electron.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:703-705](), [app/components/common/uielements/richtexteditor/richtexteditor.js:692-697]()

### Word and Character Counting

The editor automatically counts words and characters in the content, updating the counts as the user types. This feature is particularly useful for writers tracking their progress.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:145]()

## Implementation Details

### Content Handling

The Rich Text Editor manages content as HTML, which allows it to preserve formatting while providing a rich editing experience. The content is bound to the model and updated in real-time as the user types.

```mermaid
flowchart TD
    subgraph "Content Flow"
        A["User edits in contenteditable div"]
        B["DOM events captured"]
        C["Content extracted from DOM"]
        D["Angular model updated"]
        E["External components notified"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:133-137]()

### Styling System

The editor supports various styling options for the text, including:

- Different font families and sizes
- Line spacing options
- Paragraph spacing options
- Text indentation

These styles are applied using CSS classes on the contenteditable div, which are configured through the `RichTextEditorPreferencesService`.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:66-69](), [app/css/bibisco.css:1447-1626]()

### Keyboard Shortcuts

The editor implements numerous keyboard shortcuts for improved user productivity, using the hotkeys service to bind key combinations to editor functions.

| Operation | Shortcut (Windows) | Shortcut (Mac) |
|-----------|-------------------|----------------|
| Undo | Ctrl+Z | Command+Z |
| Redo | Ctrl+Y | Command+Y |
| Bold | Ctrl+B | Command+B |
| Italic | Ctrl+I | Command+I |
| Underline | Ctrl+U | Command+U |
| Find | Ctrl+F | Command+F |
| Full Screen | F11 | Command+L |
| Left Align | Ctrl+Shift+L | Command+Shift+L |
| Center Align | Ctrl+Shift+C | Command+Shift+C |
| Right Align | Ctrl+Shift+R | Command+Shift+R |
| Justify | Ctrl+Shift+J | Command+Shift+J |
| Add Link | Ctrl+K | Command+K |
| Comments | Ctrl+Shift+O | Command+Shift+O |
| Notes | Ctrl+N | Command+N |

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:455-785]()

### Selection and Formatting State

The editor tracks the current state of text formatting by checking the selection and using the browser's `queryCommandState` API. This allows it to update the toolbar buttons to reflect the formatting of the currently selected text.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:787-911]()

### Event Handling

The editor uses various event listeners to respond to user interactions:

- **Keyup/Keydown**: To capture keyboard input and shortcuts
- **Click**: To handle clicks on elements like links and comments
- **Mouseup**: To update the formatting state when the selection changes
- **Paste**: To handle pasting content, including "paste without formatting" option

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:254-297]()

## Integration with the Application

The Rich Text Editor is used throughout the bibisco application for various text editing needs. It communicates with other components using Angular's event system and service integration.

```mermaid
flowchart TD
    RTE["Rich Text Editor"]
    
    subgraph "Services Used"
        BPS["BibiscoPropertiesService"]
        RTEPS["RichTextEditorPreferencesService"]
        WCS["WordCharacterCountService"]
        IS["ImageService"]
        FS["FullScreenService"]
        PS["ProjectService"]
        SS["SearchService"]
        SECHECK["SupporterEditionChecker"]
    end
    
    subgraph "Events"
        CONTENT_SAVED["CONTENT_SAVED"]
        OPEN_POPUP_BOX["OPEN_POPUP_BOX"]
        CLOSE_POPUP_BOX["CLOSE_POPUP_BOX"]
        PE_SELECTED["PROJECT_EXPLORER_SELECTED_ITEM"]
        TOGGLE_PE["TOGGLE_PROJECT_EXPLORER"]
        FULLSCREEN["BACK_FROM_FULL_SCREEN_VIEW"]
    end
    
    RTE --> BPS
    RTE --> RTEPS
    RTE --> WCS
    RTE --> IS
    RTE --> FS
    RTE --> PS
    RTE --> SS
    RTE --> SECHECK
    
    RTE --> CONTENT_SAVED
    OPEN_POPUP_BOX --> RTE
    CLOSE_POPUP_BOX --> RTE
    PE_SELECTED --> RTE
    TOGGLE_PE --> RTE
    FULLSCREEN --> RTE
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:37-40](), [app/components/common/uielements/richtexteditor/richtexteditor.js:158-178](), [app/components/common/uielements/richtexteditor/richtexteditor.js:406-420]()

### Supporter Edition Features

Some features of the Rich Text Editor are available only in the "Supporter Edition" of bibisco. These include:

- Image insertion and management
- Links
- Subscript and superscript
- Small text
- Full-screen mode
- Comments and notes

The editor checks for Supporter Edition status using the `SupporterEditionChecker` service before enabling these features.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:1061-1064](), [app/components/common/uielements/richtexteditor/richtexteditor.html:163-169]()

## Customization and Extension

### Font and Style Preferences

The Rich Text Editor can be customized with different fonts, font sizes, line spacing, and paragraph spacing options. These preferences are managed by the `RichTextEditorPreferencesService` and applied as CSS classes.

| Font Family | Size Options | Line Spacing | Paragraph Spacing |
|-------------|--------------|-------------|-------------------|
| Arial | Small, Medium, Big | 1.0, 1.3, 1.4, 1.5, 2.0 | None, Small, Medium, Large, Double |
| Courier | Small, Medium, Big | | |
| Times | Small, Medium, Big | | |
| Georgia | Small, Medium, Big | | |
| Garamond | Small, Medium, Big | | |
| Baskerville | Small, Medium, Big | | |
| Palatino | Small, Medium, Big | | |

Sources: [app/css/bibisco.css:1447-1598]()

### Settings Dialog

The editor provides a settings dialog accessible from the toolbar, allowing users to customize their editing experience. These settings are stored and retrieved using the `RichTextEditorPreferencesService`.

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js:66-72]()

## Conclusion

The Rich Text Editor is a fundamental component of bibisco, providing powerful text editing capabilities throughout the application. Its extensive feature set, keyboard shortcuts, and customization options make it well-suited for novel writing and other creative writing tasks. The editor's implementation balances functionality with performance, using browser capabilities where possible and implementing custom solutions where needed.

For information about how the Rich Text Editor integrates with specific features like chapters or scenes, refer to the corresponding documentation pages for those features.

---

# Page: Navigation and Menu System

# Navigation and Menu System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/analysis/analysis.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/menu/menu.html
- bibisco/app/components/menu/menu.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html

</details>



This document describes the navigation and menu system in bibisco, including the menu component, breadcrumb navigation, routing mechanisms, and how these components interact to facilitate user navigation throughout the application. For information about the Rich Text Editor UI specifically, see [Rich Text Editor](#3.1).

## 1. Navigation Architecture Overview

The navigation system in bibisco consists of four primary components that work together to provide a consistent navigation experience:

1. **Side Menu** - A hierarchical tree-view in the left sidebar
2. **Breadcrumb Navigation** - Context-aware path indicators at the top of content areas
3. **Routing System** - Angular-based routing for page transitions
4. **Navigation Service** - Manages navigation state and related logic

```mermaid
flowchart TD
    User([User])
    
    subgraph "Navigation System"
        Menu["Side Menu\n(TreeView)"]
        Breadcrumb["Breadcrumb\nNavigation"]
        Router["Angular Router"]
        NavService["NavigationService"]
    end
    
    subgraph "Components"
        ContentView["Component Views"]
        ProjectExplorer["Project Explorer"]
    end
    
    User --> Menu
    User --> Breadcrumb
    Menu --> Router
    Breadcrumb --> Router
    Router --> ContentView
    NavService --> Menu
    NavService --> Breadcrumb
    NavService --> Router
    NavService --> ProjectExplorer
    ContentView -.-> NavService
```

Sources:
- [bibisco/app/index.html:306-310]()
- [bibisco/app/services/NavigationService.js]()
- [bibisco/app/components/menu/menu.js:1-339]()
- [bibisco/app/app.module.js:198-622]()

## 2. Side Menu Component

The side menu provides the primary navigation method for accessing different sections of the application. It's implemented as a tree structure and is displayed in the left sidebar.

### 2.1 Menu Structure and Rendering

The menu is rendered using a hierarchical tree view component with nodes that can be expanded and collapsed. The sidebar is fixed to the left side of the application with a width of 240px.

```mermaid
flowchart TD
    subgraph "menu.html"
        SidebarContainer["sidebar-container"]
        MenuContainer["menu-container"]
        TreeView["tree-view"]
        MenuCESection["menu-ce-section\n(Community Edition)"]
        Brand["brand (logo)"]
    end
    
    SidebarContainer --> MenuContainer
    SidebarContainer --> MenuCESection
    SidebarContainer --> Brand
    MenuContainer --> TreeView
```

Sources:
- [bibisco/app/components/menu/menu.html:1-20]()
- [bibisco/app/css/bibisco.css:1259-1306]()

### 2.2 Menu Component Implementation

The menu component is managed by the `MenuController` which handles dynamic menu updates through a set of event listeners.

```mermaid
flowchart TD
    subgraph "MenuController"
        Init["$onInit()"]
        LoadMenu["loadMenu()"]
        UpdateMenu["updateMenu()"]
        GetNode["getNode()"]
        FindNode["findNode()"]
    end
    
    subgraph "Events"
        InsertElement["INSERT_ELEMENT"]
        UpdateElement["UPDATE_ELEMENT"]
        MoveElement["MOVE_ELEMENT"]
        DeleteElement["DELETE_ELEMENT"]
        ShowPage["SHOW_PAGE"]
    end
    
    subgraph "Services"
        MenuService["MenuService.getMenu()"]
    end
    
    Events --> Init
    Init --> LoadMenu
    Events --> UpdateMenu
    LoadMenu --> MenuService
    UpdateMenu --> GetNode
    UpdateMenu --> FindNode
    GetNode --> FindNode
```

When changes occur to project elements (like adding, updating, or deleting characters, locations, etc.), the menu dynamically updates to reflect these changes without requiring a full reload.

Sources:
- [bibisco/app/components/menu/menu.js:15-339]()

### 2.3 Community Edition Section

For users of the Community Edition, the menu includes an additional section at the bottom that displays trial status information and a download button for the Supporter Edition.

Sources:
- [bibisco/app/components/menu/menu.html:3-16]()
- [bibisco/app/components/menu/menu.js:185-201]()

## 3. Breadcrumb Navigation

The breadcrumb component displays the current location path and provides quick navigation to parent pages. It's especially useful for deep hierarchies like navigating chapters, scenes, and character details.

```mermaid
flowchart LR
    subgraph "Breadcrumb Component"
        BreadcrumbHTML["breadcrumb.html"]
        BreadcrumbJS["breadcrumb.js"]
    end
    
    subgraph "CSS Styling"
        BreadcrumbCSS["bibisco.css\n(styles for breadcrumb)"]
    end
    
    BreadcrumbHTML --- BreadcrumbJS
    BreadcrumbHTML --- BreadcrumbCSS
```

Breadcrumbs provide context to the user with the following features:
- Path truncation for long titles
- Responsive design adjusting text length based on screen size
- Clickable links to navigate back up the hierarchy

Sources:
- [bibisco/app/components/common/uielements/breadcrumb/breadcrumb.js]()
- [bibisco/app/css/bibisco.css:695-723]()

## 4. Routing System

Bibisco uses Angular's routing system to handle navigation between different views. The routing configuration is extensive, covering all aspects of the application functionality.

### 4.1 Route Configuration

Routes are defined in the app module configuration and mapped to specific component templates.

```mermaid
flowchart TD
    routeProvider["$routeProvider"]
    
    subgraph "Route Definitions"
        project["/projecthome"]
        chapters["/chapters"]
        characters["/characters"]
        locations["/locations"]
        settings["/settings"]
        analysis["/analysis"]
    end
    
    subgraph "Component Templates"
        projectTemplate["<projecthome>"]
        chaptersTemplate["<chapters>"]
        charactersTemplate["<characters>"]
        locationsTemplate["<locations>"]
        settingsTemplate["<settings>"]
        analysisTemplate["<analysis>"]
    end
    
    routeProvider --> project
    routeProvider --> chapters
    routeProvider --> characters
    routeProvider --> locations
    routeProvider --> settings
    routeProvider --> analysis
    
    project --> projectTemplate
    chapters --> chaptersTemplate
    characters --> charactersTemplate
    locations --> locationsTemplate
    settings --> settingsTemplate
    analysis --> analysisTemplate
```

Sources:
- [bibisco/app/app.module.js:198-622]()

### 4.2 Route Processing

The application monitors route changes and updates the UI state accordingly:

```mermaid
sequenceDiagram
    participant User
    participant Router as "Angular Router"
    participant EventSystem as "$rootScope Events"
    participant Components
    
    User->>Router: Navigate to path
    Router->>EventSystem: $locationChangeSuccess event
    EventSystem->>Components: Update actualPath/previousPath
    EventSystem->>Components: Toggle projectexplorer
    Components->>User: Render new view
```

The `$locationChangeSuccess` event processing is central to tracking navigation state:

```javascript
$rootScope.$on('$locationChangeSuccess', 
  function (event, newUrl, oldUrl) {
    $rootScope.actualPath = newUrl.split('!')[1];
    if (NavigationService.getProjectExplorerCacheEntry($rootScope.actualPath)) {
      $rootScope.showprojectexplorer = true;
    } else {
      $rootScope.showprojectexplorer = false;
    }
    if (oldUrl) {
      $rootScope.previousPath = oldUrl.split('!')[1];
    }
  });
```

Sources:
- [bibisco/app/app.module.js:152-163]()

## 5. Navigation Service

The `NavigationService` provides centralized navigation logic and state management. It facilitates various navigation operations including:

1. Path tracking and history management
2. Project explorer visibility control
3. Cursor position caching for editor views

```mermaid
flowchart TD
    subgraph "NavigationService"
        getProjectExplorerCacheEntry["getProjectExplorerCacheEntry()"]
        navigateToPath["navigateToPath()"]
        storeState["storeState()"]
        retrieveState["retrieveState()"]
    end
    
    subgraph "State Storage"
        cursorPositionCache["$rootScope.cursorPositionCache"]
        projectExplorerCache["$rootScope.projectExplorerCache"]
        actualPath["$rootScope.actualPath"]
        previousPath["$rootScope.previousPath"]
    end
    
    NavigationService --> State
    getProjectExplorerCacheEntry --> projectExplorerCache
    navigateToPath --> actualPath
    storeState --> cursorPositionCache
    retrieveState --> cursorPositionCache
```

Sources:
- [bibisco/app/services/NavigationService.js]()
- [bibisco/app/app.module.js:103-128]()

## 6. Rich Text Editor Navigation

The Rich Text Editor includes its own navigation controls for moving between elements (like scenes or chapters) and supports keyboard shortcuts for navigation.

### 6.1 Sibling Element Navigation

At the bottom of the editor, a navigator component allows users to move between sibling elements (like adjacent scenes or chapters):

```mermaid
flowchart LR
    subgraph "siblingelementsnavigator"
        PreviousButton["Previous Element Button"]
        NextButton["Next Element Button"]
    end
    
    subgraph "RichTextEditor"
        EditorContent["Editor Content Area"]
        NavigationControls["Navigation Controls"]
    end
    
    RichTextEditor --> EditorContent
    RichTextEditor --> NavigationControls
    NavigationControls --> siblingelementsnavigator
    siblingelementsnavigator --> PreviousButton
    siblingelementsnavigator --> NextButton
```

This is implemented in the RichTextEditor component template:

```html
<siblingelementsnavigator ng-if="$ctrl.previouselementlink || $ctrl.nextelementlink"
  editmode="true"
  previouselementlabel="{{$ctrl.previouselementlabel}}"
  previouselementlink="$ctrl.previouselementlink"
  previouselementtooltip="{{$ctrl.previouselementtooltip}}"
  nextelementlabel="{{$ctrl.nextelementlabel}}"
  nextelementlink="$ctrl.nextelementlink"
  nextelementtooltip="{{$ctrl.nextelementtooltip}}">
</siblingelementsnavigator>
```

Sources:
- [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html:347-356]()

### 6.2 Editor Keyboard Shortcuts

The Rich Text Editor implements numerous keyboard shortcuts for navigation and editing, including:

```mermaid
flowchart TD
    subgraph "Navigation Shortcuts"
        FullScreen["F11 / CMD+L\nToggle Fullscreen"]
        FindReplace["CTRL+F / CMD+F\nFind/Replace"]
        NextMatch["ALT+DOWN\nNext Match"]
        PrevMatch["ALT+UP\nPrevious Match"]
        NextComment["CTRL+ALT+DOWN\nNext Comment"]
        PrevComment["CTRL+ALT+UP\nPrevious Comment"]
        NextNote["CTRL+SHIFT+ALT+DOWN\nNext Note"]
        PrevNote["CTRL+SHIFT+ALT+UP\nPrevious Note"]
    end
    
    subgraph "Editor Controls"
        HotkeysService["hotkeys.bindTo($scope)"]
        ShortcutHandlers["Shortcut Handler Methods"]
    end
    
    HotkeysService --> NavigationShortcuts
    NavigationShortcuts --> ShortcutHandlers
```

These shortcuts are implemented through Angular's hotkeys service:

```javascript
hotkeys.bindTo($scope)
  // Navigation shortcuts
  .add({
    combo: ['f11', 'command+l'],
    description: 'fullscreen',
    allowIn: ['INPUT', 'SELECT', 'TEXTAREA'],
    callback: function () {
      self.fullscreen();
    }
  })
  .add({
    combo: ['ctrl+f', 'command+f'],
    description: 'find',
    allowIn: ['INPUT', 'SELECT', 'TEXTAREA'],
    callback: function () {
      event.preventDefault();
      self.toggleFindReplaceToolbar();
    }
  })
  // ... more shortcuts
```

Sources:
- [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js:455-785]()

## 7. Project Explorer Integration

The Project Explorer is a special navigation component that can be toggled to provide context information about the current element being viewed.

```mermaid
flowchart TD
    subgraph "Project Explorer Control"
        ToggleEvent["TOGGLE_PROJECT_EXPLORER Event"]
        ShowProjectExplorer["$rootScope.showprojectexplorer"]
        ProjectExplorerCache["$rootScope.projectExplorerCache"]
    end
    
    subgraph "Navigation"
        LocationChange["$locationChangeSuccess"]
        NavService["NavigationService.getProjectExplorerCacheEntry()"]
    end
    
    LocationChange --> NavService
    NavService --> ShowProjectExplorer
    ToggleEvent --> ShowProjectExplorer
    NavService --> ProjectExplorerCache
```

The Project Explorer visibility is controlled by:
1. The path-based logic in `$locationChangeSuccess` event
2. Manual toggling through the `TOGGLE_PROJECT_EXPLORER` event

Sources:
- [bibisco/app/app.module.js:152-163]()
- [bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js:164-169]()

## 8. Page Layout and UI Integration

The overall page layout places the navigation components in a specific arrangement to create a consistent user experience:

```mermaid
flowchart TD
    subgraph "Main Page Layout"
        SideMenu["Side Menu (270px width)"]
        ContentArea["Content Area (95% width)"]
    end
    
    subgraph "Content Area Components"
        Breadcrumb["Breadcrumb Navigation"]
        PageHeader["Page Header"]
        MainContent["Main Content"]
        FooterControls["Footer Controls"]
    end
    
    MainPage --> SideMenu
    MainPage --> ContentArea
    ContentArea --> Breadcrumb
    ContentArea --> PageHeader
    ContentArea --> MainContent
    ContentArea --> FooterControls
```

This layout is implemented in the main index.html:

```html
<body ng-keydown="keydown($event)" ng-keyup="keyup($event)" tabindex="0">
  <menu></menu>
  <div style="margin-left: 270px; height: 100%;">
    <div ng-view style="width: 95%; height: 100%;"></div>
  </div>
</body>
```

Each content view typically includes breadcrumb, header, content and footer sections structured with specific CSS classes that maintain consistent spacing and scrolling behavior.

Sources:
- [bibisco/app/index.html:306-310]()
- [bibisco/app/css/bibisco.css:105-151]()

## Summary

The Navigation and Menu System in bibisco provides a comprehensive framework for users to navigate through the application. The system uses Angular's routing and event mechanisms to coordinate between different navigation components, creating a seamless experience for users as they work with various aspects of their novel writing projects.

The side menu provides high-level navigation, breadcrumbs offer contextual path information, and specialized navigation controls in components like the Rich Text Editor enable efficient workflows. All these elements are integrated through the Angular framework and the NavigationService to maintain navigation state across the application.

---

# Page: Common UI Elements

# Common UI Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/common/forms/revision-select/revision-select.js
- bibisco/app/components/common/uielements/card-grid/card-grid.html
- bibisco/app/components/common/uielements/card-grid/card-grid.js
- bibisco/app/components/common/uielements/card/card.html
- bibisco/app/components/common/uielements/card/card.js
- bibisco/app/components/common/uielements/detail-content/detail-content.html
- bibisco/app/components/common/uielements/detail-content/detail-content.js
- bibisco/app/components/common/uielements/detail-footer/detail-footer-top.html
- bibisco/app/components/common/uielements/detail-footer/detail-footer-top.js
- bibisco/app/components/common/uielements/detail-header/detail-header.html
- bibisco/app/components/common/uielements/detail-header/detail-header.js
- bibisco/app/components/common/uielements/page-header/page-header.html
- bibisco/app/components/common/uielements/page-header/page-header.js
- bibisco/app/components/common/uielements/task-status/task-status-selector.html
- bibisco/app/components/common/uielements/task-status/task-status-selector.js
- bibisco/app/directives/draganddrop.js

</details>



This document outlines the reusable UI components used throughout the bibisco application. These components provide consistent visual styling and behavior across the application, enhancing user experience and improving code maintainability. For information about the rich text editor specifically, see [Rich Text Editor](#3.1). For navigation patterns, see [Navigation and Menu System](#3.2).

## Component Overview

Bibisco employs a set of standardized UI components that create a consistent interface across the application. These components are organized hierarchically and can be composed to build various screens and features.

```mermaid
graph TD
    A["Common UI Components"] --> B["pageheader"]
    A --> C["cardgrid"] 
    A --> D["detailcontent"]
    A --> E["card"]
    A --> F["taskstatusselector"]
    
    B --> B1["title/subtitle"]
    B --> B2["image handling"]
    B --> B3["tags display"]
    B --> B4["task status"]
    B --> B5["word counters"]
    
    C --> C1["pageheader"]
    C --> C2["empty states"]
    C --> C3["card components"]
    C --> C4["pagefooter"]
    
    D --> D1["detailheader"]
    D --> D2["content display/edit"]
    D --> D3["empty state"]
    
    E --> E1["image/icon"]
    E --> E2["title/text"]
    E --> E3["tags"]
    E --> E4["status"]
    E --> E5["drag and drop"]
    
    F --> F1["done status"]
    F --> F2["tocomplete status"]
    F --> F3["todo status"]
```

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()
- [bibisco/app/components/common/uielements/card-grid/card-grid.html:1-50]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()
- [bibisco/app/components/common/uielements/card/card.html:1-48]()
- [bibisco/app/components/common/uielements/task-status/task-status-selector.html:1-54]()

## Detail Content Component

The `detailcontent` component is one of the central UI elements used throughout bibisco. It provides a consistent structure for displaying and editing rich text content, with different modes depending on the state.

```mermaid
graph TD
    A["detailcontent component"] --> B["View Mode (editmode=false)"]
    A --> C["Edit Mode (editmode=true)"]
    A --> D["Empty State"]
    
    B --> B1["richtextviewer"]
    B1 --> B1_1["content display"]
    B1 --> B1_2["navigation links"]
    
    C --> C1["richtexteditor"]
    C1 --> C1_1["content editing"]
    C1 --> C1_2["autosave functionality"]
    C1 --> C1_3["word counting"]
    
    D --> D1["jumbotronbutton"]
    D1 --> D1_1["empty section message"]
    D1 --> D1_2["get started button"]
```

Sources:
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.js:1-77]()

### Properties

The `detailcontent` component accepts the following key properties:

| Property | Type | Description |
|----------|------|-------------|
| `autosaveenabled` | Boolean | Controls whether automatic saving is enabled during editing |
| `characters` | Number | The character count of the content |
| `content` | String | The HTML content to display or edit |
| `disableemptymessage` | Boolean | When true, hides the empty state message |
| `editfunction` | Function | Function to call when switching to edit mode |
| `editmode` | Boolean | Controls whether the component is in edit or view mode |
| `headersubtitle` | String | Optional subtitle for the header |
| `words` | Number | The word count of the content |
| `todaywords` | Number | Words written today (for tracking progress) |
| `totalwords` | Number | Total words in the project |
| `previouselementlink`/`nextelementlink` | Function | Functions for navigation between elements |

### States and Behavior

The component has three main states:

1. **View Mode**: Displays content through the `richtextviewer` component when `editmode` is false and content exists
2. **Edit Mode**: Shows the `richtexteditor` component when `editmode` is true
3. **Empty State**: Displays a jumbotron button with a "Get Started" prompt when there's no content

The component automatically determines if content is empty by checking both the character count and whether the content contains images.

```javascript
self.emptyContent = !(self.characters > 0 || ImageService.textContainsImages(self.content));
```

## Card Grid Component

The `cardgrid` component provides a flexible way to display collections of items in a grid layout. It's used extensively throughout bibisco for displaying lists of characters, chapters, locations, and other novel elements.

```mermaid
graph TD
    A["cardgrid component"] --> B["pageheader"]
    A --> C["Empty List State"]
    A --> D["Empty Group State"]
    A --> E["Card Display"]
    A --> F["pagefooter"]
    
    B --> B1["headertitle/subtitle"]
    B --> B2["group filter"]
    B --> B3["words goal counter"]
    
    C --> C1["jumbotronbutton"]
    C1 --> C1_1["emptylisttext"]
    C1 --> C1_2["emptylistbutton"]
    
    D --> D1["jumbotronbutton"]
    D1 --> D1_1["emptyselectedgrouptext"]
    
    E --> E1["card components"]
    E1 --> E2["card attributes"]
    E2 --> E2_1["image/icon"]
    E2 --> E2_2["title/text"]
    E2 --> E2_3["tags/status"]
    E2 --> E2_4["drag and drop"]
    
    F --> F1["button controls"]
    F --> F2["tips display"]
```

Sources:
- [bibisco/app/components/common/uielements/card-grid/card-grid.html:1-50]()
- [bibisco/app/components/common/uielements/card-grid/card-grid.js:1-67]()

### Properties

The `cardgrid` component accepts the following key properties:

| Property | Type | Description |
|----------|------|-------------|
| `carddimension` | String | Controls the size of cards ('small', 'medium', 'large') |
| `dndenabled` | Boolean | Enables drag and drop functionality for cards |
| `dropfunction` | Function | Function called when a card is dropped onto another |
| `emptylisttext` | String | Text to display when the list is empty |
| `emptylistbuttonlabel` | String | Label for the button shown in empty state |
| `emptylistbuttonfunction` | Function | Function called when empty state button is clicked |
| `emptyselectedgrouptext` | String | Text shown when filtered group has no items |
| `family` | String | Identifies the type of cards being displayed |
| `hastext` | Boolean | Controls whether cards display description text |
| `items` | Array | The collection of items to display as cards |
| `pageheaderbuttonfunction` | Function | Function for the header action button |
| `selectfunction` | Function | Function called when a card is selected |
| `showgroupfilter` | Boolean | Controls whether group filtering is available |

### States and Behavior

The card grid has several possible states:

1. **Normal Display**: Shows cards for all items when items exist
2. **Empty List**: Shows a jumbotron with call-to-action when no items exist
3. **Empty Filtered Group**: Shows a message when the current group filter returns no items

The component also manages scrolling behavior based on whether a header subtitle is present:

```javascript
if (self.pageheadersubtitle && self.scrollable) {
  self.cardgriditemsboxcontainerclass = 'scrollable-box-full-height-page-with-header-subtitle';
} else if (!self.pageheadersubtitle && self.scrollable){
  self.cardgriditemsboxcontainerclass = 'scrollable-box-full-height-page-with-header';
}
```

## Card Component

The `card` component represents individual items in a card grid, providing a consistent way to display and interact with data items.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `cardid` | String/Number | Unique identifier for the card |
| `cardtitle` | String | Title displayed on the card |
| `characters` | Number | Character count for content tracking |
| `dimension` | String | Size of the card ('small', 'medium', 'large') |
| `dndenabled` | Boolean | Enables drag and drop functionality |
| `family` | String | Type category of the card |
| `hastext` | Boolean | Controls whether description text is shown |
| `image` | String | Path to image displayed on the card |
| `noimageicon` | String | Icon to show when no image is available |
| `status` | String | Task status ('done', 'tocomplete', 'todo') |
| `tags` | Array | Tags associated with the item |
| `text` | String | Description text |
| `words` | Number | Word count for content tracking |

Sources:
- [bibisco/app/components/common/uielements/card/card.html:1-48]()
- [bibisco/app/components/common/uielements/card/card.js:1-50]()

### Drag and Drop Functionality

Cards support drag and drop functionality for reordering items. This is implemented through custom directives:

```mermaid
graph LR
    A["card element"] --> B["draggable directive"]
    A --> C["droppable directive"]
    
    B --> D["dragstart event"]
    D --> D1["set data transfer"]
    D --> D2["add drag class"]
    
    C --> E["dragover event"]
    C --> F["dragenter event"]
    C --> G["dragleave event"]
    C --> H["drop event"]
    
    H --> H1["check family match"]
    H1 --> H2["execute dropfunction"]
```

Sources:
- [bibisco/app/directives/draganddrop.js:1-111]()

The drag and drop functionality is implemented through the following flow:
1. The `draggable` directive handles the initial drag operation
2. The `droppable` directive handles receiving dropped items
3. When a card is dropped, the system verifies the cards belong to the same family
4. If valid, the `dropfunction` is called with the source and destination IDs

## Page Header Component

The `pageheader` component provides a consistent header across all screens in the application.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `characters` | Number | Character count to display |
| `dblclickfunction` | Function | Function to call on title double-click |
| `headertitle` | String | Main title text |
| `headersubtitle` | String | Optional subtitle text |
| `image` | String | Path to profile/header image |
| `imageenabled` | Boolean | Controls whether images can be displayed |
| `noimageicon` | String | Icon to show when no image is available |
| `showgroupfilter` | Boolean | Controls group filter visibility |
| `showwordsgoalcounter` | Boolean | Controls word goal counter visibility |
| `subheader` | Boolean | If true, renders as a subheader |
| `tags` | Array | Tags to display in the header |
| `taskstatus` | String | Task status to display ('done', 'tocomplete', 'todo') |
| `words` | Number | Word count to display |

Sources:
- [bibisco/app/components/common/uielements/page-header/page-header.html:1-54]()
- [bibisco/app/components/common/uielements/page-header/page-header.js:1-123]()

The page header adapts its layout based on the components it contains:

```javascript
self.calculateStatusAndButtonsSpace = function() {
  let statusandbuttonsspace = 0;
  if (self.imageenabled) {
    statusandbuttonsspace += 115;
  }
  if (self.taskstatus) {
    if (self.taskstatusreadonly) {
      statusandbuttonsspace += 50;
    } else {
      statusandbuttonsspace += 220;
    }
  }
  // Additional calculations for words, goal counter, group filter
  return statusandbuttonsspace; 
};
```

## Task Status Selector Component

The `taskstatusselector` component provides a consistent way to display and manage task statuses throughout the application.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `changefunction` | Function | Function called when status changes |
| `readonly` | Boolean | If true, status is display-only and not editable |
| `status` | String | Current status ('done', 'tocomplete', 'todo') |

Sources:
- [bibisco/app/components/common/uielements/task-status/task-status-selector.html:1-54]()
- [bibisco/app/components/common/uielements/task-status/task-status-selector.js:1-39]()

### Visual Representation

The component provides both interactive and read-only modes:

- **Interactive Mode**: Displays a button group with options for all three statuses
- **Read-Only Mode**: Displays the current status as a colored label

Status values are color-coded consistently:
- `done`: Green (success)
- `tocomplete`: Yellow (warning)
- `todo`: Red (danger)

## Revision Select Component

The `revisionselect` component enables management of content revisions, providing functionality to create, delete, and switch between revisions.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `autosaveenabled` | Boolean | Controls whether autosave is enabled |
| `editmode` | Boolean | Current edit mode status |
| `revisionactive` | Number | Index of the currently active revision |
| `revisioncount` | Number | Total number of revisions |
| `revisionenabled` | Boolean | Controls whether revision functionality is enabled |
| `revisionfunction` | Function | Function called for revision operations |
| `savefunction` | Function | Function called to save content |

Sources:
- [bibisco/app/components/common/forms/revision-select/revision-select.js:1-189]()

### Revision Operations

The component supports several operations:

1. **Switching Revisions**: Selecting a different revision to view/edit
2. **Creating New Revisions**: Either from the current revision or from scratch
3. **Deleting Revisions**: Removing a revision (not available if only one exists)

When switching revisions with unsaved changes, the component either:
- Automatically saves content if `autosaveenabled` is true
- Prompts for confirmation if `autosaveenabled` is false

## Detail Footer Component

The `detailfootertop` component displays metadata about the content being edited or viewed.

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `autosaveenabled` | Boolean | Current autosave status |
| `characters` | Number | Character count |
| `content` | String | Content text |
| `editmode` | Boolean | Current edit mode |
| `lastsave` | Date | Timestamp of last save |
| `todaywords` | Number | Words written today |
| `totalwords` | Number | Total project words |
| `words` | Number | Word count of current content |
| `wordscharactersenabled` | Boolean | Controls whether word/character counts are displayed |
| `wordsgoal` | Number | Total word count goal |
| `wordsperdaygoal` | Number | Daily word count goal |

Sources:
- [bibisco/app/components/common/uielements/detail-footer/detail-footer-top.html:1-36]()
- [bibisco/app/components/common/uielements/detail-footer/detail-footer-top.js:1-44]()

The component displays:
1. **Autosave Status**: Indicator showing whether autosave is enabled
2. **Last Save Time**: Timestamp of when content was last saved
3. **Word/Character Count**: Current word and character counts
4. **Daily Progress**: Words written today vs. daily goal (if applicable)
5. **Total Progress**: Total words vs. project goal (if applicable)

## Common UI Patterns

Bibisco employs several recurring UI patterns using these components:

### Card Grid Pattern

Used for displaying collections (characters, locations, etc.)

```mermaid
graph TD
    A["Screen"] --> B["pageheader (title)"]
    A --> C["cardgrid"]
    C --> D["Empty State (if no items)"]
    C --> E["card (for each item)"]
    A --> F["pagefooter (with add button)"]
```

### Detail Pattern

Used for viewing and editing detailed content

```mermaid
graph TD
    A["Screen"] --> B["detailheader (with breadcrumb)"]
    A --> C["detailcontent"]
    C --> D["richtextviewer (view mode)"]
    C --> E["richtexteditor (edit mode)"]
    C --> F["Empty State (if no content)"]
    A --> G["pagefooter (with controls)"]
```

Sources:
- [bibisco/app/components/common/uielements/detail-header/detail-header.html:1-22]()
- [bibisco/app/components/common/uielements/detail-content/detail-content.html:1-48]()

## Conclusion

Bibisco's common UI elements form a cohesive system of components that maintain consistent styling and behavior throughout the application. These components handle common functionality like:

- Displaying and editing rich text content
- Managing collections of items with cards
- Tracking task statuses
- Providing navigation between related items
- Managing content revisions
- Displaying progress metrics

By leveraging these reusable components, bibisco maintains a consistent user experience while reducing code duplication and simplifying development.

---

# Page: Novel Management Features

# Novel Management Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/analysis/analysis-character-appearances.js
- bibisco/app/components/chapters/scene-tags.html
- bibisco/app/components/chapters/scene-tags.js
- bibisco/app/components/characters/main-character-detail.html
- bibisco/app/components/characters/main-character-detail.js
- bibisco/app/components/characters/main-character-info-without-question.js
- bibisco/app/services/ChapterService.js
- bibisco/app/services/CollectionUtilService.js
- bibisco/app/services/DatetimeService.js
- bibisco/app/services/MainCharacterService.js
- bibisco/app/services/SecondaryCharacterService.js

</details>



## Overview and Purpose

This document describes bibisco's novel management features, which enable writers to organize and develop the narrative structure of their novels. These features include chapter and scene management, character development and tracking, tagging and organization tools, and related analytics.

For information about the rich text editor used for content creation, see [Rich Text Editor](#3.1). For export functionality, see [Export Functionality](#5.4).

## Core Data Model

The novel management system in bibisco is built around a hierarchical data model that organizes content from the highest level (parts) down to the most detailed elements (scene revisions and tags).

### Novel Structure Hierarchy

```mermaid
graph TD
    A["Project"] --> B["Parts"]
    A --> CP["Prologue"]
    A --> CE["Epilogue"]
    
    B --> C["Chapters"]
    C --> D["Scenes"]
    D --> E["Scene Revisions"]
    E --> F1["Scene Content"]
    E --> F2["Scene Tags"]
    
    F2 --> G1["POV (Point of View)"]
    F2 --> G2["Characters"]
    F2 --> G3["Location"]
    F2 --> G4["Time"]
    F2 --> G5["Strands"]
    F2 --> G6["Objects"]
    
    style A stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F2 stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:16-1035](), [bibisco/app/components/chapters/scene-tags.js:16-367]()

## Chapter Management

Chapters are the main organizational units of a novel. In bibisco, chapters can be regular chapters within parts, or special chapters like prologues and epilogues.

### Chapter Types and Organization

- **Regular Chapters**: Numbered chapters that form the main content
- **Prologue**: Optional introductory chapter (position -1)
- **Epilogue**: Optional concluding chapter (position -2)
- **Parts**: Optional groupings of chapters

### Chapter Operations

```mermaid
graph TD
    A["ChapterService"] --> B["Insert Chapter"]
    A --> C["Update Chapter"]
    A --> D["Move Chapter"]
    A --> E["Remove Chapter"]
    A --> F["Get Chapters"]
    
    B --> B1["insert()"]
    B --> B2["insertPrologue()"]
    B --> B3["insertEpilogue()"]
    
    C --> C1["update()"]
    C --> C2["updateChapterStatusWordsCharactersWithoutCommit()"]
    
    D --> D1["move()"]
    D --> D2["moveToPart()"]
    
    F --> F1["getChapters()"]
    F --> F2["getChaptersWithPrologueAndEpilogue()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:24-548]()

### Parts Management

Parts provide a higher-level organizational structure for chapters. A novel can have multiple parts, each containing multiple chapters.

```mermaid
sequenceDiagram
    participant User
    participant ChapterService
    participant PartsCollection
    participant ChaptersCollection
    
    User->>ChapterService: Insert Part
    ChapterService->>PartsCollection: insertPart()
    PartsCollection-->>ChapterService: New Part
    
    User->>ChapterService: Move Chapter to Part
    ChapterService->>PartsCollection: Update Source Part
    ChapterService->>PartsCollection: Update Target Part
    ChapterService->>ChaptersCollection: Update Chapter Position
```

Sources: [bibisco/app/services/ChapterService.js:246-515]()

### Chapter Status Tracking

Chapters have a status that reflects the completion state of both the chapter's reason card and all its scenes:

- **todo**: All scenes and reason card are marked as "to do"
- **done**: All scenes and reason card are marked as "done"
- **tocomplete**: Mixed status (some done, some to do)

```javascript
// Status calculation logic
if (totalTodo === totalStatuses) {
  chapter.status = 'todo';
} else if (totalDone === totalStatuses) {
  chapter.status = 'done';
} else {
  chapter.status = 'tocomplete';
}
```

Sources: [bibisco/app/services/ChapterService.js:568-623]()

## Scene Management

Scenes are the building blocks of chapters. Each scene represents a distinct narrative unit, has its own content and metadata, and can be managed independently.

### Scene Structure and Revisions

A key feature of bibisco's scene management is the revision system, allowing writers to maintain multiple versions of each scene.

```mermaid
classDiagram
    class Scene {
        $loki: number
        chapterid: number
        position: number
        title: string
        revision: number
        revisions: SceneRevision[]
        status: string
        words: number
        characters: number
    }
    
    class SceneRevision {
        text: string
        povid: string
        povcharacterid: string
        locationid: number
        time: string
        timegregorian: boolean
        scenecharacters: string[]
        scenestrands: number[]
        sceneobjects: number[]
        words: number
        characters: number
    }
    
    Scene "1" --> "*" SceneRevision : contains
```

Sources: [bibisco/app/services/ChapterService.js:746-904](), [bibisco/app/components/chapters/scene-tags.js:22-366]()

### Scene Operations

```mermaid
graph TD
    A["ChapterService"] --> B["Scene Operations"]
    
    B --> C["insertScene()"]
    B --> D["updateScene()"]
    B --> E["removeScene()"]
    B --> F["moveScene()"]
    B --> G["moveSceneToAnotherChapter()"]
    
    B --> H["Revision Operations"]
    H --> I["insertSceneRevision()"]
    H --> J["changeSceneRevision()"]
    H --> K["deleteActualSceneRevision()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style H stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:763-951]()

## Scene Tagging System

The scene tagging system is a powerful feature that allows writers to associate metadata with scenes for better organization and analysis. Tags include POV, characters, locations, objects, time, and narrative strands.

### Scene Tags Interface

The scene tags interface allows writers to associate each scene with:

1. **Point of View (POV)**: First person on major character, first person on minor character, third person limited, third person omniscient, third person objective, or second person
2. **POV Character**: If using a POV type that requires a focal character
3. **Characters**: All characters appearing in the scene
4. **Location**: Where the scene takes place
5. **Objects**: Items relevant to the scene (Supporter Edition)
6. **Time**: When the scene takes place (date/time)
7. **Narrative Strands**: Story threads the scene belongs to

```mermaid
graph TD
    A["SceneTagsController"] --> B["Initialize Tags"]
    A --> C["Toggle Tag Functions"]
    A --> D["Save Tags"]
    
    B --> B1["initPointOfViews()"]
    B --> B2["initSceneCharacters()"]
    B --> B3["initLocations()"]
    B --> B4["initObjects()"]
    B --> B5["initStrands()"]
    
    C --> C1["togglePov()"]
    C --> C2["togglePovCharacter()"]
    C --> C3["toggleSceneCharacter()"]
    C --> C4["toggleLocation()"]
    C --> C5["toggleObject()"]
    C --> C6["toggleStrand()"]
    
    D --> D1["executeSave()"]
    D1 --> D2["ChapterService.updateScene()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/components/chapters/scene-tags.js:22-366](), [bibisco/app/components/chapters/scene-tags.html:1-174]()

### Tag Structure in Scene Revisions

Each scene revision stores the following tag information:

```javascript
scenerevision = {
  characters: 0,
  locationid: null,
  povid: null,
  povcharacterid: null,
  scenecharacters: [],    // Format: ['m_123', 's_456']
  sceneobjects: [],       // Format: [123, 456]
  scenestrands: [],       // Format: [123, 456]
  text: '',
  time: null,
  timegregorian: true,
  words: 0
};
```

Sources: [bibisco/app/services/ChapterService.js:792-827](), [bibisco/app/components/chapters/scene-tags.js:58-186]()

## Character Management

Characters are a fundamental element of any novel. Bibisco provides comprehensive tools for managing both main and secondary characters and tracking their appearances throughout the story.

### Character Types and Hierarchy

```mermaid
graph TD
    A["Characters"] --> B["Main Characters"]
    A --> C["Secondary Characters"]
    
    B --> B1["Personal Data"]
    B --> B2["Physionomy"]
    B --> B3["Behaviors"]
    B --> B4["Psychology"]
    B --> B5["Sociology"]
    B --> B6["Ideas/Passions"]
    B --> B7["Life Before Story"]
    B --> B8["Conflict"]
    B --> B9["Evolution"]
    B --> B10["Custom Info (Supporter Edition)"]
    B --> B11["Notes (Supporter Edition)"]
    
    C --> C1["Description"]
    C --> C2["Images"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [bibisco/app/components/characters/main-character-detail.html:1-166](), [bibisco/app/services/MainCharacterService.js:16-357]()

### Character Transformation

Bibisco supports transformation between main and secondary characters, preserving character data during the conversion:

```mermaid
sequenceDiagram
    participant User
    participant MainCharacterService
    participant SecondaryCharacterService
    participant ChapterService
    participant GroupService
    
    User->>MainCharacterService: transformIntoSecondary(id)
    MainCharacterService->>SecondaryCharacterService: insertWithoutCommit(character)
    MainCharacterService->>SecondaryCharacterService: Populate details
    MainCharacterService->>GroupService: Copy group memberships
    MainCharacterService->>ChapterService: Update scene references
    MainCharacterService->>MainCharacterService: Remove main character
    SecondaryCharacterService-->>User: Return new secondary character
    
    User->>SecondaryCharacterService: transformIntoMain(id)
    SecondaryCharacterService->>MainCharacterService: insertWithoutCommit(character)
    SecondaryCharacterService->>MainCharacterService: Populate details
    SecondaryCharacterService->>GroupService: Copy group memberships
    SecondaryCharacterService->>ChapterService: Update scene references
    SecondaryCharacterService->>SecondaryCharacterService: Remove secondary character
    MainCharacterService-->>User: Return new main character
```

Sources: [bibisco/app/services/MainCharacterService.js:280-337](), [bibisco/app/services/SecondaryCharacterService.js:127-178]()

### Character References in Scenes

Characters are referenced in scenes using a prefix system:

- Main characters: `m_<characterId>`
- Secondary characters: `s_<characterId>`

This system allows the application to distinguish between character types while maintaining a unified tagging interface.

```javascript
// Example of referencing main and secondary characters in a scene
for (let i = 0; i < mainCharacters.length; i++) {
  let itemid = 'm_' + mainCharacters[i].$loki;
  characters.push({
    id: itemid,
    name: mainCharacters[i].name,
    selected: isselected
  });
}

for (let i = 0; i < secondaryCharacters.length; i++) {
  let itemid = 's_' + secondaryCharacters[i].$loki;
  characters.push({
    id: itemid,
    name: secondaryCharacters[i].name,
    selected: isselected
  });
}
```

Sources: [bibisco/app/components/chapters/scene-tags.js:203-243]()

## Word Count Tracking

Bibisco provides comprehensive word counting features to help authors track their writing progress over time.

### Word Count Data Collection

The system tracks word counts at multiple levels:

- **Scene level**: Individual scene word counts
- **Chapter level**: Aggregated word counts from all scenes in a chapter
- **Novel level**: Total word count across all chapters
- **Daily tracking**: Word counts written per day

### Word Count Analysis

```mermaid
graph LR
    A["ChapterService"] --> B["Word Count Methods"]
    
    B --> C["getTotalWordsAndCharacters()"]
    B --> D["checkWordsWrittenInit()"]
    B --> E["getWordsWrittenLast30Days()"]
    B --> F["getWordsWrittenMonthAvg()"]
    B --> G["getWordsWrittenDayOfWeek()"]
    B --> H["updateWordsWrittenTodayWithoutCommit()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:73-230](), [bibisco/app/services/ChapterService.js:626-650]()

### Word Count Calculation Process

```mermaid
sequenceDiagram
    participant Scene
    participant Chapter
    participant ChapterService
    
    Scene->>Scene: Update content
    Scene->>Scene: Calculate word count
    Scene->>ChapterService: updateScene()
    ChapterService->>ChapterService: updateSceneWithoutCommit()
    ChapterService->>ChapterService: updateChapterStatusWordsCharactersWithoutCommit()
    ChapterService->>Chapter: Update total word count
    ChapterService->>ChapterService: updateWordsWrittenTodayWithoutCommit()
```

Sources: [bibisco/app/services/ChapterService.js:868-904](), [bibisco/app/services/ChapterService.js:568-650]()

## Group and Collection Management

Bibisco uses a collection-based data model with utilities for managing groups of elements (chapters, scenes, characters, etc.).

### Collection Utility Operations

```mermaid
graph TD
    A["CollectionUtilService"] --> B["Data Operations"]
    A --> C["CRUD Operations"]
    A --> D["Position Management"]
    
    B --> B1["getData()"]
    B --> B2["getDataSortedByPosition()"]
    B --> B3["getDataSortedByField()"]
    
    C --> C1["insert()"]
    C --> C2["update()"]
    C --> C3["remove()"]
    
    D --> D1["move()"]
    D --> D2["shiftUp()"]
    D --> D3["shiftDown()"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

Sources: [bibisco/app/services/CollectionUtilService.js:16-285]()

### Scene Groups and Chapter Groups

Scenes can be associated with groups through their tags (characters, locations, objects, strands). ChapterService provides methods to find all groups associated with a scene or chapter:

```mermaid
graph TD
    A["Scene Tags"] --> B["Character Groups"]
    A --> C["Location Groups"]
    A --> D["Object Groups"]
    A --> E["Strand Groups"]
    
    B --> F["getSceneGroups()"]
    C --> F
    D --> F
    E --> F
    
    F --> G["getChapterGroups()"]
    
    style A stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:953-1015]()

## Integration with Other Components

Novel management features integrate with other components of the bibisco system, providing a comprehensive writing environment.

### Core Dependencies and Interactions

```mermaid
graph TD
    A["Novel Management"] --> B["Chapter Service"]
    A --> C["Character Services"]
    A --> D["Location Service"]
    A --> E["Strand Service"]
    
    B --> F["Scene Tags"]
    B --> G["Scene Revisions"]
    B --> H["Word Count Tracking"]
    
    C --> I["Main Character Service"]
    C --> J["Secondary Character Service"]
    C --> K["Character Detail Components"]
    
    F --> L["Date/Time Service"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style F stroke-width:2px
```

Sources: [bibisco/app/services/ChapterService.js:16-1035](), [bibisco/app/components/chapters/scene-tags.js:22-366](), [bibisco/app/services/MainCharacterService.js:16-357](), [bibisco/app/services/DatetimeService.js:16-41]()

## Configuration and Properties

Novel management features can be configured through application settings:

| Property | Description | Default |
|----------|-------------|---------|
| autoSaveEnabled | Automatically save when navigating away | false |
| wordCountMode | Method used for counting words | Standard |
| lastScenetimeTag | Last time setting used in a scene | "" |

Sources: [bibisco/app/components/chapters/scene-tags.js:359-364](), [bibisco/app/services/ChapterService.js:916-918]()

## Summary

Bibisco's novel management features provide a comprehensive system for organizing, developing, and tracking a novel's structure, characters, and progress. The hierarchical organization of parts, chapters, and scenes, combined with the rich tagging system and character management tools, offers writers powerful ways to develop and visualize their stories.

These features are interconnected with other components of the application to provide a seamless writing experience, from initial planning to final draft tracking.

---

# Page: Chapter and Scene Management

# Chapter and Scene Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/architecture/architecture.html
- bibisco/app/components/architecture/architecture.js
- bibisco/app/components/chapters/chapter-detail.html
- bibisco/app/components/chapters/chapter-detail.js
- bibisco/app/components/chapters/chapter-info-detail.html
- bibisco/app/components/chapters/chapter-info-detail.js
- bibisco/app/components/chapters/chapters.html
- bibisco/app/components/chapters/chapters.js
- bibisco/app/components/chapters/scene-detail.html
- bibisco/app/components/chapters/scene-detail.js
- bibisco/app/components/chapters/scene-tags.html
- bibisco/app/components/chapters/scene-tags.js
- bibisco/app/components/characters/characters.html
- bibisco/app/components/common/forms/edit-save-back-buttonbar/edit-save-back-buttonbar.js
- bibisco/app/components/common/uielements/detail-footer/detail-footer.html
- bibisco/app/components/common/uielements/detail-footer/detail-footer.js
- bibisco/app/components/common/uielements/element-detail/element-detail.html
- bibisco/app/components/common/uielements/element-detail/element-detail.js
- bibisco/app/components/locations/locations.html
- bibisco/app/components/locations/locations.js
- bibisco/app/components/objects/objects.js
- bibisco/app/services/ChapterService.js
- bibisco/app/services/CollectionUtilService.js
- bibisco/app/services/LocationService.js

</details>



This page documents bibisco's chapter and scene management system, which is the core functionality for organizing and writing your novel's content. The system allows writers to structure their novels into chapters and scenes, manage their order, track progress, and associate additional metadata like characters, locations, and other elements.

For information about analyzing novel structure patterns, see [Analysis Tools](#5.3).  
For information about exporting your novel, see [Export Functionality](#5.4).

## Data Model

The chapter and scene system is built around several key collections stored in the LokiJS database:

```mermaid
classDiagram
    class ChapterCollection {
        Collection name: chapters
        position: int
        title: string
        status: string
        words: int
        characters: int
        reason: object
        notes: object
    }
    
    class SceneCollection {
        Collection name: scenes
        position: int
        title: string
        status: string
        words: int
        characters: int
        chapterid: int
        revision: int
        revisions: array
    }
    
    class PartCollection {
        Collection name: parts
        position: int
        title: string
        chaptersincluded: int
    }
    
    class WordsWrittenCollection {
        Collection name: wordswrittenperday
        day: int
        words: int
    }
    
    ChapterCollection "1" --> "many" SceneCollection: contains
    PartCollection "1" --> "many" ChapterCollection: organizes
    ChapterCollection -- WordsWrittenCollection: tracks progress
```

### Key Components:

- **Chapters**: Represent major divisions in your novel. Regular chapters have positive position values, while special chapters (prologue: -1, epilogue: -2) have negative position values.
- **Scenes**: The building blocks of chapters, containing the actual content of your novel.
- **Parts**: Optional organizational structure that can group multiple chapters together.
- **Words Written Per Day**: Tracks daily writing progress for statistics and goal tracking.

Sources: [bibisco/app/services/ChapterService.js:22-35](https://github.com/andreafeccomandi/bibisco), [bibisco/app/services/ChapterService.js:232-240]()

## Chapter Management

### Chapter Types and Structure

bibisco supports three types of chapters:

```mermaid
graph TD
    Novel["Novel Structure"] --> Prologue["Prologue (position=-1)"]
    Novel --> RegularChapters["Regular Chapters (position=1,2,3...)"]
    Novel --> Epilogue["Epilogue (position=-2)"]
    
    RegularChapters --> Parts["Parts (optional grouping)"]
    
    RegularChapters --> ChapterInfo["Chapter Information"]
    ChapterInfo --> Reason["Reason"]
    ChapterInfo --> Notes["Notes"]
    
    RegularChapters --> Scenes["Scenes"]
```

Each chapter contains:
- Basic metadata (title, position, status)
- Chapter information cards (reason and notes)
- A collection of scenes
- Word and character count statistics

Sources: [bibisco/app/services/ChapterService.js:358-399](https://github.com/andreafeccomandi/bibisco), [bibisco/app/components/chapters/chapter-detail.html:22-40]()

### Chapter Operations

The ChapterService provides operations to manage chapters:

| Operation | Description | Method |
|-----------|-------------|--------|
| Create regular chapter | Creates a new chapter optionally within a part | `insert(chapter, partId)` |
| Create prologue | Creates the prologue chapter | `insertPrologue(chapter)` |
| Create epilogue | Creates the epilogue chapter | `insertEpilogue(chapter)` |
| Update chapter | Updates chapter information | `update(chapter)` |
| Delete chapter | Removes a chapter and all its scenes | `remove(id)` |
| Move chapter | Changes chapter order | `move(sourceId, targetId)` |
| Move to part | Moves a chapter to a different part | `moveToPart(chapterId, partId)` |

Sources: [bibisco/app/services/ChapterService.js:330-515](https://github.com/andreafeccomandi/bibisco)

### Chapter Status Management

Chapter status is dynamically calculated based on the status of the chapter's scenes and the reason card:

```javascript
if (totalStatuses === 1) {
  if (totalTodo === 1) {
    chapter.status = 'todo';
  } else {
    chapter.status = 'tocomplete';
  }
}
else {
  if (totalTodo === totalStatuses) {
    chapter.status = 'todo';
  } else if (totalDone === totalStatuses) {
    chapter.status = 'done';
  } else {
    chapter.status = 'tocomplete';
  }
}
```

Sources: [bibisco/app/services/ChapterService.js:569-622](https://github.com/andreafeccomandi/bibisco)

## Scene Management

Scenes are the fundamental content blocks of your novel. Each scene belongs to a chapter and contains the actual text content along with metadata.

### Scene Structure

```mermaid
graph TD
    Scene["Scene"] --> Metadata["Metadata"]
    Scene --> Revisions["Revisions Array"]
    
    Metadata --> Title["Title"]
    Metadata --> Position["Position"]
    Metadata --> Status["Status (todo/tocomplete/done)"]
    Metadata --> Stats["Word/Character Count"]
    Metadata --> ChapterId["Chapter ID"]
    Metadata --> RevisionIndex["Current Revision Index"]
    
    Revisions --> Rev1["Revision 1"]
    Revisions --> Rev2["Revision 2"]
    Revisions --> RevN["Revision N..."]
    
    Rev1 --> Content["Text Content"]
    Rev1 --> Tags["Tags"]
    
    Tags --> POV["Point of View"]
    Tags --> POVChar["POV Character"]
    Tags --> Characters["Scene Characters"]
    Tags --> Location["Location"]
    Tags --> Time["Time"]
    Tags --> Objects["Objects"]
    Tags --> Strands["Narrative Strands"]
```

Sources: [bibisco/app/services/ChapterService.js:744-761](https://github.com/andreafeccomandi/bibisco), [bibisco/app/services/ChapterService.js:792-828]()

### Scene Operations

| Operation | Description | Method |
|-----------|-------------|--------|
| Create scene | Creates a new scene in a chapter | `insertScene(scene)` |
| Update scene | Updates scene content and metadata | `updateScene(scene)` |
| Delete scene | Removes a scene | `removeScene(id)` |
| Move scene | Changes scene order within a chapter | `moveScene(sourceId, targetId)` |
| Move to chapter | Moves a scene to another chapter | `moveSceneToAnotherChapter(sceneId, chapterId)` |

Sources: [bibisco/app/services/ChapterService.js:762-951](https://github.com/andreafeccomandi/bibisco)

### Scene Revisions

Scenes support multiple revisions, allowing you to track different versions of your content:

| Operation | Description | Method |
|-----------|-------------|--------|
| Create revision from current | Creates a new revision based on the current one | `insertSceneRevisionFromActual(id)` |
| Create revision from scratch | Creates a new blank revision | `insertSceneRevisionFromScratch(id)` |
| Change active revision | Switches to a different revision | `changeSceneRevision(id, revision)` |
| Delete current revision | Removes the current revision | `deleteActualSceneRevision(id)` |

Sources: [bibisco/app/services/ChapterService.js:653-743](https://github.com/andreafeccomandi/bibisco), [bibisco/app/components/chapters/scene-detail.js:132-154]()

### Scene Tags

Scene tags provide rich metadata about each scene. The tags system allows you to associate various elements with your scenes:

```mermaid
graph LR
    SceneRevision["Scene Revision"] --> Tags["Tags"]
    
    Tags --> POVType["Point of View Type"]
    POVType --> FirstPersonMajor["1st Person (Major Character)"]
    POVType --> FirstPersonMinor["1st Person (Minor Character)"]
    POVType --> ThirdLimited["3rd Person Limited"]
    POVType --> ThirdOmniscient["3rd Person Omniscient"]
    POVType --> ThirdObjective["3rd Person Objective"]
    POVType --> SecondPerson["2nd Person"]
    
    Tags --> POVCharacter["POV Character"]
    Tags --> Characters["Characters Present"]
    Tags --> Location["Location"]
    Tags --> Objects["Objects Present"]
    Tags --> Time["Time Setting"]
    Tags --> Strands["Narrative Strands"]
```

The scene tags editor allows managing all these associations in a user-friendly interface.

Sources: [bibisco/app/components/chapters/scene-tags.js:113-346](https://github.com/andreafeccomandi/bibisco), [bibisco/app/components/chapters/scene-tags.html:9-156]()

## Progress Tracking

bibisco includes robust features for tracking your writing progress through the chapter and scene system.

### Word and Character Counting

The system automatically tracks:
- Word count per scene
- Word count per chapter
- Total word count for the entire novel
- Character count (text characters, not story characters)

This information is updated whenever content is saved.

Sources: [bibisco/app/services/ChapterService.js:73-86](https://github.com/andreafeccomandi/bibisco)

### Writing Statistics

```mermaid
graph TD
    WordTracking["Word Tracking System"] --> Daily["Daily Word Count"]
    WordTracking --> Monthly["Monthly Average"]
    WordTracking --> DayOfWeek["Day of Week Distribution"]
    WordTracking --> Total["Total Progress"]
    
    Daily --> Today["Words Written Today"]
    Daily --> Last30["Last 30 Days"]
    
    Monthly --> MonthlyAvg["Monthly Average Words per Day"]
    
    Total --> WordsGoal["Progress Toward Word Goal"]
```

The system tracks:
- Words written today
- Words written in the last 30 days
- Monthly average word count
- Word count distribution by day of week
- Progress toward your word count goal (Supporter Edition feature)

Sources: [bibisco/app/services/ChapterService.js:88-230](https://github.com/andreafeccomandi/bibisco)

## User Interface Components

The chapter and scene management system includes several UI components:

### Chapters View

The main chapters view displays:
- All chapters organized by parts (if used)
- Prologue and epilogue (if created)
- Chapter titles, status, and word counts
- Drag-and-drop interface for reordering chapters

Sources: [bibisco/app/components/chapters/chapters.html:8-184](https://github.com/andreafeccomandi/bibisco)

### Chapter Detail View

The chapter detail view shows:
- Chapter title and metadata
- Chapter information cards (reason and notes)
- List of scenes with titles, status, and word counts
- Interface for creating and managing scenes

Sources: [bibisco/app/components/chapters/chapter-detail.html:1-87](https://github.com/andreafeccomandi/bibisco)

### Scene Detail View

The scene detail view provides:
- Scene title and metadata
- Rich text editor for scene content
- Scene status control
- Revision management interface
- Word count statistics

Sources: [bibisco/app/components/chapters/scene-detail.html:1-79](https://github.com/andreafeccomandi/bibisco)

### Scene Tags Editor

The scene tags editor includes interfaces for managing:
- Point of view selection
- POV character selection
- Scene characters selection
- Location selection
- Time/date setting
- Objects selection (Supporter Edition feature)
- Narrative strands selection

The editor also allows creating new elements (characters, locations, etc.) directly from the tags interface.

Sources: [bibisco/app/components/chapters/scene-tags.html:1-174](https://github.com/andreafeccomandi/bibisco)

## Integration with Other Systems

The chapter and scene management system integrates with other bibisco systems:

- **Character System**: Links characters to scenes
- **Location System**: Links locations to scenes
- **Narrative Strands**: Links narrative strands to scenes
- **Objects System**: Links objects to scenes (Supporter Edition)
- **Groups System**: Allows grouping chapters and scenes (Supporter Edition)
- **Export System**: Provides content for various export formats
- **Analysis System**: Supplies data for novel analysis

Sources: [bibisco/app/services/ChapterService.js:953-1033](https://github.com/andreafeccomandi/bibisco)

---

# Page: Character Development Tools

# Character Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/analysis/analysis-character-appearances.js
- bibisco/app/components/chapters/chapter-title.html
- bibisco/app/components/chapters/chapter-title.js
- bibisco/app/components/chapters/scene-title.js
- bibisco/app/components/characters/characters.js
- bibisco/app/components/characters/freetext.html
- bibisco/app/components/characters/freetext.js
- bibisco/app/components/characters/interview-editor.html
- bibisco/app/components/characters/interview-editor.js
- bibisco/app/components/characters/interview-switch.html
- bibisco/app/components/characters/interview-switch.js
- bibisco/app/components/characters/interview-viewer.html
- bibisco/app/components/characters/interview-viewer.js
- bibisco/app/components/characters/interview.html
- bibisco/app/components/characters/interview.js
- bibisco/app/components/characters/main-character-detail.html
- bibisco/app/components/characters/main-character-detail.js
- bibisco/app/components/characters/main-character-info-with-question.html
- bibisco/app/components/characters/main-character-info-with-question.js
- bibisco/app/components/characters/main-character-info-without-question.js
- bibisco/app/components/characters/main-character-title.js
- bibisco/app/components/characters/question-buttonbar.html
- bibisco/app/components/characters/question-editor.js
- bibisco/app/components/characters/question-select.html
- bibisco/app/components/characters/secondary-character-title.js
- bibisco/app/components/locations/location-title.js
- bibisco/app/components/strands/strand-title.js
- bibisco/app/directives/contenteditable.js
- bibisco/app/services/DatetimeService.js
- bibisco/app/services/MainCharacterService.js
- bibisco/app/services/SecondaryCharacterService.js

</details>



This document describes the character development tools in bibisco, including data structures, UI components, and services that enable detailed character creation and management. For information about locations and settings, see [Locations and Objects](#4.3). For narrative elements like story arcs, see [Narrative Structure](#4.4).

## Overview

Bibisco provides a comprehensive character development system that distinguishes between main characters (with detailed development tools) and secondary characters (with simplified profiles). The system allows authors to create well-rounded characters through both structured interviews and free-form text entry.

## Character Types and Structure

### Character Data Model

The system maintains two distinct character types, each with its own data structure:

```mermaid
graph TD
    A["Character System"] --> B["Main Characters"]
    A --> C["Secondary Characters"]
    
    B --> D["Basic Properties"]
    D --> D1["$loki (ID)"]
    D --> D2["name"]
    D --> D3["status"]
    D --> D4["position"]
    D --> D5["profileimage"]
    
    B --> E["Detailed Categories"]
    E --> E1["personaldata"]
    E --> E2["physionomy"]
    E --> E3["behaviors"]
    E --> E4["psychology"]
    E --> E5["ideas"]
    E --> E6["sociology"]
    E --> E7["custom (SE)"]
    E --> E8["lifebeforestorybeginning"]
    E --> E9["conflict"]
    E --> E10["evolutionduringthestory"]
    E --> E11["notes (SE)"]
    
    C --> F["Simple Properties"]
    F --> F1["$loki (ID)"]
    F --> F2["name"]
    F --> F3["description"]
    F --> F4["status"]
    F --> F5["profileimage"]
    
    B --> G["images[]"]
    C --> G
    G --> G1["name"]
    G --> G2["filename"]
    
    B --> H["groups (SE)"]
    C --> H
```

Sources: [bibisco/app/services/MainCharacterService.js:138-179](), [bibisco/app/services/SecondaryCharacterService.js:78-97]()

### Main Character Structure

Main characters have an elaborate data structure with multiple information categories:

1. **Personal Data**: Basic identifying information (13 predefined questions)
2. **Physionomy**: Physical appearance and characteristics (24 questions)
3. **Behaviors**: Character's typical behaviors and habits (12 questions)
4. **Psychology**: Psychological traits and mental patterns (62 questions)
5. **Ideas/Passions**: Character's beliefs, interests, and passions (18 questions)
6. **Sociology**: Social context and relationships (11 questions)
7. **Custom Questions**: User-defined questions (Supporter Edition feature)
8. **Life Before Story Beginning**: Character's backstory
9. **Conflict**: Character's central conflict
10. **Evolution During the Story**: Character's arc and development
11. **Notes**: Additional information (Supporter Edition feature)

Each category has a status (todo, tocomplete, done) that contributes to the overall character development status.

Sources: [bibisco/app/components/characters/main-character-detail.html:28-141](), [bibisco/app/services/MainCharacterService.js:40-72]()

### Secondary Character Structure

Secondary characters have a simplified structure with basic information:
- Name
- Description (rich text)
- Images
- Status

Sources: [bibisco/app/services/SecondaryCharacterService.js:65-77]()

## Character Development Interface

### Main Character Detail View

The main character detail view displays cards for each development category. The user can click on a card to access and edit that aspect of the character.

```mermaid
graph TD
    A["Main Character Detail View"] --> B["Category Cards"]
    
    B --> C1["Personal Data Card"]
    B --> C2["Physionomy Card"]
    B --> C3["Behaviors Card"]
    B --> C4["Psychology Card"]
    B --> C5["Ideas Card"]
    B --> C6["Sociology Card"]
    B --> C7["Life Before Story Card"]
    B --> C8["Conflict Card"]
    B --> C9["Evolution Card"]
    B --> C10["Notes Card (SE)"]
    B --> C11["Custom Card (SE)"]
    
    A --> D["Header Section"]
    D --> D1["Character Name"]
    D --> D2["Profile Image"]
    D --> D3["Status Indicator"]
    D --> D4["Group Tags (SE)"]
    
    A --> E["Action Menu"]
    E --> E1["Change Title"]
    E --> E2["Transform to Secondary (SE)"]
    E --> E3["Delete"]
    
    A --> F["Footer Section"]
    F --> F1["Project Explorer Button"]
    F --> F2["Images Button"]
    F --> F3["Events Button"]
    F --> F4["Groups Button (SE)"]
```

Sources: [bibisco/app/components/characters/main-character-detail.html:1-165](), [bibisco/app/components/characters/main-character-detail.js:22-207]()

### Information Entry Modes

For main character categories that use structured questions (Personal Data, Physionomy, etc.), the system provides two entry modes:

#### Interview Mode

Interview mode presents questions one at a time, guiding the user through character development:

```mermaid
graph LR
    A["Interview Mode"] --> B["Question Select"]
    B --> C["Question Display"]
    C --> D["Answer Editor"]
    D --> E["Question Navigation"]
    E --> |"Next Question"| B
    E --> |"Previous Question"| B
```

Sources: [bibisco/app/components/characters/interview.html:1-47](), [bibisco/app/components/characters/interview-editor.html:1-28](), [bibisco/app/components/characters/question-editor.js:1-72]()

#### Free Text Mode

Free text mode provides a single rich text editor where users can enter information freely without the question structure.

Users can switch between these modes using the InterviewSwitch component:

```mermaid
graph TD
    A["Information Entry"] --> B["Interview/Free Text Toggle"]
    B --> |"Select Interview"| C["Interview Mode"]
    B --> |"Select Free Text"| D["Free Text Mode"]
    
    C --> E["Questions Structure"]
    E --> E1["Question Selection"]
    E --> E2["Question Display"]
    E --> E3["Answer Editor"]
    E --> E4["Navigation Buttons"]
    
    D --> F["Single Text Area"]
    F --> F1["Rich Text Editor"]
```

Sources: [bibisco/app/components/characters/freetext.html:1-16](), [bibisco/app/components/characters/interview-switch.html:1-14](), [bibisco/app/components/characters/interview-switch.js:27-68]()

## Data Management and Services

The character development system is supported by several services that handle data operations:

```mermaid
graph TD
    A["Character Development Services"] --> B["MainCharacterService"]
    A --> C["SecondaryCharacterService"]
    
    B --> D["CRUD Operations"]
    D --> D1["insert()"]
    D --> D2["getMainCharacter()"]
    D --> D3["update()"]
    D --> D4["remove()"]
    
    B --> E["Status Management"]
    E --> E1["calculateStatus()"]
    
    B --> F["Image Management"]
    F --> F1["addImage()"]
    F --> F2["deleteImage()"]
    F --> F3["setProfileImage()"]
    
    B --> G["Character Transformation"]
    G --> G1["transformIntoSecondary()"]
    
    C --> H["CRUD Operations"]
    H --> H1["insert()"]
    H --> H2["getSecondaryCharacter()"]
    H --> H3["update()"]
    H --> H4["remove()"]
    
    C --> I["Image Management"]
    I --> I1["addImage()"]
    I --> I2["deleteImage()"]
    I --> I3["setProfileImage()"]
    
    C --> J["Character Transformation"]
    J --> J1["transformIntoMain()"]
    
    B --> K["LokiJS Database"]
    C --> K
    K --> K1["maincharacters collection"]
    K --> K2["secondarycharacters collection"]
```

Sources: [bibisco/app/services/MainCharacterService.js:16-356](), [bibisco/app/services/SecondaryCharacterService.js:16-196]()

### Character Status Calculation

The system automatically calculates the overall status of a main character based on the status of all individual categories:

```
todo: All categories are 'todo'
done: All categories are 'done'
tocomplete: Mixed status across categories
```

Sources: [bibisco/app/services/MainCharacterService.js:40-72]()

## Character Transformation

Bibisco allows transforming characters between main and secondary types, providing flexibility as the story evolves:

### Main to Secondary Transformation

```mermaid
graph TD
    A["Transform Main to Secondary"] --> B["Create Secondary Character"]
    B --> B1["Copy Name"]
    B --> B2["Generate Description from Categories"]
    B --> B3["Copy Images"]
    B --> B4["Copy Events"]
    B --> B5["Preserve Status"]
    
    A --> C["Copy Group Memberships"]
    A --> D["Update Scene References"]
    A --> E["Remove Original Main Character"]
```

Sources: [bibisco/app/services/MainCharacterService.js:280-337](), [bibisco/app/components/characters/main-character-detail.js:183-206]()

### Secondary to Main Transformation

```mermaid
graph TD
    A["Transform Secondary to Main"] --> B["Create Main Character"]
    B --> B1["Copy Name"]
    B --> B2["Move Description to Notes"]
    B --> B3["Copy Images"]
    B --> B4["Copy Events"]
    
    A --> C["Copy Group Memberships"]
    A --> D["Update Scene References"]
    A --> E["Remove Original Secondary Character"]
```

Sources: [bibisco/app/services/SecondaryCharacterService.js:127-178]()

## Character Management Features

### Character Images

Characters can have multiple images associated with them:
- Profile image: Displayed in character listings and the detail view
- Additional images: Managed through the images panel

Sources: [bibisco/app/services/MainCharacterService.js:24-39](), [bibisco/app/services/MainCharacterService.js:73-101]()

### Character Groups (Supporter Edition)

Characters can be organized into groups, which can be used for filtering and organization.

Sources: [bibisco/app/components/characters/characters.js:80-94]()

### Status Tracking

Each character category has its own status, which helps track progress in character development:
- Todo: Not started
- ToComplete: Partially completed
- Done: Fully completed

Sources: [bibisco/app/services/MainCharacterService.js:40-72]()

## Integration with Narrative Elements

### Scene Character Tagging

Characters can be tagged in scenes, allowing authors to track character appearances throughout the novel. When characters are transformed between main and secondary types, all scene references are automatically updated.

Sources: [bibisco/app/services/MainCharacterService.js:319](), [bibisco/app/services/SecondaryCharacterService.js:160]()

### Character Analysis

The character development system integrates with the analysis tools to provide insights about character usage:
- Character appearances by scene and chapter
- Point of view distribution

Sources: [bibisco/app/components/analysis/analysis-character-appearances.js:1-31]()

## UI Components and Navigation

The character development tools use a consistent navigation pattern:

1. Characters list page shows all characters as cards
2. Clicking a character card opens the character detail page
3. Clicking a category card opens the appropriate editor (interview or free text)
4. Each editor provides navigation buttons to move between categories

This hierarchical navigation allows authors to easily manage and develop multiple characters with detailed information.

Sources: [bibisco/app/components/characters/characters.js:25-136](), [bibisco/app/components/characters/main-character-detail.js:85-141]()

## Table of Character Categories and Question Counts

| Category | Question Count | Structure Type | Notes |
|----------|---------------|----------------|-------|
| Personal Data | 13 | InfoWithQuestions | Basic identifying information |
| Physionomy | 24 | InfoWithQuestions | Physical appearance and characteristics |
| Behaviors | 12 | InfoWithQuestions | Character's typical behaviors and habits |
| Psychology | 62 | InfoWithQuestions | Psychological traits and mental patterns |
| Ideas/Passions | 18 | InfoWithQuestions | Character's beliefs, interests, passions |
| Sociology | 11 | InfoWithQuestions | Social context and relationships |
| Custom Questions | Variable | InfoWithQuestions | User-defined questions (SE) |
| Life Before Story Beginning | N/A | InfoWithoutQuestions | Character's backstory |
| Conflict | N/A | InfoWithoutQuestions | Character's central conflict |
| Evolution During the Story | N/A | InfoWithoutQuestions | Character's arc and development |
| Notes | N/A | InfoWithoutQuestions | Additional information (SE) |

Sources: [bibisco/app/services/MainCharacterService.js:181-237]()

The character development tools in bibisco provide a comprehensive framework for creating detailed, consistent characters. The combination of structured questions and free-form text entry gives authors flexibility while ensuring they consider all important aspects of character development.

---

# Page: Locations and Objects

# Locations and Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/architecture/architecture-detail.html
- bibisco/app/components/architecture/architecture-detail.js
- bibisco/app/components/architecture/architecture.html
- bibisco/app/components/architecture/architecture.js
- bibisco/app/components/chapters/chapters.html
- bibisco/app/components/chapters/chapters.js
- bibisco/app/components/characters/characters.html
- bibisco/app/components/characters/secondary-character-detail.html
- bibisco/app/components/characters/secondary-character-detail.js
- bibisco/app/components/locations/location-detail.html
- bibisco/app/components/locations/location-detail.js
- bibisco/app/components/locations/locations.html
- bibisco/app/components/locations/locations.js
- bibisco/app/components/objects/object-detail.js
- bibisco/app/components/objects/objects.js
- bibisco/app/components/strands/strand-detail.html
- bibisco/app/components/strands/strand-detail.js
- bibisco/app/services/LocationService.js

</details>



## Purpose and Scope

This document describes the Locations and Objects systems in bibisco, which allow writers to manage the settings and items in their novel. These components serve as repositories for tracking physical places and significant objects within a novel's narrative.

- Locations track physical places (with geographical hierarchies)
- Objects track significant items that appear in the story

For information about characters (the people in your novel), see [Character Development Tools](#4.2). For information about narrative structure, see [Narrative Structure](#4.4).

## Overview

Locations and Objects share similar implementation patterns but exist as separate subsystems. Both are managed through card-based interfaces and can be associated with scenes, tagged with groups, and include descriptive content and images.

```mermaid
graph TD
    A["Project"] --> B["Locations"]
    A --> C["Objects"]
    
    B --> D["Scene References"]
    C --> E["Scene References"]
    
    B --> F["Images"]
    C --> G["Images"]
    
    B --> H["Group Tags"]
    C --> I["Group Tags"]
    
    B --> J["Events"]
    C --> K["Events"]
```

Sources:
- [bibisco/app/services/LocationService.js]()
- [bibisco/app/components/locations/location-detail.js]()
- [bibisco/app/components/objects/object-detail.js]()

## Locations System

The Locations system provides functionality to create and manage physical places in the novel, ranging from specific buildings to cities, states, and countries.

### Location Data Model

Locations are stored in the `locations` collection in the project database. Each location includes geographical information, description, and optional images.

```mermaid
classDiagram
    class Location {
        $loki: number
        position: number
        status: string
        location: string
        nation: string
        state: string
        city: string
        description: text
        words: number
        characters: number
        images: Array
        profileimage: string
        lastsave: timestamp
    }
    
    class Image {
        name: string
        filename: string
    }
    
    Location "1" --> "*" Image: contains
```

Sources:
- [bibisco/app/services/LocationService.js:20-238]()

### Location UI Components

The Locations feature uses a card grid for the overview and a detailed view for individual locations.

```mermaid
graph TD
    A["locations component"] --> B["cardgrid component"]
    A --> C["LocationService"]
    
    D["location-detail component"] --> E["elementdetail component"]
    D --> C
    
    B --> F["card component (for each location)"]
    F --> G["location selection (routes to location-detail)"]
    
    E --> H["Rich Text Editor (for description)"]
    E --> I["Image Management"]
    E --> J["Status Management"]
    E --> K["Group Tagging"]
```

Sources:
- [bibisco/app/components/locations/locations.html]()
- [bibisco/app/components/locations/location-detail.html]()
- [bibisco/app/components/locations/locations.js]()

### Location Operations

The `LocationService` provides the core operations for managing locations.

| Operation | Description | Key Method |
|-----------|-------------|------------|
| Create | Create a new location | `LocationService.insert()` |
| Read | Get location by ID | `LocationService.getLocation()` |
| Update | Update location properties | `LocationService.update()` |
| Delete | Remove a location | `LocationService.remove()` |
| List | Get all locations | `LocationService.getLocations()` |
| Move | Change location order | `LocationService.move()` |
| Add Image | Add an image to a location | `LocationService.addImage()` |
| Set Profile | Set profile image | `LocationService.setProfileImage()` |

Sources:
- [bibisco/app/services/LocationService.js:21-229]()
- [bibisco/app/components/locations/locations.js:43-102]()

### Location Name Formatting

The system automatically formats location names based on the hierarchical geographical information provided:

```mermaid
graph LR
    A["LocationService.calculateLocationName()"] --> B["Format: location (nation, state, city)"]
```

The formatted location name combines the base location with nation, state, and city information in parentheses, using this pattern: `location (nation, state, city)`.

Sources:
- [bibisco/app/services/LocationService.js:37-74]()

## Objects System

The Objects system allows tracking significant items that appear in the novel. This feature is available in the Supporter Edition.

### Object Data Model

Objects are stored in the `objects` collection. Each object has a name, description, and can have associated images.

```mermaid
classDiagram
    class Object {
        $loki: number
        position: number
        status: string
        name: string
        description: text
        words: number
        characters: number
        images: Array
        profileimage: string
        lastsave: timestamp
    }
    
    class Image {
        name: string
        filename: string
    }
    
    Object "1" --> "*" Image: contains
```

Sources:
- [bibisco/app/components/objects/object-detail.js:28-88]()

### Object UI Components

The Objects feature mirrors the Location UI pattern with a card grid for overview and detailed view for individual objects.

```mermaid
graph TD
    A["objects component"] --> B["cardgrid component"]
    A --> C["ObjectService"]
    
    D["object-detail component"] --> E["elementdetail component"]
    D --> C
    
    B --> F["card component (for each object)"]
    F --> G["object selection (routes to object-detail)"]
    
    E --> H["Rich Text Editor (for description)"]
    E --> I["Image Management"]
    E --> J["Status Management"]
    E --> K["Group Tagging"]
```

Sources:
- [bibisco/app/components/objects/objects.js:25-102]()
- [bibisco/app/components/objects/object-detail.js:22-142]()

### Object Operations

The `ObjectService` provides operations similar to `LocationService` for managing objects.

| Operation | Description |
|-----------|-------------|
| Create | Create a new object |
| Read | Get object by ID |
| Update | Update object properties |
| Delete | Remove an object |
| List | Get all objects |
| Move | Change object order |
| Add Image | Add an image to an object |
| Set Profile | Set profile image |

Sources:
- [bibisco/app/components/objects/objects.js:43-102]()
- [bibisco/app/components/objects/object-detail.js:61-95]()

## Integration with Scenes

Both Locations and Objects can be associated with scenes in chapters. This relationship is checked before deletion to prevent removing items referenced in the narrative.

### Delete Restriction Logic

A Location or Object cannot be deleted if it's referenced in any scene.

```mermaid
flowchart TD
    A["Delete Request"] --> B{"Check Scene References"}
    B -- "Referenced in Scene" --> C["Prevent Deletion"]
    B -- "Not Referenced" --> D["Allow Deletion"]
    
    subgraph "Reference Check Logic"
    E["Get All Chapters"] --> F["Get All Scenes"]
    F --> G["Check Each Revision"]
    G --> H{"Contains Reference?"}
    H -- "Yes" --> I["Set deleteForbidden = true"]
    H -- "No" --> J["Continue"]
    end
```

Sources:
- [bibisco/app/components/locations/location-detail.js:117-135]()
- [bibisco/app/components/objects/object-detail.js:106-124]()

## Common Features

### Group Membership

Both Locations and Objects can be associated with groups for organization and filtering.

```mermaid
graph TD
    A["Group Membership"] --> B["getGroupService().getElementGroups()"]
    B --> C["Display Tags in UI"]
    
    D["Filter by Group"] --> E["groupFilter"]
    E --> F["Update Card Grid Items"]
```

Sources:
- [bibisco/app/components/locations/location-detail.js:53-59]()
- [bibisco/app/components/objects/object-detail.js:52-58]()
- [bibisco/app/components/locations/locations.js:63-71]()

### Image Management

Both systems support adding and managing multiple images, with the ability to set a profile image.

```mermaid
flowchart TD
    A["Add Image"] --> B["Add File to Project"]
    B --> C["Update Element with Image Reference"]
    
    D["Set Profile Image"] --> E["Update Element with Profile Reference"]
    
    F["Delete Image"] --> G["Remove File"]
    G --> H["Remove Reference from Element"]
    H --> I{"Is Profile Image?"}
    I -- "Yes" --> J["Clear Profile Reference"]
    I -- "No" --> K["Done"]
```

Sources:
- [bibisco/app/services/LocationService.js:21-102]()
- [bibisco/app/components/locations/location-detail.js:136-138]()

### Event Tracking

Both Locations and Objects can track events associated with them.

```mermaid
graph TD
    A["elementdetail Component"] --> B["Events Button"]
    B --> C["showeventsfunction()"]
    C --> D["Route to Element Events Page"]
```

Sources:
- [bibisco/app/components/locations/location-detail.js:109-111]()
- [bibisco/app/components/objects/object-detail.js:98-100]()

## User Interface Components

Both systems utilize shared UI components with specific configurations.

### Card Grid Overview

The card grid displays locations or objects as cards with their status, title, and optional profile image.

```mermaid
graph TD
    A["cardgrid Component"] --> B["card Components"]
    B --> C["Image or Icon"]
    B --> D["Title"]
    B --> E["Description"]
    B --> F["Status Indicator"]
    B --> G["Group Tags"]
```

Sources:
- [bibisco/app/components/locations/locations.html:1-24]()
- [bibisco/app/components/locations/locations.js:54-87]()

### Element Detail View

The detail view provides a rich interface for viewing and editing a location or object.

```mermaid
graph TD
    A["elementdetail Component"] --> B["Header with Title"]
    A --> C["Rich Text Editor"]
    A --> D["Status Controls"]
    A --> E["Image Management"]
    A --> F["Group Tags"]
    A --> G["Events Button"]
    A --> H["Word/Character Count"]
```

Sources:
- [bibisco/app/components/locations/location-detail.html:1-40]()
- [bibisco/app/components/objects/object-detail.js:28-41]()

## Conclusion

The Locations and Objects systems provide bibisco users with tools to track and manage the physical settings and significant items in their novels. Both systems follow similar design patterns, leveraging shared UI components and service structures while maintaining their unique data models appropriate for their specific purposes.

---

# Page: Narrative Structure

# Narrative Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/architecture/architecture-detail.html
- bibisco/app/components/architecture/architecture-detail.js
- bibisco/app/components/architecture/architecture.html
- bibisco/app/components/architecture/architecture.js
- bibisco/app/components/chapters/chapters.html
- bibisco/app/components/chapters/chapters.js
- bibisco/app/components/characters/characters.html
- bibisco/app/components/characters/secondary-character-detail.html
- bibisco/app/components/characters/secondary-character-detail.js
- bibisco/app/components/common/forms/button-back/button-back.html
- bibisco/app/components/locations/location-detail.html
- bibisco/app/components/locations/location-detail.js
- bibisco/app/components/locations/locations.html
- bibisco/app/components/locations/locations.js
- bibisco/app/components/objects/object-detail.js
- bibisco/app/components/objects/objects.js
- bibisco/app/components/project-home/project-home.html
- bibisco/app/components/project-home/project-home.js
- bibisco/app/components/project-home/project-title.js
- bibisco/app/components/project/open-project.html
- bibisco/app/components/strands/strand-detail.html
- bibisco/app/components/strands/strand-detail.js
- bibisco/app/components/timeline/timeline-element.html
- bibisco/app/components/timeline/timeline-element.js
- bibisco/app/components/timeline/timeline.html
- bibisco/app/components/timeline/timeline.js
- bibisco/app/services/LocationService.js

</details>



This document describes the narrative structure components in bibisco, explaining how the application manages the architectural elements of a novel. This page focuses on the systems that handle storylines (strands), plot planning elements, and their relationships to chapters, scenes, and other narrative elements.

For information about character development tools, see [Character Development Tools](#4.2). For scene and chapter management, see [Chapter and Scene Management](#4.1).

## Overview

The narrative structure system in bibisco provides tools for writers to plan and develop their novel's architecture, including strands (storylines), premise, fabula (plot), setting, and notes. These elements help authors maintain a cohesive storyline by tracking narrative threads throughout their work.

```mermaid
graph TD
    A["Narrative Structure"] --> B["Strands"]
    A --> C["Architecture Elements"]
    A --> D["Timeline View"]
    A --> E["Integration with other elements"]
    
    B --> B1["Strand Management"]
    B --> B2["Strand-Scene Relations"]
    
    C --> C1["Premise"]
    C --> C2["Fabula (Plot)"]
    C --> C3["Setting"]
    C --> C4["Global Notes"]
    
    D --> D1["Chronological View"]
    D --> D2["Element Timeline Events"]
    
    E --> E1["Chapters & Scenes"]
    E --> E2["Characters"]
    E --> E3["Locations & Objects"]
```

Sources: [bibisco/app/components/architecture/architecture.js](), [bibisco/app/components/architecture/architecture-detail.js](), [bibisco/app/components/strands/strand-detail.js](), [bibisco/app/components/timeline/timeline.js]()

## Architecture Elements

The Architecture section of bibisco contains fundamental narrative structure elements that define the novel's foundation. These elements are managed by the `ArchitectureService` and are displayed in a dedicated section of the application.

### Core Architecture Components

The narrative architecture consists of four primary components:

1. **Premise** - The basic concept of the story
2. **Fabula (Plot)** - The chronological sequence of events
3. **Setting** - The environment where the story takes place
4. **Global Notes** - General annotations about the story (Supporter Edition feature)

Each component has its own detail view and status tracking, allowing writers to mark items as to-do, in progress, or complete.

```mermaid
graph TD
    A["ArchitectureService"] --> B["getPremise()"]
    A --> C["getFabula()"]
    A --> D["getSetting()"]
    A --> E["getGlobalNotes()"]
    A --> F["update()"]
    
    G["architecture-detail.js"] --> H["getArchitectureItem()"]
    G --> I["changeStatus()"]
    G --> J["savefunction()"]
    
    K["architecture.js"] --> L["getArchitectureCardGridItems()"]
    K --> M["architectureItemSelect()"]
    
    L --> B
    L --> C
    L --> D
    L --> E
    
    H --> B
    H --> C
    H --> D
    H --> E
```

Sources: [bibisco/app/components/architecture/architecture.js:44-94](), [bibisco/app/components/architecture/architecture-detail.js:24-90]()

### Architecture UI Components

The architecture elements are displayed in the UI through the `architecture` component, which shows cards for each element. The detail view for each element is handled by the `architecturedetail` component.

The UI allows users to:
- View a list of all architecture elements
- Select an element to view or edit its details
- Change the status of elements (to-do, in progress, complete)
- For the setting element, associate timeline events

Sources: [bibisco/app/components/architecture/architecture.html:1-53](), [bibisco/app/components/architecture/architecture-detail.html:1-24]()

## Strands

Strands represent narrative threads or storylines that run through the novel. They allow writers to track different plot lines across chapters and scenes. The strand system is implemented through the `StrandService` and displayed using the `strand-detail` component.

### Strand Components and Data Model

Each strand consists of:
- Name (title)
- Description (content)
- Status (to-do, in progress, complete)
- Position (order in the list)
- Associations with scenes
- Optional group tagging (Supporter Edition feature)

```mermaid
graph TD
    A["StrandService"] --> B["getStrand(id)"]
    A --> C["getStrands()"]
    A --> D["update(strand)"]
    A --> E["move(sourceId, targetId)"]
    A --> F["remove(id)"]
    
    G["strand-detail.js"] --> H["getStrand(id)"]
    G --> I["changeStatus(status)"]
    G --> J["savefunction()"]
    G --> K["isDeleteForbidden()"]
    
    L["architecture.js"] --> M["getStrandCardGridItems()"]
    L --> N["strandSelect(id)"]
    L --> O["strandMove(draggedId, destinationId)"]
    L --> P["createStrand()"]
    
    K --> Q["ChapterService\ngetChaptersWithPrologueAndEpilogue()"]
    Q --> R["getScenes()"]
```

Sources: [bibisco/app/components/strands/strand-detail.js:22-132](), [bibisco/app/components/architecture/architecture.js:106-151]()

### Strand-Scene Relationships

Strands are associated with scenes, creating a cross-referencing system that allows writers to track which scenes belong to which storylines. A strand cannot be deleted if it's used in any scene, ensuring data integrity.

The `isDeleteForbidden()` method in `strand-detail.js` checks all scenes across all chapters to determine if a strand is referenced anywhere:

```
self.isDeleteForbidden = function () {
    let deleteForbidden = false;
    let id = self.strand.$loki;
    let chapters = ChapterService.getChaptersWithPrologueAndEpilogue();
    for (let i = 0; i < chapters.length && !deleteForbidden; i++) {
      let scenes = ChapterService.getScenes(chapters[i].$loki);
      for (let j = 0; j < scenes.length && !deleteForbidden; j++) {
        let revisions = scenes[j].revisions;
        for (let h = 0; h < revisions.length && !deleteForbidden; h++) {
          if (UtilService.array.contains(revisions[h].scenestrands, id)) {
            deleteForbidden = true;
          }
        }
      }
    }
    return deleteForbidden;
}
```

Sources: [bibisco/app/components/strands/strand-detail.js:98-116]()

## Timeline View

The Timeline feature provides a chronological visualization of the novel's events, including scenes, character events, and location events. It helps writers maintain temporal consistency in their narrative.

### Timeline Implementation

The timeline system collects and displays events from different elements of the novel, including:
- Scenes with time information
- Character events
- Location events
- Architecture events (particularly setting events)

```mermaid
graph TD
    A["timeline.js"] --> B["getTimeline()"]
    A --> C["applyFilterGroup()"]
    
    D["timeline-element.js"] --> E["showScene()"]
    
    F["TimelineService"] --> G["getTimeline()"]
    
    G --> H["Scene Elements"]
    G --> I["Character Events"]
    G --> J["Location Events"]
    G --> K["Setting Events"]
    
    C --> L["GroupService\nisElementInGroup()"]
    
    H --> M["timegregorian flag"]
    H --> N["time data"]
    H --> O["chapter/scene references"]
```

The timeline elements are displayed in chronological order, with each element showing relevant information based on its type (scene, character event, location event, etc.).

Sources: [bibisco/app/components/timeline/timeline.js:22-52](), [bibisco/app/components/timeline/timeline-element.js:29-38](), [bibisco/app/components/timeline/timeline.html:1-19](), [bibisco/app/components/timeline/timeline-element.html:1-40]()

### Timeline Element Structure

Each timeline element contains:
- Time information (can be Gregorian or custom format)
- Title
- Type (scene, character, location, object, group)
- Reference to the originating element
- Description and related information

The Timeline view provides a unified chronological perspective of the novel, helping writers maintain temporal consistency across different narrative elements.

Sources: [bibisco/app/components/timeline/timeline-element.html:1-40]()

## Integration with Novel Elements

The narrative structure components integrate with other elements of the novel to create a cohesive writing environment.

### Integration with Chapters and Scenes

Chapters and scenes can be associated with strands, allowing writers to track which storylines appear in which parts of their novel. The chapter and scene management system supports:

- Adding strand tags to scenes
- Filtering scenes by strand
- Analyzing strand distribution across the novel

```mermaid
graph TD
    A["Scene"] --> B["scenestrands[]"]
    C["Strand"] --> D["$loki (id)"]
    B --> D
    
    E["Chapter"] --> F["Scenes[]"]
    F --> A
    
    G["Part"] --> H["Chapters[]"]
    H --> E
    
    I["ChapterService"] --> J["getChaptersWithPrologueAndEpilogue()"]
    I --> K["getScenes(chapterId)"]
    
    L["Prologue/Epilogue"] --> M["Scenes[]"]
    M --> A
```

Sources: [bibisco/app/components/chapters/chapters.js:25-278](), [bibisco/app/components/chapters/chapters.html:1-216]()

### Integration with Characters, Locations, and Objects

Characters, locations, and objects can also be related to narrative structure elements:

- Characters can be associated with scenes that belong to specific strands
- Locations can define settings where strand events take place
- Objects can be significant to particular storylines
- All elements can have timeline events that relate to narrative structure

This cross-referencing system allows writers to maintain narrative consistency across all elements of their novel.

```mermaid
graph TD
    A["Scene"] --> B["scenecharacters[]"]
    A --> C["locationid"]
    A --> D["sceneobjects[]"]
    A --> E["scenestrands[]"]
    
    F["Character"] --> G["$loki (id)"]
    H["Location"] --> I["$loki (id)"]
    J["Object"] --> K["$loki (id)"]
    L["Strand"] --> M["$loki (id)"]
    
    B --> |"'m_' + id or 's_' + id"| G
    C --> I
    D --> K
    E --> M
    
    N["Analysis\nFeatures"] --> O["Character distribution\nacross strands"]
    N --> P["Strand distribution\nacross chapters"]
```

Sources: [bibisco/app/components/characters/secondary-character-detail.js:113-132](), [bibisco/app/components/locations/location-detail.js:117-135](), [bibisco/app/components/objects/object-detail.js:106-124]()

## Dashboard and Project Stats

The Project Home dashboard includes statistics about narrative structure elements, providing writers with an overview of their progress:

- Number of strands and their completion status
- Number of chapters and scenes
- Words written across all narrative elements
- Status of other novel elements (characters, locations, etc.)

This gives authors a comprehensive view of their novel's development status, helping them track their progress across all narrative structure components.

Sources: [bibisco/app/components/project-home/project-home.html:74-83](), [bibisco/app/components/project-home/project-home.js:283-301]()

## Supporter Edition Features

Some narrative structure features are exclusive to the Supporter Edition:

- **Global Notes** - General annotations in the architecture section
- **Group Filtering** - Ability to organize strands and other elements into groups
- **Timeline Filtering** - Advanced filtering of timeline elements by groups

The application uses the `SupporterEditionChecker` service to verify if these features are available before allowing access to them.

Sources: [bibisco/app/components/architecture/architecture.js:97-100](), [bibisco/app/components/strands/strand-detail.js:51-58]()

## Technical Implementation

### Data Storage

The narrative structure elements are stored in collections in the project database:

- `strands` collection for strand data
- `architecture` collection for premise, fabula, setting, and global notes
- Scenes in the `chapters` collection contain references to strands

The data is managed through services that handle CRUD operations and maintain relationships between different elements.

### Service Pattern

The application follows a service-oriented architecture for managing narrative structure:

- `StrandService` - Manages strand data
- `ArchitectureService` - Handles architecture elements
- `TimelineService` - Creates and manages timeline data
- Other services like `ChapterService`, `LocationService`, etc. for related elements

These services abstract the data storage and retrieval operations, providing a consistent API for components to interact with the data.

### Component Structure

The UI components for narrative structure follow a consistent pattern:

1. List/grid views showing all items of a particular type
2. Detail views for individual items
3. Edit/create forms for modifying items
4. Common elements like breadcrumbs, status indicators, and action buttons

This consistent structure makes the application more maintainable and provides a unified user experience across different narrative elements.

## Conclusion

Bibisco's narrative structure system provides a comprehensive set of tools for writers to plan, develop, and track the various elements of their novel's architecture. The integration between strands, architecture elements, timeline, and other novel components creates a cohesive environment that helps maintain narrative consistency and organization.

The technical implementation follows solid architectural principles, with clear separation between data services and UI components, making the system both robust and extensible.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/assets/icons/mac/icon.icns
- bibisco/app/assets/icons/mac/icon.square.icns
- bibisco/app/components/analysis/analysis-chapter-length.html
- bibisco/app/components/analysis/analysis-chapter-length.js
- bibisco/app/components/analysis/analysis.html
- bibisco/app/components/common/uielements/words-characters-counter/words-characters-counter.html
- bibisco/app/components/search/search.html
- bibisco/app/components/search/search.js
- bibisco/app/custom_node_modules/findAndReplaceDOMText.js
- bibisco/app/package-lock.json
- bibisco/app/package.json
- bibisco/app/services/AnalysisService.js
- bibisco/app/services/BibiscoPropertiesService.js
- bibisco/app/services/SearchService.js
- bibisco/app/services/StrandService.js
- bibisco/app/services/TimelineService.js

</details>



This document provides a technical overview of bibisco's advanced writing tools that extend beyond the basic editing capabilities. It covers the global search and replace functionality, timeline view, analysis tools, and export features that help writers gain insights into their work and optimize their writing process.

For information on core novel management and writing features, see [Novel Management Features](#4).

## Search and Replace Functionality

The global search and replace system allows users to find content across the entire project and optionally replace it, with comprehensive options for controlling the search behavior.

### Search Architecture

The search functionality is implemented through the `SearchService`, which recursively examines all text content in the project, including chapters, scenes, characters, locations, notes, and other elements.

```mermaid
flowchart TD
    A["SearchService.search()"] --> B["Text Search Input"]
    B -->|"Case Sensitive"| C["Search Options"]
    B -->|"Whole Word"| C
    B -->|"Only Scenes"| C
    C --> D["Content Processing"]
    D --> E["Chapters/Scenes"]
    D --> F["Architecture Items"]
    D --> G["Characters"]
    D --> H["Locations"]
    D --> I["Objects"]
    D --> J["Groups"]
    D --> K["Notes"]
    E --> L["Search Results"]
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
```

Sources: [bibisco/app/services/SearchService.js:37-55](), [bibisco/app/components/search/search.js:76-86]()

The search process:
1. Accepts a search string and options (case sensitivity, whole word, search only scenes)
2. Searches through all project content categories (configurable)
3. Produces a structured result object with occurrences and locations
4. Enables navigation to any location where matches are found

### Global Replace

The global replace functionality extends the search to replace text throughout the project, with safeguards to prevent unintended changes.

```mermaid
flowchart TD
    A["User Input"] --> B["Search Text"]
    A --> C["Replace Text"]
    A --> D["Search Options"]
    B --> E["SearchService.globalReplace()"]
    C --> E
    D --> E
    E --> F["Backup Confirmation"]
    F -->|"Yes"| G["Create Project Backup"]
    F -->|"No"| H["Skip Backup"]
    G --> I["Execute Replace"]
    H --> I
    I --> J["Replace in Chapters"]
    I --> K["Replace in Architecture"]
    I --> L["Replace in Characters"]
    I --> M["Replace in Other Elements"]
    J --> N["Update Database"]
    K --> N
    L --> N
    M --> N
```

Sources: [bibisco/app/services/SearchService.js:401-457](), [bibisco/app/components/search/search.js:88-96]()

Key implementation details:
- Uses a DOM-based search and replace library (`findAndReplaceDOMText`) to handle HTML content
- Creates project backups before global replacements (optional but recommended)
- Updates word and character counts after replacements
- Ensures proper handling of rich text formatting during replacement

## Timeline View

The timeline feature provides a chronological view of events in the story, including scenes and character events, helping writers visualize and maintain the novel's chronology.

### Timeline Architecture

The timeline system coordinates data from multiple entity types to create a unified chronological view.

```mermaid
flowchart TD
    A["TimelineService.getTimeline()"] --> B["Filter Options"]
    A --> C["Data Collection"]
    C --> D["Scene Events"]
    C --> E["Character Events"]
    C --> F["Location Events"]
    C --> G["Object Events"]
    C --> H["Group Events"]
    D --> I["Time Calculation"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["Sort Timeline"]
    J --> K["Formatted Timeline Data"]
```

Sources: [bibisco/app/services/TimelineService.js:23-53](), [bibisco/app/services/TimelineService.js:219-298]()

The timeline implementation:
- Collects timeline data from various entity types (scenes, characters, locations, objects, groups)
- Calculates and normalizes time information from different sources
- Sorts events chronologically, handling both Gregorian dates and custom time formats
- Provides filtering options to focus on specific entity types

### Timeline Event Management

```mermaid
flowchart TD
    A["Event Management"] --> B["Add Event"]
    A --> C["Edit Event"]
    A --> D["Delete Event"]
    B --> E["TimelineService.addEvent()"]
    C --> F["TimelineService.editEvent()"]
    D --> G["TimelineService.deleteEvent()"]
    E --> H["Update Entity Data"]
    F --> H
    G --> H
    H --> I["Persist to Database"]
```

Sources: [bibisco/app/services/TimelineService.js:301-354]()

Timeline events can be:
- Added to any supported entity (characters, locations, objects, settings, groups)
- Edited to change time, description, or other attributes
- Deleted when no longer needed
- Filtered in the timeline view to focus on specific entity types

## Analysis Tools

The analysis tools provide writers with insights into their work by visualizing various aspects of the novel's structure and content.

### Analysis Data Flow

```mermaid
flowchart TD
    A["AnalysisService"] --> B["Data Collection"]
    B --> C["Chapter Data"]
    B --> D["Character Data"]
    B --> E["Location Data"]
    B --> F["Strand Data"]
    B --> G["Point of View Data"]
    B --> H["Object Data (Supporter Edition)"]
    C --> I["Chapter Length Analysis"]
    D --> J["Character Distribution Analysis"]
    E --> K["Location Distribution Analysis"]
    F --> L["Strand Distribution Analysis"]
    G --> M["Point of View Analysis"]
    H --> N["Object Distribution Analysis"]
    I --> O["Analysis Visualizations"]
    J --> O
    K --> O
    L --> O
    M --> O
    N --> O
```

Sources: [bibisco/app/services/AnalysisService.js:33-81](), [bibisco/app/components/analysis/analysis.html:1-36]()

The analysis system provides several types of visualizations:

| Analysis Type | Description | Data Source |
|---------------|-------------|-------------|
| Chapter Length | Visualizes word count per chapter and parts | `getChaptersLength()` |
| Character Distribution | Shows character appearances across chapters | `getCharacterChapterDistribution()` |
| Character Appearances | Lists chronological appearances of each character | `getCharactersListOfAppearance()` |
| Location Distribution | Shows location usage across chapters | `getLocationChapterDistribution()` |
| Strand Distribution | Shows narrative strand distribution | `getStrandChapterDistribution()` |
| Point of View Distribution | Analyzes narration perspective usage | `getPointOfViewChapterDistribution()` |
| Object Distribution* | Shows object appearances in chapters | `getObjectChapterDistribution()` |
| Object Appearances* | Lists chronological appearances of objects | `getObjectsListOfAppearance()` |

*Available only in Supporter Edition

Sources: [bibisco/app/services/AnalysisService.js:82-619](), [bibisco/app/components/analysis/analysis-chapter-length.js:25-177]()

### Key Analysis Implementation Details

1. **Chapter Length Analysis**:
   - Calculates total word and character counts
   - Shows distribution across chapters and parts
   - Visualizes using chart.js bar charts

2. **Character Distribution**:
   - Tracks character appearances across chapters
   - Calculates percentage of chapters where each character appears
   - Provides both visual and tabular representations

3. **Point of View Analysis**:
   - Identifies all point of view types used (1st person, 3rd limited, etc.)
   - Shows distribution across chapters
   - Helps identify inconsistencies in narrative perspective

Sources: [bibisco/app/components/analysis/analysis-chapter-length.html:1-35]()

## Export Functionality

The export system allows writers to create formatted documents from their novel content in various formats including PDF, DOCX, TXT, and EPUB.

### Export Architecture

```mermaid
flowchart TD
    A["Export Process"] --> B["Content Selection"]
    A --> C["Format Selection"]
    B --> D["Chapter Selection"]
    B --> E["Content Options"]
    C --> F["Format Options"]
    D --> G["Content Collection"]
    E --> G
    F --> G
    G --> H["Format-specific Export"]
    H --> I["DOCX Export"]
    H --> J["PDF Export"]
    H --> K["TXT Export"]
    H --> L["EPUB Export"]
    I --> M["Output File"]
    J --> M
    K --> M
    L --> M
```

Sources: [bibisco/app/package.json:69-86]()

The export system provides several configuration options:

| Option Category | Available Settings |
|-----------------|-------------------|
| Content Selection | Chapters, parts, prologue/epilogue inclusion |
| Text Elements | Notes, comments, scene titles, highlighted text |
| Formatting | Line spacing, paragraph spacing, page numbering, TOC |
| Notes Handling | Footnotes, endnotes, chapter-end notes |
| Font Settings | Font size, typeface |

Sources: [bibisco/app/services/BibiscoPropertiesService.js:86-166]()

Export format-specific implementations:
- DOCX: Uses the docx library for Word document generation
- PDF: Uses pdfmake for PDF generation
- TXT: Custom plain text formatting
- EPUB: Uses epub-gen for e-book creation

### Export Configuration Management

The system stores export-related preferences in the application properties:
- Export path preferences
- Page numbering options
- Table of contents format
- Note export handling preferences
- Font and formatting settings

Sources: [bibisco/app/services/BibiscoPropertiesService.js:94-166]()

## Supporter Edition Features

Some advanced features are available only in the Supporter Edition of bibisco:

| Feature | Community Edition | Supporter Edition |
|---------|-------------------|------------------|
| Search & Replace | Yes | Yes |
| Timeline View | Yes | Yes |
| Basic Analysis | Yes | Yes |
| Object Analysis | No | Yes |
| Object Timeline | No | Yes |
| Advanced Export Options | Limited | Full |

Sources: [bibisco/app/components/analysis/analysis.html:19-24](), [bibisco/app/services/AnalysisService.js:75-79]()

## Technical Implementation

### Search and Replace

The search and replace functionality is implemented in `SearchService.js` which handles:
- DOM-based text searching across HTML content
- Regular expression handling with support for case sensitivity and whole word matching
- Transaction management for batch updates
- Backup creation before global replacements

```mermaid
flowchart TD
    A["SearchService"] --> B["search()"]
    A --> C["globalReplace()"]
    B --> D["searchInChapters()"]
    B --> E["searchInArchitecture()"]
    B --> F["searchInStrands()"]
    B --> G["searchInCharacters()"]
    B --> H["searchInLocations()"]
    B --> I["searchInObjects()"]
    B --> J["searchInGroups()"]
    B --> K["searchInNotes()"]
    C --> L["executeGlobalReplace()"]
    L --> M["replaceInChapters()"]
    L --> N["replaceInArchitecture()"]
    L --> O["replaceInStrands()"]
    L --> P["replaceInCharacters()"]
    L --> Q["replaceInLocations()"]
    L --> R["replaceInObjects()"]
    L --> S["replaceInGroups()"]
    L --> T["replaceInNotes()"]
    L --> U["saveDatabase()"]
```

Sources: [bibisco/app/services/SearchService.js:27-766](), [bibisco/app/components/search/search.html:1-285]()

### Analysis Tools

The analysis tools are implemented through:
- `AnalysisService.js`: Core data collection and calculation logic
- Chart.js: Visualization library for rendering graphs
- Angular components: UI components for displaying analysis results

Each analysis type follows a common pattern:
1. Data collection from the respective services
2. Calculation of metrics and statistics
3. Generation of chart configurations
4. Rendering through chart.js and Angular templates

Sources: [bibisco/app/services/AnalysisService.js:16-673](), [bibisco/app/components/analysis/analysis-chapter-length.js:1-178]()

---

# Page: Search and Replace

# Search and Replace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/assets/icons/mac/icon.icns
- bibisco/app/assets/icons/mac/icon.square.icns
- bibisco/app/components/search/search.html
- bibisco/app/components/search/search.js
- bibisco/app/custom_node_modules/findAndReplaceDOMText.js
- bibisco/app/package-lock.json
- bibisco/app/package.json
- bibisco/app/services/BibiscoPropertiesService.js
- bibisco/app/services/SearchService.js
- bibisco/app/services/StrandService.js

</details>



This document describes the global search and replace functionality in bibisco, which allows writers to find and replace text across their entire novel project. This feature helps authors maintain consistency in terminology, character names, and phrasing throughout their work.

## Overview

The search and replace system enables users to search for text across all content in their project, with options to refine searches and perform global text replacements. The system is designed to work with bibisco's rich text content, searching across chapters, scenes, characters, locations, and other project elements.

```mermaid
graph TD
    subgraph "User Interface"
        A["Search Interface"]
        B["Search Results"]
        C["Replace Interface"]
    end
    
    subgraph "Core Services"
        D["SearchService"]
    end
    
    subgraph "External Libraries"
        E["findAndReplaceDOMText"]
    end
    
    subgraph "Project Data"
        F["Chapters/Scenes"]
        G["Characters"]
        H["Architecture"]
        I["Strands/Notes/Groups/Locations/Objects"]
    end
    
    A -->|"Search Request"| D
    D -->|"Use"| E
    D -->|"Search in"| F
    D -->|"Search in"| G
    D -->|"Search in"| H
    D -->|"Search in"| I
    D -->|"Results"| B
    C -->|"Replace Request"| D
    D -->|"Update"| F
    D -->|"Update"| G
    D -->|"Update"| H
    D -->|"Update"| I
```

Sources: [bibisco/app/services/SearchService.js:16-767](), [bibisco/app/components/search/search.js:16-130](), [bibisco/app/custom_node_modules/findAndReplaceDOMText.js:1-270]()

## Search Functionality

The search system allows users to find text throughout their project with several filtering options:

- **Case sensitivity**: Match exact case of search text
- **Whole word**: Match only complete words, not partial matches
- **Search scope**: Option to search only in scenes or across the entire project

### Search Process Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as SearchComponent
    participant SS as SearchService
    participant DOM as findAndReplaceDOMText
    participant DB as ProjectData
    
    User->>UI: Enter search text and options
    User->>UI: Click search button
    UI->>SS: search(text, caseSensitive, wholeWord, onlyScenes)
    SS->>SS: searchInChapters()
    SS->>SS: searchInArchitecture()
    SS->>SS: searchInStrands()
    SS->>SS: searchInMainCharacters()
    SS->>SS: searchInSecondaryCharacters()
    SS->>SS: searchInLocations()
    SS->>SS: searchInObjects()
    SS->>SS: searchInGroups()
    SS->>SS: searchInNotes()
    SS->>DOM: find(dom, text, options)
    DOM->>SS: Return matches
    SS->>UI: Return search results
    UI->>User: Display search results
```

Sources: [bibisco/app/services/SearchService.js:38-55](), [bibisco/app/services/SearchService.js:58-399](), [bibisco/app/components/search/search.js:76-86]()

### Search Interface and Results

The search interface consists of:

1. A text input field for the search query
2. Toggle buttons for case sensitivity and whole word matching
3. Scope selection buttons (scenes only or entire project)
4. A search button

Search results are displayed in a table organized by content type (chapters, characters, locations, etc.) with clickable links to navigate directly to the matching content. Each result shows the number of occurrences found.

Sources: [bibisco/app/components/search/search.html:1-83](), [bibisco/app/components/search/search.html:84-283]()

## Replace Functionality

The replace feature allows users to perform a global replacement of text throughout their project.

### Replace Process Flow

```mermaid
sequenceDiagram
    participant User
    participant UI as SearchComponent
    participant SS as SearchService
    participant PS as ProjectService
    participant DB as ProjectDbConnectionService
    
    User->>UI: Enter search and replacement text
    User->>UI: Click replace button
    UI->>SS: globalReplace(searchText, options, replaceText)
    SS->>User: Display confirmation dialog
    User->>SS: Confirm replacement
    SS->>User: Offer project backup option
    User->>SS: Confirm backup choice
    
    alt With Backup
        SS->>PS: executeBackup()
        PS->>SS: Backup complete
    end
    
    SS->>SS: search(searchText, options)
    SS->>SS: executeGlobalReplace(results, searchText, options, replaceText)
    SS->>SS: replaceInChapters()
    SS->>SS: replaceInArchitecture()
    SS->>SS: replaceInStrands()
    SS->>SS: replaceInMainCharacters() 
    SS->>SS: replaceInSecondaryCharacters()
    SS->>SS: replaceInLocations()
    SS->>SS: replaceInObjects()
    SS->>SS: replaceInGroups()
    SS->>SS: replaceInNotes()
    SS->>DB: saveDatabase()
    SS->>UI: Notify replacement complete
    UI->>User: Show completion message
```

Sources: [bibisco/app/services/SearchService.js:401-437](), [bibisco/app/services/SearchService.js:440-759](), [bibisco/app/components/search/search.js:88-96]()

### Safety Features

Before performing a global replace operation, the system provides two safety measures:

1. A confirmation dialog showing the number of occurrences that will be replaced
2. An option to create a backup of the project before making the changes

These safety measures help prevent accidental text replacements and provide a way to recover if the replacement had unintended consequences.

Sources: [bibisco/app/services/SearchService.js:404-437]()

## Implementation Details

### Search Algorithm

The search functionality is built on the following key components:

1. **Regular Expressions**: Used to match text with various options
2. **DOM Parsing**: HTML content is parsed into DOM for accurate text searching
3. **findAndReplaceDOMText Library**: Provides specialized DOM text searching capabilities

The search algorithm follows these steps:

1. Parse the HTML content into a DOM object
2. Create a regular expression based on the search text and options
3. Use findAndReplaceDOMText to search for matches
4. Store the results including occurrence counts and navigation paths
5. Return organized results by content type

For whole word searches, special handling is implemented to account for international characters:

```
const extraAsciiCharacters = '\\u00c0-\\u00d6\\u00d8-\\u00f6\\u00f8-\\u00ff\\u0100-\\u017f\\u0180-\\u024f\\u0370-\\u0373\\u0376-\\u0376\\u037b-\\u037d\\u0388-\\u03ff\\u0400-\\u04FF\\u4E00-\\u9FFF\\u3400-\\u4dbf\\uf900-\\ufaff\\u3040-\\u309f\\uac00-\\ud7af\\u0400-\\u04FF\\u00E4\\u00C4\\u00E5\\u00C5\\u00F6\\u00D6';
const findWholeWordPrefix = '((?<![\\w' + extraAsciiCharacters + '])|(?:^))(';
const findWholeWordSuffix = ')(?![\\w' + extraAsciiCharacters + '])';
```

Sources: [bibisco/app/services/SearchService.js:22-25](), [bibisco/app/services/SearchService.js:29-35](), [bibisco/app/services/SearchService.js:704-748]()

### Replace Algorithm

The replace algorithm builds upon the search functionality:

1. Perform a search to find all occurrences
2. For each occurrence:
   - Extract the HTML content
   - Replace the text using the findAndReplaceDOMText library
   - Update word and character counts
   - Update the entity in the database

The system uses a transaction-like approach where all changes are made in memory first, and then the database is saved at the end of the operation.

Sources: [bibisco/app/services/SearchService.js:462-690](), [bibisco/app/services/SearchService.js:693-703]()

### Entity Types Supported

The search and replace functionality works across all content types in bibisco:

| Entity Type | Description | Service Used |
|-------------|-------------|--------------|
| Chapters | Including scenes, chapter reason, and notes | ChapterService |
| Architecture | Premise, fabula, setting, and global notes | ArchitectureService |
| Strands | Plot threads or storylines | StrandService |
| Main Characters | All character details including personal data, psychology, etc. | MainCharacterService |
| Secondary Characters | Secondary character descriptions | SecondaryCharacterService |
| Locations | Setting descriptions | LocationService |
| Objects | Important object descriptions | ObjectService |
| Groups | Group descriptions | GroupService |
| Notes | Project notes | NoteService |

Sources: [bibisco/app/services/SearchService.js:58-399](), [bibisco/app/services/SearchService.js:440-690]()

## Integration with Project Data

The search and replace system integrates with bibisco's data model by accessing entities through their respective service classes:

```mermaid
graph TD
    SS["SearchService"]
    PS["ProjectService"]
    PDBS["ProjectDbConnectionService"]
    CS["ChapterService"]
    AS["ArchitectureService"]
    StS["StrandService"]
    MCS["MainCharacterService"]
    SCS["SecondaryCharacterService"]
    LS["LocationService"]
    OS["ObjectService"]
    GS["GroupService"]
    NS["NoteService"]
    WCS["WordCharacterCountService"]
    
    SS -->|"Use"| CS
    SS -->|"Use"| AS
    SS -->|"Use"| StS
    SS -->|"Use"| MCS
    SS -->|"Use"| SCS
    SS -->|"Use"| LS
    SS -->|"Use"| OS
    SS -->|"Use"| GS
    SS -->|"Use"| NS
    SS -->|"Use"| WCS
    SS -->|"Backup"| PS
    SS -->|"Save Changes"| PDBS
```

When performing a replace operation, each service's `updateWithoutCommit` method is used to update the entity without immediately saving the database. After all replacements are made, the `saveDatabase` method of `ProjectDbConnectionService` is called to commit all changes at once.

This approach ensures that all changes are applied as a single transaction, maintaining the consistency of the project data.

Sources: [bibisco/app/services/SearchService.js:16-19](), [bibisco/app/services/SearchService.js:440-456](), [bibisco/app/services/StrandService.js:79-81]()

## User Experience Considerations

Several features enhance the user experience of the search and replace functionality:

1. **Navigation to Results**: Each search result is clickable, allowing users to navigate directly to the content containing the match
2. **Result Highlighting**: The rich text editor highlights the search term when navigating to content from search results
3. **Replace Mode Toggle**: Users can toggle the replace toolbar on/off as needed
4. **Operation Feedback**: The system provides feedback on the number of occurrences found and replaced
5. **Project Backup Option**: Users can choose to create a project backup before performing replacements

These features make the search and replace functionality both powerful and safe to use, allowing writers to maintain consistency throughout their work without risking accidental data loss.

Sources: [bibisco/app/components/search/search.html:54-76](), [bibisco/app/components/search/search.js:109-112](), [bibisco/app/services/SearchService.js:404-422]()

---

# Page: Timeline View

# Timeline View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/common/forms/button-back/button-back.html
- bibisco/app/components/project-home/project-home.html
- bibisco/app/components/project-home/project-home.js
- bibisco/app/components/project-home/project-title.js
- bibisco/app/components/project/open-project.html
- bibisco/app/components/timeline/timeline-element.html
- bibisco/app/components/timeline/timeline-element.js
- bibisco/app/components/timeline/timeline.html
- bibisco/app/components/timeline/timeline.js

</details>



## Purpose and Overview

The Timeline View in bibisco provides a chronological visualization of story elements, allowing authors to track the temporal flow of their novel. This feature organizes scenes and other narrative elements in a vertical timeline, making it easier to understand the sequence of events and maintain narrative consistency.

The Timeline View is specifically focused on the chronological arrangement of narrative elements, not to be confused with [Narrative Structure](#4.4) which deals with the overall architecture of your story.

Sources: [bibisco/app/components/timeline/timeline.html](), [bibisco/app/components/timeline/timeline.js]()

## Key Components and Architecture

The Timeline View is built using two primary components that work together to render the chronological display:

```mermaid
graph TD
    A["TimelineController"] -->|"manages"| B["timeline component"]
    B -->|"contains"| C["timelineelement components"]
    D["TimelineService"] -->|"provides data to"| A
    E["GroupService"] -->|"filters"| A
    
    A -->|"populates"| F["self.timeline array"]
    F -->|"rendered by"| B
```

**Timeline Component Hierarchy**

Sources: [bibisco/app/components/timeline/timeline.html:11-16](), [bibisco/app/components/timeline/timeline.js:15-21]()

### Timeline Controller

The `TimelineController` serves as the primary controller for the Timeline View. It:
- Initializes the timeline data through the `TimelineService`
- Handles filtering by groups
- Manages the display of timeline elements

The controller also handles the application of group filters through the `applyFilterGroup()` function, which filters timeline elements based on the selected group.

Sources: [bibisco/app/components/timeline/timeline.js:22-51]()

### Timeline Elements

Each item in the timeline is represented by a `timelineelement` component. These elements display:
- Date and time information (including day of week if available)
- Element title and type
- Related information based on the element type (characters, locations, objects)
- Navigation options to the associated scene or element

The timeline elements are visually distinguished by color-coded badges, with the color determined by the element's position in the timeline (modulo 12).

Sources: [bibisco/app/components/timeline/timeline-element.html:1-39](), [bibisco/app/components/timeline/timeline-element.js:15-38]()

## Timeline Data Structure

The Timeline View organizes various types of novel elements chronologically. These elements can include:

```mermaid
classDiagram
    class "TimelineElement" {
        type: String
        time: Date
        timegregorian: Boolean
        dayofweek: String
        sceneyear: String
        title: String
        id: String
        characters: String
        locationname: String
        objects: String
        chapterpositiondescription: String
        chaptertitle: String
        description: String
    }

    "TimelineElement" <|-- "Scene"
    "TimelineElement" <|-- "Architecture"
    "TimelineElement" <|-- "Character"
    "TimelineElement" <|-- "Location"
    "TimelineElement" <|-- "Object"
    "TimelineElement" <|-- "Group"
```

**Timeline Element Data Structure**

Each timeline element contains different information based on its type:
- **Scenes**: Chapter information, characters, location, objects
- **Architecture elements**: Setting information
- **Characters**: Character description (main or secondary)
- **Locations**: Location description
- **Objects**: Object description
- **Groups**: Group description

Sources: [bibisco/app/components/timeline/timeline-element.html:5-24]()

## Data Flow and Integration

The Timeline View integrates with other components of the bibisco application through a series of service interactions:

```mermaid
sequenceDiagram
    participant TC as "TimelineController"
    participant TS as "TimelineService"
    participant GS as "GroupService"
    participant UI as "Timeline View UI"
    
    TC->>TS: getTimeline()
    TS-->>TC: fullTimeline data
    TC->>GS: isElementInGroup(element.type, element.id, groupFilter.key)
    GS-->>TC: filtering result
    TC->>UI: update timeline display
    UI->>UI: render timelineelements
```

**Timeline Data Flow Sequence**

The controller follows this sequence of operations:
1. Initializes and registers with the application's page system
2. Fetches timeline data from `TimelineService`
3. Applies any group filtering to the timeline data
4. Renders the filtered timeline using the `timelineelement` components

Sources: [bibisco/app/components/timeline/timeline.js:25-50]()

## Group Filtering

The Timeline View supports filtering by groups, which allows authors to focus on specific narrative threads or character arcs. The filtering mechanism works as follows:

1. The group filter is stored in `$rootScope.groupFilter`
2. When a filter is applied, the controller calls `applyFilterGroup()`
3. Each element is checked against the selected group using `GroupService.isElementInGroup()`
4. Only elements that belong to the selected group are included in the displayed timeline

If no group filter is applied or "All" is selected, the complete timeline is displayed.

Sources: [bibisco/app/components/timeline/timeline.js:37-50](), [bibisco/app/components/timeline/timeline.html:1-4]()

## Timeline Element Display

Each timeline element is displayed with a consistent structure that provides key information about the element:

| Section | Description |
|---------|-------------|
| Date/Time | Shows the date and time of the element with day of week if available |
| Title | Element title with a link to the actual element (for scenes) |
| Details | Specific information based on element type |
| Chapter | For scenes, shows the chapter title and position |
| Characters | For scenes, lists the characters present |
| Location | For scenes, shows the location name |
| Objects | For scenes, lists the objects present |

The timeline uses a vertical display with elements arranged in chronological order, visually connected with a line and distinguished by color-coded badges.

Sources: [bibisco/app/components/timeline/timeline-element.html:1-39]()

## Timeline Navigation

The Timeline View allows direct navigation to scenes and other elements:

1. Clicking on a scene title navigates to the scene view using the `showScene()` function
2. The navigation path is constructed as `/timeline/chapters/{chapterid}/scenes/{id}/default`

This integration with the navigation system allows authors to quickly access and edit the elements shown in the timeline.

Sources: [bibisco/app/components/timeline/timeline-element.js:35-37](), [bibisco/app/components/timeline/timeline-element.html:11-12]()

## Empty Timeline Handling

When no timeline elements are available, the component displays a message to inform the user that the timeline is empty, using the `jumbotronbutton` component.

Sources: [bibisco/app/components/timeline/timeline.html:6-9]()

## Integration with Project Home

The Timeline View is part of the broader project management system in bibisco. It's available from the project home page and complements other novel organization features such as Chapters, Characters, Locations, and Narrative Structure.

Sources: [bibisco/app/components/project-home/project-home.html:1-186]()

---

# Page: Analysis Tools

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/analysis/analysis-chapter-length.html
- bibisco/app/components/analysis/analysis-chapter-length.js
- bibisco/app/components/analysis/analysis.html
- bibisco/app/components/common/uielements/words-characters-counter/words-characters-counter.html
- bibisco/app/services/AnalysisService.js
- bibisco/app/services/TimelineService.js

</details>



## Purpose and Scope

The Analysis Tools system in bibisco provides authors with statistical insights and visualizations about their novel's structure and content. This system helps writers track word count distribution, character appearances, locations usage, point of view patterns, and other important narrative elements across the entire work. These tools support data-driven decision making during the writing and revision process.

This page documents the technical implementation of the Analysis Tools system, including the core service, the various analysis components, and how data flows through the system.

For information about the Timeline View feature, which complements these analysis tools, see [Timeline View](#5.2). For details on exporting the analysis data, see [Export Functionality](#5.4).

## System Overview

The Analysis Tools system gathers data from various elements of a novel (chapters, scenes, characters, locations, etc.) and processes this information to generate statistical analyses and visualizations. The system is composed of a core service (`AnalysisService`) and several analysis components that display specific types of analyses.

```mermaid
flowchart TD
    A["AnalysisService"] --> B["Chapter Length Analysis"]
    A --> C["Character Distribution Analysis"]
    A --> D["Character Appearances Analysis"]
    A --> E["Location Distribution Analysis"]
    A --> F["Strand Distribution Analysis"]
    A --> G["Point of View Distribution Analysis"]
    A --> H["Object Distribution Analysis*"]
    A --> I["Object Appearances Analysis*"]
    
    J["ChapterService"] --> A
    K["MainCharacterService"] --> A
    L["SecondaryCharacterService"] --> A
    M["LocationService"] --> A
    N["StrandService"] --> A
    O["ObjectService*"] --> A
    
    subgraph "Data Sources"
        J
        K
        L
        M
        N
        O
    end
    
    subgraph "Analysis Components"
        B
        C
        D
        E
        F
        G
        H
        I
    end
    
    P["UI Components (Charts)"] --> B
    P --> C
    P --> D
    P --> E
    P --> F
    P --> G
    P --> H
    P --> I
    
    style A stroke-width:2px
    
    classDef supporterOnly fill:#f9f9f9,stroke-dasharray: 5 5
    class H,I,O supporterOnly
```

*Note: Components marked with an asterisk (*) are only available in the Supporter Edition.*

Sources: [app/services/AnalysisService.js:16-33](), [app/components/analysis/analysis.html:1-36]()

## Core Analysis Service

The `AnalysisService` is the central component that provides methods for analyzing various aspects of a novel. The service loads and processes data from different sources to generate statistical analyses.

### Service Initialization

The service initializes by loading data from multiple sources:

```mermaid
sequenceDiagram
    participant AS as "AnalysisService"
    participant CS as "ChapterService"
    participant MCS as "MainCharacterService"
    participant SCS as "SecondaryCharacterService"
    participant LS as "LocationService"
    participant SS as "StrandService"
    participant OS as "ObjectService"
    
    Note over AS: init() method
    AS->>CS: getChaptersWithPrologueAndEpilogue()
    CS-->>AS: chapters
    loop for each chapter
        AS->>CS: getScenes(chapterId)
        CS-->>AS: scenes
    end
    
    AS->>CS: getPartsCount()
    CS-->>AS: partsCount
    alt partsCount > 0
        AS->>CS: getParts()
        CS-->>AS: parts
    end
    
    AS->>MCS: getMainCharacters()
    MCS-->>AS: mainCharacters
    AS->>SCS: getSecondaryCharacters()
    SCS-->>AS: secondaryCharacters
    AS->>LS: getLocations()
    LS-->>AS: locations
    AS->>SS: getStrands()
    SS-->>AS: strands
    
    alt isSupporterOrTrial()
        AS->>OS: getObjects()
        OS-->>AS: objects
    end
```

Sources: [app/services/AnalysisService.js:36-80]()

### Analysis Methods

The `AnalysisService` provides several methods to perform different types of analyses:

| Method | Description | Returns |
|--------|-------------|---------|
| `getChaptersLength()` | Analyzes word and character count per chapter | Chapter positions, words per chapter, total words/characters, part information |
| `getCharacterChapterDistribution()` | Analyzes character presence across chapters | Character presence matrix, percentage of chapters each character appears in |
| `getLocationChapterDistribution()` | Analyzes location usage across chapters | Location presence matrix, percentage of chapters each location appears in |
| `getStrandChapterDistribution()` | Analyzes strand distribution across chapters | Strand presence matrix, percentage of chapters each strand appears in |
| `getPointOfViewChapterDistribution()` | Analyzes POV usage across chapters | POV presence matrix, percentage of chapters each POV is used in |
| `getCharactersListOfAppearance()` | Creates chronological list of character appearances | Sorted list of appearances with chapter, scene, location details |
| `getObjectChapterDistribution()`* | Analyzes object presence across chapters | Object presence matrix, percentage of chapters each object appears in |
| `getObjectsListOfAppearance()`* | Creates chronological list of object appearances | Sorted list of appearances with chapter, scene, location details |

*Available only in Supporter Edition

Sources: [app/services/AnalysisService.js:82-143](), [app/services/AnalysisService.js:145-223](), [app/services/AnalysisService.js:225-284](), [app/services/AnalysisService.js:286-341](), [app/services/AnalysisService.js:343-398](), [app/services/AnalysisService.js:400-518](), [app/services/AnalysisService.js:520-663]()

## Analysis Types

### Chapter Length Analysis

The Chapter Length Analysis provides statistics on word count distribution across chapters and parts (if enabled). It visualizes the word count for each chapter using a bar chart.

```mermaid
classDiagram
    class AnalysisService {
        +getChaptersLength()
    }
    
    class AnalysisChapterLengthController {
        -translations
        -labels[]
        -data[]
        -partslabels[]
        -partsdata[]
        -partsenabled
        -total
        -totalcharacters
        -partsdelimiters[]
        +$onInit()
        -populateChapters()
        -populateParts()
        -calculateOptions()
        -createPartAnnotation()
    }
    
    class ChapterService {
        +getChapterPositionDescription()
    }
    
    AnalysisService --> AnalysisChapterLengthController : provides data
    ChapterService --> AnalysisChapterLengthController : provides chapter information
```

The process flow for generating chapter length analysis:

1. `AnalysisService.getChaptersLength()` calculates word counts per chapter
2. This data is passed to the `AnalysisChapterLengthController` during initialization
3. The controller processes the data to generate chart labels and values
4. If parts are enabled, part delimiters and part-specific data are also generated
5. Chart options are calculated based on the data to ensure appropriate scaling
6. The data is visualized using a bar chart in the template

Sources: [app/services/AnalysisService.js:82-143](), [app/components/analysis/analysis-chapter-length.js:16-178](), [app/components/analysis/analysis-chapter-length.html:1-35]()

### Distribution Analyses

The distribution analyses (character, location, strand, point of view, and object) share a common structure and logic. They show which elements appear in which chapters, presented as a matrix with presence indicators.

The core data structure returned by these analyses contains:
- `chapterscount`: Total number of chapters
- `chapterspositions`: Array of chapter positions
- `items`: Array of analyzed elements, each containing:
  - `label`: Element name
  - `presence`: Array of presence indicators (1 if present, 0 if not)
  - `percentage`: Percentage of chapters in which the element appears

For example, the character distribution analysis implementation:

```mermaid
sequenceDiagram
    participant AS as "AnalysisService"
    participant AC as "Analysis Component"
    
    AC->>AS: getCharacterChapterDistribution()
    activate AS
    Note over AS: Initialize variables
    
    loop for each character
        Note over AS: Create presence array
        loop for each chapter
            AS->>AS: isCharacterInChapter(characterId, chapterId)
            Note over AS: Check if character appears in any scene
        end
        Note over AS: Calculate percentage and create item
    end
    
    AS-->>AC: {chapterscount, chapterspositions, items}
    deactivate AS
    
    Note over AC: Render distribution matrix
```

The object, location, strand, and point of view distribution analyses follow a similar pattern, with specific methods for checking presence in chapters.

Sources: [app/services/AnalysisService.js:145-223](), [app/services/AnalysisService.js:225-284](), [app/services/AnalysisService.js:286-341](), [app/services/AnalysisService.js:343-398](), [app/services/AnalysisService.js:400-518]()

### Appearance Lists

The appearance list analyses (for characters and objects) provide chronological lists of when each element appears in the novel. These lists are sorted by time, chapter position, and scene position.

The data structure for appearance lists contains:
- `chapterscount`: Total number of chapters
- `items`: Array of elements, each containing:
  - `label`: Element name
  - `appearances`: Array of appearances, each containing:
    - `chapterposition`: Chapter position
    - `chaptertitle`: Chapter title
    - `location`: Location name
    - `sceneposition`: Scene position
    - `scenetitle`: Scene title
    - `time`: Time information (Date object if gregorian, string otherwise)
    - `timegregorian`: Boolean indicating if time is gregorian

The appearance lists are particularly useful for tracking character movements and object usage throughout the narrative.

Sources: [app/services/AnalysisService.js:520-663](), [app/services/AnalysisService.js:584-619]()

## Data Processing

The `AnalysisService` employs several helper methods to process and organize data for analysis:

### Character and Object Detection

To determine if a character or object appears in a chapter, the service checks all scenes in the chapter:

```mermaid
flowchart TD
    A["isCharacterInChapter(characterId, chapterId)"] --> B["Get scenes for chapter"]
    B --> C["Iterate through scenes"]
    C --> D{"Is character in scene?"}
    D -- Yes --> E["Return 1 (present)"]
    D -- No --> F["Continue to next scene"]
    F --> C
    C -- All scenes checked --> G["Return 0 (not present)"]
```

Similar logic applies to detecting locations, objects, strands, and point of view in chapters.

Sources: [app/services/AnalysisService.js:211-223](), [app/services/AnalysisService.js:272-284](), [app/services/AnalysisService.js:329-341](), [app/services/AnalysisService.js:386-398](), [app/services/AnalysisService.js:504-518]()

### Appearance Sorting

The `sortAppearances` method ensures that appearance lists are properly ordered:

1. Items with time information come after items without time
2. For items with time, gregorian dates come after non-gregorian
3. Gregorian dates are sorted chronologically
4. Non-gregorian time strings are sorted alphabetically
5. If times are equal, sort by chapter position (prologue first, epilogue last)
6. If chapter positions are equal, sort by scene position

This complex sorting ensures that the chronology of the narrative is preserved in the analysis.

Sources: [app/services/AnalysisService.js:586-619]()

## Integration with UI Components

The Analysis Tools system integrates with UI components through Angular directives. The main analysis page (`analysis.html`) includes several analysis components that visualize different aspects of the novel.

```mermaid
flowchart TB
    A["analysis.html"] --> B["analysischapterlength"]
    A --> C["analysischaracterdistribution"]
    A --> D["analysischaractersappearances"]
    A --> E["analysislocationdistribution"]
    A --> F["analysisobjectdistribution*"]
    A --> G["analysisobjectappearances*"]
    A --> H["analysisstranddistribution"]
    A --> I["analysispovdistribution"]
    
    subgraph "Analysis Components"
        B
        C
        D
        E
        F
        G
        H
        I
    end
    
    J["Angular Chart.js"] --- B
    J --- C
    J --- D
    J --- E
    J --- F
    J --- G
    J --- H
    J --- I
    
    classDef supporterOnly stroke-dasharray: 5 5
    class F,G supporterOnly
```

Each analysis component:
1. Injects the `AnalysisService`
2. Calls the appropriate analysis method during initialization
3. Processes the data for visualization
4. Uses Angular Chart.js to render charts and visual elements

The word count component (`words-characters-counter`) is used throughout the application to display word and character counts.

Sources: [app/components/analysis/analysis.html:1-36](), [app/components/analysis/analysis-chapter-length.js:16-178](), [app/components/common/uielements/words-characters-counter/words-characters-counter.html:1-2]()

## Supporter Edition Features

Certain analysis features are only available in the Supporter Edition:

1. Object distribution analysis - Shows which objects appear in which chapters
2. Object appearances analysis - Provides a chronological list of object appearances

These features are gated using the `SupporterEditionChecker.isSupporterOrTrial()` method, which determines if the current user has access to these premium features.

Sources: [app/services/AnalysisService.js:77-79](), [app/components/analysis/analysis.html:19-24]()

## Relationship with Timeline View

The Analysis Tools system shares some functionality with the Timeline View feature (documented in [Timeline View](#5.2)). The `TimelineService` uses similar logic to sort and organize chronological events but is focused on timeline visualization rather than statistical analysis.

Key relationships:
- Both systems track character and object appearances across scenes
- Both handle time information (gregorian and non-gregorian)
- Both implement similar sorting logic for chronological ordering
- Timeline view provides a chronological perspective, while Analysis Tools provide statistical insights

Sources: [app/services/TimelineService.js:16-414]()

## Technical Implementation Details

The Analysis Tools system uses several technical approaches worth noting:

### Lazy Loading

The `ObjectService` is lazily loaded using Angular's `$injector` service to avoid circular dependencies:

```javascript
getObjectService: function () {
  if (!ObjectService) {
    ObjectService = $injector.get('ObjectService');
  }
  return ObjectService;
}
```

Sources: [app/services/AnalysisService.js:665-670]()

### Data Caching

Data is loaded and cached during service initialization to improve performance. This includes:
- Chapters and scenes
- Main and secondary characters
- Locations and strands
- Objects (for Supporter Edition)

This approach minimizes database queries when performing multiple analyses.

Sources: [app/services/AnalysisService.js:36-80]()

### Chart Configuration

The analysis components provide detailed chart configuration options to ensure proper visualization:

```javascript
calculateOptions: function(max, xAxesLabelString) {
  // Configuration logic for chart options
  // Adjusts scales based on data values
}
```

This ensures that charts are properly scaled regardless of the amount of data.

Sources: [app/components/analysis/analysis-chapter-length.js:124-177]()

## Conclusion

The Analysis Tools system provides valuable statistical insights into a novel's structure and content. By analyzing various elements (chapters, characters, locations, etc.), the system helps writers identify patterns, ensure balanced distribution, and understand their work from a data-driven perspective.

The modular architecture of the system allows for easy expansion with new types of analyses, and the integration with other bibisco features creates a comprehensive toolset for novel writing and revision.

---

# Page: Export Functionality

# Export Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/contextual-tip/tips/analysisTip.html
- bibisco/app/components/contextual-tip/tips/timelineTip.html
- bibisco/app/db/bibisco.json
- bibisco/app/services/DocxExporterService.js
- bibisco/app/services/ExportService.js
- bibisco/app/services/PdfExporterService.js

</details>



## Introduction

The Export Functionality in bibisco allows writers to export their novels and project data into various document formats for sharing, printing, or backup purposes. This page documents the system architecture, configuration options, and export process flow of the export subsystem.

For information about project import and export options, see [Import and Export](#7.2). For information about project backup functionality, see [Project Management](#7).

Sources: [bibisco/app/services/ExportService.js:17-48]()

## Export System Architecture

The export functionality is built around a central `ExportService` that coordinates the export process with specialized format exporters. The service provides a uniform interface regardless of the target format.

```mermaid
graph TD
    ES["ExportService"] --> DE["DocxExporterService"]
    ES --> PE["PdfExporterService"] 
    ES --> TE["TxtExporterService"]
    ES --> AE["Project Export (Archive)"]
    
    DE --> DF["DOCX File (.docx)"]
    PE --> PF["PDF File (.pdf)"]
    TE --> TF["TXT File (.txt)"]
    AE --> AF["BIBISCO2 Archive (.bibisco2)"]
    
    ES --> CG["Content Generation"]
    CG --> NC["Novel Content"]
    CG --> PC["Project Content"]
    CG --> MC["Character Content"]
    CG --> OC["Other Content"]
    
    ES --> EC["Export Configuration"]
    EC --> FS["Font Settings"]
    EC --> PS["Page Layout"]
    EC --> NS["Note Handling"]
    EC --> TS["TOC Settings"]
```

The ExportService provides several key methods for different export formats:
- `exportPdf()`: Exports to PDF format
- `exportWord()`: Exports to DOCX format
- `exportTxt()`: Exports to plain text format
- `exportArchive()`: Creates a bibisco project archive

Format-specific exporters (DocxExporterService, PdfExporterService, TxtExporterService) handle the conversion of HTML content to the respective output formats.

Sources: [bibisco/app/services/ExportService.js:49-72](), [bibisco/app/services/DocxExporterService.js:16-27](), [bibisco/app/services/PdfExporterService.js:16-64]()

## Export Process Flow

The export process involves converting project content to HTML, then transforming that HTML into the target format.

```mermaid
sequenceDiagram
    participant User
    participant ES as ExportService
    participant CG as Content Generator
    participant FE as Format Exporter
    participant FS as FileSystem
    
    User->>ES: export(filter, path, exporter, fileext, callback)
    ES->>ES: calculateExportFilePath()
    ES->>CG: Generate HTML content based on filter
    Note over CG: createNovelHtml(), createProjectHtml(), etc.
    CG->>ES: Return HTML content
    ES->>FE: exporter.export(files, callback)
    Note over FE: Parse HTML and convert to target format
    FE->>FS: FileSystemService.writeFileSync()
    ES->>FS: Show file in folder (ipc.send)
    FS->>User: Open folder with exported file
```

When a user initiates an export, the following steps occur:
1. ExportService determines what content to export based on the export filter
2. The service generates appropriate HTML content using specific creation methods
3. The HTML is passed to the appropriate format exporter
4. The exporter parses the HTML and converts it to the target format
5. The resulting file is saved to disk and shown to the user

Sources: [bibisco/app/services/ExportService.js:93-345]()

## Export Content Options

The system provides flexible options for what content to export, controlled by the `exportfilter` parameter.

```mermaid
graph TD
    EO["Export Content Options"] --> CE["Content Filter"]
    
    CE --> NO["Novel"]
    CE --> PR["Project"]
    CE --> NP["Novel + Project"]
    CE --> IE["Individual Elements"]
    
    IE --> CH["Chapter/Part"]
    IE --> PL["Prologue"]
    IE --> EP["Epilogue"]
    IE --> MC["Main Character"]
    IE --> SC["Secondary Character"]
    IE --> LO["Location"]
    IE --> AR["Architecture"]
    IE --> ST["Strand"]
    IE --> OB["Object"]
    IE --> GR["Group"]
    IE --> NT["Note"]
    IE --> TM["Timeline"]
```

The export filter determines what content is included and how it's structured:

| Export Filter Type | ID | Description |
|------------|----------|------------|
| Novel      | `novel`  | Exports only the novel's narrative content |
| Project    | `project` | Exports project components (characters, locations, etc.) |
| Novel + Project | `novel_project` | Exports both novel and project as separate files |
| Part       | `part` | Exports a specific part with its chapters |
| Chapter    | `chapter` | Exports a specific chapter |
| Prologue   | `prologue` | Exports the prologue |
| Epilogue   | `epilogue` | Exports the epilogue |
| Architecture | `architecture` | Exports premise, fabula, setting |
| Main Character | `maincharacter` | Exports a specific main character profile |
| Secondary Character | `secondarycharacter` | Exports a specific secondary character profile |
| Location   | `location` | Exports a specific location description |
| Strand     | `strand` | Exports strands information |
| Object     | `object` | Exports object information (Supporter Edition) |
| Group      | `group` | Exports group information (Supporter Edition) |
| Note       | `note` | Exports a specific note (Supporter Edition) |
| Timeline   | `timeline` | Exports timeline information (Supporter Edition) |

Sources: [bibisco/app/services/ExportService.js:127-331]()

## Configuration Options

The export system provides extensive configuration options stored in the application properties:

### Format Settings

| Setting | Property Name | Description |
|---------|---------------|-------------|
| Font | `font` | Font family (Garamond, Arial, etc.) |
| Font Size | `exportfontsize` | Text size (8-16pt) |
| Line Spacing | `linespacing` | Space between lines (10-20) |
| Paragraph Spacing | `paragraphspacing` | Space between paragraphs (none, small, medium, large, double) |
| Indent Paragraphs | `indentParagraphEnabled` | Enable first line indentation |
| Scene Separator | `sceneseparator` | How to separate scenes (blank line, etc.) |

### Page Layout Settings

| Setting | Property Name | Description |
|---------|---------------|-------------|
| Page Number Position | `pagenumberposition` | Location of page numbers (header, footer) |
| Page Number Alignment | `pagenumberalignment` | Alignment of page numbers (left, center, right, even_odd) |
| Show First Page Number | `showfirstpagenumber` | Whether to show number on first page |
| Page Number Format | `pagenumberformat` | Format of page numbers (number, numberandcount, pageandnumberandcount) |

### Content Options

| Setting | Property Name | Description |
|---------|---------------|-------------|
| Chapter Title Format | `chaptertitleformat` | Format for chapter titles (numbertitle, etc.) |
| Chapter Title Position | `chaptertitleposition` | Alignment of chapter titles (left, center, right) |
| Export Scene Titles | `exportscenetitle` | Whether to include scene titles |
| Scene Title Format | `scenetitleformat` | Format for scene titles |
| Table of Contents Format | `tocformat` | TOC format (none, beginning, end) |
| Table of Contents Title | `toctitle` | Title for the Table of Contents |
| Export Comments | `exportcomments` | Whether to include comments |
| Export Highlighted Text | `exporthighlightedtext` | Whether to preserve highlights |
| Export Unanswered Questions | `exportunansweredquestions` | Whether to include unanswered character questions |

### Note Handling

| Setting | Property Name | Description |
|---------|---------------|-------------|
| DOCX Note Export | `docxnoteexport` | How to handle notes in DOCX (footnote, chapterend, bookend) |
| PDF Note Export | `pdfnoteexport` | How to handle notes in PDF (chapterend, bookend) |
| TXT Note Export | `txtnoteexport` | How to handle notes in TXT (chapterend, bookend) |
| EPUB Note Export | `epubnoteexport` | How to handle notes in EPUB (chapterend, bookend) |

Sources: [bibisco/app/db/bibisco.json:5-615]()

## PDF Export

The PDF export uses the pdfMake library to generate PDF documents from HTML content.

### Key Features

- Font embedding with support for multiple font families
- Line and paragraph spacing control
- Page numbering in header or footer with customizable formats
- Table of contents generation
- Image handling with automatic sizing
- Support for text formatting (bold, italic, underline, etc.)
- Footnote and endnote management

### PDF-Specific Export Process

1. HTML is parsed using htmlparser2
2. Text elements are created with appropriate styling
3. Images are processed and scaled to fit page dimensions
4. A document definition is created with content and formatting settings
5. pdfMake generates the final PDF buffer
6. The buffer is written to disk

Sources: [bibisco/app/services/PdfExporterService.js:67-685]()

## DOCX Export

The DOCX export uses the docx.js library to generate Word documents from HTML content.

### Key Features

- Standard Word document formatting
- Styles for headings, paragraphs, and character formatting
- Page layout including margins and page sizes
- Headers and footers with page numbering
- Table of contents generation
- Image handling with automatic sizing
- Support for footnotes and comments

### DOCX-Specific Export Process

1. HTML is parsed using htmlparser2
2. Document elements are created with appropriate styling
3. Images are processed and scaled to fit page dimensions
4. Footnotes and comments are handled according to settings
5. A complete Word document is assembled with all document parts
6. The document is packed to a buffer and written to disk

Sources: [bibisco/app/services/DocxExporterService.js:28-827]()

## Export Files Naming

Exported files follow a consistent naming pattern that includes the project name, export type, and timestamp:

```
[project_name]_[export_type]_[timestamp].[extension]
```

Where:
- `project_name`: The slugified name of the project
- `export_type`: The type of export (novel, project, chapter, etc.)
- `timestamp`: Date and time formatted as yyyy_mm_dd_HH_MM_ss
- `extension`: File extension (pdf, docx, txt, bibisco2)

For example: `my_novel_project_2023_05_12_15_30_45.pdf`

Sources: [bibisco/app/services/ExportService.js:85-90]()

## Export Data Flow

The following diagram illustrates how data flows through the export system from project database to output file:

```mermaid
graph TD
    subgraph "Project Data"
        PD["Project Database (LokiJS)"]
        PD --> CH["Chapters"]
        PD --> MC["Main Characters"]
        PD --> SC["Secondary Characters"]
        PD --> LO["Locations"]
        PD --> AR["Architecture"]
        PD --> OT["Other Elements"]
    end
    
    subgraph "Export Service"
        PD --> EF["Export Filter Selection"]
        EF --> HC["HTML Content Generation"]
        HC --> HF["HTML Formatting"]
    end
    
    subgraph "Format-Specific Exporters"
        HF --> PE["PdfExporterService.export()"]
        HF --> DE["DocxExporterService.export()"]
        HF --> TE["TxtExporterService.export()"]
        
        PE --> PP["Parse HTML"]
        DE --> DP["Parse HTML"]
        TE --> TP["Parse HTML"]
        
        PP --> PC["Create PDF Elements"]
        DP --> DC["Create DOCX Elements"]
        TP --> TC["Create TXT Content"]
        
        PC --> PG["Generate PDF"]
        DC --> DG["Generate DOCX"]
        TC --> TG["Generate TXT"]
    end
    
    subgraph "Output"
        PG --> PF["PDF File"]
        DG --> DF["DOCX File"]
        TG --> TF["TXT File"]
    end
```

The export process transforms project data from the database into formatted HTML, which is then passed to format-specific exporters that generate the final output files.

Sources: [bibisco/app/services/ExportService.js:93-346](), [bibisco/app/services/DocxExporterService.js:65-728](), [bibisco/app/services/PdfExporterService.js:67-618]()

## Archive Export

In addition to document formats, bibisco provides an archive export function that creates a complete backup of the project:

- Method: `exportArchive(exportpath, callback)`
- File extension: `.bibisco2`
- Contains: Complete project data including text, images, and settings
- Purpose: Project backup and transfer between devices

The archive export is handled directly by the ProjectService rather than through a specialized exporter.

Sources: [bibisco/app/services/ExportService.js:65-71]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- bibisco/app/components/error/error.html
- bibisco/app/components/error/error.js
- bibisco/app/resources/locale-cs.json
- bibisco/app/resources/locale-de.json
- bibisco/app/resources/locale-en.json
- bibisco/app/resources/locale-es.json
- bibisco/app/resources/locale-fr.json
- bibisco/app/resources/locale-it.json
- bibisco/app/resources/locale-pl.json
- bibisco/app/resources/locale-pt-br.json
- bibisco/app/resources/locale-pt-pt.json
- bibisco/app/resources/locale-ru.json
- bibisco/app/resources/locale-sr.json
- bibisco/app/resources/locale-tr.json
- bibisco/app/services/LocaleService.js
- bibisco/app/services/LoggerService.js

</details>



## Purpose and Scope

The Internationalization (i18n) System in bibisco enables the application to support multiple languages, allowing users to interact with the novel writing software in their preferred language. This system handles the translation of all text displayed in the user interface, including buttons, labels, messages, and tooltips. 

This document outlines the architecture and implementation of bibisco's internationalization system, including how language resources are organized, loaded, and applied throughout the application. For information about application settings and user preferences, see the Settings Management page [7.3](#7.3).

## System Architecture

The internationalization system in bibisco is built upon Angular's translation capabilities, with additional functionality to handle dynamic locale switching and integration with Electron.

```mermaid
graph TD
    A["UI Components"] --> B["$translate Service<br>(angular-translate)"]
    B --> C["LocaleService"]
    C --> D["Translation Resources"]
    D --> D1["locale-en.json"]
    D --> D2["locale-fr.json"]
    D --> D3["locale-es.json"]
    D --> D4["locale-de.json"]
    D --> D5["locale-it.json"]
    D --> D6["locale-pt-br.json"]
    D --> D7["locale-ru.json"]
    D --> D8["Other Languages"]
    
    C --> E["BibiscoPropertiesService"]
    E --> F["User Language Preference Storage"]
    
    C --> G["tmhDynamicLocale"]
    G --> H["Angular $locale"]
    
    C --> I["Electron IPC"]
    I --> J["Main Process<br>Context Menu Translations"]
```

**System Flow:**
1. The LocaleService initializes by retrieving the user's language preference from BibiscoPropertiesService
2. The appropriate language resource file is loaded through the $translate service
3. Angular's locale settings are updated via tmhDynamicLocale
4. UI components display text using translation keys through the $translate service
5. Context menu translations are sent to the Electron main process via IPC

Sources:
- [bibisco/app/services/LocaleService.js:16-38]()
- [bibisco/app/resources/locale-en.json:1-120]()

## Supported Languages

Bibisco currently supports the following languages:

| Language Code | Language Name | Resource File |
|---------------|---------------|--------------|
| en            | English       | locale-en.json |
| cs            | Czech         | locale-cs.json |
| de            | German        | locale-de.json |
| es            | Spanish       | locale-es.json |
| fr            | French        | locale-fr.json |
| it            | Italian       | locale-it.json |
| pl            | Polish        | locale-pl.json |
| pt-br         | Portuguese (Brazil) | locale-pt-br.json |
| pt-pt         | Portuguese (Portugal) | locale-pt-pt.json |
| ru            | Russian       | locale-ru.json |
| sr            | Serbian       | locale-sr.json |
| tr            | Turkish       | locale-tr.json |

Sources:
- [bibisco/app/resources/locale-en.json]()
- [bibisco/app/resources/locale-fr.json]()
- [bibisco/app/resources/locale-ru.json]()
- [bibisco/app/resources/locale-pl.json]()
- [bibisco/app/resources/locale-it.json]()
- [bibisco/app/resources/locale-pt-br.json]()
- [bibisco/app/resources/locale-es.json]()
- [bibisco/app/resources/locale-cs.json]()
- [bibisco/app/resources/locale-de.json]()
- [bibisco/app/resources/locale-tr.json]()
- [bibisco/app/resources/locale-sr.json]()

## Translation Resource Files

Translation resources are stored in JSON files located in the `bibisco/app/resources/` directory. Each language has its own file named `locale-[language-code].json`.

### Resource File Structure

Each resource file contains key-value pairs where:
- **Key**: A dot-notation identifier for the text element (e.g., `"jsp.common.button.save"`)
- **Value**: The translated text for that element in the specific language

```json
{
  "Application.anotherBibiscoInstanceIsRunning.title": "bibisco",
  "Application.anotherBibiscoInstanceIsRunning.text": "bibisco is already running!",
  "jsp.common.button.save": "save",
  "jsp.common.button.save.tooltip": "save (ENTER)",
  "save_tooltip": "save (CTRL+S)",
  "save_tooltip_mac": "save (CMD+S)"
}
```

### Key Naming Conventions

Translation keys follow specific conventions:
- **UI component prefixes**: `jsp.`, `js.`, `tag.` identify different types of UI components
- **Common elements**: Often prefixed with `common_`
- **Platform-specific variants**: Suffixed with `_mac` for macOS-specific text (e.g., different keyboard shortcuts)
- **Validation messages**: Prefixed with `validation.`
- **Tooltips**: Often end with `.tooltip`

Sources:
- [bibisco/app/resources/locale-en.json:1-121]()

## LocaleService Implementation

The LocaleService is the central component of the internationalization system, responsible for initializing and managing the application's locale settings.

```mermaid
sequenceDiagram
    participant App as "Application Bootstrap"
    participant LS as "LocaleService"
    participant BPS as "BibiscoPropertiesService"
    participant TS as "$translate Service"
    participant DL as "tmhDynamicLocale"
    participant IPC as "Electron IPC"
    
    App->>LS: Initialize
    LS->>BPS: getProperty('locale')
    BPS-->>LS: Return stored locale
    
    alt No stored locale
        LS->>TS: preferredLanguage()
        TS-->>LS: Return browser locale
        LS->>LS: calculatePreferredLocale()
    end
    
    LS->>TS: use(currentLocale)
    LS->>DL: set(currentLocale)
    
    Note over LS,TS: On $translateChangeSuccess event
    TS->>LS: Trigger event
    LS->>IPC: Send context menu translations
```

### Locale Initialization

When the application starts, LocaleService performs the following steps:

1. Retrieves the stored locale preference from BibiscoPropertiesService
2. If no preference is found, calculates a preferred locale based on the browser's language
3. Applies the selected locale to the Angular translation service
4. Sets Angular's dynamic locale for proper formatting of dates, numbers, etc.

Sources:
- [bibisco/app/services/LocaleService.js:16-36]()

### Translation Event Handling

LocaleService subscribes to Angular's `$translateChangeSuccess` event to perform additional actions when the locale changes:

1. Updates the HTML document's `lang` attribute
2. Translates context menu items and sends them to the Electron main process

Sources:
- [bibisco/app/services/LocaleService.js:38-75]()

## Integration with UI Components

UI components access translations through Angular's translation directives:

1. **Directive-based translations**: Using the `translate` directive in HTML templates
   ```html
   <button>{{ 'jsp.common.button.save' | translate }}</button>
   ```

2. **Dynamic translations**: Using the `$translate` service in JavaScript code
   ```javascript
   $translate('js.bibisco.loading.end.success').then(function(translation) {
     // Use translation
   });
   ```

### Error Messages and Translations

Error pages in bibisco also utilize the translation system to display localized error messages to users:

```html
<h1>
  {{"js.bibisco.loading.end.error" | translate}}
</h1>
```

Sources:
- [bibisco/app/components/error/error.html:1-3]()
- [bibisco/app/components/error/error.js:41-42]()

## Language Selection and Switching

The internationalization system supports:

1. **Initial language selection**: When a user first runs bibisco, they select their preferred language
2. **Project language selection**: Each project can have its own language setting (independent of the application UI language)
3. **Language switching**: Users can change the application language from the settings

When the language is changed, the LocaleService handles:
- Loading the new language resource file
- Updating Angular's locale settings
- Re-translating all UI components
- Updating context menu translations

Sources:
- [bibisco/app/services/LocaleService.js:84-99]()

## Special Handling for Context Menus

Context menus in Electron applications operate in a separate process from the main application UI. To handle this, LocaleService:

1. Translates all context menu items when the locale changes
2. Sends these translations to the Electron main process via IPC

```mermaid
graph TD
    A["LocaleService<br>($translateChangeSuccess event)"] --> B["$translate service"]
    B --> C["Translate context menu items"]
    C --> D["IPC.send('setContextMenuStringTable', ...)"]
    D --> E["Electron Main Process"]
    E --> F["Update context menu templates<br>with new translations"]
```

Sources:
- [bibisco/app/services/LocaleService.js:46-75]()

## Adding New Languages

Adding a new language to bibisco requires:

1. Creating a new translation file (`locale-[language-code].json`)
2. Translating all keys from an existing language file (typically English)
3. Adding the language to the supported languages list

The application automatically detects available languages based on the resource files present in the `resources` directory.

## Logging and Debugging

The internationalization system includes logging to help with debugging:

```javascript
LoggerService.debug('storedLocale = [' + currentLocale + ']');
```

These logs can be useful when troubleshooting issues with translations or locale settings.

Sources:
- [bibisco/app/services/LocaleService.js:25]()
- [bibisco/app/services/LoggerService.js:21-30]()

## Key Functions and Methods

The internationalization system includes several key methods:

1. **Language calculation**: `calculatePreferredLocale()` determines the best language based on browser settings
2. **Language switching**: `changeLanguage(locale)` allows changing the application language
3. **Locale validation**: `isLocaleSupported(locale)` checks if a language is supported
4. **Resource loading**: Angular's `$translate` service handles loading and caching translation resources

Sources:
- [bibisco/app/services/LocaleService.js]()

## Conclusion

Bibisco's internationalization system provides a robust framework for supporting multiple languages throughout the application. By leveraging Angular's translation capabilities and extending them with custom handling for Electron's context menus, the system delivers a seamless multilingual experience for users worldwide.

The design allows for easy addition of new languages and maintains separation between application UI language and project-specific language settings, accommodating the diverse needs of writers around the globe.

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/chapters/chapter-select.js
- bibisco/app/components/common/forms/button-back/button-back.js
- bibisco/app/components/export/export-to-format.html
- bibisco/app/components/export/export-to-format.js
- bibisco/app/components/export/export.html
- bibisco/app/components/project-home/project-title.html
- bibisco/app/components/project/create-project.html
- bibisco/app/components/project/create-project.js
- bibisco/app/components/project/import-project.html
- bibisco/app/components/project/import-project.js
- bibisco/app/components/project/open-project.js
- bibisco/app/components/settings/settings.html
- bibisco/app/components/settings/settings.js

</details>



## Purpose and Scope

This document describes the Project Management system in bibisco, which handles the core functionality related to novel writing projects. This includes project creation, opening, importing, exporting, and configuring project settings. For information about specific novel writing features within a project (such as chapter management or character development), see [Novel Management Features](#4).

## Project Lifecycle

The bibisco application revolves around projects that represent complete novels or writing works. The Project Management system provides the functionality needed throughout a project's lifecycle.

```mermaid
flowchart TD
    A["Start Screen"] --> B["Create Project"]
    A --> C["Open Project"]
    A --> D["Import Project"]
    
    B --> E["Project Home"]
    C --> E
    D --> E
    
    E --> F["Export Project"]
    E --> G["Project Settings"]
    E --> H["Backup Project"]
    
    style A stroke-width:2px
    style E stroke-width:2px
```

Sources: 
- [bibisco/app/components/project/create-project.js:21-92]()
- [bibisco/app/components/project/open-project.js:15-64]()
- [bibisco/app/components/project/import-project.js:15-122]()
- [bibisco/app/components/export/export.html:1-27]()

### Project Creation

Creating a new project is one of the first steps in using bibisco. The project creation process collects essential information to set up a new writing project.

```mermaid
sequenceDiagram
    participant User
    participant "CreateProjectController" as CPC
    participant "ProjectService" as PS
    participant "Database" as DB
    
    User->>CPC: Enter project details
    User->>CPC: Click Save
    CPC->>CPC: Validate form
    CPC->>User: Confirm creation
    User->>CPC: Confirm
    CPC->>PS: create(name, language, author)
    PS->>DB: Store project data
    PS->>CPC: Return success
    CPC->>User: Redirect to Project Home
```

The creation process captures these key elements:
- Project name (required)
- Author name (optional)
- Project language (selected from a comprehensive list of locales)

Sources:
- [bibisco/app/components/project/create-project.js:21-92]()
- [bibisco/app/components/project/create-project.html:1-41]()

### Project Opening and Management

Once projects are created, users can open them from the projects list. From this interface, users can also delete existing projects.

Key aspects of project management include:
- Listing all available projects
- Opening selected projects
- Deleting projects (with confirmation to prevent accidental deletion)
- Editing project details (such as project title)

Sources:
- [bibisco/app/components/project/open-project.js:15-64]()
- [bibisco/app/components/project-home/project-title.html:1-11]()

### Project Import and Export

bibisco provides robust import and export functionality to facilitate project mobility and backup.

#### Project Import

The import functionality allows users to bring in projects created elsewhere or from backups.

Key features:
- Import from .bibisco2 archive files
- Handling of conflicts when importing projects that already exist
- User-friendly file selection process

```mermaid
flowchart TD
    A["Select File"] --> B{"Valid Archive?"}
    B -->|"Yes"| C{"Project Exists?"}
    B -->|"No"| D["Show Error"]
    C -->|"Yes"| E["Confirm Override"]
    C -->|"No"| F["Import Project"]
    E -->|"Confirmed"| G["Import Over Existing Project"]
    E -->|"Canceled"| H["Cancel Import"]
    F --> I["Open Imported Project"]
    G --> I
```

Sources:
- [bibisco/app/components/project/import-project.js:15-122]()
- [bibisco/app/components/project/import-project.html:1-26]()

#### Project Export

The export functionality enables users to create distributable versions of their work in various formats.

Export formats include:
- PDF
- DOCX (Word)
- TXT (Plain text)
- EPub (Supporter Edition)
- Archive (.bibisco2 file for backup or transfer)

Each export type has extensive configuration options for formatting, including:
- Chapter title formatting
- Scene separators
- Page numbering
- Table of contents
- Font selection and sizing
- Line spacing and paragraph formatting

```mermaid
flowchart LR
    A["Export Selection"] --> B["PDF"]
    A --> C["DOCX"]
    A --> D["TXT"]
    A --> E["EPub"]
    A --> F["Archive"]
    
    B & C & D & E --> G["Configure Export Settings"]
    G --> H["Select Output Location"]
    F --> H
    H --> I["Generate Export File"]
```

Sources:
- [bibisco/app/components/export/export.html:1-27]()
- [bibisco/app/components/export/export-to-format.js:15-823]()
- [bibisco/app/components/export/export-to-format.html:1-147]()

## Project Settings

bibisco provides extensive project and application settings that affect how projects are managed and stored.

```mermaid
classDiagram
    class SettingsController {
        +theme
        +zoomLevel
        +selectedLanguage
        +selectedProjectsDirectory
        +selectedBackupDirectory
        +autoSaveEnabled
        +maxBackupNumber
        +autoBackupFrequency
        +autoBackupOnExit
        +defaultElementOpeningMode
        +showElementAfterInsertion
        +save()
    }
    
    class BibiscoPropertiesService {
        +getProperty(key)
        +setProperty(key, value)
    }
    
    class ProjectService {
        +createProjectsDirectory(dir)
        +syncProjectDirectoryWithBibiscoDb()
    }
    
    SettingsController --> BibiscoPropertiesService: uses
    SettingsController --> ProjectService: uses
```

Key project settings include:

1. **Project Storage**
   - Project directory location
   - Backup directory location

2. **Backup Configuration**
   - Auto-backup on exit
   - Auto-backup frequency (never, 30 minutes, 1 hour, 2 hours, 4 hours)
   - Maximum number of backups to retain
   
3. **Auto-Save Configuration**
   - Enable/disable auto-save functionality

4. **User Interface Settings**
   - Default element opening mode (edit/view)
   - Show element after insertion option

5. **Application Settings**
   - Theme selection (classic, dark, high-contrast dark)
   - Zoom level (100%, 115%, 130%)
   - Interface language

Sources:
- [bibisco/app/components/settings/settings.js:15-291]()
- [bibisco/app/components/settings/settings.html:1-119]()

### Project Directory Management

bibisco stores projects in a structured directory system. The application allows users to configure where projects are stored and backed up.

Key features:
- Custom project directory selection
- Separation of project directory from backup directory
- Validation to ensure directories are writable
- Validation to prevent backup directory being the same as projects directory

The project directory contains a special subdirectory named `_internal_bibisco2_projects_db_` where the actual project data is stored.

Sources:
- [bibisco/app/components/settings/settings.js:65-70]()
- [bibisco/app/components/settings/settings.js:212-243]()
- [bibisco/app/components/settings/settings.js:263-271]()

## Integration with Other Components

The Project Management system integrates with other components of bibisco to provide a complete novel writing experience.

```mermaid
flowchart TD
    A["Project Management"] -->|"Creates/Opens"| B["Project Database"]
    
    A -->|"Configures"| C["Application Settings"]
    
    B -->|"Accessed by"| D["Chapter Management"]
    B -->|"Accessed by"| E["Character Services"]
    B -->|"Accessed by"| F["Location Management"]
    B -->|"Accessed by"| G["Export Services"]
    
    C -->|"Affects"| H["UI Rendering"]
    C -->|"Configures"| I["Auto-save Behavior"]
    C -->|"Configures"| J["Backup System"]
    
    style A stroke-width:2px
    style B stroke-width:2px
```

Key integration points include:

1. **File System Integration**
   - Project and backup directory management
   - Import/export file handling
   
2. **Database Management**
   - Creation and initialization of project databases
   - Synchronization of database with project directory
   
3. **User Interface**
   - Project settings affect global UI behavior
   - Project elements display according to configured settings
   
4. **Export System**
   - Project settings influence export behavior and formatting

Sources:
- [bibisco/app/components/settings/settings.js:228-243]() 
- [bibisco/app/components/export/export-to-format.js:754-797]()

## Backup and Recovery

The Project Management system includes robust backup and recovery functionality to prevent data loss.

Key backup features:
- Manual export of projects as archive files
- Automatic backups based on configured frequency
- Option to back up on application exit
- Configurable maximum number of backups

Recovery is handled through:
- Project import functionality
- Ability to override existing projects during import

Sources:
- [bibisco/app/components/settings/settings.js:73-110]()
- [bibisco/app/components/project/import-project.js:78-116]()

## Navigation Between Project Management Components

The Project Management system implements a navigation pattern that provides a cohesive user experience when moving between different components.

```mermaid
flowchart LR
    A["Start Screen"] --> B["Create Project"]
    A --> C["Open Project"]
    A --> D["Import Project"]
    A --> E["Settings"]
    
    B & C & D -->|"On Success"| F["Project Home"]
    
    F -->|"Export"| G["Export Selection"]
    G -->|"Select Format"| H["Configure Export"]
    H -->|"Back"| G
    H -->|"Complete"| F
    
    F -->|"Back"| A
    E -->|"Back"| A
```

Navigation includes:
- Back buttons with keyboard shortcuts (ESC key)
- Confirmation dialogs for unsaved changes
- Breadcrumb-based navigation in multi-step processes

Sources:
- [bibisco/app/components/common/forms/button-back/button-back.js:15-78]()
- [bibisco/app/components/export/export-to-format.js:795-805]()
- [bibisco/app/components/project/create-project.js:70-73]()

## Project Data Structure

Each bibisco project has a well-defined data structure that organizes the novel's content.

| Component | Description |
|-----------|-------------|
| Project Info | Core project metadata (title, author, language) |
| Chapters | Novel chapters including prologue and epilogue |
| Characters | Main and secondary character definitions |
| Locations | Setting locations for the novel |
| Architecture | Novel structure including premise, fabula, etc. |
| Strands | Storyline strands that run through the novel |
| Export Settings | User's preferences for exporting the project |

Projects are stored using LokiJS, a document-oriented database that works with the application's Electron framework.

Sources:
- [bibisco/app/components/project/create-project.js:70-85]()
- [bibisco/app/components/export/export-to-format.js:25-31]()

---

# Page: Project Creation and Opening

# Project Creation and Opening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/main/main.js
- bibisco/app/components/start/start.js
- bibisco/app/components/welcome/welcome.html
- bibisco/app/components/welcome/welcome.js
- bibisco/app/index.js
- bibisco/app/services/ContextService.js
- bibisco/app/services/FileSystemService.js
- bibisco/app/services/ProjectService.js

</details>



This page documents the process of creating new projects and opening existing projects in bibisco. It covers the file system organization, database initialization, and user workflows for project management. For information about importing and exporting projects, see [Import and Export](#7.2).

## Project Lifecycle Overview

Projects in bibisco have a well-defined lifecycle from creation to usage. The following diagram illustrates the high-level process:

```mermaid
flowchart TD
    A["Initial App Start"] --> B{"Is App\nInitialized?"}
    B -->|No| C["Welcome Page\nSetup Projects & Backup Directories"]
    B -->|Yes| D["Start Page"]
    
    D --> E["Create Project"]
    D --> F["Open Project"]
    D --> G["Import Project"]
    
    E --> H["Project Creation Process"]
    F --> I["Project Loading Process"]
    G --> J["Project Import Process"]
    
    H --> K["Project Dashboard"]
    I --> K
    J --> K
    
    K --> L["Exit Project"]
    L --> D
```

Sources:
- [bibisco/app/components/main/main.js:35-90]()
- [bibisco/app/components/start/start.js:22-64]()
- [bibisco/app/services/ProjectService.js:38-47]()

## Initial Setup and Project Directories

Before creating or opening projects, bibisco requires two important directories to be configured:

1. **Projects Directory**: Where all project data is stored
2. **Backup Directory**: Where automated backups are saved

These directories are configured during the first launch of the application and can be repaired if they become inaccessible.

```mermaid
flowchart TD
    A["Main Component"] --> B{"Is current version\ninitialized?"}
    B -->|No| C["Navigate to Welcome Page"]
    B -->|Yes| D{"Do Projects & Backup\nDirectories exist?"}
    D -->|No| C
    D -->|Yes| E["Navigate to Start Page"]
    
    C --> F["Accept License"]
    F --> G["Select Language"]
    G --> H["Configure Projects Directory"]
    H --> I["Configure Backup Directory"]
    I --> J["Initialize Dictionary"]
    J --> E
```

Sources:
- [bibisco/app/components/main/main.js:35-90]()
- [bibisco/app/components/welcome/welcome.js:33-175]()
- [bibisco/app/components/welcome/welcome.html:1-85]()

### Directory Structure

The Projects Directory contains an internal folder (`_internal_bibisco2_projects_db_`) where all projects are stored in separate subdirectories named by their UUID.

```mermaid
graph TD
    A["Selected Projects Directory"] --> B["_internal_bibisco2_projects_db_"]
    B --> C1["Project1 (UUID)"]
    B --> C2["Project2 (UUID)"]
    B --> C3["Project3 (UUID)"]
    
    C1 --> D1["Database Files"]
    C1 --> E1["Images Directory"]
    
    A2["Selected Backup Directory"] --> F1["ProjectName_UUID_timestamp.bibisco2"]
    A2 --> F2["ProjectName_UUID_timestamp.bibisco2"]
```

Sources:
- [bibisco/app/services/ProjectService.js:339-357]()
- [bibisco/app/services/FileSystemService.js:49-52]()
- [bibisco/app/components/welcome/welcome.js:95-103]()

## Project Creation Process

When a user creates a new project, bibisco performs the following operations:

1. Generate a UUID for the project
2. Create a project database and initialize collections
3. Add the project to the bibisco database
4. Initialize auto-backup functionality

```mermaid
sequenceDiagram
    participant User
    participant StartPage as "Start Page"
    participant PS as "ProjectService"
    participant PDBC as "ProjectDbConnectionService"
    participant BDBC as "BibiscoDbConnectionService"
    participant FS as "FileSystemService"
    
    User->>StartPage: Click "Create Project"
    StartPage->>User: Navigate to Create Project Form
    User->>StartPage: Submit Project Details
    StartPage->>PS: create(name, language, author)
    PS->>PS: Generate UUID
    PS->>PDBC: create(projectId)
    PS->>PDBC: Get ProjectDb
    PS->>PDBC: Add Collections
    Note over PS,PDBC: Add: architecture, strands, chapters,<br>scenes, characters, locations, etc.
    PS->>PDBC: saveDatabase()
    PS->>PS: addProjectToBibiscoDb(projectId, name)
    PS->>BDBC: getBibiscoDb().getCollection('projects').insert()
    PS->>BDBC: saveDatabase()
    PS->>PS: startAutoBackup()
    PS->>User: Return to Project Dashboard
```

Sources:
- [bibisco/app/services/ProjectService.js:276-339]()
- [bibisco/app/components/start/start.js:39-41]()

### Collection Initialization

When a project is created, bibisco initializes the following collections in the project database:

| Collection | Purpose |
|------------|---------|
| project | Core project metadata |
| architecture | Premise, fabula, setting, global notes |
| strands | Story strands/threads |
| chapters | Novel chapters |
| scenes | Scene content within chapters |
| maincharacters | Main character data |
| secondarycharacters | Secondary character data |
| locations | Location information |
| mindmaps | Mind maps for relationships |
| notes | Project notes |
| objects | Objects in the story |
| groups | Character groups |
| parts | Parts of the novel |
| relationsnodes | Relationship nodes |
| relationsedges | Relationship connections |
| wordswrittenperday | Writing progress tracking |
| backups | Backup information |
| customquestions | Custom character questions |

Sources:
- [bibisco/app/services/ProjectService.js:284-328]()

## Project Opening Process

Opening an existing project involves:

1. Loading the project's database file
2. Checking if the project database version matches the current bibisco version
3. Upgrading the project database if necessary
4. Starting auto-backup functionality

```mermaid
flowchart TD
    A["User selects project from list"] --> B["ProjectService.load(id)"]
    B --> C["ProjectDbConnectionService.load(id)"]
    C --> D["Load project database"]
    D --> E["ProjectService.checkProjectDbVersion()"]
    E --> F{"Does project version\nmatch app version?"}
    F -->|Yes| H["ProjectService.checkCollectionsIntegrity()"]
    F -->|No| G["Update project database"]
    G --> H
    H --> I["Start auto-backup"]
    I --> J["Return to Project Dashboard"]
```

Sources:
- [bibisco/app/services/ProjectService.js:469-477]()
- [bibisco/app/services/ProjectService.js:84-268]()
- [bibisco/app/components/start/start.js:43-45]()

### Project Database Version Checking

When opening a project, bibisco compares the project's database version with the current application version. If an update is needed, it automatically performs the following operations:

1. Add new collections that didn't exist in previous versions
2. Update data structures to match the new version
3. Remove obsolete dynamic views
4. Update the project's version number

This ensures backward compatibility with projects created in older versions of bibisco.

Sources:
- [bibisco/app/services/ProjectService.js:84-268]()

## Project Import Process

Importing a project involves:

1. Selecting a `.bibisco2` archive file
2. Extracting it to a temporary location
3. Validating the project structure
4. Moving it to the projects directory
5. Adding it to the bibisco database
6. Loading the project

```mermaid
sequenceDiagram
    participant User
    participant StartPage as "Start Page"
    participant PS as "ProjectService"
    participant FS as "FileSystemService"
    participant CS as "ContextService"
    
    User->>StartPage: Click "Import Project"
    StartPage->>User: Show file selection dialog
    User->>StartPage: Select .bibisco2 file
    StartPage->>PS: importProjectArchiveFile(archiveFilePath)
    PS->>CS: getTempDirectoryPath()
    PS->>FS: deleteDirectory(tempDirectoryPath)
    PS->>FS: createDirectory(tempDirectoryPath)
    PS->>FS: unzip(archiveFilePath, tempDirectoryPath)
    FS-->>PS: Unzip complete
    PS->>PS: Check archive validity
    PS->>PS: import(projectId, projectName)
    PS->>PS: moveImportedProjectToProjectsDirectory(projectId)
    PS->>PS: addProjectToBibiscoDb(projectId, name)
    PS->>PS: load(projectId)
    PS->>User: Return to Project Dashboard
```

Sources:
- [bibisco/app/services/ProjectService.js:389-444]()
- [bibisco/app/services/FileSystemService.js:114-121]()
- [bibisco/app/components/start/start.js:47-49]()

## Project Closure and Auto-Backup

When exiting a project, bibisco:

1. Cancels the existing auto-backup timer
2. Checks if a backup should be performed
3. Executes backup if necessary (depending on settings)
4. Closes the project database connection

```mermaid
flowchart TD
    A["User exits project"] --> B["ProjectService.close()"]
    B --> C{"Is project open?"}
    C -->|No| G["Exit"]
    C -->|Yes| D["Cancel auto-backup timer"]
    D --> E{"Auto backup on exit\nenabled?"}
    E -->|No| G
    E -->|Yes| F{"Time to backup?"}
    F -->|No| G
    F -->|Yes| H["Execute backup"]
    H --> G
```

Sources:
- [bibisco/app/services/ProjectService.js:479-508]()

## Auto-Backup System

Bibisco includes an automatic backup system that:

1. Periodically checks if changes have been made to the project
2. Creates backups at configured intervals (30 minutes, 1 hour, 2 hours, 4 hours)
3. Maintains a configurable number of backup files
4. Removes oldest backups when limit is reached

```mermaid
flowchart TD
    A["startAutoBackup()"] --> B["Register interval timer"]
    B --> C["Check for changes"]
    C --> D{"Time to backup?"}
    D -->|No| C
    D -->|Yes| E["executeBackup()"]
    E --> F["Create timestamp"]
    F --> G["Export project to backup file"]
    G --> H["Record backup in database"]
    H --> I{"Too many backups?"}
    I -->|No| C
    I -->|Yes| J["Remove oldest backups"]
    J --> C
```

Sources:
- [bibisco/app/services/ProjectService.js:510-726]()

## Technical Implementation Details

### Project Service

The `ProjectService` is the central service for managing the lifecycle of projects in bibisco. It provides methods for:

- Creating new projects
- Loading existing projects
- Importing projects from archives
- Exporting projects to archives
- Closing projects
- Managing auto-backup

All project operations go through this service, which coordinates with other services like `FileSystemService`, `ProjectDbConnectionService`, and `BibiscoDbConnectionService`.

Sources:
- [bibisco/app/services/ProjectService.js:16-889]()

### Database Structure

Bibisco uses two primary database connections:

1. **BibiscoDb**: The main application database that stores:
   - List of all projects
   - Application settings
   - User preferences

2. **ProjectDb**: A separate database for each project that stores:
   - Project metadata
   - Novel content (chapters, scenes, etc.)
   - Characters, locations, and other novel elements

Each project has its own database, which allows for better organization and prevents one project from affecting others.

Sources:
- [bibisco/app/services/ProjectService.js:42-50]()
- [bibisco/app/services/ProjectService.js:276-339]()

### File System Integration

Bibisco interacts with the file system through `FileSystemService`, which provides a wrapper for common file operations:

- Creating directories
- Reading and writing files
- Zipping and unzipping archives
- Checking directory permissions

This service is essential for project operations, particularly:
- Creating the projects directory
- Storing project files
- Creating backup archives
- Importing project archives

Sources:
- [bibisco/app/services/FileSystemService.js:16-140]()
- [bibisco/app/services/ProjectService.js:339-357]()
- [bibisco/app/services/ProjectService.js:663-726]()

---

# Page: Import and Export

# Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/chapters/chapter-select.js
- bibisco/app/components/common/forms/button-back/button-back.js
- bibisco/app/components/export/export-to-format.html
- bibisco/app/components/export/export-to-format.js
- bibisco/app/components/project-home/project-title.html
- bibisco/app/components/project/create-project.html
- bibisco/app/components/project/create-project.js
- bibisco/app/components/project/import-project.html
- bibisco/app/components/project/import-project.js
- bibisco/app/components/project/open-project.js

</details>



This document explains the import and export functionality in bibisco, detailing how users can save their work in different formats and transfer projects between installations. For information about project creation and settings management, see [Project Creation and Opening](#7.1) and [Settings Management](#7.3).

## Overview

The import and export system in bibisco provides two main functions:

1. **Export** - Convert projects to various formats (PDF, DOCX, TXT) for sharing and publishing, or create bibisco archive files (.bibisco2) for backup and transfer
2. **Import** - Load projects from bibisco archive files, enabling project sharing, restoration, and migration between installations

## Export System

The export functionality allows users to save their projects in different formats for varying purposes.

### Export Formats

bibisco supports the following export formats:

| Format | File Extension | Primary Purpose |
|--------|---------------|---------|
| PDF | .pdf | Create portable documents for reading or sharing |
| DOCX | .docx | Export to Microsoft Word for further editing |
| TXT | .txt | Create plain text versions |
| Archive | .bibisco2 | Create complete project backups that can be reimported |

### Export Process Flow

The following diagram illustrates the export workflow:

```mermaid
flowchart TD
    A["User selects export format"] --> B["Configure export settings"]
    B --> C["Select export filter (what to export)"]
    C --> D["Choose export directory"]
    D --> E["System saves settings"]
    E --> F["ExportService processes export"]
    F --> G1["exportPdf()"]
    F --> G2["exportWord()"]
    F --> G3["exportTxt()"]
    F --> G4["exportArchive()"]
```

Sources:
- [bibisco/app/components/export/export-to-format.js:789-797]()

### Export Configuration Options

The export system provides extensive configuration options that are preserved between sessions:

#### Document Content Options

| Setting | Description |
|---------|-------------|
| Author | Author name for the exported document |
| Export Filter | What content to export (Novel+Project, Novel only, specific chapters, etc.) |
| Export Unanswered Questions | Whether to include unanswered character questions |
| Export Comments | Whether to include comments |
| Export Highlighted Text | Whether to include highlighted text |

#### Text Formatting Options

| Setting | Description | Available Options |
|---------|-------------|------------------|
| Font | Font family | Baskerville*, Courier, Garamond*, Georgia*, Arial, Palatino*, Times (*Supporter Edition only) |
| Font Size | Text size | 8, 10, 12, 14, 16 |
| Line Spacing | Space between lines | 1, 1.3, 1.4, 1.5, 2 |
| Paragraph Spacing | Space between paragraphs | 0, 0.5, 1, 1.5, 2 |
| Paragraph Indent | First line indentation | Enabled/Disabled |

#### Structure Formatting Options

| Setting | Description | Available Options |
|---------|-------------|------------------|
| Chapter Title Format | How chapter titles appear | Number+Title, Number Only, Title Only, "Chapter" label+number |
| Chapter Title Position | Alignment of chapter titles | Left, Center |
| Scene Separator | How scenes are separated | Blank Line, Three Asterisks, Three Dots |
| Scene Title | Whether to show scene titles | Enabled/Disabled |
| Scene Title Format | How scene titles appear | Number+Title, Number Only, Title Only |
| Scene Title Position | Alignment of scene titles | Left, Center |

#### Document Features

| Setting | Description | Available Options |
|---------|-------------|------------------|
| Page Numbers | Position of page numbers | None, Header, Footer |
| Page Number Alignment | How page numbers are aligned | Left, Center, Right, Even/Odd pages |
| Show First Page Number | Whether to show number on first page | Enabled/Disabled |
| Page Number Format | Format of page numbers | Number only, Number/Total, "Page" + Number/Total |
| Table of Contents | Whether and where to include TOC | None, Beginning, End |
| Notes Export Mode | How notes are exported | Footnotes (DOCX only), Chapter End Notes, Book End Notes |

Sources:
- [bibisco/app/components/export/export-to-format.js:62-384]()
- [bibisco/app/components/export/export-to-format.js:746-785]()

### Export Content Selection

The export system allows users to select specific content to export:

```mermaid
graph TD
    A["Export Filter Selection"] --> B1["General Options"]
    A --> B2["Novel Elements"]
    A --> B3["Project Elements"]
    A --> B4["Timeline"]

    B1 --> C1["Novel + Project"]
    B1 --> C2["Novel Only"]
    B1 --> C3["Project Only"]
    
    B2 --> D1["Parts"]
    B2 --> D2["Chapters"]
    B2 --> D3["Prologue/Epilogue"]
    
    B3 --> E1["Characters"]
    B3 --> E2["Locations"]
    B3 --> E3["Architecture"]
    B3 --> E4["Strands"]
    B3 --> E5["Objects*"]
    B3 --> E6["Groups*"]
    B3 --> E7["Notes*"]
    
    classDef supporterFeature stroke-dasharray: 5 5
    class E5,E6,E7 supporterFeature
```
*Supporter Edition features

Sources:
- [bibisco/app/components/export/export-to-format.js:389-407]()
- [bibisco/app/components/export/export-to-format.js:436-698]()

### Export Implementation

The export functionality is implemented through several key components working together:

```mermaid
classDiagram
    class ExportToFormatController {
        -exportFilter
        -exportpath
        -chaptertitleformat
        -font
        +export(isValid)
        -getPartsFamily()
        -getChaptersFamily()
        -getCharactersFamily()
    }
    class ExportService {
        +exportPdf(filter, path, callback)
        +exportWord(filter, path, callback)
        +exportTxt(filter, path, callback)
        +exportArchive(path, callback)
        +calculateChapterTitleExample()
        +calculatePageNumberFormatExample()
    }
    class BibiscoPropertiesService {
        +getProperty(key)
        +setProperty(key, value)
    }
    class FileSystemService {
        +canWriteDirectory(directory)
    }
    
    ExportToFormatController --> ExportService : calls export methods
    ExportToFormatController --> BibiscoPropertiesService : stores settings
    ExportToFormatController --> FileSystemService : validates directory
```

The export process:

1. User selects an export format through the UI
2. System loads previous export settings from `BibiscoPropertiesService`
3. User configures export options and selects content
4. System validates the export directory with `FileSystemService.canWriteDirectory()`
5. When user confirms, all settings are saved to `BibiscoPropertiesService`
6. `ExportService` processes the export based on format and options
7. Exported files are saved to the specified directory

Sources:
- [bibisco/app/components/export/export-to-format.js:22-24]()
- [bibisco/app/components/export/export-to-format.js:746-806]()

## Import System

The import system allows users to load projects from bibisco archive files (.bibisco2).

### Import Process Flow

The diagram below shows the import process workflow:

```mermaid
flowchart TD
    A["User selects .bibisco2 file"] --> B["System validates archive file"]
    B --> C{"Is archive valid?"}
    C -->|Yes| D{"Project already exists?"}
    C -->|No| E["Show error message"]
    D -->|Yes| F["Confirm overwrite"]
    D -->|No| G["Import new project"]
    F -->|Confirmed| H["Replace existing project"]
    F -->|Canceled| I["Cancel import"]
    G --> J["Load imported project"]
    H --> J
```

Sources:
- [bibisco/app/components/project/import-project.js:70-117]()

### Import Validation

The import system performs several validation steps to ensure data integrity:

1. Checks that the selected file has the `.bibisco2` extension
2. Verifies that the file is a valid bibisco archive
3. Determines if the project already exists in the current installation
4. Prompts for confirmation before overwriting an existing project

### Import Implementation

The import functionality is implemented through these components:

```mermaid
classDiagram
    class ImportProjectController {
        -fileToImport
        -invalidArchive
        -projectName
        -projectId
        +selectFileToImport(file)
        +save(isValid)
        +confirmImportExistingProject()
    }
    class ProjectService {
        +importProjectArchiveFile(file, callback)
        +import(projectId, projectName, callback)
        +importExistingProject(projectId, name, callback)
    }
    class PopupBoxesService {
        +confirm(callback, message, cancelCallback)
    }
    
    ImportProjectController --> ProjectService : uses for import
    ImportProjectController --> PopupBoxesService : displays confirmations
```

The import process:

1. User selects a `.bibisco2` file using the file selector
2. `ImportProjectController` captures the file selection in the `selectFileToImport()` method
3. The file is passed to `ProjectService.importProjectArchiveFile()` for processing
4. System checks if the archive is valid and if the project already exists
5. If the project exists, the user is prompted for confirmation
6. Based on validation and user confirmation, the project is imported using either:
   - `ProjectService.import()` for new projects
   - `ProjectService.importExistingProject()` for existing projects
7. After successful import, the user is redirected to the project home

Sources:
- [bibisco/app/components/project/import-project.js:22-24]()
- [bibisco/app/components/project/import-project.js:55-61]()
- [bibisco/app/components/project/import-project.js:70-117]()

## Use Cases and Workflows

### Export Use Cases

1. **Publishing preparation:**
   - Export to PDF for a fixed-layout document
   - Export to DOCX for submission to publishers or editors
   - Export to TXT for compatibility with any text editor

2. **Backup and sharing:**
   - Export to archive (.bibisco2) for complete project backup
   - Share archives with collaborators to work on the same project

3. **Selective content export:**
   - Export only specific chapters for focused review
   - Export character profiles for reference while writing elsewhere
   - Export only the novel text without development materials

### Import Use Cases

1. **Disaster recovery:**
   - Import a .bibisco2 archive to restore after data loss
   - Restore from periodic backups if needed

2. **Collaboration and multi-device work:**
   - Import projects shared by co-authors
   - Work across multiple computers by transferring project files

3. **Migration:**
   - Move projects between different bibisco installations
   - Upgrade projects from older versions of bibisco

## Integration with Other Systems

The Import and Export functionality connects with several other bibisco systems:

```mermaid
graph TD
    A["Import/Export System"] --- B["Project Management"]
    A --- C["Content Components"]
    A --- D["File System Integration"]
    
    C --- C1["ChapterService"]
    C --- C2["MainCharacterService"]
    C --- C3["SecondaryCharacterService"]
    C --- C4["LocationService"]
    C --- C5["ObjectService*"]
    C --- C6["GroupService*"]
    C --- C7["NoteService*"]
    
    D --- D1["FileSystemService"]
    
    B --- B1["ProjectService"]
    B --- B2["BibiscoPropertiesService"]
    
    classDef supporterFeature stroke-dasharray: 5 5
    class C5,C6,C7 supporterFeature
```
*Supporter Edition services

During export, the system collects data from various services based on the selected export filter. Each service (ChapterService, MainCharacterService, etc.) provides the content for its domain, which is then formatted and exported according to the user's configuration settings.

During import, the project data from the archive file is processed by the ProjectService, which rebuilds the project structure and restores all content.

Sources:
- [bibisco/app/components/export/export-to-format.js:22-31]()
- [bibisco/app/components/project/import-project.js:22-23]()

## Summary

The Import and Export system in bibisco provides comprehensive functionality for preserving work in various formats, sharing content, and transferring projects between installations. It offers extensive configuration options for exports and robust validation for imports, ensuring data integrity throughout the process.

Key features include:
- Multiple export formats for different needs
- Highly configurable export settings
- Selective content export capability
- Secure project import with validation
- Seamless backup and restoration

This functionality is essential for writers who need to share their work, collaborate with others, or ensure their projects are safely backed up.

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/components/export/export.html
- bibisco/app/components/main/main.js
- bibisco/app/components/settings/settings.html
- bibisco/app/components/settings/settings.js
- bibisco/app/components/start/start.js
- bibisco/app/components/welcome/welcome.html
- bibisco/app/components/welcome/welcome.js
- bibisco/app/index.js
- bibisco/app/services/ContextService.js
- bibisco/app/services/FileSystemService.js
- bibisco/app/services/ProjectService.js

</details>



## Purpose and Scope

This document describes the Settings Management system in bibisco, which allows users to configure application preferences and behaviors. Settings include user interface appearance, directory locations for projects and backups, automatic backup behaviors, and various other application configurations.

For information about Project Management, see [Project Management](#7.1).

## Overview

The Settings Management system in bibisco enables users to customize their writing environment through various configuration options. These settings are managed through a centralized settings interface and are persisted across application sessions.

```mermaid
graph TD
    subgraph "Settings Management System"
        A["Settings Interface"] --> B["BibiscoPropertiesService"]
        B --> C["Settings Storage"]
        D["Welcome Wizard"] --> B
        E["Application Components"] --> B
    end
    
    subgraph "Related Systems"
        F["Project Service"] <--> B
        G["Backup System"] <--> B
        H["File System Service"] <--> B
        I["Theme System"] <--> B
    end
```

Settings are initially configured during the application's first launch through the Welcome Wizard and can later be modified through the dedicated Settings page. The system ensures that critical application directories are accessible and handles validation of user selections.

Sources: [app/components/settings/settings.js](), [app/components/welcome/welcome.js]()

## Settings Categories

The settings in bibisco are organized into several functional categories:

### User Interface Settings

These settings control the visual appearance and interaction of the application:

| Setting | Description | Options |
|---------|-------------|---------|
| Theme | Visual theme of the application | Classic, Dark*, Dark High Contrast* |
| Zoom Level | Text and UI scaling | 100%, 115%, 130% |
| Language | Application interface language | English, French, Spanish, etc. |

*\* Requires Supporter Edition*

Sources: [app/components/settings/settings.js:47-62](), [app/components/settings/settings.html:10-38]()

### Directory Settings

These settings define the locations where bibisco stores project files and backups:

| Setting | Description | Validation |
|---------|-------------|------------|
| Projects Directory | Location where all projects are stored | Must be writable, cannot be same as backup directory |
| Backup Directory | Location where automatic backups are stored | Must be writable, cannot be same as projects directory |

Sources: [app/components/settings/settings.js:63-71](), [app/components/settings/settings.html:40-63]()

### Backup and Auto-Save Settings

These settings control how and when bibisco automatically saves and backs up your work:

| Setting | Description | Options |
|---------|-------------|---------|
| Auto-Save | Enables automatic saving during editing | Enabled, Disabled |
| Auto-Backup on Exit | Creates backup when closing project | Enabled, Disabled |
| Auto-Backup Frequency | How often automatic backups are created | Never, 30 minutes, 1 hour, 2 hours, 4 hours |
| Max Backup Number | Maximum number of backups to keep | 1-20 |

Sources: [app/components/settings/settings.js:73-111](), [app/components/settings/settings.html:64-77](), [app/services/ProjectService.js:517-545]()

### Element Behavior Settings

These settings control how elements (chapters, characters, etc.) behave:

| Setting | Description | Options |
|---------|-------------|---------|
| Default Element Opening Mode | How elements open by default | Edit, Read |
| Show Element After Insertion | Whether to open new elements after creation | Enabled, Disabled |

Sources: [app/components/settings/settings.js:112-128](), [app/components/settings/settings.html:78-89]()

## Technical Architecture

The Settings Management system is built around several key components that work together to store, retrieve, and apply user preferences.

```mermaid
classDiagram
    class "BibiscoPropertiesService" {
        +getProperty(key)
        +setProperty(key, value)
        +isCurrentVersionInitialized()
        +initializeCurrentVersion()
    }
    
    class "SettingsController" {
        +save(isValid, isDirty)
        +selectTheme()
        +selectZoomLevel(level)
        +selectProjectsDirectory(dir)
        +selectBackupDirectory(dir)
    }
    
    class "ProjectService" {
        +startAutoBackup()
        +createProjectsDirectory(dir)
        +syncProjectDirectoryWithBibiscoDb()
    }
    
    class "FileSystemService" {
        +canWriteDirectory(dir)
        +createDirectory(path)
        +exists(path)
    }
    
    class "ContextService" {
        +getDocumentsDirectoryPath()
        +getUserDataPath()
        +getDictionaryDirectoryPath()
    }
    
    "SettingsController" --> "BibiscoPropertiesService" : uses
    "SettingsController" --> "FileSystemService" : validates with
    "SettingsController" --> "ProjectService" : updates project settings
    "ProjectService" --> "BibiscoPropertiesService" : reads settings
    "BibiscoPropertiesService" --> "FileSystemService" : uses for storage
    "SettingsController" --> "ContextService" : gets default paths
```

Sources: [app/components/settings/settings.js](), [app/services/ProjectService.js:39-51](), [app/services/FileSystemService.js:25-45](), [app/services/ContextService.js]()

## Settings Storage and Retrieval

Bibisco stores settings in a database managed by the BibiscoDbConnectionService. The BibiscoPropertiesService provides an interface for accessing and modifying these settings.

```mermaid
sequenceDiagram
    participant UI as "Settings UI"
    participant Controller as "SettingsController"
    participant PropService as "BibiscoPropertiesService"
    participant DbService as "BibiscoDbConnectionService"
    participant FileSystem as "FileSystemService"
    
    UI->>Controller: User changes setting
    Controller->>FileSystem: Validate directory (if needed)
    FileSystem-->>Controller: Validation result
    Controller->>PropService: setProperty(key, value)
    PropService->>DbService: Store setting
    Controller->>DbService: saveDatabase()
    Controller->>UI: Update UI state
```

When saving settings, the system performs several validation steps, particularly for directory settings:

1. Checks if directories are writable
2. Ensures projects and backup directories are not the same
3. Validates that required settings have valid values

Sources: [app/components/settings/settings.js:204-258](), [app/components/welcome/welcome.js:136-173]()

## Initial Configuration Workflow

When bibisco is launched for the first time, the Welcome Wizard guides users through the initial setup process, which includes:

1. License acceptance
2. Language selection
3. Projects directory configuration
4. Backup directory configuration
5. Dictionary installation

This workflow ensures that all necessary settings are configured before the user starts working with the application.

Sources: [app/components/welcome/welcome.js:33-88](), [app/components/welcome/welcome.html](), [app/components/main/main.js:23-94]()

## Settings Page Implementation

The Settings page provides a comprehensive interface for modifying all application settings after initial setup. Key implementation details include:

1. Form-based interface with validation
2. Real-time theme and zoom level previews
3. Directory selection via native file dialogs
4. Confirmation dialogs when leaving with unsaved changes

The Settings page follows the general structure of:
- Theme selection
- Zoom level selection
- Language selection
- Directory configuration
- Auto-save and backup configuration
- Element behavior configuration

Sources: [app/components/settings/settings.js:22-291](), [app/components/settings/settings.html:1-119]()

## Directory Management

One of the most critical aspects of the Settings Management system is handling the project and backup directories. These directories are essential for data persistence and recovery.

```mermaid
flowchart TD
    A["User selects directory"] --> B{"Is directory writable?"}
    B -->|Yes| C{"Are projects & backup dirs same?"}
    B -->|No| D["Show error: Directory not writable"]
    C -->|No| E["Save directory setting"]
    C -->|Yes| F["Show error: Directories cannot be same"]
    E --> G["Create internal projects structure if needed"]
    G --> H["Sync project database with filesystem"]
```

The projects directory includes a special internal subdirectory structure (`_internal_bibisco2_projects_db_`) where project data is actually stored. This structure is created automatically when the user selects a projects directory.

Sources: [app/components/settings/settings.js:204-225](), [app/services/ProjectService.js:340-357](), [app/services/FileSystemService.js:29-45]()

## Auto-Backup Implementation

The auto-backup system uses settings to determine backup behavior:

1. **Frequency**: Controls how often backups are made (from never to every 30 minutes)
2. **Max Backups**: Limits total number of backups (1-20)
3. **Backup on Exit**: Creates a backup when closing a project

Backups are stored in the configured backup directory with a timestamp in the filename.

Sources: [app/services/ProjectService.js:517-726](), [app/components/settings/settings.js:73-111]()

## Settings Synchronization

When settings are changed, particularly directory settings, the system ensures that all components reflect the new configuration:

1. Updated settings are saved to the database
2. Project service synchronizes its state with the new settings
3. UI components are updated to reflect the new settings
4. Services like auto-backup are restarted with new parameters

This synchronization ensures that all parts of the application operate consistently with the user's preferences.

Sources: [app/components/settings/settings.js:204-258](), [app/services/ProjectService.js:548-616]()

## Error Handling

The Settings Management system includes robust error handling to prevent data loss and corruption:

1. Directory validation before saving settings
2. Recovery mechanisms for missing directories
3. Automatic detection of configuration issues at startup
4. User-friendly error messages

When the application starts, it verifies that configured directories exist and are accessible. If issues are found, the user is prompted to reconfigure the problematic settings.

Sources: [app/components/main/main.js:34-90](), [app/components/welcome/welcome.js:70-88]()

---

# Page: Error Handling and Logging

# Error Handling and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/error/error.html
- bibisco/app/components/error/error.js
- bibisco/app/components/menu/menu.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html
- bibisco/app/services/LocaleService.js
- bibisco/app/services/LoggerService.js

</details>



This page documents the error handling and logging system in bibisco. It covers how errors are captured, logged, displayed to users, and the architecture of the logging system. For related topics on debugging and development workflows, see [Development Environment](#9.1).

## Overview

Bibisco implements a centralized logging system and structured error handling process to:

1. Capture runtime errors and exceptions 
2. Record diagnostic information for troubleshooting
3. Present user-friendly error messages
4. Maintain logs for debugging and analysis

The system uses inter-process communication (IPC) between the Electron renderer process and main process for logging operations, with a dedicated component for displaying errors to users.

## Logging Architecture

The logging system in bibisco follows a simple but effective design that leverages Electron's IPC mechanism to send log messages from the renderer process to the main process.

### Logging Flow Diagram

```mermaid
flowchart TD
    A["Angular Components"] --> B["LoggerService"]
    B -- "IPC Channel" --> C["Main Process Logger"]
    C --> D["Log Files"]
    
    subgraph "Renderer Process"
        A
        B
    end
    
    subgraph "Main Process"
        C
        D
    end
```

Sources: [app/services/LoggerService.js]()

### LoggerService

The `LoggerService` is the primary interface for logging throughout the application. It provides three logging levels:

- `debug`: For detailed debugging information
- `info`: For general operational information
- `error`: For error conditions

The service uses Electron's IPC to send log messages to the main process, which handles the actual writing to log files.

```javascript
// Key functions in LoggerService
debug: function(text) {
  ipc.send('logger-debug', text);
},
info: function (text) {
  ipc.send('logger-info', text);
},
error: function (text) {
  ipc.send('logger-error', text);
}
```

Sources: [app/services/LoggerService.js:22-30]()

## Error Handling

Bibisco uses a centralized approach to error handling with dedicated components for capturing, processing, and displaying errors.

### Error Handling Flow

```mermaid
flowchart TD
    A["Code Execution"] -->|"Exception thrown"| B["Error Capture"]
    B -->|"Store error info"| C["ContextService"]
    C -->|"getLastError()"| D["Error Component"]
    D -->|"Display to user"| E["Error UI"]
    
    subgraph "Error Processing"
        B
        C
    end
    
    subgraph "Error Presentation"
        D
        E
    end
```

Sources: [app/components/error/error.js](), [app/components/error/error.html]()

### Error Component

The application has a dedicated error component for displaying errors to users. This component:

1. Retrieves error information from `ContextService`
2. Determines the error type and displays appropriate messages
3. Provides recovery options (e.g., returning to the home screen)

The component handles special cases, such as permission errors, with targeted messages explaining the issue and potential solutions.

```javascript
// Error component retrieves error information
let exception = ContextService.getLastError().exception;
self.cause = ContextService.getLastError().cause || exception.message;
self.stacktrace = exception.stack;
```

Sources: [app/components/error/error.js:28-30]()

### Error Display

The error display adapts to different error types:

1. **Permission Errors**: Shows detailed information about directory access issues and suggests solutions
2. **Generic Errors**: Displays the error cause and stacktrace

```html
<div ng-if="$ctrl.showPermissionErrorMessage" class="permissionerrordescription">
  <p ng-bind-html="$ctrl.showPermissionErrorMessage"></p> 
  <p ng-bind-html="$ctrl.showPermissionErrorPath"></p> 
  <p>{{"directory_permission_solution" | translate}}</p>
</div>
<div ng-if="!$ctrl.showPermissionErrorMessage" class="genericoerrordescription">
  <p>
    <b>Cause</b>: {{$ctrl.cause}}
  </p>
  <p>
    <b>Stacktrace</b>: {{$ctrl.stacktrace}}
  </p>
</div>
```

Sources: [app/components/error/error.html:5-17]()

## Error Integration with Internationalization

Error messages in bibisco are integrated with the application's internationalization system, ensuring that users see error messages in their selected language.

### Internationalization Integration

```mermaid
flowchart TD
    A["ErrorComponent"] --> B["$translate Service"]
    B --> C["LocaleService"]
    C --> D["Language Resources"]
    D --> E["Localized Error Messages"]
    
    F["User"] -->|"selects language"| C
    A -->|"displays"| E
    E -->|"shown to"| F
```

Sources: [app/services/LocaleService.js](), [app/components/error/error.js:41-43]()

The application uses Angular's translate service to load language-specific error messages:

```javascript
// Example of translating error messages
self.showPermissionErrorMessage = $translate.instant('directory_permission_error', { 
  projectsDirectory: projectsDirectory, 
  backupDirectory: backupDirectory 
});
```

Sources: [app/components/error/error.js:41-42]()

## Rich Text Editor Error Handling

The Rich Text Editor component in bibisco implements specific error handling for user interactions within the editor.

### Rich Text Editor Error Handling Workflow

```mermaid
flowchart LR
    A["User Input Event"] --> B["Event Handler"]
    B -->|"Check for errors"| C{"Error?"}
    C -->|"Yes"| D["Handle Error"]
    C -->|"No"| E["Process Action"]
    D --> F["Update UI"]
    E --> F
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js]()

The Rich Text Editor includes various error handling mechanisms:

1. **Input Validation**: Checks user input for errors before processing
2. **Error Recovery**: Provides mechanisms to recover from input errors
3. **UI Feedback**: Shows visual feedback for error conditions

## Application Closing Error Handling

The application implements specific error handling for the application closing process, particularly for ensuring backups are properly created.

```javascript
// Application closing handler with error handling
ipc.on('APP_CLOSING', (event) => {
  let autoBackupOnExit = BibiscoPropertiesService.getProperty('autoBackupOnExit') === 'true';
  let projectactive = ProjectService.getProjectInfo() ? true : false;
  LoggerService.debug('Catched APP_CLOSING event! Auto backup on exit? ' + autoBackupOnExit + ' - Project active ? ' + projectactive);
  
  // if I am inside a project I make a backup
  if (projectactive && autoBackupOnExit) {
    ProjectService.executeBackupIfSomethingChanged({
      showWaitingModal: true,
      callback: function() {
        ipc.sendSync('closeApp');
      }
    });
  } else {
    ipc.sendSync('closeApp');
  }
});
```

Sources: [app/app.module.js:180-197]()

## Best Practices for Using Logging in Bibisco

When developing for bibisco, follow these guidelines for logging and error handling:

### Logging

| Level | Usage | Example |
|-------|-------|---------|
| debug | Detailed information for debugging | `LoggerService.debug('User selected chapter: ' + chapterId);` |
| info  | General operational information | `LoggerService.info('Project backup completed successfully');` |
| error | Error conditions | `LoggerService.error('Failed to save document: ' + err.message);` |

### Error Handling

1. **Catch Specific Exceptions**: Catch specific types of exceptions when possible
2. **Provide Context**: Include meaningful context in error messages
3. **Use LoggerService**: Always log errors through LoggerService
4. **User-Friendly Messages**: Show user-friendly messages while logging detailed technical information

```javascript
// Example of recommended error handling pattern
try {
  // Operation that may fail
} catch (err) {
  LoggerService.error('Failed to perform operation: ' + err.message);
  // Show user-friendly message
  PopupBoxesService.alert('Error', 'An error occurred. Please try again.');
}
```

## Integration with UI Components

Error handling is integrated with UI components to provide visual feedback to users.

### Modal Dialog System

The application uses a modal dialog system to display errors and other messages to users:

```mermaid
flowchart TD
    A["Error Detection"] --> B["PopupBoxesService"]
    B --> C["Modal Dialog Component"]
    C --> D["User Interaction"]
    D -->|"User acknowledges"| E["Error Recovery Flow"]
```

Sources: [app/components/common/uielements/richtexteditor/richtexteditor.js](), [app/css/bibisco.css:1338-1368]()

## Conclusion

The error handling and logging system in bibisco provides a robust infrastructure for:

1. Capturing and reporting errors during runtime
2. Providing user-friendly error messages
3. Maintaining logs for debugging and troubleshooting
4. Handling specific error conditions differently (e.g., permission errors)

Developers should leverage this system to ensure that errors are properly handled and logged, providing a better experience for users and easier debugging for developers.

---

# Page: Supporter Edition Features

# Supporter Edition Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bibisco/app/app.module.js
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.html
- bibisco/app/components/common/uielements/richtexteditor/richtexteditor.js
- bibisco/app/components/menu/menu.js
- bibisco/app/components/supporter-edition-popup/supporter-edition-popup.html
- bibisco/app/components/supporter-edition-popup/supporter-edition-popup.js
- bibisco/app/css/bibisco.css
- bibisco/app/index.html
- bibisco/app/services/SupporterEditionChecker.js

</details>



This document describes the premium features available in the bibisco Supporter Edition and explains how these features are implemented and controlled in the codebase. For information about the application's general architecture, see [Core Architecture](#2).

## Feature Access Control System

Bibisco includes both free (Community Edition) and premium (Supporter Edition) features. The Supporter Edition features are controlled through a feature access system that determines whether a user can access premium functionality based on their license status.

```mermaid
graph TD
    A["User Action"] --> B["Feature Request"]
    B --> C["SupporterEditionChecker"]
    C --> D{"Is Supporter?"}
    D -- "Yes" --> E["Execute Feature"]
    D -- "No" --> F{"Is Trial Active?"}
    F -- "Yes" --> G["Show Trial Message"]
    G --> E
    F -- "No" --> H["Show Supporter Edition Popup"]
    H -- "User downloads SE" --> I["External Browser"]
    H -- "User cancels" --> J["Return to Application"]
```

The SupporterEditionChecker service is the central component that manages access to premium features. It provides methods to check if the user has the Supporter Edition license, if they're in the trial period, and to filter access to premium functionality.

```mermaid
classDiagram
    class SupporterEditionChecker {
        +isSupporter()
        +isTrialActive()
        +isTrialExpired()
        +filterAction(callback, alternate)
        +getRemainingTrialDays()
        +showSupporterMessage()
        +showTrialMessage()
    }
    
    SupporterEditionChecker --> BibiscoPropertiesService: uses
    SupporterEditionChecker --> IntegrityService: verifies license
    SupporterEditionChecker --> $uibModal: displays popups
```

When a user attempts to access a premium feature, the application checks their license status:

1. If they have the Supporter Edition, the feature is executed
2. If they're in the trial period, they can use the feature
3. If neither, they see a popup prompting them to purchase the Supporter Edition

Sources:
- [app/services/SupporterEditionChecker.js:1-1]()
- [app/app.module.js:42-68]()

## Premium Feature Indicators

Premium features are visually marked in the interface with a special symbol to indicate they require the Supporter Edition. This is implemented using the `sefeaturemarker` component.

```mermaid
graph TD
    A["UI Component"] --> B["Button with premium feature"]
    B --> C{"Is Community Edition?"}
    C -- "Yes" --> D["Add SE feature marker"]
    D --> E["Display red marker"]
    C -- "No" --> F["Regular button display"]
```

Sources:
- [app/css/bibisco.css:362-383]()
- [app/components/common/uielements/richtexteditor/richtexteditor.html:166-167]()

## Supporter Edition Features

The following features are exclusively available in the Supporter Edition:

### Rich Text Editor Premium Features

The Rich Text Editor includes multiple premium features that enhance the writing and formatting capabilities:

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| Image Insertion | Add images to text content | [richtexteditor.js:163-168]() |
| Link Management | Add and edit hyperlinks | [richtexteditor.js:170-176]() |
| Text Formatting | Subscript, superscript, small text | [richtexteditor.js:178-196]() |
| Find & Replace | Search and replace text | [richtexteditor.js:198-204]() |
| Comments | Add comments to text | [richtexteditor.js:206-223]() |
| Notes/Footnotes | Add footnotes to text | [richtexteditor.js:225-242]() |
| Full Screen Mode | Distraction-free writing | [richtexteditor.js:244-248]() |

When a user without the Supporter Edition attempts to use one of these features, the application shows a popup encouraging them to upgrade:

```mermaid
sequenceDiagram
    participant User
    participant Button as "Premium Feature Button"
    participant SEC as "SupporterEditionChecker"
    participant Popup as "SupporterEditionPopup"
    participant Browser as "External Browser"
    
    User->>Button: Clicks
    Button->>SEC: filterAction()
    SEC->>SEC: isSupporter()
    SEC-->>Popup: showSupporterMessage()
    Popup-->>User: Display upgrade message
    User->>Popup: Click "Get It"
    Popup->>Browser: Open download URL
```

Sources:
- [app/components/common/uielements/richtexteditor/richtexteditor.js:283-289]()
- [app/components/common/uielements/richtexteditor/richtexteditor.html:163-249]()
- [app/components/supporter-edition-popup/supporter-edition-popup.js:48-52]()

### Theme and Appearance Features

The Supporter Edition offers enhanced visual customization through additional themes and fonts:

#### Premium Themes
- Dark theme - A dark interface theme
- Dark high contrast theme - A high-contrast dark interface for accessibility

#### Premium Fonts
- Garamond
- Baskerville
- Palatino

The application checks for Supporter Edition status when loading themes and falls back to the Classic theme if a user with Community Edition attempts to use a premium theme:

```js
if (($scope.theme === 'dark' || $scope.theme === 'darkhc' ) && SupporterEditionChecker.isTrialExpired()) {
  BibiscoPropertiesService.setProperty('theme', 'classic');
  BibiscoDbConnectionService.saveDatabase();
  $scope.theme = 'classic';
}
```

Similarly, premium fonts are restricted to Supporter Edition users:

```js
let font = BibiscoPropertiesService.getProperty('font');
if (font!=='courier' && font!=='times' && font!=='arial' && SupporterEditionChecker.isTrialExpired()) {
  BibiscoPropertiesService.setProperty('font', 'courier');
  BibiscoDbConnectionService.saveDatabase();
}
```

Sources:
- [app/app.module.js:42-68]()
- [app/css/bibisco.css:1507-1550]()

## Trial Mode System

The application includes a trial system that allows users to experience premium features for a limited time:

```mermaid
graph TD
    A["New User"] --> B["Initialize Trial"]
    B --> C["Store Initialization Date"]
    C --> D["Check Trial Status"]
    D --> E{"Current Time - Init Date < 30 days?"}
    E -- "Yes" --> F["Allow Premium Features"]
    E -- "No" --> G["Trial Expired"]
    G --> H["Show Upgrade Popup"]
```

The trial system is managed by these key functions:

- `isTrialActive()` - Checks if the user is in an active trial period
- `isTrialExpired()` - Determines if the trial period has ended
- `getRemainingTrialDays()` - Calculates remaining trial days

When the trial expires, the menu displays a section prompting the user to upgrade to the Supporter Edition:

```mermaid
graph TD
    A["Load Menu"] --> B{"Is Supporter?"}
    B -- "No" --> C["initCommunitySection()"]
    C --> D{"Is Trial Active?"}
    D -- "Yes" --> E["Show Remaining Days"]
    D -- "No" --> F["Show Upgrade Message"]
    B -- "Yes" --> G["Show Full Menu"]
```

Sources:
- [app/components/menu/menu.js:169-201]()
- [app/services/SupporterEditionChecker.js:1-1]()

## Popup System for Premium Features

When a user without Supporter Edition attempts to use a premium feature, the application shows a popup encouraging them to upgrade:

```mermaid
sequenceDiagram
    participant RTE as "RichTextEditor"
    participant SEC as "SupporterEditionChecker"
    participant Modal as "$uibModal"
    participant Popup as "SupporterEditionPopup"
    
    RTE->>SEC: filterAction(callback)
    SEC->>SEC: isSupporter()
    SEC->>Modal: open(supportereditionpopup)
    Modal->>Popup: create
    Popup->>Popup: $onInit()
    Popup->>RootScope: $emit('OPEN_SUPPORTER_EDITION_POPUP')
    Popup->>Popup: Display upgrade message
```

The popup includes:
- A message from the developer
- A "Get It" button that redirects to the purchase page
- A "Close" button with a countdown timer

Sources:
- [app/components/supporter-edition-popup/supporter-edition-popup.html:1-25]()
- [app/components/supporter-edition-popup/supporter-edition-popup.js:27-68]()

## Integration with Main Application

The Supporter Edition status is integrated throughout the application:

1. During application initialization, the system sets `$rootScope.ed` to either 'se' (Supporter Edition) or 'ce' (Community Edition)
2. UI components use this value to conditionally display premium features or markers
3. The menu displays a special section for Community Edition users promoting the Supporter Edition

```js
$rootScope.ceSuffix = SupporterEditionChecker.isSupporter() ? '' : '_ce';
$rootScope.ed = SupporterEditionChecker.isSupporter() ? 'se' : 'ce';
```

Sources:
- [app/app.module.js:107-108]()
- [app/css/bibisco.css:362-383]() 
- [app/components/menu/menu.js:169-201]()