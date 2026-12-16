<!-- source: DeepWiki mcp.deepwiki.com · repo libgdx/libgdx · page 2 Application Lifecycle · fetched 2026-11-12 -->

# Application Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java
- backends/gdx-backend-headless/src/com/badlogic/gdx/backends/headless/mock/graphics/MockGraphics.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglAWTFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplicationConfiguration.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglCanvas.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglFrame.java
- backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglGraphics.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Input.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowAdapter.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowConfiguration.java
- backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3WindowListener.java
- backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGraphics.java
- gdx/src/com/badlogic/gdx/Application.java
- gdx/src/com/badlogic/gdx/Graphics.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/LwjglTestStarter.java
- tests/gdx-tests-lwjgl/src/com/badlogic/gdx/tests/lwjgl/SwingLwjglTest.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/AwtTestLWJGL.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3DebugStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/Lwjgl3TestStarter.java
- tests/gdx-tests-lwjgl3/src/com/badlogic/gdx/tests/lwjgl3/MultiWindowTest.java

</details>



This page describes the initialization, execution, and termination phases of a LibGDX application across all supported platforms. It covers how LibGDX applications are bootstrapped, how the main loop processes frame updates, and how platform-specific lifecycle events are handled.

For information about the general architecture of LibGDX, see the Framework Architecture Overview. For specifics about the Input System, see [Input System](#2.1).

## Overview of the Application Lifecycle

LibGDX applications follow a consistent lifecycle regardless of the platform they run on (Android, desktop, web, iOS). The lifecycle is managed by platform-specific implementations of the `Application` interface, with a unified API exposed to application code through the `ApplicationListener` interface.

```mermaid
flowchart TD
    A["Application Creation"] --> B["Initialization"]
    B --> C["Main Loop"]
    C --> D["Termination"]
    
    subgraph Initialization ["Initialization"]
        B1["Create platform-specific application"]
        B2["Initialize subsystems"]
        B3["Set up Gdx static references"]
        B4["Call ApplicationListener.create()"]
    end
    
    subgraph MainLoop ["Main Loop"]
        C1["Process Input"]
        C2["Execute Runnables"]
        C3["Update"]
        C4["Render"]
        C5["Handle Platform Events"]
        
        C1 --> C2 --> C3 --> C4 --> C5
        C5 -.-> C1
    end
    
    subgraph Termination ["Termination"]
        D1["Call ApplicationListener.pause()"]
        D2["Call ApplicationListener.dispose()"]
        D3["Dispose subsystems"]
    end
    
    B --> B1 --> B2 --> B3 --> B4
    C --> C1
    D --> D1 --> D2 --> D3
```

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:73-190]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:140-254]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:118-163]()

## Platform-Specific Application Implementations

LibGDX provides platform-specific implementations of the `Application` interface. These handle system-specific details and manage the interaction between the platform and the LibGDX application code.

```mermaid
classDiagram
    class Application {
        <<interface>>
        +getApplicationListener() ApplicationListener
        +getGraphics() Graphics
        +getAudio() Audio
        +getInput() Input
        +getFiles() Files
        +getNet() Net
        +getType() ApplicationType
        +exit() void
        +postRunnable(Runnable) void
        +addLifecycleListener(LifecycleListener) void
    }
    
    class AndroidApplicationBase {
        <<interface>>
    }

    class Lwjgl3ApplicationBase {
        <<interface>>
    }

    Application <|-- AndroidApplicationBase
    Application <|-- Lwjgl3ApplicationBase
    
    AndroidApplicationBase <|-- AndroidApplication
    AndroidApplicationBase <|-- AndroidFragmentApplication
    AndroidApplicationBase <|-- AndroidDaydream
    AndroidApplicationBase <|-- AndroidLiveWallpaper
    
    Lwjgl3ApplicationBase <|-- Lwjgl3Application
    
    class AndroidApplication {
        -ApplicationListener listener
        -AndroidGraphics graphics
        -AndroidInput input
        -AndroidAudio audio
        +initialize(ApplicationListener) void
        #onPause() void
        #onResume() void
    }
    
    class LwjglApplication {
        -ApplicationListener listener
        -LwjglGraphics graphics
        -LwjglInput input
        +mainLoop() void
    }
    
    class Lwjgl3Application {
        -Array~Lwjgl3Window~ windows
        -Lwjgl3Audio audio
        +Lwjgl3Application(ApplicationListener, Lwjgl3ApplicationConfiguration) void
        #loop() void
    }
```

- The **AndroidApplication** class sets up Android-specific subsystems including AndroidGraphics, AndroidInput, and AndroidAudio. It hooks into Android's lifecycle callbacks like `onPause` and `onResume`.  
- The **LwjglApplication** class drives the Desktop LWJGL backend, managing the main loop and initializing graphics, input, audio, and other subsystems.  
- The **Lwjgl3Application** supports LWJGL3 based desktop environments with a multi-window system and GLFW integration.

Sources:  
- [gdx/src/com/badlogic/gdx/Application.java:17-67]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:45-135]()  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:44-138]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:61-95]()

## Application Initialization

When a LibGDX application starts, it goes through a platform-specific initialization sequence to set up all required subsystems and prepare the environment for rendering and input handling.

### Common Initialization Steps

