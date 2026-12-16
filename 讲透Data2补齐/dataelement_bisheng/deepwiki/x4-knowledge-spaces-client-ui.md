<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/bisheng · extra page Knowledge Spaces (Client UI) · fetched 2026-11-22 -->

# Knowledge Spaces (Client UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/backend/test/knowledge/test_failed_file_visibility.py](src/backend/test/knowledge/test_failed_file_visibility.py)
- [src/backend/test/llm/test_tencent_provider.py](src/backend/test/llm/test_tencent_provider.py)
- [src/frontend/client/eslint-suppressions.json](src/frontend/client/eslint-suppressions.json)
- [src/frontend/client/src/api/channels.ts](src/frontend/client/src/api/channels.ts)
- [src/frontend/client/src/api/knowledge.ts](src/frontend/client/src/api/knowledge.ts)
- [src/frontend/client/src/components/ChannelMemberDialog.tsx](src/frontend/client/src/components/ChannelMemberDialog.tsx)
- [src/frontend/client/src/components/ChannelMemberManagementPanel.tsx](src/frontend/client/src/components/ChannelMemberManagementPanel.tsx)
- [src/frontend/client/src/components/Chat/Presentation.tsx](src/frontend/client/src/components/Chat/Presentation.tsx)
- [src/frontend/client/src/components/SidePanel/Agents/ActionsInput.tsx](src/frontend/client/src/components/SidePanel/Agents/ActionsInput.tsx)
- [src/frontend/client/src/components/SidePanel/Builder/ActionsInput.tsx](src/frontend/client/src/components/SidePanel/Builder/ActionsInput.tsx)
- [src/frontend/client/src/components/permission/PermissionDraftEditor.tsx](src/frontend/client/src/components/permission/PermissionDraftEditor.tsx)
- [src/frontend/client/src/components/permission/PermissionDraftPanel.tsx](src/frontend/client/src/components/permission/PermissionDraftPanel.tsx)
- [src/frontend/client/src/components/permission/PermissionDraftPickerDialog.tsx](src/frontend/client/src/components/permission/PermissionDraftPickerDialog.tsx)
- [src/frontend/client/src/components/permission/PermissionLevelMenu.tsx](src/frontend/client/src/components/permission/PermissionLevelMenu.tsx)
- [src/frontend/client/src/components/permission/UnifiedPermissionControls.tsx](src/frontend/client/src/components/permission/UnifiedPermissionControls.tsx)
- [src/frontend/client/src/components/permission/permissionDialogStyles.ts](src/frontend/client/src/components/permission/permissionDialogStyles.ts)
- [src/frontend/client/src/hooks/Input/useTextToSpeechEdge.ts](src/frontend/client/src/hooks/Input/useTextToSpeechEdge.ts)
- [src/frontend/client/src/locales/en/translation.json](src/frontend/client/src/locales/en/translation.json)
- [src/frontend/client/src/locales/ja/translation.json](src/frontend/client/src/locales/ja/translation.json)
- [src/frontend/client/src/locales/zh-Hans/translation.json](src/frontend/client/src/locales/zh-Hans/translation.json)
- [src/frontend/client/src/pages/ChannelSquare.tsx](src/frontend/client/src/pages/ChannelSquare.tsx)
- [src/frontend/client/src/pages/ChannelSquareCard.tsx](src/frontend/client/src/pages/ChannelSquareCard.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelPreviewDrawer.tsx](src/frontend/client/src/pages/Subscription/ChannelPreviewDrawer.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelBusinessSettings.tsx](src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelBusinessSettings.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelPermissionSettings.tsx](src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelPermissionSettings.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelSettingsPage.test.tsx](src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelSettingsPage.test.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelSettingsPage.tsx](src/frontend/client/src/pages/Subscription/ChannelSettings/ChannelSettingsPage.tsx)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/useChannelSettingsForm.test.ts](src/frontend/client/src/pages/Subscription/ChannelSettings/useChannelSettingsForm.test.ts)
- [src/frontend/client/src/pages/Subscription/ChannelSettings/useChannelSettingsForm.ts](src/frontend/client/src/pages/Subscription/ChannelSettings/useChannelSettingsForm.ts)
- [src/frontend/client/src/pages/Subscription/CreateChannel/AddSourceDropdown.tsx](src/frontend/client/src/pages/Subscription/CreateChannel/AddSourceDropdown.tsx)
- [src/frontend/client/src/pages/Subscription/CreateChannel/CrawlPreviewDialog.tsx](src/frontend/client/src/pages/Subscription/CreateChannel/CrawlPreviewDialog.tsx)
- [src/frontend/client/src/pages/Subscription/CreateChannel/FilterConditionEditor.tsx](src/frontend/client/src/pages/Subscription/CreateChannel/FilterConditionEditor.tsx)
- [src/frontend/client/src/pages/Subscription/CreateChannel/SubChannelBlock.tsx](src/frontend/client/src/pages/Subscription/CreateChannel/SubChannelBlock.tsx)
- [src/frontend/client/src/pages/Subscription/Sidebar/ChannelItem.tsx](src/frontend/client/src/pages/Subscription/Sidebar/ChannelItem.tsx)
- [src/frontend/client/src/pages/Subscription/Sidebar/ChannelSidebar.tsx](src/frontend/client/src/pages/Subscription/Sidebar/ChannelSidebar.tsx)
- [src/frontend/client/src/pages/Subscription/channelContentAccess.test.ts](src/frontend/client/src/pages/Subscription/channelContentAccess.test.ts)
- [src/frontend/client/src/pages/Subscription/channelContentAccess.ts](src/frontend/client/src/pages/Subscription/channelContentAccess.ts)
- [src/frontend/client/src/pages/Subscription/channelUtils.ts](src/frontend/client/src/pages/Subscription/channelUtils.ts)
- [src/frontend/client/src/pages/Subscription/hooks/useCreateChannelForm.ts](src/frontend/client/src/pages/Subscription/hooks/useCreateChannelForm.ts)
- [src/frontend/client/src/pages/Subscription/hooks/useSourceManager.ts](src/frontend/client/src/pages/Subscription/hooks/useSourceManager.ts)
- [src/frontend/client/src/pages/Subscription/index.tsx](src/frontend/client/src/pages/Subscription/index.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/FilePreviewPage.tsx](src/frontend/client/src/pages/knowledge/FilePreview/FilePreviewPage.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/Sidebar.tsx](src/frontend/client/src/pages/knowledge/FilePreview/Sidebar.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/TopBar.tsx](src/frontend/client/src/pages/knowledge/FilePreview/TopBar.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/index.tsx](src/frontend/client/src/pages/knowledge/FilePreview/index.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/viewers/XlsxViewer.tsx](src/frontend/client/src/pages/knowledge/FilePreview/viewers/XlsxViewer.tsx)
- [src/frontend/client/src/pages/knowledge/FilePreview/viewers/index.ts](src/frontend/client/src/pages/knowledge/FilePreview/viewers/index.ts)
- [src/frontend/client/src/pages/knowledge/KnowledgeSpacePreviewDrawer.tsx](src/frontend/client/src/pages/knowledge/KnowledgeSpacePreviewDrawer.tsx)
- [src/frontend/client/src/pages/knowledge/KnowledgeSquare.tsx](src/frontend/client/src/pages/knowledge/KnowledgeSquare.tsx)
- [src/frontend/client/src/pages/knowledge/KnowledgeSquareCard.tsx](src/frontend/client/src/pages/knowledge/KnowledgeSquareCard.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/CompoundSearchInput.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/CompoundSearchInput.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceShareDialog.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceShareDialog.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx](src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.test.tsx](src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.test.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.tsx](src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.tsx)
- [src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.test.ts](src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.test.ts)
- [src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.ts](src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.ts)
- [src/frontend/client/src/pages/knowledge/hooks/useFileManager.ts](src/frontend/client/src/pages/knowledge/hooks/useFileManager.ts)
- [src/frontend/client/src/pages/knowledge/hooks/useFileUpload.ts](src/frontend/client/src/pages/knowledge/hooks/useFileUpload.ts)
- [src/frontend/client/src/pages/knowledge/index.tsx](src/frontend/client/src/pages/knowledge/index.tsx)
- [src/frontend/client/src/pages/knowledge/knowledgeUtils.ts](src/frontend/client/src/pages/knowledge/knowledgeUtils.ts)
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeFolderTree.tsx](src/frontend/client/src/pages/knowledge/sidebar/KnowledgeFolderTree.tsx)
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceItem.tsx](src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceItem.tsx)
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceSidebar.tsx](src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceSidebar.tsx)
- [src/frontend/client/src/types/chat/index.ts](src/frontend/client/src/types/chat/index.ts)
- [src/frontend/client/src/utils/files.ts](src/frontend/client/src/utils/files.ts)
- [src/frontend/platform/eslint-suppressions.json](src/frontend/platform/eslint-suppressions.json)
- [src/frontend/platform/public/locales/en-US/bs.json](src/frontend/platform/public/locales/en-US/bs.json)
- [src/frontend/platform/public/locales/ja/bs.json](src/frontend/platform/public/locales/ja/bs.json)
- [src/frontend/platform/public/locales/zh-Hans/bs.json](src/frontend/platform/public/locales/zh-Hans/bs.json)
- [src/frontend/platform/src/pages/ModelPage/manage/ModelItem.tsx](src/frontend/platform/src/pages/ModelPage/manage/ModelItem.tsx)

