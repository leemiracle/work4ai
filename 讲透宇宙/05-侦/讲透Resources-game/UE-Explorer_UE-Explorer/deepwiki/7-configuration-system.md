<!-- source: DeepWiki mcp.deepwiki.com · repo UE-Explorer/UE-Explorer · page 7 Configuration System · fetched 2026-11-16 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UE Explorer/App.config](UE Explorer/App.config)
- [UE Explorer/Program.cs](UE Explorer/Program.cs)
- [UE Explorer/Properties/Settings.Designer.cs](UE Explorer/Properties/Settings.Designer.cs)
- [UE Explorer/Properties/Settings.settings](UE Explorer/Properties/Settings.settings)
- [UE Explorer/UI/Tabs/UC_Options.Designer.cs](UE Explorer/UI/Tabs/UC_Options.Designer.cs)
- [UE Explorer/UI/Tabs/UC_Options.cs](UE Explorer/UI/Tabs/UC_Options.cs)
- [UE Explorer/UI/Tabs/UC_Options.nl.resx](UE Explorer/UI/Tabs/UC_Options.nl.resx)
- [UE Explorer/UI/Tabs/UC_Options.resx](UE Explorer/UI/Tabs/UC_Options.resx)

</details>



The Configuration System manages all user preferences, application settings, and persistent state in UE Explorer. This system handles three distinct configuration storage mechanisms: XML-serialized user preferences (`UEExplorerConfig.xml`), .NET application settings (`App.config` and `Settings.Default`), and Windows Registry entries for file associations. The system also provides a unified UI through `UC_Options` for editing most user-configurable settings.

