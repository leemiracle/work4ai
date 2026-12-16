<!-- source: DeepWiki mcp.deepwiki.com · repo jMonkeyEngine/jmonkeyengine · page 4 Platform Support · fetched 2026-11-12 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java
- jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java
- jme3-core/src/main/java/com/jme3/app/LegacyApplication.java
- jme3-core/src/main/java/com/jme3/system/AppSettings.java
- jme3-core/src/main/java/com/jme3/system/JmeContext.java
- jme3-core/src/main/java/com/jme3/system/JmeSystem.java
- jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java
- jme3-core/src/main/java/com/jme3/system/NullContext.java
- jme3-core/src/main/java/com/jme3/system/Platform.java
- jme3-desktop/src/main/java/com/jme3/system/AWTContext.java
- jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java
- jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java
- jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java
- jme3-desktop/src/test/java/com/jme3/system/NativeLibraryLoaderTest.java
- jme3-examples/src/main/java/jme3test/TestChooser.java
- jme3-examples/src/main/java/jme3test/TestChooserCli.java
- jme3-examples/src/main/java/jme3test/app/TestMonitorApp.java
- jme3-examples/src/main/java/jme3test/audio/TestMusicPlayer.java
- jme3-ios/src/main/java/com/jme3/system/ios/IGLESContext.java
- jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglCanvas.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglDisplay.java
- jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java
- jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java
- jme3-nativeimage-plugin/build.gradle
- jme3-nativeimage-plugin/settings.gradle

</details>



## Purpose and Scope

This document describes jMonkeyEngine's cross-platform architecture and how it abstracts platform-specific functionality for desktop (Windows, Linux, macOS), mobile (Android, iOS), and VR environments. The system provides a unified API while handling platform differences in OpenGL context creation, native library loading, input handling, and resource management.

For information about LWJGL3-specific windowing and input implementation, see [LWJGL3 Window and Input](#4.1). For native library extraction and loading mechanics, see [Native Library Management](#4.2). For details on context lifecycle and implementations, see [Context Implementations](#4.3).

## Platform Architecture Overview

jMonkeyEngine's platform support is built around three core abstractions:

1.  **Platform Detection** - The `Platform` enum identifies the operating system and architecture
2.  **System Delegation** - `JmeSystemDelegate` implementations provide platform-specific functionality
3.  **Context Creation** - `JmeContext` implementations handle graphics context and input for each platform

```mermaid
graph TB
    App["Application Code"]
    JmeSystem["JmeSystem<br/>(Static Facade)"]
    Delegate["JmeSystemDelegate<br/>(Abstract)"]
    
    Desktop["JmeDesktopSystem"]
    Android["JmeAndroidSystem"]
    iOS["JmeIosSystem"]
    
    Platform["Platform Enum<br/>OS + Architecture"]
    
    ContextFactory["Context Factory"]
    
    LwjglWin["LwjglWindow<br/>(Desktop GLFW)"]
    LwjglCanvas["LwjglCanvas<br/>(AWT Embedded)"]
    LwjglOffscreen["LwjglOffscreenBuffer<br/>(Headless)"]
    OGLES["OGLESContext<br/>(Android)"]
    IGLES["IGLESContext<br/>(iOS)"]
    
    App --> JmeSystem
    JmeSystem --> Delegate
    JmeSystem --> Platform
    
    Delegate --> Desktop
    Delegate --> Android
    Delegate --> iOS
    
    Desktop --> ContextFactory
    Android --> ContextFactory
    iOS --> ContextFactory
    
    ContextFactory --> LwjglWin
    ContextFactory --> LwjglCanvas
    ContextFactory --> LwjglOffscreen
    ContextFactory --> OGLES
    ContextFactory --> IGLES
```

**Platform Abstraction Architecture**

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystem.java:1-309](), [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:1-295](), [jme3-core/src/main/java/com/jme3/system/Platform.java:1-219]()

## Platform Detection

The `Platform` enum in [jme3-core/src/main/java/com/jme3/system/Platform.java:37-148]() enumerates all supported operating system and architecture combinations:

