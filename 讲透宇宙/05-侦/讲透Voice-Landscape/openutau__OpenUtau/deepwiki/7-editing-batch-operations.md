<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 7 Editing & Batch Operations · fetched 2026-12-09 -->

# Editing & Batch Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Commands/ExpCommands.cs](OpenUtau.Core/Commands/ExpCommands.cs)
- [OpenUtau.Core/Commands/NoteCommands.cs](OpenUtau.Core/Commands/NoteCommands.cs)
- [OpenUtau.Core/Commands/Notifications.cs](OpenUtau.Core/Commands/Notifications.cs)
- [OpenUtau.Core/DocManager.cs](OpenUtau.Core/DocManager.cs)
- [OpenUtau.Core/Editing/NoteBatchEdits.cs](OpenUtau.Core/Editing/NoteBatchEdits.cs)
- [OpenUtau.Core/PlaybackManager.cs](OpenUtau.Core/PlaybackManager.cs)
- [OpenUtau.Core/Render/RenderEngine.cs](OpenUtau.Core/Render/RenderEngine.cs)
- [OpenUtau.Core/Ustx/UNote.cs](OpenUtau.Core/Ustx/UNote.cs)
- [OpenUtau.Core/Ustx/UPart.cs](OpenUtau.Core/Ustx/UPart.cs)
- [OpenUtau.Core/Ustx/UPhoneme.cs](OpenUtau.Core/Ustx/UPhoneme.cs)
- [OpenUtau/Controls/PhonemeCanvas.cs](OpenUtau/Controls/PhonemeCanvas.cs)
- [OpenUtau/ViewModels/NotesViewModelHitTest.cs](OpenUtau/ViewModels/NotesViewModelHitTest.cs)
- [OpenUtau/ViewModels/PlaybackViewModel.cs](OpenUtau/ViewModels/PlaybackViewModel.cs)
- [OpenUtau/Views/NoteEditStates.cs](OpenUtau/Views/NoteEditStates.cs)

</details>



The editing system in OpenUtau is built upon a robust command pattern that ensures all user actions are undoable, redoable, and synchronized across the application. This system supports everything from basic note manipulation to complex batch processing and phonetic adjustments.

## Command Pattern & Undo/Redo

OpenUtau utilizes a centralized document management system via the `DocManager` class. Every modification to the project state is encapsulated in a `UCommand`. These commands are executed through the `DocManager`, which maintains undo and redo queues of `UCommandGroup` objects. This architecture allows for atomic operations where multiple small changes (e.g., moving multiple notes) are treated as a single undoable step.

### Key Components
*   **DocManager**: The singleton controller for the project state, handling command execution, undo/redo history, and subscriber notification [OpenUtau.Core/DocManager.cs:25-45]().
*   **UCommand**: The abstract base class for all actions. Each command must implement `Execute()` and `Unexecute()` [OpenUtau.Core/Commands/ExpCommands.cs:8-21]().
*   **Command Groups**: Using `StartUndoGroup()` and `EndUndoGroup()`, developers can wrap multiple commands into a single transaction [OpenUtau.Core/DocManager.cs:124-135]().