</details>



This page details the client-side user experience for Knowledge Spaces within Bisheng. It covers the interactive elements such as the sidebar and folder tree, the file listing in `SpaceDetail`, file upload mechanisms, sharing functionalities, the discovery interface ("Knowledge Square"), and file preview viewers.

## Knowledge Space Overview

The Knowledge Space UI provides a centralized hub for users to manage, organize, and interact with their knowledge assets. It integrates file management, search, sharing, and preview capabilities into a cohesive experience. The primary entry point for Knowledge Spaces is the `Knowledge` component [src/frontend/client/src/pages/knowledge/index.tsx:49-50](), which orchestrates the various sub-components.

### Knowledge Space Structure

A Knowledge Space (`KnowledgeSpace` type [src/frontend/client/src/api/knowledge.ts:99-143]()) is a container for `KnowledgeFile` objects [src/frontend/client/src/api/knowledge.ts:175-215](), which can be either files or folders. Each space has properties like `name`, `description`, `visibility`, `creator`, `memberCount`, and `fileCount`. Files within a space can have various `FileStatus` [src/frontend/client/src/api/knowledge.ts:25-34]() (e.g., `UPLOADING`, `PROCESSING`, `SUCCESS`, `FAILED`) and `FileType` [src/frontend/client/src/api/knowledge.ts:37-59]() (e.g., `PDF`, `DOCX`, `HTML`, `FOLDER`).

