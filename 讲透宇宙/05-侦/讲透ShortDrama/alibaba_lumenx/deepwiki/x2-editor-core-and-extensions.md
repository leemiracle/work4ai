<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · extra page Editor Core and Extensions · fetched 2026-11-12 -->

# Editor Core and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx
- frontend/src/components/modules/ScriptEditor/components/MentionList.tsx
- frontend/src/components/modules/ScriptEditor/components/ShortcutHelpPanel.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/serializers.ts
- frontend/src/components/modules/ScriptEditor/extensions/Action.ts
- frontend/src/components/modules/ScriptEditor/extensions/CharacterCue.ts
- frontend/src/components/modules/ScriptEditor/extensions/CharacterMention.ts
- frontend/src/components/modules/ScriptEditor/extensions/Dialogue.ts
- frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts
- frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts
- frontend/src/components/modules/ScriptEditor/extensions/Note.ts
- frontend/src/components/modules/ScriptEditor/extensions/Parenthetical.ts
- frontend/src/components/modules/ScriptEditor/extensions/SceneHeading.ts
- frontend/src/components/modules/ScriptEditor/extensions/Section.ts
- frontend/src/components/modules/ScriptEditor/extensions/Transition.ts
- frontend/src/components/modules/ScriptEditor/extensions/index.ts
- frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts
- frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts
- frontend/src/components/modules/ScriptEditor/hooks/useFormatEngine.ts
- frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts
- frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts
- frontend/src/components/modules/ScriptEditor/index.tsx

</details>



This page documents the core architecture and implementation details of the LumenX script editor module located under `frontend/src/components/modules/ScriptEditor`. It covers the setup of the editor via the `useEditorSetup` hook, the comprehensive set of custom script extensions, the formatting engine, scene folding functionality for large scripts, keyboard shortcut integration, and continuity checking features. The focus is on the proximate code entities and their data flow, with diagrams bridging domain concepts to code structures.

---

## 4.4.1 Editor Core and Extensions

---

### Purpose and Scope

The screenplay editor in LumenX Studio is a sophisticated text editing environment based on Tiptap (a headless rich text editor built on ProseMirror). It supports classic screenplay structure nodes such as Scene Headings, Actions, Dialogue blocks (including Dual Dialogue), and many domain-specific extensions (e.g. Shots, Character Mentions, Notes).

This section covers:

- `useEditorSetup`: The main hook initializing a configured editor instance.
- Script editor extensions comprising screenplay node types and helper nodes.
- The format engine for serialization and document structure.
- Scene folding for handling very large scripts efficiently.
- Keyboard shortcuts enriching the scriptwriting experience.
- Continuity checking providing real-time warnings about story coherence.

---

## 1. useEditorSetup: Editor Lifecycle Management Hook

The `useEditorSetup` hook is the primary React hook that creates and manages the Tiptap Editor instance used in the script editor UI. Its responsibilities include:

- Instantiating Tiptap with configured extensions and options.
- Registering the full set of screenplay-specific extensions (`SceneHeading`, `Action`, `CharacterCue`, `Dialogue`, `DualDialogue`, etc.) via the bundled `scriptExtensions`.
- Integrating Tiptap's `StarterKit` selectively, disabling some default nodes (e.g., paragraphs, headings, lists) that conflict with the screenplay schema.
- Adding Tiptap utilities like `Placeholder` and `CharacterCount` for UX enhancements.
- Binding event handlers for document `onUpdate` (to mark the editor as dirty and update character counts) and `onSelectionUpdate` (reserved for UI context updates).
- Cleanup of editor instance on component unmount.

