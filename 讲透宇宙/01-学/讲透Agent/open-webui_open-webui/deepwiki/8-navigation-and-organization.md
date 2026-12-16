<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 8 Navigation and Organization · fetched 2026-11-13 -->

# Navigation and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/lib/apis/folders/index.ts](src/lib/apis/folders/index.ts)
- [src/lib/components/chat/Placeholder/FolderTitle.svelte](src/lib/components/chat/Placeholder/FolderTitle.svelte)
- [src/lib/components/chat/Tags.svelte](src/lib/components/chat/Tags.svelte)
- [src/lib/components/common/DragGhost.svelte](src/lib/components/common/DragGhost.svelte)
- [src/lib/components/common/EmojiPicker.svelte](src/lib/components/common/EmojiPicker.svelte)
- [src/lib/components/common/Folder.svelte](src/lib/components/common/Folder.svelte)
- [src/lib/components/layout/Navbar/Menu.svelte](src/lib/components/layout/Navbar/Menu.svelte)
- [src/lib/components/layout/Sidebar.svelte](src/lib/components/layout/Sidebar.svelte)
- [src/lib/components/layout/Sidebar/ChatItem.svelte](src/lib/components/layout/Sidebar/ChatItem.svelte)
- [src/lib/components/layout/Sidebar/ChatMenu.svelte](src/lib/components/layout/Sidebar/ChatMenu.svelte)
- [src/lib/components/layout/Sidebar/Folders.svelte](src/lib/components/layout/Sidebar/Folders.svelte)
- [src/lib/components/layout/Sidebar/Folders/FolderMenu.svelte](src/lib/components/layout/Sidebar/Folders/FolderMenu.svelte)
- [src/lib/components/layout/Sidebar/RecursiveFolder.svelte](src/lib/components/layout/Sidebar/RecursiveFolder.svelte)
- [src/lib/components/layout/Sidebar/Section.svelte](src/lib/components/layout/Sidebar/Section.svelte)
- [src/lib/components/layout/Sidebar/UserMenu.svelte](src/lib/components/layout/Sidebar/UserMenu.svelte)

</details>



## Purpose and Scope

Navigation and Organization covers how Open WebUI’s sidebar brings together chat navigation, folders, pinned items, feature links, and user controls. The sidebar connects these entry points to shared UI state and frontend API modules; this page introduces those relationships and links to child pages for implementation details [src/lib/components/layout/Sidebar.svelte:8-38]().

Sources: [src/lib/components/layout/Sidebar.svelte:8-38]()

---

## Component Hierarchy and Navigation Flow

`Sidebar.svelte` is the navigation hub. It imports components for chat items, folders, channels, pinned notes and models, search, and the user menu. `Folders.svelte` renders root folders through `RecursiveFolder.svelte`, which can contain nested folders and chat items [src/lib/components/layout/Sidebar.svelte:66-81](), [src/lib/components/layout/Sidebar/Folders.svelte:6-14](), [src/lib/components/layout/Sidebar/Folders.svelte:47-92](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:39-51]().

The sidebar also coordinates navigation state and data loading through shared stores and API modules. Its menu entries include Notes, Workspace, Automations, Calendar, and Playground, with visibility depending on feature configuration and user permissions [src/lib/components/layout/Sidebar.svelte:8-38](), [src/lib/components/layout/Sidebar.svelte:157-200]().

**Title: Sidebar Navigation and Component Relationships**

```mermaid
graph TD
    Sidebar["Sidebar.svelte"] --> ChatItem["ChatItem.svelte"]
    Sidebar --> Folders["Folders.svelte"]
    Sidebar --> SearchModal["SearchModal.svelte"]
    Sidebar --> UserMenu["UserMenu.svelte"]
    Sidebar --> PinnedItems["PinnedModelList.svelte and PinnedNoteList.svelte"]
    Sidebar --> ChannelItem["ChannelItem.svelte"]
    Folders --> RecursiveFolder["RecursiveFolder.svelte"]
    RecursiveFolder --> NestedFolder["RecursiveFolder.svelte"]
    RecursiveFolder --> FolderChat["ChatItem.svelte"]
```

