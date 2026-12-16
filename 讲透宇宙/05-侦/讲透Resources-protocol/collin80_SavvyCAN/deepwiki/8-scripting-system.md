<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 8 Scripting System · fetched 2026-11-16 -->

# Scripting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scriptcontainer.cpp](scriptcontainer.cpp)
- [scriptcontainer.h](scriptcontainer.h)
- [scriptingwindow.cpp](scriptingwindow.cpp)
- [scriptingwindow.h](scriptingwindow.h)
- [ui/scriptingwindow.ui](ui/scriptingwindow.ui)

</details>



## Purpose and Scope

The SavvyCAN Scripting System provides an embedded JavaScript environment for automating interactions with CAN bus data. It allows users to create custom scripts that can send and receive CAN frames, process ISO-TP and UDS messages, and perform automated testing, data analysis, or vehicle communication tasks. This document covers the architecture of the scripting system, the scripting window interface, and the JavaScript API available to script developers.

Sources: [scriptcontainer.h:1-118](), [scriptingwindow.h:1-67]()

## Architecture Overview

The Scripting System consists of a JavaScript engine (QJSEngine) and various helper classes that expose CAN, ISO-TP, and UDS functionality to scripts. 

```mermaid
classDiagram
    ScriptingWindow --> ScriptContainer : creates/manages
    ScriptContainer --> QJSEngine : contains
    ScriptContainer --> CANScriptHelper : creates
    ScriptContainer --> ISOTPScriptHelper : creates
    ScriptContainer --> UDSScriptHelper : creates
    CANScriptHelper --> CANConManager : sends/receives frames
    ISOTPScriptHelper --> ISOTP_HANDLER : processes messages
    UDSScriptHelper --> UDS_HANDLER : processes messages
    
    class ScriptingWindow {
      -scripts: List~ScriptContainer~
      -currentScript: ScriptContainer
      +loadNewScript()
      +createNewScript()
      +recompileScript()
    }
    
    class ScriptContainer {
      -scriptEngine: QJSEngine
      -compiledScript: QJSValue
      -canHelper: CANScriptHelper
      -isoHelper: ISOTPScriptHelper
      -udsHelper: UDSScriptHelper
      +compileScript()
      +setTickInterval()
    }
    
    class CANScriptHelper {
      -gotFrameFunction: QJSValue
      +setFilter()
      +sendFrame()
    }
    
    class ISOTPScriptHelper {
      -handler: ISOTP_HANDLER
      +setFilter()
      +sendISOTP()
    }
    
    class UDSScriptHelper {
      -handler: UDS_HANDLER
      +setFilter()
      +sendUDS()
    }
```

**Diagram: Scripting System Class Architecture**

Sources: [scriptcontainer.cpp:7-45](), [scriptcontainer.h:74-116](), [scriptingwindow.cpp:14-63]()

## Script Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant SW as "ScriptingWindow"
    participant SC as "ScriptContainer"
    participant Engine as "QJSEngine"
    participant Helper as "Helper Classes"
    participant CANBus as "CAN Bus"
    
    User->>SW: Edit script
    User->>SW: Click "Recompile"
    SW->>SC: compileScript()
    SC->>Engine: evaluate(scriptText)
    SC->>SC: Register callbacks
    
    Note over SC,Engine: Setup Phase
    SC->>Engine: Call setup() function
    
    Note over SC,Engine: Execution Phase
    loop Timer interval
        SC->>Engine: Call tick() function
        Engine->>Helper: Maybe call sendFrame/sendISOTP/sendUDS
        Helper->>CANBus: Send data
    end
    
    CANBus->>Helper: Receive data
    Helper->>Engine: Call callback (gotCANFrame/etc)
```

**Diagram: Script Execution Flow**

Sources: [scriptcontainer.cpp:47-101](), [scriptcontainer.cpp:127-139]()

## Scripting Window Interface

The Scripting Window provides a graphical interface for creating, loading, editing, and managing scripts.

The interface consists of several key areas:
- Script List: Shows currently loaded scripts
- Script Editor: Allows viewing and editing script code
- Public Variables: Shows script variables that can be monitored or modified
- Log Window: Displays output from scripts

```mermaid
graph TD
    subgraph "Scripting Window UI"
        ScriptList["Script List"]
        ScriptManagement["Script Management Buttons<br>(New/Load/Delete)"]
        ScriptEditor["Script Editor"]
        EditorActions["Editor Actions<br>(Save/Revert/Recompile)"]
        VariablesTable["Public Variables Table"]
        LogWindow["Log Window"]
        LogActions["Log Actions<br>(Clear/Save)"]
    end
    
    ScriptList --> ScriptManagement
    ScriptEditor --> EditorActions
    LogWindow --> LogActions
```

**Diagram: Scripting Window Layout**

Sources: [ui/scriptingwindow.ui:1-212](), [scriptingwindow.cpp:14-43]()

## Script Container

The `ScriptContainer` class encapsulates a single JavaScript script, handling its compilation, execution, and providing access to CAN bus functionality.

Key responsibilities:
- Compiles and executes JavaScript code
- Provides helper objects to scripts (`host`, `can`, `isotp`, `uds`)
- Manages script callbacks and periodic execution
- Facilitates communication between the script and SavvyCAN

```mermaid
stateDiagram-v2
    [*] --> Created: New script created
    Created --> Compiled: compileScript()
    Compiled --> Running: setup() called
    Running --> Running: tick() called periodically
    Running --> Idle: timer stopped
    Idle --> Running: timer started
    Running --> [*]: script deleted
    Idle --> [*]: script deleted
    Compiled --> [*]: script deleted