| Platform Constant | Operating System | Architecture | 64-bit |
|-------------------|------------------|--------------|--------|
| `Windows32`       | Windows          | x86          | No     |
| `Windows64`       | Windows          | x86_64       | Yes    |
| `Windows_ARM64`   | Windows          | ARM          | Yes    |
| `Linux32`         | Linux            | x86          | No     |
| `Linux64`         | Linux            | x86_64       | Yes    |
| `Linux_ARM32`     | Linux            | ARM          | No     |
| `Linux_ARM64`     | Linux            | ARM          | Yes    |
| `MacOSX64`        | macOS            | x86_64       | Yes    |
| `MacOSX_ARM64`    | macOS            | ARM (Apple Silicon) | Yes |
| `Android_ARM5/6/7/8` | Android       | ARM variants | Varies |
| `iOS_ARM`         | iOS              | ARM          | No     |
| `Web`             | Browser          | Generic      | Yes    |

The platform is determined at runtime by `JmeSystemDelegate.getPlatform()` [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:218-263](), which examines system properties like `os.name` and `os.arch`.

```mermaid
graph LR
    Runtime["Runtime<br/>System.getProperty()"]
    
    OsName["os.name<br/>(Windows/Linux/Mac)"]
    OsArch["os.arch<br/>(x86/amd64/arm/etc)"]
    
    DetectOS["Detect OS"]
    DetectArch["Detect Architecture"]
    Detect64["Detect 64-bit"]
    
    Platform["Platform Enum"]
    
    Runtime --> OsName
    Runtime --> OsArch
    
    OsName --> DetectOS
    OsArch --> DetectArch
    OsArch --> Detect64
    
    DetectOS --> Platform
    DetectArch --> Platform
    Detect64 --> Platform
```

**Platform Detection Process**

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:218-263](), [jme3-core/src/main/java/com/jme3/system/Platform.java:154-189]()

## System Delegates

Each platform implements `JmeSystemDelegate` to provide platform-specific functionality:

```mermaid
graph TB
    JmeSystemDelegate["JmeSystemDelegate<br/>(Abstract Base)"]
    
    Desktop["JmeDesktopSystem<br/>jme3-desktop"]
    Android["JmeAndroidSystem<br/>jme3-android"]
    iOS["JmeIosSystem<br/>jme3-ios"]
    
    JmeSystemDelegate --> Desktop
    JmeSystemDelegate --> Android
    JmeSystemDelegate --> iOS
    
    Desktop --> |"newContext()"| LwjglContexts["LWJGL Contexts<br/>Display/Canvas/Offscreen"]
    Desktop --> |"newAudioRenderer()"| LwjglAudio["LWJGL OpenAL"]
    Desktop --> |"writeImageFile()"| AwtImage["AWT Image I/O"]
    
    Android --> |"newContext()"| OGLESContext["OGLESContext"]
    Android --> |"newAudioRenderer()"| AndroidAudio["Android OpenAL Soft"]
    Android --> |"writeImageFile()"| AndroidBitmap["Android Bitmap"]
    
    iOS --> |"newContext()"| iOSContext["IGLESContext"]
    iOS --> |"newAudioRenderer()"| iOSAudio["iOS OpenAL"]
    iOS --> |"writeImageFile()"| iOSImage["iOS Image I/O"]
```

**System Delegate Implementations**

### Desktop Platform (`JmeDesktopSystem`)

Located in [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), this delegate supports:

-   **Context Creation**: Instantiates LWJGL contexts via reflection [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-159]()
    -   `LwjglDisplay` - Full windowed/fullscreen display
    -   `LwjglCanvas` - Embedded AWT canvas
    -   `LwjglOffscreenBuffer` - Headless rendering
-   **Audio Rendering**: Creates LWJGL OpenAL renderer [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:254-279]()
-   **Image I/O**: Uses AWT `ImageIO` for screenshots [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:104-128]()
-   **Native Library Loading**: Loads Bullet physics natives if present [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:282-293]()

### Android Platform (`JmeAndroidSystem`)

Located in [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), this delegate provides:

-   **Context Creation**: Returns `OGLESContext` for OpenGL ES rendering [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:94-99]()
-   **Audio Rendering**: Uses Android OpenAL Soft implementation [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:103-108]()
-   **Image I/O**: Converts to Android `Bitmap` for storage [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:74-88]()
-   **Storage Folders**: Maps to Android internal/external storage [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:150-191]()
-   **Native Libraries**: Loads `bulletjme` directly via `System.loadLibrary()` [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:40-45]()

