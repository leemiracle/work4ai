<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/Editing/CommonEdits.cs](PKHeX.Core/Editing/CommonEdits.cs)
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



PKHeX is a comprehensive Pokémon save editor that enables users to view and modify save files from main-series Pokémon games across all generations. It provides advanced capabilities for editing individual Pokémon data, managing save files, verifying legality according to game rules, and handling special features like Mystery Gifts.

For information about how to edit Pokémon data directly, see [Pokémon Editing](#3.2). For save file-specific operations, see [Save File System](#4).

## Purpose and Key Features

PKHeX serves as a platform for:

- Loading and saving game save files from all main-series Pokémon games
- Editing individual Pokémon data with complete control over attributes
- Verifying Pokémon legality against game rules
- Importing/exporting Pokémon in various formats (including Showdown sets)
- Managing Mystery Gifts and event distributions
- Performing batch operations on multiple Pokémon
- Supporting plugins for extended functionality

The software is built with .NET and structured with a clear separation between core logic (`PKHeX.Core`) and user interface (`PKHeX.WinForms`), enabling the core functionality to be potentially reused in other applications.

Sources: [PKHeX.WinForms/PKHeX.WinForms.csproj:1-60](), [PKHeX.Core/PKHeX.Core.csproj:1-36](), [Directory.Build.props:1-11]()

## System Architecture

### High-Level Architecture

PKHeX employs a modular architecture with distinct separation between core logic and user interface components:

```mermaid
graph TB
    subgraph "User Interface Layer (WinForms)"
        Main["Main Window"]
        PKMEditor["PKM Editor"]
        SAVEditor["SAV Editor"]
        Subforms["Additional Editors/Forms"]
    end
    
    subgraph "Core Logic Layer"
        SaveFileSystem["Save File System"]
        PKMSystem["Pokémon (PKM) System"]
        LegalitySystem["Legality Verification"]
        EncounterSystem["Encounter & Event Data"]
        MysteryGiftSystem["Mystery Gift System"]
        GameData["Game Data & Strings"]
    end
    
    Main --> PKMEditor
    Main --> SAVEditor
    Main --> Subforms
    
    PKMEditor --> PKMSystem
    PKMEditor --> LegalitySystem
    
    SAVEditor --> SaveFileSystem
    SAVEditor --> PKMSystem
    
    Subforms --> SaveFileSystem
    Subforms --> PKMSystem
    Subforms --> MysteryGiftSystem
    
    SaveFileSystem --> PKMSystem
    
    LegalitySystem --> EncounterSystem
    LegalitySystem --> PKMSystem
    LegalitySystem --> GameData
    
    MysteryGiftSystem --> PKMSystem
    
    EncounterSystem --> GameData
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:20-80](), [PKHeX.WinForms/Subforms/SAV_Database.cs:20-50](), [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:15-40]()

### Core Data Flow

The data flow in PKHeX revolves around two primary data structures:

1. **PKM** - Represents individual Pokémon data
2. **SaveFile** - Represents game save files that contain PKM data

```mermaid
flowchart TD
    SaveFile["Save File"] -->|"Load"| SAV["SaveFile Object"]
    PKMFile["PKM File"] -->|"Load"| PKM["PKM Object"]
    
    SAV -->|"Extract"| PKM
    PKM -->|"Modify"| PKMEditor["PKM Editor"]
    SAV -->|"Edit"| SAVEditor["SAV Editor"]
    
    PKMEditor -->|"Verify"| LegalityAnalysis["Legality Analysis"]
    
    LegalityAnalysis -->|"Check"| Encounters["Encounter Data"]
    LegalityAnalysis -->|"Check"| Moves["Move Legality"]
    LegalityAnalysis -->|"Check"| Legal["Various Verifiers"]
    
    PKMEditor -->|"Save"| UpdatedPKM["Updated PKM"]
    SAVEditor -->|"Save"| UpdatedSAV["Updated SAV"]
    
    UpdatedPKM -->|"Store in"| UpdatedSAV
    UpdatedSAV -->|"Export"| SaveFile
    UpdatedPKM -->|"Export"| PKMFile
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:570-630](), [PKHeX.WinForms/MainWindow/Main.cs:792-875](), [PKHeX.WinForms/Util/WinFormsUtil.cs:255-336]()

## Key Components

### PKM Classes

