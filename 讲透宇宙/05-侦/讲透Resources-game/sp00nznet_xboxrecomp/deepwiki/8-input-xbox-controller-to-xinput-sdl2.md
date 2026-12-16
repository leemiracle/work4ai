<!-- source: DeepWiki mcp.deepwiki.com · repo sp00nznet/xboxrecomp · page 8 Input: Xbox Controller to XInput/SDL2 · fetched 2026-11-16 -->

# Input: Xbox Controller to XInput/SDL2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/apu/apu_mmio_hook.c](src/apu/apu_mmio_hook.c)
- [src/audio/CMakeLists.txt](src/audio/CMakeLists.txt)
- [src/audio/dsound_xbox.h](src/audio/dsound_xbox.h)
- [src/input/CMakeLists.txt](src/input/CMakeLists.txt)
- [src/input/README.md](src/input/README.md)
- [src/input/xinput_device.c](src/input/xinput_device.c)
- [src/input/xinput_xbox.h](src/input/xinput_xbox.h)

</details>



The `xbox_input` library provides a compatibility layer that translates the original Xbox Peripheral Port (XPP) input API into modern host APIs. It abstracts the structural differences between the original Xbox controller—which featured pressure-sensitive analog face buttons—and modern gamepads used on Windows (via XInput) and Linux (via SDL2) [src/input/xinput_device.c:1-11]().

## System Architecture

The library exposes a unified API that mirrors the original Xbox XDK input functions. Internally, it selects a backend based on the target platform at compile time [src/input/CMakeLists.txt:9-14]().

### Data Flow: Host to Xbox Translation

The following diagram illustrates how raw host events are transformed into the `XBOX_INPUT_STATE` structure used by recompiled games.

**Input Translation Pipeline**
```mermaid
graph TD
    subgraph "Host Layer"
        "XInput_API"["Windows XInput"]
        "SDL2_API"["Linux SDL2 GameController"]
    end

    subgraph "xbox_input Library"
        "Backend_Selector"{"#if defined(_WIN32)"}
        "XInput_Backend"["xinput_device.c (Windows)"]
        "SDL2_Backend"["xinput_device.c (Linux)"]
        "Mapping_Logic"["Analog/Digital Mapping Logic"]
    end

    subgraph "Game Space"
        "XBOX_INPUT_STATE"["XBOX_INPUT_STATE Structure"]
        "Game_Logic"["Recompiled Game Logic"]
    end

    "XInput_API" --> "XInput_Backend"
    "SDL2_API" --> "SDL2_Backend"
    "XInput_Backend" --> "Backend_Selector"
    "SDL2_Backend" --> "Backend_Selector"
    "Backend_Selector" --> "Mapping_Logic"
    "Mapping_Logic" --> "XBOX_INPUT_STATE"
    "XBOX_INPUT_STATE" --> "Game_Logic"
```
Sources: [src/input/xinput_device.c:1-11](), [src/input/xinput_xbox.h:53-56](), [src/input/CMakeLists.txt:9-14]()

## Data Structures

The library defines structures that match the memory layout expected by the original Xbox kernel and game code.

### XBOX_INPUT_STATE
This is the primary structure returned by `xbox_InputGetState`. It contains a packet number for change tracking and the `XBOX_GAMEPAD` state [src/input/xinput_xbox.h:53-56]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `dwPacketNumber` | `DWORD` | Incremented every time the controller state changes [src/input/xinput_xbox.h:54](). |
| `Gamepad` | `XBOX_GAMEPAD` | Detailed state of buttons and sticks [src/input/xinput_xbox.h:55](). |

### XBOX_GAMEPAD
The Xbox controller used a unique layout where face buttons were analog [src/input/xinput_xbox.h:44-51]().

*   **`wButtons`**: A bitmask for digital-only buttons (D-Pad, Start, Back, Thumbstick clicks) [src/input/xinput_xbox.h:45]().
*   **`bAnalogButtons[8]`**: An array of 8 bytes (0-255) representing pressure levels for A, B, X, Y, Black, White, Left Trigger, and Right Trigger [src/input/xinput_xbox.h:46]().
*   **Thumbsticks**: Four `SHORT` values for LX, LY, RX, RY axes (-32768 to 32767) [src/input/xinput_xbox.h:47-50]().