For details on implementing new commands or subscribing to project changes, see **[Command Pattern & Undo/Redo](#7.1)**.

### Command Interaction Flow
"PianoRollViewModel" and "NotesViewModel" capture user input and translate them into commands executed by "DocManager".

Title: UI to Command Execution Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User drags a note"]
    end

    subgraph "Code Entity Space"
        NotesVM["NotesViewModel"]
        State["NoteMoveEditState"]
        DocMan["DocManager"]
        Cmd["MoveNoteCommand"]
        Proj["UProject"]

        UserAction --> NotesVM
        NotesVM --> State
        State -- "StartUndoGroup()" --> DocMan
        State -- "ExecuteCmd()" --> DocMan
        DocMan --> Cmd
        Cmd -- "Execute()" --> Proj
        State -- "EndUndoGroup()" --> DocMan
    end
```
Sources: [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60-65](), [OpenUtau/Views/NoteEditStates.cs:141-162](), [OpenUtau.Core/DocManager.cs:120-135]()

---

## Note Batch Edits & Macros

Batch operations allow for large-scale modifications of notes and expressions. These are implemented via the `BatchEdit` interface. OpenUtau supports both built-in macros (like Quantize and AutoLegato) and legacy UTAU plugins.

### Built-in Macros
Common operations are defined in `NoteBatchEdits.cs`, including:
*   **Quantize**: Aligns note positions and durations to a grid [OpenUtau.Core/Editing/NoteBatchEdits.cs:141-169]().
*   **AutoLegato**: Closes gaps between consecutive notes [OpenUtau.Core/Editing/NoteBatchEdits.cs:171-180]().
*   **Transpose**: Shifts the pitch of selected notes [OpenUtau.Core/Editing/NoteBatchEdits.cs:120-139]().

### Legacy Plugin Support
OpenUtau can run classic UTAU `.exe` and `.py` plugins by exporting the current selection to a temporary files, executing the plugin, and re-importing the results [OpenUtau.Core/DocManager.cs:58-68]().

For details on creating batch edits or the plugin runner, see **[Note Batch Edits & Macros](#7.2)**.

---

## Lyrics & Phonetic Assistant

Lyric editing in OpenUtau ranges from simple inline text entry to advanced bulk processing and phonetic hinting.

### Lyric Utilities
*   **LyricBox**: An inline editor within the piano roll for quick modifications [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60-65]().
*   **Batch Lyric Edits**: Classes like `AddTailNote` or `RemoveTailNote` allow for mass modification of lyrics based on patterns [OpenUtau.Core/Editing/NoteBatchEdits.cs:9-73]().
*   **Phonetic Assistant**: A specialized tool for mapping lyrics to specific phonemes based on the selected singer's capabilities.

For details on the lyric input system and the Phonetic Assistant, see **[Lyrics & Phonetic Assistant](#7.3)**.

### Lyric and Expression Processing
This diagram shows how user input for lyrics and expressions (like curves) flows through the system.

Title: Lyric and Curve Data Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        LyricInput["User types 'ka'"]
        CurveDraw["User draws PITD curve"]
    end

    subgraph "Code Entity Space"
        Note["UNote"]
        UCurve["UCurve"]
        ExpCanvas["ExpressionCanvas"]
        DocMan["DocManager"]

        LyricInput --> Note
        CurveDraw --> ExpCanvas
        ExpCanvas -- "Set(x, y)" --> UCurve
        UCurve -- "Simplify()" --> UCurve
        Note -- "ExecuteCmd" --> DocMan
    end
```
Sources: [OpenUtau.Core/Ustx/UCurve.cs:80-100](), [OpenUtau/Controls/PhonemeCanvas.cs:136-150](), [OpenUtau.Core/Editing/NoteBatchEdits.cs:35-40]()

---

## Summary Table of Editing Entities

| Entity | Role | Key File |
| :--- | :--- | :--- |
| `DocManager` | Centralized command execution and undo/redo state. | [OpenUtau.Core/DocManager.cs]() |
| `NotesViewModel` | Manages the UI state for note selection and editing tools. | [OpenUtau/ViewModels/NotesViewModelHitTest.cs]() |
| `NoteEditState` | Encapsulates logic for specific mouse interactions (Move, Resize). | [OpenUtau/Views/NoteEditStates.cs]() |
| `BatchEdit` | Interface for automated multi-note modifications. | [OpenUtau.Core/Editing/NoteBatchEdits.cs]() |
| `UCurve` | Represents continuous expression data (e.g., Pitch, Dynamics). | [OpenUtau.Core/Ustx/UCurve.cs]() |
| `ExpressionCanvas` | The UI component responsible for rendering and editing curves. | [OpenUtau/Controls/PhonemeCanvas.cs]() |

Sources: [OpenUtau.Core/DocManager.cs:25](), [OpenUtau/ViewModels/NotesViewModelHitTest.cs:60](), [OpenUtau/Views/NoteEditStates.cs:44](), [OpenUtau.Core/Editing/NoteBatchEdits.cs:9](), [OpenUtau.Core/Ustx/UPart.cs:46](), [OpenUtau/Controls/PhonemeCanvas.cs:16]()

---