The PKM classes represent Pokémon data for different game generations. They follow a hierarchy where game-specific implementations inherit from abstract base classes:

```mermaid
classDiagram
    class PKM {
        <<abstract>>
        +SIZE_PARTY
        +SIZE_STORED
        +Format
        +Species
        +Form
        +IV_HP, IV_ATK, etc.
        +EV_HP, EV_ATK, etc.
        +Nature
        +Ability
    }
    
    PKM <|-- PK1
    PKM <|-- PK2
    PKM <|-- G3PKM
    PKM <|-- G4PKM
    PKM <|-- PK5
    PKM <|-- G6PKM
    PKM <|-- G8PKM
    
    G3PKM <|-- PK3
    G3PKM <|-- CK3
    G3PKM <|-- XK3
    
    G4PKM <|-- PK4
    G4PKM <|-- BK4
    
    G6PKM <|-- PK6
    G6PKM <|-- PK7
    G6PKM <|-- PB7
    
    G8PKM <|-- PK8
    G8PKM <|-- PA8
    G8PKM <|-- PB8
    
    PKM <|-- PK9
    PKM <|-- PKH
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:645-680]()

### SaveFile Classes

Similarly, the SaveFile classes handle different save file formats across game generations:

```mermaid
classDiagram
    class SaveFile {
        <<abstract>>
        +Data: byte[]
        +BoxCount: int
        +PartyCount: int
        +GetBoxSlot(int, int)
        +SetBoxSlot(PKM, int, int)
        +GetPartySlot(int)
        +SetPartySlot(PKM, int)
    }
    
    SaveFile <|-- SAV1
    SaveFile <|-- SAV2
    SaveFile <|-- SAV3
    SaveFile <|-- SAV4
    SaveFile <|-- SAV5
    SaveFile <|-- SAV_BEEF
    
    SAV3 <|-- SAV3FRLG
    SAV3 <|-- SAV3RS
    SAV3 <|-- SAV3E
    SAV3 <|-- SAV3Colosseum
    SAV3 <|-- SAV3XD
    SAV3 <|-- SAV3RSBox
    
    SAV4 <|-- SAV4DP
    SAV4 <|-- SAV4Pt
    SAV4 <|-- SAV4HGSS
    SAV4 <|-- SAV4BR
    
    SAV_BEEF <|-- SAV6
    SAV_BEEF <|-- SAV7
    SAV_BEEF <|-- SAV8
    SAV_BEEF <|-- SAV9
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:790-815](), [PKHeX.WinForms/MainWindow/Main.cs:845-875]()

### Legality Verification

The legality system verifies Pokémon against game rules using various specialized verifiers:

```mermaid
graph TB
    LegalityAnalysis["LegalityAnalysis"]
    
    LegalityAnalysis --> Verifiers["Verifiers"]
    
    Verifiers --> AbilityVerifier["AbilityVerifier"]
    Verifiers --> BallVerifier["BallVerifier"]
    Verifiers --> EncounterVerifier["EncounterVerifier"]
    Verifiers --> FormVerifier["FormVerifier"]
    Verifiers --> LanguageVerifier["LanguageVerifier"]
    Verifiers --> LevelVerifier["LevelVerifier"]
    Verifiers --> MarkVerifier["MarkVerifier"]
    Verifiers --> MiscVerifier["MiscVerifier"]
    Verifiers --> MoveVerifier["MoveVerifier"]
    Verifiers --> NicknameVerifier["NicknameVerifier"]
    Verifiers --> PIDVerifier["PIDVerifier"]
    
    LegalityAnalysis --> EncounterGenerator["EncounterGenerator"]
    
    EncounterGenerator --> EncounterMovesetGenerator["EncounterMovesetGenerator"]
    EncounterGenerator --> EncounterStaticGenerator["EncounterStaticGenerator"]
    EncounterGenerator --> EncounterSlotGenerator["EncounterSlotGenerator"]
    EncounterGenerator --> EncounterEggGenerator["EncounterEggGenerator"]
    EncounterGenerator --> MysteryGiftGenerator["MysteryGiftGenerator"]
    EncounterGenerator --> EncounterTradeGenerator["EncounterTradeGenerator"]
```

Sources: [PKHeX.Core/Legality/Encounters/Information/EncounterLearn.cs:1-20]()

## Primary Databases and Resources

PKHeX utilizes various databases and resources to power its functionality:

| Database | Purpose | Location |
|----------|---------|----------|
| PKM Database | Stores individual Pokémon data | Main.DatabasePath |
| Mystery Gift Database | Stores Mystery Gift data | Main.MGDatabasePath |
| Backup Repository | Stores backup save files | Main.BackupPath |
| Encounter Data | Stores information about valid Pokémon encounters | Embedded resources |
| Legality Data | Information used for verification | Embedded resources |
| Language Resources | Localized text for multiple languages | GameInfo.Strings |

Sources: [PKHeX.WinForms/MainWindow/Main.cs:100-116](), [PKHeX.WinForms/Subforms/SAV_Database.cs:31-32](), [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:110-112](), [PKHeX.Core/Game/GameStrings/GameStrings.cs:10-39](), [PKHeX.Core/Game/GameStrings/GameInfo.cs:1-10]()

## Settings Management

PKHeX utilizes a comprehensive settings system to manage user preferences:

```mermaid
classDiagram
    class PKHeXSettings {
        +Startup: StartupSettings
        +Backup: BackupSettings
        +Legality: LegalitySettings
        +Converter: EntityConverterSettings
        +Import: SetImportSettings
        +SlotWrite: SlotWriteSettings
        +Privacy: PrivacySettings
        +SaveLanguage: SaveLanguageSettings
        +Display: DisplaySettings
        +Sprite: SpriteSettings
        +Sounds: SoundSettings
        +Hover: HoverSettings
        +Draw: DrawConfig
        +Advanced: AdvancedSettings
        +EntityEditor: EntityEditorSettings
        +EntityDb: EntityDatabaseSettings
        +EncounterDb: EncounterDatabaseSettings
        +MysteryDb: MysteryGiftDatabaseSettings
        +Report: ReportGridSettings
    }
    
    class StartupSettings {
        +Language: string
        +ForceHaXOnLaunch: bool
        +TryDetectRecentSave: bool
        +AutoLoadSaveOnStartup: AutoLoadSetting
        +ShowChangelogOnUpdate: bool
        +PluginLoadMethod: PluginLoadSetting
        +RecentlyLoaded: List<string>
    }
    
    class EntityDatabaseSettings {
        +SearchBackups: bool
        +SearchExtraSaves: bool
        +SearchExtraSavesDeep: bool
        +InitialSortMode: DatabaseSortMode
        +FilterUnavailableSpecies: bool
    }
    
    PKHeXSettings --> StartupSettings
    PKHeXSettings --> EntityDatabaseSettings
```

Sources: [PKHeX.WinForms/Properties/PKHeXSettings.cs:20-50](), [PKHeX.WinForms/Properties/PKHeXSettings.cs:107-133](), [PKHeX.WinForms/Properties/PKHeXSettings.cs:249-273]()

## Main Windows and User Interface

PKHeX is primarily built on WinForms and offers several main interface components:

1. **Main Window**: The central UI component that coordinates between different editors and manages file loading/saving
2. **PKM Editor**: Interface for editing individual Pokémon with tabs for different attribute groups
3. **SAV Editor**: Interface for managing save files, including box contents and trainer information
4. **Database Viewers**: For browsing and searching collections of PKM and Mystery Gifts
5. **Specialized Editors**: For specific tasks like batch editing, Mystery Gift management, and legality checking

