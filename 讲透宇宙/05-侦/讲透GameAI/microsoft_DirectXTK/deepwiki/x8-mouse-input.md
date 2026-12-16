<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/DirectXTK · extra page Mouse Input · fetched 2026-11-12 -->

# Mouse Input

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



This page documents the Mouse class in DirectXTK, which provides a straightforward interface for handling mouse input across different Windows platforms. The Mouse class manages mouse state including button presses, cursor position, and scroll wheel movement, while handling platform-specific details behind a consistent API.

For keyboard input, see [Keyboard Input](#3.2), and for gamepad input, see [GamePad Input](#3.1).

## Overview

The Mouse class provides an abstraction layer over platform-specific mouse input systems, allowing you to:
- Track mouse button states (left, right, middle, and extended buttons)
- Monitor cursor position in both absolute and relative modes
- Track scroll wheel movement
- Control cursor visibility
- Detect when the mouse is connected or disconnected

```mermaid
graph TD
    A["Application"] --> B["Mouse"]
    B --> C["Mouse::Impl"]
    C --> D1["Win32 Desktop Implementation<br>WM_ message handling"]
    C --> D2["UWP Implementation<br>CoreWindow events"]
    C --> D3["GameInput Implementation<br>Xbox/GDK platforms"]
    
    B --> E["Mouse::State"]
    E --> E1["leftButton, rightButton, etc."]
    E --> E2["x, y coordinates"]
    E --> E3["scrollWheelValue"]
    
    B --> F["Mode enum"]
    F --> F1["MODE_ABSOLUTE"]
    F --> F2["MODE_RELATIVE"]
    
    C --> G["Mouse::ButtonStateTracker"]
    G --> H["UP, HELD, RELEASED, PRESSED"]
```

Sources: [Inc/Mouse.h:64-186](), [Src/Mouse.cpp:58-371](), [Src/Mouse.cpp:544-1032](), [Src/Mouse.cpp:1090-1357]()

## Mouse Modes

The Mouse class supports two operating modes:

| Mode | Description | Best For |
|------|-------------|----------|
| `MODE_ABSOLUTE` | Reports cursor position relative to window origin (0,0) | UI, point-and-click interactions |
| `MODE_RELATIVE` | Reports movement deltas rather than absolute position | First-person cameras, look controls |

The mode can be changed at runtime using the `SetMode()` method:

```cpp
// Switch to relative mode (for camera control)
mouse->SetMode(DirectX::Mouse::MODE_RELATIVE);

// Later, switch back to absolute mode (for UI)
mouse->SetMode(DirectX::Mouse::MODE_ABSOLUTE);
```

When in relative mode, the cursor is hidden and constrained to the window, which is typical behavior for games that use mouse look controls.

Sources: [Inc/Mouse.h:77-81](), [Src/Mouse.cpp:211-243]()

## Mouse State

The `Mouse::State` structure contains the current state of the mouse, which can be retrieved with the `GetState()` method.

```mermaid
classDiagram
    class "Mouse::State" {
        bool leftButton
        bool middleButton
        bool rightButton
        bool xButton1
        bool xButton2
        int x
        int y
        int scrollWheelValue
        Mode positionMode
    }
```

Example usage:

```cpp
// Get the current state
Mouse::State state = mouse->GetState();

// Check button states
if (state.leftButton) {
    // Left button is pressed
}

// Get cursor position
int cursorX = state.x;
int cursorY = state.y;

// Check scroll wheel
int scrollDelta = state.scrollWheelValue;
```

The scroll wheel value accumulates until reset with `ResetScrollWheelValue()`.

Sources: [Inc/Mouse.h:83-94](), [Src/Mouse.cpp:144-199]()

## Button State Tracking

The `ButtonStateTracker` class provides transition detection for mouse buttons, allowing you to easily detect when buttons are pressed or released.

```mermaid
classDiagram
    class "Mouse::ButtonStateTracker" {
        enum ButtonState
        ButtonState leftButton
        ButtonState middleButton
        ButtonState rightButton
        ButtonState xButton1
        ButtonState xButton2
        void Update(const State&)
        void Reset()
        State GetLastState()
    }
    
    class "ButtonState" {
        <<enumeration>>
        UP
        HELD
        RELEASED
        PRESSED
    }
    
    "Mouse::ButtonStateTracker" --> "ButtonState"
```

Button states can be:
- `UP`: Button is not pressed
- `HELD`: Button is being held down
- `RELEASED`: Button was just released this frame
- `PRESSED`: Button was just pressed this frame

Example usage:

```cpp
// Create tracker
Mouse::ButtonStateTracker tracker;

// In game loop:
Mouse::State state = mouse->GetState();
tracker.Update(state);

// Check for button press events
if (tracker.leftButton == Mouse::ButtonStateTracker::PRESSED) {
    // Left button was just pressed
}

// Check for button release events
if (tracker.rightButton == Mouse::ButtonStateTracker::RELEASED) {
    // Right button was just released
}
```

Sources: [Inc/Mouse.h:96-130](), [Src/Mouse.cpp:668-692]()

## Platform Integration

### Win32 Desktop Applications

For Win32 desktop applications, you need to:
1. Create a Mouse instance
2. Set the window handle
3. Forward window messages to the Mouse processor

Setup:

```cpp
// Create the mouse instance
m_mouse = std::make_unique<Mouse>();
m_mouse->SetWindow(hWnd);
```

In your window procedure:

```cpp
LRESULT CALLBACK WndProc(HWND hWnd, UINT message, WPARAM wParam, LPARAM lParam)
{
    switch (message)
    {
    case WM_ACTIVATE:
    case WM_ACTIVATEAPP:
    case WM_INPUT:
    case WM_MOUSEMOVE:
    case WM_LBUTTONDOWN:
    case WM_LBUTTONUP:
    case WM_RBUTTONDOWN:
    case WM_RBUTTONUP:
    case WM_MBUTTONDOWN:
    case WM_MBUTTONUP:
    case WM_MOUSEWHEEL:
    case WM_XBUTTONDOWN:
    case WM_XBUTTONUP:
    case WM_MOUSEHOVER:
        Mouse::ProcessMessage(message, wParam, lParam);
        break;
    
    // ... other message handling
    }
}
```

Sources: [Src/Mouse.cpp:1054-1088](), [Src/Mouse.cpp:374-498]()

### UWP/Windows Store Applications

For UWP apps:
1. Create a Mouse instance
2. Set the CoreWindow in your app initialization

```cpp
// In your app's SetWindow method
void App::SetWindow(CoreWindow^ window)
{
    m_mouse->SetWindow(window);
}

// For DPI changes (important for correct scaling)
void App::OnDpiChanged(DisplayInformation^ sender, Object^ args)
{
    m_mouse->SetDpi(sender->LogicalDpi);
}
```

Sources: [Src/Mouse.cpp:518-537](), [Src/Mouse.cpp:760-781]()

### Xbox/GDK Applications

For Xbox or GDK platforms, the Mouse class uses the GameInput API:

```cpp
// Create mouse instance (GameInput is initialized automatically)
m_mouse = std::make_unique<Mouse>();

// Set resolution scale if needed (Xbox specific)
#ifdef _GAMING_XBOX
Mouse::SetResolution(scale);
#endif

// For Win32 + GameInput platforms, still forward these messages:
// WM_ACTIVATE, WM_ACTIVATEAPP, WM_MOUSEMOVE, WM_LBUTTONDOWN,
// WM_LBUTTONUP, WM_RBUTTONDOWN, WM_RBUTTONUP, WM_MBUTTONDOWN,
// WM_MBUTTONUP, WM_MOUSEWHEEL, WM_XBUTTONDOWN, WM_XBUTTONUP
Mouse::ProcessMessage(message, wParam, lParam);
```

The GameInput implementation automatically handles device connection/disconnection and provides relative movement tracking without requiring Win32 message processing for movement.

Sources: [Src/Mouse.cpp:20-95](), [Src/Mouse.cpp:374-498](), [Src/Mouse.cpp:500-515]()

## Managing Relative Mode

When using relative mode (commonly used for first-person camera control), it's important to:

1. Switch to relative mode when appropriate
2. Call `EndOfInputFrame()` at the end of each frame to properly reset relative movement
3. Switch back to absolute mode when showing UI or menus

```cpp
// Start of game/camera control section
mouse->SetMode(Mouse::MODE_RELATIVE);

// Game loop
while (running)
{
    // Get the mouse state
    Mouse::State mouseState = mouse->GetState();
    
    // Use relative movement
    if (mouseState.positionMode == Mouse::MODE_RELATIVE)
    {
        cameraYaw += mouseState.x * rotationSpeed;
        cameraPitch += mouseState.y * rotationSpeed;
    }
    
    // Render frame...
    
    // Important: reset the relative position accumulation
    mouse->EndOfInputFrame();
}

// When showing a menu/UI
mouse->SetMode(Mouse::MODE_ABSOLUTE);
```

The `EndOfInputFrame()` method is crucial for proper handling of relative movement, as it resets the accumulated movement for the next frame.

Sources: [Inc/Mouse.h:142](), [Src/Mouse.cpp:199-254]()

## Cursor Visibility

The Mouse class provides methods to control cursor visibility:

```cpp
// Check if cursor is visible
bool isVisible = mouse->IsVisible();

// Show or hide cursor (in absolute mode)
mouse->SetVisible(true);  // Show cursor
mouse->SetVisible(false); // Hide cursor
```

Note that in relative mode, the cursor is automatically hidden, and the `SetVisible()` method has no effect.

Sources: [Inc/Mouse.h:148-149](), [Src/Mouse.cpp:1214-1269]()

## Singleton Access

The Mouse class provides a singleton accessor method:

```cpp
// Access the global Mouse instance
Mouse& mouse = Mouse::Get();
```

This is useful for global access to mouse input from anywhere in your code.

Sources: [Inc/Mouse.h:179](), [Src/Mouse.cpp:1358-1366]()

## Implementation Details

The Mouse class uses the PIMPL (Pointer to Implementation) idiom to hide platform-specific details. The `Impl` class handles:

```mermaid
graph TD
    A["Mouse"] --> B["Mouse::Impl"]
    B --> C1["State Tracking"]
    B --> C2["Platform Detection"]
    B --> C3["Mode Management"]
    
    B --> D["Platform-specific Implementations"]
    D --> D1["Win32: Uses WM_ messages"]
    D --> D2["UWP: Uses CoreWindow events"]
    D --> D3["GDK: Uses GameInput API"]
    
    C3 --> E1["Absolute Mode"]
    C3 --> E2["Relative Mode"]
    E2 --> F1["Captures cursor in window"]
    E2 --> F2["Hides cursor"]
    E2 --> F3["Tracks movement deltas"]
```

Different implementations are selected based on platform-specific preprocessor definitions:
- `USING_GAMEINPUT`: For Game Development Kit platforms
- `USING_COREWINDOW`: For UWP/Windows Store apps
- Default Win32 implementation for desktop applications

Sources: [Src/Mouse.cpp:57-368](), [Src/Mouse.cpp:544-1032](), [Src/Mouse.cpp:1090-1357]()

---

