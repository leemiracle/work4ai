<!-- source: DeepWiki mcp.deepwiki.com · repo SuperTux/supertux · page 9 Add-on System · fetched 2026-11-12 -->

# Add-on System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/images/engine/fonts/shadow.png
- data/images/engine/fonts/white.png
- src/addon/addon.cpp
- src/addon/addon.hpp
- src/addon/addon_manager.cpp
- src/addon/addon_manager.hpp
- src/addon/downloader.cpp
- src/addon/downloader.hpp
- src/supertux/menu/addon_browse_menu.cpp
- src/supertux/menu/addon_browse_menu.hpp
- src/supertux/menu/addon_menu.cpp
- src/supertux/menu/addon_menu.hpp
- src/supertux/menu/addon_preview_menu.cpp
- src/supertux/menu/addon_preview_menu.hpp
- src/supertux/menu/menu_storage.cpp
- src/supertux/menu/menu_storage.hpp
- src/util/file_system.cpp
- src/util/file_system.hpp
- tools/build-addon-index.py
- tools/font-add-border.py
- tools/levelconverter-0.0.6_0.0.7.py
- tools/levelconverter-0.1.3_0.2.0.pl
- tools/levelconverter-0.1.3_0.2.0.scm
- tools/sexpr.py
- tools/upload_supertux_wiki.sh

</details>



The Add-on System in SuperTux is designed to extend the game with additional content such as new worlds, levels, language packs, and resource packs. It provides a full management lifecycle for add-ons including discovery, downloading, installation, enabling/disabling, updating, and uninstallation.

