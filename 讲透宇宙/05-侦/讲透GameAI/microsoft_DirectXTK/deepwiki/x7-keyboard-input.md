<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Keyboard Input · fetched 2026-11-12 -->

# Keyboard Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Inc/GamePad.h
- Inc/Keyboard.h
- Inc/Mouse.h
- Src/GamePad.cpp
- Src/Keyboard.cpp
- Src/Mouse.cpp
- Src/pch.h

</details>



The Keyboard Input system in DirectXTK provides a simple, cross-platform way to handle keyboard input in DirectX 11 applications. This page documents the Keyboard class, its state representation, and platform-specific implementations. For other input methods, see GamePad Input and Mouse Input.

## Overview

The Keyboard input system is built around the `Keyboard` singleton class which provides access to the current state of all keyboard keys. The system supports three platform implementations:

1. **Win32 Desktop**: Uses window messages (WM_KEYDOWN, WM_KEYUP, etc.)
2. **Windows Store/UWP**: Uses Core Window events
3. **GameInput (Xbox/Gaming)**: Uses the GameInput API

```mermaid
classDiagram
    class Keyboard {
        +GetState() State
        +Reset() void
        +IsConnected() bool
        +ProcessMessage(UINT, WPARAM, LPARAM) void
        +SetWindow() void
        +Get() Keyboard&
    }

    class State {
        +bitfields for all keys
        +IsKeyDown(Keys) bool
        +IsKeyUp(Keys) bool
    }

    class KeyboardStateTracker {
        +State released
        +State pressed
        +State lastState
        +Update(State) void
        +Reset() void
        +IsKeyPressed(Keys) bool
        +IsKeyReleased(Keys) bool
    }

    class Impl {
        #State mState
        #Keyboard* mOwner
        +GetState(State&) void
        +Reset() void
        +IsConnected() bool
    }

    Keyboard *-- Impl : contains
    Keyboard --> State : returns
    KeyboardStateTracker --> State : tracks
```

Sources: [Inc/Keyboard.h:64-545](), [Src/Keyboard.cpp:486-599]()

## Keyboard Key Representation

The Keyboard system provides an enum `Keys` that defines all supported keyboard keys, and a `State` struct that efficiently represents the state of all keys using bit fields.

```mermaid
graph TD
    A["Application Code"] -->|"References"| B["Keyboard::Keys Enum"]
    A -->|"Gets"| C["Keyboard::State"]
    C -->|"Contains"| D["Bit fields for 256 keys"]
    C -->|"Provides"| E["IsKeyDown(Keys)"]
    C -->|"Provides"| F["IsKeyUp(Keys)"]
    
    G["KeyboardStateTracker"] -->|"Compares"| C
    G -->|"Provides"| H["IsKeyPressed(Keys)"]
    G -->|"Provides"| I["IsKeyReleased(Keys)"]
```

Sources: [Inc/Keyboard.h:77-257](), [Inc/Keyboard.h:259-478]()

## Platform-Specific Implementations

The Keyboard class has different implementations depending on the target platform, selected at compile time:

```mermaid
graph TD
    A["Keyboard Class"] --> B{"Platform?"}
    B -->|"Win32 Desktop"| C["Win32 Implementation"]
    B -->|"UWP/CoreWindow"| D["CoreWindow Implementation"]
    B -->|"Xbox/GameInput"| E["GameInput Implementation"]
    
    C -->|"Uses"| F["Window Messages<br>WM_KEYDOWN<br>WM_KEYUP<br>etc."]
    D -->|"Uses"| G["Windows.UI.Core<br>AcceleratorKeyEventArgs"]
    E -->|"Uses"| H["GameInput API<br>IGameInputDevice"]
```

Sources: [Src/Keyboard.cpp:52-602]()

## Using the Keyboard Class

### Basic State Querying

To check if keys are currently pressed:

```cpp
auto& kb = DirectX::Keyboard::Get();
DirectX::Keyboard::State state = kb.GetState();

if (state.IsKeyDown(DirectX::Keyboard::Keys::Space))
{
    // Space bar is currently pressed
}

if (state.A)
{
    // 'A' key is currently pressed (direct field access)
}
```

Sources: [Inc/Keyboard.h:453-473]()

### State Tracking

