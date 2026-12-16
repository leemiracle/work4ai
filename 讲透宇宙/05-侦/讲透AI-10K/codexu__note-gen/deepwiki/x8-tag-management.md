<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · extra page Tag Management · fetched 2026-11-19 -->

# Tag Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/src/app_setup.rs](src-tauri/src/app_setup.rs)
- [src/app/core/main/mark/index.tsx](src/app/core/main/mark/index.tsx)
- [src/app/core/main/mark/mark-filters.ts](src/app/core/main/mark/mark-filters.ts)
- [src/app/core/main/mark/mark-list.tsx](src/app/core/main/mark/mark-list.tsx)
- [src/app/core/main/mark/tag-manage.tsx](src/app/core/main/mark/tag-manage.tsx)
- [src/components/title-bar-toolbars/sync-toggle.tsx](src/components/title-bar-toolbars/sync-toggle.tsx)
- [src/db/marks.ts](src/db/marks.ts)
- [src/db/notes.ts](src/db/notes.ts)
- [src/db/tags.ts](src/db/tags.ts)
- [src/lib/markdown.ts](src/lib/markdown.ts)
- [src/stores/mark.ts](src/stores/mark.ts)
- [src/stores/tag.ts](src/stores/tag.ts)

</details>



## Purpose and Scope

The tag management system organizes marks (records) in the Recording Module. Tags provide a primary categorization system where each mark belongs to exactly one tag. The interface uses an accordion-style display with drag-and-drop reordering, allowing users to switch between different contexts (e.g., "Ideas", "Tasks", "Project A") while maintaining a centralized recording workflow.

