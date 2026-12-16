<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · extra page Stories Store: Actions, Reducers, Getters · fetched 2026-11-12 -->

# Stories Store: Actions, Reducers, Getters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/container/card/__tests__/selectable-card.test.tsx
- src/components/container/card/card.tsx
- src/components/container/card/selectable-card.css
- src/components/container/card/selectable-card.tsx
- src/routes/story-edit/toolbar/story/find-replace-button.tsx
- src/setupTests.ts
- src/store/persistence/electron-ipc/story-formats/load.ts
- src/store/persistence/local-storage/prefs/save.ts
- src/store/persistence/local-storage/story-formats/save.ts
- src/store/stories/__tests__/getters.test.ts
- src/store/stories/action-creators/__tests__/create-untitled-passage.test.ts
- src/store/stories/action-creators/__tests__/delete-orphaned-passages.test.ts
- src/store/stories/action-creators/__tests__/duplicate-story.test.ts
- src/store/stories/action-creators/__tests__/highlight-passages.test.ts
- src/store/stories/action-creators/__tests__/import-stories.test.ts
- src/store/stories/action-creators/__tests__/move-passages.test.ts
- src/store/stories/action-creators/__tests__/select-passage.test.ts
- src/store/stories/action-creators/__tests__/tag-color.test.ts
- src/store/stories/action-creators/__tests__/update-passage.test.ts
- src/store/stories/action-creators/__tests__/update-story.test.ts
- src/store/stories/action-creators/create-newly-linked-passages.ts
- src/store/stories/action-creators/create-story.ts
- src/store/stories/action-creators/create-untitled-passage.ts
- src/store/stories/action-creators/duplicate-story.ts
- src/store/stories/action-creators/highlight-passages.ts
- src/store/stories/action-creators/import-stories.ts
- src/store/stories/action-creators/move-passages.ts
- src/store/stories/action-creators/select-passage.ts
- src/store/stories/action-creators/tag-color.ts
- src/store/stories/action-creators/update-passage.ts
- src/store/stories/action-creators/update-story.ts
- src/store/stories/getters.ts
- src/store/stories/reducer/__tests__/create-passage.test.ts
- src/store/stories/reducer/__tests__/create-passages.test.ts
- src/store/stories/reducer/__tests__/create-story.test.ts
- src/store/stories/reducer/__tests__/update-story.test.ts
- src/store/stories/reducer/create-passage.ts
- src/store/stories/reducer/create-story.ts
- src/store/stories/reducer/repair/repair-passage.ts
- src/store/stories/reducer/repair/repair-story.ts
- src/store/stories/reducer/update-passage.ts
- src/store/stories/reducer/update-story.ts
- src/store/story-formats/reducer.ts
- src/store/story-formats/story-formats-context.tsx
- src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx
- src/util/__tests__/unused-name.test.ts
- src/util/story-format/__tests__/editor-extensions.test.ts
- src/util/unused-name.ts

</details>



## Purpose and Scope
This page details the implementation of the stories state management module located under `src/store/stories/`. It covers action creators responsible for state mutations (such as story creation, duplication, and passage updates with automated link relinking), the underlying reducer mechanics, data integrity repair logic (`repairPassage`), and query getters used across the Twine interface for searching, statistics, and relationship mapping.

---

## Action Creators

Action creators in the stories store encapsulate state modification logic, often implemented as thunks via `react-hook-thunk-reducer` to handle side effects like orphaned passage deletion, newly linked passage creation, and automated link relinking during passage renames.

### Story Creation and Duplication
* `createStory`: Initializes a new story record with unique identifiers (`id`, `ifid`), assigns default story formats based on user preferences, and validates unique naming constraints. Defined in `[src/store/stories/action-creators/create-story.ts:9-39]()`.
* `duplicateStory`: Clones an existing story along with all associated passages, assigning new UUIDs to the cloned story and each passage, recalculating start passage references, and generating an unused unique name via `unusedName()`. Defined in `[src/store/stories/action-creators/duplicate-story.ts:8-40]()`.

