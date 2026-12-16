<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRCT2/OpenRCT2 · page 2 Configuration and Localization · fetched 2026-11-12 -->

# Configuration and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- contributors.md
- data/language/ar-EG.txt
- data/language/ca-ES.txt
- data/language/cs-CZ.txt
- data/language/da-DK.txt
- data/language/de-DE.txt
- data/language/en-GB.txt
- data/language/eo-ZZ.txt
- data/language/es-ES.txt
- data/language/fr-FR.txt
- data/language/hu-HU.txt
- data/language/it-IT.txt
- data/language/ko-KR.txt
- data/language/nb-NO.txt
- data/language/nl-NL.txt
- data/language/pl-PL.txt
- data/language/pt-BR.txt
- data/language/ru-RU.txt
- data/language/sv-SE.txt
- data/language/zh-CN.txt
- data/language/zh-TW.txt
- distribution/changelog.txt
- src/openrct2-ui/UiStringIds.h
- src/openrct2-ui/windows/Options.cpp
- src/openrct2/config/Config.cpp
- src/openrct2/config/Config.h
- src/openrct2/localisation/StringIds.h

</details>



This document covers OpenRCT2's configuration management system and multi-language localization infrastructure. The configuration system handles all persistent user preferences including display settings, audio configuration, interface options, and game behavior. The localization system provides multi-language support through string identifier mappings and localized text files.

