<!-- source: DeepWiki mcp.deepwiki.com · repo google/android-classyshark · page 5 Update System · fetched 2026-11-16 -->

# Update System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java](ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java)
- [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java](ClassySharkWS/src/com/google/classyshark/updater/models/Release.java)
- [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java](ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java](ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java)
- [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java](ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java)
- [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java](ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java)
- [ClassySharkWS/src/resources/ic_update.png](ClassySharkWS/src/resources/ic_update.png)

</details>



The Update System in ClassyShark provides automated version checking and update capabilities. This component enables the application to detect when a new version is available on GitHub, notify users about available updates, and facilitate the download process. The system functions in both GUI and CLI modes, adapting its behavior accordingly.

## Overview

The Update System is designed to periodically check for new releases of ClassyShark against the GitHub repository. When a newer version is found, the system prompts the user to download the update and then manages the download process. After a successful download, the system notifies the user that the new version is available for use.

```mermaid
graph TD
    subgraph "Update System Components"
        UM["UpdateManager"]
        AD["AbstractDownloader"]
        GD["GuiDownloader"]
        CD["CliDownloader"]
        RM["Release Model"]
        RD["ReleaseDownloadData"]
        MSG["MessageRunnable"]
        NU["NamingUtils"]
    end

    UM -->|"creates"| AD
    AD -->|"extended by"| GD
    AD -->|"extended by"| CD
    AD -->|"uses"| RM
    RM -->|"contains"| RD
    GD -->|"uses"| MSG
    AD -->|"uses"| NU
    
    subgraph "External Systems"
        GH["GitHub API"]
        CS["ClassyShark Main App"]
    end
    
    CS -->|"initiates update check"| UM
    AD -->|"queries"| GH
    GH -->|"provides releases"| AD
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java](), [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java](), [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java](), [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java]()

## Core Components

### UpdateManager

The `UpdateManager` class serves as the entry point for update operations. It follows the singleton pattern and provides methods for checking updates in both GUI and CLI environments.

```java
// Key methods
public void checkVersionConsole() // Initiates version check in CLI mode
public void checkVersionGui()     // Initiates version check in GUI mode
```

The `UpdateManager` delegates the actual update checking and downloading to specialized downloaders based on the application mode.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:29-59]()

### Downloader Hierarchy

The update system implements a hierarchy of downloaders to handle different UI modes:

```mermaid
classDiagram
    class AbstractDownloader {
        -Release current
        +checkNewVersion()
        +onReleaseReceived(Release)
        +warnAboutNew(Release)*
        +onReleaseDownloaded(File, Release)*
    }
    
    class GuiDownloader {
        -static AbstractDownloader instance
        +warnAboutNew(Release)
        +onReleaseDownloaded(File, Release)
        +getInstance()
    }
    
    class CliDownloader {
        -static AbstractDownloader instance
        +warnAboutNew(Release)
        +onReleaseDownloaded(File, Release)
        +getInstance()
    }
    
    AbstractDownloader <|-- GuiDownloader
    AbstractDownloader <|-- CliDownloader
```

- **AbstractDownloader**: Defines common functionality for both GUI and CLI downloaders
- **GuiDownloader**: Handles updates in graphical interface mode, showing dialogs for user interaction
- **CliDownloader**: Manages updates in command-line mode, using console for user prompts

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:31-65](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:28-46](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:28-61]()

### Release Model

The `Release` class represents a GitHub release and provides mechanisms to compare versions and extract download information.

Key features:
- Version comparison (`isNewerThan` method)
- Changelog access
- Download URL extraction

The class works with `ReleaseDownloadData` to access the binary download URL.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:29-111](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java:21-47]()

## Update Process Workflow

The update process follows different paths depending on whether ClassyShark is running in GUI or CLI mode:

```mermaid
sequenceDiagram
    participant UM as UpdateManager
    participant AD as AbstractDownloader
    participant GD as GuiDownloader
    participant CD as CliDownloader
    participant GH as GitHub API
    participant User
    
    alt GUI Mode
        User->>UM: Trigger update check
        UM->>UM: checkVersionGui()
        UM->>GD: getDownloaderFrom(true)
        GD->>GH: checkNewVersion()
        GH-->>GD: latest release data
        
        alt New Version Available
            GD->>User: Show update dialog
            User->>GD: Confirm download
            GD->>GH: Download new version
            GH-->>GD: JAR file
            GD->>User: Show success with changelog
        end
    else CLI Mode
        User->>UM: Trigger update check
        UM->>UM: checkVersionConsole()
        UM->>CD: getDownloaderFrom(false)
        CD->>GH: checkNewVersion()
        GH-->>CD: latest release data
        
        alt New Version Available
            CD->>User: Prompt for download (y/N)
            User->>CD: Respond "y"
            CD->>GH: Download new version
            GH-->>CD: JAR file
            CD->>User: Display download location
        end
    end
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:39-58](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:34-64](), [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:33-41](), [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:33-55]()

