<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · extra page Editor Input Handling and Smart Keys · fetched 2026-11-12 -->

# Editor Input Handling and Smart Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- TUTORIAL.md
- app.js

</details>



This page details the renderer-side logic for capturing and transforming user input within the NEO editor. To maintain a distraction-free environment while providing powerful structural tools, NEO overrides standard contenteditable behavior to handle multi-level "Enter" logic, automated typography (smart keys), and protected element guards.

## Input Interception Flow

The editor utilizes a central `keydown` listener on the `#paper` element to intercept keystrokes before they result in DOM mutations. This allows the system to implement custom behaviors for structural navigation and automated formatting.

### Logic Flow: Keydown Event
1. **Modifier Checks**: Determines if `Cmd/Ctrl`, `Shift`, or `Alt` are active to trigger shortcuts like `KPH` (Sticky/Placeholder) [app.js:23]().
2. **Structural Guards**: Prevents deletion of protected markers (Placeholders and Darlings) [app.js:98]().
3. **Smart Substitutions**: Monitors character sequences for dashes and ellipses [TUTORIAL.md:30]().
4. **Enter Logic**: Counts consecutive `Enter` presses to determine if the user intends to create a paragraph, a scene break, or a new chapter [TUTORIAL.md:28]().

**Sources:** [app.js:19-26](), [TUTORIAL.md:24-32]()

## Multi-Level Enter Logic

NEO uses the `Enter` key as the primary structural tool. Instead of requiring menus or complex shortcuts, the software tracks the frequency of `Enter` presses to evolve the document structure.

| Input | Result | DOM Transformation |
| :--- | :--- | :--- |
| **1× Enter** | New Paragraph | Standard `<p>` insertion. |
| **2× Enter** | Section Break | Inserts a scene divider (typically `***`) [TUTORIAL.md:28](). |
| **3× Enter** | New Chapter | Triggers `createNewChapter`, renumbers subsequent chapters, and resets the dropcap [TUTORIAL.md:28](). |

**Sources:** [TUTORIAL.md:24-29]()

## Smart Keys and Typography

NEO performs real-time text replacement to ensure professional typography without manual symbol insertion. These substitutions occur immediately upon the final character of the sequence being typed.

### Substitution Rules
*   **Em Dashes**: Typing two hyphens `--` is immediately converted to an em dash `—` [TUTORIAL.md:30]().
*   **Ellipses**: Typing three periods `...` is converted to a single Unicode ellipsis character `…` [TUTORIAL.md:30]().
*   **Smart Quotes**: Neutral vertical quotes are transformed into "curly" or "book" quotes based on their position relative to whitespace [TUTORIAL.md:30]().

### Space-Safe Delete
The editor implements logic to ensure that deleting text near structural elements (like the start of a chapter or a scene break) does not accidentally merge blocks in a way that breaks the visual formatting or the dropcap logic.

**Sources:** [TUTORIAL.md:30-31]()

## Marker Guards and Protected Elements

Certain DOM elements within the editor are "protected." These include `ph-mark` (Placeholders/Stickies) and `darling-anchor` (reference points for restored text).

### Guard Implementation
The system uses a `TreeWalker` or specific `keydown` checks to ensure that:
1.  **Deletion Protection**: Users cannot partially delete a marker; the `Backspace` or `Delete` key logic is intercepted if the caret is adjacent to a `.ph-mark` or `.darling-anchor` [app.js:98]().
2.  **Cleaning**: When performing word counts or exports, the `cleanChapterEl` function strips these markers to ensure they do not pollute the word count or the final manuscript [app.js:94-101]().

### System Association: Markers to Code
This diagram shows how user input creates protected elements that are managed by the internal state.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Types ⌘⇧X"]
        VisualMark["Red Sticky Dot"]
    end

    subgraph "Code Entity Space"
        Input --> KPH["KPH Shortcut [app.js:23]"]
        KPH --> PHMark["class: .ph-mark"]
        PHMark --> Clean["cleanChapterEl() [app.js:94]"]
        VisualMark -.-> PHMark
    end
```

**Sources:** [app.js:23](), [app.js:94-101]()

## Typewriter Scroll Mode

To keep the active line of text centered in the author's field of vision, NEO implements a "Typewriter Scroll" behavior.

*   **Mechanism**: As the user types and moves to new lines, the `#paper-scroll` container adjusts its `scrollTop` to ensure the caret remains roughly in the vertical center of the viewport [app.js:16]().
*   **Trigger**: This is typically recalculated on `input` events or `keyup` when the caret position changes.
*   **Visual Centering**: The `.sheet` and `#paper` elements are styled to provide sufficient padding at the bottom, allowing the final lines of a chapter to be scrolled to the center of the screen.

**Sources:** [app.js:16](), [TUTORIAL.md:46-50]()

## Implementation Mapping

The following diagram bridges the user's intent (Smart Keys) to the underlying logic in `app.js`.

```mermaid
graph LR
    subgraph "User Input"
        Hyphens["'--'"]
        TripleEnter["'Enter x3'"]
        CmdShiftX["'⌘⇧X'"]
    end

    subgraph "app.js Logic"
        DashSub["Smart Dash Replacement"]
        NewCh["createNewChapter()"]
        Sticky["Stickies Array [app.js:9]"]
    end

    Hyphens --> DashSub
    TripleEnter --> NewCh
    CmdShiftX --> Sticky
```

**Sources:** [app.js:9](), [app.js:23](), [TUTORIAL.md:28-30]()

---

