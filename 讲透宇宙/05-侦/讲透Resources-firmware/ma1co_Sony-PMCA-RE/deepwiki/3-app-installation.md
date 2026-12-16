<!-- source: DeepWiki mcp.deepwiki.com · repo ma1co/Sony-PMCA-RE · page 3 App Installation · fetched 2026-11-16 -->

# App Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pmca/commands/usb.py](pmca/commands/usb.py)
- [pmca/installer/__init__.py](pmca/installer/__init__.py)
- [pmca/marketserver/server.py](pmca/marketserver/server.py)
- [pmca/util/http.py](pmca/util/http.py)

</details>



This page documents the app installation system in the Sony PMCA-RE project, explaining how custom applications are installed on compatible Sony cameras. The system enables users to install both pre-built apps from a repository and custom-developed APK files. For information about the app packaging formats and how to create custom apps, see [App Packaging](#3.2).

## Overview of App Installation

The app installation system in Sony PMCA-RE provides a bridge between the camera and application sources. It handles switching the camera to installation mode, serving the application package, and monitoring the installation process. The system mimics Sony's official app store infrastructure but allows users to install custom applications.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["pmca-console.py install command"]
        GUI["pmca-gui.py install interface"]
    end
    
    subgraph "App Sources"
        LOCAL["Local APK file"]
        REMOTE["GitHub App Repository"]
    end
    
    subgraph "Installation System"
        SERVER["LocalMarketServer"]
        PROTO["Installation Protocol Handler"]
        COMM["Camera Communication"]
    end
    
    subgraph "Camera"
        MODE["App Install Mode"]
        INSTALLER["On-camera App Installer"]
    end
    
    CLI --> COMM
    GUI --> COMM
    LOCAL --> SERVER
    REMOTE --> SERVER
    COMM --> MODE
    SERVER --> INSTALLER
    PROTO --> SERVER
    PROTO --> COMM
```

Sources: [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-304](), [pmca/marketserver/server.py:40-95]()

## Installation Process

The app installation process involves several steps to prepare the camera, serve the application, and monitor the installation:

```mermaid
sequenceDiagram
    participant User
    participant PC as "PMCA-RE Tool"
    participant Server as "Local HTTPS Server"
    participant Camera
    
    User->>PC: Select app to install
    PC->>Camera: Check camera mode
    alt Camera not in app install mode
        PC->>Camera: Switch to app install mode
        Camera->>Camera: Restart in app install mode
        Camera->>PC: Reconnect in new mode
    end
    PC->>Server: Start local HTTPS server
    PC->>Server: Provide APK to serve
    PC->>Camera: Send XPD file
    Camera->>Server: Request app package (SPK)
    Server->>Camera: Send SPK file
    Camera->>Camera: Install application
    Camera->>PC: Send progress updates
    Camera->>PC: Send completion status
    PC->>Server: Shutdown server
    PC->>User: Display result
```

Sources: [pmca/commands/usb.py:275-304](), [pmca/installer/__init__.py:46-108]()

### Detailed Process Steps

1. **Initialization**:
   - The system identifies the connected camera and verifies it's in the correct mode
   - If needed, the camera is switched to app installation mode

2. **Server Setup**:
   - A local HTTPS server (`LocalMarketServer`) is started to communicate with the camera
   - The APK is prepared to be served to the camera as an SPK package

3. **Installation**:
   - An XPD file is sent to the camera with installation parameters
   - The camera connects to the local server and downloads the app
   - The installation progress is reported back to the PC
   - After completion, the camera sends a result status

4. **Completion**:
   - The server is shut down
   - The installation result is displayed to the user

Sources: [pmca/commands/usb.py:47-85](), [pmca/marketserver/server.py:81-95](), [pmca/installer/__init__.py:46-108]()

## Key Components

### App Repository Interface

The app repository system provides access to pre-built applications hosted on GitHub.

| Component | Description |
|-----------|-------------|
| `GithubApi` | Interfaces with GitHub to retrieve app metadata |
| `AppStore` | Provides a catalog of available applications |
| `listApps()` | Retrieves the list of apps from the repository |
| `appSelectionCommand()` | Interactive UI for app selection |

Sources: [pmca/commands/usb.py:35-44](), [pmca/commands/usb.py:307-316]()

### Local Market Server

The `LocalMarketServer` is a critical component that acts as an HTTPS server to provide the application package to the camera.

```mermaid
classDiagram
    class LocalMarketServer {
        +url: string
        +apk: bytes
        +result: dict
        +certChain: X509CertChain
        +privateKey: privateKey
        +setApk(apkData)
        +getXpd()
        +getResult()
        +handlePost(handler, body)
        +handleGet(handler)
        +startup()
    }
    
    class ServerContext {
        +__enter__()
        +__exit__(type, value, traceback)
    }
    
    ServerContext --> LocalMarketServer : manages
```

Key functionalities of the server:
- Secure communication using HTTPS with a self-signed certificate
- Serving the app package (SPK) to the camera
- Processing installation status reports from the camera
- Capturing the final installation result

Sources: [pmca/marketserver/server.py:40-108]()

### Installation Protocol

The installation protocol manages the communication between the PC and camera during the installation process.

```mermaid
classDiagram
    class install {
        +dev: SonyAppInstallCamera
        +host: string
        +port: int
        +xpdData: bytes
        +statusFunc: function
    }
    
    class Status {
        +code: int
        +message: string
        +percent: int
        +totalSize: int
    }
    
    class Result {
        +code: int
        +message: string
    }
    
    install --> Status : reports
    install --> Result : returns
```

The protocol handles:
- Establishing communication with the camera
- Managing socket connections for data transfer
- Processing status updates during installation
- Handling completion and error messages

Sources: [pmca/installer/__init__.py:11-15](), [pmca/installer/__init__.py:46-108]()

### Camera Communication

The system interacts with the camera through USB connections, supporting different camera modes:

| Camera Mode | Handler Class | Description |
|-------------|---------------|-------------|
| Normal Mode | `SonyExtCmdCamera` | Standard mode with extended commands |
| App Install Mode | `SonyAppInstallCamera` | Dedicated mode for app installation |
| MSC Mode | `SonyMscExtCmdDevice` | Mass Storage Class mode |
| MTP Mode | `SonyMtpAppInstallDevice` | Media Transfer Protocol mode |

The system can detect the camera's current mode and switch it to app installation mode when needed.

Sources: [pmca/commands/usb.py:175-217](), [pmca/commands/usb.py:275-304]()

## Using the App Installation Feature

### Command Line Interface

The app installation can be initiated through the command-line interface:

```
python pmca-console.py install [--driver DRIVER] [--apk APK_FILE] [--package APP_PACKAGE] [--output OUTPUT_FILE]
```

Parameters:
- `--driver`: USB driver to use (native, libusb, or qemu)
- `--apk`: Local APK file to install
- `--package`: App package name from repository
- `--output`: File to save installation result

If neither `--apk` nor `--package` is specified, an interactive app selection prompt is displayed.

Sources: [pmca/commands/usb.py:275-304](), [pmca/commands/usb.py:307-316]()

### Usage Examples

#### Installing an app from the repository:
```
python pmca-console.py install --package com.example.app
```

#### Installing a local APK file:
```
python pmca-console.py install --apk myapp.apk
```

#### Saving installation result to a file:
```
python pmca-console.py install --package com.example.app --output result.json
```

## App Installation Flow in Code

The app installation process is primarily implemented in the `installCommand()` and `installApp()` functions:

1. `installCommand()` [pmca/commands/usb.py:275-304]():
   - Initializes the USB driver
   - Gets the connected device
   - Switches camera to app install mode if necessary
   - Calls `installApp()` with the selected app

2. `installApp()` [pmca/commands/usb.py:47-85]():
   - Starts a local HTTPS server
   - Prepares the app data (downloads if needed)
   - Checks APK compatibility
   - Initiates the installation through the `install()` function
   - Returns installation result

3. `install()` [pmca/installer/__init__.py:46-108]():
   - Manages communication between PC and camera
   - Handles progress updates
   - Returns final installation status

Sources: [pmca/commands/usb.py:47-85](), [pmca/commands/usb.py:275-304](), [pmca/installer/__init__.py:46-108]()

## Troubleshooting

### Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Camera not detected | Camera in wrong mode | Switch camera to MTP or mass storage mode |
| Installation fails | Incompatible APK | Verify APK is built for Android API level 10 |
| Cannot switch to app install mode | Camera doesn't support apps | Check camera compatibility list |
| Installation timeout | Connection issues | Ensure camera is properly connected and try again |
| "Invalid package" error | Corrupted APK file | Verify the APK file is valid |

### Checking App Compatibility

The system checks the compatibility of APK files before installation:

- Verifies the minimum SDK version (should be ≤ 10)
- Checks the APK certificate
- Validates the package structure

If an APK file might be incompatible, a warning is displayed but installation can still proceed.

Sources: [pmca/commands/usb.py:88-110]()

---