## Sidebar and Folder Tree

The `KnowledgeSpaceSidebar` component [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceSidebar.tsx]() is responsible for displaying the user's knowledge spaces and a hierarchical folder tree within the active space.

### Space List

The sidebar presents a list of "My Spaces" and "Joined Spaces", fetched via `getMineSpacesApi` and `getJoinedSpacesApi` respectively [src/frontend/client/src/pages/knowledge/index.tsx:123-133](). These lists are sorted by `UPDATE_TIME` [src/frontend/client/src/api/knowledge.ts:79-80](). Each space item (`KnowledgeSpaceItem` [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceItem.tsx]()) displays the space name, an icon, and provides options for pinning/unpinning, editing, and deleting the space.

### Folder Tree

Within an active Knowledge Space, the `KnowledgeFolderTree` component [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeFolderTree.tsx]() renders the folder structure. Users can navigate through folders, creating new ones as needed. The `useFileManager` hook [src/frontend/client/src/pages/knowledge/hooks/useFileManager.ts]() manages file and folder operations, including creation, renaming, and deletion.

```mermaid
graph TD
    A[Knowledge Component] --> B[KnowledgeSpaceSidebar]
    B --> C{Space List}
    B --> D{Folder Tree}
    C --> C1[My Spaces]
    C --> C2[Joined Spaces]
    D --> D1[KnowledgeFolderTree]
    D1 -- "Navigates" --> E[KnowledgeSpaceContent]
    E -- "Manages Files/Folders" --> F[useFileManager]
    F -- "API Calls" --> G[Backend Knowledge Service]
```
Sources:
- [src/frontend/client/src/pages/knowledge/index.tsx:49-50]()
- [src/frontend/client/src/pages/knowledge/index.tsx:123-133]()
- [src/frontend/client/src/api/knowledge.ts:79-80]()
- [src/frontend/client/src/api/knowledge.ts:99-143]()
- [src/frontend/client/src/api/knowledge.ts:175-215]()
- [src/frontend/client/src/api/knowledge.ts:25-34]()
- [src/frontend/client/src/api/knowledge.ts:37-59]()
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceSidebar.tsx]()
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeSpaceItem.tsx]()
- [src/frontend/client/src/pages/knowledge/sidebar/KnowledgeFolderTree.tsx]()
- [src/frontend/client/src/pages/knowledge/hooks/useFileManager.ts]()