This page offers a high-level overview of how add-ons work in SuperTux, how they are integrated with the rest of the system, and how you can create and manage them. Detailed technical information on the core classes and networking are provided in the child pages:
- [AddonManager & Repository](#9.1)
- [Downloader & Networking](#9.2)

---

## 9.1 How Add-ons Work

### Overview

Add-ons in SuperTux allow users to extend the game with various kinds of content. The system manages add-ons as packages with metadata and content, integrating them into the game through the PhysFS virtual filesystem.

The central component managing add-ons is the **AddonManager** class. It maintains information about both installed add-ons on the local machine and available add-ons in the online repository. It interacts with the **Downloader** class to fetch add-ons from the network and controls add-on installation, enabling, disabling, and uninstallation. The user interface for add-on management is provided by menus such as **AddonMenu**, **AddonBrowseMenu**, and **AddonPreviewMenu**.

---

### Core Classes and Their Roles

```mermaid
classDiagram
    class AddonManager {
        - Downloader m_downloader
        - string m_addon_directory
        - string m_repository_url
        - AddonMap m_installed_addons
        - AddonMap m_repository_addons
        + get_installed_addons() vector~string~
        + get_repository_addons() vector~string~
        + request_install_addon(AddonId) TransferStatusListPtr
        + uninstall_addon(AddonId)
        + enable_addon(AddonId)
        + disable_addon(AddonId)
        + check_online()
    }

    class Addon {
        - string m_id
        - int m_version
        - Type m_type
        - string m_title
        - string m_author
        - string m_description
        - string m_url
        - string m_md5
        - bool m_enabled
        + get_id() string
        + get_version() int
        + get_type() Type
        + get_title() string
        + is_enabled() bool
    }

    class Downloader {
        - map~TransferId, Transfer~ m_transfers
        + download(string, string)
        + request_download(string, string) TransferStatusPtr
        + update()
    }

    class TransferStatus {
        + file string
        + dltotal int
        + dlnow int
        + abort()
        + then(callback)
    }

    class AddonMenu {
        - vector~string~ m_installed_addons
        - unique_ptr~bool[]~ m_addons_enabled
        + check_for_updates()
        + menu_action(MenuItem&)
        + refresh()
    }

    AddonManager --> Downloader : uses
    AddonManager --> Addon : manages
    AddonMenu --> AddonManager : uses
    Downloader --> TransferStatus : creates
```

The **Addon** class encapsulates metadata information about a single add-on, such as its ID, version, type, author, URL, dependencies, and enabled status.

The **Downloader** handles network requests for downloading add-ons and their metadata, providing progress state through **TransferStatus**.

The **AddonMenu** is the primary user interface listing installed add-ons, available updates, and options to browse or install add-ons.

Sources: [src/addon/addon_manager.hpp:35-117](), [src/addon/addon.hpp:26-121](), [src/addon/downloader.hpp:34-114](), [src/supertux/menu/addon_menu.hpp:24-53]()

---

### Add-on Types Supported

SuperTux supports a variety of add-on types, each serving distinct purposes:

| Add-on Type       | Description                        |
|-------------------|----------------------------------|
| `WORLD`           | Complete new worlds with levels  |
| `WORLDMAP`        | Customized world maps             |
| `LEVELSET`        | Collections of levels             |
| `LANGUAGEPACK`    | Translation localizations         |
| `RESOURCEPACK`    | Graphics, sounds, other assets   |
| `WEAKRESOURCEPACK`| Low-priority resource packs      |
| `ADDON`           | General add-ons                  |

Sources: [src/addon/addon.hpp:32-41](), [src/addon/addon.cpp:34-96]()

---

## 9.2 Add-on Downloading and Installation

### Installation Workflow

The add-on installation process typically follows these steps:

1. **User Requests Installation**: Via menus, the user chooses an add-on to install.
2. **Download**: The AddonManager uses Downloader to fetch the add-on archive from the URL specified in the add-on metadata.
3. **Verification**: After download, the MD5 checksum is calculated and matched against the expected hash for integrity verification.
4. **Mounting & Loading Metadata**: The add-on archive is mounted with PhysFS, and metadata is loaded and parsed to confirm its contents.
5. **Dependency Resolution**: Dependencies listed in the add-on metadata are identified and requested for installation if needed.
6. **Enablement**: The add-on is enabled to be used by the game, mounting its contents and refreshing resource managers.

```mermaid
sequenceDiagram
    participant User
    participant AddonMenu
    participant AddonManager
    participant Downloader
    participant FileSystem

    User->>AddonMenu: Select "Install Add-on"
    AddonMenu->>AddonManager: request_install_addon(addon_id)
    AddonManager->>Downloader: request_download(addon.get_url(), install_filename)
    Downloader-->>AddonManager: TransferStatusPtr
    AddonManager->>AddonManager: request_install_addon_dependencies(addon)
    AddonManager-->>AddonMenu: TransferStatusListPtr
    AddonMenu->>DownloadDialog: Show download progress
    Downloader->>FileSystem: Download to install_filename
    Downloader-->>AddonManager: Download complete
    AddonManager->>FileSystem: Calculate MD5 hash
    AddonManager->>AddonManager: Verify MD5 matches repository_addon.get_md5()
    AddonManager->>FileSystem: Mount add-on to scan for info
    AddonManager->>AddonManager: add_installed_archive(install_filename, md5)
    AddonManager->>AddonManager: enable_addon(repository_addon.get_id())
    AddonManager-->>AddonMenu: Installation complete
    AddonMenu-->>User: Show success message
```

This process ensures safe and verified integration of new content while automatically managing dependencies.

Sources: [src/addon/addon_manager.cpp:294-365](), [src/addon/addon_manager.cpp:415-444](), [src/supertux/menu/addon_menu.cpp:164-204]()

---

### Enabling and Disabling Add-ons

Once installed, add-ons can be enabled or disabled:

- Enabling mounts the add-on archive via PhysFS so game data can be loaded.
- Disabling unmounts the add-on, making its content no longer accessible.
- Only one resource pack can be active at any time to avoid conflicts.
- Language packs require a game restart to become fully applied due to translation setup.

The AddonManager manages these transitions and signals resource managers to reload resources when add-ons are enabled or disabled.

Sources: [src/addon/addon_manager.cpp:536-618]()

---

### Uninstallation

Uninstallation removes an add-on by:

1. Disabling the add-on if currently enabled.
2. Removing its archive file from the add-on directory.
3. Updating internal lists to no longer include the add-on.

Sources: [src/addon/addon_manager.cpp:462-485]()

---

## 9.3 Add-on Repository and Update Checks

SuperTux uses an online repository to host add-ons. The repository file is a plain text `.nfo` file containing metadata about available add-ons, including IDs, versions, URLs, and dependencies.

### Checking for Updates

Players can check for updates to their installed add-ons by downloading the latest repository index and comparing versions and checksums.

```mermaid
sequenceDiagram
    participant User
    participant AddonMenu
    participant AddonManager
    participant Downloader
    
    User->>AddonMenu: Click "Check for updates"
    AddonMenu->>AddonManager: request_check_online()
    AddonManager->>Downloader: request_download(m_repository_url, ADDON_INFO_PATH)
    Downloader-->>AddonManager: TransferStatusPtr
    AddonManager-->>AddonMenu: TransferStatusPtr
    AddonMenu->>DownloadDialog: Show download progress
    Downloader-->>AddonManager: Download complete
    AddonManager->>AddonManager: parse_addon_infos(ADDON_INFO_PATH)
    AddonManager->>AddonManager: Update m_repository_addons
    AddonManager-->>AddonMenu: Update check complete
    AddonMenu->>AddonMenu: refresh()
    AddonMenu-->>User: Show updated add-on list
```

Sources: [src/addon/addon_manager.cpp:264-292](), [src/supertux/menu/addon_menu.cpp:206-232](), [src/addon/addon_manager.cpp:865-911]()

---

## 9.4 User Interface Integration

The add-on system includes several menu classes facilitating user interaction:

- **AddonMenu**: Lists installed add-ons, their enabled status, and available updates. Supports enabling/disabling/uninstalling add-ons and triggers update checks.
- **AddonBrowseMenu**: Allows browsing the online repository and installing add-ons.
- **AddonPreviewMenu**: Shows detailed add-on information and allows installation/uninstallation actions.
- **DownloadDialog**: Visualizes download progress of add-ons and shows error messages if needed.

```mermaid
flowchart TD
    MainMenu["Main Menu"] --> OptionsMenu["Options Menu"]
    OptionsMenu --> ExtrasMenu["Extras Menu"]
    ExtrasMenu --> AddonsMenu["Add-ons Menu (AddonMenu)"]
    ExtrasMenu --> LangPackMenu["Language Packs Menu (AddonMenu)"]
    
    AddonsMenu --> BrowseAddons["Browse Add-ons (AddonBrowseMenu)"]
    AddonsMenu --> InstallFromFile["Install from File (AddonFileInstallMenu)"]
    AddonsMenu --> CheckForUpdates["Check for Updates"]
    AddonsMenu --> ViewAddon["View Add-on (AddonPreviewMenu)"]
    
    BrowseAddons --> ViewRepositoryAddon["View Repository Add-on (AddonPreviewMenu)"]
    
    ViewAddon --> EnableAddon["Enable Add-on"]
    ViewAddon --> DisableAddon["Disable Add-on"]
    ViewAddon --> UninstallAddon["Uninstall Add-on"]
    
    ViewRepositoryAddon --> InstallAddon["Install Add-on"]
    
    InstallAddon --> DownloadDialog["Download Dialog"]
    CheckForUpdates --> DownloadDialog
```

Sources: [src/supertux/menu/addon_menu.cpp:40-205](), [src/supertux/menu/menu_storage.cpp:23-83]()

---

## 9.5 Special Add-on Types

### Language Packs

Language packs provide translations for the game and are treated specially:

- Enabling may require a game restart.
- When the user selects a new language unsupported by SuperTux core, the system automatically looks for and suggests related language packs.
- Language packs contribute directories to the dictionary manager for translation lookups.

```mermaid
sequenceDiagram
    participant User
    participant LanguageMenu
    participant AddonManager
    participant DictionaryManager
    
    User->>LanguageMenu: Change language
    LanguageMenu->>DictionaryManager: set_language(lang)
    LanguageMenu->>User: Refresh UI with new language
    
    alt Language is not English and language pack not installed
        LanguageMenu->>MenuManager: push_menu(LANGPACK_AUTO_UPDATE_MENU)
        MenuManager->>AddonBrowseMenu: Create langpacks_only=true
        AddonBrowseMenu->>User: Show language pack options
        User->>AddonBrowseMenu: Install language pack
        AddonBrowseMenu->>AddonManager: request_install_addon("language-pack")
        AddonManager-->>AddonBrowseMenu: Installation complete
        AddonManager->>DictionaryManager: Add language pack to search path
    end
```

Sources: [src/supertux/menu/language_menu.cpp:66-118](), [src/addon/addon_manager.cpp:578-580](), [src/addon/addon_manager.cpp:920-955]()

### Resource Packs

Resource packs provide custom graphics, sound, or other data that can override core game assets:

- Only one resource pack can be enabled at a time.
- When enabled, the resource pack overrides the base game resources by mounting its contents earlier in the PhysFS search path.

Sources: [src/addon/addon_manager.cpp:548-554]()

---

## 9.6 Add-on Development

Creating an add-on involves:

1. **Content Creation**: Build levels, worlds, graphics, scripts, or other assets.
2. **Metadata File**: Write a `.nfo` file describing the add-on’s ID, type, version, author, title, dependencies, and other info.
3. **Packaging**: Put content and metadata into a ZIP archive with a `.zip` file extension.
4. **Distribution**: Optionally submit the add-on to the official repository or share locally.
5. **Installation Support**: The AddonManager supports installing add-ons from local files as well for testing.

Supporting add-ons includes specifying dependencies, version numbers, and proper metadata so that the AddonManager can manage them correctly.

Sources: [src/addon/addon_manager.cpp:447-460](), [src/supertux/menu/addon_menu.cpp:179-181](), [src/addon/addon.cpp:124-191]()

---

## 9.7 Additional Integration Notes

### Configuration and Persistence

The AddonManager holds a reference to the vector of configured add-ons from the global configuration (`g_config->addons`). This allows enabling/disabling add-ons to persist between sessions.

### PhysFS Mounting

Add-ons are mounted and unmounted dynamically using PhysFS virtual filesystems, integrating external content directly into the game's file access mechanisms.

### Resource Refreshing

When add-ons that override game resources are enabled or disabled, the system forces relevant resource caches (textures, sounds) to reload so that changed content is reflected immediately.

---

## Summary

SuperTux's Add-on System is a powerful and flexible infrastructure that enables users and developers to extend the game with new worlds, languages, and assets. It includes:

- Centralized management through the **AddonManager**.
- Networked downloads through the **Downloader**.
- A variety of user interface menus for browsing, installing, and updating add-ons.
- Support for dependencies, version checks, and verification.
- Special handling for language and resource packs.
- Easy mechanisms for developers to create and distribute add-ons.

For detailed technical documentation on the core AddonManager, repository handling, and the downloader subsystem, refer to the child pages:
- [AddonManager & Repository](#9.1)
- [Downloader & Networking](#9.2)

---

# References

- [src/addon/addon_manager.cpp:1-221]()
- [src/addon/addon_manager.hpp:35-117]()
- [src/addon/addon.cpp:18-191]()
- [src/addon/addon.hpp:26-121]()
- [src/addon/downloader.cpp:1-273]()
- [src/addon/downloader.hpp:19-162]()
- [src/supertux/menu/addon_menu.cpp:1-193]()
- [src/supertux/menu/addon_menu.hpp:24-53]()
- [src/supertux/menu/addon_preview_menu.cpp:1-219]()
- [src/supertux/menu/menu_storage.cpp:1-212]()
- [src/util/file_system.cpp:1-267]()

---