### Passage Updates and Link Relinking
The `updatePassage` action creator performs validation checks (ensuring passage ownership and unique naming) and dispatches an update action. When passage text changes, it triggers side effects such as deleting orphaned passages and instantiating newly linked passages. When a passage is renamed, it automatically updates incoming simple, compound, and reverse links across all passages in the story using regular expression substitutions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["RenamePassageAction"] --> B["RelinkIncomingLinks"]
    end
    subgraph "Code Entity Space"
        C["updatePassage(story, passage, props, options) [src/store/stories/action-creators/update-passage.ts:15-115]()"] --> D["dispatch({type: 'updatePassage'}) [src/store/stories/action-creators/update-passage.ts:40-45]()"]
        D --> E["deleteOrphanedPassages(story, passage, props.text, oldText) [src/store/stories/action-creators/update-passage.ts:50]()"]
        D --> F["createNewlyLinkedPassages(updatedStory, passage, props.text, oldText) [src/store/stories/action-creators/update-passage.ts:57-59]()"]
        D --> G["updatePassage(story, relinkedPassage, {text: newText}, options) [src/store/stories/action-creators/update-passage.ts:105-110]()"]
    end
```
Sources: `[src/store/stories/action-creators/update-passage.ts:15-115]()`, `[src/store/stories/action-creators/create-story.ts:9-39]()`, `[src/store/stories/action-creators/duplicate-story.ts:8-40]()`

---

## Reducers and Repair Logic

The stories reducer processes actions to update the global `StoriesState` array. To safeguard against corrupted or malformed data loaded from persistence layers, the store incorporates repair logic modules.

### Passage Repair Logic
The `repairPassage` function validates passage structures against `passageDefaults`, repairing missing or malformed fields:
* Ensures a valid UUID `id` exists, generating one if missing or empty (`[src/store/stories/reducer/repair/repair-passage.ts:28-33]()`).
* Enforces correct property types based on `passageDefaults()` (`[src/store/stories/reducer/repair/repair-passage.ts:37-48]()`).
* Restricts coordinate properties (`left`, `top`) to non-negative values (`[src/store/stories/reducer/repair/repair-passage.ts:52-62]()`).
* Enforces minimum dimension constraints (`height`, `width` $\ge 5$) (`[src/store/stories/reducer/repair/repair-passage.ts:66-76]()`).
* Validates parent story linkage (`story === parentStory.id`) and resolves ID conflicts within the parent story (`[src/store/stories/reducer/repair/repair-passage.ts:80-105]()`).

Sources: `[src/store/stories/reducer/repair/repair-passage.ts:22-112]()`, `[src/store/stories/reducer/create-story.ts:5-44]()`

---

## Getters and Selectors

The getters module (`src/store/stories/getters.ts`) provides pure query functions to retrieve and analyze stories and passages without mutating state.

### Key Query Functions
* `storyWithId(stories, storyId)`: Retrieves a specific story by ID or throws an error (`[src/store/stories/getters.ts:199-207]()`).
* `passageWithId(stories, storyId, passageId)`: Retrieves a specific passage within a story by ID (`[src/store/stories/getters.ts:7-22]()`).
* `passageConnections(passages, connectionParser)`: Parses passage text to build a connection graph categorized into `fixed` and `draggable` sets, tracking standard connections, self-links, and broken links (`[src/store/stories/getters.ts:46-93]()`).
* `passagesMatchingSearch(passages, search, flags)`: Performs precise or regular-expression matching against passage text and names (`[src/store/stories/getters.ts:122-151]()`).
* `passagesMatchingFuzzySearch(passages, search, count)`: Utilizes `fuse.js` to execute fuzzy searches across passage names and content (`[src/store/stories/getters.ts:98-116]()`).
* `storyStats(story)`: Computes aggregate statistics for a story, including total characters, words, passage count, links, and broken links (`[src/store/stories/getters.ts:162-188]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["FindPassageById"] --> B["AnalyzePassageConnections"]
        B --> C["ExecuteFuzzyOrRegexSearch"]
    end
    subgraph "Code Entity Space"
        D["storyWithId(stories, storyId) [src/store/stories/getters.ts:199-207]()"] --> E["passageWithId(stories, storyId, passageId) [src/store/stories/getters.ts:7-22]()"]
        E --> F["passageConnections(passages, connectionParser) [src/store/stories/getters.ts:46-93]()"]
        F --> G["passagesMatchingSearch(passages, search, flags) [src/store/stories/getters.ts:122-151]()"]
        F --> H["passagesMatchingFuzzySearch(passages, search, count) [src/store/stories/getters.ts:98-116]()"]
    end
```
Sources: `[src/store/stories/getters.ts:1-217]()`

---

