<!-- source: DeepWiki mcp.deepwiki.com · repo klembot/twinejs · extra page Undo/Redo System · fetched 2026-11-12 -->

# Undo/Redo System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/components/image/icon/zoom-out.tsx
- src/store/stories/action-creators/__tests__/delete-orphaned-passages.test.ts
- src/store/stories/action-creators/__tests__/update-passage.test.ts
- src/store/stories/action-creators/update-passage.ts
- src/store/stories/defaults.ts
- src/store/stories/reducer/__tests__/create-passage.test.ts
- src/store/stories/reducer/__tests__/create-passages.test.ts
- src/store/undoable-stories/__tests__/reducer.test.ts
- src/store/undoable-stories/__tests__/reverse-action.test.ts
- src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx
- src/store/undoable-stories/reducer.ts
- src/store/undoable-stories/reverse-action.ts
- src/store/undoable-stories/reverse-thunk.ts
- src/util/story-format/__tests__/editor-extensions.test.ts

</details>



## Purpose and Scope
This page details the implementation of the Undo/Redo System in Twine. It covers the `UndoableStoriesContextProvider`, the undoable stories state reducer, and the mechanics of reversing both discrete stories actions via `reverseAction` (`[src/store/undoable-stories/reverse-action.ts:16-164]()`) and complex thunk operations via `reverseThunk` (`[src/store/undoable-stories/reverse-thunk.ts]()`).

---

## Undoable Stories Context and State Management

The undo/redo system sits on top of the base stories store using a React context provider (`UndoableStoriesContextProvider`) and a dedicated reducer (`[src/store/undoable-stories/reducer.ts:15-52]()`). While the base stories reducer executes changes to stories and passages, the undoable stories reducer tracks history entries, maintaining an array of `StoryChange` items and a `currentChange` pointer.

Each recorded change consists of:
- A human-readable `description`
- A `redo` action or thunk
- An `undo` action or thunk calculated at dispatch time

### Reducer Actions
The undoable stories reducer responds to two primary action types:
1. `'addChange'`: Appends a new `StoryChange` to the history stack, slicing off any invalidated future changes if the user previously undid actions (`[src/store/undoable-stories/reducer.ts:20-41]()`).
2. `'updateCurrent'`: Shifts the `currentChange` index forward or backward during undo/redo operations, bounded by `-1` and `state.changes.length - 1` (`[src/store/undoable-stories/reducer.ts:43-50]()`).

```mermaid
graph TD
    subcode ["Code Entity Space"]
        UI["Component / Caller"] -->|dispatch(action, description)| USC["UndoableStoriesContextProvider"]
        USC -->|addChange action| RED["reducer.ts: reducer()"]
        RED -->|Computes undo| RA["reverseAction.ts: reverseAction()"]
        RED -->|Computes undo for thunk| RT["reverse-thunk.ts: reverseThunk()"]
    end

    sub-nlp ["Natural Language Space"]
        UserEdits -->|Passage Modified| DispatchWithDescription
        DispatchWithDescription -->|Appends History| UndoStack
    end

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `[src/store/undoable-stories/reducer.ts:15-52]()`, `[src/store/undoable-stories/__tests__/undoable-stories-context.test.tsx:39-188]()`

---

## Reverse-Action Mechanics

When a state-mutating action is dispatched with a description, `reverseAction` inspects the action type and constructs its precise counterpart (`[src/store/undoable-stories/reverse-action.ts:16-164]()`).

### Action Inversion Table

| Original Action Type | Inversion Strategy | Code Reference |
| :--- | :--- | :--- |
| `'createPassage'` | Returns a `'deletePassage'` action (or a thunk if relying on name lookup) | `[src/store/undoable-stories/reverse-action.ts:21-55]()` |
| `'createPassages'` | Returns a batch `'deletePassages'` action | `[src/store/undoable-stories/reverse-action.ts:59-86]()` |
| `'deletePassage'` | Returns a `'createPassage'` action containing the deleted passage object | `[src/store/undoable-stories/reverse-action.ts:88-93]()` |
| `'deletePassages'` | Returns a `'createPassages'` action containing all deleted passage objects | `[src/store/undoable-stories/reverse-action.ts:95-102]()` |
| `'updatePassage'` | Returns an `'updatePassage'` action reverting only modified properties back to pre-action values | `[src/store/undoable-stories/reverse-action.ts:104-120]()` |
| `'updatePassages'` | Returns an `'updatePassages'` batch action restoring previous property values per passage | `[src/store/undoable-stories/reverse-action.ts:122-143]()` |
| `'updateStory'` | Returns an `'updateStory'` action reverting modified story attributes | `[src/store/undoable-stories/reverse-action.ts:145-160]()` |

```mermaid
graph TD
    ActionIn["Action Received: StoriesAction"] --> Switch{action.type}
    Switch -->|createPassage| RevCreate["Return deletePassage or Thunk"]
    Switch -->|deletePassage| RevDelete["Return createPassage with passage object"]
    Switch -->|updatePassage| RevUpdate["Extract prior values via passageWithId() -> return updatePassage"]
    Switch -->|updateStory| RevStory["Extract prior values via storyWithId() -> return updateStory"]

    classDef default fill:none,stroke:black,stroke-width:1px;
```

Sources: `[src/store/undoable-stories/reverse-action.ts:16-164]()`, `[src/store/undoable-stories/__tests__/reverse-action.test.ts:1-191]()`

---

## Reverse-Thunk Mechanics

While discrete actions are reversed declaratively by `reverseAction`, complex operations implemented as thunks (such as updates that cascade into orphaned passage deletions or automatic link generation) are processed by `reverseThunk` (`[src/store/undoable-stories/reverse-thunk.ts]()`). `reverseThunk` simulates or inspects the side-effects encapsulated within the thunk execution to compose an equivalent inverse thunk, ensuring compound story edits can be rolled back atomically.

Sources: `[src/store/undoable-stories/reducer.ts:24-27]()`, `[src/store/undoable-stories/reverse-thunk.ts]()`

---