For information about resource localization and string management, see [Resource Management and Localization](#10).

## Configuration Architecture

UE Explorer uses a multi-tiered configuration architecture with different scopes and persistence mechanisms:

```mermaid
graph TB
    subgraph "Configuration Sources"
        AppConfig["App.config<br/>Build-time Constants<br/>DPI Settings, Framework Version"]
        XMLSettings["UEExplorerConfig.xml<br/>XMLSettings Class<br/>User Preferences"]
        DotNetSettings["Settings.Default<br/>Auto-generated Properties<br/>Window State, UI Layout"]
        Registry["Windows Registry<br/>File Associations<br/>.upk, .u, .usx, etc."]
    end
    
    subgraph "Program.cs Entry Point"
        LoadConfig["LoadConfig()<br/>Line 165-223"]
        SaveConfig["SaveConfig()<br/>Line 275-285"]
        OptionsInstance["Program.Options<br/>XMLSettings Instance<br/>Line 163"]
    end
    
    subgraph "Runtime Configuration Objects"
        UnrealConfig["UELib.UnrealConfig<br/>Decompiler Settings<br/>Applied from XMLSettings"]
        SettingsDefault["Settings.Default<br/>Window Positions<br/>Splitter Distances"]
    end
    
    subgraph "User Interface"
        UCOptions["UC_Options<br/>Settings Editor Tab<br/>GroupBoxes per Category"]
    end
    
    XMLSettings -->|"Deserialize XML"| LoadConfig
    LoadConfig -->|"Creates Instance"| OptionsInstance
    OptionsInstance -->|"Applies To"| UnrealConfig
    
    AppConfig -.->|"Defines Schema"| DotNetSettings
    DotNetSettings -->|"Direct Access"| SettingsDefault
    
    UCOptions -->|"Reads From"| OptionsInstance
    UCOptions -->|"Reads From"| SettingsDefault
    UCOptions -->|"Modifies"| OptionsInstance
    SaveConfig -->|"Serializes to XML"| XMLSettings
    
    UCOptions -->|"Can Trigger"| Registry
```

**Configuration Source Summary**

| Configuration Source | Storage Location | Scope | Modified By | Format |
|---------------------|------------------|-------|-------------|--------|
| `App.config` | Application directory | Application-wide | Developer (build-time) | XML |
| `UEExplorerConfig.xml` | `%AppData%\...\UEExplorerConfig.xml` | User preferences | `UC_Options`, `Program` | XML Serialization |
| `Settings.Default` | User.config (auto-managed) | UI state | Window forms, controls | .NET Settings |
| Registry | `HKCR\UEExplorer.AnyUnrealFile` | File associations | `UC_Options` | Registry keys |

Sources: [UE Explorer/Program.cs:155-287](), [UE Explorer/App.config:1-69](), [UE Explorer/Properties/Settings.Designer.cs:1-159]()

## XMLSettings Class

The `XMLSettings` class is the primary configuration object, serialized to `UEExplorerConfig.xml`. It is accessed globally through `Program.Options`.

### Configuration Properties

**Decompiler Output Settings**
- `bSuppressComments` (bool): Hide decompilation comments like `// End:0x00`
- `PreBeginBracket` (string): Format string for opening bracket placement (e.g., `%NEWLINE%{0}`)
- `PreEndBracket` (string): Format string for closing bracket placement
- `Indention` (int): Number of spaces per indentation level

**Package Initialization Flags**
- `InitFlags` (UnrealPackage.InitFlags enum): Controls package loading behavior
  - `Deserialize`: Whether to deserialize object properties
  - `Link`: Whether to link (connect) object references
  - `RegisterClasses`: Whether to register class definitions

**Native Table Configuration**
- `NTLPath` (string): Name of the Native Table List file to use (e.g., "UT3")
- Native tables map bytecode function indices to actual function names

**Version Override Settings**
- `bForceVersion` (bool): Enable forced package version
- `Version` (ushort): Package version to simulate (0-65535)
- `bForceLicenseeMode` (bool): Enable forced licensee mode
- `LicenseeMode` (ushort): Licensee mode value to simulate

**Variable Type Definitions**
- `VariableTypes` (List<string>): Array property type mappings in format `"Package.Class.Property:PropertyType"`
  - Example: `"Engine.Actor.Skins:ObjectProperty"`
  - Used to correctly decompile dynamic array contents

**Third-Party Integration**
- `UEModelAppPath` (string): Path to UE Model Viewer executable for mesh/texture viewing

Sources: [UE Explorer/Program.cs:163-287](), [UE Explorer/UI/Tabs/UC_Options.cs:23-122]()

## Configuration Lifecycle

```mermaid
sequenceDiagram
    participant Startup as "Program.Main"
    participant LoadConfig as "Program.LoadConfig()"
    participant XML as "UEExplorerConfig.xml"
    participant Options as "Program.Options"
    participant UELibConfig as "UELib.UnrealConfig"
    participant UCOptions as "UC_Options Tab"
    
    Startup->>LoadConfig: Call at startup
    LoadConfig->>XML: Check File.Exists()
    alt File Exists
        LoadConfig->>XML: XmlSerializer.Deserialize()
        XML-->>LoadConfig: XMLSettings object
    else File Not Found
        LoadConfig->>LoadConfig: new XMLSettings()
        LoadConfig->>XML: SaveConfig() - create default
    end
    
    LoadConfig->>Options: Assign to Program.Options
    LoadConfig->>UELibConfig: Apply settings
    Note over UELibConfig: UnrealConfig.SuppressComments<br/>UnrealConfig.PreBeginBracket<br/>UnrealConfig.Indention
    LoadConfig->>UELibConfig: CopyVariableTypes()
    
    UCOptions->>Options: Read for display
    UCOptions->>UCOptions: User edits settings
    UCOptions->>Options: Button_Save_Click()
    UCOptions->>XML: Program.SaveConfig()
    UCOptions->>UELibConfig: Re-apply settings
```

### Load Sequence

[UE Explorer/Program.cs:165-223]()

1. **Deserialization**: `LoadConfig()` attempts to deserialize `UEExplorerConfig.xml` using `XmlSerializer`
2. **Default Creation**: If file doesn't exist or deserialization fails, a new `XMLSettings()` instance is created and saved
3. **UELib Application**: Settings are immediately applied to `UnrealConfig` static properties:
   - `UnrealConfig.SuppressComments = Options.bSuppressComments`
   - `UnrealConfig.PreBeginBracket = ParseFormatOption(Options.PreBeginBracket)`
   - `UnrealConfig.PreEndBracket = ParseFormatOption(Options.PreEndBracket)`
   - `UnrealConfig.Indention = ParseIndention(Options.Indention)`
4. **Variable Types**: `CopyVariableTypes()` transfers custom array type definitions to `UnrealConfig.VariableTypes` dictionary

### Save Sequence

[UE Explorer/Program.cs:275-285]()

1. `UC_Options` collects modified values from UI controls
2. Updates `Program.Options` properties
3. Calls `Program.SaveConfig()` which serializes to XML using `XmlTextWriter`
4. Re-applies settings to `UnrealConfig` to take effect immediately

Sources: [UE Explorer/Program.cs:165-285](), [UE Explorer/UI/Tabs/UC_Options.cs:73-122]()

## .NET Settings (Settings.Default)

The `Settings.Default` object manages UI state that persists automatically through .NET's configuration system. These settings are defined in `Settings.settings` and auto-generated in `Settings.Designer.cs`.

### Properties

**Main Window State**
- `WindowLocation` (Point): Main window screen position
- `WindowSize` (Size): Main window dimensions
- `WindowState` (FormWindowState): Maximized, Normal, or Minimized

**Hex Viewer Window State**
- `HexViewerLocation` (Point): Hex viewer dialog screen position
- `HexViewerSize` (Size): Hex viewer dialog dimensions
- `HexViewerState` (FormWindowState): Window state
- `HexViewer_ViewASCII` (bool): Whether ASCII column is visible
- `HexViewer_ViewByte` (bool): Whether byte column is visible

**Splitter Positions**
- `PackageExplorer_SplitterDistance` (int): Package explorer's SplitContainer position
- `HexViewer_SplitterDistance` (int): Hex viewer's SplitContainer position
- `HexPanel_SplitterDistance` (int): Hex panel's SplitContainer position

### Usage Pattern

.NET Settings are accessed directly without explicit load/save calls:

```csharp
// Reading
int distance = Settings.Default.PackageExplorer_SplitterDistance;

// Writing
Settings.Default.WindowSize = this.Size;
Settings.Default.Save(); // Optional - auto-saved on clean exit
```

Sources: [UE Explorer/Properties/Settings.Designer.cs:1-159](), [UE Explorer/Properties/Settings.settings:1-39](), [UE Explorer/App.config:1-69]()

## UC_Options User Interface

`UC_Options` is a UserControl-based tab that provides the primary configuration editing interface. It organizes settings into logical GroupBoxes.

```mermaid
graph TB
    UCOptions["UC_Options<br/>UserControl_Tab"]
    
    subgraph "GroupBox Categories"
        GB1["groupBox2<br/>Package Deserialization"]
        GB2["groupBox1<br/>Package Initialization"]
        GB3["groupBox3<br/>Decompiler Output"]
        GB4["groupBox4<br/>Third-Party Integration"]
        GB5["groupBox5<br/>Array Type Definitions"]
    end
    
    subgraph "Package Deserialization Controls"
        NTLCombo["ComboBox_NativeTable<br/>Native Table Selection"]
        VersionCheck["CheckBox_Version<br/>Force Version Override"]
        VersionNum["NumericUpDown_Version"]
        LicenseeCheck["CheckBox_LicenseeMode<br/>Force Licensee Mode"]
        LicenseeNum["NumericUpDown_LicenseeMode"]
    end
    
    subgraph "Decompiler Output Controls"
        SuppressCheck["SuppressComments<br/>CheckBox"]
        PreBeginText["PreBeginBracket<br/>TextBox"]
        PreEndText["PreEndBracket<br/>TextBox"]
        IndentNum["IndentionNumeric<br/>NumericUpDown"]
        Preview["BracketPreview<br/>RichTextBox"]
    end
    
    subgraph "Array Types Controls"
        TypeTree["VariableTypesTree<br/>TreeView"]
        TypeGroup["VariableTypeGroup<br/>TextBox"]
        TypeCombo["VariableType<br/>ComboBox"]
        AddBtn["NewArrayType<br/>Button"]
        DelBtn["DeleteArrayType<br/>Button"]
    end
    
    UCOptions --> GB1
    UCOptions --> GB2
    UCOptions --> GB3
    UCOptions --> GB4
    UCOptions --> GB5
    
    GB1 --> NTLCombo
    GB1 --> VersionCheck
    GB1 --> VersionNum
    GB1 --> LicenseeCheck
    GB1 --> LicenseeNum
    
    GB3 --> SuppressCheck
    GB3 --> PreBeginText
    GB3 --> PreEndText
    GB3 --> IndentNum
    GB3 --> Preview
    
    GB5 --> TypeTree
    GB5 --> TypeGroup
    GB5 --> TypeCombo
    GB5 --> AddBtn
    GB5 --> DelBtn
```

### Form Initialization

[UE Explorer/UI/Tabs/UC_Options.cs:21-65]()

When `UC_Options_Load` is called:

1. **Load Current Settings**: Calls `Program.LoadConfig()` to refresh from disk
2. **Populate Native Tables**: Scans `Native Tables\*.NTL` files and populates `ComboBox_NativeTable`
3. **Set Control Values**: Transfers `Program.Options` properties to UI controls
4. **Initialize Variable Types Tree**: Populates `VariableTypesTree` with existing type definitions
5. **Attach Event Handlers**: Connects bracket preview update handlers

### Save Operation

[UE Explorer/UI/Tabs/UC_Options.cs:73-122]()

The `Button_Save_Click` handler:

1. Reads all control values
2. Updates `Program.Options` properties
3. Reconstructs `InitFlags` enum based on checkboxes
4. Clears and rebuilds `VariableTypes` list from tree nodes
5. Calls `Program.SaveConfig()` to persist to XML
6. Re-applies settings to `UnrealConfig` via `CopyVariableTypes()`
7. Shows success message dialog

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:1-253](), [UE Explorer/UI/Tabs/UC_Options.Designer.cs:1-430]()