## GUI Mode Updates

In GUI mode, the update system provides visual feedback using Swing dialogs:

1. When a new version is found, no confirmation is required (the `warnAboutNew` method in `GuiDownloader` always returns true)
2. After download, a dialog displays showing:
   - New version name
   - Changelog from GitHub
   - Uses an update icon from resources

```java
// Message dialog creation in GUI mode
void onReleaseDownloaded(File file, Release release) {
    SwingUtilities.invokeLater(new MessageRunnable(release.getReleaseName(), release.getChangelog()));
}
```

The `MessageRunnable` class builds the notification dialog with:
- Title: "New ClassyShark version [version]"
- Body: Download notification and full changelog

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/GuiDownloader.java:33-41](), [ClassySharkWS/src/com/google/classyshark/updater/networking/MessageRunnable.java:21-45]()

## CLI Mode Updates

In command-line mode, the update process is more interactive:

1. When a new version is found, user is prompted with:
   - Release name
   - Changelog
   - Download confirmation (y/N)
2. After download, a console message displays:
   - New version information
   - File path to the downloaded JAR

```java
// User prompt in CLI mode
boolean warnAboutNew(Release release) {
    String message = "New ClassyShark version available!\n" +
            release.getReleaseName() + "\n" +
            release.getChangelog() + "\n" +
            "Do you wish to download it? (y/N)";

    System.out.println(message);
    Scanner scanner = new Scanner(System.in);

    return scanner.next().equalsIgnoreCase("y");
}
```

Sources: [ClassySharkWS/src/com/google/classyshark/updater/networking/CliDownloader.java:33-56]()

## Version Comparison Logic

The update system determines whether a version is newer by comparing version numbers in `Release.isNewerThan()`:

```java
public boolean isNewerThan(Release other) {
    return getMajorVersion() > other.getMajorVersion() ||
           getMajorVersion() == other.getMajorVersion() && getMinorVersion() > other.getMinorVersion();
}
```

This comparison:
1. First checks if the major version is higher
2. If major versions are equal, checks if minor version is higher

The current version is represented by a `Release` object initialized with the application's current version.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:83-86](), [ClassySharkWS/src/com/google/classyshark/updater/networking/AbstractDownloader.java:32]()

## File Naming and Storage

Downloaded updates are saved with a filename containing:
- "ClassyShark" prefix
- Creation date timestamp (from GitHub release)
- ".jar" extension

The file is saved in the same directory as the running application.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/utils/NamingUtils.java:30-38]()

## Integration with GitHub API

The update system queries the GitHub API to retrieve release information. While the actual API implementation is not visible in the provided files, the system expects:

1. Release metadata that includes:
   - Version name
   - Creation date
   - Changelog (body)
   - Download assets

2. Binary assets attached to releases that contain the JAR file

The system deserializes this information using the GSON library, as indicated by the `@SerializedName` annotations in the model classes.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/models/Release.java:31-37](), [ClassySharkWS/src/com/google/classyshark/updater/models/ReleaseDownloadData.java:23-24]()

## Using the Update System

To initiate an update check programmatically:

```java
// For GUI applications
UpdateManager.getInstance().checkVersionGui();

// For CLI applications
UpdateManager.getInstance().checkVersionConsole();
```

These methods will trigger the update check process in the appropriate mode.

Sources: [ClassySharkWS/src/com/google/classyshark/updater/UpdateManager.java:36-46]()

---

