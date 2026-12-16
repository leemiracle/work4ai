<!-- source: DeepWiki mcp.deepwiki.com · repo Bioruebe/UniExtract2 · page 7 Update System · fetched 2026-11-16 -->

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [UniExtractUpdater.au3](UniExtractUpdater.au3)
- [UniExtractUpdater_Elevated.au3](UniExtractUpdater_Elevated.au3)
- [support/Deprecated/CreateUpdatePackage.au3](support/Deprecated/CreateUpdatePackage.au3)
- [support/Deprecated/Language_NameUpdate.au3](support/Deprecated/Language_NameUpdate.au3)
- [support/Deprecated/Language_SUpdate.au3](support/Deprecated/Language_SUpdate.au3)
- [support/Icons/Bioruebe.png](support/Icons/Bioruebe.png)

</details>



The Update System in Universal Extractor 2 is responsible for checking for, downloading, and installing updates to the main program and its helper binaries. It provides both automated update checks and manual update capabilities, with support for both stable and beta update channels.

## Overview

The Update System consists of two main components:
1. The update check functionality within the main Universal Extractor program
2. A dedicated updater application (`UniExtractUpdater.exe`) that handles the actual download and installation process

```mermaid
flowchart TD
    subgraph "Main Application"
        A["Update Check Function"]
    end
    
    subgraph "Update System"
        B["UniExtractUpdater.exe"]
        C["UniExtractUpdater_NoAdmin.exe"]
        D["Update Server"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> D
```

Sources: [UniExtractUpdater.au3:1-51](), [UniExtractUpdater_Elevated.au3:1-20]()

## Update Types

Universal Extractor 2's update system supports multiple types of updates:

1. **Main Program Updates**: Updates to the core executable (`UniExtract.exe`)
2. **Helper Binary Updates**: Updates to the various helper programs that Universal Extractor uses for extraction
3. **FFmpeg Updates**: Specific updates for the FFmpeg tool, which is used for multimedia file extraction

```mermaid
flowchart TD
    A["Update System"] --> B["Main Program Updates"]
    A --> C["Helper Binary Updates"]
    A --> D["FFmpeg Updates"]
    A --> E["Plugin Installation"]
    
    B --> F["UniExtract.exe"]
    C --> G["Various Helper Tools"]
    D --> H["FFmpeg.exe"]
    E --> I["Plugin Files"]
```

Sources: [UniExtractUpdater.au3:42-51]()

## Update Process

The update process follows a specific workflow to ensure safe and reliable updates:

```mermaid
sequenceDiagram
    participant User
    participant Main as "UniExtract.exe"
    participant Updater as "UniExtractUpdater.exe"
    participant Server as "Update Server"
    
    User->>Main: Check for updates
    Main->>Server: Request version information
    Server-->>Main: Provide available version
    
    alt New version available
        Main->>User: Notify of available update
        User->>Main: Confirm update
        Main->>Updater: Launch with appropriate flags
        Updater->>Main: Close main application
        Updater->>Server: Download update
        Server-->>Updater: Provide update files
        Updater->>Updater: Create backup of existing files
        Updater->>Updater: Install update
        Updater->>Main: Restart with "/afterupdate" flag
        Main->>User: Show update completed message
    end
```

Sources: [UniExtractUpdater.au3:53-61](), [UniExtractUpdater.au3:85-129]()

## Update Channels

Universal Extractor 2 provides two update channels:

1. **Stable Channel**: Contains officially released versions that have been thoroughly tested
2. **Beta Channel (Nightly Builds)**: Contains development versions with new features and fixes, but potentially less stable

Users can opt-in to the beta channel through the application preferences dialog.

```mermaid
flowchart TD
    A["Update System"] --> B["Stable Channel"]
    A --> C["Beta Channel"]
    
    B --> D["https://update.bioruebe.com/uniextract/data/"]
    C --> E["https://update.bioruebe.com/uniextract/nightly/"]
    
    F["User Preference"] --> |"Controls"| G["Channel Selection"]
    G --> A
```

