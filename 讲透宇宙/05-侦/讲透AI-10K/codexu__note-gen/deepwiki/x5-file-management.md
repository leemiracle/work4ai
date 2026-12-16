<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page File Management · fetched 2026-11-19 -->

# File Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/app/core/main/editor/folder/folder-stats.tsx](src/app/core/main/editor/folder/folder-stats.tsx)
- [src/app/core/main/editor/markdown/math-extension.tsx](src/app/core/main/editor/markdown/math-extension.tsx)
- [src/app/core/main/file/file-footer.tsx](src/app/core/main/file/file-footer.tsx)
- [src/app/core/main/file/file-item.tsx](src/app/core/main/file/file-item.tsx)
- [src/app/core/main/file/file-manager.tsx](src/app/core/main/file/file-manager.tsx)
- [src/app/core/main/file/folder-item/delete-folder.tsx](src/app/core/main/file/folder-item/delete-folder.tsx)
- [src/app/core/main/file/folder-item/folder-vector-menu.tsx](src/app/core/main/file/folder-item/folder-vector-menu.tsx)
- [src/app/core/main/file/folder-item/index.tsx](src/app/core/main/file/folder-item/index.tsx)
- [src/app/core/main/file/folder-item/paste-in-folder.tsx](src/app/core/main/file/folder-item/paste-in-folder.tsx)
- [src/app/core/main/file/folder-item/paste-into-folder.js](src/app/core/main/file/folder-item/paste-into-folder.js)
- [src/app/core/main/file/folder-item/paste-target.js](src/app/core/main/file/folder-item/paste-target.js)
- [src/app/core/main/file/folder-item/paste-target.spec.mjs](src/app/core/main/file/folder-item/paste-target.spec.mjs)
- [src/app/core/main/file/root-drop.ts](src/app/core/main/file/root-drop.ts)
- [src/app/core/main/file/workspace-selector.tsx](src/app/core/main/file/workspace-selector.tsx)
- [src/app/core/main/mark/organize-notes.tsx](src/app/core/main/mark/organize-notes.tsx)
- [src/lib/files.ts](src/lib/files.ts)
- [src/lib/folder-vector.ts](src/lib/folder-vector.ts)
- [src/lib/path.ts](src/lib/path.ts)
- [src/lib/workspace-name.ts](src/lib/workspace-name.ts)

</details>



This document describes the file management system within the Writing Module. It covers the hierarchical file tree structure, CRUD operations on markdown files and folders, path resolution strategies for different workspace types, remote repository integration, and interactive features like drag-and-drop, context menus, and vector database integration.

---

## File Tree Architecture

The file management system is built around a recursive tree structure that represents both local and remote files. The core data model is the `DirTree` interface, which extends Tauri's `DirEntry` with synchronization and vector calculation metadata.

### DirTree Structure

```mermaid
classDiagram
    class DirTree {
        +string name
        +boolean isFile
        +boolean isDirectory
        +boolean isSymlink
        +DirTree[] children
        +DirTree parent
        +string sha
        +boolean isEditing
        +boolean isLocale
        +string createdAt
        +string modifiedAt
        +boolean loading
        +string vectorCalcStatus
    }
    
    class DirEntry {
        <<Tauri>>
        +string name
        +boolean isFile
        +boolean isDirectory
        +boolean isSymlink
    }
    
    DirTree --|> DirEntry
    DirTree "0..*" --> "0..1" DirTree : parent
    DirTree "1" --> "0..*" DirTree : children
```

Sources: [src/stores/article.ts:22-31]()

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `string` | File or folder name |
| `isFile` | `boolean` | Whether this is a file |
| `isDirectory` | `boolean` | Whether this is a folder |
| `children` | `DirTree[]` | Child items (for folders) |
| `parent` | `DirTree` | Parent folder reference |
| `sha` | `string` | Git SHA hash if synchronized |
| `isEditing` | `boolean` | Whether item is in rename mode |
| `isLocale` | `boolean` | Whether file exists locally |
| `vectorCalcStatus` | `idle \| calculating \| completed` | Status of AI vector indexing |

Sources: [src/stores/article.ts:22-31](), [src/app/core/main/file/file-item.tsx:111-119]()

### State Management

The file tree is managed by `useArticleStore`, a Zustand store that maintains the entire file hierarchy in memory.

```mermaid
graph TB
    Store["useArticleStore"]
    FileTree["fileTree: DirTree[]"]
    Active["activeFilePath: string"]
    Collapsed["collapsibleList: string[]"]
    VectorMap["vectorIndexedFiles: Set<string>"]
    
    Store --> FileTree
    Store --> Active
    Store --> Collapsed
    Store --> VectorMap
    
    FileTree --> |"rendered by"| FileManager["FileManager Component"]
    Active --> |"highlights"| FileItem["FileItem Component"]
    VectorMap --> |"status icon"| FileItem
```

Sources: [src/stores/article.ts:38-101](), [src/app/core/main/file/file-manager.tsx:1-192]()

---

## Path Resolution Strategies

NoteGen supports two workspace types: a default workspace in `AppData` and custom workspace directories. Path resolution varies significantly between these modes.

### Workspace Types

