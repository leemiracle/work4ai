<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 7 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs](Dependencies/Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs)
- [Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs](Dependencies/Il2CppAssemblyGenerator/Packages/UnityDependencies.cs)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/MelonStartScreen/ProgressParser.cs](Dependencies/MelonStartScreen/ProgressParser.cs)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/InternalUtils/UnityInformationHandler.cs](MelonLoader/InternalUtils/UnityInformationHandler.cs)
- [MelonLoader/MelonLaunchOptions.cs](MelonLoader/MelonLaunchOptions.cs)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/MelonUtils.cs](MelonLoader/MelonUtils.cs)
- [README.md](README.md)

</details>



This guide provides solutions for common issues encountered when using MelonLoader, the universal mod loader for Unity games. It covers installation problems, startup errors, mod loading failures, and platform-specific issues. For information about installing MelonLoader, see [Installation Guide](#1.1).

## Common Issues Overview

```mermaid
flowchart TD
    Start["Start Troubleshooting"]
    InstallIssue["Installation Issues"]
    StartupIssue["Startup Issues"]
    ModIssue["Mod Loading Issues"]
    Il2CppIssue["Il2Cpp Assembly Generation Issues"]
    RuntimeIssue["Runtime Issues"]
    PlatformIssue["Platform-Specific Issues"]
    
    Start --> A{"Problem Type?"}
    
    A --> |"Game won't launch"| InstallIssue
    A --> |"Game crashes at startup"| StartupIssue
    A --> |"Mods not loading"| ModIssue
    A --> |"Errors during assembly generation"| Il2CppIssue
    A --> |"Crashes during gameplay"| RuntimeIssue
    A --> |"Issues on Linux/Wine"| PlatformIssue
    
    InstallIssue --> B{"Check Installation"}
    B --> |"Wrong location"| B1["Move files to correct location"]
    B --> |"Missing files"| B2["Reinstall MelonLoader"]
    B --> |"Missing dependencies"| B3["Install required dependencies"]
    
    StartupIssue --> C{"Check Startup"}
    C --> |"Incompatible Unity version"| C1["Check compatibility"]
    C --> |"Console errors"| C2["Check logs in MelonLoader/Logs"]
    C --> |"Assembly generation failure"| C3["Regenerate assemblies"]
    
    ModIssue --> D{"Check Mods"}
    D --> |"Wrong folder"| D1["Place mods in Mods folder"]
    D --> |"Incompatible versions"| D2["Update mods or MelonLoader"]
    D --> |"Missing dependencies"| D3["Install required mod dependencies"]
    
    Il2CppIssue --> E{"Check Assembly Generation"}
    E --> |"Game update broke compatibility"| E1["Use latest MelonLoader version"]
    E --> |"Deobfuscation issues"| E2["Force regeneration with launch option"]
    E --> |"Failed generation"| E3["Check logs and network connection"]
    
    RuntimeIssue --> F{"Check Runtime"}
    F --> |"Mod conflicts"| F1["Disable mods one by one to find conflict"]
    F --> |"Memory issues"| F2["Check for memory leaks in mods"]
    F --> |"Unity errors"| F3["Check game logs for Unity exceptions"]
    
    PlatformIssue --> G{"Check Platform"}
    G --> |"Wine/Proton issues"| G1["Use specific Wine versions"]
    G --> |"Linux compatibility"| G2["Check Linux-specific instructions"]
    G --> |"File path issues"| G3["Avoid non-ASCII characters in paths"]
```

Sources: [README.md](), [CHANGELOG.md]()

## Installation Issues

### Incorrect Installation Path

MelonLoader must be installed in the game's installation folder, not in a subfolder or elsewhere.

**Solution:** Ensure that:
- `version.dll` (or other proxy DLL) is in the game's root folder
- The `MelonLoader` folder is directly in the game's root folder

### Missing Dependencies

MelonLoader requires specific dependencies based on the game type:

- **Il2Cpp Games**: .NET 6.0 Desktop Runtime is required
- **Mono Games**: No additional dependencies required

**Solution:** Install the necessary dependencies from [Microsoft's .NET download page](https://dotnet.microsoft.com/en-us/download/dotnet/6.0#runtime-6.0.15).

### Proxy DLL Issues

MelonLoader uses a proxy DLL to load itself. Games may require a specific proxy DLL name.

**Solution:** If the default `version.dll` doesn't work, try renaming it to one of these alternative names:
- winhttp.dll
- winmm.dll
- dinput.dll
- dinput8.dll
- dsound.dll
- d3d8.dll
- d3d9.dll
- d3d10.dll
- d3d11.dll
- d3d12.dll
- ddraw.dll
- msacm32.dll

Sources: [README.md:220-248]()

### Non-ASCII Characters in Path

MelonLoader can have issues with non-ASCII characters in file paths.

**Solution:** Install your game in a location without non-ASCII characters in the path.

Sources: [CHANGELOG.md:464-465](), [MelonUtils.cs:422-427]()

## Startup Issues

### Game Fails to Close

Some games may hang when trying to close after using MelonLoader.

**Solution:** Use the `--quitfix` launch option or set `force_quit = true` in the loader config.

```mermaid
flowchart LR
    A["Game hanging on exit"] --> B{"Launch with '--quitfix'"}
    B -->|"Works"| C["Problem solved"]
    B -->|"Still hangs"| D["Edit UserData/Loader.cfg\nSet force_quit = true"]
```

Sources: [README.md:189](), [README.md:137]()

### MelonLoader Debug Logs

If you're experiencing issues, enabling debug mode can provide more detailed information.

**Solution:** Launch with `--melonloader.debug` or set `debug_mode = true` in the loader config.

Sources: [README.md:194](), [README.md:135]()

### Hidden Console or Warnings

Missing important console information can make troubleshooting difficult.

**Solution:**
- To show the console: Set `hide_console = false` in loader config
- To show warnings: Set `hide_warnings = false` in loader config

Sources: [README.md:193](), [README.md:192](), [README.md:148-149]()

## Il2Cpp Assembly Generation Issues

The assembly generation process is critical for Il2Cpp games and can fail for various reasons.

```mermaid
flowchart TD
    A["Il2Cpp Assembly Generation"] --> B{"Check process"}
    B -->|"Failed to download dependencies"| C["Check network connection\nor use offline mode"]
    B -->|"Failed to generate assemblies"| D["Force regeneration"]
    B -->|"Deobfuscation issues"| E["Try custom regex or\nmanual mapping"]
    
    C --> F["Use '--melonloader.agfoffline'\nor set force_offline_generation = true"]
    D --> G["Use '--melonloader.agfregenerate'\nor set force_regeneration = true"]
    E --> H["Use '--melonloader.agfregex'\nor set force_generator_regex"]
```

### Failed to Download Dependencies

If MelonLoader cannot download the required packages for assembly generation:

**Solution:** 
- Check your internet connection
- Use the offline mode: `--melonloader.agfoffline` or set `force_offline_generation = true` in config

Sources: [README.md:207](), [README.md:164-165](), [MelonLaunchOptions.cs:181-182]()

### Failed Generation

If the assembly generation process fails:

**Solution:**
1. Check the logs in `MelonLoader/Logs`
2. Force regeneration with `--melonloader.agfregenerate` or set `force_regeneration = true` in config
3. Update to the latest MelonLoader version

Sources: [README.md:208](), [README.md:167-168](), [MelonLaunchOptions.cs:178-179]()

### Deobfuscation Issues

Games with heavy obfuscation may have issues with assembly generation.

**Solution:**
- Try specifying a custom regex with `--melonloader.agfregex` or `force_generator_regex` in config
- For specific games that have official mapping files, ensure proper setup

Sources: [README.md:209](), [README.md:166](), [MelonLaunchOptions.cs:187-188](), [Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:49-50]()

## Mod Loading Issues

### Mods in Wrong Location

Mods must be placed in the correct folders to be loaded.

**Solution:**
- Plugins go in the `Plugins` folder in your game's installation directory
- Mods go in the `Mods` folder in your game's installation directory

Sources: [README.md:32-33]()

### Incompatible Mods

Mods may be incompatible with your game version, MelonLoader version, or with each other.

**Solution:**
1. Check mod requirements against your game and MelonLoader versions
2. Update mods to compatible versions
3. Check for mod conflicts by disabling mods one by one

### Missing Dependencies

Some mods require dependencies or specific files to function.

**Solution:**
1. Read mod documentation to identify required dependencies
2. Place required DLLs in the `UserLibs` folder for shared libraries
3. Check the log for errors about missing types or assemblies

Sources: [MelonUtils.cs:42-46]()

### Incorrectly Built Mods

Mods must follow MelonLoader's structure to be detected.

**Solution:** Verify that mods:
1. Have correct MelonInfo attributes
2. Inherit from MelonMod or MelonPlugin
3. Are compiled against the correct MelonLoader version

```mermaid
flowchart TD
    A["Mod Not Loading"] --> B{"Check mod location"}
    B -->|"Wrong folder"| C["Move to Mods folder"]
    B -->|"Correct folder"| D{"Check logs"}
    
    D -->|"Missing dependency"| E["Install dependency"]
    D -->|"Version mismatch"| F["Update mod or MelonLoader"]
    D -->|"Initialization error"| G["Check for errors in OnApplicationStart"]
    D -->|"No errors found"| H["Contact mod developer"]
```

## Game-Specific Issues

### Unity Version Compatibility

MelonLoader works with different Unity engine versions, but some require special handling.

**Solution:**
- If MelonLoader misdetects the Unity version, specify it manually with `--melonloader.unityversion` or `version_override` in config
- For very old or new Unity versions, check if you need the latest MelonLoader version

Sources: [README.md:206](), [README.md:160-161](), [UnityInformationHandler.cs:45-46]()

### Game Compatibility Layers

Some games require specific compatibility layers to work with MelonLoader.

**Solution:**
- Check if your game has a specific compatibility layer (like Demeo)
- Update to the latest MelonLoader version which may have improved compatibility

Sources: [CHANGELOG.md:28-29](), [CHANGELOG.md:33-34](), [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj]()

## Platform-Specific Issues

### Windows Issues

#### Non-System32 Issues

**Problem:** MelonLoader can't find System32 when Windows is not installed on the C: drive.

**Solution:** Update to MelonLoader 0.6.2 or newer.

Sources: [CHANGELOG.md:182]()

### Linux and Wine/Proton Issues

MelonLoader supports Linux via Wine/Proton as well as native Linux support.

```mermaid
flowchart TD
    A["Linux/Wine Issues"] --> B{"Identify problem type"}
    
    B -->|"Game crashes immediately"| C["Check Wine/Proton version"]
    B -->|"Assembly generation fails"| D["Try offline mode"]
    B -->|"TLS/Network issues"| E["Check TLS compatibility"]
    B -->|"Console display issues"| F["Check console encoding"]
    
    C --> G["Try a different Wine version"]
    D --> H["Use '--melonloader.agfoffline'"]
    E --> I["Update to latest MelonLoader"]
    F --> J["Set UTF-8 encoding"]
```

#### Wine/Proton Crashes

**Problem:** Some games may crash under Wine or Steam Proton.

**Solution:**
1. Try different Wine/Proton versions
2. Use `--melonloader.agfoffline` to avoid network issues during assembly generation
3. Update to the latest MelonLoader version with improved Wine compatibility

Sources: [CHANGELOG.md:8-9](), [CHANGELOG.md:456-457](), [MelonUtils.cs:531-549]()

#### Linux Console Encoding

**Problem:** Console text may not display correctly on Linux.

**Solution:** MelonLoader 0.7.0+ uses UTF-8 encoding for the console which should fix most display issues.

Sources: [CHANGELOG.md:59]()

## Common Error Messages

### "Unable to load XXXX: File not found"

**Problem:** MelonLoader cannot find a required native or managed library.

**Solution:**
1. Ensure all required files are in the correct locations
2. Check for antivirus or security software blocking access
3. Verify the game installation is complete and not corrupted

### "Assembly Generation Failed"

**Problem:** Il2Cpp assembly generation process failed.

**Solution:**
1. Check the logs for specific errors
2. Force regeneration with `--melonloader.agfregenerate`
3. Try offline mode with `--melonloader.agfoffline`
4. Update to the latest MelonLoader version

Sources: [README.md:207-208](), [Il2CppAssemblyGenerator/Packages/Il2CppInterop.cs:79-84]()

### "Failed to resolve assembly: XXX"

**Problem:** MelonLoader cannot find a required assembly for a mod.

**Solution:**
1. Install the missing assembly in the UserLibs folder
2. Update the mod to a compatible version
3. Check if the mod has specific installation instructions

Sources: [MelonUtils.cs:298-314]()

### "Type XXX not found in assembly"

**Problem:** A mod is trying to use a type that doesn't exist in the current assemblies.

**Solution:**
1. Verify the mod is compatible with your game version
2. Check if assembly generation was successful
3. Update the mod to a compatible version

## Using Config Files for Troubleshooting

MelonLoader has a config file at `./UserData/Loader.cfg` which provides troubleshooting options without needing launch arguments.

Key settings for troubleshooting:

```toml
[loader]
debug_mode = true         # Enables detailed logging
force_quit = false        # Enables quit fix for hanging games
disable_start_screen = false  # Disables start screen

[console]
hide_warnings = false     # Shows warnings
hide_console = false      # Shows console
console_on_top = false    # Keeps console on top

[logs]
max_logs = 10             # Sets maximum log files to keep

[unityengine]
force_offline_generation = false  # Forces offline assembly generation
force_regeneration = false        # Forces assembly regeneration
```

Sources: [README.md:125-176]()

## Log Analysis

MelonLoader creates logs in the `MelonLoader/Logs` folder. These logs are crucial for troubleshooting.

### Important Log Files

- **Latest.log**: Most recent MelonLoader log
- **MelonLoader.xxx.log**: Archived logs
- **Il2CppAssemblyGenerator.xxx.log**: Logs from assembly generation

### Key Information in Logs

1. Unity version information
2. Game name, developer, and version
3. Loaded mods and plugins
4. Errors during mod initialization
5. Assembly generation errors

```mermaid
flowchart TD
    A["Log Analysis"] --> B{"Check log files"}
    
    B --> C["Latest.log"]
    B --> D["Il2CppAssemblyGenerator log"]
    B --> E["Game-specific logs"]
    
    C --> F["Look for errors (ERROR:)"]
    C --> G["Look for warnings (WARNING:)"]
    C --> H["Check mod initialization"]
    
    D --> I["Check assembly generation steps"]
    D --> J["Look for network issues"]
    D --> K["Look for deobfuscation issues"]
    
    E --> L["Check for Unity exceptions"]
    E --> M["Look for game-specific errors"]
```

Sources: [README.md:30-31](), [UnityInformationHandler.cs:66-72]()

## Advanced Troubleshooting

### Using Launch Options

MelonLoader provides various launch options for troubleshooting:

| Launch Option | Purpose |
|---------------|---------|
| `--no-mods` | Launch without loading mods or plugins |
| `--quitfix` | Fix hanging process issues |
| `--melonloader.debug` | Enable debug mode |
| `--melonloader.hideconsole` | Hide the console |
| `--melonloader.hidewarnings` | Hide warnings |
| `--melonloader.agfoffline` | Force offline assembly generation |
| `--melonloader.agfregenerate` | Force assembly regeneration |

Sources: [README.md:187-210](), [MelonLaunchOptions.cs:34-96]()

### Disabling Specific Mods

To identify problematic mods:

1. Temporarily rename the extension of suspect mods from `.dll` to `.dll.disabled`
2. Start the game and check if the issue persists
3. If the issue is resolved, re-enable mods one by one to identify the problematic one

### Clean Installation

If all else fails, perform a clean installation:

1. Remove MelonLoader completely (see the [Un-Install section](#1.1))
2. Delete the following folders:
   - Mods
   - Plugins
   - UserData
   - UserLibs
3. Reinstall MelonLoader using the installer or manual method

Sources: [README.md:111-122]()

## Reporting Issues

If you've tried the troubleshooting steps and still have issues:

1. Gather information:
   - MelonLoader version
   - Game name and version
   - Unity version (from logs)
   - Detailed description of the issue
   - Steps to reproduce
   - Log files from MelonLoader/Logs

2. Report the issue:
   - GitHub: [MelonLoader Issues](https://github.com/LavaGang/MelonLoader/issues)
   - Discord: [MelonLoader Discord](https://discord.gg/2Wn3N2P)

Sources: [README.md:13]()

---

