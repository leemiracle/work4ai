<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 2 Application Architecture · fetched 2026-11-16 -->

# Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/Editing/Saves/Slots/Extensions.cs](PKHeX.Core/Editing/Saves/Slots/Extensions.cs)
- [PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs](PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs)
- [PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs](PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs)
- [PKHeX.Core/Legality/Learnset/LearnsetReader.cs](PKHeX.Core/Legality/Learnset/LearnsetReader.cs)
- [PKHeX.Core/PKM/BK4.cs](PKHeX.Core/PKM/BK4.cs)
- [PKHeX.Core/PKM/CK3.cs](PKHeX.Core/PKM/CK3.cs)
- [PKHeX.Core/PKM/HOME/PKH.cs](PKHeX.Core/PKM/HOME/PKH.cs)
- [PKHeX.Core/PKM/PA8.cs](PKHeX.Core/PKM/PA8.cs)
- [PKHeX.Core/PKM/PB7.cs](PKHeX.Core/PKM/PB7.cs)
- [PKHeX.Core/PKM/PB8.cs](PKHeX.Core/PKM/PB8.cs)
- [PKHeX.Core/PKM/PK1.cs](PKHeX.Core/PKM/PK1.cs)
- [PKHeX.Core/PKM/PK2.cs](PKHeX.Core/PKM/PK2.cs)
- [PKHeX.Core/PKM/PK3.cs](PKHeX.Core/PKM/PK3.cs)
- [PKHeX.Core/PKM/PK4.cs](PKHeX.Core/PKM/PK4.cs)
- [PKHeX.Core/PKM/PK5.cs](PKHeX.Core/PKM/PK5.cs)
- [PKHeX.Core/PKM/PK6.cs](PKHeX.Core/PKM/PK6.cs)
- [PKHeX.Core/PKM/PK7.cs](PKHeX.Core/PKM/PK7.cs)
- [PKHeX.Core/PKM/PK8.cs](PKHeX.Core/PKM/PK8.cs)
- [PKHeX.Core/PKM/PK9.cs](PKHeX.Core/PKM/PK9.cs)
- [PKHeX.Core/PKM/PKM.cs](PKHeX.Core/PKM/PKM.cs)
- [PKHeX.Core/PKM/Searching/SearchSettings.cs](PKHeX.Core/PKM/Searching/SearchSettings.cs)
- [PKHeX.Core/PKM/Searching/SearchUtil.cs](PKHeX.Core/PKM/Searching/SearchUtil.cs)
- [PKHeX.Core/PKM/Shared/G6PKM.cs](PKHeX.Core/PKM/Shared/G6PKM.cs)
- [PKHeX.Core/PKM/Shared/G8PKM.cs](PKHeX.Core/PKM/Shared/G8PKM.cs)
- [PKHeX.Core/PKM/Util/EntityContext.cs](PKHeX.Core/PKM/Util/EntityContext.cs)
- [PKHeX.Core/PKM/XK3.cs](PKHeX.Core/PKM/XK3.cs)
- [PKHeX.Core/Saves/SAV1.cs](PKHeX.Core/Saves/SAV1.cs)
- [PKHeX.Core/Saves/SAV2.cs](PKHeX.Core/Saves/SAV2.cs)
- [PKHeX.Core/Saves/SAV3.cs](PKHeX.Core/Saves/SAV3.cs)
- [PKHeX.Core/Saves/SAV3Colosseum.cs](PKHeX.Core/Saves/SAV3Colosseum.cs)
- [PKHeX.Core/Saves/SAV3RSBox.cs](PKHeX.Core/Saves/SAV3RSBox.cs)
- [PKHeX.Core/Saves/SAV3XD.cs](PKHeX.Core/Saves/SAV3XD.cs)
- [PKHeX.Core/Saves/SAV4.cs](PKHeX.Core/Saves/SAV4.cs)
- [PKHeX.Core/Saves/SAV4BR.cs](PKHeX.Core/Saves/SAV4BR.cs)
- [PKHeX.Core/Saves/SAV5.cs](PKHeX.Core/Saves/SAV5.cs)
- [PKHeX.Core/Saves/SAV6.cs](PKHeX.Core/Saves/SAV6.cs)
- [PKHeX.Core/Saves/SAV7.cs](PKHeX.Core/Saves/SAV7.cs)
- [PKHeX.Core/Saves/SAV7b.cs](PKHeX.Core/Saves/SAV7b.cs)
- [PKHeX.Core/Saves/SaveFile.cs](PKHeX.Core/Saves/SaveFile.cs)
- [PKHeX.Core/Saves/SaveFileMetadata.cs](PKHeX.Core/Saves/SaveFileMetadata.cs)
- [PKHeX.WinForms/Controls/EntitySearchControl.Designer.cs](PKHeX.WinForms/Controls/EntitySearchControl.Designer.cs)
- [PKHeX.WinForms/Controls/EntitySearchControl.cs](PKHeX.WinForms/Controls/EntitySearchControl.cs)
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
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxList.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxList.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_BoxViewer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_GroupViewer.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_GroupViewer.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.Designer.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.Designer.cs)
- [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs](PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs)
- [PKHeX.WinForms/Util/WinFormsUtil.cs](PKHeX.WinForms/Util/WinFormsUtil.cs)

