<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 4 User Interface Components · fetched 2026-11-16 -->

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/Editing/CommonEdits.cs](PKHeX.Core/Editing/CommonEdits.cs)
- [PKHeX.Core/Editing/Saves/Slots/Extensions.cs](PKHeX.Core/Editing/Saves/Slots/Extensions.cs)
- [PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs](PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs)
- [PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs](PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs)
- [PKHeX.Core/Legality/Learnset/LearnsetReader.cs](PKHeX.Core/Legality/Learnset/LearnsetReader.cs)
- [PKHeX.Core/PKM/Searching/SearchSettings.cs](PKHeX.Core/PKM/Searching/SearchSettings.cs)
- [PKHeX.Core/PKM/Searching/SearchUtil.cs](PKHeX.Core/PKM/Searching/SearchUtil.cs)
- [PKHeX.Core/PKM/Util/EntityContext.cs](PKHeX.Core/PKM/Util/EntityContext.cs)
- [PKHeX.Core/Saves/SaveFileMetadata.cs](PKHeX.Core/Saves/SaveFileMetadata.cs)
- [PKHeX.WinForms/Controls/EntitySearchControl.Designer.cs](PKHeX.WinForms/Controls/EntitySearchControl.Designer.cs)
- [PKHeX.WinForms/Controls/EntitySearchControl.cs](PKHeX.WinForms/Controls/EntitySearchControl.cs)
- [PKHeX.WinForms/Controls/PKM Editor/ContestStat.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/ContestStat.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/ContestStat.cs](PKHeX.WinForms/Controls/PKM Editor/ContestStat.cs)
- [PKHeX.WinForms/Controls/PKM Editor/FormArgument.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/FormArgument.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/FormArgument.cs](PKHeX.WinForms/Controls/PKM Editor/FormArgument.cs)
- [PKHeX.WinForms/Controls/PKM Editor/IMainEditor.cs](PKHeX.WinForms/Controls/PKM Editor/IMainEditor.cs)
- [PKHeX.WinForms/Controls/PKM Editor/LoadSave.cs](PKHeX.WinForms/Controls/PKM Editor/LoadSave.cs)
- [PKHeX.WinForms/Controls/PKM Editor/MoveChoice.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/MoveChoice.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/PKMEditor.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs](PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs)
- [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.resx](PKHeX.WinForms/Controls/PKM Editor/PKMEditor.resx)
- [PKHeX.WinForms/Controls/PKM Editor/ShinyLeaf.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/ShinyLeaf.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/StatEditor.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/StatEditor.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/StatEditor.cs](PKHeX.WinForms/Controls/PKM Editor/StatEditor.cs)
- [PKHeX.WinForms/Controls/PKM Editor/TrainerID.Designer.cs](PKHeX.WinForms/Controls/PKM Editor/TrainerID.Designer.cs)
- [PKHeX.WinForms/Controls/PKM Editor/TrainerID.cs](PKHeX.WinForms/Controls/PKM Editor/TrainerID.cs)
- [PKHeX.WinForms/Controls/SAV Editor/BoxEditor.Designer.cs](PKHeX.WinForms/Controls/SAV Editor/BoxEditor.Designer.cs)
- [PKHeX.WinForms/Controls/SAV Editor/BoxEditor.cs](PKHeX.WinForms/Controls/SAV Editor/BoxEditor.cs)
- [PKHeX.WinForms/Controls/SAV Editor/ContextMenuSAV.cs](PKHeX.WinForms/Controls/SAV Editor/ContextMenuSAV.cs)
- [PKHeX.WinForms/Controls/SAV Editor/PartyEditor.cs](PKHeX.WinForms/Controls/SAV Editor/PartyEditor.cs)
- [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.Designer.cs](PKHeX.WinForms/Controls/SAV Editor/SAVEditor.Designer.cs)
- [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs](PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs)
- [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs](PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs)
- [PKHeX.WinForms/Controls/Slots/SlotList.cs](PKHeX.WinForms/Controls/Slots/SlotList.cs)
- [PKHeX.WinForms/MainWindow/Main.cs](PKHeX.WinForms/MainWindow/Main.cs)
- [PKHeX.WinForms/Misc/QR.Designer.cs](PKHeX.WinForms/Misc/QR.Designer.cs)
- [PKHeX.WinForms/Misc/QR.cs](PKHeX.WinForms/Misc/QR.cs)
- [PKHeX.WinForms/Program.cs](PKHeX.WinForms/Program.cs)
- [PKHeX.WinForms/Resources/img/Program/left.png](PKHeX.WinForms/Resources/img/Program/left.png)
- [PKHeX.WinForms/Resources/img/Program/right.png](PKHeX.WinForms/Resources/img/Program/right.png)
- [PKHeX.WinForms/Resources/text/shortcuts.txt](PKHeX.WinForms/Resources/text/shortcuts.txt)
- [PKHeX.WinForms/Subforms/EntitySearchSetup.Designer.cs](PKHeX.WinForms/Subforms/EntitySearchSetup.Designer.cs)
- [PKHeX.WinForms/Subforms/EntitySearchSetup.cs](PKHeX.WinForms/Subforms/EntitySearchSetup.cs)
- [PKHeX.WinForms/Subforms/PKM Editors/BatchEditor.cs](PKHeX.WinForms/Subforms/PKM Editors/BatchEditor.cs)
- [PKHeX.WinForms/Subforms/SAV_Database.Designer.cs](PKHeX.WinForms/Subforms/SAV_Database.Designer.cs)
- [PKHeX.WinForms/Subforms/SAV_Database.cs](PKHeX.WinForms/Subforms/SAV_Database.cs)
- [PKHeX.WinForms/Subforms/SAV_Encounters.Designer.cs](PKHeX.WinForms/Subforms/SAV_Encounters.Designer.cs)
- [PKHeX.WinForms/Subforms/SAV_Encounters.cs](PKHeX.WinForms/Subforms/SAV_Encounters.cs)
- [PKHeX.WinForms/Subforms/SAV_FolderList.Designer.cs](PKHeX.WinForms/Subforms/SAV_FolderList.Designer.cs)
- [PKHeX.WinForms/Subforms/SAV_FolderList.cs](PKHeX.WinForms/Subforms/SAV_FolderList.cs)
- [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.Designer.cs](PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.Designer.cs)
- [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs](PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs)
- [PKHeX.WinForms/Subforms/Save Editors/Gen7/SAV_PokedexSM.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/Gen7/SAV_PokedexSM.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxList.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxList.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_GroupViewer.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_GroupViewer.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs)
- [PKHeX.WinForms/Util/WinFormsUtil.cs](PKHeX.WinForms/Util/WinFormsUtil.cs)

