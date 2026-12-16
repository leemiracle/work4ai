<!-- source: DeepWiki mcp.deepwiki.com · repo audacity/audacity · page 7 Nyquist Scripting and Plug-ins · fetched 2026-11-12 -->

# Nyquist Scripting and Plug-ins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- au3/libraries/au3-audio-devices/DeviceManager.cpp
- au3/libraries/au3-audio-devices/DeviceManager.h
- au3/libraries/au3-effects/EffectBase.h
- au3/libraries/au3-nyquist-effects/NyquistBase.cpp
- au3/libraries/au3-nyquist-effects/NyquistBase.h
- au3/libraries/au3-project-file-io/ProjectFileIO.cpp
- au3/libraries/au3-project/ProjectFormatVersion.cpp
- au3/libraries/au3-project/ProjectFormatVersion.h
- au3/libraries/au3-sentry-reporting/SentryReport.cpp
- au3/libraries/au3-wx-init/JournalRegistry.cpp
- au3/modules/import-export/mod-aup/ImportAUP.cpp
- au3/modules/import-export/mod-ffmpeg/ExportFFmpeg.cpp
- au3/src/ProjectFileManager.cpp
- share/nyquist-plug-ins/SpectralEditMulti.ny
- share/nyquist-plug-ins/SpectralEditParametricEQ.ny
- share/nyquist-plug-ins/SpectralEditShelves.ny
- share/nyquist-plug-ins/spectral-delete.ny
- src/effects/builtin/ibuiltineffectsviewregister.h
- src/effects/builtin_collection/common/generatoreffect.cpp
- src/effects/builtin_collection/common/generatoreffect.h
- src/effects/builtin_collection/common/generatoreffectmodel.cpp
- src/effects/nyquist/CMakeLists.txt
- src/effects/nyquist/internal/nyquisteffectsloader.h
- src/effects/nyquist/internal/nyquisteffectsrepository.cpp
- src/effects/nyquist/internal/nyquisteffectsrepository.h
- src/effects/nyquist/internal/nyquistpluginsscanner.cpp
- src/effects/nyquist/internal/nyquistpluginsscanner.h
- src/effects/nyquist/nyquisteffectsmodule.cpp
- src/effects/nyquist/nyquisteffectsmodule.h
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp
- src/effects/nyquist/nyquistprompt/nyquistpromptloader.h
- src/projectscene/internal/au3/trackviewtypeattachment.cpp
- src/spectrogram/internal/spectraleffectsregister.cpp
- src/spectrogram/internal/spectraleffectsregister.h
- src/spectrogram/ispectraleffectsregister.h

</details>



Nyquist is a high-level interpreted language for sound synthesis and analysis based on Lisp. In Audacity, it is used to implement a significant portion of the built-in effects, generators, and analyzers. The `nyquist` module provides the integration between the Audacity C++ core and the Nyquist runtime, allowing `.ny` scripts to be discovered, parsed, and executed as standard Audacity effects.

## High-Level Architecture

The Nyquist integration is managed by the `NyquistEffectsModule` [src/effects/nyquist/nyquisteffectsmodule.cpp:18-35](). It coordinates the discovery of plug-ins via a specialized scanner and manages the lifecycle of Nyquist-based audio processing. The module utilizes the legacy `au3-nyquist-effects` library [src/effects/nyquist/CMakeLists.txt:39]() to interface with the actual Nyquist interpreter (libnyquist).

### System Components and Code Entities

The following diagram illustrates how Nyquist-specific classes integrate into the broader Audacity effects framework, bridging the modern Qt-based frontend with the legacy Nyquist engine.

```mermaid
graph TD
    subgraph "Nyquist Module (src/effects/nyquist)"
        NEM["NyquistEffectsModule"]
        NER["NyquistEffectsRepository"]
        NPMR["NyquistPluginsMetaReader"]
        NPS["NyquistPluginsScanner"]
        NPES["NyquistParameterExtractorService"]
        NEL["NyquistEffectsLoader"]
    end

    subgraph "Legacy Bridge (au3/libraries/au3-nyquist-effects)"
        NB["NyquistBase"]
        NX["nyx.h (C Interface)"]
    end

    subgraph "UI Layer (src/effects/nyquist/nyquistprompt)"
        NPL["NyquistPromptLoader"]
        NPVM["NyquistPromptViewModel"]
    end

    NEM --> NER
    NEM --> NPL
    NER --> NPS
    NER --> NPMR
    NER --> NEL
    NPES -- "Extracts from" --> NB
    NB -- "Calls" --> NX
    NPVM -- "Executes" --> NB
```
Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:32-72](), [src/effects/nyquist/internal/nyquisteffectsrepository.h:13-33](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:56-113]()