Sources: [src/lib/components/layout/Sidebar.svelte:66-81](), [src/lib/components/layout/Sidebar/Folders.svelte:6-14](), [src/lib/components/layout/Sidebar/Folders.svelte:47-92](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:39-51]()

---

## Folder Registry: Managing Deeply Nested State

`Sidebar.svelte` defines a `folderRegistry` keyed by folder ID, with optional handlers for refreshing folder items and updating chat activity or read state. The sidebar uses the registry to refresh a selected folder’s items; `RecursiveFolder.svelte` also uses it to refresh affected folders after read-state changes [src/lib/components/layout/Sidebar.svelte:132-155](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:143-150](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:160-168]().

This registry provides a communication path between the sidebar and folder-specific UI without requiring the parent to directly manipulate each nested folder’s contents. For details on the hierarchy and folder operations, see [Folder System](#8.2) [src/lib/components/layout/Sidebar.svelte:132-155]().

**Title: Folder Registry Interaction**

```mermaid
graph LR
    Sidebar["Sidebar.svelte"] --> Registry["folderRegistry"]
    Registry --> FolderItems["setFolderItems"]
    RecursiveFolder["RecursiveFolder.svelte"] --> Registry
    RecursiveFolder --> ReadState["setChatReadAt"]
    RecursiveFolder --> Refresh["setFolderItems"]
```

Sources: [src/lib/components/layout/Sidebar.svelte:132-155](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:143-150](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:160-168]()

---

## Drag-and-Drop System Overview

Folder components support drag-and-drop interactions, and `RecursiveFolder.svelte` checks whether a shared folder is writable before accepting a drop. Folder drops can also handle JSON files by parsing their contents and dispatching an import event [src/lib/components/common/Folder.svelte:33-101](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:181-220]().

The sidebar imports `Sortable` and chat and folder API functions used in organization workflows. The child page covers the specific drag payloads, move behavior, and import/export flows [src/lib/components/layout/Sidebar.svelte:1-4](), [src/lib/components/layout/Sidebar.svelte:45-60]().

**Title: Navigation Organization Concepts and Code Entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        SidebarNav["Sidebar navigation"]
        FolderTree["Nested folder organization"]
        ChatActions["Chat organization"]
        DropImport["Drag and drop and import"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Sidebar["Sidebar.svelte"]
        Folders["Folders.svelte"]
        RecursiveFolder["RecursiveFolder.svelte"]
        ChatItem["ChatItem.svelte"]
        FolderAPI["$lib/apis/folders"]
        ChatAPI["$lib/apis/chats"]
    end
    SidebarNav --> Sidebar
    FolderTree --> Folders
    FolderTree --> RecursiveFolder
    FolderTree --> FolderAPI
    ChatActions --> ChatItem
    ChatActions --> ChatAPI
    DropImport --> RecursiveFolder
```

Sources: [src/lib/components/layout/Sidebar.svelte:45-81](), [src/lib/components/layout/Sidebar/ChatItem.svelte:23-44](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:21-37](), [src/lib/components/layout/Sidebar/Folders.svelte:6-14]()

---

## Chat and Folder Management Features

The sidebar’s chat entries are represented by `ChatItem.svelte`, which uses chat APIs for operations such as archiving, cloning, deleting, and updating chats. Selecting a chat updates read state locally; on mobile, it navigates to the chat route and closes the sidebar [src/lib/components/layout/Sidebar/ChatItem.svelte:23-44](), [src/lib/components/layout/Sidebar/ChatItem.svelte:159-176]().

Folders are presented as owned and shared root lists, with nested rendering delegated to `RecursiveFolder.svelte`. Folder controls include create, mark-all-read, edit, export, and delete actions; access to shared-folder operations can depend on write permission [src/lib/components/layout/Sidebar/Folders.svelte:19-38](), [src/lib/components/layout/Sidebar/Folders.svelte:47-92](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:181-196](), [src/lib/components/layout/Sidebar/Folders/FolderMenu.svelte:53-120]().

For details, see [Chat Item Management](#8.3) and [Folder System](#8.2).

**Title: Sidebar Chat and Folder API Connections**

```mermaid
flowchart LR
    ChatItem["ChatItem.svelte"] --> ChatAPI["$lib/apis/chats"]
    Sidebar["Sidebar.svelte"] --> FolderAPI["$lib/apis/folders"]
    RecursiveFolder["RecursiveFolder.svelte"] --> ChatAPI
    RecursiveFolder --> FolderAPI
    Folders["Folders.svelte"] --> RecursiveFolder
```

Sources: [src/lib/components/layout/Sidebar/ChatItem.svelte:23-44](), [src/lib/components/layout/Sidebar.svelte:45-60](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:21-37](), [src/lib/components/layout/Sidebar/Folders.svelte:6-14]()

---

## User Menu and Profile

`UserMenu.svelte` provides a dropdown associated with user identity and account actions. It accesses user, configuration, and settings stores; its profile UI includes status controls, and its settings-related actions can update the pinned menu items saved in user settings [src/lib/components/layout/Sidebar/UserMenu.svelte:7-18](), [src/lib/components/layout/Sidebar/UserMenu.svelte:55-72](), [src/lib/components/layout/Sidebar/UserMenu.svelte:109-134]().

The sidebar’s menu-item visibility is permission- and feature-aware, while the user menu can fetch usage information when opened under configured conditions. For details, see [User Menu and Profile](#8.5) [src/lib/components/layout/Sidebar.svelte:157-190](), [src/lib/components/layout/Sidebar/UserMenu.svelte:74-94]().

**Title: User Menu and Navigation Code Entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Profile["Profile and account menu"]
        Status["User status"]
        PinnedLinks["Pinned navigation links"]
        ConditionalLinks["Permission-aware navigation"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        UserMenu["UserMenu.svelte"]
        StatusModal["UserStatusModal.svelte"]
        UserSettings["updateUserSettings"]
        Sidebar["Sidebar.svelte"]
        Visibility["isMenuItemVisible"]
    end
    Profile --> UserMenu
    Status --> StatusModal
    PinnedLinks --> UserMenu
    PinnedLinks --> UserSettings
    ConditionalLinks --> Sidebar
    ConditionalLinks --> Visibility
```

Sources: [src/lib/components/layout/Sidebar/UserMenu.svelte:34-72](), [src/lib/components/layout/Sidebar/UserMenu.svelte:109-114](), [src/lib/components/layout/Sidebar.svelte:157-190]()

---

## Child Pages

This parent page outlines how navigation, chat organization, folders, drag-and-drop, and user controls fit together. See the child pages for deeper implementation details:

- [Sidebar Component Architecture](#8.1) — `Sidebar.svelte`, pinned sections, and search modal.
- [Folder System](#8.2) — Hierarchical folders, CRUD, access control, sharing, and `RecursiveFolder`.
- [Chat Item Management](#8.3) — Chat display, pinning, archiving, tagging, search, and chats API.
- [Drag and Drop System](#8.4) — Drag-and-drop reorganization and import/export.
- [User Menu and Profile](#8.5) — User menu, status, and profile management.

Sources: [src/lib/components/layout/Sidebar.svelte:66-81](), [src/lib/components/layout/Sidebar/ChatItem.svelte:23-44](), [src/lib/components/layout/Sidebar/RecursiveFolder.svelte:21-51](), [src/lib/components/layout/Sidebar/UserMenu.svelte:1-18]()

---

