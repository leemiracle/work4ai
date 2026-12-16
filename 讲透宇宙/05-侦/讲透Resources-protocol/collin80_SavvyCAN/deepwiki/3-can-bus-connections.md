<!-- source: DeepWiki mcp.deepwiki.com · repo collin80/SavvyCAN · page 3 CAN Bus Connections · fetched 2026-11-16 -->

# CAN Bus Connections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [connections/canbus.cpp](connections/canbus.cpp)
- [connections/canbus.h](connections/canbus.h)
- [connections/canconmanager.cpp](connections/canconmanager.cpp)
- [connections/canconmanager.h](connections/canconmanager.h)
- [connections/canconnection.cpp](connections/canconnection.cpp)
- [connections/canconnection.h](connections/canconnection.h)
- [connections/canconnectionmodel.h](connections/canconnectionmodel.h)
- [connections/canserver.cpp](connections/canserver.cpp)
- [connections/connectionwindow.cpp](connections/connectionwindow.cpp)
- [connections/connectionwindow.h](connections/connectionwindow.h)
- [connections/gvretserial.cpp](connections/gvretserial.cpp)
- [connections/gvretserial.h](connections/gvretserial.h)
- [connections/lawicel_serial.cpp](connections/lawicel_serial.cpp)
- [connections/lawicel_serial.h](connections/lawicel_serial.h)
- [connections/mqtt_bus.cpp](connections/mqtt_bus.cpp)
- [connections/serialbusconnection.cpp](connections/serialbusconnection.cpp)
- [connections/serialbusconnection.h](connections/serialbusconnection.h)
- [ui/connectionwindow.ui](ui/connectionwindow.ui)

</details>



