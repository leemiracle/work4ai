<!-- source: DeepWiki mcp.deepwiki.com · repo geo-tp/ESP32-Bit-Pirate · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config/TerminalTypeConfigurator.cpp](src/Config/TerminalTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.cpp](src/Config/WifiTypeConfigurator.cpp)
- [src/Config/WifiTypeConfigurator.h](src/Config/WifiTypeConfigurator.h)
- [src/Controllers/ExpanderController.h](src/Controllers/ExpanderController.h)
- [src/Dispatchers/ActionDispatcher.cpp](src/Dispatchers/ActionDispatcher.cpp)
- [src/Dispatchers/ActionDispatcher.h](src/Dispatchers/ActionDispatcher.h)
- [src/Enums/ModeEnum.h](src/Enums/ModeEnum.h)
- [src/Models/Instruction.h](src/Models/Instruction.h)
- [src/Providers/DependencyProvider.cpp](src/Providers/DependencyProvider.cpp)
- [src/Providers/DependencyProvider.h](src/Providers/DependencyProvider.h)
- [src/Shells/HelpShell.h](src/Shells/HelpShell.h)
- [src/States/GlobalState.h](src/States/GlobalState.h)
- [src/main.cpp](src/main.cpp)
- [webui/index.h](webui/index.h)
- [webui/scripts.h](webui/scripts.h)
- [webui/style.h](webui/style.h)

</details>



The ESP32 Bit Pirate firmware follows a layered architecture designed for modularity and hardware abstraction. It decouples the user interface (Terminal and Device views) from the protocol logic (Services) through a central dispatching mechanism.

### High-Level System Flow

A typical command interaction follows a specific pipeline from input to hardware execution:

1.  **Input Capture**: `IInput` implementations (Serial, Web, or Physical Keyboard) capture raw keystrokes.
2.  **Dispatching**: `ActionDispatcher` reads the input, expands aliases, and identifies if the input is a CLI command or a ByteCode instruction.
3.  **Control**: The appropriate `Controller` (e.g., `I2cController`) parses arguments and validates the state.
4.  **Service Execution**: The `Service` (e.g., `I2cService`) performs the low-level hardware bit-banging or peripheral interaction.
5.  **View Update**: Results are sent back to `ITerminalView` (text output) and `IDeviceView` (graphical feedback/pinout).

**Sources:** [src/main.cpp:59-87](), [src/Dispatchers/ActionDispatcher.cpp:32-42]()

---

### System Component Map

The following diagram bridges the conceptual layers to the specific classes and files that implement them.

**Diagram: Entity Relationship & Data Flow**
```mermaid
graph TD
    subgraph "Input Layer"
        Input["IInput Interface"]
        SI["SerialTerminalInput"]
        WI["WebTerminalInput"]
        KI["CardputerInput"]
    end

    subgraph "Core Engine"
        AD["ActionDispatcher"]
        DP["DependencyProvider"]
        GS["GlobalState (Singleton)"]
    end

    subgraph "Logic Layer"
        UC["UtilityController"]
        PC["Protocol Controllers (I2C, SPI, etc.)"]
        SH["Shells (SpiFlashShell, etc.)"]
    end

    subgraph "Hardware Layer"
        SVC["Services (PinService, UartService)"]
        HAL["ESP-IDF / Arduino HAL"]
    end

    subgraph "View Layer"
        TV["ITerminalView (CLI Output)"]
        DV["IDeviceView (TFT/LCD)"]
    end

    SI & WI & KI --> Input
    Input -- "getUserAction()" --> AD
    AD -- "getService/Controller" --> DP
    AD -- "handleCommand()" --> UC & PC
    PC --> SH
    UC & PC & SH -- "Hardware Access" --> SVC
    SVC --> HAL
    GS -- "Config/Pins" --> SVC & PC
    UC & PC -- "print/display" --> TV & DV
```
**Sources:** [src/main.cpp:32-57](), [src/Providers/DependencyProvider.h:106-180](), [src/Dispatchers/ActionDispatcher.h:14-71]()

---

### 2.1 Startup & Initialization Pipeline
The firmware begins in `main.cpp`, where it detects the hardware target via compile-time macros (e.g., `DEVICE_CARDPUTER`). It runs a series of configurators to determine how the user will interact with the device.

*   **BootModeConfigurator**: Checks if the device should enter a specialized USB adapter mode (e.g., `flashrom`).
*   **TerminalTypeConfigurator**: Prompts the user to select between Serial, Wi-Fi AP, Wi-Fi Client, or Standalone modes.
*   **WifiTypeConfigurator**: Handles SSID/Password entry and connection if a wireless terminal is selected.

For details, see [Startup & Initialization Pipeline](#2.1).

**Sources:** [src/main.cpp:89-165](), [src/Config/TerminalTypeConfigurator.cpp:6-36](), [src/Config/WifiTypeConfigurator.cpp:4-55]()

---

### 2.2 DependencyProvider & Dependency Injection
The `DependencyProvider` is the central registry for the application. It instantiates all services, controllers, and shells, wiring them together by passing references through constructors. This ensures that every component has access to the `ITerminalView` for output and `GlobalState` for configuration without relying on global variables.

For details, see [DependencyProvider & Dependency Injection](#2.2).

**Sources:** [src/Providers/DependencyProvider.h:106-111](), [src/Providers/DependencyProvider.cpp:3-113]()

---

### 2.3 ActionDispatcher & Command Execution Pipeline
The `ActionDispatcher` contains the main `run()` loop. It is responsible for:
1.  **Input Normalization**: Handling ANSI escape sequences and backspaces.
2.  **Alias Expansion**: Replacing user-defined shortcuts with full commands via `AliasManager`.
3.  **Execution Routing**:
    *   **ByteCode**: Commands wrapped in `[]` or `{}` are sent to the `InstructionTransformer`.
    *   **Pipelines**: Commands separated by `||` are split and executed sequentially.
    *   **Global Commands**: Handled by `UtilityController` (e.g., `help`, `mode`, `logic`).
    *   **Mode Commands**: Dispatched to the currently active protocol controller.

For details, see [ActionDispatcher & Command Execution Pipeline](#2.3).

**Sources:** [src/Dispatchers/ActionDispatcher.cpp:32-81](), [src/Dispatchers/ActionDispatcher.cpp:107-182]()

---

### 2.4 GlobalState & Configuration Management
`GlobalState` is a singleton that holds the runtime configuration of the device, including:
*   **Pin Assignments**: Current GPIOs for MOSI, MISO, SCL, SDA, etc.
*   **Protocol Settings**: Baud rates, frequencies, and data polarities.
*   **Security**: `protectedPins` list to prevent interfering with internal flash or display pins.
*   **Persistence**: Integration with `NvsService` to save settings across reboots.

For details, see [GlobalState & Configuration Management](#2.4).

**Sources:** [src/States/GlobalState.h:11-181]()

---

### 2.5 Terminal & Device View Abstractions
The system supports multiple concurrent UI targets through polymorphic interfaces:
*   **ITerminalView**: Abstract interface for the CLI. Implementations include `SerialTerminalView` and `WebTerminalView`.
*   **IDeviceView**: Abstract interface for the physical screen. Handles drawing the "Live Pinout", "Logic Trace", and "Waterfall" displays.
*   **IInput**: Abstract interface for receiving characters.

For details, see [Terminal & Device View Abstractions](#2.5).

**Sources:** [src/main.cpp:37-52](), [src/Providers/DependencyProvider.h:9-11]()

---

