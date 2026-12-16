<!-- source: DeepWiki mcp.deepwiki.com · repo waooAI/waoowaoo · page 4 Creative Production Pipeline · fetched 2026-11-12 -->

# Creative Production Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/architecture/modules/asset-scope-ownership.md
- docs/architecture/modules/workspace-resource.md

</details>



This section provides an overview of how creative content is produced, managed, and persisted within the waoowaoo platform. It covers the core components involved in content creation, from the structured representation of creative assets to their generation and storage. The pipeline emphasizes a clear separation of concerns, ensuring that creative intent is translated into concrete, versioned resources.

The creative production pipeline is built around several key concepts: a structured workspace for all project resources, a global asset hub for reusable media, and specialized generation services for images, video, and audio. This design ensures that all generated content is traceable, versioned, and integrated seamlessly into the user's project.

## Workspace Resource Tree

The Workspace Resource Tree is the central mechanism for organizing and persisting all creative content within a project. It represents a single, authoritative tree structure for directories, editable text files, and generated media like images, audio, and video [docs/architecture/modules/workspace-resource.md:5-8](). Unlike older systems that might have parallel entities for authoring files or canvas nodes, waoowaoo consolidates everything into `WorkspaceResource` entities.

Each `WorkspaceResource` has a stable `resourceId` for identity, and its path within a project (`(projectId, activePath)`) is unique [docs/architecture/modules/workspace-resource.md:17-18](). Content and semantics are frozen by version, with user edits or generated results appending new, immutable versions [docs/architecture/modules/workspace-resource.md:25-27](). Agents interact with this tree using project-relative paths, but the actual placement and persistence are managed by the server [docs/architecture/modules/workspace-resource.md:34-41]().

For details, see [Workspace Resource Tree](#4.1).

Sources: [docs/architecture/modules/workspace-resource.md:5-41]()

## Asset Hub & Scope Ownership

The Asset Hub serves as a global, user-level library for reusable creative assets such as characters, scenes, props, reference images, and generated media. While `WorkspaceResource` manages content within a specific project, the Asset Hub provides a mechanism for assets to exist independently and be imported into projects, establishing a clear lineage [docs/architecture/modules/asset-scope-ownership.md:7-8]().

A core principle of the Asset Hub is strict scope ownership. Global assets must belong to the current user, and their `kind` must match the persistent record [docs/architecture/modules/asset-scope-ownership.md:14-15](). Access to assets is governed by `owner` relationships, not just by `publicId` or `storageKey` [docs/architecture/modules/asset-scope-ownership.md:10-11](). All read, modify, update, select, rollback, and delete operations first invoke a shared `scope/ownership resolver` [docs/architecture/modules/asset-scope-ownership.md:18-19]().

**Asset Hub Ownership Resolution**
```mermaid
graph TD
    UserRequest["User Request (e.g., /api/assets/...)"] --> AssetActions["src/lib/assets/services/asset-actions.ts"]
    AssetActions -- "Calls" --> AssetScopeOwnership["src/lib/assets/services/asset-scope-ownership.ts"]
    AssetScopeOwnership -- "Resolves" --> "Asset Owner/Kind/Variant Model"
    "Asset Owner/Kind/Variant Model" -- "Authorizes" --> "Media Access Boundaries"
    "Media Access Boundaries" -- "Grants/Denies" --> "Access to Asset"
    "Access to Asset" -- "If granted" --> StorageAccessPolicy["src/lib/media/storage-access-policy.ts"]
    StorageAccessPolicy -- "Generates" --> SignedURL["Signed URL"]
    SignedURL --> User["User (UI)"]

    subgraph "Asset Hub"
        AssetScopeOwnership
        AssetActions
    end

    subgraph "Workspace"
        WorkspaceResource["src/lib/workspace-resource/**"]
    end

    AssetScopeOwnership -- "Distinguishes" --> WorkspaceResource
    WorkspaceResource -- "Imports from" --> AssetHub["Asset Hub"]
```
Sources: [docs/architecture/modules/asset-scope-ownership.md:45-50]()

For details, see [Asset Hub & Scope Ownership](#4.2).

## Image & Video Production

The platform provides dedicated services for generating and composing image and video content. These services handle the asynchronous tasks involved in creating visual media, from initial generation requests to complex video merges and compositions.

Image and video generation tasks are managed through specific handlers [src/lib/image-generation](), [src/lib/video-generation](). The system supports various aspects, including ratio policies and the use of edit scripts and video groups defined in the schema for complex compositions [src/lib/video-compose](). All generated visual content is integrated back into the Workspace Resource Tree as versioned resources.

For details, see [Image & Video Production](#4.3).

Sources: [src/lib/image-generation](), [src/lib/video-generation](), [src/lib/video-compose]()

## Audio Production (Music, Voice, Mixing)

Audio production encompasses the generation of music, voiceovers, and the mixing of various audio elements. This part of the pipeline leverages multiple AI providers and ensures deterministic mixing for consistent results.

The audio production pipeline involves specific artifacts and handlers for music [src/lib/music]() and voice [src/lib/voice](). It integrates with external providers like ElevenLabs, Fal, and Google for music and voice synthesis. A `music-direction` skill guides the AI in generating appropriate musical compositions, and the system ensures deterministic mixing of all audio components.

For details, see [Audio Production (Music, Voice, Mixing)](#4.4).

Sources: [src/lib/music](), [src/lib/voice]()

---