The `KeyboardStateTracker` helps detect when keys are first pressed or released:

```cpp
// Create a tracker (typically as a member variable)
DirectX::Keyboard::KeyboardStateTracker tracker;

// In your update loop:
DirectX::Keyboard::State state = DirectX::Keyboard::Get().GetState();
tracker.Update(state);

// Check for keys that were just pressed this frame
if (tracker.IsKeyPressed(DirectX::Keyboard::Keys::Enter))
{
    // Enter key was just pressed
}

// Check for keys that were just released this frame
if (tracker.IsKeyReleased(DirectX::Keyboard::Keys::Escape))
{
    // Escape key was just released
}
```

Sources: [Inc/Keyboard.h:480-506](), [Src/Keyboard.cpp:669-692]()

## Platform Integration

### Win32 Desktop Applications

For Win32 applications, you need to call the `ProcessMessage` method from your window procedure:

```cpp
LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam)
{
    switch (message)
    {
    case WM_ACTIVATE:
    case WM_ACTIVATEAPP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        break;

    case WM_KEYDOWN:
    case WM_SYSKEYDOWN:
    case WM_KEYUP:
    case WM_SYSKEYUP:
        Keyboard::ProcessMessage(message, wParam, lParam);
        break;
    }
    
    // ...rest of window procedure...
}
```

Sources: [Src/Keyboard.cpp:537-599](), [Inc/Keyboard.h:534]()

### UWP/Windows Store Applications

For UWP applications, set the CoreWindow in your app initialization:

```cpp
void App::SetWindow(CoreWindow^ window)
{
    Keyboard::Get().SetWindow(window);
}
```

Sources: [Inc/Keyboard.h:517-532](), [Src/Keyboard.cpp:293-324]()

### GameInput Implementation (Xbox)

For platforms using GameInput, the system automatically registers with the GameInput service to receive keyboard events.

Sources: [Src/Keyboard.cpp:81-104]()

## Input Flow Sequence

Here's how the keyboard input flows through the system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Kbd as Keyboard
    participant Impl as Platform Implementation
    participant Tracker as KeyboardStateTracker
    
    alt Win32
        App->>Kbd: ProcessMessage(WM_KEYDOWN, wParam, lParam)
        Kbd->>Impl: Update internal state
    else UWP/CoreWindow
        Note over App,Impl: CoreWindow events update state automatically
    else GameInput
        Note over App,Impl: GameInput API updates state when polled
    end
    
    App->>Kbd: GetState()
    Kbd->>Impl: Get current state
    Impl-->>Kbd: Return state
    Kbd-->>App: Return state
    
    App->>Tracker: Update(state)
    Tracker->>Tracker: Compare with lastState
    Tracker->>Tracker: Update pressed/released flags
    
    App->>Tracker: IsKeyPressed(Keys::Space)
    Tracker-->>App: true/false based on transition
```

Sources: [Src/Keyboard.cpp:636-641](), [Src/Keyboard.cpp:669-687]()

## Implementation Details

### State Storage

The `State` struct stores the state of 256 possible key codes in a compact bit-packed format. Each key is represented by a single bit indicating whether it's pressed (1) or released (0).

Sources: [Inc/Keyboard.h:259-478](), [Src/Keyboard.cpp:19]()

### Modifier Keys

The system correctly distinguishes between left and right modifier keys (Shift, Ctrl, Alt), handling them as separate keys:

```cpp
// Check for left and right shift keys individually
if (state.LeftShift && !state.RightShift)
{
    // Only left shift is pressed
}
```

Sources: [Inc/Keyboard.h:201-206]()

### Reset on Focus Change

The keyboard state is automatically reset when the application loses or gains focus to prevent "stuck" keys:

```cpp
case WM_ACTIVATE:
case WM_ACTIVATEAPP:
    pImpl->Reset();
    return;
```

Sources: [Src/Keyboard.cpp:544-551]()

## Feature Detection

The `IsConnected()` method can be used to detect if a keyboard is available:

```cpp
if (DirectX::Keyboard::Get().IsConnected())
{
    // Keyboard is connected
}
```

Sources: [Inc/Keyboard.h:515](), [Src/Keyboard.cpp:522-525](), [Src/Keyboard.cpp:273-290](), [Src/Keyboard.cpp:170-173]()

---