</details>



This document describes the overall architecture of PKHeX, focusing on the separation between the presentation layer (WinForms UI) and business logic layer (Core library), and how these layers interact to provide save file and Pokémon editing functionality.

For information about the main application entry point, startup flow, and plugin initialization, see [Main Application Entry Point](#2.1). For details on the multi-language support system, see [Localization System](#2.2).

## Overview

PKHeX follows a **three-tier layered architecture** that separates concerns between user interface, business logic, and data access:

```mermaid
graph TB
    subgraph "PKHeX.WinForms Assembly"
        UI["Presentation Layer<br/>WinForms Controls"]
    end
    
    subgraph "PKHeX.Core Assembly"
        BL["Business Logic Layer<br/>Domain Models & Services"]
        Data["Data Layer<br/>Binary Resources"]
    end
    
    UI -->|"Uses"| BL
    BL -->|"Reads"| Data
    
    UI -.->|"No Direct Access"| Data
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:1-40](), [PKHeX.Core/PKM/PKM.cs:1-20](), [PKHeX.Core/Saves/SaveFile.cs:1-30]()

The **PKHeX.WinForms** assembly contains all UI components and depends on **PKHeX.Core**, which contains platform-independent business logic and data models. PKHeX.Core has no dependencies on WinForms, allowing the logic to be reused in other contexts (command-line tools, web applications, etc.).

## Layer Responsibilities

### Presentation Layer (PKHeX.WinForms)

The presentation layer is responsible for:

- **User Interface Rendering**: WinForms controls for displaying and editing save files and Pokémon
- **User Input Handling**: Mouse clicks, drag-and-drop operations, keyboard shortcuts
- **UI State Management**: Tracking current selections, active boxes, visual feedback
- **Data Binding**: Synchronizing UI controls with Core data models
- **Localization**: Loading and applying translated strings to UI elements

**Key Classes:**

| Class | Responsibility |
|-------|---------------|
| `Main` | Application entry point and top-level orchestration |
| `SAVEditor` | Save file editing interface and box management |
| `PKMEditor` | Individual Pokémon editing interface |
| `SlotChangeManager` | Drag-and-drop orchestration for Pokémon slots |
| `WinFormsTranslator` | UI localization and translation |

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:23-40](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:16-90]()

### Business Logic Layer (PKHeX.Core)

The business logic layer provides:

- **Domain Models**: `PKM`, `SaveFile`, `MysteryGift` class hierarchies
- **Data Validation**: Legality analysis, checksum verification, data structure validation
- **Business Rules**: Game-specific logic, generation constraints, format conversions
- **Data Transformation**: Encryption/decryption, format conversion, data migration
- **Persistence Logic**: Reading/writing binary save file formats

**Key Classes:**

| Class | Responsibility |
|-------|---------------|
| `PKM` | Abstract base for all Pokémon entity formats |
| `SaveFile` | Abstract base for all save file formats |
| `EntityConverter` | Converting Pokémon between formats/generations |
| `LegalityAnalysis` | Validating Pokémon legality against game rules |
| `StringConverter` | Text encoding/decoding for game-specific formats |

**Sources:** [PKHeX.Core/PKM/PKM.cs:14-50](), [PKHeX.Core/Saves/SaveFile.cs:11-96]()

### Data Layer

The data layer consists of:

- **Binary Resources**: Embedded `.pkl` files containing encounter data, learnsets, personal info
- **Localization Files**: `lang_*.txt` and `MessageStrings_*.txt` for translated strings
- **Game Data Tables**: Personal stats, move data, ability data, item lists
- **Encounter Databases**: Pre-parsed encounter tables for each game version

**Sources:** Diagram 1 in high-level architecture overview

## Architectural Patterns

### Model-View-Controller (MVC) Variant

PKHeX uses a variant of MVC where:

```mermaid
graph LR
    View["View<br/>(SAVEditor, PKMEditor)"]
    Model["Model<br/>(SaveFile, PKM)"]
    Controller["Controller<br/>(Main, SlotChangeManager)"]
    
    View -->|"Reads"| Model
    Controller -->|"Updates"| Model
    View -->|"User Actions"| Controller
    Controller -->|"Refresh UI"| View
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:600-650](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:17-30]()