### iOS Platform (`JmeIosSystem`)

Located in [jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java:1-115](), this delegate handles:

-   **Context Creation**: Returns `IGLESContext` for iOS OpenGL ES
-   **Platform Detection**: Identifies iOS ARM variants
-   **Storage Management**: Uses iOS-specific storage paths

Sources: [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), [jme3-ios/src/main/java/com/jme3/system/ios/JmeIosSystem.java:1-115]()

## Context Creation Flow

The context creation process differs significantly between platforms. For details, see [Context Implementations](#4.3).

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Settings as "AppSettings"
    participant JmeSystem as "JmeSystem"
    participant Delegate as "JmeSystemDelegate"
    participant Context as "JmeContext"
    participant Native as "NativeLibraryLoader"
    participant GL as "OpenGL"
    
    App->>Settings: configure()
    App->>JmeSystem: newContext(settings, type)
    JmeSystem->>Delegate: getPlatform()
    Delegate-->>JmeSystem: Platform enum
    
    JmeSystem->>Delegate: newContext(settings, type)
    
    alt Desktop (LWJGL)
        Delegate->>Native: loadNativeLibrary("lwjgl", true)
        Native-->>Delegate: natives loaded
        Delegate->>Context: new LwjglWindow()
        Context->>GL: glfwInit()
        Context->>GL: glfwCreateWindow()
        Context->>GL: GL.createCapabilities()
    else Android
        Delegate->>Context: new OGLESContext()
        Context->>GL: eglGetDisplay()
        Context->>GL: eglCreateContext()
    else iOS
        Delegate->>Context: new IGLESContext()
        Context->>GL: iOS GL initialization
    end
    
    Delegate-->>App: JmeContext instance
    App->>Context: create(waitFor)
    Context->>App: listener.initialize()
```

**Platform-Specific Context Creation Sequence**

### Desktop Context Creation

For desktop platforms using LWJGL3, the `LwjglWindow` class [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036]() performs:

1.  **GLFW Initialization** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:292-294]():
    ```
    glfwInit()
    glfwDefaultWindowHints()
    ```
2.  **OpenGL Version Selection** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:89-168]():
    -   Maps `AppSettings` renderer string to GLFW window hints
    -   Supports OpenGL 3.0 through 4.5 variants
    -   Sets forward compatibility and core profile flags
3.  **Window Creation** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:387-393]():
    ```
    window = glfwCreateWindow(width, height, title, monitor, NULL)
    glfwMakeContextCurrent(window)
    ```
4.  **Platform-Specific Handling**:
    -   **Wayland Support** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290](): Detects Wayland and optionally uses X11 platform via XWayland
    -   **macOS Threading** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:648-655](): Requires main thread execution
5.  **Capability Creation** [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:211]():
    ```java
    GLCapabilities capabilities = createCapabilities(!renderer.equals(LWJGL_OPENGL2))
    ```

### Android Context Creation

Android uses `OGLESContext` [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:84-400]() which integrates with Android's `GLSurfaceView`:

-   Manages EGL display and surface
-   Handles Android activity lifecycle
-   Responds to surface creation/destruction events
-   Uses OpenGL ES 3.0 or better [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:158-161]()

### Renderer Selection

The `AppSettings` class [jme3-core/src/main/java/com/jme3/system/AppSettings.java:1-1321]() defines renderer constants:

| Constant           | OpenGL Version | Platform |
|--------------------|----------------|----------|
| `LWJGL_OPENGL2`    | 2.0            | Desktop  |
| `LWJGL_OPENGL30`   | 3.0            | Desktop  |
| `LWJGL_OPENGL32`   | 3.2            | Desktop (default) |
| `LWJGL_OPENGL33`   | 3.3            | Desktop  |
| `LWJGL_OPENGL40` - `LWJGL_OPENGL45` | 4.0-4.5 | Desktop |
| `JOGL_OPENGL_*`    | Various        | Desktop (JOGL backend) |
| `ANGLE_GLES3`      | GLES 3.0       | Desktop (ANGLE) |

Sources: [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:87-295](), [jme3-core/src/main/java/com/jme3/system/AppSettings.java:67-214](), [jme3-android/src/main/java/com/jme3/system/android/OGLESContext.java:84-400]()

## Native Library Management

The native library system handles platform-specific binary dependencies. For details, see [Native Library Management](#4.2).

```mermaid
graph TB
    Register["NativeLibraries.registerDefaultLibraries()"]
    
    Libraries["NativeLibrary Registry<br/>Map&lt;Key, NativeLibrary&gt;"]
    
    Key["NativeLibrary.Key<br/>(name + platform)"]
    
    Lib["NativeLibrary<br/>name<br/>platform<br/>pathInJar<br/>extractedAsName"]
    
    Load["NativeLibraryLoader.loadNativeLibrary(name)"]
    
    Platform["JmeSystem.getPlatform()"]
    Lookup["Lookup in registry"]
    
    Extract["Extract to temp folder"]
    TempDir["getExtractionFolder()"]
    Hash["natives_&lt;hash&gt;"]
    
    SystemLoad["System.load(absolutePath)"]
    
    Register --> Libraries
    Libraries --> Key
    Libraries --> Lib
    
    Load --> Platform
    Load --> Lookup
    Lookup --> Extract
    Extract --> TempDir
    TempDir --> Hash
    Extract --> SystemLoad
```

**Native Library Loading Process**

### Registration

Native libraries are registered during static initialization in `NativeLibraries.registerDefaultLibraries()` [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:84]():

```java
NativeLibraryLoader.registerNativeLibrary(
    "lwjgl",                           // name
    Platform.Windows64,                // platform
    "natives/windows/lwjgl.dll",       // path in JAR
    "lwjgl.dll"                        // extract as
);
```

### Extraction Directory

The extraction folder [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:191-216]() is determined by:

1.  **Custom Override**: If `setCustomExtractionFolder()` was called
2.  **System Temp**: If writable, uses `java.io.tmpdir/jme3/natives_<hash>`
3.  **User Cache**: Falls back to OS-specific cache folder:
    -   **Windows**: `%LOCALAPPDATA%\jme3\natives_<hash>`
    -   **macOS**: `~/Library/Caches/jme3/natives_<hash>`
    -   **Linux**: `~/.cache/jme3/natives_<hash>`

The hash is computed from classpath and loader class modification time [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:276-308]() to ensure different versions use separate directories.

### Loading Process

When `loadNativeLibrary(name, required)` is called [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:435-537]():

1.  Looks up library by name + current platform
2.  Checks if library exists in classpath
3.  Extracts to temporary directory if newer or missing
4.  Calls `System.load()` with absolute path
5.  Throws `UnsatisfiedLinkError` if required and not found

### LWJGL3 Native Dependencies

LWJGL3 natives are declared as Gradle dependencies [jme3-lwjgl3/build.gradle:16-54]():

```gradle
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-windows') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-linux') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-macos') })
runtimeOnly(variantOf(libs.lwjgl3.base){ classifier('natives-macos-arm64') })
// ... repeated for glfw, opengl, openal, jemalloc
```

This ensures platform-specific native JARs are automatically included at runtime.

Sources: [jme3-desktop/src/main/java/com/jme3/system/NativeLibraryLoader.java:1-567](), [jme3-desktop/src/main/java/com/jme3/system/NativeLibrary.java:1-209](), [jme3-lwjgl3/build.gradle:1-64]()

## Platform-Specific Configuration

`AppSettings` provides numerous platform-specific configuration options:

### Desktop Settings

```mermaid
graph LR
    AppSettings["AppSettings"]
    
    Renderer["Renderer<br/>LWJGL_OPENGL32"]
    Audio["AudioRenderer<br/>LWJGL_OPENAL"]
    
    Window["Window Settings<br/>width, height<br/>fullscreen<br/>resizable"]
    
    Display["Display Selection<br/>monitor index"]
    
    OpenGL["OpenGL Hints<br/>samples (MSAA)<br/>depthBits<br/>stencilBits<br/>vsync"]
    
    Platform["Platform Hints<br/>useRetinaFrameBuffer<br/>x11PlatformPreferred"]
    
    AppSettings --> Renderer
    AppSettings --> Audio
    AppSettings --> Window
    AppSettings --> Display
    AppSettings --> OpenGL
    AppSettings --> Platform
