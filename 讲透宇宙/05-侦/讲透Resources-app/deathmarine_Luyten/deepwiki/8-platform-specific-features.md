<!-- source: DeepWiki mcp.deepwiki.com · repo deathmarine/Luyten · page 8 Platform-specific Features · fetched 2026-11-16 -->

# Platform-specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/us/deathmarine/luyten/Keymap.java](src/us/deathmarine/luyten/Keymap.java)
- [src/us/deathmarine/luyten/LuytenOsx.java](src/us/deathmarine/luyten/LuytenOsx.java)
- [src/us/deathmarine/luyten/SystemInfo.java](src/us/deathmarine/luyten/SystemInfo.java)

</details>



## Purpose and Scope

This document outlines the platform-specific features and adaptations in the Luyten decompiler. While Luyten is primarily a Java application with cross-platform compatibility, it includes specialized functionality and optimizations for different operating systems, particularly macOS and Windows. For general application architecture information, see [Architecture](#2).

## Overview

Luyten implements several platform-specific features to provide a native-like experience across different operating systems. These adaptations include:

- Custom application lifecycle handling
- Platform-appropriate keyboard shortcuts
- Native file associations
- Platform-specific packaging and distribution

```mermaid
flowchart TD
    subgraph "Platform-specific Components"
        direction TB
        Base["Base Application (Luyten.java)"]
        MacOS["macOS Support (LuytenOsx.java)"]
        Windows["Windows Support (EXE Packaging)"]
        CrossPlatform["Cross-platform Utilities (SystemInfo.java, Keymap.java)"]
        
        Base --- MacOS
        Base --- Windows
        Base --- CrossPlatform
    end
    
    subgraph "Platform Build Outputs"
        direction TB
        JAR["JAR File (All Platforms)"]
        EXE["Windows Executable (.exe)"]
        APP["macOS App Bundle (.app)"]
        
        JAR --- EXE
        JAR --- APP
    end

    Base --> JAR
    MacOS --> APP
    Windows --> EXE
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31](), [src/us/deathmarine/luyten/SystemInfo.java:1-11](), [src/us/deathmarine/luyten/Keymap.java:1-15](), [pom.xml:147-187](), [pom.xml:188-258]()

## Operating System Detection

Luyten implements a simple but effective system to detect the operating system. The `SystemInfo` class contains platform detection logic that other parts of the application use to adapt their behavior.

```java
public class SystemInfo {
    private static final String OS_NAME = System.getProperty("os.name");
    private static final String OS_NAME_LOWER = OS_NAME.toLowerCase(Locale.US);

    public static boolean IS_MAC = OS_NAME_LOWER.startsWith("mac");
}
```

This flag is used throughout the application to conditionally apply platform-specific behavior.

Sources: [src/us/deathmarine/luyten/SystemInfo.java:1-11]()

## Platform-specific Input Handling

### Keyboard Shortcuts

Luyten adjusts keyboard shortcuts based on the detected platform. On macOS, the Command key (⌘) is typically used for keyboard shortcuts instead of the Control key used on Windows and Linux. The `Keymap` class provides a method to determine the appropriate modifier key based on the current platform:

```java
public static int ctrlDownModifier() {
    return SystemInfo.IS_MAC ? InputEvent.META_DOWN_MASK : InputEvent.CTRL_DOWN_MASK;
}
```

This ensures that keyboard shortcuts feel native on each platform.

Sources: [src/us/deathmarine/luyten/Keymap.java:1-15]()

## macOS Integration

Luyten provides enhanced integration with macOS through the `LuytenOsx` class, which extends the main `Luyten` class to add macOS-specific functionality.

```mermaid
classDiagram
    class Luyten {
        +main(String[] args)
        +addToPendingFiles(File)
        +processPendingFiles()
        +quitInstance()
    }
    
    class LuytenOsx {
        +main(String[] args)
    }
    
    class Application {
        +addApplicationListener()
    }
    
    class ApplicationAdapter {
        +handleOpenFile(ApplicationEvent)
        +handleQuit(ApplicationEvent)
    }
    
    Luyten <|-- LuytenOsx : extends
    LuytenOsx --> Application : uses
    Application --> ApplicationAdapter : uses
```

### macOS Application Lifecycle

The `LuytenOsx` class uses the Apple Java Extensions API to integrate with macOS system events:

1. **Custom Event Handling**: It registers listeners for macOS-specific events like file opening and application quitting.
2. **Drag and Drop Support**: Files dropped onto the application icon are handled by the `handleOpenFile` method.
3. **Quit Handling**: The macOS-standard Quit command (⌘Q) is properly handled by the `handleQuit` method.

```java
Application app = new Application();
app.addApplicationListener(new ApplicationAdapter() {
    public void handleOpenFile(ApplicationEvent e) {
        Luyten.addToPendingFiles(new File(e.getFilename()));
        Luyten.processPendingFiles();
    }

    public void handleQuit(ApplicationEvent e) {
        Luyten.quitInstance();
    }
});
```

Sources: [src/us/deathmarine/luyten/LuytenOsx.java:1-31]()

## Platform-specific Build and Packaging

Luyten's build system is configured to produce platform-specific packages for different operating systems.

### macOS App Bundle

For macOS, Luyten uses a combination of Maven plugins to create a proper macOS `.app` bundle:

1. The `download-maven-plugin` fetches the `universalJavaApplicationStub` script, which allows the app to work with different JVM versions on macOS.
2. The `maven-antrun-plugin` with `jarbundler` creates the `.app` bundle structure.
3. The resulting app includes:
   - File type associations for common Java-related file formats (.class, .java, .jar, .war, .ear, .zip)
   - High-resolution icon support
   - macOS integration through `LuytenOsx` as the main class

```
Luyten.app/
├── Contents/
│   ├── Info.plist           # Application metadata
│   ├── MacOS/
│   │   └── universalJavaApplicationStub.sh  # Java launcher
│   ├── Resources/
│   │   └── luyten.icns      # macOS icon file
│   └── Java/
│       └── luyten-x.x.x.jar # Application JAR
```

The build process also creates a ZIP archive of the application bundle for distribution.

Sources: [pom.xml:188-258]()

### Windows Executable

For Windows, Luyten uses the `launch4j-maven-plugin` to create a Windows executable (.exe) file:

1. The plugin wraps the JAR file into a Windows executable
2. Configuration includes:
   - Application icon
   - JRE requirements (version 1.7-1.8)
   - Memory settings (128MB initial, 1024MB maximum)
   - Version information and metadata

The Windows executable provides the following advantages:
- Native look and feel on Windows
- Ability to associate file types at the OS level
- Proper application icon in the taskbar and file explorer

Sources: [pom.xml:147-187]()

## Cross-platform Considerations

While Luyten includes platform-specific features, its core functionality remains consistent across all supported platforms. The application uses:

1. **Java's platform independence**: The majority of the code runs identically on all platforms
2. **Conditional adaptations**: Only specific UI and system integration features adapt to the platform
3. **Maven build system**: Produces compatible artifacts for all target platforms from a single codebase

This approach ensures users get a familiar experience regardless of platform while still benefiting from native platform integration where appropriate.

## Platform-specific Dependencies

The table below outlines the platform-specific dependencies in Luyten:

| Platform | Dependency | Purpose |
|----------|------------|---------|
| macOS | AppleJavaExtensions (1.4) | Provides API for macOS integration |
| macOS | universalJavaApplicationStub | Launcher script for macOS .app bundles |
| macOS | jarbundler-core (3.3.0) | Tool for creating macOS .app bundles |
| Windows | launch4j-maven-plugin (1.7.4) | Tool for creating Windows executables |
| All Platforms | Maven Shade Plugin (2.4.2) | Creates uber-JAR with all dependencies |

Sources: [pom.xml:12-16](), [pom.xml:188-258](), [pom.xml:147-187](), [pom.xml:101-121]()

## Platform Feature Comparison

| Feature | macOS | Windows | Linux/Other |
|---------|-------|---------|-------------|
| Native executable format | .app bundle | .exe | JAR |
| System integration | Apple Event handling | - | - |
| Drag & drop to icon | ✓ | - | - |
| File associations | ✓ | ✓ | - |
| Keyboard shortcuts | ⌘ (Command) | Ctrl | Ctrl |
| Packaging | ZIP archive | EXE installer | JAR |

---

