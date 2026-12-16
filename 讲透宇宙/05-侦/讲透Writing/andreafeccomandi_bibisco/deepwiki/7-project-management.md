<!-- source: DeepWiki mcp.deepwiki.com · repo andreafeccomandi/bibisco · page 7 Project Management · fetched 2026-11-12 -->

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

