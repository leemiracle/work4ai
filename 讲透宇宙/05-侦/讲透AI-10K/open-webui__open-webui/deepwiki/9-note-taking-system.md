<!-- source: DeepWiki mcp.deepwiki.com · repo open-webui/open-webui · page 9 Note-taking System · fetched 2026-11-19 -->

# Note-taking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/open_webui/models/notes.py](backend/open_webui/models/notes.py)
- [backend/open_webui/routers/notes.py](backend/open_webui/routers/notes.py)
- [src/lib/apis/notes/index.ts](src/lib/apis/notes/index.ts)
- [src/lib/components/notes/AIMenu.svelte](src/lib/components/notes/AIMenu.svelte)
- [src/lib/components/notes/NoteEditor.svelte](src/lib/components/notes/NoteEditor.svelte)
- [src/lib/components/notes/Notes.svelte](src/lib/components/notes/Notes.svelte)
- [src/lib/components/notes/Notes/NoteMenu.svelte](src/lib/components/notes/Notes/NoteMenu.svelte)
- [src/lib/components/notes/RecordMenu.svelte](src/lib/components/notes/RecordMenu.svelte)

</details>



## Purpose and Scope

Open WebUI notes provide a rich text and collaborative environment to create, find, organize, share, and export written content. The note-taking subsystem connects frontend Svelte components (`Notes.svelte`, `NoteEditor.svelte`) to authenticated FastAPI backend routes (`backend/open_webui/routers/notes.py`) and SQLAlchemy-backed note models (`backend/open_webui/models/notes.py`). This page summarizes the overall architecture; implementation details are covered in the child pages below. [src/lib/components/notes/Notes.svelte:1-42](), [src/lib/components/notes/NoteEditor.svelte:1-70](), [backend/open_webui/routers/notes.py:49-64](), [backend/open_webui/models/notes.py:11-20]()

Sources: [src/lib/components/notes/Notes.svelte:1-42](), [src/lib/components/notes/NoteEditor.svelte:1-70](), [backend/open_webui/routers/notes.py:49-64](), [backend/open_webui/models/notes.py:11-20]()

---

## Architecture Overview

The notes feature spans a Svelte interface, API clients, FastAPI endpoints, and database models. The UI supports search, listing, hierarchical tabs/pages, pinned notes, Markdown/text import/export, and real-time collaboration. The backend validates feature flags and permissions (`check_notes_access`) before processing any note router actions. [src/lib/components/notes/Notes.svelte:70-115](), [src/lib/apis/notes/index.ts:33-42](), [backend/open_webui/routers/notes.py:49-64]()

### Diagram: Notes System Architecture and Code Entities

```mermaid
flowchart LR
    User["User Interaction"] --> NotesSvelte["Notes.svelte"]
    User --> NoteEditor["NoteEditor.svelte"]
    NotesSvelte --> NotesAPI["src/lib/apis/notes/index.ts"]
    NoteEditor --> NotesAPI
    NotesAPI --> NotesRouter["backend/open_webui/routers/notes.py"]
    NotesRouter --> NotesModel["backend/open_webui/models/notes.py"]
    NotesModel --> NoteTable["Note table / DB"]
```

Sources: [src/lib/components/notes/Notes.svelte:21-42](), [src/lib/components/notes/NoteEditor.svelte:1-69](), [src/lib/apis/notes/index.ts:33-42](), [backend/open_webui/routers/notes.py:49-64](), [backend/open_webui/models/notes.py:17-18]()

---

## Note Data Model

The SQLAlchemy `Note` table stores identities, owners, titles, JSON payloads (`data`), metadata (`meta`), and timestamps. The Pydantic schemas (`NoteModel`, `NoteForm`, `NoteUpdateForm`, `NotePageOperation`) structure page hierarchies, multi-version content snapshots, and access control rules [backend/open_webui/models/notes.py:16-35], [backend/open_webui/models/notes.py:156-167].

| Entity | Role |
|---|---|
| `Note` | SQLAlchemy persistence model for note identity, ownership, title, data, and metadata [backend/open_webui/models/notes.py:17-18]. |
| `NoteModel` | Pydantic model representing note state and access grants [backend/open_webui/models/notes.py:16-35]. |
| `NotePageOperation` | Operation schema for creating, renaming, duplicating, reordering, and deleting pages [backend/open_webui/models/notes.py:25-34]. |
| `NoteForm` / `NoteUpdateForm` | API payload models for creating and updating notes [backend/open_webui/routers/notes.py:18-26]. |

Sources: [backend/open_webui/models/notes.py:16-35](), [backend/open_webui/models/notes.py:156-167](), [backend/open_webui/routers/notes.py:18-26]()

