<!-- source: DeepWiki mcp.deepwiki.com · repo WerWolv/ImHex · page 5 Settings & Localization · fetched 2026-11-16 -->

# Settings & Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/libimhex/include/hex/api/event_manager.hpp](lib/libimhex/include/hex/api/event_manager.hpp)
- [lib/libimhex/include/hex/ui/imgui_imhex_extensions.h](lib/libimhex/include/hex/ui/imgui_imhex_extensions.h)
- [lib/libimhex/source/api/content_registry.cpp](lib/libimhex/source/api/content_registry.cpp)
- [lib/libimhex/source/ui/imgui_imhex_extensions.cpp](lib/libimhex/source/ui/imgui_imhex_extensions.cpp)
- [plugins/builtin/romfs/lang/de_DE.json](plugins/builtin/romfs/lang/de_DE.json)
- [plugins/builtin/romfs/lang/en_US.json](plugins/builtin/romfs/lang/en_US.json)
- [plugins/builtin/romfs/lang/es_ES.json](plugins/builtin/romfs/lang/es_ES.json)
- [plugins/builtin/romfs/lang/hu_HU.json](plugins/builtin/romfs/lang/hu_HU.json)
- [plugins/builtin/romfs/lang/it_IT.json](plugins/builtin/romfs/lang/it_IT.json)
- [plugins/builtin/romfs/lang/ja_JP.json](plugins/builtin/romfs/lang/ja_JP.json)
- [plugins/builtin/romfs/lang/ko_KR.json](plugins/builtin/romfs/lang/ko_KR.json)
- [plugins/builtin/romfs/lang/pt_BR.json](plugins/builtin/romfs/lang/pt_BR.json)
- [plugins/builtin/romfs/lang/ru_RU.json](plugins/builtin/romfs/lang/ru_RU.json)
- [plugins/builtin/romfs/lang/zh_CN.json](plugins/builtin/romfs/lang/zh_CN.json)
- [plugins/builtin/romfs/lang/zh_TW.json](plugins/builtin/romfs/lang/zh_TW.json)
- [plugins/builtin/source/content/settings_entries.cpp](plugins/builtin/source/content/settings_entries.cpp)
- [plugins/builtin/source/content/views/view_settings.cpp](plugins/builtin/source/content/views/view_settings.cpp)

</details>



## Purpose and Scope

This document provides a high-level parent overview of ImHex's configuration management, theming, font handling, and internationalization systems. The **Settings System** provides persistent storage and widget registration for user preferences. The **Localization System** manages multi-language support via JSON translation files, while the **Themes & Fonts** subsystem governs visual styling, typography, and icon assets.

- For details on settings registration, storage, and persistence, see [Settings System](#5.1).
- For details on multi-language support and translation keys, see [Localization](#5.2).
- For information about themes, color management, and font loaders, see [Themes & Fonts](#5.3).

---

## Settings System Overview

The settings architecture allows plugins and core modules to register configuration values organized into categories, subcategories, and individual entries [plugins/builtin/source/content/views/view_settings.cpp:32-46]. Settings are persisted in a centralized JSON file and support change propagation through callback APIs [lib/libimhex/source/api/content_registry.cpp:59-104].

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPref[""User Preferences & Configuration""]
        UIWidgets[""Settings UI & Widgets""]
    end

    subgraph "Code Entity Space"
        ContentRegistrySettings[""ContentRegistry::Settings""]
        SettingsJson[""settings.json Storage""]
        ViewSettings[""ViewSettings::drawContent()""]
        Widgets[""ContentRegistry::Settings::Widgets::Widget""]
    end

    UserPref --> ContentRegistrySettings
    ContentRegistrySettings --> SettingsJson
    UIWidgets --> ViewSettings
    ViewSettings --> Widgets
```
Sources: [lib/libimhex/source/api/content_registry.cpp:59-125](), [plugins/builtin/source/content/views/view_settings.cpp:54-143]()

For deeper technical details on settings storage, change propagation, and UI widgets like `ScalingWidget` or `KeybindingWidget`, see [Settings System](#5.1).

---

## Localization System Overview

ImHex provides robust multi-language support using hierarchical JSON translation files stored per plugin [plugins/builtin/romfs/lang/en_US.json:1-81]. Strings are retrieved in code using custom user-defined literals and helper functions [plugins/builtin/source/content/settings_entries.cpp:81-83].

```mermaid
graph TD
    subgraph "Natural Language Space"
        MultiLang[""Multi-Language Support""]
        TranslationStrings[""Localized UI Strings""]
    end

    subgraph "Code Entity Space"
        RomfsLang[""romfs/lang/*.json Files""]
        LangLiteral["""_lang" Literal""]
        LangHelper[""Lang() Function""]
    end

    MultiLang --> RomfsLang
    RomfsLang --> LangLiteral
    TranslationStrings --> LangHelper
```
Sources: [plugins/builtin/romfs/lang/en_US.json:1-81](), [plugins/builtin/source/content/views/view_settings.cpp:72-92]()

For information on language file formats, maintenance scripts (`langtool.py`), and translation application flows, see [Localization](#5.2).

---

## Themes & Fonts Overview

Visual presentation is managed by the `ThemeManager`, which loads theme definitions and color palettes from JSON assets. Typography and icon rendering are handled via the fonts plugin, loading custom font assets and icon sets from `romfs` storage [lib/libimhex/source/ui/imgui_imhex_extensions.cpp:154-199].

For details on theme customization, color rules, and font loaders, see [Themes & Fonts](#5.3).

---