## SpaceDetail File List

The `KnowledgeSpaceContent` component [src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx:143-166]() displays the files and folders within the currently active Knowledge Space. It provides functionalities for searching, filtering, sorting, and managing individual files or batches of files.

### File Card and List View

Files are rendered either as `FileCard` components [src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx:89-126]() in a grid layout or as rows in a `FileListView` [src/frontend/client/src/pages/knowledge/SpaceDetail/FileListView.tsx](). Each `FileCard` displays file details such as name, type, size, status, and tags. It also includes actions like download, rename, delete, edit tags, and retry processing. The `renderHighlightedName` function [src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx:27-36]() highlights search keywords within file names.

### Search, Filter, and Sort

The `CompoundSearchInput` component [src/frontend/client/src/pages/knowledge/SpaceDetail/CompoundSearchInput.tsx]() allows users to search for files by keyword. The `FileListToolbar` [src/frontend/client/src/pages/knowledge/SpaceDetail/FileListToolbar.tsx]() provides options to filter files by `FileStatus` and sort them by `SortType` (e.g., `NAME`, `TYPE`, `SIZE`, `UPDATE_TIME`) and `SortDirection` (e.g., `ASC`, `DESC`) [src/frontend/client/src/api/knowledge.ts:69-86]().

### Batch Operations

Users can select multiple files and perform batch operations such as download, tag, retry, move, and delete. These actions are exposed through a dropdown menu in the `KnowledgeSpaceHeader` [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx:106-158]().

```mermaid
graph TD
    A[KnowledgeSpaceContent] --> B[KnowledgeSpaceHeader]
    A --> C[FileListToolbar]
    A --> D[FileCard / FileListView]
    B -- "Batch Actions" --> E[ActionMenuContent]
    C -- "Search/Filter/Sort" --> F[CompoundSearchInput]
    D -- "Individual File Actions" --> G[ActionMenuContent]
    D -- "File Details" --> H[FileIconRenderer]
    D -- "File Details" --> I[TagGroup]
    D -- "File Status" --> J[isKnowledgeItemUploading, isKnowledgeItemRetryable]
```
Sources:
- [src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx:143-166]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx:89-126]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/FileListView.tsx]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/FileCard.tsx:27-36]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/CompoundSearchInput.tsx]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/FileListToolbar.tsx]()
- [src/frontend/client/src/api/knowledge.ts:69-86]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx:106-158]()

## Upload Hooks

The client UI provides several ways to upload files and folders into a Knowledge Space. The `useFileUpload` hook [src/frontend/client/src/pages/knowledge/hooks/useFileUpload.ts]() manages the upload process, including handling file selection, progress, and error states.

### File and Folder Upload

Users can upload individual files or entire folders. The `onUploadFile` and `onUploadFolder` callbacks in `KnowledgeSpaceContent` [src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx:97-101]() trigger the upload logic. The `knowledgeUploadCapabilities` utility [src/frontend/client/src/pages/knowledge/knowledgeUploadCapabilities.ts]() determines supported file types and size limits, which are resolved from the `bishengConfState` [src/frontend/client/src/pages/appChat/store/atoms.ts]().

### Web Link Import

