<!-- source: DeepWiki mcp.deepwiki.com · repo nesrak1/UABEA · page 5 Plugin System · fetched 2026-11-16 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AudioClipPlugin/Program.cs](AudioClipPlugin/Program.cs)
- [FontPlugin/Program.cs](FontPlugin/Program.cs)
- [TextAssetPlugin/Program.cs](TextAssetPlugin/Program.cs)
- [TextAssetPlugin/TextAssetPlugin.csproj](TextAssetPlugin/TextAssetPlugin.csproj)
- [TexturePlugin/Program.cs](TexturePlugin/Program.cs)
- [TexturePlugin/Texture2DSwitchDeswizzler.cs](TexturePlugin/Texture2DSwitchDeswizzler.cs)
- [TexturePlugin/TextureImportExport.cs](TexturePlugin/TextureImportExport.cs)
- [TexturePlugin/TexturePlugin.csproj](TexturePlugin/TexturePlugin.csproj)
- [TexturePluginPreview/TexturePluginPreview.csproj](TexturePluginPreview/TexturePluginPreview.csproj)
- [UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs](UABEAvalonia/Forms/GameObjectViewWindow.axaml.cs)
- [UABEAvalonia/Forms/PluginWindow.axaml](UABEAvalonia/Forms/PluginWindow.axaml)
- [UABEAvalonia/UABEAvalonia.csproj](UABEAvalonia/UABEAvalonia.csproj)

</details>



The Plugin System is a core component of UABEA (Unity Asset Bundle Extractor Avalonia) that provides an extensible architecture for handling different types of Unity assets. This system allows specialized functionality for importing, exporting, and editing various asset types without modifying the main application codebase.

The plugin architecture uses a standardized interface that allows developers to create plugins that seamlessly integrate with UABEA. Each plugin declares what types of assets it can handle and what operations it can perform on them.

## Architecture Overview

The plugin system is built around a set of interfaces and classes that define how plugins are registered, discovered, and executed.

```mermaid
classDiagram
    class UABEAPlugin {
        +PluginInfo Init()
    }
    class PluginInfo {
        +string name
        +List~UABEAPluginOption~ options
    }
    class UABEAPluginOption {
        +bool SelectionValidForPlugin(AssetsManager, UABEAPluginAction, List~AssetContainer~, out string)
        +Task~bool~ ExecutePlugin(Window, AssetWorkspace, List~AssetContainer~)
    }
    class AssetWorkspace {
        +AddReplacer()
        +GetBaseField()
    }
    
    UABEAPlugin --> PluginInfo : returns
    PluginInfo *-- UABEAPluginOption : contains
    UABEAPluginOption ..> AssetWorkspace : uses
```

Sources: [TexturePlugin/Program.cs:14-33](), [TextAssetPlugin/Program.cs:239-251](), [AudioClipPlugin/Program.cs:280-291](), [FontPlugin/Program.cs:239-251]()

### Core Components

1. **UABEAPlugin Interface** - Base interface that all plugins must implement
2. **PluginInfo** - Contains metadata about the plugin and its available options
3. **UABEAPluginOption** - Represents a specific action a plugin can perform (import, export, etc.)
4. **Plugin Registry** - Manages the loading and registration of plugins

### Plugin Loading Process

