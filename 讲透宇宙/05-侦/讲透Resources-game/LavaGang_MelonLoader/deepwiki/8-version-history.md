<!-- source: DeepWiki mcp.deepwiki.com · repo LavaGang/MelonLoader · page 8 Version History · fetched 2026-11-16 -->

# Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Dependencies/CompatibilityLayers/Demeo/Demeo.csproj](Dependencies/CompatibilityLayers/Demeo/Demeo.csproj)
- [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj](Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj)
- [Dependencies/MelonStartScreen/MelonStartScreen.csproj](Dependencies/MelonStartScreen/MelonStartScreen.csproj)
- [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj](Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj)
- [Dependencies/SupportModules/Mono/Mono.csproj](Dependencies/SupportModules/Mono/Mono.csproj)
- [MelonLoader/MelonLoader.csproj](MelonLoader/MelonLoader.csproj)
- [MelonLoader/Properties/BuildInfo.cs](MelonLoader/Properties/BuildInfo.cs)

</details>



This page provides a comprehensive history of MelonLoader versions, documenting the evolution of features, improvements, and architectural changes from its earliest releases to the present. This timeline serves as both a historical record and a reference to understand when specific capabilities were introduced or modified.

## Versioning System

MelonLoader follows the Semantic Versioning (SemVer) specification for version numbering, as implemented in the BuildInfo class.

```mermaid
graph LR
    A["Version Number"] --> B["Major Version"]
    A --> C["Minor Version"]
    A --> D["Patch Version"]
    A --> E["Build Tag (Optional)"]
    B --> F["Breaking Changes"]
    C --> G["New Features (Backward Compatible)"]
    D --> H["Bug Fixes (Backward Compatible)"]
    E --> I["ci.XXXX for Pre-release Builds"]
```

MelonLoader's version numbering is managed in the BuildInfo class, which extracts version components from the assembly and constructs a SemVer object.

Sources: [MelonLoader/Properties/BuildInfo.cs:1-25]()

## Version Timeline

```mermaid
gantt
    title "MelonLoader Major Version Timeline"
    dateFormat  YYYY-MM
    axisFormat %Y
    
    section "v0.0.x"
    Initial Releases           :2020-01, 2020-05
    
    section "v0.1.x"
    Core Functionality         :2020-05, 2020-07
    
    section "v0.2.x"
    Enhanced Features          :2020-07, 2020-11
    
    section "v0.3.x"
    Architecture Improvements  :2020-11, 2021-01
    
    section "v0.4.x"
    Stability & Extensions     :2021-01, 2021-09
    
    section "v0.5.x"
    Major Refactoring          :2021-09, 2022-05
    
    section "v0.6.x"
    Multi-platform Support     :2022-05, 2023-06
    
    section "v0.7.x"
    Current Development        :2023-06, 2024-07
```

## Key Feature Evolution

```mermaid
graph TD
    v01["v0.1.0 (Initial Release)"]
    v02["v0.2.0 (Enhanced Core)"]
    v03["v0.3.0 (Improved Architecture)"]
    v04["v0.4.0 (Extended Features)"]
    v05["v0.5.0 (Major Refactoring)"]
    v06["v0.6.0 (Multi-platform)"]
    v07["v0.7.0 (Current)"]
    
    v01 --> v02
    v02 --> v03
    v03 --> v04
    v04 --> v05
    v05 --> v06
    v06 --> v07
    
    v01 -- "Basic Mod Loading" --> F1["Core Mod System"]
    v02 -- "Enhanced Compatibility" --> F2["Expanded Game Support"]
    v03 -- "Architecture Redesign" --> F3["Improved Performance"]
    v04 -- "Framework Extensions" --> F4["Additional Features"]
    v05 -- "Code Restructuring" --> F5["MelonEvents System"]
    v06 -- "Linux Support" --> F6["Cross-Platform Capability"]
    v07 -- "NAOT Compilation" --> F7["Enhanced Performance"]
```

## Detailed Version History

### v0.7.0 (Current)

**Key Improvements:**
- Updated Unity Dependencies to use the new automated repository
- Reworked Bootstrap and Proxy to use NAOT Compilation
- Implemented Loader Config system
- Changed Console Encoding to UTF8
- Improved Mono Library Initialization
- Implemented Pre-Scan of Melon Folders to fix Load Order

**Technical Enhancements:**
- Fixed issues with MelonProxy and executable paths
- Fixed Il2CppAssemblyGenerator ignoring the agfregenerate launch option
- Fixed problems with folder scanning and module pathing
- Updated Cpp2IL to 2022.1.0-pre-release.19
- Updated Il2CppInterop to 1.4.6-ci.585
- Updated system libraries to version 9.0.0
- Made all Obsolete Members into Errors

Sources: [CHANGELOG.md:42-67]()

### v0.6.x Series

#### v0.6.6
- Updated Il2CppInterop to 1.4.6-ci.579
- Implemented RegisterTypeInIl2CppWithInterfaces attribute
- Implemented Recursive Melon Folders with extended UserLib Resolving
- Reimplemented NetFramework Variant of Cpp2IL as fallback
- Standardized Assembly Searching and Resolving
- Reworked various components for better stability and compatibility