The UI also supports importing content from web links. The `onTriggerWebLink` callback [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx:34]() initiates this process, which uses the `importWebLinkApi` [src/frontend/client/src/api/knowledge.ts:1000-1002]() to fetch and process the web content. The `resolveLocalizedKnowledgeImportError` function [src/frontend/client/src/pages/knowledge/webLinkI18n.ts]() handles localized error messages for web link imports.

### Drag and Drop

The `useFileDragDrop` hook [src/frontend/client/src/pages/knowledge/hooks/useFileDragDrop.ts]() enables drag-and-drop functionality for uploading files. This provides an intuitive way for users to add content to their Knowledge Spaces.

```mermaid
graph TD
    A[User Action] --> B{Upload File/Folder}
    A --> C{Import Web Link}
    A --> D{Drag & Drop}

    B -- "onUploadFile/Folder" --> E[useFileUpload]
    C -- "onTriggerWebLink" --> F[importWebLinkApi]
    D -- "useFileDragDrop" --> E

    E -- "File Processing" --> G[Backend Knowledge Service]
    F -- "Web Content Processing" --> G
    E -- "Upload Limits" --> H[knowledgeUploadCapabilities]
    H -- "Configuration" --> I[bishengConfState]
```
Sources:
- [src/frontend/client/src/pages/knowledge/hooks/useFileUpload.ts]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/index.tsx:97-101]()
- [src/frontend/client/src/pages/knowledge/knowledgeUploadCapabilities.ts]()
- [src/frontend/client/src/pages/appChat/store/atoms.ts]()
- [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceHeader.tsx:34]()
- [src/frontend/client/src/api/knowledge.ts:1000-1002]()
- [src/frontend/client/src/pages/knowledge/webLinkI18n.ts]()
- [src/frontend/client/src/pages/knowledge/hooks/useFileDragDrop.ts]()

## Share Dialog and Settings

Knowledge Spaces can be shared with other users, and their settings can be configured.

### Share Dialog

The `KnowledgeSpaceShareDialog` component [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceShareDialog.tsx]() facilitates sharing a Knowledge Space. It allows users to set the `VisibilityType` [src/frontend/client/src/api/knowledge.ts:62-66]() (Public, Private, Approval) and manage permissions. The `buildClientShareUrl` function [src/frontend/client/src/components/CopyShareLinkButton.tsx]() generates shareable links.

### Space Settings

The `KnowledgeSpaceSettingsPage` [src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.tsx]() provides an interface for configuring various aspects of a Knowledge Space, such as its name, description, and other advanced settings. The `useKnowledgeSpaceSettingsForm` hook [src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.ts]() manages the form state and submission logic for these settings.

### Permissions

Permissions for Knowledge Spaces are managed through the `UnifiedPermissionControls` component [src/frontend/client/src/components/permission/UnifiedPermissionControls.tsx](). The `hasKnowledgeSpaceAction` hook [src/frontend/client/src/pages/knowledge/hooks/useKnowledgeSpacePermissions.ts]() and `getMyResourcePermissions` API [src/frontend/client/src/api/permission.ts:10-11]() are used to determine user capabilities within a space, gating UI elements and actions.

```mermaid
graph TD
    A[KnowledgeSpaceContent] --> B[KnowledgeSpaceShareDialog]
    A --> C[KnowledgeSpaceSettingsPage]

    B -- "VisibilityType" --> D[KnowledgeSpace]
    B -- "Share URL" --> E[buildClientShareUrl]

    C -- "Form Management" --> F[useKnowledgeSpaceSettingsForm]
    C -- "Permissions" --> G[UnifiedPermissionControls]
    G -- "Check Permissions" --> H[hasKnowledgeSpaceAction]
    G -- "Fetch Permissions" --> I[getMyResourcePermissions]
```
Sources:
- [src/frontend/client/src/pages/knowledge/SpaceDetail/KnowledgeSpaceShareDialog.tsx]()
- [src/frontend/client/src/api/knowledge.ts:62-66]()
- [src/frontend/client/src/components/CopyShareLinkButton.tsx]()
- [src/frontend/client/src/pages/knowledge/SpaceSettings/KnowledgeSpaceSettingsPage.tsx]()
- [src/frontend/client/src/pages/knowledge/SpaceSettings/useKnowledgeSpaceSettingsForm.ts]()
- [src/frontend/client/src/components/permission/UnifiedPermissionControls.tsx]()
- [src/frontend/client/src/pages/knowledge/hooks/useKnowledgeSpacePermissions.ts]()
- [src/frontend/client/src/api/permission.ts:10-11]()

