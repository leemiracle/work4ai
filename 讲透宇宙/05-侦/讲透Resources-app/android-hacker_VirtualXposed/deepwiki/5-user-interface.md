<!-- source: DeepWiki mcp.deepwiki.com · repo android-hacker/VirtualXposed · page 5 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java](VirtualApp/app/src/main/java/io/virtualapp/delegate/MyTaskDescDelegate.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java](VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java)
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java](VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java)
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java](VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java)
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java](VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java)
- [VirtualApp/app/src/main/res/layout/activity_splash.xml](VirtualApp/app/src/main/res/layout/activity_splash.xml)
- [VirtualApp/app/src/main/res/values-es/strings.xml](VirtualApp/app/src/main/res/values-es/strings.xml)
- [VirtualApp/app/src/main/res/values-fr/strings.xml](VirtualApp/app/src/main/res/values-fr/strings.xml)
- [VirtualApp/app/src/main/res/values-pt-rBR/strings.xml](VirtualApp/app/src/main/res/values-pt-rBR/strings.xml)
- [VirtualApp/app/src/main/res/values-ru/strings.xml](VirtualApp/app/src/main/res/values-ru/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rCN/strings.xml](VirtualApp/app/src/main/res/values-zh-rCN/strings.xml)
- [VirtualApp/app/src/main/res/values-zh-rTW/strings.xml](VirtualApp/app/src/main/res/values-zh-rTW/strings.xml)
- [VirtualApp/app/src/main/res/values/strings.xml](VirtualApp/app/src/main/res/values/strings.xml)
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml](VirtualApp/app/src/main/res/xml/settings_preferences.xml)

</details>



The User Interface (UI) system of VirtualXposed serves as the primary means for users to interact with the virtual environment. This document covers the structure and functionality of the UI components that facilitate managing virtual applications and Xposed modules.

For information about the underlying virtualization system, see [Core Virtualization System](#2.1). For details on Xposed integration, see [Xposed Integration](#2.2).

## Overview

VirtualXposed's UI consists of several interconnected components that provide a complete management interface for the virtual app environment:

```mermaid
graph TD
    subgraph "Main UI Components"
        HomeScreen["Home Screen"]
        AppInstallation["App Installation Interface"]
        Settings["Settings Interface"]
        TaskManager["Task Manager"]
        AppManager["App Manager"]
    end
    
    SplashScreen["Splash Screen"] --> HomeScreen
    HomeScreen --> AppInstallation
    HomeScreen --> Settings
    HomeScreen --> AppLaunch["App Launch"]
    
    Settings --> TaskManager
    Settings --> AppManager
    Settings --> ModuleManager["Xposed Module Manager"]
    Settings --> AdvancedConfig["Advanced Configuration"]
    
    AppLaunch --> LoadingScreen["Loading Screen"]
    LoadingScreen --> VirtualApp["Virtual Application"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:1-188]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:30-340]()

## Splash Screen

The splash screen appears when VirtualXposed starts and initializes the virtualization engine.

```mermaid
sequenceDiagram
    participant User
    participant SplashActivity
    participant VirtualCore
    participant NewHomeActivity

    User->>SplashActivity: Launch application
    SplashActivity->>VirtualCore: isEngineLaunched()
    alt Engine not launched
        SplashActivity->>VirtualCore: waitForEngine()
    end
    Note over SplashActivity,VirtualCore: Engine initialization occurs here
    SplashActivity->>NewHomeActivity: goHome()
    SplashActivity->>SplashActivity: finish()
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java:17-45]()
- [VirtualApp/app/src/main/res/layout/activity_splash.xml:1-22]()

The splash screen has a minimalist design with just the application name displayed at the bottom. The `SplashActivity` implements a deferred action pattern with `VUiKit.defer()` to wait for the engine to launch before proceeding to the home screen.

## Home Screen

The home screen displays installed virtual applications and provides the main navigation interface.