## Plug-in Discovery and Metadata

Nyquist plug-ins are discovered by scanning specific directories for files with the `.ny` extension.

*   **Scanning**: The `NyquistPluginsScanner` [src/effects/nyquist/internal/nyquistpluginsscanner.h]() identifies script files on the filesystem and registers them with the `IAudioPluginsScannerRegister` [src/effects/nyquist/nyquisteffectsmodule.cpp:55-59](). The `NYQUIST_PROMPT_ID` is explicitly removed from the scanned paths to prevent it from being treated as a regular plugin [src/effects/nyquist/internal/nyquistpluginsscanner.cpp:9-15]().
*   **Metadata Parsing**: The `NyquistPluginsMetaReader` [src/effects/nyquist/internal/nyquistpluginsmetareader.h]() parses the header comments in `.ny` files. It extracts information such as `$type`, `$name`, and `$control` directives [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:108]().
*   **Type Mapping**: Nyquist script types are mapped to Audacity categories. For example, scripts can be identified as `EffectTypeTool` if they are interactive or marked as such [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:87-90]().

Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:55-65](), [src/effects/nyquist/internal/nyquistpluginsscanner.cpp:9-15](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:87-113]()

## UI Generation and Parameter Extraction

Unlike VST or Audio Unit plug-ins which may provide their own graphical interfaces, Nyquist plug-ins rely on Audacity to generate a UI based on the `$control` directives in the script.

### Parameter Mapping
The `NyquistParameterExtractorService` [src/effects/nyquist/nyquisteffectsmodule.cpp:117-120]() is responsible for converting legacy `NyqControl` objects [au3/libraries/au3-nyquist-effects/NyquistBase.h:45-67]() into the modern parameter structures used by the QML frontend.

| Nyquist Control Type | C++ Enum Symbol | Description |
| :--- | :--- | :--- |
| `NYQ_CTRL_INT` | `NYQ_CTRL_INT` | Integer slider/input |
| `NYQ_CTRL_FLOAT` | `NYQ_CTRL_FLOAT` | Floating point slider/input |
| `NYQ_CTRL_CHOICE` | `NYQ_CTRL_CHOICE` | Multi-choice dropdown |
| `NYQ_CTRL_STRING` | `NYQ_CTRL_STRING` | Text input field |
| `NYQ_CTRL_TIME` | `NYQ_CTRL_TIME` | Time duration input |
| `NYQ_CTRL_FILE` | `NYQ_CTRL_FILE` | System file picker |

Sources: [au3/libraries/au3-nyquist-effects/NyquistBase.h:32-43](), [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:254-270]()

## Nyquist Engine and Module
The core logic for script execution resides in the `NyquistEffectsModule`. It registers the `NyquistEffectsRepository` and handles the initialization of the Nyquist runtime environment, including the loading of `nyx` and `xlisp` components [au3/libraries/au3-nyquist-effects/NyquistBase.cpp:35-36]().

For details, see [Nyquist Engine and Module](#7.1).

## Built-in Nyquist Plug-ins
Audacity bundles a wide variety of Nyquist scripts in `share/nyquist-plug-ins/`. These include essential tools like **Adjustable Fade**, **Spectral Edit** tools, and **Rhythm Track**. These scripts are treated as first-class effects. The `NyquistEffectsRepository` also registers specific spectral tools (e.g., "DeleteSelection", "AmplifySelection") to the `ISpectralEffectsRegister` [src/effects/nyquist/internal/nyquisteffectsrepository.cpp:18-43]().

For details, see [Built-in Nyquist Plug-ins](#7.2).

## Nyquist Prompt
The Nyquist Prompt is a specialized effect that allows users to enter and execute Nyquist code directly. It is initialized via the `NyquistPromptLoader` [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:9-24](), which registers the `NyquistPromptEffect` as a built-in effect and exposes the `NyquistPromptViewModel` to the QML engine [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:18-21]().

Sources: [src/effects/nyquist/nyquisteffectsmodule.cpp:77-80](), [src/effects/nyquist/nyquistprompt/nyquistpromptloader.cpp:13-23]()

---

