<!-- source: DeepWiki mcp.deepwiki.com · repo AutoArk/EVA-OS · page 4 Android Implementation · fetched 2026-11-16 -->

# Android Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eva-mobile/android/app/src/main/AndroidManifest.xml](eva-mobile/android/app/src/main/AndroidManifest.xml)
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt)
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt](eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt)

</details>



## Purpose and Scope

This document provides an overview of the Android-specific implementation of the EVA Mobile client. It covers the native Android layer that hosts the React Native application, including Kotlin entry points, permission management, and native module integration.

The Android implementation serves as the platform-specific foundation that enables React Native to access hardware capabilities (camera, microphone, networking) required for real-time WebRTC communication with the EVA OS platform. This layer bridges JavaScript business logic with Android system APIs.

For details on specific subsystems:
- Application entry points and lifecycle management: see [Application Entry Points](#4.1)
- Gradle configuration and build system: see [Build Configuration](#4.2)
- Code optimization and ProGuard rules: see [ProGuard & Code Optimization](#4.3)
- Manifest configuration and permissions: see [Android Manifest Configuration](#4.4)
- Resource management and assets: see [Android Resources](#4.5)

For the React Native layer above this platform: see [Mobile Architecture](#3.1)

## Architecture Overview

The Android implementation follows a layered architecture where native Kotlin code hosts the React Native runtime and provides system-level capabilities:

```mermaid
graph TB
    subgraph "Android Process"
        MainApp["MainApplication<br/>(Application)"]
        MainActivity["MainActivity<br/>(ReactActivity)"]
        
        subgraph "React Native Runtime"
            RNHost["ReactNativeHost"]
            RNHostWrapper["ReactNativeHostWrapper<br/>(Expo)"]
            PackageList["PackageList<br/>(Auto-linked packages)"]
            JSBundle["JavaScript Bundle<br/>(.expo/.virtual-metro-entry)"]
        end
        
        subgraph "Expo Integration"
            AppLifecycle["ApplicationLifecycleDispatcher"]
            SplashScreen["SplashScreenManager"]
            ExpoModules["Expo Modules"]
        end
        
        subgraph "Native Modules"
            WebRTCModule["WebRTC Module<br/>(LiveKit)"]
            CameraModule["Camera Module"]
            AudioModule["Audio Module"]
            AnimationModule["Reanimated Module"]
        end
    end
    
    subgraph "Android System"
        Permissions["System Permissions<br/>(CAMERA, RECORD_AUDIO, etc)"]
        Hardware["Hardware APIs<br/>(Camera2, AudioRecord)"]
    end
    
    MainApp -->|"initializes"| RNHostWrapper
    RNHostWrapper -->|"wraps"| RNHost
    RNHost -->|"loads"| PackageList
    RNHost -->|"bundles"| JSBundle
    
    MainActivity -->|"renders"| JSBundle
    MainActivity -->|"registers"| SplashScreen
    
    MainApp -->|"dispatches"| AppLifecycle
    AppLifecycle -->|"notifies"| ExpoModules
    
    PackageList -->|"includes"| WebRTCModule
    PackageList -->|"includes"| CameraModule
    PackageList -->|"includes"| AudioModule
    PackageList -->|"includes"| AnimationModule
    
    WebRTCModule -->|"requires"| Permissions
    CameraModule -->|"requires"| Permissions
    AudioModule -->|"requires"| Permissions
    
    Permissions -->|"grants access to"| Hardware
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

## Package Structure

The Android implementation is organized in the `com.autoarkai.evamobile` package:

| File | Class | Purpose |
|------|-------|---------|
| `MainApplication.kt` | `MainApplication` | Application entry point, initializes React Native runtime |
| `MainActivity.kt` | `MainActivity` | Main activity, hosts React Native UI and manages lifecycle |

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65]()

## Application Initialization Flow

The Android application follows a specific initialization sequence to set up React Native and Expo modules:

```mermaid
sequenceDiagram
    participant System as "Android System"
    participant MainApp as "MainApplication"
    participant RNHostWrapper as "ReactNativeHostWrapper"
    participant RNHost as "ReactNativeHost"
    participant MainActivity as "MainActivity"
    participant SplashMgr as "SplashScreenManager"
    participant JSEngine as "JavaScript Engine"
    
    System->>MainApp: "onCreate()"
    MainApp->>MainApp: "Set ReleaseLevel based on BuildConfig"
    MainApp->>JSEngine: "loadReactNative(this)"
    MainApp->>RNHostWrapper: "ApplicationLifecycleDispatcher.onApplicationCreate()"
    
    System->>MainActivity: "onCreate()"
    MainActivity->>SplashMgr: "registerOnActivity(this)"
    MainActivity->>MainActivity: "super.onCreate(null)"
    MainActivity->>RNHost: "Request ReactNativeHost"
    RNHost->>RNHost: "Load packages from PackageList"
    RNHost->>RNHost: "Set JS entry point: .expo/.virtual-metro-entry"
    RNHost->>JSEngine: "Load JavaScript bundle"
    JSEngine->>MainActivity: "Render 'main' component"
    MainActivity->>SplashMgr: "Hide splash screen (when ready)"
```

**Key Initialization Steps:**

1. **MainApplication.onCreate()** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-50](): Sets up React Native architecture level, loads the native runtime, and dispatches lifecycle events to Expo modules

2. **MainActivity.onCreate()** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24](): Registers splash screen management and delegates to React Native's activity lifecycle

3. **ReactNativeHost Configuration** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21-36](): Configures package list (auto-linked native modules), JavaScript entry point, and architecture flags

4. **Component Registration** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:30](): Returns `"main"` as the root component name, which corresponds to the React Native app entry point

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:41-50](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:15-24]()

## React Native and Expo Integration

The Android layer integrates React Native through several key mechanisms:

### ReactNativeHost Configuration

The `MainApplication` class implements `ReactApplication` and provides a `ReactNativeHost` wrapped by Expo's `ReactNativeHostWrapper`:

```mermaid
graph LR
    MainApplication["MainApplication<br/>(ReactApplication)"]
    RNHostWrapper["ReactNativeHostWrapper"]
    DefaultHost["DefaultReactNativeHost"]
    PackageList["PackageList"]
    
    MainApplication -->|"provides"| RNHostWrapper
    RNHostWrapper -->|"wraps"| DefaultHost
    DefaultHost -->|"getPackages()"| PackageList
    DefaultHost -->|"getJSMainModuleName()"| VirtualEntry[".expo/.virtual-metro-entry"]
    DefaultHost -->|"getUseDeveloperSupport()"| BuildDebug["BuildConfig.DEBUG"]
    DefaultHost -->|"isNewArchEnabled"| BuildArch["BuildConfig.IS_NEW_ARCHITECTURE_ENABLED"]
```

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:21-36]()

### Package Auto-Linking

React Native packages are automatically discovered and linked through the `PackageList` class [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:24-28](). This includes:
- `@livekit/react-native` for WebRTC functionality
- `react-native-reanimated` for animations
- Expo modules (splash screen, updates, etc.)

Manual package addition is supported but not currently used [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:26-27]().

### ReactActivityDelegate

The `MainActivity` uses a custom delegate chain to support both React Native's new architecture and Expo's module system:

```
ReactActivityDelegateWrapper (Expo)
  └── DefaultReactActivityDelegate (React Native)
```

This delegation pattern is implemented in [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-44]().

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:24-28](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:36-44]()

## Permissions and Hardware Access

The Android layer declares permissions required for real-time audio/video communication:

### Permission Manifest

| Permission | Purpose | Required For |
|------------|---------|--------------|
| `CAMERA` | Access device camera | Video streaming to EVA OS |
| `RECORD_AUDIO` | Capture microphone input | Voice interaction with AI |
| `MODIFY_AUDIO_SETTINGS` | Adjust audio routing | WebRTC audio management |
| `INTERNET` | Network communication | API calls and WebSocket connections |
| `ACCESS_NETWORK_STATE` | Monitor connectivity | Connection status monitoring |
| `BLUETOOTH` | Bluetooth audio devices | Wireless headset support |
| `WAKE_LOCK` | Prevent device sleep | Maintain active sessions |
| `SYSTEM_ALERT_WINDOW` | Overlay windows | Development tools (React Native DevMenu) |
| `READ_EXTERNAL_STORAGE` | Read media files | Image/video input (if needed) |
| `WRITE_EXTERNAL_STORAGE` | Save media files | Recording/caching (if needed) |
| `VIBRATE` | Device vibration | Notifications/feedback |
| `USB_PERMISSION` | USB device access | Future hardware integration |

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:2-13]()

### Hardware Features

The manifest also declares required hardware features:

```xml
<uses-feature android:name="android.hardware.camera"/>
<uses-feature android:name="android.hardware.camera.autofocus"/>
<uses-feature android:name="android.hardware.usb.host"/>
```

These declarations ensure the app is only distributed to compatible devices through the Play Store.

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:14-16]()

## Activity Configuration

The `MainActivity` is configured to handle various lifecycle scenarios:

### Configuration Changes

The activity handles configuration changes without restarting [eva-mobile/android/app/src/main/AndroidManifest.xml:28]():
- `keyboard|keyboardHidden`: Keyboard visibility changes
- `orientation|screenSize|screenLayout`: Screen rotation and size changes
- `uiMode`: UI mode changes (light/dark theme, car mode, etc.)

### Launch Mode and Screen Orientation

- **Launch Mode**: `singleTask` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Ensures only one instance of the activity exists
- **Screen Orientation**: `portrait` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Locks the app to portrait mode
- **Window Soft Input Mode**: `adjustResize` [eva-mobile/android/app/src/main/AndroidManifest.xml:28]() - Resizes content when keyboard appears

### Back Button Behavior

The activity implements custom back button handling [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:52-64]() to align with Android 12 behavior:
- On Android 11 and below: Moves the task to background instead of finishing
- On Android 12+: Uses default system behavior

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:28](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:52-64]()

## Intent Filters and Deep Linking

The activity declares intent filters for app launching and deep linking:

```mermaid
graph TB
    Launcher["Android Launcher"]
    Browser["Web Browser"]
    OtherApp["Other Applications"]
    
    MainActivity["MainActivity"]
    
    Launcher -->|"MAIN + LAUNCHER"| MainActivity
    Browser -->|"arki:// scheme"| MainActivity
    Browser -->|"exp+eva-mobile:// scheme"| MainActivity
    OtherApp -->|"VIEW intent"| MainActivity
```

**Intent Filters:**
1. **Main Launcher** [eva-mobile/android/app/src/main/AndroidManifest.xml:29-32](): Makes the app appear in the device's app drawer
2. **Deep Links** [eva-mobile/android/app/src/main/AndroidManifest.xml:33-39](): Supports custom URL schemes:
   - `arki://` - Production deep link scheme
   - `exp+eva-mobile://` - Expo development deep link scheme

**Sources:** [eva-mobile/android/app/src/main/AndroidManifest.xml:29-39]()

## Build Configuration Overview

The Android layer uses Gradle as its build system with React Native and Expo integration. Key configuration aspects include:

### Build Config Properties

The following properties are injected at build time and accessed through `BuildConfig`:
- `DEBUG`: Enables developer support mode [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:32]()
- `IS_NEW_ARCHITECTURE_ENABLED`: Enables React Native's new architecture (Fabric/TurboModules) [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:34]()
- `REACT_NATIVE_RELEASE_LEVEL`: Sets the release stability level [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:43-46]()

### Build Variants

The Android build system supports two primary variants:
- **Debug**: Development builds with debugging enabled, cleartext traffic allowed
- **Release**: Production builds with code optimization (ProGuard/R8), resource shrinking, and signing

Detailed build configuration is covered in [Build Configuration](#4.2).

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:32-46]()

## Expo Module Integration

The Android layer integrates Expo modules through several touchpoints:

### Application Lifecycle

The `ApplicationLifecycleDispatcher` notifies Expo modules of lifecycle events:

```mermaid
sequenceDiagram
    participant Android as "Android System"
    participant MainApp as "MainApplication"
    participant Dispatcher as "ApplicationLifecycleDispatcher"
    participant ExpoModules as "Expo Modules"
    
    Android->>MainApp: "onCreate()"
    MainApp->>Dispatcher: "onApplicationCreate(this)"
    Dispatcher->>ExpoModules: "Notify all modules"
    
    Android->>MainApp: "onConfigurationChanged()"
    MainApp->>Dispatcher: "onConfigurationChanged(this, config)"
    Dispatcher->>ExpoModules: "Notify all modules"
```

This pattern is implemented in:
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:49]() - Application creation
- [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:52-55]() - Configuration changes

### Splash Screen Management

The `SplashScreenManager` is registered in the activity's `onCreate` [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:21]() to manage the splash screen display during React Native initialization.

### Expo Updates Configuration

The manifest includes metadata for Expo Updates [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]():
- `expo.modules.updates.ENABLED`: Set to `false` (OTA updates disabled)
- `expo.modules.updates.EXPO_UPDATES_CHECK_ON_LAUNCH`: Set to `ALWAYS`
- `expo.modules.updates.EXPO_UPDATES_LAUNCH_WAIT_MS`: Set to `0`

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:49-55](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:21](), [eva-mobile/android/app/src/main/AndroidManifest.xml:25-27]()

## Summary

The Android implementation provides the native foundation for the EVA Mobile client:

1. **Entry Points**: `MainApplication` initializes React Native; `MainActivity` hosts the UI
2. **Framework Integration**: Wraps React Native with Expo's module system
3. **Permission Management**: Declares all permissions required for real-time communication
4. **Native Modules**: Auto-links WebRTC, camera, audio, and animation modules
5. **Configuration**: Supports debug/release variants with different optimization levels
6. **Lifecycle Management**: Properly handles Android lifecycle events and dispatches to Expo modules

For detailed information on specific aspects of the Android implementation, refer to the child pages listed in the Purpose and Scope section above.

**Sources:** [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainApplication.kt:1-56](), [eva-mobile/android/app/src/main/java/com/autoarkai/evamobile/MainActivity.kt:1-65](), [eva-mobile/android/app/src/main/AndroidManifest.xml:1-42]()

---