```ts
export function useEditorSetup(options: UseEditorSetupOptions = {}) {
  const { content = '', editable = true } = options;
  const t = useTranslations('scriptEditor');

  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: false,
        paragraph: false,
        bulletList: false,
        orderedList: false,
        listItem: false,
        listKeymap: false,
        blockquote: false,
        codeBlock: false,
        horizontalRule: false,
        undoRedo: { depth: 200 },
      }),
      ...scriptExtensions,
      Placeholder.configure({
        placeholder: ({ node }) => {
          if (node.type.name === 'sceneHeading') {
            return t('placeholders.sceneHeading');
          }
          return t('placeholders.startTyping');
        },
      }),
      CharacterCount,
    ],
    content: content || '',
    editable,
    onUpdate: ({ editor }) => {
      const store = useEditorStore.getState();
      store.setDirty(true);
      const text = editor.state.doc.textContent;
      store.updateDerivation({ wordCount: text.length });
    },
    onSelectionUpdate: ({ editor: _editor }) => {
      // Reserved for future right panel switching logic
    },
  });

  const isReady = !!editor && !editor.isDestroyed;

  return { editor, isReady };
}
```

Key details:
- Disabling default Tiptap nodes like `heading` and `paragraph` is intentional, to avoid conflicts with custom screenplay node definitions.
- The `scriptExtensions` bundle includes all screenplay-specific node extensions, registered in a specific order vital for schema correctness (e.g., `Action` must be registered first).
- The `onUpdate` handler updates dirty state and word count live.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts:1-96]()

---

## 2. Script Extensions Bundle

The screenplay editor defines a rich set of custom node extensions that correspond to classic screenplay elements and additional constructs. These are grouped in the `scriptExtensions` array and include:

- `SceneHeading` — scene title blocks
- `Action` — action/description blocks
- `CharacterCue` — character speaking lines
- `Dialogue` — dialogue text blocks
- `DualDialogue` (and nested `DialogueColumn`) — side-by-side double dialogues
- `Parenthetical` — actor directions within dialogue
- `Transition` — film editing transitions
- `Section` — screenplay outline/section headings
- `Note` — in-line production notes
- `CharacterMention` — `@` mentions of characters with autocomplete
- `ShotBlock` — shot description blocks
- `Keymap` — keyboard control extensions for node cycling and navigation

The extensions are exported and composed as follows:

```ts
export const scriptExtensions = [
  Action,         // registered first to be the first from 'block' group
  SceneHeading,
  CharacterCue,
  Dialogue,
  Transition,
  Parenthetical,
  DualDialogue,
  DialogueColumn,
  Note,
  Section,
  Keymap,
  ShotBlock,
  CharacterMention,
];
```

This ordering is critical, especially `Action` first to satisfy ProseMirror's content matching logic on empty docs and prevent infinite recursion errors.

Each extension defines:

- Node schema with content model, defining marks and groups.
- Parsing/rendering rules for HTML.
- Commands to insert/set nodes (e.g., `DualDialogue` defines a command to set its node).
- Custom keyboard handlers where applicable (`Keymap` extension).

For example, `DualDialogue` is a container node with exactly two `DialogueColumn` child nodes, representing two-character side-by-side simultaneous dialogue.

Sources: [frontend/src/components/modules/ScriptEditor/extensions/index.ts:1-54](), [frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts:1-84]()

---

## 3. Keyboard Shortcut Integration

Keyboard shortcuts enhance user productivity and include:

- Tab / Shift+Tab — cycles node types (`Action`, `CharacterCue`, `Dialogue`, `Parenthetical`)
- Enter — creates the next logical node type (e.g., `characterCue` → `dialogue`)
- Cmd + Enter — inserts a new `SceneHeading`
- Cmd + D — inserts a `DualDialogue` block
- Cmd + B / Cmd + I — toggle bold/italic formatting
- Cmd + Shift + E — toggles scene folding (fold/unfold)
- Cmd + Shift + F — focuses sidebar search panel
- Cmd + / — show/hide shortcut help panel
- Escape — exit focus mode or close help panel

The `useKeyboardShortcuts` hook sets up these global handlers attached to the document. It uses the editor instance's chainable commands for node toggling and insertion and dispatches custom events for UI components (e.g., scene folding and search focus).