</details>



This page provides an overview of the WinForms UI layer in PKHeX and how the major components interact to enable save file and Pokémon data editing. For detailed information about specific UI subsystems, see the child pages:
- [PKM Editor UI](#4.1) - Individual Pokémon editing interface
- [SAV Editor and Box Management](#4.2) - Save file and box slot management
- [Database and Search Tools](#4.3) - Database browsing and search interfaces
- [Trainer Data Editors](#4.4) - Trainer information editing forms

## Overview

PKHeX uses a Windows Forms architecture (`PKHeX.WinForms` project) that maintains separation between the UI presentation layer and the core data/logic layer (`PKHeX.Core` library). The UI layer is responsible for user interaction, visual rendering, and coordinating operations between the user and the underlying data structures.

### WinForms Layer Architecture

```mermaid
graph TB
    subgraph "PKHeX.WinForms - Presentation Layer"
        Main["Main : Form<br/>(Main Window)"]
        PKME_Tabs["PKME_Tabs : PKMEditor<br/>(Pokemon Editor Control)"]
        C_SAV["C_SAV : SAVEditor<br/>(Save Editor Control)"]
        Box["Box : BoxEditor<br/>(Box Grid Control)"]
        M["M : SlotChangeManager<br/>(Drag-Drop Coordinator)"]
    end
    
    subgraph "PKHeX.Core - Business Logic"
        SaveFile["SaveFile<br/>(Save Data Model)"]
        PKM["PKM<br/>(Pokemon Entity Model)"]
        LegalityAnalysis["LegalityAnalysis<br/>(Validation Engine)"]
    end
    
    Main -->|"contains"| PKME_Tabs
    Main -->|"contains"| C_SAV
    C_SAV -->|"contains"| Box
    C_SAV -->|"uses"| M
    
    PKME_Tabs -.->|"edits"| PKM
    C_SAV -.->|"manages"| SaveFile
    SaveFile -.->|"contains"| PKM
    PKME_Tabs -.->|"validates with"| LegalityAnalysis
```

**Key UI Components:**
- `Main` - Main application window that hosts the editor controls
- `PKMEditor` (referenced as `PKME_Tabs`) - Control for editing individual Pokémon
- `SAVEditor` (referenced as `C_SAV`) - Control for managing save file slots
- `BoxEditor` - Grid display for PC boxes
- `SlotChangeManager` - Handles drag-drop operations between slots

Sources: [PKHeX.WinForms/MainWindow/Main.cs:23-40](), [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs:16-24](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:16-36](), [PKHeX.WinForms/Controls/SAV Editor/BoxEditor.cs:14-24](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:17-25]()

## Main Application Window

The `Main` class (`PKHeX.WinForms/MainWindow/Main.cs`) serves as the application entry point and top-level coordinator. It hosts the primary editor controls and manages the application lifecycle.

### Main Form Structure

```mermaid
graph TB
    Main["Main : Form"]
    Main --> menuStrip1["menuStrip1 : MenuStrip<br/>(File, Tools, Options)"]
    Main --> PKME_Tabs["PKME_Tabs : PKMEditor"]
    Main --> C_SAV["C_SAV : SAVEditor"]
    Main --> dragout["dragout : PictureBox<br/>(Current Pokemon Sprite)"]
    Main --> PB_Legal["PB_Legal : PictureBox<br/>(Legality Indicator)"]
    
    menuStrip1 --> Menu_File["File Menu<br/>(Open, Save, Exit)"]
    menuStrip1 --> Menu_Tools["Tools Menu<br/>(Database, MGDatabase, etc)"]
    menuStrip1 --> Menu_Options["Options Menu<br/>(Language, Settings)"]
```

### Initialization Flow

The `Main` constructor performs the following initialization sequence:

| Step | Method/Action | Purpose |
|------|---------------|---------|
| 1 | `InitializeComponent()` | Initialize WinForms designer-generated components |
| 2 | `C_SAV.SetEditEnvironment(...)` | Initialize save editor with a default fake save file |
| 3 | `FormLoadAddEvents()` | Wire up event handlers for drag-drop and menus |
| 4 | `FormInitializeSecond()` | Load settings, initialize plugins, set language |
| 5 | `LoadInitialFiles(args)` | Load save file and Pokémon from command-line arguments (if any) |

### File Loading

The `Main` class handles file loading through several key methods:

- `OpenQuick(string path)` - Entry point for opening files from various sources
- `OpenFile(Memory<byte> input, string path, string ext)` - Parses and routes file data
- `LoadFile(object input, string path)` - Determines file type and loads appropriately
- `OpenSAV(SaveFile sav, string path)` - Initializes the save editor with a loaded save file
- `OpenPKM(PKM pk)` - Loads a Pokémon into the PKM editor

**File Type Routing:**

```mermaid
graph LR
    OpenFile["OpenFile()"]
    OpenFile --> GetSupportedFile["FileUtil.GetSupportedFile()"]
    GetSupportedFile --> LoadFile["LoadFile(obj, path)"]
    
    LoadFile --> OpenPKM["OpenPKM(PKM)"]
    LoadFile --> OpenSAV["OpenSAV(SaveFile)"]
    LoadFile --> OpenGroup["OpenGroup(IPokeGroup)"]
    LoadFile --> OpenMysteryGift["OpenMysteryGift(MysteryGift)"]
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:25-40](), [PKHeX.WinForms/MainWindow/Main.cs:81-110](), [PKHeX.WinForms/MainWindow/Main.cs:164-182](), [PKHeX.WinForms/MainWindow/Main.cs:502-556](), [PKHeX.WinForms/MainWindow/Main.cs:575-647](), [PKHeX.WinForms/MainWindow/Main.cs:726-781]()

## Component Interaction Flow

The following sequence diagram shows how data flows between the main UI components during a typical editing session.

### Typical Editing Session Flow

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant C_SAV as C_SAV (SAVEditor)
    participant PKME_Tabs as PKME_Tabs (PKMEditor)
    participant SaveFile
    participant PKM
    
    User->>Main: Open save file
    Main->>SaveFile: SaveUtil.GetVariantSAV()
    SaveFile-->>Main: SaveFile instance
    Main->>C_SAV: SetEditEnvironment(SaveDataEditor)
    C_SAV->>SaveFile: Access BoxData
    
    User->>C_SAV: Click box slot
    C_SAV->>SaveFile: GetBoxSlot(box, slot)
    SaveFile-->>C_SAV: PKM instance
    C_SAV->>PKME_Tabs: PopulateFields(pk)
    PKME_Tabs->>PKM: Load properties
    PKME_Tabs->>PKME_Tabs: UpdateLegality()
    
    User->>PKME_Tabs: Edit fields
    PKME_Tabs->>PKM: Set properties
    PKME_Tabs->>PKME_Tabs: UpdateLegality()
    
    User->>PKME_Tabs: Confirm changes
    PKME_Tabs->>PKME_Tabs: PreparePKM()
    PKME_Tabs->>C_SAV: NotifySlotChanged
    C_SAV->>SaveFile: SetBoxSlot(pk)
    C_SAV->>C_SAV: ReloadSlots()
```

### Key Interaction Patterns

| Pattern | Implementation | Purpose |
|---------|---------------|---------|
| **Event-Driven Updates** | `PKME_Tabs.UpdatePreviewSprite` event | Notifies `Main` to update the sprite display when Pokémon data changes |
| **Slot Change Notifications** | `ISlotViewer<PictureBox>` interface | Provides unified interface for slot-based UI components |
| **Legality Validation** | `PKMEditor.UpdateLegality()` | Automatically validates edits and displays legality indicators |
| **Data Conversion** | `EntityConverter.ConvertToType()` | Handles cross-generation Pokémon format conversions |

Sources: [PKHeX.WinForms/MainWindow/Main.cs:726-781](), [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs:316-360](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:19-30](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:206-217]()

## Core UI Controls

The main UI surface consists of two primary controls hosted by `Main`:

### PKMEditor Control

The `PKMEditor` control (referenced as `PKME_Tabs` in `Main`) provides the interface for editing individual Pokémon. It is a `UserControl` with a tabbed interface containing:

- **Main Tab** - Species, nickname, level, nature, form, ability, held item
- **Met Tab** - Origin game, met location, ball, egg information
- **Stats Tab** - IVs, EVs, stats, characteristic (via `StatEditor` sub-control)
- **Moves Tab** - Current moves and relearn moves (via `MoveChoice` controls)
- **Cosmetic Tab** - Markings, ribbons, contest stats, size/CP
- **OT/Misc Tab** - Trainer information, language, region

The editor maintains an internal `Entity` property that represents the currently loaded Pokémon. Changes to UI fields update this entity, and legality is validated automatically via `UpdateLegality()`.

**Key Methods:**
- `PopulateFields(PKM pk)` - Loads Pokémon data into UI fields
- `PreparePKM()` - Validates fields and returns the edited Pokémon
- `UpdateLegality(LegalityAnalysis la)` - Updates legality indicators

For detailed information, see [PKM Editor UI](#4.1).

Sources: [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs:16-82](), [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs:316-358](), [PKHeX.WinForms/Controls/PKM Editor/PKMEditor.cs:227-238]()

### SAVEditor Control

The `SAVEditor` control (referenced as `C_SAV` in `Main`) manages save file slot operations including PC boxes, party, and extra slots like daycare. It coordinates:

- **Box Management** - Via `BoxEditor` control displaying PC box grids
- **Party Display** - Via `PartyEditor` control showing the active party
- **Slot Operations** - Via `SlotChangeManager` for drag-drop and slot manipulation
- **Save Tools** - Buttons to open trainer info, items, events, etc.

**Key Methods:**
- `SetEditEnvironment(SaveDataEditor env)` - Initializes with a save file
- `SetPKMBoxes()` - Refreshes all slot displays
- `ReloadSlots()` - Updates visual representation of slots

For detailed information, see [SAV Editor and Box Management](#4.2).

Sources: [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:16-60](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:240-265]()

## Slot Viewer Architecture

PKHeX uses a common pattern for displaying Pokémon slots throughout the UI via the `ISlotViewer<PictureBox>` interface. This allows uniform handling of slots in boxes, party, daycare, and other locations.

### ISlotViewer Interface

```mermaid
graph TB
    ISlotViewer["ISlotViewer&lt;PictureBox&gt;<br/>(Interface)"]
    ISlotViewer --> GetSlotData["GetSlotData(PictureBox)"]
    ISlotViewer --> NotifySlotOld["NotifySlotOld(ISlotInfo)"]
    ISlotViewer --> NotifySlotChanged["NotifySlotChanged(ISlotInfo, type, PKM)"]
    
    SAVEditor["SAVEditor"]
    BoxEditor["BoxEditor"]
    
    SAVEditor -.->|"implements"| ISlotViewer
    BoxEditor -.->|"implements"| ISlotViewer
    
    SlotChangeManager["SlotChangeManager"]
    SlotChangeManager -->|"uses"| ISlotViewer
```

**Implementations:**
- `SAVEditor` - For party and extra slots (daycare, etc.)
- `BoxEditor` - For PC box grid slots
- `SAV_GroupViewer` - For viewing specialized slot groups (Battle Revolution teams, etc.)

Each slot is represented by a `PictureBox` that displays the Pokémon sprite. The `SlotChangeManager` handles interactions uniformly across all slot types.

Sources: [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:16](), [PKHeX.WinForms/Controls/SAV Editor/BoxEditor.cs:14](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:99-105]()

## Slot Interaction and Drag-Drop

The `SlotChangeManager` class coordinates all slot-based interactions including drag-drop operations, hover effects, and slot change notifications.

### SlotChangeManager Responsibilities

| Component | Purpose |
|-----------|---------|
| `DragManager` | Manages drag-drop state, creates temporary files, handles custom cursors |
| `SlotHoverHandler` | Displays hover popups with Pokémon summary information |
| `SlotTrackerImage` | Tracks the last selected slot for visual highlighting |
| `List<BoxEditor> Boxes` | Registry of all active box viewers for multi-window support |

### Drag-Drop Operation Flow

```mermaid
sequenceDiagram
    participant User
    participant SlotChangeManager as M (SlotChangeManager)
    participant DragManager as Drag
    participant Env as EditEnv (SaveDataEditor)
    
    User->>M: MouseDown on slot
    M->>M: Store drag source
    
    User->>M: MouseMove (drag start)
    M->>Drag: CreateDragDropPKM()
    Drag->>Drag: Write temp .pk file
    Drag->>Drag: SetOwnedCursor(sprite)
    Drag-->>User: Show drag cursor
    
    User->>M: DragDrop on target slot
    M->>M: Determine DropModifier (Move/Clone/Swap)
    M->>Env: Set(destination, PKM)
    M->>Env: Delete(source) if move
    Env->>Env: Update SAV data
    M->>M: Notify slot viewers
    M-->>User: Update UI
```

**Modifier Keys:**
- No modifier - Move Pokémon
- `Ctrl` - Clone Pokémon
- `Alt` - Overwrite without swap

For more details, see [SAV Editor and Box Management](#4.2).

Sources: [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:17-31](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:66-84](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:107-141](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:239-275](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:336-371]()

## Database and Search Forms

PKHeX provides several database/search forms that share a common architecture. These are separate `Form` windows that allow browsing and filtering collections.

### Common Database Form Pattern

```mermaid
graph TB
    Form["Database Form<br/>(SAV_Database, SAV_MysteryGiftDB, SAV_Encounters)"]
    Form --> Grid["PokeGrid : PokeGrid<br/>(6x11 grid of PictureBoxes)"]
    Form --> SearchControls["Search/Filter Controls<br/>(Species, Moves, etc)"]
    Form --> UC_Builder["EntityInstructionBuilder<br/>(Batch instruction UI)"]
    Form --> SCR_Box["ScrollBar<br/>(Navigate pages)"]
    
    Grid --> PKXBOXES["PictureBox[] PKXBOXES<br/>(66 slots)"]
    Grid --> Results["List&lt;T&gt; Results<br/>(Filtered data)"]
    
    Form -.->|"sends to"| PKME_Tabs["PKME_Tabs<br/>(PKMEditor)"]
    Form -.->|"imports to"| BoxView["BoxView<br/>(SAVEditor)"]
```

**Common Features:**
- **Grid Display** - 6×11 grid of `PictureBox` controls showing sprites
- **Search/Filter** - Criteria-based filtering (species, moves, level, etc.)
- **Batch Instructions** - `EntityInstructionBuilder` for viewing/editing via batch commands
- **Pagination** - ScrollBar for navigating result pages (66 items per page)
- **Context Actions** - Right-click menu for view/delete/export operations

**Specific Forms:**
- `SAV_Database` - Browses local `.pk*` files and loaded save file contents
- `SAV_MysteryGiftDB` - Browses local mystery gift files (`.wc*`, `.pgf`, etc.)
- `SAV_Encounters` - Browses possible encounter templates for current save file

For detailed information, see [Database and Search Tools](#4.3).

Sources: [PKHeX.WinForms/Subforms/SAV_Database.cs:21-87](), [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:18-70](), [PKHeX.WinForms/Subforms/SAV_Encounters.cs:19-96]()

## Additional UI Features

### Settings Management

Application settings are stored in `cfg.json` and managed by the `PKHeXSettings` class. Settings can be edited via the Settings dialog (`SettingsEditor` form).

**Key Setting Categories:**
- `Startup` - Language, default save version, plugin loading
- `Display` - Unicode, illegal flagging, sprite preferences
- `SlotWrite` - Auto-update Pokédex/handlers when writing Pokémon
- `Backup` - Automatic backup creation
- `Privacy` - Hide sensitive data (OT names, TIDs, etc.)
- `EntityDb` / `EncounterDb` - Database and search behavior

Settings are loaded at startup via `Program.Settings` and can be modified at runtime. Changes are persisted to `cfg.json`.

Sources: [PKHeX.WinForms/Program.cs:26-38](), [PKHeX.WinForms/MainWindow/Main.cs:331-351](), [PKHeX.WinForms/MainWindow/Main.cs:353-376]()

### Localization

PKHeX supports multiple languages via the `WinFormsTranslator` system. UI text is loaded from `lang_*.txt` files and applied at runtime.

**Translation Process:**
1. User selects language from Options menu
2. `ChangeMainLanguage()` updates `GameInfo.CurrentLanguage`
3. `WinFormsUtil.TranslateInterface(this, lang)` recursively updates all control text
4. Game-specific strings (species, moves, items) are reloaded via `LocalizeUtil.InitializeStrings()`

Sources: [PKHeX.WinForms/MainWindow/Main.cs:963-996](), [PKHeX.WinForms/Util/WinFormsUtil.cs:20]()

### Helper Utilities

Several utility classes support common UI operations:

| Utility | Purpose |
|---------|---------|
| `WinFormsUtil` | Common dialogs, prompts, error handling, control manipulation |
| `SpriteUtil` | Sprite rendering and caching (`SpriteUtil.Spriter`) |
| `ImageUtil` | Image manipulation (opacity, color changes, layering) |
| `SlotUtil` | Slot sprite generation and legality indication overlays |

Sources: [PKHeX.WinForms/Util/WinFormsUtil.cs:18-284]()

## Summary

The PKHeX user interface is a complex system built on Windows Forms that provides a user-friendly way to interact with Pokémon save files and edit Pokémon data. It follows a modular design with clear separation between UI components and core logic.

Key aspects of the UI include:
- The Main Window as the central hub
- The PKM Editor for editing individual Pokémon
- The SAV Editor for managing save files
- Extensive drag-and-drop functionality
- Database viewers for exploring collections
- Localization support for multiple languages

This design allows for a flexible and powerful application that can handle the complexities of Pokémon data across multiple game generations.

---