- **Models** (`PKM`, `SaveFile`) hold data and business logic but have no UI dependencies
- **Views** (WinForms controls) display data and capture user input
- **Controllers** (orchestration classes) coordinate between views and models

### Dependency Injection Pattern

The application uses dependency injection to pass dependencies between components:

```mermaid
graph TB
    Main["Main"]
    SAVEditor["SAVEditor"]
    PKMEditor["PKMEditor / PKME_Tabs"]
    SaveDataEditor["SaveDataEditor&lt;PictureBox&gt;"]
    
    Main -->|"Provides"| SAVEditor
    Main -->|"Provides"| PKMEditor
    SAVEditor -->|"Uses"| SaveDataEditor
    SaveDataEditor -->|"Contains"| SAV["SaveFile"]
    SaveDataEditor -->|"Contains"| PKMEditor
```

**Example: Setting Edit Environment**

[PKHeX.WinForms/MainWindow/Main.cs:30]() shows dependency injection:
```csharp
C_SAV.SetEditEnvironment(new SaveDataEditor<PictureBox>(FakeSaveFile.Default, PKME_Tabs));
```

[PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:20-30]() receives and stores dependencies:
```csharp
public void SetEditEnvironment(SaveDataEditor<PictureBox> value)
{
    EditEnv = value;
    M.Env = value;
    menu.Editor = value;
    SAV = value.SAV;
    // Subscribe viewers to slot changes
    value.Slots.Publisher.Subscribe(this);
    value.Slots.Publisher.Subscribe(SL_Party);
    value.Slots.Publisher.Subscribe(Box);
}
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:30](), [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:20-30]()

### Publisher-Subscriber Pattern for Slot Updates

When Pokémon slots are modified, a publisher-subscriber pattern notifies all interested viewers:

```mermaid
graph TB
    SlotPublisher["SlotPublisher"]
    SAVEditor["SAVEditor<br/>(ISlotViewer)"]
    BoxEditor["BoxEditor<br/>(ISlotViewer)"]
    PartyEditor["PartyEditor<br/>(ISlotViewer)"]
    ExtraSlots["ExtraSlots<br/>(ISlotViewer)"]
    
    SlotPublisher -->|"NotifySlotChanged"| SAVEditor
    SlotPublisher -->|"NotifySlotChanged"| BoxEditor
    SlotPublisher -->|"NotifySlotChanged"| PartyEditor
    SlotPublisher -->|"NotifySlotChanged"| ExtraSlots
```

**Sources:** [PKHeX.WinForms/Controls/SAV Editor/SAVEditor.cs:26-29]()

This allows multiple UI components to stay synchronized when a Pokémon is moved, edited, or deleted.

## Data Flow Architecture

### Save File Loading Flow

```mermaid
sequenceDiagram
    participant User
    participant Main
    participant FileUtil
    participant SaveUtil
    participant SaveFile
    participant SAVEditor
    participant PKMEditor
    
    User->>Main: Opens .sav file
    Main->>FileUtil: GetSupportedFile(bytes)
    FileUtil->>SaveUtil: GetVariantSAV(bytes)
    SaveUtil-->>FileUtil: SaveFile instance
    FileUtil-->>Main: SaveFile instance
    Main->>Main: OpenSAV(sav, path)
    Main->>SaveFile: SetExtraInfo(path)
    Main->>Main: ResetSAVPKMEditors(sav)
    Main->>SAVEditor: SetEditEnvironment(new SaveDataEditor)
    Main->>PKMEditor: InitializeBinding()
    Main->>PKMEditor: SetPKMFormatMode(pk)
    Main->>PKMEditor: PopulateFields(pk)
    Main-->>User: UI ready for editing
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:726-782]()

The loading flow:
1. User selects a file via file dialog or drag-and-drop
2. `FileUtil.GetSupportedFile` identifies the file type
3. `SaveUtil` creates the appropriate `SaveFile` subclass (SAV1-9)
4. `Main.OpenSAV` initializes the editing environment
5. `SAVEditor` and `PKMEditor` are configured for the loaded save file
6. UI controls are bound to the save file data