For information about marks themselves and their types, see [Mark System](#3.1.2). For the broader Recording Module architecture, see [Recording Module](#3.1).

---

## System Architecture

The tag management system is built on a React frontend using Zustand for state management and a SQLite database for persistence. The UI uses Radix-based components (Shadcn UI) for the accordion and `dnd-kit` for reordering logic.

### Component and Data Flow

```mermaid
graph TB
    subgraph "Frontend Layer (React)"
        TagManage["TagManage Component<br/>tag-manage.tsx"]
        DndContext["DndContext<br/>@dnd-kit/core"]
        SortableContext["SortableContext"]
        Accordion["Accordion<br/>Shadcn UI"]
    end
    
    subgraph "State Management (Zustand)"
        useTagStore["useTagStore<br/>stores/tag.ts"]
        useMarkStore["useMarkStore<br/>stores/mark.ts"]
    end
    
    subgraph "Persistence Layer"
        TagDB["Tag DB Operations<br/>db/tags.ts"]
        SQLite["SQLite Database<br/>tags table"]
        StoreJSON["store.json<br/>currentTagId"]
    end
    
    TagManage --> DndContext
    DndContext --> SortableContext
    SortableContext --> Accordion
    
    TagManage <--> useTagStore
    TagManage <--> useMarkStore
    
    useTagStore <--> TagDB
    TagDB <--> SQLite
    useTagStore <--> StoreJSON
```

**Sources:** [src/app/core/main/mark/tag-manage.tsx:1-58](), [src/stores/tag.ts:36-60]()

---

## Data Model

### Tag Entity

Tags are defined by the `Tag` interface. They include metadata for sorting, locking (to prevent deletion of system tags), and pinning.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `number` | Primary key |
| `name` | `string` | Display name |
| `isLocked` | `boolean` | If true, tag cannot be deleted (e.g., default 'Idea' tag) |
| `isPin` | `boolean` | Priority pinning in UI |
| `sortOrder` | `number` | User-defined sequence for drag-and-drop |
| `total` | `number` | Computed count of marks associated with this tag |

**Sources:** [src/db/tags.ts:4-11](), [src/db/tags.ts:53-65]()

### Database Schema

The `tags` table is initialized with a default "Idea" tag if empty. It also includes a `sortOrder` column to persist the user's preferred layout.

```sql
CREATE TABLE IF NOT EXISTS tags (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL,
  isLocked BOOLEAN DEFAULT false,
  isPin BOOLEAN DEFAULT false,
  sortOrder INTEGER DEFAULT 0
);
```

**Sources:** [src/db/tags.ts:14-51]()

---

## State Management

The `useTagStore` manages the active tag and synchronization state. It persists the `currentTagId` to `store.json` using the Tauri Store plugin to ensure the user returns to the same tag upon app restart.

### Key Store Actions

| Action | Implementation | Description |
|--------|----------------|-------------|
| `setCurrentTagId` | `store.set('currentTagId', id)` | Updates active tag and persists to local JSON |
| `fetchTags` | `getTags()` | Retrieves all tags from SQLite and updates local state |
| `deleteTag` | `delTag(id)` | Removes tag and resets `currentTagId` to the first available tag |
| `uploadTags` | `JSON.stringify(tags)` | Serializes tags for cloud synchronization |

**Sources:** [src/stores/tag.ts:36-72](), [src/stores/tag.ts:83-104]()

---

## UI Interactions

### Accordion-Based Display

The sidebar uses a single-expand accordion. When a tag is expanded, it triggers a mark fetch for that specific `tagId`.

1.  **Selection**: Clicking a tag calls `handleSelectTag(tag)`, which updates `currentTagId` and fetches associated marks [src/app/core/main/mark/tag-manage.tsx:205-210]().
2.  **Expansion**: The `expandedTagId` state controls which tag is open. New tags are automatically expanded upon creation [src/app/core/main/mark/tag-manage.tsx:190-203]().
3.  **Content**: Each accordion item renders `MarkLoading` (for active processing), `ImageGallery` (for content-less images), and the standard `MarkList` [src/app/core/main/mark/tag-manage.tsx:356-395]().

### Drag-and-Drop Reordering

Reordering is implemented using `dnd-kit`. To prevent conflicts with the mark system (where marks are draggable into the editor), a custom `PointerSensor` is used with an activation constraint.

```mermaid
sequenceDiagram
    participant User
    participant Sensor["PointerSensor"]
    participant Dnd["DndContext"]
    participant DB["updateTagsOrder"]

    User->>Sensor: Press and Hold (250ms)
    Sensor->>Dnd: Activate Drag
    User->>Dnd: Move Tag to New Position
    Dnd->>User: Visual Feedback (opacity: 0.5)
    User->>Dnd: Release
    Dnd->>DB: Persist new sortOrder for all tags
    DB-->>Dnd: Success
```

**Sources:** [src/app/core/main/mark/tag-manage.tsx:142-164](), [src/app/core/main/mark/tag-manage.tsx:222-241]()

### CRUD Operations

-   **Creation**: `handleAddTag` inserts a new record and initializes a chat session for that tag [src/app/core/main/mark/tag-manage.tsx:190-203]().
-   **Renaming**: Inline editing is supported via `startEditing`. The input uses `e.stopPropagation()` to prevent the accordion from collapsing during typing [src/app/core/main/mark/tag-manage.tsx:218-225](), [src/app/core/main/mark/tag-manage.tsx:325]().
-   **Deletion**: `handleDeleteTag` removes the tag. If the deleted tag was the current one, the store selects the first remaining tag [src/stores/tag.ts:68-72]().

---

## Mark Filtering and Organization

Tags act as the primary filter for marks. The `filterMarks` utility uses the `tagId` from the current filter state to slice the `marks` array in the store.

```typescript
// Filtering logic in mark-filters.ts
export function filterMarks(marks: Mark[], filters?: Partial<RecordFiltersLike>) {
  const normalizedFilters = normalizeRecordFilters(filters)
  const tagId = normalizedFilters.tagId

  return marks.filter((mark) => {
    if (tagId !== 'all' && mark.tagId !== tagId) {
      return false
    }
    // ... other filters (search, time, type)
    return true
  })
}
```

**Sources:** [src/app/core/main/mark/mark-filters.ts:109-135](), [src/stores/mark.ts:67-72]()

---

## Synchronization

Tags are synchronized as a `tags.json` file in the `.data` directory of the remote repository. The `uploadTags` and `downloadTags` functions in `useTagStore` handle the transformation between SQLite records and JSON files for providers like GitHub, Gitee, S3, and WebDAV.

**Sources:** [src/stores/tag.ts:83-104](), [src/stores/tag.ts:193-204]()

---