## Knowledge Square / Discovery

The "Knowledge Square" provides a discovery mechanism for users to find and join public or approval-based Knowledge Spaces.

### Knowledge Square Interface

The `KnowledgeSquare` component [src/frontend/client/src/pages/knowledge/KnowledgeSquare.tsx]() displays a list of available spaces. Each space is represented by a `KnowledgeSquareCard` [src/frontend/client/src/pages/knowledge/KnowledgeSquareCard.tsx](), showing its name, description, and options to join or view details. The `squareStatusOverride` state [src/frontend/client/src/pages/knowledge/index.tsx:104-106]() manages the join status (e.g., "join", "joined", "pending", "rejected") for spaces displayed in the square.

### Preview Drawer

When a user clicks on a space in the Knowledge Square, a `KnowledgeSpacePreviewDrawer` [src/frontend/client/src/pages/knowledge/KnowledgeSpacePreviewDrawer.tsx]() opens, providing a detailed view of the space without actually joining it. This preview allows users to examine the space's content and decide whether to join. The `getSpaceInfoApi` [src/frontend/client/src/api/knowledge.ts:1000-1002]() is used to fetch detailed information for the preview.

```mermaid
graph TD
    A[Knowledge Component] --> B[KnowledgeSquare]
    B --> C[KnowledgeSquareCard]
    C -- "View Details" --> D[KnowledgeSpacePreviewDrawer]
    D -- "Fetches Space Info" --> E[getSpaceInfoApi]
    C -- "Join Status" --> F[squareStatusOverride]
```
Sources:
- [src/frontend/client/src/pages/knowledge/KnowledgeSquare.tsx]()
- [src/frontend/client/src/pages/knowledge/KnowledgeSquareCard.tsx]()
- [src/frontend/client/src/pages/knowledge/index.tsx:104-106]()
- [src/frontend/client/src/pages/knowledge/KnowledgeSpacePreviewDrawer.tsx]()
- [src/frontend/client/src/api/knowledge.ts:1000-1002]()

## File Preview Viewers

The client UI includes integrated viewers for various file types, allowing users to preview documents directly within the application.

### File Preview Page

The `FilePreviewPage` component [src/frontend/client/src/pages/knowledge/FilePreview/FilePreviewPage.tsx]() is the main container for displaying file previews. It dynamically loads the appropriate viewer based on the file's `FileType` [src/frontend/client/src/api/knowledge.ts:37-59](). The `isKnowledgeItemPreviewable` utility [src/frontend/client/src/pages/knowledge/knowledgeUtils.ts:19-20]() determines if a file can be previewed.

### Top Bar Actions

The `TopBar` component [src/frontend/client/src/pages/knowledge/FilePreview/TopBar.tsx]() within the preview viewer provides actions such as downloading the file and navigating back to the Knowledge Space.

```mermaid
graph TD
    A[FileCard] -- "onPreview" --> B[FilePreviewPage]
    B --> C{File Type Check}
    C -- "PDF" --> D[PDF Viewer]
    C -- "Image" --> E[Image Viewer]
    C -- "Text/Code" --> F[Text/Code Viewer]
    C -- "Other" --> G[Download Prompt]
    B --> H[TopBar]
    H -- "Download" --> I[onDownloadFile]
    H -- "Back" --> J[onNavigateFolder]
```
Sources:
- [src/frontend/client/src/pages/knowledge/FilePreview/FilePreviewPage.tsx]()
- [src/frontend/client/src/api/knowledge.ts:37-59]()
- [src/frontend/client/src/pages/knowledge/knowledgeUtils.ts:19-20]()
- [src/frontend/client/src/pages/knowledge/FilePreview/TopBar.tsx]()

---