## Format Parsing Functions

The configuration system includes utility functions to transform user-editable format strings into runtime-usable formats.

### ParseFormatOption

[UE Explorer/Program.cs:270-273]()

Converts user-friendly format placeholders to actual control sequences:
- `%NEWLINE%` → `\r\n` (carriage return + line feed)
- `%TABS%` → `{0}` (string format placeholder for tab indentation)

Used for `PreBeginBracket` and `PreEndBracket` settings.

### ParseIndention

[UE Explorer/Program.cs:265-268]()

Converts an integer (number of spaces) into a string of spaces:

```csharp
internal static string ParseIndention(int indentionCount)
{
    return String.Empty.PadLeft(indentionCount, ' ');
}
```

### ParseVariable

[UE Explorer/Program.cs:225-248]()

Parses array type definition strings in format `"Package.Class.Property:PropertyType"`:

1. Splits on `:` delimiter
2. Extracts property name from group path
3. Parses `PropertyType` enum from type string
4. Returns tuple: `(propertyName, fullGroup, propertyType)`

Sources: [UE Explorer/Program.cs:225-273]()

## Variable Types System

Variable Types is a specialized configuration subsystem that allows users to override default array property type inference during decompilation.

### Problem Statement

UnrealScript bytecode does not always preserve complete type information for dynamic array elements. When decompiling properties like `var array<Actor> Skins;`, the decompiler needs to know that `Skins` contains `ObjectProperty` elements, not generic data.