```

**Desktop AppSettings Configuration**

Key desktop settings [jme3-core/src/main/java/com/jme3/system/AppSettings.java:271-304]():

| Setting              | Type    | Default   | Description                                |
|----------------------|---------|-----------|--------------------------------------------|
| `Width`              | int     | 640       | Framebuffer width                          |
| `Height`             | int     | 480       | Framebuffer height                         |
| `WindowWidth`        | int     | MIN_VALUE | Window width (for HiDPI)                   |
| `WindowHeight`       | int     | MIN_VALUE | Window height (for HiDPI)                  |
| `Fullscreen`         | boolean | false     | Fullscreen mode                            |
| `VSync`              | boolean | true      | Vertical sync                              |
| `FrameRate`          | int     | -1        | FPS limit (-1 = unlimited)                 |
| `Samples`            | int     | 0         | MSAA samples                               |
| `Display`            | int     | 0         | Monitor index                              |
| `Resizable`          | boolean | false     | Window resizable                           |
| `UseRetinaFrameBuffer` | boolean | false     | macOS Retina support                       |
| `X11PlatformPreferred` | boolean | false     | Use X11 on Wayland                         |

### GLFW Platform Selection

On Linux with Wayland, LWJGL3 can optionally use X11 via XWayland [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290]():

```java
if (glfwPlatformSupported(GLFW_PLATFORM_WAYLAND)) {
    if (settings.isX11PlatformPreferred() && glfwPlatformSupported(GLFW_PLATFORM_X11)) {
        glfwInitHint(GLFW_PLATFORM, GLFW_PLATFORM_X11);
    }
    
    glfwInitHint(GLFW_WAYLAND_LIBDECOR, 
        settings.isFullscreen() ? GLFW_WAYLAND_DISABLE_LIBDECOR : GLFW_WAYLAND_PREFER_LIBDECOR);
}
```

### Android Settings

Android-specific settings include:

-   `TouchEmulateMouse` - Converts touch to mouse events
-   `TouchEmulateKeyboard` - Enables soft keyboard
-   `AlphaBits` - Surface view transparency (0 = opaque, 8+ = translucent)

### Multi-Monitor Support

The `Displays` class enumerates available monitors [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034]():

```java
PointerBuffer displays = glfwGetMonitors();
for (int i = 0; i < displays.limit(); i++) {
    long monitorI = displays.get(i);
    GLFWVidMode modes = glfwGetVideoMode(monitorI);
    displayList.setInfo(monPos, name, width, height, refreshRate);
}
```

Applications can query and select monitors via `JmeContext.getDisplays()` and set the target monitor via `AppSettings.setDisplay(index)`.

Sources: [jme3-core/src/main/java/com/jme3/system/AppSettings.java:271-872](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:277-290](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1010-1034]()

## Input System Platform Abstraction

Input handling is abstracted through interfaces that have platform-specific implementations. For details, see [LWJGL3 Window and Input](#4.1).

```mermaid
graph TB
    subgraph "Input Interfaces"
        KeyInput["KeyInput"]
        MouseInput["MouseInput"]
        JoyInput["JoyInput"]
        TouchInput["TouchInput"]
    end
    
    subgraph "Desktop (LWJGL3/GLFW)"
        GlfwKey["GlfwKeyInput<br/>GLFW callbacks"]
        GlfwMouse["GlfwMouseInput<br/>GLFW callbacks"]
        SdlJoy["SdlJoystickInput<br/>SDL_GameController"]
    end
    
    subgraph "Desktop (LWJGL2)"
        LwjglKey["LwjglKeyInput<br/>Keyboard.poll()"]
        LwjglMouse["LwjglMouseInput<br/>Mouse.poll()"]
        JInput["JInputJoyInput<br/>JInput library"]
    end
    
    subgraph "Android"
        AndroidKey["AndroidInput<br/>onKeyDown/onKeyUp"]
        AndroidTouch["AndroidInput<br/>onTouchEvent"]
    end
    
    subgraph "iOS"
        iOSKey["IosInput"]
        iOSTouch["IosInput"]
    end
    
    KeyInput -.-> GlfwKey
    KeyInput -.-> LwjglKey
    KeyInput -.-> AndroidKey
    KeyInput -.-> iOSKey
    
    MouseInput -.-> GlfwMouse
    MouseInput -.-> LwjglMouse
    
    JoyInput -.-> SdlJoy
    JoyInput -.-> JInput
    
    TouchInput -.-> AndroidTouch
    TouchInput -.-> iOSTouch