Example snippet handling the dual dialogue insertion:

```ts
if (mod && !e.shiftKey && e.key === 'd') {
  e.preventDefault();
  try {
    editor
      .chain()
      .focus()
      .insertContent([
        { type: 'characterCue', content: [{ type: 'text', text: t('components.characterAPlaceholder') }] },
        { type: 'dialogue', content: [{ type: 'text', text: '' }] },
        { type: 'characterCue', content: [{ type: 'text', text: t('components.characterBPlaceholder') }] },
        { type: 'dialogue', content: [{ type: 'text', text: '' }] },
      ])
      .run();
  } catch {
    // fallback with paragraphs if node types not recognized
  }
  return;
}
```

The `Keymap` extension complements these shortcuts by intercepting `Tab`, `Shift+Tab`, `Enter`, and `Mod+Enter` within the editor view and managing node cycling behavior consistently.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts:1-140](), [frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts:1-108]()

---

## 4. Scene Folding for Large Scripts

Handling very large scripts with many scenes (≥30) can degrade performance and usability. The editor provides a scene folding feature implemented in the `useSceneFolding` hook.

### Strategy:

- Only scenes near the current editing cursor (current scene ± 1) remain expanded.
- Other scenes’ content is folded via DOM attribute (`data-scene-collapsed`), controlled by CSS.
- Folding never manipulates ProseMirror's document structure or positions, preserving cursor navigation, search features, and undo history.
- The user can toggle between "all expanded" and "smart folding" modes.

### Implementation Details:

- Collects all `sceneHeading` nodes and caches their IDs and document positions.
- On cursor movement (debounced), calculates which scene is current.
- Computes a folding set: all scenes except current and neighbors folded.
- Applies fold/unfold states asynchronously using `requestAnimationFrame` to modify DOM attributes on scene heading elements.
- Provides APIs to fold/unfold individual scenes or toggle all.

The fold state is stored as a React stateful `Set<string>` of folded scene IDs.

### DOM Manipulation:

To fold scenes, the `data-scene-collapsed="true"` attribute is set on scene heading DOM elements. Styling in CSS hides or collapses the associated content visually.

```mermaid
flowchart LR
  subgraph Editor
    A["Tiptap Editor State"] --> B["Collect sceneHeading nodes (id, pos)"]
    C["User Cursor Position"] --> D["Calculate currentSceneIndex"]
    E["FoldedScenes Set"] --> F["Modify DOM attribute (data-scene-collapsed)"]
  end

  A -->|descendants| B
  B --> D
  D -->|current ±1 expanded| E
  E --> F
```

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts:1-216]()

---

## 5. Format Engine (Serialization and Parsing)

Though not shown in full in this excerpt, the editor includes format engine utilities which:

- Serialize the internal Tiptap document AST to screenplay formats.
- Parse screenplay text or HTML back into the custom node schema.
- Ensure roundtrip fidelity with domain-specific nodes like dual dialogue, shots, character mentions.

This engine coordinates with the extensions to maintain correct parsing/serialization rules matching the screenplay standard.

Sources: See references in `dialogs/serializers.ts` and extension parse/renderHTML methods in extension files.

---

## 6. Continuity Checking

The editor incorporates a story continuity checker implemented in the `useContinuityCheck` hook. This provides real-time feedback on character and location consistency without LLM cost.

### Functionality:

- Extracts per-scene character presence from the ProseMirror document.
- Gathers location appearances from derived scene metadata.
- Detects discontinuities such as character disappearance or suspicious large gaps in their appearance sequences.
- Emits warnings labeled by severity and type (`character_disappeared`, `location_reuse`, etc.).
- Debounces analysis on editor updates for performance.

### Data Flow:

```mermaid
flowchart TD
  subgraph Editor Data
    E["Editor Instance"] --> F["Extract characterSceneMap (Map<string, number[]> )"]
    G["Derived Scenes (scene metadata)"] --> H["Extract locationStats"]
  end

  subgraph ContinuityChecker
    F --> I["Detect disappearance warnings"]
    H --> I
    I --> J["ContinuityReport {characterStats, locationStats, warnings}"]
  end

  E -->|onUpdate| ContinuityChecker
  J -->|display| ContinuityIndicator UI
```

The continuity report supports UI components like `ContinuityIndicator` that show badges, lists of warnings, and allow jumping to affected scenes.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts:1-226](), [frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx:1-116]()

---

## 7. System Overview Diagram: From Domain to Code Entities

```mermaid
graph LR
  subgraph Domain Concepts
    SH["Scene Heading"]
    AC["Action Text"]
    CC["Character Cue"]
    DL["Dialogue"]
    DDL["Dual Dialogue"]
    PC["Parenthetical"]
    TR["Transition"]
    SC["Section"]
    NT["Note"]
    CM["Character Mention"]
    SB["Shot Block"]
  end

  subgraph Editor Extensions (Code Entities)
    SHx["SceneHeading Extension"]
    ACx["Action Extension"]
    CCx["CharacterCue Extension"]
    DLx["Dialogue Extension"]
    DDLx["DualDialogue & DialogueColumn"]
    PCx["Parenthetical Extension"]
    TRx["Transition Extension"]
    SCx["Section Extension"]
    NTx["Note Extension"]
    CMx["CharacterMention Extension"]
    SBx["ShotBlock Extension"]
    KX["Keymap Extension"]
  end

  Domain Concepts --> Editor Extensions

  Editor Extensions -->|registered in| ScriptExt["`scriptExtensions` array"]

  ScriptExt -->|used by| UseEditor["`useEditorSetup` hook"]

  UseEditor -->|provides| EditorInstance["Tiptap Editor"]

  EditorInstance -->|trigger| ContinuityCheck["`useContinuityCheck` hook"]

  EditorInstance -->|trigger| SceneFolding["`useSceneFolding` hook"]

  EditorInstance -->|keyboard| UseKeyboard["`useKeyboardShortcuts` hook"]

```

---

## 8. Keyboard and Event Integration Diagram

```mermaid
sequenceDiagram
  participant User
  participant EditorInstance as Tiptap Editor
  participant KeymapExt as Keymap Extension
  participant KeyboardHook as useKeyboardShortcuts Hook
  participant EditorStore

  User->>EditorInstance: Keyboard events (Tab, Enter, Cmd+D, Cmd+Shift+E, etc)
  EditorInstance->>KeymapExt: Intercept keys (Tab, Shift+Tab, Enter)
  KeymapExt->>EditorInstance: Transform nodes accordingly
  KeyboardHook->>KeyboardHook: Listen for global hotkeys
  KeyboardHook->>EditorInstance: Execute commands (toggleBold, toggleItalic, insert DualDialogue)
  KeyboardHook->>EditorStore: Update viewMode or dispatch custom events
```

---

# Summary

The LumenX screenplay editor builds upon the extendable Tiptap/ProseMirror platform, registering a comprehensive set of screenplay-specific extensions carefully ordered and configured. The `useEditorSetup` hook provides a single entry point for editor lifecycle and configuration. The editor is enriched by tailored keyboard shortcuts implemented with the `Keymap` extension and a global shortcut hook. Large documents are handled effectively through a CSS-based scene folding strategy implemented in `useSceneFolding`. Story consistency is monitored via the continuity checking system in `useContinuityCheck`, providing the writer with actionable real-time warnings.

---

## Sources

- `frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts:1-96`  
- `frontend/src/components/modules/ScriptEditor/extensions/index.ts:1-55`  
- `frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts:1-85`  
- `frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts:1-141`  
- `frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts:1-109`  
- `frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts:1-216`  
- `frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts:1-227`  
- `frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx:1-117`

---