### Solution: Type Override Registry

[UE Explorer/Program.cs:193-219]()

`XMLSettings.VariableTypes` maintains a list of property paths with explicit type annotations:

```
Engine.Actor.Skins:ObjectProperty
Engine.SkeletalMeshComponent.AnimSets:ObjectProperty
Engine.SequenceOp.InputLinks:StructProperty
Core.Object.RawDistribution.LookupTable:FloatProperty
```

### Runtime Application

[UE Explorer/Program.cs:250-263]()

`CopyVariableTypes()` transforms the string list into `UnrealConfig.VariableTypes` dictionary:

```csharp
Dictionary<string, Tuple<string, PropertyType>>
// Key: Property name (e.g., "Skins")
// Value: (Full group path, Property type)
```

The decompiler queries this dictionary when encountering array properties to determine correct element types.

### UI Management

[UE Explorer/UI/Tabs/UC_Options.cs:150-199]()

`UC_Options` provides a TreeView-based editor:
- **TreeView**: Displays all type definitions
- **Properties Panel**: Shows/edits selected definition's group and type
- **Add/Delete Buttons**: Manage definition list
- **Type ComboBox**: Populated with all `PropertyType` enum values except `StructOffset`

Sources: [UE Explorer/Program.cs:193-263](), [UE Explorer/UI/Tabs/UC_Options.cs:46-199]()

