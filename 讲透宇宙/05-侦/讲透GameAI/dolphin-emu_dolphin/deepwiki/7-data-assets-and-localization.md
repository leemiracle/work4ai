<!-- source: DeepWiki mcp.deepwiki.com · repo dolphin-emu/dolphin · page 7 Data, Assets, and Localization · fetched 2026-11-12 -->

# Data, Assets, and Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Externals/minizip-ng/CMakeLists.txt
- Externals/minizip-ng/exports.props
- Externals/minizip-ng/minizip-ng.vcxproj
- Languages/po/ar.po
- Languages/po/ca.po
- Languages/po/cs.po
- Languages/po/de.po
- Languages/po/el.po
- Languages/po/es.po
- Languages/po/fa.po
- Languages/po/fr.po
- Languages/po/hu.po
- Languages/po/it.po
- Languages/po/ja.po
- Languages/po/ko.po
- Languages/po/nl.po
- Languages/po/pl.po
- Languages/po/pt_BR.po
- Languages/po/ru.po
- Languages/po/tr.po
- Languages/po/zh_CN.po
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/AchievementModel.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/BooleanSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/StringSetting.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/DirectoryPicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/view/FilePicker.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/LoginDialog.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsActivityResultLaunchers.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/fragments/MenuFragment.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlay.kt
- Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/overlay/InputOverlayDrawableButton.kt
- Source/Android/app/src/main/res/layout/dialog_login.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_gc.xml
- Source/Android/app/src/main/res/menu/menu_overlay_controls_wii.xml
- Source/Android/app/src/main/res/values/arrays.xml
- Source/Android/app/src/main/res/values/strings.xml
- Source/Android/jni/AchievementAdapter.cpp
- Source/Core/Common/MinizipUtil.h
- Source/Core/DolphinQt/ResourcePackManager.cpp
- Source/Core/DolphinQt/ResourcePackManager.h
- Source/Core/UICommon/ResourcePack/Manager.cpp
- Source/Core/UICommon/ResourcePack/Manager.h
- Source/Core/UICommon/ResourcePack/ResourcePack.cpp
- Source/Core/UICommon/ResourcePack/ResourcePack.h

</details>



This page provides an overview of how Dolphin manages non-code assets, including system data files, game-specific configurations, user-provided graphics modifications, and the multi-platform localization system. Emulation requires a variety of support files—from Wii system binaries to post-processing shaders—which are organized within the `Data/Sys` directory and various user-facing resource systems.

## Game Settings and System Data

Dolphin utilizes a structured directory layout to manage internal assets and game-specific overrides. The core of this system resides in the `Data/Sys` directory, which contains essential files for emulation such as the `codehandler` binary (used for Gecko codes) and WiiTDB metadata for game identification.

Per-game configuration is handled through INI files. These files allow the emulator to apply specific patches, enable hacks, or configure hardware settings (like dual-core mode or GPU synchronicity) on a per-title basis. For features requiring strict integrity, such as RetroAchievements, the emulator references `ApprovedInis.json` to ensure that active patches do not compromise the achievement logic.

Additionally, the system includes a collection of post-processing shaders located in the `Shaders/` directory. These GLSL/Vulkan shaders allow users to apply visual filters like FXAA, cell shading, or CRT effects to the rendered output.

For details, see [Game Settings and System Data](#7.1).

**Sources:**
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt` (Game settings UI logic)
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/model/Settings.kt` (Settings data model)

## Resource Packs and Graphics Mods

Dolphin provides a robust system for users to enhance or modify game visuals without altering the original game files. This is primarily achieved through **Resource Packs** and the **Graphics Mod** system.

*   **Resource Packs:** Distributed as ZIP files containing a `manifest.json`. These packs can include high-resolution texture replacements and metadata for the `ResourcePackManager` [Source/Core/DolphinQt/ResourcePackManager.h]().
*   **Graphics Mods:** Managed by the `GraphicsModManager`, this system allows for custom pipeline actions and more complex asset overrides. It integrates with the `DirectFilesystemAssetLibrary` to watch for file changes in real-time, enabling a "live" modding workflow.
*   **Dynamic Input Textures:** A specialized system that allows the emulator to swap controller button prompts on-screen based on the actual input device being used by the player.

For details, see [Resource Packs and Graphics Mods](#7.2).

### Asset Management Architecture

The following diagram illustrates the relationship between the resource management classes and the file system.

**Asset Loading System**
```mermaid
graph TD
    subgraph "Code Entity Space"
        RPM["ResourcePackManager"]
        GMM["GraphicsModManager"]
        DFAL["DirectFilesystemAssetLibrary"]
        CAC["CustomAssetCache"]
    end

    subgraph "Natural Language Space (Filesystem)"
        RPZ["Resource Pack (.zip)"]
        TEX["Custom Textures"]
        MAN["manifest.json"]
    end

    RPM --> RPZ
    RPZ --> MAN
    GMM --> DFAL
    DFAL --> TEX
    TEX --> CAC
```

**Sources:**
- `Source/Core/UICommon/ResourcePack/ResourcePack.h` (Resource pack definitions)
- `Source/Core/UICommon/ResourcePack/Manager.h` (Resource manager interface)
- `Source/Core/DolphinQt/ResourcePackManager.cpp:1-50` (Qt implementation of resource management)

## Localization

Dolphin is localized into dozens of languages using two distinct workflows depending on the target platform.

### Desktop (Qt) Localization
The desktop frontend uses the Gettext `PO` file format. Translators contribute to files located in the `Languages/po/` directory (e.g., `pt_BR.po` [Languages/po/pt_BR.po:1-50](), `ja.po` [Languages/po/ja.po:1-50]()). The `update-source-strings.sh` script is used to synchronize the source code strings with the translation templates. At runtime, Dolphin loads the appropriate `.mo` (compiled PO) files based on the user's system settings.

### Android Localization
The Android app follows standard Android localization patterns using XML resources. Strings are defined in `strings.xml` [Source/Android/app/src/main/res/values/strings.xml:1-100]() and categorized lists (like region names or CPU core types) are stored in `arrays.xml` [Source/Android/app/src/main/res/values/arrays.xml:1-50]().

For details, see [Localization](#7.3).

### Localization Entity Mapping

**String Resource Mapping**
```mermaid
graph LR
    subgraph "Qt (Desktop)"
        PO["PO Files (Languages/po/)"]
        SRC["Source Code (TR() macros)"]
    end

    subgraph "Android"
        SXML["strings.xml"]
        AXML["arrays.xml"]
        SFP["SettingsFragmentPresenter"]
    end

    SRC -- "Extracted to" --> PO
    SFP -- "Loads via R.string" --> SXML
    SFP -- "Loads via R.array" --> AXML
```

| Component | Format | Location |
| :--- | :--- | :--- |
| Desktop Strings | Gettext PO | `Languages/po/*.po` |
| Android Strings | XML | `Source/Android/app/src/main/res/values/strings.xml` |
| Android Arrays | XML | `Source/Android/app/src/main/res/values/arrays.xml` |

**Sources:**
- `Source/Android/app/src/main/res/values/strings.xml:1-200` (Android string definitions)
- `Source/Android/app/src/main/res/values/arrays.xml:1-100` (Android array definitions)
- `Languages/po/fr.po:1-100` (Example PO file structure)
- `Source/Android/app/src/main/java/org/dolphinemu/dolphinemu/features/settings/ui/SettingsFragmentPresenter.kt:81-90` (Loading localized strings in Android UI)

---