For information about the user interface system that displays these options, see [UI System](#3). For details about the application startup and initialization process, see [Application Context and Lifecycle](#1.2).

## Configuration System Architecture

OpenRCT2's configuration system is built around a centralized `Config` class that manages all application settings through INI file persistence. The system supports typed configuration properties with validation, default values, and automatic serialization.

### Core Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Management"
        Config["Config class<br/>Central configuration state"]
        ConfigReader["IniReader<br/>INI file parsing"]
        ConfigWriter["IniWriter<br/>INI file writing"]
        ConfigEnums["ConfigEnum templates<br/>Typed enum handling"]
    end
    
    subgraph "Setting Categories"
        GeneralConfig["General settings<br/>language, currency, date"]
        InterfaceConfig["Interface settings<br/>toolbar, window behavior"]
        AudioConfig["Audio settings<br/>sound, music, devices"]
        NetworkConfig["Network settings<br/>server config, player name"]
        DisplayConfig["Display settings<br/>resolution, rendering"]
    end
    
    subgraph "Persistence Layer"
        ConfigINI["config.ini<br/>User settings file"]
        PlatformEnv["PlatformEnvironment<br/>Path resolution"]
    end
    
    Config --> ConfigReader
    Config --> ConfigWriter
    Config --> ConfigEnums
    
    Config --> GeneralConfig
    Config --> InterfaceConfig
    Config --> AudioConfig
    Config --> NetworkConfig
    Config --> DisplayConfig
    
    ConfigReader --> ConfigINI
    ConfigWriter --> ConfigINI
    ConfigINI --> PlatformEnv
```

**Configuration Loading and Persistence Flow**

```mermaid
flowchart TD
    AppStart["Application startup"] --> LoadConfig["Config::ReadFile()"]
    LoadConfig --> FindConfigFile["PlatformEnvironment path resolution"]
    FindConfigFile --> ParseINI["IniReader::LoadFile()"]
    ParseINI --> ValidateSettings["Validate and apply defaults"]
    ValidateSettings --> ConfigReady["Configuration ready"]
    
    UserChange["User changes setting"] --> UpdateConfig["Config property update"]
    UpdateConfig --> ValidateChange["Validate new value"]
    ValidateChange --> WriteConfig["Config::SaveFile()"]
    WriteConfig --> SerializeINI["IniWriter::WriteFile()"]
    SerializeINI --> PersistFile["Write config.ini"]
```

Sources: [src/openrct2/config/Config.cpp:200-300](), [src/openrct2/config/Config.h:50-150](), [src/openrct2/config/IniReader.hpp](), [src/openrct2/config/IniWriter.hpp]()

### Configuration Categories and Properties

The configuration system organizes settings into logical groups with strongly typed properties:

| Category | Key Properties | Code Location |
|----------|---------------|---------------|
| **General** | `language`, `currency`, `measurement_format`, `date_format` | [Config.cpp:64-157]() |
| **Interface** | `toolbar_show_finances`, `window_buttons_on_the_left`, `enlarged_ui` | [Config.cpp:200-250]() |
| **Audio** | `master_sound_enabled`, `sound_enabled`, `music_enabled`, `audio_device` | [Config.cpp:300-350]() |
| **Network** | `player_name`, `default_port`, `advertise_address` | [Config.cpp:400-450]() |
| **Display** | `fullscreen_mode`, `window_resolution`, `drawing_engine` | [Config.cpp:500-550]() |

Sources: [src/openrct2/config/Config.cpp:64-800](), [src/openrct2/config/Config.h:70-200]()

## Localization System Architecture

OpenRCT2's localization system uses a string identifier approach where all user-facing text is referenced by numeric IDs and mapped to localized strings through language-specific text files.

### String Identifier System

```mermaid
graph TB
    subgraph "String Definitions"
        StringIds["StringIds.h<br/>Core string constants"]
        UiStringIds["UiStringIds.h<br/>UI-specific strings"]
        CustomStringIds["Dynamic string IDs<br/>Runtime generation"]
    end
    
    subgraph "Language Files"
        EnglishBase["en-GB.txt<br/>Base English strings"]
        LanguageFiles["Language files<br/>ko-KR.txt, nl-NL.txt, etc."]
        StringFormat["STR_XXXX: Localized text<br/>Format tokens support"]
    end
    
    subgraph "Localization Service"
        LocalisationService["LocalisationService<br/>String resolution"]
        LanguageLoad["Language loading"]
        StringLookup["String ID → Text mapping"]
        FormatProcessor["Format token processing"]
    end
    
    StringIds --> LocalisationService
    UiStringIds --> LocalisationService
    CustomStringIds --> LocalisationService
    
    EnglishBase --> LanguageLoad
    LanguageFiles --> LanguageLoad
    LanguageLoad --> LocalisationService
    
    LocalisationService --> StringLookup
    LocalisationService --> FormatProcessor
    StringFormat --> FormatProcessor
```

**String Resolution Workflow**

```mermaid
flowchart TD
    RequestString["Request string by ID"] --> CheckCache["Check string cache"]
    CheckCache --> CacheHit{Cache hit?}
    CacheHit -->|Yes| ReturnCached["Return cached string"]
    CacheHit -->|No| LoadLanguage["Load language file"]
    LoadLanguage --> ParseString["Parse STR_XXXX entry"]
    ParseString --> ProcessTokens["Process format tokens<br/>{STRINGID}, {COMMA16}, etc."]
    ProcessTokens --> CacheResult["Cache result"]
    CacheResult --> ReturnString["Return formatted string"]
```

Sources: [src/openrct2/localisation/StringIds.h:14-500](), [src/openrct2-ui/UiStringIds.h:10-200](), [data/language/en-GB.txt:1-100]()

### Language File Format and Processing

Language files use a structured format where each line maps a string identifier to localized text:

```
STR_0827    :Not enough cash - requires {CURRENCY2DP}
STR_1002    :Can't open {STRINGID}…
STR_1170    :{STRING}
```

**Format Token Types:**
- `{STRINGID}` - References another string by ID
- `{CURRENCY2DP}` - Currency formatting with 2 decimal places
- `{COMMA16}` - Number formatting with commas
- `{NEWLINE}` - Line break insertion
- `{BLACK}`, `{RED}` - Text color formatting

Sources: [data/language/en-GB.txt:1-50](), [data/language/ko-KR.txt:1-50](), [src/openrct2/localisation/Formatting.h]()

## Configuration and Localization Integration

The configuration and localization systems integrate closely, with language and formatting preferences stored in configuration affecting string resolution throughout the application.

### Language Selection and Application

```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigLanguage["Config.general.language"]
        ConfigCurrency["Config.general.currency"]
        ConfigDateFormat["Config.general.date_format"]
        ConfigMeasurement["Config.general.measurement_format"]
    end
    
    subgraph "Localization Application"
        LanguageService["LocalisationService"]
        CurrencyFormatting["Currency formatting"]
        DateFormatting["Date formatting"]
        MeasurementConversion["Measurement conversion"]
    end
    
    subgraph "UI Integration"
        OptionsWindow["Options window"]
        StringDisplay["Localized string display"]
        FormatApplication["Format token processing"]
    end
    
    ConfigLanguage --> LanguageService
    ConfigCurrency --> CurrencyFormatting
    ConfigDateFormat --> DateFormatting
    ConfigMeasurement --> MeasurementConversion
    
    LanguageService --> StringDisplay
    CurrencyFormatting --> FormatApplication
    DateFormatting --> FormatApplication
    MeasurementConversion --> FormatApplication
    
    OptionsWindow --> ConfigLanguage
    OptionsWindow --> ConfigCurrency
    StringDisplay --> OptionsWindow
```

Sources: [src/openrct2/config/Config.cpp:64-80](), [src/openrct2/localisation/LocalisationService.cpp](), [src/openrct2-ui/windows/Options.cpp:140-180]()

### Options Window Implementation

The options window provides the primary interface for configuration management, organized into multiple tabs for different setting categories:

**Options Window Tab Structure:**

```mermaid
graph TB
    subgraph "Options Window Tabs"
        DisplayTab["WINDOW_OPTIONS_PAGE_DISPLAY<br/>Resolution, fullscreen, scaling"]
        RenderingTab["WINDOW_OPTIONS_PAGE_RENDERING<br/>Drawing engine, effects"]
        CultureTab["WINDOW_OPTIONS_PAGE_CULTURE<br/>Language, currency, units"]
        AudioTab["WINDOW_OPTIONS_PAGE_AUDIO<br/>Sound, music, devices"]
        InterfaceTab["WINDOW_OPTIONS_PAGE_INTERFACE<br/>UI behavior, toolbar"]
        ControlsTab["WINDOW_OPTIONS_PAGE_CONTROLS<br/>Keyboard shortcuts"]
        MiscTab["WINDOW_OPTIONS_PAGE_MISC<br/>Miscellaneous settings"]
        AdvancedTab["WINDOW_OPTIONS_PAGE_ADVANCED<br/>Advanced configuration"]
    end
    
    subgraph "Configuration Integration"
        ConfigUpdate["Config property updates"]
        ImmediateApply["Immediate setting application"]
        ValidationCheck["Setting validation"]
    end
    
    DisplayTab --> ConfigUpdate
    CultureTab --> ConfigUpdate
    AudioTab --> ConfigUpdate
    
    ConfigUpdate --> ValidationCheck
    ValidationCheck --> ImmediateApply
```

**Culture Tab Language Controls:**

| Widget | Function | Config Property |
|--------|----------|-----------------|
| `WIDX_LANGUAGE_DROPDOWN` | Language selection | `Config.general.language` |
| `WIDX_CURRENCY_DROPDOWN` | Currency selection | `Config.general.currency` |
| `WIDX_DISTANCE_DROPDOWN` | Distance units | `Config.general.measurement_format` |
| `WIDX_DATE_FORMAT_DROPDOWN` | Date format | `Config.general.date_format` |

Sources: [src/openrct2-ui/windows/Options.cpp:61-90](), [src/openrct2-ui/windows/Options.cpp:140-180](), [src/openrct2-ui/windows/Options.cpp:800-1000]()

## Configuration Persistence and File Management

Configuration data is persisted using INI format files with automatic backup and validation. The system handles configuration upgrades and maintains backward compatibility.

### Configuration File Structure

```mermaid
graph TB
    subgraph "Configuration Files"
        ConfigINI["config.ini<br/>Main configuration"]
        BackupINI["config.ini.bak<br/>Backup configuration"]
        DefaultConfig["Default configuration<br/>Hardcoded fallbacks"]
    end
    
    subgraph "File Operations"
        ReadConfig["Read configuration"]
        WriteConfig["Write configuration"]
        BackupConfig["Backup existing config"]
        ValidateConfig["Validate settings"]
    end
    
    subgraph "Path Resolution"
        UserDataPath["User data directory"]
        PlatformPaths["Platform-specific paths"]
        ConfigDirectory["Configuration directory"]
    end
    
    ConfigINI --> ReadConfig
    WriteConfig --> ConfigINI
    WriteConfig --> BackupConfig
    BackupConfig --> BackupINI
    
    ReadConfig --> ValidateConfig
    ValidateConfig --> DefaultConfig
    
    ConfigDirectory --> ConfigINI
    UserDataPath --> ConfigDirectory
    PlatformPaths --> UserDataPath
```

**Configuration Loading Priority:**
1. User configuration file (`config.ini`)
2. Backup configuration file (`config.ini.bak`)
3. Default hardcoded values

Sources: [src/openrct2/config/Config.cpp:150-250](), [src/openrct2/PlatformEnvironment.cpp](), [src/openrct2/config/IniReader.hpp]()

This configuration and localization system enables OpenRCT2 to provide a customizable, internationally accessible experience while maintaining clean separation between user preferences, display logic, and localized content.

---