## Native Tables Configuration

Native Table Lists (NTL files) are critical for correct UnrealScript decompilation. They map bytecode function indices to native function names.

### NTL Path Setting

[UE Explorer/UI/Tabs/UC_Options.cs:27-32](), [UE Explorer/UI/Tabs/UC_Options.cs:67-71]()

1. **Discovery**: `GetNativeTables()` scans `Native Tables\*.NTL` files in application directory
2. **UI Population**: File names (without extension) populate `ComboBox_NativeTable`
3. **Selection**: User selects game/engine version (e.g., "UT3", "XCOM2")
4. **Storage**: Selected name stored in `Program.Options.NTLPath`

### Impact on Decompilation

When UELib decompiles bytecode, it uses the configured NTL to resolve:
- Native function calls (e.g., index `0x0200` → `"Log"`)
- Native property operators
- Built-in function references

Incorrect NTL selection results in:
- Wrong function names in decompiled code
- Missing function declarations
- Incomprehensible output

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:27-32](), [UE Explorer/UI/Tabs/UC_Options.cs:67-71]()

## Registry Integration

UE Explorer can register itself as the default handler for Unreal Engine file extensions.

### Registry Structure

[UE Explorer/Program.cs:312-317]()

```
HKEY_CLASSES_ROOT\
  .upk\ -> "UEExplorer.AnyUnrealFile"
  .u\   -> "UEExplorer.AnyUnrealFile"
  .usx\ -> "UEExplorer.AnyUnrealFile"
  (etc.)
  
  UEExplorer.AnyUnrealFile\
    DefaultIcon\ -> "unrealfile.ico"
    shell\
      open in UE Explorer\
        command\ -> "\"C:\...\UE Explorer.exe\" \"%1\""
```

### Registration Functions

**AreFileTypesRegistered**

[UE Explorer/Program.cs:314-317]()

Checks if `HKCR\UEExplorer.AnyUnrealFile` key exists.

**ToggleRegisterFileTypes**

[UE Explorer/Program.cs:319-395]()

```mermaid
flowchart TD
    Start["ToggleRegisterFileTypes(undo)"]
    
    GetExts["Get extension list from<br/>UnrealExtensions.FormatUnrealExtensionsAsList()"]
    
    CheckUndo{"undo == true?"}
    
    Register["Register Mode"]
    Unregister["Unregister Mode"]
    
    CreateKeys["For each extension:<br/>Create/Update registry key"]
    SetHandler["Set default value to<br/>UEExplorer.AnyUnrealFile"]
    SetProperties["Call ToggleFileProperties()<br/>Set icon, shell command"]
    
    DeleteKeys["Delete UEExplorer.AnyUnrealFile<br/>key tree"]
    RemoveRefs["For each extension:<br/>Remove if referencing<br/>UEExplorer"]
    RestoreProps["Restore OldAssociation<br/>values"]
    
    Start --> GetExts
    GetExts --> CheckUndo
    CheckUndo -->|false| Register
    CheckUndo -->|true| Unregister
    
    Register --> CreateKeys
    CreateKeys --> SetHandler
    SetHandler --> SetProperties
    
    Unregister --> DeleteKeys
    DeleteKeys --> RemoveRefs
    RemoveRefs --> RestoreProps
```