```mermaid
sequenceDiagram
    participant App as "UABEA Application"
    participant Loader as "Plugin Loader"
    participant PluginDir as "plugins/ Directory"
    participant Plugin as "Plugin DLL"
    participant Registry as "Plugin Registry"
    
    App->>Loader: Start application
    Loader->>PluginDir: Scan for .dll files
    PluginDir-->>Loader: List of plugin DLLs
    loop For each plugin DLL
        Loader->>Plugin: Load assembly
        Loader->>Plugin: Find UABEAPlugin implementations
        Plugin-->>Loader: Return plugin instances
        Loader->>Plugin: Call Init() method
        Plugin-->>Loader: Return PluginInfo
        Loader->>Registry: Register plugin and options
    end
    App->>Registry: Query available plugins
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-86](), [TexturePlugin/TexturePlugin.csproj:99-112](), [TextAssetPlugin/TextAssetPlugin.csproj:31-38]()

## Plugin Interface

All plugins must implement the `UABEAPlugin` interface, which contains a single method:

```csharp
public interface UABEAPlugin
{
    PluginInfo Init();
}
```

The `Init()` method returns a `PluginInfo` object that contains the plugin's name and a list of options (functionality) it provides:

```csharp
public class PluginInfo
{
    public string name;
    public List<UABEAPluginOption> options;
}
```

Each option represents a specific action the plugin can perform, such as importing or exporting a particular asset type.

Sources: [TexturePlugin/Program.cs:16-32](), [TextAssetPlugin/Program.cs:239-251](), [AudioClipPlugin/Program.cs:280-291](), [FontPlugin/Program.cs:239-251]()

## Plugin Options

Plugin options are implemented as classes that inherit from `UABEAPluginOption`. Each option must implement two key methods:

1. **SelectionValidForPlugin** - Determines whether the option can be applied to the selected assets
2. **ExecutePlugin** - Performs the action on the selected assets

```mermaid
flowchart TD
    subgraph "Option Registration"
        A["Plugin.Init()"] --> B["Create PluginInfo"]
        B --> C["Add UABEAPluginOption instances"]
        C --> D["Return PluginInfo"]
    end
    
    subgraph "Option Execution"
        E["User selects assets"] --> F["Check each option with SelectionValidForPlugin()"]
        F --> G["Display valid options to user"]
        G --> H["User selects option"]
        H --> I["Call ExecutePlugin() on selected option"]
        I --> J["Option performs import/export/edit"]
        J --> K["Changes returned to AssetWorkspace"]
    end
```

Sources: [TexturePlugin/Program.cs:20-31](), [TextAssetPlugin/Program.cs:27-131](), [TextAssetPlugin/Program.cs:134-236](), [AudioClipPlugin/Program.cs:30-277](), [FontPlugin/Program.cs:39-133](), [FontPlugin/Program.cs:136-236]()

### Option Selection Validation

The `SelectionValidForPlugin` method determines whether an option is valid for the current selection. It takes the following parameters:

- `AssetsManager` - The assets manager instance
- `UABEAPluginAction` - The action being performed (Import, Export, etc.)
- `List<AssetContainer>` - The list of selected assets
- `out string name` - The display name of the option

Example from TextAssetPlugin:

```csharp
public bool SelectionValidForPlugin(AssetsManager am, UABEAPluginAction action, 
    List<AssetContainer> selection, out string name)
{
    name = "Export .txt";

    if (action != UABEAPluginAction.Export)
        return false;

    foreach (AssetContainer cont in selection)
    {
        if (cont.ClassId != (int)AssetClassID.TextAsset)
            return false;
    }
    return true;
}
```

Sources: [TextAssetPlugin/Program.cs:136-149](), [AudioClipPlugin/Program.cs:32-45](), [FontPlugin/Program.cs:138-151]()

### Option Execution

The `ExecutePlugin` method performs the actual work of the plugin option. It typically:

1. Handles both single and batch operations
2. Opens file dialogs for import/export
3. Reads or writes asset data
4. Updates the AssetWorkspace with any changes

Example structure from TextAssetPlugin:

```csharp
public async Task<bool> ExecutePlugin(Window win, AssetWorkspace workspace, 
    List<AssetContainer> selection)
{
    if (selection.Count > 1)
        return await BatchExport(win, workspace, selection);
    else
        return await SingleExport(win, workspace, selection);
}
```

Sources: [TextAssetPlugin/Program.cs:151-157](), [AudioClipPlugin/Program.cs:47-53](), [FontPlugin/Program.cs:153-159]()

## Built-in Plugins

UABEA includes several built-in plugins for common asset types:

| Plugin | Asset Type | Functionality |
|--------|------------|---------------|
| TexturePlugin | Texture2D | Import, Export, Edit textures |
| TextAssetPlugin | TextAsset | Import, Export text files |
| AudioClipPlugin | AudioClip | Export audio files |
| FontPlugin | Font | Import, Export font files |

### TexturePlugin

The TexturePlugin provides functionality for importing, exporting, and editing texture assets. It handles various texture formats and includes specialized code for Switch texture swizzling/deswizzling.

```mermaid
flowchart TD
    subgraph "TexturePlugin Structure"
        TP["TexturePlugin"] --> TPI["ImportTextureOption"]
        TP --> TPE["ExportTextureOption"]
        TP --> TPD["EditTextureOption"]
        
        TPI --> TIE["TextureImportExport"]
        TPE --> TIE
        
        TIE --> TED["TextureEncoderDecoder"]
        TIE --> TSD["Texture2DSwitchDeswizzler"]
    end