```mermaid
graph TD
    subgraph "Home Screen Components"
        AppGrid["App Grid"]
        SettingsButton["Settings Button"]
        MenuButton["Menu Button"]
        AddAppButton["Add App Button"]
    end
    
    AppGrid --> AppIcon["App Icons"]
    AppIcon --> AppContextMenu["Long-press Context Menu"]
    
    AppContextMenu --> DeleteApp["Delete App"]
    AppContextMenu --> ClearData["Clear App Data"]
    AppContextMenu --> ForceStop["Force Stop"]
    AppContextMenu --> CreateShortcut["Create Shortcut"]
    
    MenuButton --> VirtualLocation["Virtual Location"]
    MenuButton --> About["About"]
    MenuButton --> Reboot["Reboot VirtualXposed"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:6-10]()
- [VirtualApp/app/src/main/res/values/strings.xml:69-75]()

The home screen uses the `PackageAppData` model to present installed applications. When a user taps on an app icon, the app launch process begins through the `LoadingActivity`, which prepares the virtual environment before starting the application.

## App Data Models

VirtualXposed uses specific data models to represent applications in the UI:

```mermaid
classDiagram
    class AppData {
        <<interface>>
        +isInstalling() boolean
        +isLoading() boolean
        +isFirstOpen() boolean
        +getIcon() Drawable
        +getName() String
        +canReorder() boolean
        +canLaunch() boolean
        +canDelete() boolean
        +canCreateShortcut() boolean
    }
    
    class PackageAppData {
        +String packageName
        +String name
        +Drawable icon
        +boolean isFirstOpen
        +boolean isLoading
        +boolean isInstalling
        +loadData(Context, ApplicationInfo)
    }
    
    class MultiplePackageAppData {
        +InstalledAppInfo appInfo
        +int userId
        +boolean isFirstOpen
        +boolean isInstalling
        +boolean isLoading
        +Drawable icon
        +String name
    }
    
    AppData <|.. PackageAppData : implements
    AppData <|.. MultiplePackageAppData : implements
    
    class PackageAppDataStorage {
        -Map<String, PackageAppData> packageDataMap
        +acquire(String packageName)
        +acquire(ApplicationInfo appInfo)
        -loadAppData(String packageName)
        -loadAppData(ApplicationInfo appInfo)
    }
    
    PackageAppDataStorage --> PackageAppData : manages
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/AppData.java:1-28]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/PackageAppData.java:1-94]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/models/MultiplePackageAppData.java:1-79]()
- [VirtualApp/app/src/main/java/io/virtualapp/home/repo/PackageAppDataStorage.java:1-84]()

These models handle the presentation layer for apps in the VirtualXposed UI:

- `AppData`: Interface defining common properties and behaviors for app data
- `PackageAppData`: Implementation for regular app packages
- `MultiplePackageAppData`: Implementation for apps that can have multiple instances across users
- `PackageAppDataStorage`: Caches loaded app data to improve UI performance

## App Installation Interface

The app installation interface allows users to add applications to the virtual environment.

```mermaid
sequenceDiagram
    participant User
    participant ListAppActivity
    participant VAppManagerService
    participant VPackageManagerService
    
    User->>ListAppActivity: Select app to install
    ListAppActivity->>ListAppActivity: Show loading dialog
    ListAppActivity->>VAppManagerService: installPackage(apkPath, flags)
    VAppManagerService->>VPackageManagerService: parsePackage(apkFile)
    VPackageManagerService-->>VAppManagerService: Return VPackage
    VAppManagerService->>VAppManagerService: Install package data
    VAppManagerService-->>ListAppActivity: Return result
    ListAppActivity->>User: Show completion status
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:7]()
- [VirtualApp/app/src/main/res/values/strings.xml:30-34]()
- [VirtualApp/app/src/main/res/values/strings.xml:75-78]()

The app installation process provides user feedback through progress indicators and status messages. The UI shows:

- Package parsing status (`add_app_loading_tips`)
- Installation progress (`add_app_installing_tips`)
- Installation completion (`add_app_loading_complete`)
- Special instructions for Xposed modules (`install_success_tips`)

## Settings Interface

The settings interface provides comprehensive configuration options for VirtualXposed.

| Category | Purpose | Key Settings |
|----------|---------|-------------|
| App Management | Add and manage apps | Add App, Module Management |
| System Settings | Configure system behavior | Task Manager, App Manager |
| Advanced Options | Fine-tune VirtualXposed | Xposed toggle, Notification settings |
| Support | Get help and support | FAQ, About, Donate |

```mermaid
graph TD
    SettingsActivity["SettingsActivity"] --> PreferenceScreen["PreferenceScreen"]
    
    PreferenceScreen --> AddApp["Add App\n(settings_add_app)"]
    PreferenceScreen --> ModuleManage["Module Management\n(settings_module_manage)"]
    PreferenceScreen --> PluginRecommend["Recommended Plugins\n(settings_plugin_recommend)"]
    
    PreferenceScreen --> AdvancedSettings["Advanced Settings\n(settings_advance)"]
    AdvancedSettings --> InstallGMS["Install Google Services\n(advance_settings_install_gms)"]
    AdvancedSettings --> FileManage["File Management\n(settings_file_manage)"]
    AdvancedSettings --> DisableXposed["Disable Xposed\n(advance_settings_disable_xposed)"]
    AdvancedSettings --> DisableNotification["Disable Notification\n(advance_settings_disable_resident_notification)"]
    AdvancedSettings --> HideSettings["Hide Settings Button\n(advance_settings_hide_settings)"]
    AdvancedSettings --> AllowFakeSignature["Allow Fake Signatures\n(advance_settings_allow_fake_signature)"]
    AdvancedSettings --> DisableInstaller["Disable Installer\n(advance_settings_disable_installer)"]
    AdvancedSettings --> EnableLauncher["Enable Launcher\n(advance_settings_enable_launcher)"]
    AdvancedSettings --> DirectlyBack["Direct Back Navigation\n(advance_settings_directly_back)"]
    
    PreferenceScreen --> PermissionManage["Permission Management\n(settings_permission_manage)"]
    PreferenceScreen --> AppManage["App Management\n(settings_app_manage)"]
    PreferenceScreen --> TaskManage["Task Management\n(settings_task_manage)"]
    PreferenceScreen --> Donate["Donate\n(settings_donate)"]
    PreferenceScreen --> FAQ["FAQ\n(settings_faq)"]
    PreferenceScreen --> About["About\n(settings_about)"]
    PreferenceScreen --> Reboot["Reboot VirtualXposed\n(settings_reboot)"]
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:33-307]()
- [VirtualApp/app/src/main/res/xml/settings_preferences.xml:1-124]()