**ToggleFileProperties**

[UE Explorer/Program.cs:397-452]()

Manages DefaultIcon and shell command entries:
- **Register**: Sets icon path, adds "open in UE Explorer" context menu
- **Unregister**: Restores original icon (from `OldAssociation` value), removes menu entries

Sources: [UE Explorer/Program.cs:310-454]()

## Bracket Preview System

The Options dialog includes a live preview of decompiler output formatting.

[UE Explorer/UI/Tabs/UC_Options.cs:216-241]()

### UpdateBracketPreview Implementation

```mermaid
sequenceDiagram
    participant User as "User Input"
    participant Controls as "PreBeginBracket<br/>PreEndBracket<br/>IndentionNumeric"
    participant Handler as "UpdateBracketPreview()"
    participant UConfig as "UnrealConfig<br/>(Temporarily)"
    participant Preview as "BracketPreview<br/>RichTextBox"
    
    User->>Controls: Edit format string
    Controls->>Handler: TextChanged event
    Handler->>UConfig: Save current values
    Handler->>UConfig: Apply preview values
    Handler->>UConfig: UDecompilingState.ResetTabs()
    Handler->>Handler: Generate sample code
    Note over Handler: function Preview()<br/>{<br/>  if( true )<br/>  {<br/>    [CODE]<br/>  }<br/>}
    Handler->>Preview: Set Text property
    Handler->>UConfig: Restore original values
```

The preview generates a sample function with nested brackets, demonstrating:
- Function declaration with begin bracket
- Nested if statement
- Multiple indentation levels
- Proper bracket placement

Sources: [UE Explorer/UI/Tabs/UC_Options.cs:61-64](), [UE Explorer/UI/Tabs/UC_Options.cs:201-241]()

## Configuration File Locations

### Primary Configuration Files

| File | Path | Purpose |
|------|------|---------|
| `UEExplorerConfig.xml` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\UEExplorerConfig.xml` | User preferences (XMLSettings) |
| `User.config` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\user.config` | .NET Settings (auto-managed) |
| `App.config` | Application directory | Build-time configuration |
| `Log.txt` | `%AppData%\Local\Eliot.vu\UE Explorer.exe_...\<version>\Log.txt` | Console output stream |

### Supporting Files

| File/Directory | Path | Purpose |
|----------------|------|---------|
| Native Tables | `<AppDir>\Native Tables\*.NTL` | Function name mappings |
| Templates | `<AppDir>\Config\Templates\*` | Code generation templates |

### Path Constants

[UE Explorer/Program.cs:157-161]()

```csharp
public static readonly string s_appDataDir = Application.UserAppDataPath;
private static readonly string s_settingsPath = Path.Combine(s_appDataDir, "UEExplorerConfig.xml");
private static readonly string s_appFilesDir = Application.StartupPath;
internal static readonly string s_templateDir = Path.Combine(s_appFilesDir, "Config", "Templates");
```

Sources: [UE Explorer/Program.cs:115-161]()

## Error Handling

### Configuration Load Failures

[UE Explorer/Program.cs:167-180]()

If `XmlSerializer.Deserialize()` throws an exception:
1. Error message written to `Console.Error`
2. New default `XMLSettings` instance created
3. Application continues with default settings
4. User can save corrected settings via `UC_Options`

### Missing Configuration File

[UE Explorer/Program.cs:183-186]()

If `UEExplorerConfig.xml` doesn't exist on first run:
1. `SaveConfig()` immediately called
2. Creates XML file with default values
3. Ensures consistent behavior for new installations

Sources: [UE Explorer/Program.cs:165-186]()

---