Sources: [CHANGELOG.md:71-103]()

#### v0.6.5
- Updated Il2CppInterop to 1.4.6-ci.545
- Updated Cpp2IL to 2022.1.0-pre-release.18
- Updated various core libraries (AsmResolver, AssetRipper.VersionUtilities, etc.)
- Implemented launch options for Cpp2IL processors
- Implemented ICallInjector for handling Unity internal calls
- Fixed numerous issues with native logs, preload modules, and assembly resolving

Sources: [CHANGELOG.md:107-143]()

#### v0.6.4
- Removed Analytics Blocker component (moved to a separate plugin)
- Updated Cpp2IL to 2022.1.0-pre-release.15

Sources: [CHANGELOG.md:146-150]()

#### v0.6.3
- Updated NuGet Packages, Cpp2IL, and Il2CppInterop
- Fixed referenced DLLs resolution issues
- Fixed Proxy functionality and LoadLibrary failures
- Reimplemented Log Caching and Logs folder
- Improved error handling and garbage collection
- Rewrote the Demeo Compatibility Layer

Sources: [CHANGELOG.md:154-172]()

#### v0.6.2
- Added compatibility layer for EOS (Epic Online Services)
- Updated Cpp2IL, Tomlet, and other components
- Fixed various issues including Proxy path finding, logger hash verification
- Improved thread safety for DAB

Sources: [CHANGELOG.md:175-187]()

#### v0.6.1
- Refactored Bootstrap for more informative errors
- Updated classdata.tpk to fix game version reading issues
- Deprecated NativeHooks in favor of new utility class
- Updated MonoMod to fix issues with old Mono Games
- Fixed compatibility issues for certain Mono Games

Sources: [CHANGELOG.md:190-198]()

#### v0.6.0
**Major Changes:**
- Added Linux Support
- Switched runtime to .NET 6 CoreCLR for Il2Cpp Games
- Moved logic from Native to Managed code
- Replaced Unhollower with Il2CppInterop
- Rewrote Proxy & Bootstrap components
- Added full RGB color support in console
- Added MelonEnvironment class

Sources: [CHANGELOG.md:201-216](), [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46]()

### v0.5.x Series

#### v0.5.7
- Fixed MelonEvent registration sorting and priority
- Updated Start Screen Signatures
- Updated Class Data TPK
- Updated Cpp2IL to v2022.1.0-pre-release.8
- Added Launch Option Logging
- Added new MelonInfo constructors
- Setup Compatibility Layer for BONEWORKS and BONELAB
- Rewrote ServerCertificateValidation Fix to use Reflection

Sources: [CHANGELOG.md:219-238]()

#### v0.5.5 - v0.5.6
- Rewrote the Proxy component
- Updated multiple core libraries
- Removed Game Blacklist
- Rewritten the Melons loader
- Added MelonEvents and MelonModules systems
- Added MelonAssemblies
- Fixed compatibility issues with Demeo
- Updated to Il2CppAssemblyUnhollower v0.4.18.0
- Implemented TLS Certificate Validation Fix

Sources: [CHANGELOG.md:241-281]()

#### v0.5.4
- Modified VerifyLoaderVersion Attribute for SemVer spec compatibility
- Rewrote Unity Information Handling with AssetsTools.NET
- Improved exception handling in various components
- Enhanced Start Screen customization options
- Fixed issues with Melon preferences handling
- Updated to Il2CppAssemblyUnhollower v0.4.18.0
- Implemented TLS certificate validation fixes

Sources: [CHANGELOG.md:284-340]()

#### v0.5.3
- Updated multiple core libraries (HarmonyX, Tomlet, etc.)
- Updated Cpp2IL to v2022.0.0
- Fixed connection issues with Demeo
- Improved Start Screen functionality
- Added customization options for Start Screen elements
- Removed ZIP loading for Plugins and Mods folders
- Added MelonID Attribute for Melons
- Enhanced MelonPreferences functionality

Sources: [CHANGELOG.md:343-420]()

#### v0.5.2 - v0.5.1
- Fixed issues with launch options and bootstrap loading
- Improved console coloring
- Fixed startup crashes under Wine/Proton
- Fixed preference loading

Sources: [CHANGELOG.md:423-446]()

#### v0.5.0
**Key Improvements:**
- Updated HarmonyX to v2.6.1 and other core libraries
- Added User Libs Directory and Assembly Resolver
- Implemented MonoResolveManager for assembly resolving
- Added Start Screen component
- Improved compatibility with Wine/Proton
- Added MelonLogger error overloads for Exceptions
- Implemented SemVer Library

Sources: [CHANGELOG.md:449-522](), [Dependencies/MelonStartScreen/MelonStartScreen.csproj:1-24]()

### v0.4.x Series