Sources: [UniExtractUpdater.au3:27-28](), [README.md:91-94]()

## Implementation Details

### Update Checker

The update check functionality is integrated into the main Universal Extractor application. It can be triggered:
- Automatically when the application starts (configurable)
- Manually through the "Check for Updates" option in the Help menu

### Update Downloader

The actual download and installation of updates is handled by the `UniExtractUpdater.exe` application, which operates in two modes:

1. **Regular Mode** (`UniExtractUpdater_NoAdmin.exe`): Used for most updates
2. **Elevated Mode** (`UniExtractUpdater.exe`): Used when administrative privileges are needed (for updating system-protected files)

The updater performs the following key functions:

1. **Download files** with progress indication
2. **Create backups** of files being replaced
3. **Install updates** to appropriate locations
4. **Restart the application** after updating

### Command-Line Parameters

The updater responds to several command-line parameters that control its behavior:

| Parameter | Function |
|-----------|----------|
| `/main` | Updates the main executable |
| `/helper` | Updates helper binaries |
| `/ffmpeg` | Updates FFmpeg specifically |
| `/pluginst` | Installs plugins |
| `/nightly` | Uses the beta channel for updates |

Sources: [UniExtractUpdater.au3:38-51](), [UniExtractUpdater.au3:53-61](), [UniExtractUpdater.au3:62-83]()

## Download Mechanism

The update system uses a custom download function that provides visual feedback to the user:

```mermaid
flowchart TD
    A["_Download() Function"] --> B["Create Progress GUI"]
    B --> C["Get File Size"]
    C --> D["Create Backup if Required"]
    D --> E["Download File"]
    E --> F["Update Progress Bar"]
    F --> G["File Downloaded?"]
    G --> |"Yes"| H["Close GUI"]
    G --> |"No"| F
    H --> I["Verify Download"]
    I --> |"Success"| J["Remove Backup"]
    I --> |"Failure"| K["Restore Backup"]
    K --> L["Show Error Message"]
    J --> M["Return File Path"]
```

Sources: [UniExtractUpdater.au3:85-129](), [UniExtractUpdater.au3:131-133]()

## FFmpeg Update Process

FFmpeg updates follow a specific process due to the structure of FFmpeg releases:

```mermaid
flowchart TD
    A["_GetFFMPEG() Function"] --> B["Get FFmpeg URL"]
    B --> C["Download FFmpeg Package"]
    C --> D["Extract FFmpeg.exe"]
    D --> E["Move to Correct Directory"]
    E --> F["Download License Information"]
    F --> G["Restart Main Application"]
```

Sources: [UniExtractUpdater.au3:62-83]()

## Update Security

The Update System ensures security in several ways:

1. **File Backup**: Creates backups of files before replacing them
2. **Download Verification**: Verifies downloaded files before installation
3. **Elevated Mode**: Uses a dedicated elevated-privileges version for protected locations
4. **Official Sources**: Downloads updates only from official sources

## Best Practices

1. **Always use the built-in updater**  
   Do not manually replace files in the Universal Extractor program directory, as this can break the application.

2. **Check update logs**  
   After updating, review any logs to ensure the update completed successfully.

3. **Backup important settings**  
   Before updating, consider backing up custom settings if you've made significant customizations.

Sources: [README.md:48-55]()

## Troubleshooting

If you encounter issues with the update system:

1. **Update fails to download**  
   Ensure your internet connection is working and that firewall settings are not blocking the updater.

2. **Update fails to install**  
   Try running Universal Extractor as an administrator, as some installations may require elevated privileges.

3. **Application fails after update**  
   If the application fails to start after an update, try running the updater manually to repair the installation.

Sources: [UniExtractUpdater.au3:132-133]()

## Related Systems

For information about the Helper Binaries that may be updated through this system, see the [Helper Binaries](#6) page.

---

