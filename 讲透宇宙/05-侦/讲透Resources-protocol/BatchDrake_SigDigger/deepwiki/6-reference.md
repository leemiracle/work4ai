<!-- source: DeepWiki mcp.deepwiki.com · repo BatchDrake/SigDigger · page 6 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Default/SourceConfig/FileSourcePage.cpp](Default/SourceConfig/FileSourcePage.cpp)
- [Misc/FileViewer.cpp](Misc/FileViewer.cpp)
- [Misc/SigDiggerHelpers.cpp](Misc/SigDiggerHelpers.cpp)
- [icons/Icons.qrc](icons/Icons.qrc)
- [include/FileViewer.h](include/FileViewer.h)
- [include/SigDiggerHelpers.h](include/SigDiggerHelpers.h)
- [ui/MainWindow.ui](ui/MainWindow.ui)

</details>



This document provides comprehensive reference material for SigDigger developers and advanced users. It covers core utilities, supported file formats, configuration constants, UI component identifiers, and helper functions available throughout the codebase.

For information about building and extending SigDigger, see [Development Guide](#5). For details about the plugin architecture and widget factories, see [Plugin and Factory System](#3.4).

## Core Helper Utilities

The `SigDiggerHelpers` class provides a singleton instance with various utility functions used throughout the application.

### Version and Build Information

```mermaid
graph TB
    subgraph "Version Management"
        SigDiggerHelpers["SigDiggerHelpers"]
        SigDiggerHelpers --> version["version()"]
        SigDiggerHelpers --> pkgversion["pkgversion()"]
        SigDiggerHelpers --> abiVersion["abiVersion()"]
    end
    
    subgraph "Build Constants"
        SIGDIGGER_VERSION_STRING["SIGDIGGER_VERSION_STRING"]
        SIGDIGGER_PKGVERSION["SIGDIGGER_PKGVERSION"]
        VERSION["__VERSION__"]
        DATE["__DATE__"]
        TIME["__TIME__"]
    end
    
    version --> SIGDIGGER_VERSION_STRING
    pkgversion --> SIGDIGGER_PKGVERSION
    SIGDIGGER_PKGVERSION --> VERSION
    SIGDIGGER_PKGVERSION --> DATE
    SIGDIGGER_PKGVERSION --> TIME
```

**Version Functions Reference**

| Function | Return Type | Description |
|----------|-------------|-------------|
| `SigDiggerHelpers::version()` | `QString` | Returns the version string from `SIGDIGGER_VERSION_STRING` |
| `SigDiggerHelpers::pkgversion()` | `QString` | Returns package version with build timestamp |
| `SigDiggerHelpers::instance()` | `SigDiggerHelpers*` | Returns singleton instance |

Sources: [include/SigDiggerHelpers.h:56-66](), [Misc/SigDiggerHelpers.cpp:56-66]()

### String Processing and Tokenization

The helpers provide command-line style string tokenization with quote handling:

```cpp
bool tokenize(QString const &command, QStringList &out)
```

**Tokenization Features:**
- Supports single and double quote escaping
- Handles nested quotes properly
- Returns `false` if quotes are unmatched
- Populates output `QStringList` with parsed tokens

Sources: [Misc/SigDiggerHelpers.cpp:79-134]()

### Global Property Expansion

Global properties can be embedded in strings using `%property%` syntax:

```cpp
QString expandGlobalProperties(QString const &original)
```

**Property Expansion Process:**
1. Searches for `%propertyname%` patterns
2. Looks up properties using `GlobalProperty::lookupProperty()`
3. Replaces with property values or error markers
4. Returns expanded string

Sources: [Misc/SigDiggerHelpers.cpp:506-540]()

## Audio Processing Reference

### Audio Demodulation Types

```mermaid
graph LR
    subgraph "AudioDemod Enum"
        AM["AM"]
        FM["FM"] 
        USB["USB"]
        LSB["LSB"]
        RAW["RAW"]
    end
    
    subgraph "String Conversion"
        strToDemod["strToDemod()"]
        demodToStr["demodToStr()"]
    end
    
    AM --> strToDemod
    FM --> strToDemod
    USB --> strToDemod
    LSB --> strToDemod
    RAW --> strToDemod
    
    strToDemod --> demodToStr
```

**Audio Demod Enumeration**

| Enum Value | String Representation | Description |
|------------|----------------------|-------------|
| `AudioDemod::AM` | `"AM"` | Amplitude Modulation |
| `AudioDemod::FM` | `"FM"` | Frequency Modulation |
| `AudioDemod::USB` | `"USB"` | Upper Sideband |
| `AudioDemod::LSB` | `"LSB"` | Lower Sideband |
| `AudioDemod::RAW` | `"RAW"` | Raw I/Q data |

Sources: [include/SigDiggerHelpers.h:39-45](), [Misc/SigDiggerHelpers.cpp:136-174]()

## File Format Support Reference

### Supported Signal File Formats

```mermaid
graph TB
    subgraph "Source Format Constants"
        AUTO["SUSCAN_SOURCE_FORMAT_AUTO"]
        RAW_FLOAT32["SUSCAN_SOURCE_FORMAT_RAW_FLOAT32"]
        RAW_UNSIGNED8["SUSCAN_SOURCE_FORMAT_RAW_UNSIGNED8"]
        RAW_SIGNED8["SUSCAN_SOURCE_FORMAT_RAW_SIGNED8"]
        RAW_SIGNED16["SUSCAN_SOURCE_FORMAT_RAW_SIGNED16"]
        WAV["SUSCAN_SOURCE_FORMAT_WAV"]
        SIGMF["SUSCAN_SOURCE_FORMAT_SIGMF"]
    end
    
    subgraph "File Extensions"
        raw_ext["*.raw, *.cf32"]
        u8_ext["*.u8, *.cu8"]
        s8_ext["*.s8, *.cs8"]
        s16_ext["*.s16, *.cs16"]
        wav_ext["*.wav"]
        sigmf_ext["*.sigmf-data, *.sigmf-meta"]
    end
    
    RAW_FLOAT32 --> raw_ext
    RAW_UNSIGNED8 --> u8_ext
    RAW_SIGNED8 --> s8_ext
    RAW_SIGNED16 --> s16_ext
    WAV --> wav_ext
    SIGMF --> sigmf_ext
```

**File Format Mapping Table**

| Format Constant | File Extensions | Data Type | Use Case |
|----------------|-----------------|-----------|----------|
| `SUSCAN_SOURCE_FORMAT_AUTO` | Various | Auto-detected | General file opening |
| `SUSCAN_SOURCE_FORMAT_RAW_FLOAT32` | `.raw`, `.cf32` | 32-bit float complex | High precision I/Q |
| `SUSCAN_SOURCE_FORMAT_RAW_UNSIGNED8` | `.u8`, `.cu8` | 8-bit unsigned complex | RTL-SDR format |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED8` | `.s8`, `.cs8` | 8-bit signed complex | Compact storage |
| `SUSCAN_SOURCE_FORMAT_RAW_SIGNED16` | `.s16`, `.cs16` | 16-bit signed complex | SDR hardware format |
| `SUSCAN_SOURCE_FORMAT_WAV` | `.wav` | WAV audio | Audio signal analysis |
| `SUSCAN_SOURCE_FORMAT_SIGMF` | `.sigmf-data`, `.sigmf-meta` | SigMF standard | Standardized RF recordings |

Sources: [Default/SourceConfig/FileSourcePage.cpp:79-307](), [Misc/FileViewer.cpp:17-24]()

### Export Format Support

Sample export supports multiple output formats:

**Export Formats**
- **WAV**: Audio file export for demodulated signals
- **RAW**: Raw I/Q complex data
- **MATLAB (.m)**: MATLAB/Octave script format  
- **MAT**: MATLAB 5.0 MAT-file format
- **CSV**: Comma-separated values for coherent channel data

Sources: [Misc/SigDiggerHelpers.cpp:177-297]()

## User Interface Components Reference

### Main Window Structure

```mermaid
graph TB
    subgraph "MainWindow Layout"
        MainWindow["MainWindow"]
        centralWidget["centralWidget"]
        mainTab["mainTab (QTabWidget)"]
        menuBar["menuBar"]
        mainToolBar["mainToolBar"]
        helpToolBar["helpToolBar"]
        statusBar["statusBar"]
    end
    
    subgraph "Menu Structure"
        menuFile["menuFile (&File)"]
        menuView["menuView (&View)"]
        menuHelp["menuHelp (&Help)"]
        menuStart["menuStart (Start...)"]
        menuBandPlans["menuBand_plans (Band plans)"]
    end
    
    MainWindow --> centralWidget
    centralWidget --> mainTab
    MainWindow --> menuBar
    MainWindow --> mainToolBar
    MainWindow --> helpToolBar
    MainWindow --> statusBar
    
    menuBar --> menuFile
    menuBar --> menuView
    menuBar --> menuHelp
    menuFile --> menuStart
    menuView --> menuBandPlans
```

**Main UI Component Properties**

| Component | Object Name | Type | Properties |
|-----------|-------------|------|------------|
| Main Tab Widget | `mainTab` | `QTabWidget` | `tabPosition: South`, `tabsClosable: true` |
| Main Toolbar | `mainToolBar` | `QToolBar` | `iconSize: 24x24`, `movable: false` |
| Help Toolbar | `helpToolBar` | `QToolBar` | Separate toolbar for help actions |
| Central Widget | `centralWidget` | `QWidget` | Contains main tab widget |

Sources: [ui/MainWindow.ui:1-372]()

### Action Reference

**File Menu Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Start Capture | `actionStart_capture` | - | `:/icons/start-shiki.png` |
| Stop Capture | `actionStop_capture` | - | `:/icons/stop-shiki.png` |
| Run | `actionRun` | `Ctrl+R` | `:/icons/start-capture.png` |
| Quit | `actionQuit` | `Ctrl+Q` | `:/icons/application-exit.png` |
| Import Profile | `actionImport_profile` | - | `:/icons/document-import.png` |
| Export Profile | `actionExport_profile` | - | `:/icons/document-export.png` |
| Quick Connect | `actionQuick_connect` | `Ctrl+U` | `:/icons/network-device.png` |
| Replay File | `actionReplayFile` | `Ctrl+O` | `:/icons/media-playback-start.png` |

**View Menu Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Devices | `actionDevices` | `Ctrl+D` | `:/icons/devices.png` |
| Panoramic Spectrum | `actionPanoramicSpectrum` | `Ctrl+P` | `:/icons/panspect.png` |
| Settings | `actionOptions` | `Ctrl+S` | `:/icons/preferences-16.png` |
| Full Screen | `action_Full_screen` | `F11` | - |
| Log Messages | `actionLogMessages` | `Ctrl+L` | - |
| Background Tasks | `action_Background_tasks` | - | - |

**Toolbar Actions**

| Action Name | Object Name | Shortcut | Icon Resource |
|-------------|-------------|----------|---------------|
| Settings | `actionSetup` | - | `:/icons/preferences.png` |
| Add Bookmark | `actionAddBookmark` | `Ctrl+B` | `:/icons/bookmark-new.png` |
| Manage Bookmarks | `actionManageBookmarks` | `Ctrl+M` | `:/icons/stock_bookmark.png` |
| About | `actionAbout` | - | `:/icons/about.png` |

Sources: [ui/MainWindow.ui:160-365]()

## Icon Resources Reference

### Icon Categories

```mermaid
graph TB
    subgraph "Application Icons"
        app_icon["icon-color.png"]
        app_alpha["icon-alpha.png"]
        app_pro["icon-pro.png"]
        about_icon["icon-color-about.png"]
        splash["splash.png"]
    end
    
    subgraph "Control Icons"
        start["start-capture.png"]
        start_shiki["start-shiki.png"]
        stop_shiki["stop-shiki.png"]
        run["system-run.png"]
        preferences["preferences.png"]
    end
    
    subgraph "File Operations"
        import_doc["document-import.png"]
        export_doc["document-export.png"]
        save_doc["document-save.png"]
        media_start["media-playback-start.png"]
        media_stop["media-playback-stop.png"]
    end
    
    subgraph "Device Icons"
        devices["devices.png"]
        devices_unavail["devices-unavail.png"]
        network_device["network-device.png"]
        network_unavail["network-device-unavail.png"]
    end
    
    subgraph "Inspector Icons"
        ask_inspector["ask-inspector.svg"]
        fsk_inspector["fsk-inspector.svg"]
        psk_inspector["psk-inspector.svg"]
        rms_inspector["rms-inspector.svg"]
    end
```

**Core Application Icons**

| Resource Path | Usage | Description |
|---------------|-------|-------------|
| `:/icons/icon-color.png` | Main window icon | Primary application icon |
| `:/icons/splash.png` | Splash screen | Startup splash image |
| `:/icons/about.png` | About dialog | Help/about icon |
| `:/icons/preferences.png` | Settings | Main preferences icon |
| `:/icons/start-capture.png` | Run action | Capture start button |

**Inspector Type Icons**

| Resource Path | Inspector Type | Format |
|---------------|----------------|--------|
| `:/icons/ask-inspector.svg` | ASK modulation | SVG vector |
| `:/icons/fsk-inspector.svg` | FSK modulation | SVG vector |
| `:/icons/psk-inspector.svg` | PSK modulation | SVG vector |
| `:/icons/rms-inspector.svg` | RMS measurement | SVG vector |

**Audio Demodulation Icons**

| Resource Path | Demod Type | Format |
|---------------|------------|--------|
| `:/icons/am.svg` | AM demod | SVG vector |
| `:/icons/fm.svg` | FM demod | SVG vector |
| `:/icons/usb.svg` | USB demod | SVG vector |
| `:/icons/lsb.svg` | LSB demod | SVG vector |
| `:/icons/raw.svg` | Raw I/Q | SVG vector |
| `:/icons/nodemod.svg` | No demod | SVG vector |

Sources: [icons/Icons.qrc:1-66]()

## Palette and Color Management

### Palette System Reference

```mermaid
graph TB
    subgraph "Palette Management"
        SigDiggerHelpers_pal["SigDiggerHelpers"]
        deserializePalettes["deserializePalettes()"]
        populatePaletteCombo["populatePaletteCombo()"]
        getPalette["getPalette()"]
        getPaletteIndex["getPaletteIndex()"]
    end
    
    subgraph "Built-in Palettes"
        suscan_palette["Suscan palette"]
        gqrx_palette["Gqrx palette"]
        wf_gradient["wf_gradient (DefaultGradient)"]
    end
    
    subgraph "Suscan Integration"
        Singleton["Suscan::Singleton"]
        getFirstPalette["getFirstPalette()"]
        getLastPalette["getLastPalette()"]
    end
    
    SigDiggerHelpers_pal --> deserializePalettes
    deserializePalettes --> suscan_palette
    deserializePalettes --> gqrx_palette
    deserializePalettes --> Singleton
    
    suscan_palette --> wf_gradient
    gqrx_palette --> getGqrxPalette["getGqrxPalette()"]
    
    Singleton --> getFirstPalette
    Singleton --> getLastPalette
```

**Palette Management Functions**

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `deserializePalettes()` | Load built-in and Suscan palettes | `void` |
| `populatePaletteCombo(QComboBox*)` | Fill combo with palette options | `void` |
| `getPalette(int index)` | Get palette by index | `const Palette*` |
| `getPalette(std::string name)` | Get palette by name | `const Palette*` |
| `getPaletteIndex(std::string name)` | Find palette index by name | `int` |

**Built-in Palette Specifications**
- **Suscan**: Uses `wf_gradient` from `DefaultGradient.h`
- **Gqrx**: 5-level gradient (black→blue→cyan→yellow→red→white)
- **Custom**: Loaded from Suscan singleton configuration

Sources: [Misc/SigDiggerHelpers.cpp:300-428]()

## Timezone Management

### Timezone Stack Operations

The helpers provide timezone management for time-sensitive operations:

```cpp
void pushLocalTZ()      // Push local timezone
void pushUTCTZ()        // Push UTC timezone  
void pushTZ(const char *tz)  // Push specific timezone
bool popTZ()            // Pop timezone from stack
```

**Timezone Management Features:**
- Stack-based timezone switching
- Preserves original `TZ` environment variable
- Handles null timezone environments
- Automatic `tzset()` calls after changes

Sources: [Misc/SigDiggerHelpers.cpp:442-504]()

## Configuration Capability Constants

### Source Configuration Permissions

File-based sources have restricted capabilities compared to hardware sources:

```mermaid
graph TB
    subgraph "Permission Constants"
        PERM_ALL["SUSCAN_ANALYZER_PERM_ALL"]
        PERM_SET_BW["SUSCAN_ANALYZER_PERM_SET_BW"]
        PERM_SET_ANTENNA["SUSCAN_ANALYZER_PERM_SET_ANTENNA"]
        PERM_SET_PPM["SUSCAN_ANALYZER_PERM_SET_PPM"]
        PERM_SET_AGC["SUSCAN_ANALYZER_PERM_SET_AGC"]
    end
    
    subgraph "File Source Restrictions"
        no_bw["No bandwidth control"]
        no_antenna["No antenna selection"]
        no_ppm["No PPM correction"]
        no_agc["No AGC control"]
    end
    
    PERM_ALL --> FileCapabilities["File Source Capabilities"]
    FileCapabilities --> no_bw
    FileCapabilities --> no_antenna
    FileCapabilities --> no_ppm
    FileCapabilities --> no_agc
    
    PERM_SET_BW -.-> no_bw
    PERM_SET_ANTENNA -.-> no_antenna
    PERM_SET_PPM -.-> no_ppm
    PERM_SET_AGC -.-> no_agc
```

**File Source Capability Mask**
```cpp
uint64_t perms = SUSCAN_ANALYZER_PERM_ALL;
perms &= ~SUSCAN_ANALYZER_PERM_SET_BW;
perms &= ~SUSCAN_ANALYZER_PERM_SET_ANTENNA;
perms &= ~SUSCAN_ANALYZER_PERM_SET_PPM;
perms &= ~SUSCAN_ANALYZER_PERM_SET_AGC;
```

Sources: [Default/SourceConfig/FileSourcePage.cpp:158-169]()

---

