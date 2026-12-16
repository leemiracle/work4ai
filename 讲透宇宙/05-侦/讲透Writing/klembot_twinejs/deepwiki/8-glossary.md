<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/en/book.toml
- docs/en/src/SUMMARY.md
- docs/en/src/release-notes/1-0.md
- docs/en/src/release-notes/2-11.md
- docs/en/src/release-notes/2-12.md
- docs/en/src/release-notes/2-9.md
- docs/en/src/release-notes/twee.md
- docs/en/src/release-notes/tweebox.md
- public/locales/en-US.json
- public/story-formats/snowman-2.1.4/LICENSE
- public/story-formats/snowman-2.1.4/format.js
- public/story-formats/snowman-2.1.4/icon.svg
- src/dialogs/__tests__/app-prefs.test.tsx
- src/dialogs/app-prefs.tsx
- src/electron/main-process/__tests__/ipc.test.ts
- src/electron/main-process/__tests__/scratch-file.test.ts
- src/electron/main-process/ipc.ts
- src/electron/main-process/preload.ts
- src/electron/main-process/scratch-file.ts
- src/electron/shared/electron-shared.types.ts
- src/routes/index.tsx
- src/store/__tests__/use-story-launch.test.ts
- src/store/prefs/defaults.ts
- src/store/prefs/prefs.types.ts
- src/store/stories/reducer/index.ts
- src/store/stories/reducer/repair/__tests__/repair-passage.test.ts
- src/store/stories/reducer/repair/__tests__/repair-state.test.ts
- src/store/stories/reducer/repair/__tests__/repair-story.test.ts
- src/store/stories/reducer/repair/index.ts
- src/store/stories/reducer/repair/repair-state.ts
- src/store/stories/stories.types.ts
- src/store/story-formats/__tests__/reducer.test.ts
- src/store/story-formats/defaults.ts
- src/store/use-story-launch.ts
- src/test-util/fakes.ts
- src/util/__tests__/locales.test.ts
- src/util/i18n.ts

</details>



This page defines codebase-specific terms, architectural entities, domain concepts, and configuration primitives used across the Twine application. Each definition includes technical context, state representations, and direct code pointers into the `twinejs` repository.

---

## Core Data Entities

### Passage
A **Passage** represents an individual node of narrative content within a story. In the codebase, passages store their spatial coordinates on the story map (`top`, `left`), dimensions (`width`, `height`), text body (`text`), tags (`tags`), unique identifier (`id`), and UI interaction flags (`selected`, `highlighted`) [src/test-util/fakes.ts:16-31](). Passages belong to a specific story via their `story` foreign key property.

### Story
A **Story** is the top-level container entity comprising a collection of passages, global story scripts, stylesheets, zoom levels, and metadata [src/test-util/fakes.ts:151-188](). Stories maintain an `ifid` (Interactive Fiction Identification) string, a reference to the default `startPassage`, and configuration fields for the chosen `storyFormat` and `storyFormatVersion`.

### IFID (Interactive Fiction Identification)
An **IFID** is a universally unique identifier string assigned to every story (e.g., UUID-based format) [src/test-util/fakes.ts:160](). It ensures that compiled story outputs and source files can be uniquely tracked across exports, imports, and version control systems regardless of the story's human-readable title.

```mermaid
graph TD
    subcode["Code Entity Space: src/store/stories/stories.types.ts"]
        Story["Story Interface"] --> PassageList["Passage[] passages"]
        Story --> IFID["string ifid"]
        PassageList --> Passage["Passage Interface"]
        Passage --> PassageID["string id"]
        Passage --> PassageText["string text"]
        Passage --> PassageCoords["number top, left, width, height"]
    end
    
    subnatural["Natural Language Space"]
        NLStory["Story Entity"] -.-> Story
        NLPassage["Passage Node"] -.-> Passage
        NLIFID["Unique IFID"] -.-> IFID
    end
```
*Sources: [src/test-util/fakes.ts:16-188](), [src/store/stories/stories.types.ts:1-123]()ános*

---

## Story Formats, Publishing, and Serialization

### Story Format
A **Story Format** defines the runtime engine and parser used when playing, testing, or publishing a story. Story formats supply compiled JavaScript bundles, CSS, and metadata templates (`StoryFormatProperties`) that dictate how Twee markup or passage text renders in the player [src/test-util/fakes.ts:48-78]().

### Builtins
**Builtins** refer to the default set of bundled story formats shipped with Twine [src/store/story-formats/defaults.ts:1-53](). These include standard versions of **Harlowe**, **Chapbook**, **Snowman**, **SugarCube**, and **Paperthin**.