```mermaid
graph LR
    Workspace["Workspace"]
    Default["Default Workspace"]
    Custom["Custom Workspace"]
    
    Workspace --> Default
    Workspace --> Custom
    
    Default --> AppData["BaseDirectory.AppData<br/>article/"]
    Custom --> UserPath["User-specified<br/>absolute path"]
    
    AppData --> LocalFiles["Local Files"]
    UserPath --> LocalFiles
```

Sources: [src/stores/article.ts:281-297](), [src/app/core/main/file/file-item.tsx:182-195]()

### Path Computation

The `computedParentPath` function recursively builds the full path for any tree node by traversing parent references.

```mermaid
flowchart TD
    Start["computedParentPath(item)"]
    Init["path = item.name"]
    HasParent{"item.parent<br/>exists?"}
    Prepend["path = parent.name + '/' + path"]
    CheckGrandparent{"parent.parent<br/>exists?"}
    Recurse["readParentPath(parent)"]
    Return["return path"]
    
    Start --> Init
    Init --> HasParent
    HasParent -->|Yes| Prepend
    HasParent -->|No| Return
    Prepend --> CheckGrandparent
    CheckGrandparent -->|Yes| Recurse
    CheckGrandparent -->|No| Return
    Recurse --> Return
```

Sources: [src/lib/path.ts:3-16]()

The `getCurrentFolder` function navigates the tree to find a folder at a given path by splitting on `/` and traversing children arrays [src/lib/path.ts:18-42]().

---

## CRUD Operations

### File and Folder Creation

**Creating a New Item:**
Users can create files or folders via context menus. This adds a temporary `DirTree` node with `isEditing: true` [src/app/core/main/file/folder-item/index.tsx:142-204]().

**Filename Sanitization Rules:**
- Spaces are replaced with underscores (`_`) [src/app/core/main/file/file-item.tsx:49]().
- `.md` extension is added automatically if missing for files [src/app/core/main/file/file-item.tsx:51]().
- IME (Input Method Editor) support is handled via `isComposing` state to prevent premature sanitization during character synthesis [src/app/core/main/file/file-item.tsx:154-180]().

### File Deletion

Deletion handles local removal via `@tauri-apps/plugin-fs` and optional remote removal via Git provider APIs (GitHub, Gitee, GitLab, Gitea) [src/app/core/main/file/file-item.tsx:20-26]().

```mermaid
flowchart TD
    Delete["handleDeleteFile()"]
    Confirm{"User confirms?"}
    GetPath["computedParentPath(item)"]
    DeleteLocal["remove(path)"]
    HasSha{"item.sha exists?"}
    DeleteRemote["Git API: deleteFile()"]
    RemoveTree["Remove from fileTree"]
    
    Delete --> Confirm
    Confirm -->|Yes| GetPath
    GetPath --> DeleteLocal
    DeleteLocal --> HasSha
    HasSha -->|Yes| DeleteRemote
    HasSha -->|No| RemoveTree
    DeleteRemote --> RemoveTree
```

Sources: [src/app/core/main/file/file-item.tsx:182-368]()

---

## Vector Database Management

A key feature of the file manager is the integration with RAG (Retrieval-Augmented Generation) through vector indexing of Markdown files.

### Indexing Status
- **File Status**: Files display a `Database` icon if they are indexed in the vector store [src/app/core/main/file/file-item.tsx:107-119]().
- **Folder Status**: Folders display a progress indicator (e.g., `5/10`) showing the ratio of indexed Markdown files [src/app/core/main/file/folder-item/index.tsx:115-139]().

### Batch Operations
The `FolderVectorMenu` provides batch processing capabilities:
1. **Batch Calculate**: Recursively collects all `.md` files in a folder and processes them through the embedding model [src/app/core/main/file/folder-item/folder-vector-menu.tsx:24-102]().
2. **Batch Delete**: Removes all vector embeddings associated with files in the selected folder [src/app/core/main/file/folder-item/folder-vector-menu.tsx:105-166]().

Sources: [src/lib/folder-vector.ts:29-122](), [src/app/core/main/file/folder-item/folder-vector-menu.tsx:1-201]()

---

## Interactive Features

### Drag and Drop
The `FileManager` handles both internal moves and external file imports.

- **Internal Move**: Drags a file path and renames it to the target directory [src/app/core/main/file/file-manager.tsx:60-89]().
- **External Import**: Accepts `.md` and image files. Files are sanitized and written to the workspace root [src/app/core/main/file/file-manager.tsx:91-139]().

### Workspace Management
The `FileFooter` component allows users to switch between different workspaces and maintains a history of recently used directories [src/app/core/main/file/file-footer.tsx:24-151]().

```mermaid
graph LR
    Footer["FileFooter"]
    Selector["Workspace Selector"]
    Sort["Sort Controls"]
    Cloud["Cloud Toggle"]
    
    Footer --> Selector
    Footer --> Sort
    Footer --> Cloud
    
    Selector --> |"Switch"| Store["setWorkspacePath()"]
    Store --> Refresh["loadFileTree()"]
```

Sources: [src/app/core/main/file/file-footer.tsx:24-151](), [src/lib/workspace-name.ts:1-13]()

### Note Organization Integration
The `OrganizeNotes` component integrates with the file system by generating new Markdown files from AI-processed fragments ("marks"). It creates a new file with a timestamped name (e.g., `整理笔记_123456.md`) and sets it as the active article [src/app/core/main/mark/organize-notes.tsx:144-160]().

Sources: [src/app/core/main/mark/organize-notes.tsx:132-172]()

---