```

**Diagram: Script Container Lifecycle**

Sources: [scriptcontainer.cpp:7-45](), [scriptcontainer.cpp:47-101](), [scriptcontainer.cpp:127-139]()

## JavaScript API

Scripts have access to several objects that provide functionality for interacting with CAN bus data:

| Object | Purpose | Key Methods |
|--------|---------|-------------|
| `host` | Interface to the script container | `log()`, `setTickInterval()`, `addParameter()` |
| `can` | Sending/receiving raw CAN frames | `setFilter()`, `sendFrame()` |
| `isotp` | ISO-TP protocol support | `setFilter()`, `sendISOTP()` |
| `uds` | UDS protocol support | `setFilter()`, `sendUDS()` |

Sources: [scriptcontainer.cpp:70-80](), [scriptcontainer.h:17-72]()

### Host Interface

The `host` object provides methods for interacting with the script container:

| Method | Parameters | Description |
|--------|------------|-------------|
| `log` | `message` | Logs a message to the script log window |
| `setTickInterval` | `interval` | Sets the interval in milliseconds for the `tick()` function |
| `addParameter` | `name` | Registers a variable to be shown in the Variables table |

Sources: [scriptcontainer.cpp:109-144]()

### CAN Interface

The `can` object provides methods for working with raw CAN frames:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving CAN frames |
| `clearFilters` | None | Clears all CAN filters |
| `sendFrame` | `bus, id, length, data` | Sends a CAN frame |

CAN callback function prototype:
```javascript
function gotCANFrame(bus, id, length, data) {
    // bus: bus number the frame came from
    // id: CAN ID of the frame
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:195-275]()

### ISO-TP Interface

The `isotp` object provides methods for working with ISO-TP protocol messages:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving ISO-TP messages |
| `clearFilters` | None | Clears all ISO-TP filters |
| `sendISOTP` | `bus, id, length, data` | Sends an ISO-TP message |

ISO-TP callback function prototype:
```javascript
function gotISOTPMessage(bus, id, length, data) {
    // bus: bus number the message came from
    // id: CAN ID of the message
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:281-350]()

### UDS Interface

The `uds` object provides methods for working with UDS protocol messages:

| Method | Parameters | Description |
|--------|------------|-------------|
| `setFilter` | `id, mask, bus` | Sets a filter for receiving UDS messages |
| `clearFilters` | None | Clears all UDS filters |
| `sendUDS` | `bus, id, service, sublen, subFunc, length, data` | Sends a UDS message |

UDS callback function prototype:
```javascript
function gotUDSMessage(bus, id, service, subFunc, length, data) {
    // bus: bus number the message came from
    // id: CAN ID of the message
    // service: UDS service ID
    // subFunc: UDS sub-function
    // length: number of data bytes
    // data: array of data bytes
}
```

Sources: [scriptcontainer.cpp:355-429]()

## Script Lifecycle Functions

Scripts can implement the following functions that will be called at specific times:

| Function | Description |
|----------|-------------|
| `setup()` | Called once when the script is compiled |
| `tick()` | Called periodically based on the interval set by `host.setTickInterval()` |
| `gotCANFrame()` | Called when a CAN frame matching a filter is received |
| `gotISOTPMessage()` | Called when an ISO-TP message matching a filter is received |
| `gotUDSMessage()` | Called when a UDS message matching a filter is received |

Sources: [scriptcontainer.cpp:82-98](), [scriptcontainer.cpp:127-139]()

## Script Variables and Parameters

Scripts can expose variables to the SavvyCAN UI by using `host.addParameter()`. These variables will be displayed in the Variables table and can be monitored and modified from the UI.

```javascript
// Example of exposing variables
var counter = 0;
host.addParameter("counter");  // This will show up in the Variables table
```

When a variable is modified in the UI, its value in the script is updated automatically.

Sources: [scriptcontainer.cpp:141-188](), [scriptingwindow.cpp:87-102]()

## Script Management

The Scripting Window provides several functions for managing scripts:

| Function | Description |
|----------|-------------|
| New | Creates a new empty script |
| Load | Loads a script from a file |
| Delete | Removes the selected script |
| Save | Saves the current script |
| Save As | Saves the current script to a new file |
| Revert | Reverts changes to the last compiled version |
| Reload | Reloads the script from disk |
| Recompile | Compiles the current script |

Sources: [scriptingwindow.cpp:190-418]()

## Example Script

Here's a simple example script that demonstrates basic functionality:

```javascript
// This function is called once when the script is loaded
function setup() {
    host.log("Script started");
    
    // Set a filter to receive frames with ID 0x100 on bus 0
    can.setFilter(0x100, 0xFFF, 0);
    
    // Set tick interval to 1000ms (1 second)
    host.setTickInterval(1000);
    
    // Expose counter variable to UI
    counter = 0;
    host.addParameter("counter");
}

// This function is called periodically based on the tick interval
function tick() {
    // Increment counter
    counter++;
    
    // Send a CAN frame with ID 0x200 on bus 0
    var data = [0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08];
    can.sendFrame(0, 0x200, 8, data);
    
    host.log("Tick: " + counter);
}

// This function is called when a frame matching our filter is received
function gotCANFrame(bus, id, length, data) {
    host.log("Received frame - ID: 0x" + id.toString(16) + 
             ", Length: " + length + 
             ", Data: " + dataToHexString(data));
}

// Helper function to convert data array to hex string
function dataToHexString(data) {
    var str = "";
    for (var i = 0; i < data.length; i++) {
        str += data[i].toString(16).padStart(2, '0') + " ";
    }
    return str;
}
```

---

