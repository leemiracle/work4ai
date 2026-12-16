<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · page 4 Android Environment · fetched 2026-11-16 -->

# Android Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AndroidEnvironment/CANCommanderApp_BLE_Edition/.gitignore](AndroidEnvironment/CANCommanderApp_BLE_Edition/.gitignore)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json](AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json)
- [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json](AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json)

</details>



## Purpose and Scope

This page documents the Android Environment component of the CAN Commander repository. The Android Environment provides a mobile interface for interacting with CAN bus systems through a Bluetooth Low Energy (BLE) connection to the Arduino-based CAN Commander. This enables remote monitoring and control of CAN bus communications using an Android smartphone. For information about the Arduino components that this application interfaces with, see [Arduino Environment](#2).

## Overview

The Android Environment consists of a React Native mobile application that connects to the Arduino CAN Commander via Bluetooth Low Energy. This allows users to perform CAN bus operations remotely from their Android device without needing direct access to the serial interface of the Arduino.

```mermaid
graph TD
    subgraph "Android Environment"
        AndroidApp["CANCommanderApp_BLE_Edition"]
        BLEManager["BLE Manager"]
        UI["User Interface"]
    end
    
    subgraph "Arduino Environment"
        Arduino["Arduino CAN Commander"]
        CANControl["CAN Bus Controller"]
    end
    
    Vehicle["Vehicle CAN Bus"]
    
    AndroidApp --- UI
    AndroidApp --- BLEManager
    BLEManager --- |"Bluetooth Connection"| Arduino
    Arduino --- CANControl
    CANControl --- Vehicle
```

*Diagram: Android Environment System Architecture*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js]()

## Application Architecture

The Android application is built using React Native and Expo, making it cross-platform compatible with potential to extend to iOS. The application uses the react-native-ble-manager library to handle Bluetooth communication with the Arduino device.

```mermaid
classDiagram
    class App {
        -useState(): isScanning
        -useState(): isConnected
        -useState(): arduinoDevice
        +startScan()
        +connectToArduino()
        +toggleLED()
        +handleDiscoverPeripheral()
        +handleStopScan()
    }
    
    class BLEManager {
        +start()
        +scan()
        +connect()
        +write()
        +read()
    }
    
    class NativeEventEmitter {
        +addListener()
    }
    
    App --> BLEManager: uses
    App --> NativeEventEmitter: subscribes to
```

*Diagram: Android Application Component Structure*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js](), [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json]()

## Key Components

### BLE Communication Module

The Bluetooth Low Energy (BLE) communication is the core functionality of the Android application. It handles device discovery, connection establishment, and data transfer between the Android device and the Arduino CAN Commander.

The application specifically looks for a device named "HC-05" (a common Bluetooth module used with Arduino) as seen in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:42-46]().

```mermaid
sequenceDiagram
    participant User
    participant AndroidApp
    participant BLEManager
    participant Arduino
    participant CANBus
    
    User->>AndroidApp: Press "Scan for Arduino"
    AndroidApp->>BLEManager: startScan()
    BLEManager-->>AndroidApp: BLE devices discovered
    AndroidApp->>AndroidApp: Filter for "HC-05" device
    AndroidApp->>BLEManager: connectToArduino(peripheral)
    BLEManager->>Arduino: Establish BLE connection
    Arduino-->>BLEManager: Connection confirmation
    BLEManager-->>AndroidApp: Update isConnected state
    
    User->>AndroidApp: Press "Toggle LED"
    AndroidApp->>BLEManager: write(command)
    BLEManager->>Arduino: Send command
    Arduino->>CANBus: Execute CAN operation
    CANBus-->>Arduino: Response data
    Arduino-->>BLEManager: Send response
    BLEManager-->>AndroidApp: Update UI with response
```

*Diagram: BLE Communication Flow*

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:41-96]()

### User Interface

The application provides a minimal user interface with key functionality:

1. Scan for Arduino devices
2. Display connection status
3. Control interface for CAN operations (currently a simplified LED toggle)

The interface is designed to be straightforward and focused on functionality rather than aesthetics, as evident from the simple container styling in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:107-113]().

## Technical Implementation

### Dependencies

The application relies on several key dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| expo | ~49.0.15 | React Native development framework |
| react | 18.2.0 | UI library |
| react-native | 0.72.6 | Mobile application framework |
| react-native-ble-manager | ^10.1.5 | Bluetooth Low Energy management |

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json:11-16]()

### Bluetooth Permissions

The application handles Android's permission requirements for Bluetooth scanning, which requires location permissions on Android 6.0 (API level 23) and above. This is implemented in [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:16-30]().

### Event Handling

The application uses React's `useEffect` hook to set up BLE event listeners and properly clean them up when the component unmounts:

1. `BleManagerDiscoverPeripheral` - Fired when a BLE device is discovered
2. `BleManagerStopScan` - Fired when the BLE scan completes

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/App.js:13-39]()

## Current Limitations and Future Development

The current implementation is in a prototype stage with several limitations:

1. The service and characteristic UUIDs for BLE communication are marked as "tbd" (to be determined) in the code
2. Only basic functionality is implemented (scanning and a placeholder LED toggle)
3. The UI is minimal and lacks comprehensive CAN bus control features

Future development should focus on:

1. Implementing full CAN bus reading and writing capabilities
2. Creating a more comprehensive UI for displaying CAN data
3. Adding configuration options for different CAN protocols
4. Implementing secure BLE pairing and data transfer

## Development and Testing

### Development Environment Setup

To set up the development environment for the Android application:

1. Install Node.js and npm
2. Install Expo CLI: `npm install -g expo-cli`
3. Install dependencies: `npm install`
4. Run the application: `npm start` or `expo start`

Sources: [AndroidEnvironment/CANCommanderApp_BLE_Edition/package.json:5-9]()

### Building for Android

The application can be built for Android using Expo's build system, with configuration specified in [AndroidEnvironment/CANCommanderApp_BLE_Edition/app.json:20-25]().

## Integration with CAN Commander

The Android application is designed to interface with the Arduino CAN Commander, extending its functionality to a mobile platform. The primary integration point is through Bluetooth Low Energy, which allows the Android device to send commands to and receive data from the Arduino device.

This integration enables users to perform CAN bus operations remotely, which is particularly useful for automotive diagnostics, testing, and development where direct physical access to the Arduino device may be limited or inconvenient.

---