### Pokémon Editing Flow

```mermaid
sequenceDiagram
    participant User
    participant PKMEditor
    participant PKM
    participant LegalityAnalysis
    participant SAVEditor
    participant SaveFile
    
    User->>PKMEditor: Modifies species/moves/etc
    PKMEditor->>PKM: Set property (e.g., Species)
    PKMEditor->>LegalityAnalysis: new LegalityAnalysis(pk)
    LegalityAnalysis->>PKM: Read all properties
    LegalityAnalysis-->>PKMEditor: CheckResults
    PKMEditor-->>User: Display legality indicators
    
    User->>PKMEditor: Clicks "Set to Box"
    PKMEditor->>PKM: PreparePKM()
    PKM->>PKM: RefreshChecksum()
    PKMEditor->>SAVEditor: NotifySlotChanged(pk)
    SAVEditor->>SaveFile: SetBoxSlot(pk, slot)
    SaveFile->>PKM: EncryptedBoxData
    SaveFile->>SaveFile: Write encrypted bytes
    SAVEditor-->>User: Slot updated in UI
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:1076-1095](), [PKHeX.Core/Saves/SaveFile.cs:258-266]()

The editing flow:
1. User modifies PKM properties via UI controls
2. `PKMEditor` updates the in-memory `PKM` object
3. `LegalityAnalysis` validates the changes in real-time
4. When user saves to box, `PKM.RefreshChecksum()` is called
5. `SaveFile.SetBoxSlot` encrypts and writes the Pokémon to the save data
6. Subscribed viewers are notified to refresh their display

### Drag-and-Drop Flow

```mermaid
sequenceDiagram
    participant User
    participant PictureBox
    participant SlotChangeManager
    participant Source["Source Slot"]
    participant Destination["Destination Slot"]
    participant SaveFile
    
    User->>PictureBox: Mouse down on slot
    PictureBox->>SlotChangeManager: MouseDown event
    User->>PictureBox: Drag to new location
    PictureBox->>SlotChangeManager: MouseMove event
    SlotChangeManager->>Source: ReadCurrent()
    Source-->>SlotChangeManager: PKM data
    SlotChangeManager->>SlotChangeManager: CreateDragDropPKM(encrypt=false)
    
    User->>PictureBox: Drops on target
    PictureBox->>SlotChangeManager: DragDrop event
    SlotChangeManager->>Destination: CanWriteTo()?
    Destination-->>SlotChangeManager: true
    SlotChangeManager->>SlotChangeManager: HandleDropPKM()
    SlotChangeManager->>SaveFile: SetBoxSlot(pk, destinationSlot)
    SlotChangeManager->>SaveFile: SetBoxSlot(null, sourceSlot)
    SlotChangeManager->>SlotChangeManager: NotifyAllViewers()
    SlotChangeManager-->>User: Visual update
```

**Sources:** [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:108-140](), [PKHeX.WinForms/Controls/SAV Editor/SlotChangeManager.cs:142-168]()

The drag-and-drop system:
1. `SlotChangeManager` captures mouse events from all slot PictureBoxes
2. On drag start, creates a temporary PKM file for the OS drag-drop system
3. On drop, validates the destination slot can be written to
4. Performs the move by writing to both source and destination slots
5. Notifies all subscribed viewers to update their displays

## Plugin Architecture

PKHeX supports third-party plugins through the `IPlugin` interface:

```mermaid
graph TB
    Main["Main Form"]
    PluginLoader["PluginLoader"]
    PluginFolder["plugins/ folder"]
    
    Plugin1["Plugin.dll<br/>(IPlugin)"]
    Plugin2["CustomPlugin.dll<br/>(IPlugin)"]
    
    Main -->|"AttachPlugins()"| PluginLoader
    PluginLoader -->|"Scans"| PluginFolder
    PluginFolder -->|"Contains"| Plugin1
    PluginFolder -->|"Contains"| Plugin2
    
    PluginLoader -->|"LoadPlugins()"| Plugin1
    PluginLoader -->|"LoadPlugins()"| Plugin2
    
    Plugin1 -->|"Initialize(SAVEditor, PKMEditor, MenuStrip)"| Main
    Plugin2 -->|"Initialize(SAVEditor, PKMEditor, MenuStrip)"| Main