The settings are implemented through Android's preference framework. The `SettingsActivity` uses a `PreferenceFragment` to display and handle the preferences defined in `settings_preferences.xml`. 

Each preference has a corresponding key defined as a constant in `SettingsActivity`, such as `ADD_APP_KEY`, `MODULE_MANAGE_KEY`, etc. When a preference is clicked, the `onPreferenceClickListener` handles the action, such as starting a new activity or showing a dialog.

The advanced settings section contains specialized options like:

- Toggling Xposed functionality
- Managing Google services
- Configuring launcher behavior
- Controlling notification visibility
- File system permissions

## Task Management

The task manager allows users to view and kill running virtual applications.

```mermaid
graph TD
    TaskManageActivity["TaskManageActivity"] --> TaskList["Running Task List"]
    TaskList --> TaskItem["Task Item"]
    TaskItem --> KillProcess["Kill Process Button"]
    KillProcess --> VActivityManager["VActivityManager.killAppByPkg()"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:82]()
- [VirtualApp/app/src/main/res/values/strings.xml:86]()

The task manager displays a list of running virtual applications and provides a button to force stop each app. When the user clicks the "Kill Process" button, the app calls `VActivityManager.killAppByPkg()` to terminate the virtual application.

## App Management

The app manager provides functionality to manage installed virtual applications.

```mermaid
graph TD
    AppManageActivity["AppManageActivity"] --> AppList["Installed App List"]
    AppList --> AppItem["App Item"]
    
    AppItem --> Uninstall["Uninstall\n(app_manage_uninstall)"]
    AppItem --> Repair["Repair\n(app_manage_repair)"]
    AppItem --> RedirectStorage["Storage Redirection\n(app_manage_redirect_on/off)"]
    
    Uninstall --> VirtualCore["VirtualCore.uninstallPackage()"]
    Repair --> VirtualCore["VirtualCore.repairPackage()"]
    RedirectStorage --> IORedirection["IO Redirection System"]
```

Sources:
- [VirtualApp/app/src/main/res/values/strings.xml:81]()
- [VirtualApp/app/src/main/res/values/strings.xml:83-85]()
- [VirtualApp/app/src/main/res/values/strings.xml:102-106]()

The app manager provides several management functions:

1. **Uninstall**: Remove an app from the virtual environment
2. **Repair**: Attempt to fix issues with a virtual app installation
3. **Storage Redirection**: Toggle redirection of storage access for an app

The storage redirection feature is particularly important as it determines whether the app accesses the real device storage or virtual storage. When enabled, the app is restricted to the virtual SD card to prevent it from creating unwanted directories on the real device.

## UI Navigation Flow

The complete navigation flow between UI components:

```mermaid
graph TD
    SplashActivity["SplashActivity"] --> HomeActivity["Home Activity"]
    
    HomeActivity --> ListAppActivity["App Installation"]
    HomeActivity --> SettingsActivity["Settings"]
    HomeActivity --> LoadingActivity["Loading Screen"]
    
    SettingsActivity --> ListAppActivity
    SettingsActivity --> TaskManageActivity["Task Manager"]
    SettingsActivity --> AppManageActivity["App Manager"]
    SettingsActivity --> AboutActivity["About"]
    SettingsActivity --> XposedInstallerActivity["Xposed Installer"]
    
    LoadingActivity --> VirtualApp["Virtual Application"]
```

Sources:
- [VirtualApp/app/src/main/java/io/virtualapp/splash/SplashActivity.java:17-45]()
- [VirtualApp/app/src/main/java/io/virtualapp/settings/SettingsActivity.java:57-339]()

The UI navigation begins at the `SplashActivity`, which then leads to the `HomeActivity`. From there, users can navigate to various management interfaces or launch virtual applications. The `SettingsActivity` serves as a hub for accessing different management interfaces like the task manager, app manager, and module manager.

## Conclusion

The User Interface system of VirtualXposed provides a comprehensive set of tools for managing virtual applications and Xposed modules. It follows Android design patterns and leverages the preference framework for settings, while using custom components for app management and launching.

The data models that represent applications in the UI are well-structured and support caching for performance. The UI provides clear feedback during operations like app installation and offers detailed configuration options through the settings interface.

For more detailed information about specific UI components, see:
- [Home Screen and App Launcher](#5.1)
- [App Installation Interface](#5.2)
- [Settings and Configuration](#5.3)

---

