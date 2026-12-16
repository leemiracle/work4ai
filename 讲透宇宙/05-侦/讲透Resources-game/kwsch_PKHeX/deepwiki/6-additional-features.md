<!-- source: DeepWiki mcp.deepwiki.com · repo kwsch/PKHeX · page 6 Additional Features · fetched 2026-11-16 -->

# Special Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PKHeX.Core/Editing/Saves/Slots/Extensions.cs](PKHeX.Core/Editing/Saves/Slots/Extensions.cs)
- [PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs](PKHeX.Core/Editing/Saves/Slots/Info/SlotInfoMisc.cs)
- [PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs](PKHeX.Core/Editing/Saves/Slots/StorageSlotType.cs)
- [PKHeX.Core/Legality/Learnset/LearnsetReader.cs](PKHeX.Core/Legality/Learnset/LearnsetReader.cs)
- [PKHeX.Core/MysteryGifts/MysteryGift.cs](PKHeX.Core/MysteryGifts/MysteryGift.cs)
- [PKHeX.Core/MysteryGifts/PCD.cs](PKHeX.Core/MysteryGifts/PCD.cs)
- [PKHeX.Core/MysteryGifts/PGF.cs](PKHeX.Core/MysteryGifts/PGF.cs)
- [PKHeX.Core/MysteryGifts/PGT.cs](PKHeX.Core/MysteryGifts/PGT.cs)
- [PKHeX.Core/MysteryGifts/WA8.cs](PKHeX.Core/MysteryGifts/WA8.cs)
- [PKHeX.Core/MysteryGifts/WB7.cs](PKHeX.Core/MysteryGifts/WB7.cs)
- [PKHeX.Core/MysteryGifts/WB8.cs](PKHeX.Core/MysteryGifts/WB8.cs)
- [PKHeX.Core/MysteryGifts/WC6.cs](PKHeX.Core/MysteryGifts/WC6.cs)
- [PKHeX.Core/MysteryGifts/WC7.cs](PKHeX.Core/MysteryGifts/WC7.cs)
- [PKHeX.Core/MysteryGifts/WC8.cs](PKHeX.Core/MysteryGifts/WC8.cs)
- [PKHeX.Core/MysteryGifts/WC9.cs](PKHeX.Core/MysteryGifts/WC9.cs)
- [PKHeX.Core/MysteryGifts/WR7.cs](PKHeX.Core/MysteryGifts/WR7.cs)
- [PKHeX.Core/PKM/Searching/SearchSettings.cs](PKHeX.Core/PKM/Searching/SearchSettings.cs)
- [PKHeX.Core/PKM/Searching/SearchUtil.cs](PKHeX.Core/PKM/Searching/SearchUtil.cs)
- [PKHeX.Core/PKM/Util/EntityContext.cs](PKHeX.Core/PKM/Util/EntityContext.cs)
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



