<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · page 3 Story System · fetched 2026-11-12 -->

# Story System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- public/story-formats/snowman-2.1.4/LICENSE
- public/story-formats/snowman-2.1.4/format.js
- public/story-formats/snowman-2.1.4/icon.svg
- src/store/stories/reducer/index.ts
- src/store/stories/reducer/repair/__tests__/repair-passage.test.ts
- src/store/stories/reducer/repair/__tests__/repair-state.test.ts
- src/store/stories/reducer/repair/__tests__/repair-story.test.ts
- src/store/stories/reducer/repair/index.ts
- src/store/stories/reducer/repair/repair-state.ts
- src/store/stories/stories.types.ts
- src/store/story-formats/__tests__/reducer.test.ts
- src/store/story-formats/defaults.ts

</details>



The Story System is the core component of Twine responsible for managing interactive narratives, data models, persistence, formatting, and export pipelines. It coordinates how stories and passages are structured, edited, and published across both web and desktop environments.

This page provides a high-level overview of the core story architecture. For detailed guides, see the child pages: [Story Management](#3.1), [Passage System](#3.2), [Story Formats](#3.3), [Import and Export](#3.4), and [Play, Test, and Proof Routes](#3.5).

Sources: `src/store/stories/stories.types.ts:1-215`, `src/store/story-formats/defaults.ts:1-53`

## Story Management

Story management encompasses the creation, duplication, renaming, deletion, tagging, and organization of stories within the story library route. Stories are represented as core entities containing metadata, stylesheets, scripts, and an array of child passages. State modifications are processed through centralized reducers and action dispatchers.

For details on how user interactions manipulate stories in the library view, see [Story Management](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        StoryLibrary["Story Library and Management"]
        StoryActions["Story State Dispatchers"]
    end
    
    subgraph "Code Entity Space"
        StoryInterface["Story Interface (src/store/stories/stories.types.ts)"]
        StoriesReducer["reducer() (src/store/stories/reducer/index.ts)"]
        RepairState["repairState() (src/store/stories/reducer/repair/repair-state.ts)"]
    end

    StoryLibrary --> StoryInterface
    StoryActions --> StoriesReducer
    StoriesReducer --> RepairState
```

Sources: `src/store/stories/stories.types.ts:55-118`, `src/store/stories/reducer/index.ts:14-62`, `src/store/stories/reducer/repair/repair-state.ts:5-13`

## Passage System

Passages represent individual nodes or screens within an interactive story. The passage system handles their internal data structure—including coordinates (`left`, `top`), dimensions (`width`, `height`), text content, tags, and selection state. Passages are manipulated in conjunction with story-level grid settings and selection highlights.

For full implementation details on rendering, linking, and selection, see [Passage System](#3.2).

Sources: `src/store/stories/stories.types.ts:8-53`, `src/store/stories/reducer/index.ts:1-62`

## Story Formats

Story formats dictate how published stories compile and execute in the browser. Twine includes several built-in story formats such as Harlowe, Chapbook, Snowman, SugarCube, and Paperthin, configured through default registries and managed via format store reducers.

For details on loading formats, custom format extensions, and versioning, see [Story Formats](#3.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        FormatDefaults["Built-in Story Formats Registry"]
        FormatHandling["Format Store and Loading"]
    end
    
    subgraph "Code Entity Space"
        BuiltinsFunc["builtins() (src/store/story-formats/defaults.ts)"]
        FormatReducer["reducer() (src/store/story-formats/__tests__/reducer.test.ts)"]
    end

    FormatDefaults --> BuiltinsFunc
    FormatHandling --> FormatReducer
```

Sources: `src/store/story-formats/defaults.ts:1-53`, `src/store/story-formats/__tests__/reducer.test.ts:1-113`

## Import and Export

The import and export systems handle conversion between Twine's internal story data structures and external file formats, including Twee plain text syntax, HTML story archives, and published standalone HTML files.

For information on parsing algorithms, import dialogs, and archive generation, see [Import and Export](#3.4).

Sources: `src/store/stories/stories.types.ts:1-215`

## Play, Test, and Proof Routes

Publishing and testing routes allow authors to launch their stories directly from the editor. These routes manage compilation against specific story formats, injecting author scripts and stylesheets before opening the story in a preview or web/Electron runtime environment.

For details on play, test, and proof workflows, see [Play, Test, and Proof Routes](#3.5).

Sources: `src/store/stories/stories.types.ts:1-215`

---