### Harlowe, Chapbook, Snowman, SugarCube, Paperthin
These are the specific built-in story engine implementations supported by Twine:
- **Harlowe**: The default, feature-rich story format designed for beginners and intermediate authors [src/store/prefs/defaults.ts:26-29]().
- **Chapbook**: A modern story format focusing on variable interpolation and modular design [src/store/story-formats/defaults.ts:3-11]().
- **Snowman**: A minimalist, highly customizable format exposing underscore templates.
- **SugarCube**: A sophisticated, macro-heavy format providing robust state-saving and scripting capabilities [src/store/story-formats/defaults.ts:44-52]().
- **Paperthin**: A lightweight format commonly utilized as a fallback or proofing engine [src/store/story-formats/defaults.ts:28-30]().

### Proofing Format
A **Proofing Format** is a specialized story format designated for review and editorial pass-throughs rather than final player consumption. Proofing formats typically render all passages on a single page with structural debugging info. The default proofing format is Paperthin [src/store/prefs/defaults.ts:22-25]().

### Twee
**Twee** is a plain-text source representation format for Twine stories, allowing authors to write and edit stories using standard text editors and compiler CLI tools.

### Scratch File
A **Scratch File** is a temporary HTML file generated by the Electron main process when testing or proofing a story [src/electron/main-process/scratch-file.ts](). Scratch files are written to a localized temporary directory and subjected to automated aging and cleanup routines (`cleanScratchDirectory`) [src/electron/main-process/__tests__/scratch-file.test.ts:34-]().

### Archive
An **Archive** is an aggregated JSON or HTML file containing multiple serialized stories exported from the library. Archives enable bulk backup, restoration, and migration of user work across browser storage and desktop instances.

```mermaid
graph TD
    subcode["Code Entity Space: src/store/story-formats/defaults.ts"]
        Builtins["builtins() function"] --> Chapbook["Chapbook 1.2.3 / 2.3.1"]
        Builtins --> Harlowe["Harlowe 1.2.4 / 2.1.0 / 3.3.9"]
        Builtins --> Paperthin["Paperthin 1.0.0 (Default Proofing)"]
        Builtins --> Snowman["Snowman 1.5.0 / 2.1.4"]
        Builtins --> SugarCube["SugarCube 1.0.35 / 2.37.3"]
    end

    subprefs["Code Entity Space: src/store/prefs/defaults.ts"]
        Prefs["PrefsState"] --> DefaultFormat["storyFormat: Harlowe 3.3.9"]
        Prefs --> DefaultProofing["proofingFormat: Paperthin 1.0.0"]
    end

    subnatural["Natural Language Space"]
        NLFormats["Built-in Story Engines"] -.-> Builtins
        NLProofing["Proofing View"] -.-> DefaultProofing
    end
```
*Sources: [src/store/story-formats/defaults.ts:1-53](), [src/store/prefs/defaults.ts:3-36]()*

---

## User Interface, Navigation, and Preferences

### Dialog Stack
The **Dialog Stack** is the modal management architectural pattern in Twine that maintains a nested queue of active dialog cards (e.g., Preferences, About, Passage Edit), ensuring orderly focus management, backdrop rendering, and clean dismissal behavior.

### Marquee Selection
**Marquee Selection** refers to the spatial interaction mode on the story editor map where dragging a bounding box multi-selects all intersecting passage cards.

### Prefs (Preferences)
**Prefs** represents the application-wide configuration state shape (`PrefsState`) and reducer actions managed through React context [src/store/prefs/prefs.types.ts:20-123](). It stores user customizations like theme [src/dialogs/app-prefs.tsx:47-56](), font scales [src/dialogs/app-prefs.tsx:92-115](), dialog widths [src/dialogs/app-prefs.tsx:57-69](), and locale codes [src/dialogs/app-prefs.tsx:36-45]().

### Locale Codes
**Locale Codes** are standard language identification tags (e.g., `en-US`, `fr`, `ca`, `cs`) utilized by `i18next` and utility functions like `closestAppLocale()` to resolve localized UI string translations from JSON translation dictionaries [src/store/prefs/defaults.ts:14-18](), [src/dialogs/app-prefs.tsx:9-45](), [src/electron/main-process/ipc.ts:4]().

*Sources: [src/store/prefs/prefs.types.ts:1-130](), [src/dialogs/app-prefs.tsx:1-119]()*

---

## State Management and Maintenance

### Undoable Action
An **Undoable Action** is an operation wrapped in the undo/redo middleware context (`undoable-stories`). It consists of a description string along with paired `undo` and `redo` thunks that reverse or re-apply mutations made to stories and passages [src/test-util/fakes.ts:200-208]().

### Repair
**Repair** logic encompasses automated validation and sanitization routines (`repair-state.ts`, `repair-story.ts`, `repair-passage.ts`) that inspect loaded JSON store structures or story formats, correcting missing properties, corrupted coordinate types, duplicate identifiers, or broken default references before state initialization.

*Sources: [src/test-util/fakes.ts:200-208](), [src/store/stories/reducer/repair/index.ts]()*