```

Sources: [TexturePlugin/Program.cs:16-32](), [TexturePlugin/TextureImportExport.cs:1-173](), [TexturePlugin/Texture2DSwitchDeswizzler.cs:1-196]()

### TextAssetPlugin

The TextAssetPlugin handles importing and exporting text-based assets. It provides batch operations and detects container-specific extensions.

```mermaid
flowchart TD
    subgraph "TextAssetPlugin Structure"
        TAP["TextAssetPlugin"] --> TAI["ImportTextAssetOption"]
        TAP --> TAE["ExportTextAssetOption"]
        
        TAI --> TAH["TextAssetHelper"]
        TAE --> TAH
    end
```

Sources: [TextAssetPlugin/Program.cs:11-252]()

### AudioClipPlugin

The AudioClipPlugin provides functionality for exporting audio clips from Unity assets. It handles different audio formats and uses the Fmod5Sharp library for processing.

Sources: [AudioClipPlugin/Program.cs:14-292]()

### FontPlugin

The FontPlugin enables importing and exporting font assets. It supports TTF and OTF formats.

Sources: [FontPlugin/Program.cs:12-252]()

## Deployment and Integration

Plugins are deployed to the `plugins` directory in the UABEA application folder. The build system automatically copies plugins to this directory during build and publish operations.

```mermaid
flowchart LR
    subgraph "Plugin Deployment"
        Build["Build Plugin"] --> Copy["Copy to plugins/ directory"]
        Copy --> Load["UABEA loads on startup"]
    end
```

Sources: [UABEAvalonia/UABEAvalonia.csproj:79-93](), [TexturePlugin/TexturePlugin.csproj:99-128](), [TextAssetPlugin/TextAssetPlugin.csproj:31-48]()

The project build process includes targets that handle plugin deployment:

1. `UABEAAfterBuild` - Creates the `plugins` directory and copies plugins during development builds
2. `UABEAAfterPublish` - Creates the `plugins` directory and copies plugins during publishing
3. `CopyLibrariesBuild` and `CopyLibrariesPublish` - Plugin-specific targets that copy the plugin DLLs

## Creating Custom Plugins

To create a custom plugin for UABEA:

1. Create a new .NET library project
2. Reference the UABEA project and required libraries
3. Implement the `UABEAPlugin` interface
4. Create one or more classes that inherit from `UABEAPluginOption`
5. Return these options from the `Init()` method
6. Build and copy the DLL to the `plugins` directory

### Example Plugin Structure

```csharp
public class MyPlugin : UABEAPlugin
{
    public PluginInfo Init()
    {
        PluginInfo info = new PluginInfo()
        {
            name = "My Custom Plugin",
            options = new List<UABEAPluginOption>
            {
                new MyImportOption(),
                new MyExportOption()
            }
        };
        return info;
    }
}

public class MyImportOption : UABEAPluginOption
{
    public bool SelectionValidForPlugin(AssetsManager am, UABEAPluginAction action, 
        List<AssetContainer> selection, out string name)
    {
        name = "Import My Asset";
        // Implementation
    }
    
    public async Task<bool> ExecutePlugin(Window win, AssetWorkspace workspace, 
        List<AssetContainer> selection)
    {
        // Implementation
    }
}
```

For more details on the architecture of UABEA and how the plugin system fits into the larger application structure, see [Architecture](#2).

---