This document explains how SavvyCAN establishes and manages connections to CAN hardware devices. It covers the architecture of the connection system, available connection types, and how CAN frames flow through the system. For information on how to use the Connection Window interface, see [Connection Window](#3.3).

## Connection Architecture

SavvyCAN uses a layered architecture to handle CAN bus connections, allowing it to support multiple hardware types through a common interface.

### Diagram: Connection System Architecture

```mermaid
classDiagram
    class CANConManager {
        -instance: CANConManager*
        -connections: List~CANConnection~
        +getInstance()
        +add(CANConnection*)
        +remove(CANConnection*)
        +sendFrame(CANFrame)
        +getNumBuses()
    }
    
    class CANConnection {
        <<abstract>>
        #port: QString
        #driver: QString
        #mBusData: QVector~BusData~
        +start()
        +stop()
        +sendFrame(CANFrame)
        #piSendFrame(CANFrame)*
    }
    
    class SerialBusConnection {
        -mDev_p: QCanBusDevice*
        +SerialBusConnection(portName, driverName)
        #piSendFrame(CANFrame)
    }
    
    class GVRetSerial {
        -serial: QSerialPort*
        -tcpClient: QTcpSocket*
        +GVRetSerial(portName, useTcp)
        #piSendFrame(CANFrame)
    }
    
    class LAWICELSerial {
        -serial: QSerialPort*
        +LAWICELSerial(portName, serialSpeed)
        #piSendFrame(CANFrame)
    }
    
    class MQTT_BUS {
        -mqttClient: QMQTT::Client*
        +MQTT_BUS(topicName)
        #piSendFrame(CANFrame)
    }
    
    class CANserver {
        -_udpClient: QUdpSocket*
        +CANserver(serverAddressString)
        #piSendFrame(CANFrame)
    }
    
    CANConManager "1" --> "*" CANConnection : manages
    CANConnection <|-- SerialBusConnection
    CANConnection <|-- GVRetSerial
    CANConnection <|-- LAWICELSerial
    CANConnection <|-- MQTT_BUS
    CANConnection <|-- CANserver
```

Sources: [connections/canconmanager.h](), [connections/canconnection.h](), [connections/serialbusconnection.h](), [connections/gvretserial.h](), [connections/lawicel_serial.h](), [connections/mqtt_bus.cpp](), [connections/canserver.cpp]()

The connection system has a central manager (`CANConManager`) that maintains all connections. The `CANConnection` abstract class defines the interface that all connection types must implement. Each connection type handles the specifics of communicating with a particular kind of CAN hardware.

### Key Components

1. **CANConManager**: Singleton class that maintains the list of all active connections and coordinates frame distribution.

2. **CANConnection**: Abstract base class implementing common functionality and defining the interface for specific connection types.

3. **Connection Types**: Concrete implementations for different hardware.

## Connection Types

SavvyCAN supports multiple connection methods to interface with different CAN hardware:

| Connection Type | Description | Transport | Protocol |
|-----------------|-------------|-----------|----------|
| Serial Bus      | Uses Qt's QCanBus API for direct connection to supported devices | USB/Serial | Native QCanBus |
| GVRET Serial    | Generic Vehicle Reverse Engineering Tool protocol | Serial/TCP/UDP | GVRET Binary |
| LAWICEL         | Standard LAWICEL (SLCAN) protocol | Serial | ASCII-based LAWICEL |
| MQTT            | Message Queue Telemetry Transport | Network | MQTT |
| CAN Server      | Network-based CAN server protocol | UDP | CANserver |

### Serial Bus Connection

The SerialBusConnection leverages Qt's QCanBus API to connect directly to supported hardware. This provides native support for many CAN adapters like Vector, PEAK, etc.

```mermaid
flowchart TD
    subgraph "SerialBusConnection"
        A["SerialBusConnection"] --> B["QCanBusDevice"]
        B --> C["Hardware Driver"]
        C --> D["CAN Hardware"]
    end
```

Sources: [connections/serialbusconnection.cpp]()

Key features:
- Leverages Qt's built-in drivers for CAN hardware
- Supports various hardware through a common Qt interface
- CAN-FD capable (depending on hardware)

### GVRET Serial Connection

The GVRET protocol is used by several hardware devices including the EVTV Due and ESP32RET. It supports connecting via serial port, TCP, or UDP.

```mermaid
flowchart TD
    subgraph "GVRetSerial Connection"
        A["GVRetSerial"] --> B{"Connection Type"}
        B -->|Serial| C["QSerialPort"]
        B -->|TCP| D["QTcpSocket"]
        B -->|UDP| E["QUdpSocket"]
        C --> F["GVRET Hardware"]
        D --> F
        E --> F
    end
```

Sources: [connections/gvretserial.cpp:35-330]()

Key features:
- Binary protocol with device capability detection
- Multi-bus support (typically 2-3 CAN buses per device)
- Support for device-specific features (single wire mode, etc.)
- Time synchronization between device and SavvyCAN

### LAWICEL Serial Connection

The LAWICEL protocol (also known as SLCAN) is a widely used ASCII-based protocol supported by many CAN adapters.

```mermaid
flowchart TD
    subgraph "LAWICELSerial Connection"
        A["LAWICELSerial"] --> B["QSerialPort"]
        B --> C["LAWICEL/SLCAN Device"]
    end
```

Sources: [connections/lawicel_serial.cpp:212-251]()

Key features:
- ASCII-based protocol (human-readable commands)
- Widely supported by many adapters 
- Support for standard speed settings
- CAN-FD support in extended implementations

### MQTT Connection

The MQTT connection allows SavvyCAN to connect to a CAN bus via an MQTT broker.

```mermaid
flowchart TD
    subgraph "MQTT Connection"
        A["MQTT_BUS"] --> B["QMQTT::Client"]
        B <-->|Network| C["MQTT Broker"]
        C <--> D["CAN Publisher/Subscriber"]
        D <--> E["CAN Hardware"]
    end
```

Sources: [connections/mqtt_bus.cpp:43-74]()

Key features:
- Network-based connection over standard MQTT protocol
- Secure connection support (SSL/TLS)
- Topic-based frame routing
- Suitable for remote or distributed CAN monitoring

### CAN Server Connection

The CANserver connection uses UDP to connect to CANserver hardware.

```mermaid
flowchart TD
    subgraph "CANserver Connection"
        A["CANserver"] --> B["QUdpSocket"]
        B <-->|UDP| C["CANserver Hardware"]
        C <--> D["CAN Bus"]
    end
```

Sources: [connections/canserver.cpp:97-146]()

Key features:
- Network-based connection over UDP
- Heartbeat mechanism to maintain connection
- Fixed 3-bus configuration
- Primarily a receive-only implementation

## Frame Transmission Flow

Understanding how CAN frames flow through the system is essential for working with SavvyCAN.

### Diagram: Frame Transmission Flow

```mermaid
sequenceDiagram
    participant U as User Interface
    participant M as CANConManager
    participant C as CANConnection (specific type)
    participant H as Hardware Device
    
    U->>M: sendFrame(frame)
    Note over M: Determine which connection handles this bus
    M->>C: sendFrame(frame with adjusted bus)
    Note over C: Process in thread context if needed
    C->>C: piSendFrame(frame)
    Note over C: Convert to device-specific format
    C->>H: Send formatted data
```

Sources: [connections/canconmanager.cpp:205-238](), [connections/canconnection.cpp:172-194]()

When sending a frame:

1. The UI or other components call `CANConManager::sendFrame()`
2. The manager determines which connection handles the target bus
3. It adjusts the bus ID to be local to that connection
4. The appropriate connection's `sendFrame()` method is called
5. This processes the frame and calls the implementation-specific `piSendFrame()`
6. The connection converts the frame to the format needed by the device
7. The formatted data is sent to the hardware

### Diagram: Frame Reception Flow

```mermaid
sequenceDiagram
    participant H as Hardware Device
    participant C as CANConnection (specific type)
    participant Q as Connection's Frame Queue
    participant M as CANConManager
    participant UI as User Interface
    
    H->>C: Data received (device-specific format)
    Note over C: Parse data into CANFrame
    C->>Q: queue frame
    Note over M: Timer triggers (50Hz)
    M->>C: refreshConnection()
    C->>Q: peek/dequeue frames
    Note over M: Adjust bus numbers to be globally unique
    M->>UI: framesReceived signal
```

Sources: [connections/canconmanager.cpp:99-192](), [connections/serialbusconnection.cpp:168-227]()

When receiving frames:

1. The connection receives data from the hardware
2. It parses the data into one or more `CANFrame` objects
3. Frames are placed in a lock-free queue
4. The `CANConManager` timer (50Hz) triggers a refresh
5. The manager calls `refreshConnection()` on each connection
6. Each connection dequeues frames and sends them to the manager
7. The manager adjusts bus numbers to be globally unique
8. The frames are emitted via the `framesReceived` signal

## Bus Configuration

Each connection maintains configuration for one or more CAN buses. These configurations are managed through the `CANBus` class.

### Diagram: Bus Configuration

```mermaid
classDiagram
    class CANBus {
        -speed: int
        -listenOnly: bool
        -singleWire: bool
        -active: bool
        -canFD: bool
        -dataRate: int
        +setSpeed(int)
        +isListenOnly()
        +isActive()
        +isCanFD()
    }
    
    class BusData {
        +mBus: CANBus
        +mConfigured: bool
        +mTargettedFrames: QVector~CANFltObserver~
    }
    
    class CANConnection {
        #mBusData: QVector~BusData~
        +getBusSettings(int, CANBus&)
        +setBusSettings(int, CANBus)
    }
    
    CANConnection *-- BusData
    BusData *-- CANBus
```

Sources: [connections/canbus.h](), [connections/canconnection.h:140-156](), [connections/serialbusconnection.cpp:79-120]()

Key bus configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| Speed | CAN bus speed in bits per second (e.g., 500000 for 500kbps) |
| Listen Only | When true, the interface only receives frames and doesn't transmit ACKs |
| Single Wire | For CAN buses using single-wire mode (only supported by some hardware) |
| Active | Whether this bus is enabled |
| CAN-FD | Whether to enable CAN-FD mode (higher data rates) |
| Data Rate | The data phase bit rate for CAN-FD |

## Bus Numbering

SavvyCAN assigns global bus numbers to all buses across all connections to ensure each bus has a unique identifier.

```mermaid
flowchart TD
    subgraph "Bus Numbering"
        A["CANConManager"] --> B["Connection 1 (2 buses)"]
        A --> C["Connection 2 (3 buses)"]
        B --> D["Local Bus 0"] --> G["Global Bus 0"]
        B --> E["Local Bus 1"] --> H["Global Bus 1"]
        C --> F["Local Bus 0"] --> I["Global Bus 2"]
        C --> J["Local Bus 1"] --> K["Global Bus 3"]
        C --> L["Local Bus 2"] --> M["Global Bus 4"]
    end
```

Sources: [connections/canconmanager.cpp:78-97](), [connections/canconmanager.cpp:152-192]()

Key points about bus numbering:

1. Each connection has locally numbered buses starting from 0
2. The `CANConManager` assigns global bus numbers based on the order connections were added
3. When sending frames, the global bus number is converted to a local bus number
4. When receiving frames, the local bus number is converted to a global bus number
5. The global numbering is used throughout the UI

## Connection Management UI

The ConnectionWindow provides the interface for managing connections in SavvyCAN.

```mermaid
flowchart TD
    subgraph "Connection Window Interface"
        A["Connection Window"] --> B["Add New Device"]
        A --> C["Configure Bus Settings"]
        A --> D["Monitor Status"]
        A --> E["Debug Console"]
        B --> F["New Connection Dialog"]
        F --> G["Connection Creation"]
        C --> H["Update Bus Settings"]
        H --> I["Send to Device"]
    end
```

Sources: [connections/connectionwindow.cpp:15-89](), [connections/connectionwindow.cpp:248-276]()

The Connection Window provides:

1. A list of currently connected devices
2. Controls to add, remove, or reset connections
3. Bus configuration settings for each connection
4. A debug console for monitoring and interacting with devices
5. Status monitoring for all connected devices

## Conclusion

The CAN Bus Connection system in SavvyCAN provides a flexible, extensible architecture for communicating with various CAN hardware devices. The abstraction layers allow for consistent handling of CAN frames while accommodating the specific requirements of different hardware protocols. 

By providing various connection types and a unified interface, SavvyCAN can work with a wide range of CAN hardware while presenting a consistent experience to users.

---