```

**Platform-Specific Input Implementations**

### GLFW Input (Desktop LWJGL3)

The GLFW-based input system uses callback-driven event handling:

**Keyboard** - `SdlKeyInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:49-207]():
-   Registers `SDL_Event` for key press/release [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:130-145]()
-   Queues events and processes them in `update()` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:172-180]()

**Mouse** - `SdlMouseInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:65-408]():
-   `SDL_Event` for movement, wheel, and buttons [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:146-176]()
-   Handles HiDPI scaling via window content scale [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:147-150]()

**Joystick** - `SdlJoystickInput` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:50-234]():
-   Polls joystick state each frame [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:149-183]()
-   Uses SDL GameController API [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:154-182]()
-   Supports hot-plug via `SDL_Event` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:275-291]()

### Context-Specific Input Initialization

The input system is initialized when the context is created [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:261-292]():

```java
if (keyInput != null) {
    keyInput.initialize();
}
if (mouseInput != null) {
    mouseInput.initialize();
}
if (joyInput != null) {
    joyInput.initialize();
}
```

Input instances are created by the context:
-   `LwjglWindow.getKeyInput()` returns `new SdlKeyInput(this)` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:851-856]()
-   `LwjglWindow.getMouseInput()` returns `new SdlMouseInput(this)` [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/LwjglWindow.java:843-848]()
-   `LwjglWindow.getJoyInput()` returns `new SdlJoystickInput()` [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:835-840]()

### Input Context Reset

When the window is recreated (e.g., after changing display settings), input contexts must be reset [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:776-783]():

```java
if (keyInput != null && keyInput.isInitialized()) {
    keyInput.resetContext();
}
if (mouseInput != null && mouseInput.isInitialized()) {
    mouseInput.resetContext();
}
```

This re-registers SDL callbacks with the new window handle [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:194-242]().

Sources: [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlKeyInput.java:49-207](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlMouseInput.java:65-408](), [jme3-lwjgl3/src/main/java/com/jme3/input/lwjgl/SdlJoystickInput.java:50-234](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglContext.java:261-292]()

## Platform-Specific Features

### Desktop-Only Features

**Multiple Renderer Backends**
Desktop supports both LWJGL and JOGL backends [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-190]():
-   LWJGL: Default, uses native LWJGL bindings
-   JOGL: Alternative, uses JogAmp JOGL bindings

**AWT Integration**
Desktop can embed rendering in AWT/Swing via `AwtPanelsContext` [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:1-299]():
-   Creates `AwtPanel` with off-screen window
-   Renders to framebuffer, copies to AWT `Canvas`
-   Integrates with Swing component hierarchy

**Headless Rendering**
`LwjglOffscreenBuffer` enables server-side rendering [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:1-116]():
-   No visible window
-   Useful for screenshots, video encoding, AI training

### Android-Specific Features

**Lifecycle Management**
Android context handles activity lifecycle events:
-   `onPause()` / `onResume()` - Releases/restores GL context
-   `onDestroy()` - Cleanup
-   `onLowMemory()` - Memory pressure handling

**Touch Input**
Android provides multi-touch events through `TouchInput`:
-   Touch position, pressure, size
-   Multi-finger gestures
-   Emulation of mouse/keyboard for compatibility

### VR Platform Support

The VR module [jme3-vr/build.gradle:1-31]() extends desktop support for VR headsets:

```mermaid
graph LR
    LwjglContext["LwjglContext<br/>(Base Desktop)"]
    
    LwjglContextVR["LwjglContextVR<br/>(VR Extension)"]
    
    OSVR["OSVR<br/>Open VR API"]
    LibOVR["LibOVR<br/>Oculus SDK"]
    OpenVR["OpenVR<br/>SteamVR"]
    
    LwjglContext --> LwjglContextVR
    
    LwjglContextVR --> OSVR
    LwjglContextVR --> LibOVR
    LwjglContextVR --> OpenVR
