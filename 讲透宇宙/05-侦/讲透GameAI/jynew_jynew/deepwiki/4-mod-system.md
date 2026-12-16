<!-- source: DeepWiki mcp.deepwiki.com · repo jynew/jynew · page 4 Mod System · fetched 2026-11-12 -->

# Mod System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- COMMUNITY_LICENSE_FOR_JYX2/COMMUNITY_LICENSE_FOR_JYX2.md
- COMMUNITY_LICENSE_FOR_JYX2/README.md
- LICENSE
- README.md
- jyx2/Assets/3D/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/3DScene/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/BuildSource/COMMUNITY_LICENSE_FOR_JYX2.md
- jyx2/Assets/BuildSource/head/54.png
- jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs
- jyx2/Assets/Mods/JYX2/BuildSource/RELEASE_NOTE.txt
- jyx2/Assets/Mods/JYX2/Maps/GameMaps/74_xiakedao.unity
- jyx2/Assets/Mods/JYX2/ModSetting.asset
- jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua
- jyx2/Assets/Mods/SAMPLE/ModSetting.asset
- jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset
- jyx2/Assets/Plugins/Android/AndroidManifest.xml
- jyx2/Assets/Plugins/Android/com.meta
- jyx2/Assets/Plugins/Android/com/unity3d.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player.meta
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java
- jyx2/Assets/Plugins/Android/com/unity3d/player/PrivacyActivity.java.meta
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab
- jyx2/Assets/Prefabs/Jyx2UI/MessageBox.prefab.meta
- jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab
- jyx2/Assets/Prefabs/LICENSE_FOR_JYX2.txt
- jyx2/Assets/Resources/RELEASE_NOTE_PLATFORM.txt
- jyx2/Assets/Scripts/MOD/MODRootConfig.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs
- jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs
- jyx2/Packages/manifest.json
- jyx2/Packages/packages-lock.json
- jyx2/ProjectSettings/PackageManagerSettings.asset
- jyx2/ProjectSettings/ProjectVersion.txt

</details>



The Mod System in Jyx2 (金庸群侠传3D重制版) provides a flexible framework for creating, managing, and using game modifications. In this project, all playable content is treated as a mod, including the base game itself. This approach allows for complete customization of game content while maintaining a consistent interface for loading and managing mods from various sources.

