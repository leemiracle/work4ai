<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/android_world · page 6 Environment Setup and Configuration · fetched 2026-11-24 -->

# Environment Setup and Device Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [android_world/env/setup_device/apps.py](android_world/env/setup_device/apps.py)
- [android_world/env/setup_device/setup.py](android_world/env/setup_device/setup.py)
- [android_world/env/setup_device/setup_test.py](android_world/env/setup_device/setup_test.py)

</details>



This document explains how the Android World environment is set up and configured for testing autonomous agents. It covers the device configuration process, application installation, and app-specific setup procedures that prepare the environment for task execution.

For information about specific app configurations, see [App Installation and Configuration](#6.1).

## 1. Setup Architecture

The environment setup system in Android World is responsible for preparing the Android device for testing by installing and configuring necessary applications. The setup process is managed by a collection of classes organized in a hierarchical structure.

```mermaid
graph TD
    subgraph "Setup Process"
        setup_apps["setup_apps()"]
        maybe_install_app["maybe_install_app()"]
        setup_app["setup_app()"]
        download_apk["download_and_install_apk()"]
    end
    
    subgraph "App Setup Classes"
        AppSetup["AppSetup (Abstract Base Class)"]
        FirstPartyApps["First-Party Apps (Camera, Chrome, etc.)"]
        ThirdPartyApps["Third-Party Apps (Markor, VLC, etc.)"]
    end
    
    subgraph "Device Interaction"
        AdbUtils["adb_utils"]
        FileUtils["file_utils"]
        AppSnapshot["app_snapshot"]
    end
    
    setup_apps --> maybe_install_app
    setup_apps --> setup_app
    maybe_install_app --> download_apk
    download_apk --> AdbUtils
    
    AppSetup --> FirstPartyApps
    AppSetup --> ThirdPartyApps
    
    setup_app --> AppSetup
    setup_app --> AppSnapshot
    
    AppSetup --> AdbUtils
    AppSetup --> FileUtils
```

Sources: [android_world/env/setup_device/setup.py:65-136](), [android_world/env/setup_device/apps.py:65-87]()

The setup process begins with the `setup_apps()` function, which iterates through a list of apps and calls `maybe_install_app()` and `setup_app()` for each one. The `maybe_install_app()` function handles APK download and installation, while `setup_app()` performs app-specific setup tasks using the appropriate `AppSetup` subclass.

## 2. App Installation Process

Android World automates the installation of multiple applications required for testing. The installation process involves downloading APKs from a remote location and installing them on the device.

```mermaid
sequenceDiagram
    participant Setup as "setup.py"
    participant Apps as "apps.py"
    participant Remote as "GCS Bucket"
    participant Device as "Android Device"
    
    Setup->>Setup: setup_apps(env)
    loop For each app in _APPS
        Setup->>Setup: maybe_install_app(app, env)
        Setup->>Apps: download_app_data(apk_name)
        Apps->>Remote: Fetch APK
        Remote-->>Apps: Return APK file
        Apps-->>Setup: Return local APK path
        Setup->>Device: install_apk(path, env)
        alt Installation succeeds
            Device-->>Setup: Success
        else Installation fails
            Setup->>Apps: Try alternative APK (if available)
        end
    end
```

Sources: [android_world/env/setup_device/setup.py:71-112](), [android_world/env/setup_device/apps.py:39-62]()

The installation process follows these steps:

1. The `setup_apps()` function iterates through all applications defined in the `_APPS` tuple.
2. For each app, `maybe_install_app()` checks if the app has any APKs to install (first-party apps may not require APK installation).
3. The `download_app_data()` function downloads the APK from a Google Cloud Storage bucket if not already cached locally.
4. The APK is installed using ADB commands through the `install_apk()` function.
5. If installation fails, alternative APKs (if available) are tried to accommodate different device architectures.

## 3. App Configuration Process

After installation, each application requires specific configuration to ensure it works correctly within the Android World environment. This configuration is handled by app-specific setup classes that inherit from the `AppSetup` abstract base class.

```mermaid
classDiagram
    class AppSetup {
        <<abstract>>
        +apk_names: string[]
        +app_name: string
        +setup(env)
        +_copy_data_to_device(files, device_path, env)
    }
    
    class FirstPartyApps {
        +setup(env)
    }
    
    class ThirdPartyApps {
        +setup(env)
    }
    
    class SimpleApps {
        +setup(env)
    }
    
    class ComplexApps {
        +setup(env)
        -app_specific_configuration()
    }
    
    AppSetup <|-- FirstPartyApps
    AppSetup <|-- ThirdPartyApps
    ThirdPartyApps <|-- SimpleApps
    ThirdPartyApps <|-- ComplexApps
```

Sources: [android_world/env/setup_device/apps.py:65-114]()

The app configuration process involves:

1. Clearing any existing app data to ensure a clean state.
2. Granting necessary permissions (e.g., camera, storage, location).
3. Navigating through first-time setup screens (e.g., welcome screens, permission requests).
4. Setting default app preferences when needed.
5. Copying app-specific data files to the device (for apps that require pre-loaded content).
6. Taking a snapshot of the app's state for later restoration.

## 4. App-Specific Setup Examples

Different apps require different setup procedures. Here are examples of various setup processes:

### 4.1 Simple App Setup (Simple Calendar Pro)

```mermaid
graph TD
    subgraph "SimpleCalendarProApp Setup"
        launch["Launch app"]
        close["Close app"]
        grant["Grant permissions"]
    end
    
    launch --> close
    close --> grant
```

Sources: [android_world/env/setup_device/apps.py:311-341]()

The Simple Calendar Pro app requires minimal setup, just launching the app once and granting calendar permissions.

### 4.2 Complex App Setup (Simple Gallery Pro)

```mermaid
graph TD
    subgraph "SimpleGalleryProApp Setup"
        grant["Grant permissions (storage, media, notifications)"]
        launch["Launch app"]
        allFiles["Click 'All files'"]
        allowAccess["Click 'Allow access to manage all files'"]
        close["Close app"]
    end
    
    grant --> launch
    launch --> allFiles
    allFiles --> allowAccess
    allowAccess --> close
```

Sources: [android_world/env/setup_device/apps.py:364-397]()

The Simple Gallery Pro app requires more complex setup, including granting multiple permissions and navigating through setup dialogs.

### 4.3 Map App Setup (OsmAnd)

```mermaid
graph TD
    subgraph "OsmAndApp Setup"
        launch["Launch app"]
        skip["Click 'SKIP DOWNLOAD'"]
        grant["Grant permissions"]
        copyMaps["Copy map files to device"]
        setContext["Set security context for map files"]
        close["Close app"]
    end
    
    launch --> skip
    skip --> grant
    grant --> copyMaps
    copyMaps --> setContext
    setContext --> close
```

Sources: [android_world/env/setup_device/apps.py:508-594]()

The OsmAnd app requires a more complex setup, including copying map data files to the device and setting appropriate security contexts.

## 5. Supported Applications

Android World supports a variety of applications for testing, including both pre-installed (first-party) apps and third-party apps. The table below lists some of the supported applications:

| App Category | Applications |
|--------------|--------------|
| Communication | Simple SMS Messenger, Contacts, Dialer |
| Media | Simple Gallery Pro, VLC, Retro Music, Audio Recorder |
| Productivity | Simple Calendar Pro, Tasks, Joplin, Markor |
| Tools | Files, Chrome, Camera, Clock, Settings |
| Navigation | OsmAnd, Open Tracks |
| Other | Android World App, Clipper, MiniWob, Expense, Broccoli Recipe |

Sources: [android_world/env/setup_device/setup.py:36-63]()

The complete list of supported applications is defined in the `_APPS` tuple in [android_world/env/setup_device/setup.py:36-63]().

## 6. Device Configuration and Permissions

In addition to app setup, Android World also configures device-level settings and permissions to ensure proper functioning of the testing environment.

```mermaid
graph TD
    subgraph "Device Configuration"
        pressHome["Press home button"]
        setRoot["Set root if needed"]
        clearQuickSettings["Clear quick settings"]
    end
    
    subgraph "Permission Management"
        grantPermission["Grant app permissions"]
        setDefaultApp["Set default app"]
        allowSystemAlert["Allow system alert window"]
    end
    
    pressHome --> setRoot
    setRoot --> clearQuickSettings
    
    grantPermission --> setDefaultApp
    setDefaultApp --> allowSystemAlert
```

Sources: [android_world/env/setup_device/setup.py:115-135](), [android_world/env/setup_device/apps.py:123-134](), [android_world/env/setup_device/apps.py:400-427]()

Key device configuration tasks include:

1. Pressing the home button to ensure a clean start.
2. Setting root access if needed for certain operations.
3. Clearing quick settings to prevent UI navigation issues.
4. Granting various permissions to apps (e.g., camera, storage, location).
5. Setting default apps for certain actions (e.g., SMS messaging).
6. Allowing system alert windows for specific apps.

## 7. Extending with Custom Apps

To add support for a new application, you need to create a new class that inherits from `AppSetup` and implements the necessary setup logic.

```mermaid
graph TD
    subgraph "Creating Custom App Setup"
        createClass["Create new class inheriting from AppSetup"]
        defineProperties["Define apk_names and app_name"]
        implementSetup["Implement setup() method"]
        addToApps["Add to _APPS tuple in setup.py"]
    end
    
    createClass --> defineProperties
    defineProperties --> implementSetup
    implementSetup --> addToApps
```

Sources: [android_world/env/setup_device/apps.py:65-87](), [android_world/env/setup_device/setup.py:36-63]()

The basic template for adding a new app:

1. Create a new class that inherits from `AppSetup`.
2. Set the `apk_names` and `app_name` class variables.
3. Implement the `setup()` method to perform app-specific setup tasks.
4. Add the new class to the `_APPS` tuple in setup.py.

The setup method should handle any first-time setup dialogs, permission requests, and app-specific configuration needed for testing.

## 8. The Complete Setup Process

The overall environment setup process combines all the components described above into a comprehensive workflow.

```mermaid
flowchart TD
    subgraph "Environment Setup Process"
        startSetup["Start setup"]
        configDevice["Configure device"]
        installApps["Install apps"]
        setupApps["Setup apps"]
        saveSnapshots["Save app snapshots"]
        endSetup["End setup"]
    end
    
    startSetup --> configDevice
    configDevice --> installApps
    installApps --> setupApps
    setupApps --> saveSnapshots
    saveSnapshots --> endSetup
    
    subgraph "App Installation Details"
        checkApk["Check if app has APK"]
        downloadApk["Download APK"]
        installApk["Install APK"]
        tryAltApk["Try alternative APK"]
    end
    
    installApps --> checkApk
    checkApk -->|"Has APK"| downloadApk
    downloadApk --> installApk
    installApk -->|"Fails"| tryAltApk
    tryAltApk --> installApk
    
    subgraph "App Setup Details"
        clearData["Clear app data"]
        grantPerms["Grant permissions"]
        launchApp["Launch app"]
        handleDialogs["Handle setup dialogs"]
        copyData["Copy app data (if needed)"]
        closeApp["Close app"]
    end
    
    setupApps --> clearData
    clearData --> grantPerms
    grantPerms --> launchApp
    launchApp --> handleDialogs
    handleDialogs --> copyData
    copyData --> closeApp
    closeApp --> saveSnapshots
```

Sources: [android_world/env/setup_device/setup.py:115-136](), [android_world/env/setup_device/apps.py:78-87]()

The overall setup process follows these steps:

1. Configure the device by pressing the home button and setting root access if needed.
2. Install all required applications, attempting alternative APKs if installation fails.
3. Set up each application by:
   - Clearing existing app data
   - Granting necessary permissions
   - Launching the app
   - Handling first-time setup dialogs
   - Copying any required data files
   - Closing the app
4. Save snapshots of each app's state for later restoration.

This comprehensive setup ensures that the Android environment is consistently prepared for testing autonomous agents across various tasks and applications.

---