This document covers the special features in PKHeX beyond basic Pokémon and save file editing. These features enhance the functionality of PKHeX by providing specialized tools for advanced operations, database management, and automation. For information about core functionality like editing Pokémon data or navigating save files, see [Pokémon Data System](#3) and [Save File System](#4).

## Mystery Gift System

The Mystery Gift system in PKHeX allows users to view, edit, import, and export Mystery Gift data from various Pokémon games. This system supports multiple formats across different game generations.

### Mystery Gift Data Formats

PKHeX supports a variety of Mystery Gift formats from different Pokémon game generations:

| Format | Game(s) | Size | Description |
|--------|---------|------|-------------|
| PGT | Gen 4 (DPPt/HGSS) | 260 bytes | Pokémon/Item Gift Template |
| PCD | Gen 4 (DPPt/HGSS) | Variable | Full Wonder Card with PGT data |
| PGF | Gen 5 (BW/B2W2) | 204 bytes | Wonder Card format |
| WC6 | Gen 6 (XY/ORAS) | 264 bytes | Wonder Card format |
| WC7 | Gen 7 (SM/USUM) | 264 bytes | Wonder Card format |
| WB7 | Gen 7 (LGPE) | 784 bytes | Wonder Card format for Let's Go |
| WC8 | Gen 8 (SwSh) | 720 bytes | Wonder Card format |
| WB8 | Gen 8 (BDSP) | 732 bytes | Wonder Card format for Brilliant Diamond/Shining Pearl |
| WA8 | Gen 8 (PLA) | 712 bytes | Wonder Card format for Legends: Arceus |
| WC9 | Gen 9 (SV) | 712 bytes | Wonder Card format |

Each format implements interfaces like `ILangNick`, `INature`, `IRelearn`, etc., depending on the features supported by that generation.

```mermaid
classDiagram
    class MysteryGift {
        <<abstract>>
        +byte Generation
        +EntityContext Context
        +bool FatefulEncounter
        +bool GiftUsed
        +ConvertToPKM()
    }
    
    class DataMysteryGift {
        <<abstract>>
        +byte[] Data
        +int CardID
        +string CardTitle
        +Write()
    }
    
    MysteryGift <|-- DataMysteryGift
    DataMysteryGift <|-- PGT
    DataMysteryGift <|-- PCD
    DataMysteryGift <|-- PGF
    DataMysteryGift <|-- WC6
    DataMysteryGift <|-- WC7
    DataMysteryGift <|-- WB7
    DataMysteryGift <|-- WC8
    DataMysteryGift <|-- WB8
    DataMysteryGift <|-- WA8
    DataMysteryGift <|-- WC9
    
    class PGT {
        +GiftType4 GiftType
        +ConvertToPKM()
    }
    
    class WC8 {
        +GiftType CardType
        +bool CanGigantamax
        +byte DynamaxLevel
        +ShinyType8 PIDType
        +ConvertToPKM()
    }
```

Sources: [PKHeX.Core/MysteryGifts/MysteryGift.cs:9-39](), [PKHeX.Core/MysteryGifts/WC8.cs:10-26](), [PKHeX.Core/MysteryGifts/PGT.cs:10-17]()

### Mystery Gift Database

The Mystery Gift Database provides a comprehensive collection of official Mystery Gift events from different Pokémon games. Users can browse, search, filter, and import these gifts into their save files.

```mermaid
flowchart TD
    Database["Mystery Gift Database"] -->|"Open (Menu_MysteryDB_Click)"| MysteryGiftDB["SAV_MysteryGiftDB"]
    MysteryGiftDB -->|"Load"| EncounterEvent["EncounterEvent.GetAllEvents()"]
    MysteryGiftDB -->|"Filter"| Filter["Filter by Species/Held Item/Moves/Shiny"]
    MysteryGiftDB -->|"Import"| SaveFile["Import to SAV"]
    MysteryGiftDB -->|"Export"| FileSystem["Export to file system"]
    MysteryGiftDB -->|"View"| PKMEditor["Load in PKM Editor"]
```

The Mystery Gift Database interface allows users to:

1. View all available Mystery Gift events
2. Filter by generation, species, held item, moves, shiny status, etc.
3. Import selected gifts directly into their save file
4. Export gifts to files for sharing
5. View and edit gift data in the PKM Editor

Sources: [PKHeX.WinForms/Subforms/SAV_MysteryGiftDB.cs:21-108](), [PKHeX.WinForms/MainWindow/Main.cs:390-394]()

### Wonder Card Viewer/Editor

The Wonder Card Viewer/Editor allows users to view and manage Mystery Gifts within their save files. It provides a visual interface to see all gifts in a save file, mark them as used/unused, and import/export them.

```mermaid
flowchart TD
    SAV["Save File"] -->|"Contains"| WCStorage["IMysteryGiftStorage"]
    Main -->|"Open Wonder Card Editor"| WCEditor["SAV_Wondercard"]
    WCEditor -->|"Load"| WCStorage
    WCEditor -->|"Export"| FileSystem["File System"]
    WCEditor -->|"Import"| FileSystem
    WCEditor -->|"Edit"| WCStorage
    WCEditor -->|"View as PKM"| PKMEditor["PKM Editor"]
```

Users can:
1. View all Mystery Gifts in their save file
2. Mark gifts as used or unused
3. Import new gifts from files
4. Export gifts to files
5. View the Pokémon data for gift Pokémon

Sources: [PKHeX.WinForms/Subforms/Save Editors/SAV_Wondercard.cs:17-73]()

## Pokémon Database

The Pokémon Database feature allows users to manage, search, and organize large collections of Pokémon across multiple save files and external storage.

### Database Structure

The database system scans directories to find Pokémon data, both from PKM files and from various save files.

```mermaid
flowchart TD
    Main -->|"MainMenuDatabase()"| Database["SAV_Database"]
    Database -->|"LoadDatabase()"| Scan["Scan Directories"]
    Scan -->|"SlotInfoLoader.AddFromLocalFile()"| PKMFiles["PKM Files"]
    Scan -->|"SlotInfoLoader.AddFromSaveFile()"| SaveFiles["Save Files"]
    Scan -->|"Store"| RawDB["RawDB (List<SlotCache>)"]
    Database -->|"SearchDatabase()"| Filter["Apply Filters"]
    Filter -->|"Results"| Display["Display in Grid"]
    Display -->|"Select"| View["View in PKM Editor"]
    Display -->|"Export"| Export["Export to Files"]
    Display -->|"Import"| Import["Import to SAV"]
```

The database loads Pokémon from:
1. The current save file
2. PKM files in the database directory
3. Backup save files
4. Additional configured directories

Sources: [PKHeX.WinForms/Subforms/SAV_Database.cs:377-482](), [PKHeX.WinForms/MainWindow/Main.cs:360-367]()

### Search and Filter Capabilities

The database provides extensive search and filtering capabilities:

| Filter Type | Description |
|-------------|-------------|
| Format | Filter by PKM format/generation |
| Species | Filter by Pokémon species |
| Held Item | Filter by held item |
| Move | Filter by moves known |
| Shiny | Filter by shiny status |
| Egg | Filter by egg status |
| Legality | Filter by legal/illegal status |
| Origin | Filter by game of origin |
| Advanced | Filter using custom instruction sets |

Advanced filtering enables complex queries using the instruction-building system, which can search for specific values in any property of a Pokémon.

```mermaid
flowchart TD
    SearchButton["B_Search_Click()"] -->|"Get Search Settings"| SearchSettings["SearchSettings Object"]
    SearchSettings -->|"Apply Filters"| RawDB["Raw Database"]
    SearchSettings -->|"Format Filter"| FormatFilter["Generation/Format Filter"]
    SearchSettings -->|"Species Filter"| SpeciesFilter["Species Filter"]
    SearchSettings -->|"Item Filter"| ItemFilter["Held Item Filter"]
    SearchSettings -->|"Move Filter"| MoveFilter["Move Filter"]
    SearchSettings -->|"Flag Filter"| FlagFilter["Shiny/Egg Flags"]
    SearchSettings -->|"Instruction Filter"| InstructionFilter["BatchInstructions Filter"]
    RawDB -->|"Filter Results"| Results["Filtered Results"]
    Results -->|"Display"| GridView["Grid View Display"]
```

Sources: [PKHeX.WinForms/Subforms/SAV_Database.cs:527-603]()

## Encounter Database

The Encounter Database provides a comprehensive listing of all possible ways to obtain Pokémon across the games. This feature is useful for finding legal ways to obtain specific Pokémon with certain characteristics.

### Encounter Data System

```mermaid
flowchart TD
    Main -->|"Menu_EncDatabase_Click()"| EncDB["SAV_Encounters"]
    EncDB -->|"SearchDatabase()"| EncounterFinder["Encounter Finder"]
    EncounterFinder -->|"Get All Species/Form Encounters"| AllEncounters["All Legal Encounters"]
    AllEncounters -->|"Filter"| FilteredResults["Filtered Results"]
    EncDB -->|"Species Filter"| FilteredResults
    EncDB -->|"Move Filter"| FilteredResults
    EncDB -->|"Version Filter"| FilteredResults
    EncDB -->|"Type Filter"| FilteredResults
    EncDB -->|"Shiny/Egg Filter"| FilteredResults
    EncDB -->|"Instruction Filter"| FilteredResults
    FilteredResults -->|"Display"| GridView["Grid View Display"]
    GridView -->|"Click"| ConvertPKM["Convert to PKM"]
    ConvertPKM -->|"Load"| PKMEditor["PKM Editor"]
```

The Encounter Database shows all possible encounters for a given set of criteria and allows converting them directly to Pokémon data that can be edited or saved.

Sources: [PKHeX.WinForms/Subforms/SAV_Encounters.cs:18-106](), [PKHeX.WinForms/MainWindow/Main.cs:370-387]()

## Batch Editor

The Batch Editor enables automated editing of multiple Pokémon at once using text-based instructions. This powerful feature helps with repetitive editing tasks and mass modifications.

### Instruction Building System

```mermaid
flowchart TD
    Main -->|"MainMenuBatchEditor()"| BatchEditor["Batch Editor"]
    BatchEditor -->|"Create Instruction"| Builder["EntityInstructionBuilder"]
    Builder -->|"Add Instruction"| InstructionText["Instruction Text Area"]
    BatchEditor -->|"B_Go_Click()"| RunEdit["Run Batch Edit"]
    RunEdit -->|"Process Instructions"| StringInstructionSet["StringInstructionSet.GetBatchSets()"]
    StringInstructionSet -->|"Apply to PKM"| PKMCollection["Pokémon Collection"]
    
    subgraph "Batch Instruction Types"
        PropertySet["Set Property Value"]
        PropertyFilter["Filter by Property"]
        PropertyRandomize["Randomize Property"]
        PropertyShuffle["Shuffle Property"]
    end
```

Instructions are typically formatted as:
```
PROPERTY_NAME = VALUE
```

For filtering, instructions are formatted as:
```
PROPERTY_NAME == VALUE
```

Examples:
```
Species = 25        // Set Species to Pikachu
OT_Name = Trainer   // Set OT Name to "Trainer"
Nature == Timid     // Filter for Timid nature only
IV_HP = 31          // Set HP IV to 31
```

Sources: [PKHeX.WinForms/Subforms/PKM Editors/BatchEditor.cs:22-77](), [PKHeX.WinForms/MainWindow/Main.cs:496-501]()

## Folder Management

The Folder Management system provides quick access to various save file locations and helps organize and navigate between different save files.

```mermaid
flowchart TD
    Main -->|"MainMenuFolder()"| FolderList["SAV_FolderList"]
    FolderList -->|"GetPathList()"| Paths["Named Folder Paths"]
    Paths -->|"AddButton()"| Buttons["Custom Folder Buttons"]
    FolderList -->|"GetSaveFiles()"| Scanner["Save File Scanner"]
    Scanner -->|"Populate"| Recent["Recent Saves List"]
    Scanner -->|"Populate"| Backup["Backup Saves List"]
    Recent -->|"OpenSaveFile()"| SAVLoad["Load Save File"]
    Backup -->|"OpenSaveFile()"| SAVLoad
    Buttons -->|"Open Folder"| Explorer["File Explorer"]
```

The folder manager provides:
1. Quick access to common save file locations (3DS, Switch, etc.)
2. Recently loaded save files
3. Backup save files generated by PKHeX
4. Custom configured backup locations

Sources: [PKHeX.WinForms/Subforms/SAV_FolderList.cs:16-85](), [PKHeX.WinForms/MainWindow/Main.cs:511-516]()

## Plugin System

PKHeX includes a plugin system that allows third-party developers to extend its functionality with additional features.

```mermaid
flowchart TD
    Main -->|"FormLoadPlugins()"| PluginLoader["PluginLoader.LoadPlugins()"]
    PluginLoader -->|"Load"| PluginFiles["Plugin DLLs"]
    PluginFiles -->|"Initialize"| Plugins["IPlugin Instances"]
    Plugins -->|"Add to"| PluginList["Main.Plugins List"]
    Main -->|"Call on Events"| NotifyPlugins["Notify Plugins of Events"]
    OpenFile -->|"Check Plugins"| TryLoadFile["Plugins.TryLoadFile()"]
```

Plugins can:
1. Add new menu items to the main interface
2. Process files in custom ways
3. Add new functionality to PKHeX
4. Respond to events like save file loading

The plugin system is configured in settings and can be adjusted to control how plugins are loaded.

Sources: [PKHeX.WinForms/MainWindow/Main.cs:265-297](), [PKHeX.WinForms/Properties/PKHeXSettings.cs:142-143]()

## Settings System

PKHeX includes a comprehensive settings system that allows users to customize various aspects of the application's behavior.

```mermaid
flowchart TD
    Settings["PKHeXSettings"] -->|"Contains"| StartupSettings["Startup Settings"]
    Settings -->|"Contains"| BackupSettings["Backup Settings"]
    Settings -->|"Contains"| LegalitySettings["Legality Settings"]
    Settings -->|"Contains"| ConverterSettings["Converter Settings"]
    Settings -->|"Contains"| DisplaySettings["Display Settings"]
    Settings -->|"Contains"| SpriteSettings["Sprite Settings"]
    Settings -->|"Contains"| EntityDbSettings["Entity Database Settings"]
    Settings -->|"Contains"| EncounterDbSettings["Encounter Database Settings"]
    Settings -->|"Contains"| MysteryDbSettings["Mystery Gift Database Settings"]
    
    Main -->|"GetSettings()"| LoadSettings["Load Settings from JSON"]
    Main -->|"SaveSettings()"| SaveSettings["Save Settings to JSON"]
    Main -->|"ReloadProgramSettings()"| ApplySettings["Apply Settings to Components"]
```

The settings system is managed through JSON serialization and provides a wide range of options for customizing PKHeX's behavior and appearance.

Sources: [PKHeX.WinForms/Properties/PKHeXSettings.cs:20-105](), [PKHeX.WinForms/MainWindow/Main.cs:431-463]()

## Integration System

The special features in PKHeX are integrated with the main application through a system of menu items, events, and shared data structures. This integration allows seamless switching between different functionality.

```mermaid
flowchart TD
    Main["Main Window"] -->|"Contains"| MenuStrip["Menu Strip"]
    MenuStrip -->|"Contains"| ToolsMenu["Tools Menu"]
    
    ToolsMenu -->|"Database"| SAV_Database["Pokémon Database"]
    ToolsMenu -->|"Encounters"| SAV_Encounters["Encounter Database"]
    ToolsMenu -->|"MysteryGifts"| SAV_MysteryGiftDB["Mystery Gift Database"]
    ToolsMenu -->|"BatchEditor"| BatchEditor["Batch Editor"]
    ToolsMenu -->|"SaveFolder"| SAV_FolderList["Folder Manager"]
    
    Main -->|"Shared"| PKM_Editor["PKM Editor"]
    Main -->|"Shared"| SAV_Editor["SAV Editor"]
    
    SAV_Database -->|"Uses"| PKM_Editor
    SAV_Encounters -->|"Uses"| PKM_Editor
    SAV_MysteryGiftDB -->|"Uses"| PKM_Editor
    BatchEditor -->|"Uses"| PKM_Editor
    
    SAV_Database -->|"Uses"| SAV_Editor
    SAV_Encounters -->|"Uses"| SAV_Editor
    SAV_MysteryGiftDB -->|"Uses"| SAV_Editor
    BatchEditor -->|"Uses"| SAV_Editor
```

All special features share access to the main PKM Editor and SAV Editor components, allowing them to work together coherently. For example, a Pokémon selected in the database can be loaded into the editor, modified, and then saved back to the database or to the save file.

Sources: [PKHeX.WinForms/MainWindow/Main.cs:360-516]()

---