For information about creating your own mods, see the [MOD开发者手册](#) which contains detailed tutorials and examples.

## 1. Mod System Architecture

The Mod System is designed with a modular architecture that separates mod configuration, loading, and resource management.

```mermaid
graph TD
    subgraph "Mod System Overview"
        ModSystem["Mod System"] --> ModLoader["Mod Loader"]
        ModSystem --> ModRootConfig["Mod Root Config"]
        ModSystem --> ResLoader["Resource Loader"]
        
        ModLoader --> NativeLoader["Native Mod Loader"]
        ModLoader --> ManualLoader["Manual Installed Loader"]
        ModLoader --> SteamLoader["Steam Workshop Loader"]
        
        ModRootConfig --> ModSettings["Mod Settings"]
        
        ModPanelUI["Mod Panel UI"] --> AddModPanel["Add Mod Panel"]
        ModPanelUI --> ModLoader
        
        ResLoader --> AssetBundles["Asset Bundles"]
        ResLoader --> SceneLoader["Scene Loader"]
        
        RuntimeEnv["Runtime Environment"] --> ResLoader
        RuntimeEnv --> ModLoader
    end
```

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs, jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs

## 2. Mod Configuration (ModRootConfig)

Each mod requires a `ModSetting.asset` file that contains the mod's configuration. This ScriptableObject defines the mod's identity, behavior settings, and other essential properties.

```mermaid
classDiagram
    class MODRootConfig {
        +string ModId
        +bool IsNativeMod
        +string Desc
        +string Version
        +string ModName
        +string ModRootDir
        +string Author
        +string LuaFilePatten
        +int ModArchiveVersion
        +string PlayerName
        +List~string~ PreloadedLua
        +bool EnableSaveBigMapOnly
        +bool EnableKickTeammateBigMapOnly
        +bool AutoBattleOnly
        +float BattleTimeScale
        +bool ShowSkillNameInBattle
        +bool IsConsoleEnable
        +List~Difficulty~ ConsoleDisableDifficulty
        +bool IsPlayUseItemAnimation
        +List~StoryIdNameFix~ StoryIdNameFixes
        +Vector3 CameraOffsetNear
        +Vector3 CameraOffsetFar
        +GameModInfo CreateModInfo()
    }
```

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs, jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Mods/JYX2/ModSetting.asset

### Key Configuration Properties

| Property | Description |
|----------|-------------|
| `ModId` | Unique identifier for the mod (must be globally unique) |
| `IsNativeMod` | Whether the mod is included with the base game package |
| `ModName` | Display name of the mod |
| `ModRootDir` | Root directory for mod files |
| `PreloadedLua` | Lua scripts to load at startup (e.g., hotfixes) |
| `EnableSaveBigMapOnly` | Restricts saving to only the world map |
| `AutoBattleOnly` | Forces all battles to be automated |
| `BattleTimeScale` | Default battle speed |
| `ConsoleDisableDifficulty` | Game difficulties where debug console is disabled |

Sources: jyx2/Assets/Scripts/MOD/MODRootConfig.cs:20-53

## 3. Mod Management UI

The mod management UI allows users to view, select, add, and remove mods. It is implemented in the `ModPanelNew` class.

```mermaid
graph TB
    subgraph "Mod Management UI Flow"
        ModPanelNew["ModPanelNew"] --> ModListView["Mod List View"]
        ModPanelNew --> DetailPanel["Mod Detail Panel"]
        ModPanelNew --> AddModButton["Add Mod Button"]
        ModPanelNew --> LaunchButton["Launch Button"]
        ModPanelNew --> RefreshButton["Refresh Button"]
        
        AddModButton --> AddModPanel["Add Mod Panel"]
        AddModPanel --> FileSelector["File Selector"]
        AddModPanel --> URLInput["URL Input"]
        
        LaunchButton --> RuntimeEnvSetup["Set Current Mod"]
        RuntimeEnvSetup --> LoadMainMenu["Load Main Menu Scene"]
    end
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs, jyx2/Assets/Prefabs/Jyx2UI/ModPanelNew.prefab

### Main UI Components

- **Mod List**: Displays all available mods
- **Detail Panel**: Shows selected mod's information and screenshot
- **Control Buttons**:
  - Add: Opens the Add Mod Panel
  - Remove: Deletes the selected mod (only for manually installed mods)
  - Refresh: Reloads the mod list
  - Launch: Starts the game with the selected mod

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:123-142

## 4. Adding Mods

The `AddModPanel` provides multiple ways to add new mods to the game:

```mermaid
flowchart TD
    AddModPanel["Add Mod Panel"] --> URLInput["URL Input"]
    AddModPanel --> FilePickerButton["File Picker Button"]
    AddModPanel --> ClipboardButton["Clipboard Button"]
    
    URLInput --> ValidateURL["Validate URL"]
    ValidateURL --> |"Valid"| DownloadMod["Download Mod Package"]
    ValidateURL --> |"Invalid"| ShowError["Show Error Message"]
    
    FilePickerButton --> SelectFile["Select .zip File"]
    
    ClipboardButton --> PasteURL["Paste URL from Clipboard"]
    
    DownloadMod --> UnzipMod["Unzip Mod Package"]
    SelectFile --> UnzipMod
    
    UnzipMod --> RefreshModList["Refresh Mod List"]
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs

### Adding Methods

1. **URL Download**:
   - Enter a direct URL to a .zip mod package
   - The system downloads and extracts the mod automatically
   - Supports download resuming through range requests

2. **Local File**:
   - Select a local .zip file containing the mod
   - The system extracts the mod to the appropriate directory

3. **Clipboard**:
   - Paste a URL from the clipboard
   - Useful for sharing mods through text

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/AddModPanel.cs:138-173

## 5. Mod Loaders

The system uses different loaders to handle mods from various sources. Each loader implements specific logic for discovering and loading mods from its source.

```mermaid
classDiagram
    class GameModLoader {
        <<interface>>
        +Init()
        +LoadMods() UniTask~IEnumerable~GameModBase~~
    }
    
    GameModLoader <|-- GameModNativeLoader
    GameModLoader <|-- GameModEditorLoader
    GameModLoader <|-- GameModManualInstalledLoader
    GameModLoader <|-- GameModSteamWorkshopLoader
    
    class GameModNativeLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModEditorLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModManualInstalledLoader {
        +Init()
        +LoadMods()
    }
    
    class GameModSteamWorkshopLoader {
        +Init()
        +LoadMods()
    }
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:42-53

### Loader Types

1. **GameModNativeLoader**:
   - Loads mods bundled with the game installation
   - These mods are marked with `IsNativeMod = true` in their configuration

2. **GameModEditorLoader**:
   - Available only in the Unity Editor
   - Used for testing mods during development

3. **GameModManualInstalledLoader**:
   - Loads mods that have been manually installed
   - Handles mods downloaded through the Add Mod Panel

4. **GameModSteamWorkshopLoader**:
   - Available only on the Steam platform
   - Loads mods subscribed to through the Steam Workshop

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:195-214

## 6. Mod Structure

A typical mod has the following structure:

```mermaid
graph LR
    subgraph "Mod Directory Structure"
        ModRoot["Mod Root"] --> ModSetting["ModSetting.asset"]
        ModRoot --> LuaScripts["Lua Scripts"]
        ModRoot --> Maps["Maps"]
        ModRoot --> Assets["Assets"]
        ModRoot --> Configs["Configs"]
        
        LuaScripts --> Hotfix["hotfix.lua"]
        LuaScripts --> EventScripts["Event Scripts"]
        
        Maps --> GameMaps["Game Maps"]
        Maps --> BattleMaps["Battle Maps"]
        
        Assets --> Models["Models"]
        Assets --> Textures["Textures"]
        Assets --> Audio["Audio"]
        
        Configs --> ExcelFiles["Excel Files"]
        Configs --> LuaTables["Lua Tables"]
    end
```

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua

### Essential Files

- **ModSetting.asset**: Configuration file defining the mod's properties
- **Lua Scripts**: Game logic and event scripts
  - **hotfix.lua**: Optional script for modifying C# code at runtime
- **Maps**: Unity scenes for game locations and battle maps
- **Assets**: Models, textures, audio, and other resources
- **Configs**: Data tables for items, characters, skills, etc.

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, jyx2/Assets/Scripts/MOD/MODRootConfig.cs

## 7. Lua Hotfix System

The Lua hotfix system allows mods to modify C# code at runtime, enabling extensive customization without recompiling the game.

```mermaid
sequenceDiagram
    participant ModLoader as "Mod Loader"
    participant LuaVM as "Lua VM"
    participant CSharpCode as "C# Code"
    participant HotfixConfig as "Hotfix Configs"
    
    ModLoader->>LuaVM: Load PreloadedLua scripts
    LuaVM->>LuaVM: Load hotfix.lua
    LuaVM->>HotfixConfig: Check hotfixable classes
    LuaVM->>CSharpCode: Apply util.hotfix_ex patches
    Note over CSharpCode: Original method replaced<br>by Lua implementation
    CSharpCode->>LuaVM: Call original method (optional)
    LuaVM->>CSharpCode: Execute additional Lua logic
```

Sources: jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua, jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs

### Hotfixing Methods

To hotfix a C# method, use the `util.hotfix_ex` function in a Lua script:

```lua
-- Example from hotfix.lua
util.hotfix_ex(CS.Jyx2.Jyx2LuaBridge, "Talk", function(a,b,c)
    print("lua hot fix 生效：CS.Jyx2.Jyx2LuaBridge.Talk called!") -- Debug info
    CS.Jyx2.Jyx2LuaBridge.Talk(a,b,c)  -- Call original function
    -- Add custom logic here
end)
```

The `HotfixConfigs.cs` file defines which C# classes can be hotfixed through Lua:

```csharp
[Hotfix]
public static List<Type> by_field = new List<Type>()
{
    typeof(RoleInstance),
    typeof(Jyx2LuaBridge)
};
```

Sources: jyx2/Assets/Mods/SAMPLE/Lua/hotfix.lua:44-48, jyx2/Assets/Editor/HotfixConfig/HotfixConfigs.cs:16-21

## 8. Sample Mods

The project includes several sample mods that demonstrate the capabilities of the mod system:

### SAMPLE Mod (渡城残魂传)

A 3-4 hour campaign where players control a character who must solve the mystery of their own death.

Key features:
- Multiple endings
- Various companions
- Over 10 learnable martial arts skills
- Hundreds of different items

Sources: jyx2/Assets/Mods/SAMPLE/ModSetting.asset, README.md:48-57

### Roguelike Mod (无限肉鸽武侠)

A roguelike gameplay demo with automated battles where players focus on building their team between encounters.

Key features:
- Fully automated combat
- Rewards after each battle
- Progressive difficulty
- Permadeath with auto-saving

Sources: jyx2/Assets/Mods/xiastart_roguelike/ModSetting.asset, README.md:65-80

### JYX2 Mod (金庸群侠传3D重制版)

The core game that recreates the classic "金庸群侠传" DOS game in 3D.

Sources: jyx2/Assets/Mods/JYX2/ModSetting.asset, README.md:91-102

## 9. Common Operations

### Switching Between Mods

1. From the mod selection screen, select the desired mod
2. Click the "Launch" button or double-click the mod
3. The game will restart with the selected mod loaded

```csharp
// ModPanelNew.cs (simplified)
void OnLanuch()
{
    Jyx2_UIManager.Instance.CloseAllUI();
    RuntimeEnvSetup.ForceClear();
    var mod = GetCurrentSelectMod();
    if (mod != null)
    {
        RuntimeEnvSetup.SetCurrentMod(mod);
        SceneManager.LoadScene("0_MainMenu");
    }
}
```

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:168-177

### Refreshing the Mod List

Click the "Refresh" button to reload the list of available mods from all sources (native, manual, and Steam Workshop).

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:194-222

### Removing a Mod

Only manually installed mods can be removed. To remove a mod:

1. Select the mod in the list
2. Click the "Remove" button
3. Confirm the deletion when prompted

Sources: jyx2/Assets/Scripts/MOD/ModV2/UI/ModPanelNew.cs:144-165

## 10. License Considerations

When creating mods for Jyx2, it's important to respect the licensing terms:

- The core framework is open-source, allowing for creation of mods
- Some assets are covered by the "金庸群侠传3D重制版社区协议" and may not be used outside this project
- Read the LICENSE and COMMUNITY_LICENSE_FOR_JYX2 files for details

Sources: LICENSE, COMMUNITY_LICENSE_FOR_JYX2/README.md

## Summary

The Mod System in Jyx2 provides a comprehensive framework for creating, managing, and using game modifications. By treating all game content as mods, the system enables maximum flexibility for both developers and players. Whether you're creating a simple mod or a completely new game using the framework, the Mod System provides the tools and structure needed to bring your vision to life.

---

