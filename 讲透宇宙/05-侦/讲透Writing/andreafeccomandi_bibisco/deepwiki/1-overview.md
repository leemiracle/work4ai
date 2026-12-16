<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 1 Overview · fetched 2026-11-12 -->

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