- Create the platform-specific `Application` instance.  
- Load native libraries using platform-appropriate loaders (e.g., `LwjglNativesLoader` or `Lwjgl3NativesLoader`).  
- Initialize core subsystems: Graphics, Audio, Input, Files, and Networking.  
- Set static references in the `Gdx` class, such as `Gdx.app`, `Gdx.graphics`, `Gdx.audio`, `Gdx.input`, `Gdx.files`, and `Gdx.net`.  
- Call the `create()` method on the provided `ApplicationListener` to initialize game logic and resources.

### Android Initialization

Android initialization occurs typically in the `onCreate` method of an `AndroidApplication` (which extends Android `Activity`). It configures EGL context and graphics surface via `AndroidGraphics`, initializes input and audio, and sets up the OpenGL rendering thread via GLSurfaceView callbacks.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:116-179]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:56-86]()

### Desktop LWJGL3 Initialization

The LWJGL3 backend initializes GLFW, sets up the OpenGL context, and configures the primary window. Audio subsystem initialization happens here, and the primary window is created which holds the OpenGL context.

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:118-151]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Graphics.java:40-113]()

## Main Loop and Rendering

LibGDX applications incorporate a main loop that updates the application state and triggers rendering every frame.

### Android Main Loop

On Android, the `AndroidGraphics` class implements the `GLSurfaceView.Renderer` interface. The `onDrawFrame` callback on the GL thread serves as the main loop iteration for rendering and updating. Lifecycles such as pause and resume are handled via the Android `Activity`.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidGraphics.java:56-90]()  

### Desktop LWJGL3 Main Loop

LWJGL3 applications run a loop in the main thread where input events are polled, audio is updated, all application windows are updated and rendered, platform events are processed, runnables queued to the render thread are executed, and frame timing is maintained.

Sources:  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:165-200]()  

### Web (GWT) Main Loop

GWT-based applications rely on the browser's `requestAnimationFrame` mechanism. `GwtGraphics` manages the WebGL context and performs drawing and updating on the browser's render loop.

Sources:  
- [backends/gdx-backends-gwt/src/com/badlogic/gdx/backends/gwt/GwtGraphics.java:58-110]()

## Lifecycle Events

LibGDX uses the `ApplicationListener` interface to communicate lifecycle events to the application:

| Platform | Create                    | Pause                               | Resume                              | Dispose                              |
|----------|---------------------------|-----------------------------------|------------------------------------|------------------------------------|
| Android  | Initialization in `initialize()` | `onPause()` triggers `ApplicationListener.pause()` [AndroidApplication.java:311]() | `onResume()` triggers `ApplicationListener.resume()` [AndroidApplication.java:286]() | `onDestroy()` triggers `ApplicationListener.dispose()` [AndroidApplication.java:345]() |
| LWJGL3   | Constructor / window creation | `focusLost()` triggers `pause()` [Lwjgl3Window.java:75-87]() | `focusGained()` triggers `resume()` [Lwjgl3Window.java:63-74]() | `cleanup()` triggers `dispose()` [Lwjgl3Application.java:247]() |

This design allows the application to respond to platform-specific lifecycle changes in a uniform way.

Sources:  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:286-350]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Window.java:57-126]()  

## Runnable Execution and Threading Model

To safely execute code on the rendering thread from other threads (such as the main logic thread), LibGDX provides the `postRunnable(Runnable)` method. Submitted runnables are queued and executed sequentially during the main loop on the render thread.

```mermaid
flowchart TD
    subgraph LogicThread ["Logic Thread"]
        A["postRunnable(task)"]
    end
    
    subgraph RenderThread ["Render Thread"]
        B["Start of Main Loop"]
        C["Copy runnable queue to execution list"]
        D["Execute runnables sequentially"]
        E["render()"]
    end
    
    A -->|"Add to runnables queue"| C
    B --> C --> D --> E
```

This mechanism avoids threading issues by serializing execution of async tasks on the main rendering thread.

Sources:  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplication.java:53-55]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:190-198]()  

## Lifecycle Listeners

Besides the main `ApplicationListener`, LibGDX supports `LifecycleListener` instances that can be added to the application to receive lifecycle callbacks such as `pause()`, `resume()`, and `dispose()`. This allows loosely coupled subsystems or extensions to manage their lifecycle behavior independently.

Sources:  
- [gdx/src/com/badlogic/gdx/LifecycleListener.java]()  
- [backends/gdx-backend-android/src/com/badlogic/gdx/backends/android/AndroidApplication.java:58]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3Application.java:75]()

## Configuration and Performance Tuning

Platform behavior can be customized via configuration classes:

- **AndroidApplicationConfiguration** — Controls Android-specific features like immersive mode, use of accelerometer, etc.

- **LwjglApplicationConfiguration** — Controls LWJGL-specific settings such as vsync, window dimensions, fullscreen mode, and frame rates.

- **Lwjgl3ApplicationConfiguration** — Controls GLFW and LWJGL3-specific windowing flags, multi-window support, OpenGL context versions, and audio settings.

These configurations impact lifecycle behavior, main loop timing, and resource initialization.

Sources:  
- [backends/gdx-backend-lwjgl/src/com/badlogic/gdx/backends/lwjgl/LwjglApplicationConfiguration.java:33-117]()  
- [backends/gdx-backend-lwjgl3/src/com/badlogic/gdx/backends/lwjgl3/Lwjgl3ApplicationConfiguration.java:43-77]()  

## Related Systems

For more detailed information on specific subsystems, see:  
- [Input System](#2.1) — Platform-specific input handling and `InputProcessor`.  
- [Audio System](#2.2) — Sound and Music lifecycle management and platform audio implementations.  
- [File System and Networking](#2.3) — Cross-platform file access and network request abstractions.

---