---

## Note Management and Access

`Notes.svelte` manages pagination, search debouncing, filtering, sorting, and batch/individual file imports [src/lib/components/notes/Notes.svelte:70-188]. It communicates with `searchNotes` and `getNoteList` endpoints in the backend [src/lib/apis/notes/index.ts:127-225]. 

The backend router (`backend/open_webui/routers/notes.py`) enforces access control via `check_notes_access`, which verifies that the `notes.enable` config is true and that the user possesses the `features.notes` permission or admin status [backend/open_webui/routers/notes.py:49-64].

Sources: [src/lib/components/notes/Notes.svelte:70-188](), [src/lib/apis/notes/index.ts:127-225](), [backend/open_webui/routers/notes.py:49-64]()

---

## Rich Text Editing and Content Formats

Notes use a rich text editing interface based on TipTap within `NoteEditor.svelte` and `RichTextInput.svelte` [src/lib/components/notes/NoteEditor.svelte:72-72]. The system supports auto-formatting, markdown/HTML/JSON conversions, and file attachments [src/lib/components/notes/Notes/NoteMenu.svelte:64-81].

For detailed configuration, extension setups, and format conversions, see [TipTap Editor Architecture](#9.1) and [Content Format Conversion](#9.2). [src/lib/components/notes/Notes/NoteMenu.svelte:64-81]()

Sources: [src/lib/components/notes/NoteEditor.svelte:70-75](), [src/lib/components/notes/Notes/NoteMenu.svelte:64-81]()

---

## Collaboration

Real-time collaboration is driven by Socket.IO events and Yjs document synchronization [src/lib/components/notes/NoteEditor.svelte:42-160]. The backend router manages active room membership, tracking participant cursors and handling access revocations via `leave_note_rooms_for_revoked_users` [backend/open_webui/routers/notes.py:78-96].

For protocol details, see [Collaborative Editing](#9.3). [backend/open_webui/routers/notes.py:78-96]()

### Diagram: Collaborative Note Rooms and Code Entities

```mermaid
flowchart LR
    SocketEvent["socket: 'note:join'"] --> NotesRouter["backend/open_webui/routers/notes.py"]
    NotesRouter --> RevocationCheck["leave_note_rooms_for_revoked_users"]
    RevocationCheck --> SioRooms["doc_note:{id}:page:{page_id}"]
    SioRooms --> SocketServer["open_webui.socket.main.sio"]
```

Sources: [src/lib/components/notes/NoteEditor.svelte:156-160](), [backend/open_webui/routers/notes.py:33-33](), [backend/open_webui/routers/notes.py:78-96]()

---

## AI Integration in Notes

Notes integrate with AI models for content enhancement (`AIMenu.svelte`), title generation, and contextual note chatting (`createNoteChatById`, `getNoteChatById`) [src/lib/components/notes/AIMenu.svelte:31-58], [src/lib/apis/notes/index.ts:259-283]. Users can query or rewrite note content directly from the editor sidebar.

For deep dives into AI workflows, see [AI Integration in Notes](#9.4). [src/lib/components/notes/AIMenu.svelte:31-58]()

Sources: [src/lib/components/notes/AIMenu.svelte:31-58](), [src/lib/apis/notes/index.ts:259-283]()

---

## Version Control and File Attachments

Notes support automatic version snapshots, page version tracking, and rollback mechanics. Additionally, users can attach files (images, documents) which are processed through `uploadFile` and synchronized across collaborative sessions.

For implementation specifics, refer to [Version Control and History](#9.5) and [File Attachments in Notes](#9.6). [src/lib/apis/notes/index.ts:11-32](), [backend/open_webui/models/notes.py:114-150]()

Sources: [src/lib/apis/notes/index.ts:11-32](), [backend/open_webui/models/notes.py:114-150]()

---

## Child Pages

- [TipTap Editor Architecture](#9.1) — TipTap config, extensions, autocompletion in `RichTextInput.svelte`.
- [Content Format Conversion](#9.2) — Markdown/HTML/Tiptap JSON conversion.
- [Collaborative Editing](#9.3) — Yjs collaboration over Socket.IO.
- [AI Integration in Notes](#9.4) — AI enhancement, title generation, note chat.
- [Version Control and History](#9.5) — Note version tracking and rollback.
- [File Attachments in Notes](#9.6) — Attaching files, extraction, sync across collaborators.

Sources: [src/lib/components/notes/NoteEditor.svelte:1-75](), [backend/open_webui/routers/notes.py:49-96]()

---

# End of Section 9: Note-taking System

---

