<!-- source: DeepWiki mcp.deepwiki.com · repo openutau/OpenUtau · page 4 Voicebank System · fetched 2026-12-09 -->

# Voicebank System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenUtau.Core/Classic/ClassicSinger.cs](OpenUtau.Core/Classic/ClassicSinger.cs)
- [OpenUtau.Core/Classic/Frq.cs](OpenUtau.Core/Classic/Frq.cs)
- [OpenUtau.Core/Classic/VoiceBank.cs](OpenUtau.Core/Classic/VoiceBank.cs)
- [OpenUtau.Core/Classic/VoicebankConfig.cs](OpenUtau.Core/Classic/VoicebankConfig.cs)
- [OpenUtau.Core/Classic/VoicebankErrorChecker.cs](OpenUtau.Core/Classic/VoicebankErrorChecker.cs)
- [OpenUtau.Core/Classic/VoicebankFiles.cs](OpenUtau.Core/Classic/VoicebankFiles.cs)
- [OpenUtau.Core/Classic/VoicebankLoader.cs](OpenUtau.Core/Classic/VoicebankLoader.cs)
- [OpenUtau.Core/SingerManager.cs](OpenUtau.Core/SingerManager.cs)
- [OpenUtau.Core/Ustx/USinger.cs](OpenUtau.Core/Ustx/USinger.cs)
- [OpenUtau.Core/Vogen/VogenSinger.cs](OpenUtau.Core/Vogen/VogenSinger.cs)
- [OpenUtau.Test/Classic/VoicebankConfigTest.cs](OpenUtau.Test/Classic/VoicebankConfigTest.cs)

</details>



The Voicebank System is responsible for the discovery, loading, and management of singers across various formats. It abstracts different engine requirements (Classic UTAU, DiffSinger, Enunu, etc.) into a unified `USinger` interface used by the rest of the application.

## System Overview

The system is centered around the `SingerManager`, which acts as a singleton registry for all available singers. Voicebanks are discovered via filesystem crawlers and instantiated into concrete implementations of the `USinger` base class.

### Code Entity Relationship

The following diagram illustrates how the high-level voicebank concepts map to specific classes and data structures within the codebase.

```mermaid
graph TD
    subgraph "Singer Discovery & Management"
        A["SingerManager"] -- "manages" --> B["USinger"]
        A -- "uses" --> C["ClassicSingerLoader"]
        A -- "uses" --> D["VogenSingerLoader"]
    end

    subgraph "Concrete Implementations"
        B <|-- E["ClassicSinger"]
        B <|-- F["DiffSingerSinger"]
        B <|-- G["EnunuSinger"]
        B <|-- H["VogenSinger"]
    end

    subgraph "Data Storage"
        E -- "wraps" --> I["Voicebank"]
        I -- "contains" --> J["OtoSet"]
        J -- "contains" --> K["Oto"]
    end

    subgraph "Runtime Metadata"
        E -- "contains" --> L["UOto"]
        L -- "links to" --> M["USubbank"]
    end
```
**Sources:** [OpenUtau.Core/SingerManager.cs:15-17](), [OpenUtau.Core/Ustx/USinger.cs:196-196](), [OpenUtau.Core/Classic/ClassicSinger.cs:13-35](), [OpenUtau.Core/Classic/VoiceBank.cs:6-26]().

## Singer Discovery

Singers are discovered during application startup or via a manual refresh triggered in the UI. The `SingerManager` orchestrates this process by querying various loaders.

| Component | Responsibility | Key Method |
| :--- | :--- | :--- |
| `SingerManager` | Central registry and lifecycle management. | `SearchAllSingers()` [OpenUtau.Core/SingerManager.cs:28-43]() |
| `ClassicSingerLoader` | Scans directories for `character.txt` or `character.yaml`. | `FindAllSingers()` |
| `VoicebankLoader` | Deep or shallow directory enumeration for Classic banks. | `SearchAll()` [OpenUtau.Core/Classic/VoicebankLoader.cs:45-71]() |

### Discovery Logic
Discovery behavior depends on the `LoadDeepFolderSinger` preference. If enabled, the system performs a recursive search for `character.txt` files; otherwise, it only checks the immediate subdirectories of the defined singer paths [OpenUtau.Core/Classic/VoicebankLoader.cs:51-57]().

**Sources:** [OpenUtau.Core/SingerManager.cs:28-43](), [OpenUtau.Core/Classic/VoicebankLoader.cs:45-71]().

## Voicebank Loading and Validation

Once a voicebank is identified, its metadata is parsed to determine its `USingerType` and configuration.

### Type Detection
OpenUtau uses a priority-based detection system to identify the engine type:
1. **Explicit Type**: Defined in `character.yaml` via the `singer_type` field [OpenUtau.Core/Classic/VoicebankLoader.cs:92-94]().
2. **File Presence**: Detection based on specific config files:
    - `dsconfig.yaml` -> `DiffSinger` [OpenUtau.Core/Classic/VoicebankLoader.cs:101-102]()
    - `enuconfig.yaml` -> `Enunu` [OpenUtau.Core/Classic/VoicebankLoader.cs:99-100]()
3. **Fallback**: Defaults to `Classic` UTAU [OpenUtau.Core/Classic/VoicebankLoader.cs:104-105]().

### Error Checking
The `VoicebankErrorChecker` validates the integrity of the voicebank, ensuring that:
- Required files (e.g., `character.txt`) exist [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:35-40]().
- Audio files are valid 16-bit, 44.1kHz mono WAVs [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:120-137]().
- `oto.ini` parameters (Offset, Preutter, etc.) do not exceed the actual duration of the audio files [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:153-175]().

**Sources:** [OpenUtau.Core/Classic/VoicebankLoader.cs:79-117](), [OpenUtau.Core/Classic/VoicebankErrorChecker.cs:17-102]().

## Runtime Management

At runtime, the system manages memory and file access to ensure performance.

### Memory Management
The `SingerManager` tracks which singers are currently assigned to tracks in the active `UProject`. It provides a `ReleaseSingersNotInUse` method to free memory (e.g., unloading large ONNX models or OTO maps) for singers no longer in use [OpenUtau.Core/SingerManager.cs:109-127]().

### File Tracking and Caching
For Classic UTAU singers, the system utilizes several utility classes:
- **`OtoWatcher`**: Monitors the filesystem for changes to `oto.ini` and triggers reloads [OpenUtau.Core/Classic/ClassicSinger.cs:44-72]().
- **`VoicebankFiles`**: Manages temporary copies of source WAVs in the cache directory to prevent file locking issues during rendering [OpenUtau.Core/Classic/VoicebankFiles.cs:15-33]().
- **`OtoFrq`**: Handles the loading and interpolation of frequency files (`.frq`, `.mrq`) required for pitch-accurate rendering [OpenUtau.Core/Classic/Frq.cs:11-39]().

**Sources:** [OpenUtau.Core/SingerManager.cs:109-127](), [OpenUtau.Core/Classic/ClassicSinger.cs:61-76](), [OpenUtau.Core/Classic/VoicebankFiles.cs:15-33](), [OpenUtau.Core/Classic/Frq.cs:17-39]().

## Child Pages

For detailed technical specifications of the subsystems mentioned above, refer to the following pages:

*   **[Classic UTAU Voicebanks](#4.1)**: Deep dive into the `VoicebankLoader`, OTO parsing logic, encoding detection, and frequency file management.
*   **[Singer Manager & Package System](#4.2)**: Details on the `PackageManager`, voicebank installation from archives, and the UI workflows for managing singer search paths.

---