```

**Plugin Loading Process:**

[PKHeX.WinForms/MainWindow/Main.cs:184-215]() demonstrates plugin initialization:

```csharp
public void AttachPlugins()
{
    var folder = Settings.LocalResources.GetPluginPath();
    if (Plugins.Count != 0)
        return; // already loaded
    if (!Directory.Exists(folder))
        return;
    
    PluginLoadResult = PluginLoader.LoadPlugins(folder, Plugins, Settings.Startup.PluginLoadMerged);
    
    var list = Plugins.OrderBy(z => z.Priority);
    foreach (var p in list)
    {
        p.Initialize(C_SAV, PKME_Tabs, menuStrip1, Program.CurrentVersion);
    }
}
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:184-215]()

Plugins receive:
- **C_SAV**: Access to the `SAVEditor` for reading/modifying save file
- **PKME_Tabs**: Access to the `PKMEditor` for reading/modifying current Pokémon
- **menuStrip1**: Ability to add custom menu items
- **CurrentVersion**: Version info for compatibility checking

Plugins can:
- Add menu items to the main menu bar
- Intercept file open operations (`TryLoadFile`)
- React to save file load events (`NotifySaveLoaded`)
- React to language changes (`NotifyDisplayLanguageChanged`)

## Settings and Configuration

PKHeX uses a centralized settings system:

```mermaid
graph TB
    PKHeXSettings["PKHeXSettings"]
    
    Startup["StartupSettings"]
    Display["DisplaySettings"]
    SlotWrite["SlotWriteSettings"]
    Backup["BackupSettings"]
    LocalRes["LocalResourcesSettings"]
    EntityDb["EntityDatabaseSettings"]
    
    PKHeXSettings --> Startup
    PKHeXSettings --> Display
    PKHeXSettings --> SlotWrite
    PKHeXSettings --> Backup
    PKHeXSettings --> LocalRes
    PKHeXSettings --> EntityDb
    
    Main["Main Form"] -->|"Main.Settings"| PKHeXSettings
    SAVEditor -->|"Main.Settings"| PKHeXSettings
    PKMEditor -->|"Main.Settings"| PKHeXSettings
```

**Settings Categories:**

| Category | Purpose | Key Settings |
|----------|---------|--------------|
| `StartupSettings` | Application startup behavior | Default language, version, plugin loading |
| `DisplaySettings` | UI appearance | Unicode symbols, legality flagging, scaling |
| `SlotWriteSettings` | Pokémon write behavior | Auto-update stats, modify on write |
| `BackupSettings` | Backup creation | Backup path, auto-backup on load |
| `LocalResourcesSettings` | Resource paths | Database, MGDatabase, Backup, Plugin folders |
| `EntityDatabaseSettings` | Database search | Search depth, filter options |

**Settings Application:**

[PKHeX.WinForms/MainWindow/Main.cs:353-376]() shows settings being applied:

```csharp
private void ReloadProgramSettings(PKHeXSettings settings, bool skipCore = false)
{
    if (!skipCore)
        StartupUtil.ReloadSettings(settings);
    
    PKME_Tabs.Unicode = Unicode = settings.Display.Unicode;
    PKME_Tabs.UpdateUnicode(GenderSymbols);
    SpriteName.AllowShinySprite = settings.Sprite.ShinySprites;
    
    C_SAV.ModifyPKM = PKME_Tabs.ModifyPKM = settings.SlotWrite.SetUpdatePKM;
    C_SAV.FlagIllegal = settings.Display.FlagIllegal;
    PKME_Tabs.HideSecretValues = settings.Privacy.HideSecretDetails;
    // ... more settings
}
```

**Sources:** [PKHeX.WinForms/MainWindow/Main.cs:353-376](), [PKHeX.WinForms/MainWindow/Main.cs:67-76]()

Settings are loaded on startup and can be modified via the Settings dialog. Changes are immediately applied to all active UI components.

## Key Architectural Benefits

**Separation of Concerns**: UI code is isolated from business logic, making the codebase easier to maintain and test.

**Extensibility**: The plugin system allows third-party developers to extend functionality without modifying core code.

**Testability**: Core business logic can be unit tested without requiring UI dependencies.

**Reusability**: PKHeX.Core can be used in other applications (CLI tools, web services) without modification.

**Maintainability**: Clear boundaries between layers make it easier to locate and fix bugs, add features, or refactor code.

**Sources:** Overall architecture analysis based on [PKHeX.WinForms/MainWindow/Main.cs](), [PKHeX.Core/PKM/PKM.cs](), [PKHeX.Core/Saves/SaveFile.cs]()

---