Key improvements across v0.4.0 to v0.4.3:
- Fixed various issues with assembly loading and scanning
- Updated Il2CppDumper and Cpp2IL components
- Added game version detection to console title
- Implemented Analytics Blocker
- Added Wine Detection to Operating System Check
- Improved Assembly Generator functionality
- Added Among Us Deobfuscation Mapping
- Added color support to MelonPreferences
- Implemented Compatibility Layer system

Sources: [CHANGELOG.md:525-588]()

### v0.3.0 and Earlier

These earlier versions established the foundation for MelonLoader's architecture:
- v0.3.0: Major architecture improvements
- v0.2.x: Core functionality enhancements and expanded game support
- v0.1.0: Initial stable release with basic mod loading capability
- v0.0.x: Experimental early releases

Sources: [CHANGELOG.md:591-692]()

## Component Evolution

```mermaid
graph TD
    subgraph "v0.7.0 (Current)"
        NET6["CoreCLR (.NET 6)"]
        Il2CppInterop["Il2CppInterop"]
        NAOT["NAOT Compilation"]
        Linux["Multi-Platform Support"]
        LoaderConfig["Loader Config System"]
    end
    
    subgraph "v0.6.0"
        CoreCLR[".NET 6 Runtime"]
        Il2Cpp6["Il2CppInterop"]
        LinuxSupport["Linux Support"]
        ManagedLogic["Managed-focused Logic"]
    end
    
    subgraph "v0.5.0"
        StartScreen["MelonStartScreen"]
        MelonEvents["MelonEvents System"]
        MonoResolve["MonoResolveManager"]
        UserLibs["User Libs Directory"]
    end
    
    subgraph "v0.4.0"
        AnalyticsBlock["Analytics Blocker"]
        GameVersion["Game Version Detection"]
        DeobfuscationMap["Deobfuscation Mapping"]
    end
    
    subgraph "v0.3.0"
        ArchImprovements["Architecture Improvements"]
    end
    
    subgraph "v0.2.0"
        EnhancedCore["Enhanced Core Functionality"]
    end
    
    subgraph "v0.1.0"
        BasicMods["Basic Mod Loading"]
    end
    
    BasicMods --> EnhancedCore
    EnhancedCore --> ArchImprovements
    ArchImprovements --> AnalyticsBlock & GameVersion & DeobfuscationMap
    AnalyticsBlock & GameVersion & DeobfuscationMap --> StartScreen & MelonEvents & MonoResolve & UserLibs
    StartScreen & MelonEvents & MonoResolve & UserLibs --> CoreCLR & Il2Cpp6 & LinuxSupport & ManagedLogic
    CoreCLR & Il2Cpp6 & LinuxSupport & ManagedLogic --> NET6 & Il2CppInterop & NAOT & Linux & LoaderConfig
```

Sources: [CHANGELOG.md:1-692](), [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [Dependencies/SupportModules/Il2Cpp/Il2Cpp.csproj:1-46](), [Dependencies/SupportModules/Mono/Mono.csproj:1-23]()

## Dependencies Evolution

| Version | Key Dependencies | Major Frameworks | Notable Changes |
|---------|------------------|------------------|-----------------|
| v0.7.0  | Il2CppInterop 1.4.6-ci.585, Cpp2IL 2022.1.0-pre-release.19, HarmonyX 2.10.2, Tomlet 5.4.0 | .NET 6, .NET 3.5 | Added System.Configuration.ConfigurationManager 8.0.1 |
| v0.6.x  | Il2CppInterop (multiple), Cpp2IL 2022.1.0-pre-release variants | .NET 6, .NET 3.5 | Transition to .NET 6 for Il2Cpp games |
| v0.5.x  | Il2CppAssemblyUnhollower 0.4.16+, HarmonyX 2.6.1+, Tomlet 2.1.0+ | .NET Framework | Introduction of AssetsTools.NET |
| v0.4.x  | Il2CppAssemblyUnhollower, Il2CppDumper, Cpp2IL early versions | .NET Framework | Transition from Il2CppDumper to Cpp2IL |
| v0.3.0  | Early dependency versions | .NET Framework | Architecture improvements |
| ≤ v0.2.x | Basic dependencies | .NET Framework | Foundation components |

Sources: [MelonLoader/MelonLoader.csproj:1-68](), [Dependencies/Il2CppAssemblyGenerator/Il2CppAssemblyGenerator.csproj:1-21](), [CHANGELOG.md:1-692]()

## Launch Options Evolution

MelonLoader's command-line options have expanded significantly across versions to provide greater control over its behavior. Key launch options introduced in different versions include:

- v0.7.0: `--melonloader.agfregenerate` for forcing Il2CppAssemblyGenerator regeneration
- v0.6.x: Various `--cpp2il` options, `--melonloader.basedir` for specifying base directory
- v0.5.x: `--melonloader.disablestartscreen`, `--melonloader.agfoffline` for offline mode
- v0.4.x: `--melonloader.consoledst` for console title customization
- Earlier: Basic runtime control options

These options reflect MelonLoader's increasing sophistication and configurability over time.

Sources: [CHANGELOG.md:47](), [CHANGELOG.md:116-118](), [CHANGELOG.md:472](), [CHANGELOG.md:570]()