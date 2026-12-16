<!-- source: DeepWiki mcp.deepwiki.com · repo teriflix/scrite · page 4 Document System · fetched 2026-11-12 -->

# Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- misc/annotations_metadata.json
- src/document/documentfilesystem.cpp
- src/document/documentfilesystem.h
- src/document/scene.cpp
- src/document/scene.h
- src/document/screenplay.cpp
- src/document/screenplay.h
- src/document/scritedocument.cpp
- src/document/scritedocument.h
- src/document/structure.cpp
- src/document/structure.h
- src/quick/items/boundingboxevaluator.cpp
- src/quick/items/boundingboxevaluator.h

</details>



The Document System serves as the core data model and content management layer for Scrite screenplay documents. It provides a unified framework for managing screenplay content through dual representation models (visual structure and linear screenplay), scene-based content organization, and integrated file system management.

For information about text formatting and rendering, see [Text Processing & Formatting](#5). For import/export functionality, see [Import/Export System](#6).

## Core Architecture

The Document System is built around `ScriteDocument` as the central orchestrator, managing all aspects of a screenplay document's lifecycle, content, and persistence.

### Central Document Hub

```mermaid
graph TB
    subgraph "Central Hub"
        SD["ScriteDocument<br/>Central Document Manager"]
        DFS["DocumentFileSystem<br/>Internal File Storage"]
        PS["PageSetup<br/>Print Configuration"]
        FMT["ScreenplayFormat<br/>Display Formatting"]
        PFT["ScreenplayFormat<br/>Print Formatting"]
    end
    
    subgraph "Content Models"
        STRUCT["Structure<br/>Visual Canvas Model"]
        SCRIPT["Screenplay<br/>Linear Script Model"] 
        FORMS["Forms<br/>Metadata Forms"]
    end
    
    subgraph "Support Systems"
        BACKUPS["ScriteDocumentBackups<br/>Backup Management"]
        COLLABS["ScriteDocumentCollaborators<br/>User Management"]
        CONNECTORS["StructureElementConnectors<br/>Relationship Mapping"]
    end
    
    SD --> DFS
    SD --> PS
    SD --> FMT
    SD --> PFT
    SD --> STRUCT
    SD --> SCRIPT
    SD --> FORMS
    SD --> BACKUPS
    SD --> COLLABS
    SD --> CONNECTORS
```

The `ScriteDocument` class implements a singleton pattern and serves as the primary interface for document operations including loading, saving, collaboration management, and auto-save functionality.

**Sources:** [src/document/scritedocument.h:714-790](), [src/document/scritedocument.cpp:711-788]()

## Dual Representation Model

Scrite employs a unique dual representation approach where the same content can be viewed and manipulated through two complementary models:

### Structure vs Screenplay Architecture

```mermaid
graph TB
    subgraph "Shared Content Layer"
        SCENE["Scene<br/>Content Container"]
        SH["SceneHeading<br/>Location & Time Info"]
        SE["SceneElement<br/>Action/Dialogue/etc"]
        NOTES["Notes<br/>Scene Annotations"]
        ATTACH["Attachments<br/>Media Files"]
    end
    
    subgraph "Visual Representation"
        STRUCT["Structure<br/>Canvas Layout Manager"]
        STEL["StructureElement<br/>Visual Scene Wrapper"]
        CHAR["Character<br/>Character Database"]
        REL["Relationship<br/>Character Relations"]
        STACKS["StructureElementStacks<br/>Grouping System"]
    end
    
    subgraph "Linear Representation"
        SCREENPLAY["Screenplay<br/>Sequential Script Manager"]
        SPEL["ScreenplayElement<br/>Linear Scene Wrapper"]
        BREAKS["Break Elements<br/>Acts/Episodes"]
    end
    
    STEL --> SCENE
    SPEL --> SCENE
    SCENE --> SH
    SCENE --> SE
    SCENE --> NOTES
    SCENE --> ATTACH
    STRUCT --> STEL
    STRUCT --> CHAR
    STRUCT --> REL
    STRUCT --> STACKS
    SCREENPLAY --> SPEL
    SCREENPLAY --> BREAKS
```

**Sources:** [src/document/structure.h:46-188](), [src/document/screenplay.h:32-258]()

### Content Synchronization

Both representations share the same underlying `Scene` objects, ensuring automatic synchronization between visual and linear views. Changes made in either representation immediately reflect in the other.

| Component | Structure Role | Screenplay Role |
|-----------|---------------|----------------|
| `Scene` | Visual canvas element content | Sequential script content |
| `StructureElement` | Canvas positioning wrapper | N/A |
| `ScreenplayElement` | N/A | Sequential ordering wrapper |
| `Character` | Visual relationship mapping | Script character tracking |

**Sources:** [src/document/scene.h:308-320](), [src/document/screenplay.cpp:285-307]()

## Content Hierarchy

### Scene-Based Organization

```mermaid
graph TD
    subgraph "Scene Container"
        SCENE["Scene<br/>id, synopsis, color"]
        HEADING["SceneHeading<br/>locationType, location, moment"]
        ELEMENTS["SceneElement List<br/>Action, Character, Dialogue, etc"]
        SCENE_NOTES["Notes<br/>Scene-level notes"]
        SCENE_ATTACH["Attachments<br/>Scene-level files"]
    end
    
    subgraph "Element Types"
        ACTION["Action<br/>Narrative description"]
        CHARACTER["Character<br/>Speaker identification"]
        DIALOGUE["Dialogue<br/>Spoken content"]
        PARENT["Parenthetical<br/>Acting direction"]
        SHOT["Shot<br/>Camera instruction"]
        TRANS["Transition<br/>Scene transition"]
    end
    
    SCENE --> HEADING
    SCENE --> ELEMENTS
    SCENE --> SCENE_NOTES
    SCENE --> SCENE_ATTACH
    ELEMENTS --> ACTION
    ELEMENTS --> CHARACTER
    ELEMENTS --> DIALOGUE
    ELEMENTS --> PARENT
    ELEMENTS --> SHOT
    ELEMENTS --> TRANS
```

Each `Scene` serves as a self-contained unit with its own heading, content elements, notes, and attachments. The scene heading follows standard screenplay formatting (`INT./EXT. LOCATION - TIME`).

**Sources:** [src/document/scene.h:308-380](), [src/document/scene.cpp:195-213]()

### Character Management System

```mermaid
graph LR
    subgraph "Character Database"
        CHAR["Character<br/>name, type, designation"]
        CHAR_NOTES["Notes<br/>Character description"]
        CHAR_ATTACH["Attachments<br/>Character assets"]
        PHOTOS["Photos List<br/>Character images"]
        RELATIONS["Relationships<br/>Character connections"]
    end
    
    subgraph "Character Relationships"
        REL["Relationship<br/>name, direction"]
        REL_NOTES["Notes<br/>Relationship details"]
        WITH_CHAR["Target Character<br/>Relationship target"]
    end
    
    CHAR --> CHAR_NOTES
    CHAR --> CHAR_ATTACH
    CHAR --> PHOTOS
    CHAR --> RELATIONS
    RELATIONS --> REL
    REL --> REL_NOTES
    REL --> WITH_CHAR
```

The character system maintains a centralized database of all characters with rich metadata, relationships, and visual assets.

**Sources:** [src/document/structure.h:367-550](), [src/document/structure.cpp:1334-1500]()

## File System Management

### DocumentFileSystem Architecture

```mermaid
graph TB
    subgraph "DocumentFileSystem"
        DFS["DocumentFileSystem<br/>ZIP-based Storage"]
        HEADER["Header JSON<br/>Document metadata"]
        FILES["Internal Files<br/>Embedded assets"]
        TEMP["QTemporaryDir<br/>Working directory"]
    end
    
    subgraph "File Operations"
        LOAD["load()<br/>Extract from ZIP/Binary"]
        SAVE["save()<br/>Package to ZIP"]
        ADD["add()/addImage()<br/>Embed external files"]
        CLEANUP["cleanup()<br/>Remove unreferenced files"]
    end
    
    subgraph "Storage Formats"
        ZIP["ZIP Format<br/>Standard archive"]
        BINARY["Binary Format<br/>Custom packed format"]
        ENCRYPTED["Encrypted Header<br/>Protected metadata"]
    end
    
    DFS --> HEADER
    DFS --> FILES
    DFS --> TEMP
    DFS --> LOAD
    DFS --> SAVE
    DFS --> ADD
    DFS --> CLEANUP
    SAVE --> ZIP
    SAVE --> BINARY
    HEADER --> ENCRYPTED
```

The `DocumentFileSystem` provides an embedded file system within Scrite documents, supporting both legacy binary format and modern ZIP-based storage with optional encryption.

**Sources:** [src/document/documentfilesystem.h:26-88](), [src/document/documentfilesystem.cpp:120-290]()

### Asset Management

The system automatically manages embedded assets through reference counting and cleanup mechanisms:

```mermaid
graph LR
    ASSETS["External Assets<br/>Images, PDFs, etc"]
    DFS_ADD["addFile()/addImage()<br/>Embed with unique paths"]
    INTERNAL["Internal References<br/>Relative paths"]
    AUCTION["auction() Signal<br/>Reference counting"]
    CLEANUP["cleanup()<br/>Remove unreferenced"]
    
    ASSETS --> DFS_ADD
    DFS_ADD --> INTERNAL
    INTERNAL --> AUCTION
    AUCTION --> CLEANUP
```

**Sources:** [src/document/documentfilesystem.cpp:441-500](), [src/document/scritedocument.cpp:157-189]()

## Document Lifecycle Management

### Auto-Save and Backup System

The document system provides comprehensive data protection through auto-save and backup mechanisms:

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| Auto-Save | `m_autoSaveTimer` with configurable intervals | 30-3600 seconds |
| Backup Creation | Timestamped copies in `[Document] Backups/` folder | User-configurable count |
| Crash Recovery | Automatic backup restoration on startup | Transparent to user |
| Collaboration | Multi-user document sharing with conflict resolution | Email-based permissions |

**Sources:** [src/document/scritedocument.cpp:758-786](), [src/document/scritedocument.h:80-140]()

### Modification Tracking

```mermaid
graph TD
    MOD_TRIGGER["Content Modification"]
    MARK_MODIFIED["markAsModified()"]
    AUTO_SAVE_CHECK["Auto-save Enabled?"]
    SCHEDULE_SAVE["Schedule Auto-save"]
    BACKUP_CHECK["Backup Needed?"]
    CREATE_BACKUP["Create Timestamped Backup"]
    UPDATE_UI["Update Window Title"]
    
    MOD_TRIGGER --> MARK_MODIFIED
    MARK_MODIFIED --> AUTO_SAVE_CHECK
    AUTO_SAVE_CHECK -->|Yes| SCHEDULE_SAVE
    MARK_MODIFIED --> BACKUP_CHECK
    BACKUP_CHECK -->|Yes| CREATE_BACKUP
    MARK_MODIFIED --> UPDATE_UI
```

**Sources:** [src/document/scritedocument.cpp:1450-1500](), [src/document/modifiable.h:25-45]()

## Integration Points

The Document System serves as the foundation for other major systems in Scrite:

- **UI Layer**: Provides data models for QML views through `QAbstractListModel` implementations
- **Import/Export**: Exposes document content through standardized interfaces
- **Text Processing**: Supplies content to formatting and rendering engines
- **Search**: Enables full-text search across all document content
- **Collaboration**: Manages multi-user access and synchronization

**Sources:** [src/document/scritedocument.h:298-350](), [src/document/screenplay.cpp:283-450]()

---