```mermaid
graph TB
    Main["Main Window"] --> PKME["PKM Editor Tabs"]
    Main --> CSAV["SAV Editor"]
    Main --> Menu["Menu Options"]
    
    Menu --> DB["PKM Database"]
    Menu --> MGDB["Mystery Gift DB"]
    Menu --> Batch["Batch Editor"]
    Menu --> EncDB["Encounter Database"]
    
    DB --> PKMCollection["PKM Collection"]
    MGDB --> MGCollection["Mystery Gift Collection"]
    
    PKME --> Stats["Stats Tab"]
    PKME --> Moves["Moves Tab"]
    PKME --> Origin["Origin Tab"]
    PKME --> OT["Trainer Tab"]
    PKME --> Cosmetic["Cosmetic Tab"]
    
    CSAV --> Boxes["Box Management"]
    CSAV --> Party["Party Editor"]
    CSAV --> Trainer["Trainer Info"]
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:23-32](), [PKHeX.WinForms/MainWindow/Main.Designer.cs:1-10](), [PKHeX.WinForms/Subforms/SAV_Database.cs:21-25](), [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:21-24](), [PKHeX.WinForms/Subforms/PKM Editors/BatchEditor.cs:12-39]()

## File Handling System

PKHeX implements a sophisticated file handling system that can:

1. **Detect and load** save files from various Pokémon games
2. **Import and export** individual Pokémon data in various formats
3. **Manage backups** of save files automatically
4. **Handle Mystery Gift** files and collections
5. **Support folder-based** operations for batch importing/exporting

```mermaid
flowchart TD
    UserOpen["User Opens File"] --> FileDetect["File Type Detection"]
    FileDetect -->|"PKM File"| LoadPKM["Load as PKM"]
    FileDetect -->|"Save File"| LoadSAV["Load as SaveFile"]
    FileDetect -->|"Mystery Gift"| LoadMG["Load as MysteryGift"]
    FileDetect -->|"Folder"| LoadFolder["Load as Folder of Files"]
    
    LoadSAV --> CreateBackup["Create Backup"]
    LoadSAV --> ExtractPKM["Extract PKM Data"]
    LoadSAV --> PopulateUI["Populate SAV Editor"]
    
    LoadPKM --> ConvertFormat["Convert to Current Format"]
    LoadPKM --> CheckLegality["Check Legality"]
    LoadPKM --> PopulatePKMEditor["Populate PKM Editor"]
    
    SaveChanges["Save Changes"] --> ExportFile["Export File"]
    ExportFile -->|"PKM"| SavePKM["Save PKM File"]
    ExportFile -->|"SAV"| SaveSAV["Save Save File"]
    ExportFile -->|"MG"| SaveMG["Save Mystery Gift"]
```

Sources: [PKHeX.WinForms/MainWindow/Main.cs:570-628](), [PKHeX.WinForms/Util/WinFormsUtil.cs:255-336](), [PKHeX.WinForms/Subforms/SAV_FolderList.cs:25-50]()

## Version Updates and Maintenance

PKHeX is actively maintained with regular updates that include:

| Release Type | Features |
|--------------|----------|
| Major Updates | New game support, significant feature additions |
| Minor Updates | Bug fixes, small feature enhancements |
| Data Updates | Updated legality databases, new Mystery Gift distributions |

The application version format is YY.MM.DD (year, month, day), as seen in the changelog.

Sources: [PKHeX.WinForms/Resources/text/changelog.txt:1-30](), [PKHeX.WinForms/MainWindow/Main.cs:881-893](), [PKHeX.Core/Legality/Encounters/Data/Live/EncounterServerDate.cs:10-227]()

## Plugin System

PKHeX supports a plugin architecture that allows third-party developers to extend functionality:

1. Plugins are loaded at startup from the plugins folder
2. They can interact with the main application through a defined API
3. Settings control how plugins are loaded (DontLoad, LoadFrom, LoadFile, etc.)
4. Plugins can add new menu items, forms, or modify existing functionality

Sources: [PKHeX.WinForms/MainWindow/Main.cs:266-297](), [PKHeX.WinForms/Properties/PKHeXSettings.cs:205-214]()

## Notable Special Features

### Mystery Gift System

PKHeX includes a comprehensive Mystery Gift system that can:
- Import and export Mystery Gift files
- View and edit Mystery Gift data
- Check distribution dates and availability
- Convert Mystery Gifts to regular Pokémon

Sources: [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:26-112](), [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs:17-75](), [PKHeX.Core/Legality/Encounters/Data/Live/EncounterServerDate.cs:10-227]()

### Batch Editing

The Batch Editor allows users to apply changes to multiple Pokémon at once using a command-based system:
- Define filters to select specific Pokémon
- Apply modifications to selected Pokémon
- Execute commands across boxes or folders

Sources: [PKHeX.WinForms/Subforms/PKM Editors/BatchEditor.cs:12-120](), [PKHeX.WinForms/MainWindow/Main.cs:501-509]()

### Pokémon Legality Verification

The legality verification system is one of PKHeX's most sophisticated features:
- Checks Pokémon against game rules to verify they're obtainable
- Uses encounter data, movesets, and other game mechanics
- Provides detailed reports explaining why a Pokémon is legal or illegal
- Supports all game generations with their specific rules

Sources: [PKHeX.Core/Legality/Encounters/Information/EncounterLearn.cs:1-20](), [PKHeX.WinForms/MainWindow/Main.cs:645-680]()

---