Sources: [src/input/xinput_xbox.h:31-80](), [src/input/README.md:63-79]()

## Controller Mapping

Since modern controllers (XInput/SDL2) typically have digital face buttons and analog triggers, the library performs the following mappings to populate the `bAnalogButtons` array:

| Xbox Analog Index | Xbox Button | Modern Equivalent | Translation Logic |
| :--- | :--- | :--- | :--- |
| `XBOX_BUTTON_A` (0) | A | A / Cross | Digital (0 or 255) |
| `XBOX_BUTTON_B` (1) | B | B / Circle | Digital (0 or 255) |
| `XBOX_BUTTON_X` (2) | X | X / Square | Digital (0 or 255) |
| `XBOX_BUTTON_Y` (3) | Y | Y / Triangle | Digital (0 or 255) |
| `XBOX_BUTTON_BLACK` (4) | Black | Right Bumper | Digital (0 or 255) |
| `XBOX_BUTTON_WHITE` (5) | White | Left Bumper | Digital (0 or 255) |
| `XBOX_BUTTON_LTRIGGER` (6)| L Trigger | Left Trigger | Analog (0-255) |
| `XBOX_BUTTON_RTRIGGER` (7)| R Trigger | Right Trigger | Analog (0-255) |

Sources: [src/input/xinput_device.c:57-70](), [src/input/README.md:113-130]()

## Key Functions

### Initialization and Connectivity
*   **`xbox_InputInit`**: Initializes the host backend. On Windows, it polls `XInputGetState` to check for connected devices [src/input/xinput_device.c:27-34](). On Linux, it initializes the `SDL_INIT_GAMECONTROLLER` subsystem and opens available joysticks [src/input/xinput_device.c:142-147]().
*   **`xbox_InputIsConnected`**: Returns the cached connection status for a specific port (0-3) [src/input/xinput_device.c:92-96]().

### State Management
*   **`xbox_InputGetState`**: Polls the host API and translates the data into `XBOX_INPUT_STATE`.
    *   **Windows**: Uses `XInputGetState` and masks `wButtons` to remove high-order bits that didn't exist on Xbox [src/input/xinput_device.c:44-55]().
    *   **Linux**: Uses `SDL_GameControllerGetButton` and `SDL_GameControllerGetAxis` to manually construct the bitmask and analog array [src/input/xinput_device.c:166-185]().
*   **`xbox_InputSetState`**: Handles vibration. It maps `XBOX_VIBRATION` (left/right motor speeds) to the host's vibration function (e.g., `XInputSetState`) [src/input/xinput_device.c:80-90]().

**Code Entity Association**
```mermaid
classDiagram
    class xbox_input_API {
        <<Interface>>
        +xbox_InputInit()
        +xbox_InputGetState(dwPort, pState)
        +xbox_InputSetState(dwPort, pVibration)
        +xbox_InputIsConnected(dwPort)
    }

    class XInput_Backend {
        +XInputGetState()
        +XInputSetState()
        -g_controller_connected[4]
    }

    class SDL2_Backend {
        +SDL_GameControllerUpdate()
        +SDL_GameControllerGetButton()
        -g_pads[4]
    }

    xbox_input_API <|-- XInput_Backend : _WIN32
    xbox_input_API <|-- SDL2_Backend : !(_WIN32)
```
Sources: [src/input/xinput_device.c:17-150](), [src/input/xinput_xbox.h:85-110]()

## Vibration Handling

The Xbox supports two vibration motors: a low-frequency (large) motor and a high-frequency (small) motor. These are controlled via the `XBOX_VIBRATION` structure, where values range from 0 to 65535 [src/input/xinput_xbox.h:58-61]().

On Windows, these values are passed directly to `XINPUT_VIBRATION` [src/input/xinput_device.c:87-89](). On Linux, the implementation utilizes `SDL_GameControllerRumble` [src/input/xinput_device.c:198-204]().

Sources: [src/input/xinput_device.c:80-90](), [src/input/xinput_device.c:193-206](), [src/input/xinput_xbox.h:58-61]()

---