```

**VR Platform Architecture**

VR support [jme3-vr/src/main/java/com/jme3/system/lwjgl/LwjglContextVR.java:1-330]() adds:
-   Dual eye rendering with separate view matrices
-   Head tracking integration
-   Controller input via VR APIs
-   Render-to-texture for head-mounted displays

Dependencies include LWJGL3 bindings for OVR and OpenVR [jme3-vr/build.gradle:12-21]():
```gradle
api libs.lwjgl3.ovr
api libs.lwjgl3.openvr
```

Sources: [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:131-190](), [jme3-desktop/src/main/java/com/jme3/system/awt/AwtPanelsContext.java:1-299](), [jme3-lwjgl/src/main/java/com/jme3/system/lwjgl/LwjglOffscreenBuffer.java:1-116](), [jme3-vr/build.gradle:1-31](), [jme3-vr/src/main/java/com/jme3/system/lwjgl/LwjglContextVR.java:1-330]()

## Storage and Resource Management

Platform-specific storage locations are managed through `JmeSystemDelegate.getStorageFolder()`:

### Desktop Storage

[jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:92-123]():
-   **Internal/External**: Both map to `~/.jme3/`
-   Creates directory if it doesn't exist
-   Returns `null` if low permissions mode is active

### Android Storage

[jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:134-175]():
-   **Internal**: `/data/data/<package>/app_/` - Private to app, deleted on uninstall
-   **External**: `/mnt/sdcard/Android/data/<package>/files/` - Accessible via USB, deleted on uninstall

Both use Android API methods:
-   `Context.getDir()` for internal
-   `Context.getExternalFilesDir()` for external

### Asset Loading

Asset configuration differs per platform [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:74-76]():
-   **Desktop**: `com/jme3/asset/Desktop.cfg`
-   **Android**: `com/jme3/asset/Android.cfg`

These configs specify:
-   Asset loaders for various formats
-   Classpath roots for resources
-   Platform-specific texture compression support

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystemDelegate.java:92-123](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:134-175]()

## Summary of Platform Support Components

| Component           | Desktop            | Android          | iOS          | Purpose                                |
|---------------------|--------------------|------------------|--------------|----------------------------------------|
| `JmeSystemDelegate` | `JmeDesktopSystem` | `JmeAndroidSystem` | `JmeIosSystem` | Platform-specific system operations    |
| Context             | `LwjglWindow`      | `OGLESContext`   | `IGLESContext` | Graphics context management            |
| OpenGL              | OpenGL 2.0-4.5     | OpenGL ES 3.0+   | OpenGL ES 2.0/3.0 | Graphics API                           |
| Window Library      | GLFW               | Android SurfaceView | iOS UIView   | Windowing system                       |
| Keyboard            | `SdlKeyInput`      | `AndroidInput`   | `IosInput`   | Keyboard events                        |
| Mouse               | `SdlMouseInput`    | N/A              | N/A          | Mouse events                           |
| Touch               | N/A                | `AndroidInput`   | `IosInput`   | Touch events                           |
| Joystick            | `SdlJoystickInput` | N/A              | N/A          | Game controller support                |
| Audio               | LWJGL OpenAL       | Android OpenAL Soft | iOS OpenAL   | Audio rendering                        |
| Native Libs         | Extract + load     | Direct `loadLibrary()` | iOS frameworks | Native code loading                    |
| Storage             | `~/.jme3/`         | App-specific dirs | App sandbox  | Persistent storage                     |

The platform support architecture enables jMonkeyEngine to provide a consistent API across diverse platforms while accommodating the unique requirements and capabilities of each target environment. Platform detection, context abstraction, and native library management work together to make cross-platform development transparent to application developers.

Sources: [jme3-core/src/main/java/com/jme3/system/JmeSystem.java:1-309](), [jme3-core/src/main/java/com/jme3/system/Platform.java:1-219](), [jme3-desktop/src/main/java/com/jme3/system/JmeDesktopSystem.java:1-299](), [jme3-android/src/main/java/com/jme3/system/android/JmeAndroidSystem.java:1-195](), [jme3-lwjgl3/src/main/java/com/jme3/system/lwjgl/LwjglWindow.java:1-1036]()

---

