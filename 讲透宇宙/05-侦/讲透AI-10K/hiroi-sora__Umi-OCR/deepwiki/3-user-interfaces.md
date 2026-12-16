<!-- source: DeepWiki mcp.deepwiki.com · repo hiroi-sora/Umi-OCR · page 3 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [UmiOCR-data/py_src/mission/mission_qrcode.py](UmiOCR-data/py_src/mission/mission_qrcode.py)
- [UmiOCR-data/py_src/server/cmd_client.py](UmiOCR-data/py_src/server/cmd_client.py)
- [UmiOCR-data/py_src/server/cmd_server.py](UmiOCR-data/py_src/server/cmd_server.py)
- [UmiOCR-data/py_src/server/ocr_server.py](UmiOCR-data/py_src/server/ocr_server.py)
- [UmiOCR-data/py_src/server/qrcode_server.py](UmiOCR-data/py_src/server/qrcode_server.py)
- [UmiOCR-data/py_src/server/web_server.py](UmiOCR-data/py_src/server/web_server.py)
- [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml)
- [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml](UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCodeConfigs.qml)
- [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml)
- [UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml](UmiOCR-data/qt_res/qml/Widgets/DefaultTips.qml)
- [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml](UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml)

</details>



This page documents the different user interfaces available in Umi-OCR and how they interact with the core system components. Umi-OCR provides three distinct interfaces for user interaction: a graphical user interface (GUI), a command line interface (CLI), and an HTTP API. Each interface serves different use cases while accessing the same underlying OCR functionality.

For information about the core architecture that these interfaces interact with, see [Architecture](#2).

## Interface Architecture Overview

The following diagram illustrates how the three user interfaces connect to the core systems of Umi-OCR:

```mermaid
graph TD
    User["User"]
    
    subgraph "User Interfaces"
        GUI["GUI Interface\n(Qt/QML)"]
        CLI["Command Line Interface\n(cmd_server.py)"]
        HTTP["HTTP API\n(web_server.py)"]
    end
    
    subgraph "Core Systems"
        Mission["Mission Management System"]
        OCR["OCR Engine"]
        Config["Configuration System"]
    end
    
    User --> GUI
    User --> CLI
    User --> HTTP
    
    GUI --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    GUI --> Config
    CLI --> Config
    HTTP --> Config
    
    Mission --> OCR
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](), [UmiOCR-data/py_src/server/cmd_server.py](), [UmiOCR-data/py_src/server/web_server.py]()

### User Interface Comparison

| Interface | Primary Use Case | Implementation | Access Method |
|-----------|-----------------|----------------|---------------|
| GUI | Interactive desktop usage | Qt/QML | Desktop application |
| CLI | Scripting & automation | Python argparse | Command line arguments |
| HTTP API | Integration with other applications | Bottle web framework | HTTP requests |

## 1. GUI Interface

The GUI is built with Qt/QML and uses a tab-based design where each tab represents a specific functional module. 

### GUI Component Architecture

```mermaid
graph TD
    subgraph "Main Window Components"
        MainWindow["MainWindow"]
        TabViewManager["TabViewManager"]
        SystemTray["System Tray Integration"]
    end
    
    subgraph "Tab Pages"
        ScreenshotOCR["ScreenshotOCR\n(Screenshot OCR)"]
        BatchOCR["BatchOCR\n(Batch Image OCR)"]
        QRCode["QRCode\n(QR Code Processing)"]
        DocOCR["DocOCR\n(Document OCR)"]
    end
    
    subgraph "Shared UI Components"
        ResultsTableView["ResultsTableView\n(OCR Results Display)"]
        FilesTableView["FilesTableView\n(File List Management)"]
        ConfigsPanel["Configuration Panel"]
        MissionCtrlPanel["Mission Control Panel"]
        DoubleSwitchable["DoubleSwitchableLayout\n(Split Panel)"]
    end
    
    MainWindow --> TabViewManager
    MainWindow --> SystemTray
    
    TabViewManager --> ScreenshotOCR
    TabViewManager --> BatchOCR
    TabViewManager --> QRCode
    TabViewManager --> DocOCR
    
    ScreenshotOCR --> ResultsTableView
    ScreenshotOCR --> ConfigsPanel
    ScreenshotOCR --> DoubleSwitchable
    
    BatchOCR --> FilesTableView
    BatchOCR --> ResultsTableView 
    BatchOCR --> ConfigsPanel
    BatchOCR --> MissionCtrlPanel
    
    QRCode --> ResultsTableView
    QRCode --> ConfigsPanel
    QRCode --> DoubleSwitchable
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/BatchOCR/BatchOCR.qml](), [UmiOCR-data/qt_res/qml/TabPages/QRCode/QRCode.qml]()

### Tab Pages

Each tab page in the GUI implements a specific functional module and is defined as a QML component that extends `TabPage`. The main tab pages include:

1. **Screenshot OCR** (`ScreenshotOCR.qml`)
   - Provides functionality for capturing screen regions and performing OCR
   - Supports OCR on clipboard images
   - Features a dual-panel interface showing the image and text results

2. **Batch OCR** (`BatchOCR.qml`)
   - Processes multiple images in batch mode
   - Uses a file table to manage image queue
   - Provides mission control for batch processing

3. **QR Code** (`QRCode.qml`)
   - Scans QR codes from images
   - Generates QR codes from text
   - Displays scanning results and image previews

4. **Document OCR** (not shown in provided files)
   - Processes PDF and other document formats

### Common UI Components

Several UI components are reused across different tab pages:

1. **ResultsTableView**
   - Displays OCR results in a tabular format
   - Used in Screenshot OCR, Batch OCR, and QR Code pages

2. **FilesTableView** (`FilesTableView.qml`)
   - Manages lists of files for processing
   - Supports file selection, drag and drop, and operation buttons
   - Used primarily in Batch OCR

3. **DoubleSwitchableLayout**
   - Implements a dual-panel layout that can switch between horizontal and vertical orientations
   - Used in Screenshot OCR and QR Code pages

4. **MissionCtrlPanel**
   - Provides buttons to start, pause, resume, and stop OCR missions
   - Used in Batch OCR for controlling batch processing

5. **Configuration Panels**
   - Each tab page has its own configuration component (e.g., `ScreenshotOcrConfigs`)
   - Manages feature-specific settings

### GUI-Backend Communication

The GUI communicates with the backend Python modules through:

1. **Python Call Interface**
   - Each TabPage has a `callPy` method to invoke Python functions
   - Example from ScreenshotOCR.qml: `tabPage.callPy("ocrImgID", clipID, configDict)`

2. **Event System**
   - Uses a publish-subscribe pattern with `PubSubService`
   - Tab pages subscribe to events using `subscribeGroup` and unsubscribe using `unsubscribeGroup`
   - Example from ScreenshotOCR.qml:
     ```qml
     qmlapp.pubSub.subscribeGroup("<<screenshot>>", this, "screenshot", ctrlKey)
     ```

3. **SystemTray Integration**
   - GUI components can add menu items to the system tray
   - Example from ScreenshotOCR.qml:
     ```qml
     qmlapp.systemTray.addMenuItem("<<screenshot>>", qsTr("屏幕截图"), screenshot)
     ```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:141-160](), [UmiOCR-data/qt_res/qml/Widgets/FilesTableView.qml]()

## 2. Command Line Interface

The Command Line Interface allows users to control Umi-OCR and perform OCR operations through command-line arguments. It's implemented in `cmd_server.py` and `cmd_client.py`.

### CLI Architecture

```mermaid
graph TD
    subgraph "CLI Components"
        CmdClient["CmdClient\n(cmd_client.py)"]
        CmdServer["CmdServer\n(cmd_server.py)"]
        CmdActuator["CmdActuator\n(Command Execution)"]
    end
    
    subgraph "Command Categories"
        WindowCtrl["Window Control\n--show, --hide, --quit"]
        OCRCmd["OCR Operations\n--screenshot, --clipboard, --path"]
        QRCmd["QR Code Operations\n--qrcode_create, --qrcode_read"]
        PageMgmt["Page Management\n--all_pages, --add_page, --del_page"]
        ModuleCall["Module Calls\n--call_py, --call_qml"]
    end
    
    subgraph "Backend Integration"
        ModuleDict["Module Dictionary\n(py and qml modules)"]
        MissionSys["Mission System"]
    end
    
    User["User"] --> CmdClient
    CmdClient --> CmdServer
    CmdServer --> CmdActuator
    
    CmdActuator --> WindowCtrl
    CmdActuator --> OCRCmd
    CmdActuator --> QRCmd
    CmdActuator --> PageMgmt
    CmdActuator --> ModuleCall
    
    CmdActuator --> ModuleDict
    OCRCmd --> MissionSys
    QRCmd --> MissionSys
```

Sources: [UmiOCR-data/py_src/server/cmd_server.py](), [UmiOCR-data/py_src/server/cmd_client.py]()

### Command Structure

The CLI uses Python's `argparse` to parse command-line arguments. The available commands are grouped into several categories:

#### Basic Window Control

```
Umi-OCR --show       # Make the app appear in the foreground
Umi-OCR --hide       # Hide app in the background
Umi-OCR --quit       # Quit app
```

#### OCR Operations

```
Umi-OCR --screenshot                          # Screenshot OCR
Umi-OCR --screenshot screen=0 rect=0,0,500,500 # Screenshot specific area
Umi-OCR --clipboard                           # Clipboard OCR
Umi-OCR --path /path/to/image.jpg            # OCR specified image
```

#### QR Code Operations

```
Umi-OCR --qrcode_create "text" "save_image.jpg"  # Create QR code
Umi-OCR --qrcode_read "image_to_recognize.jpg"   # Read QR code
```

#### Page Management

```
Umi-OCR --all_pages             # List all pages
Umi-OCR --add_page [index]      # Add page with template index
Umi-OCR --del_page [index]      # Delete page with index
```

#### Module Calls

```
Umi-OCR --all_modules                       # List available modules
Umi-OCR --call_py [module]                  # List Python module functions
Umi-OCR --call_qml [module]                 # List QML module functions
Umi-OCR --call_py [module] --func [func]    # Call Python function
Umi-OCR --call_qml [module] --func [func]   # Call QML function
```

#### Output Control

```
Umi-OCR --clip                  # Copy result to clipboard
Umi-OCR --output [file]         # Output to file (overwrite)
Umi-OCR --output_append [file]  # Output to file (append)
```

### Cross-Process Communication

The CLI implements a cross-process communication mechanism to handle commands when an instance of Umi-OCR is already running:

1. When Umi-OCR starts, it checks if another instance is already running
2. If an instance is running, it sends commands to the running instance via HTTP
3. The command is processed by the `/argv` endpoint in the HTTP server
4. Results are returned to the client

This ensures that only one instance of Umi-OCR runs at a time, while still allowing command-line control.

Sources: [UmiOCR-data/py_src/server/cmd_server.py:339-524](), [UmiOCR-data/py_src/server/cmd_client.py:102-136]()

## 3. HTTP API

The HTTP API allows external applications to integrate with Umi-OCR. It's implemented using the Bottle web framework in `web_server.py` with specific route handlers in `ocr_server.py` and `qrcode_server.py`.

### HTTP API Architecture

```mermaid
graph TD
    subgraph "HTTP Server Components"
        WebServer["WebServer\n(web_server.py)"]
        UmiWeb["UmiWeb\n(Bottle Application)"]
        WSGIRefServer["CustomWSGIServer\n(Server Implementation)"]
    end
    
    subgraph "API Endpoint Handlers"
        OCRServer["OCRServer\n(ocr_server.py)"]
        QRCodeServer["QRCodeServer\n(qrcode_server.py)"]
        DocServer["DocServer\n(doc_server.py)"]
        CMDHandler["Command Handler\n(/argv endpoint)"]
    end
    
    subgraph "Backend Integration"
        MissionOCR["MissionOCR"]
        MissionQRCode["MissionQRCode"]
        CmdServer["CmdServer"]
    end
    
    Client["External Client"] --> WebServer
    WebServer --> UmiWeb
    UmiWeb --> WSGIRefServer
    
    UmiWeb --> OCRServer
    UmiWeb --> QRCodeServer
    UmiWeb --> DocServer
    UmiWeb --> CMDHandler
    
    OCRServer --> MissionOCR
    QRCodeServer --> MissionQRCode
    CMDHandler --> CmdServer
```

Sources: [UmiOCR-data/py_src/server/web_server.py](), [UmiOCR-data/py_src/server/ocr_server.py](), [UmiOCR-data/py_src/server/qrcode_server.py]()

### API Endpoints

The HTTP API provides the following endpoints:

#### OCR Endpoints

1. **Get OCR Options**
   - Endpoint: `/api/ocr/get_options`
   - Method: `GET`
   - Response: JSON object containing available OCR configuration options
   - Source: [UmiOCR-data/py_src/server/ocr_server.py:83-87]()

2. **Perform OCR on Image**
   - Endpoint: `/api/ocr`
   - Method: `POST`
   - Request Body:
     ```json
     {
       "base64": "base64-encoded-image-data",
       "options": {
         "ocr.angle": false,
         "ocr.language": "简体中文",
         "ocr.maxSideLen": 1024,
         "tbpu.parser": "multi_para",
         "data.format": "text"
       }
     }
     ```
   - Response: JSON object with OCR results
   - Source: [UmiOCR-data/py_src/server/ocr_server.py:96-128]()

#### QR Code Endpoints

1. **QR Code Operations**
   - Endpoint: `/api/qrcode`
   - Method: `POST`
   - For scanning QR code, request body:
     ```json
     {
       "base64": "base64-encoded-image-data"
     }
     ```
   - For generating QR code, request body:
     ```json
     {
       "text": "text-to-encode",
       "options": {
         "format": "QRCode",
         "w": 256,
         "h": 256,
         "quiet_zone": -1,
         "ec_level": -1
       }
     }
     ```
   - Response: JSON object with result
   - Source: [UmiOCR-data/py_src/server/qrcode_server.py:42-55]()

#### Command Endpoint

1. **Command Processing**
   - Endpoint: `/argv`
   - Method: `POST`
   - Request Body: JSON array of command-line arguments
   - Response: Result of command execution as plain text
   - Note: This endpoint only accepts connections from localhost (127.0.0.1) for security reasons
   - Source: [UmiOCR-data/py_src/server/web_server.py:52-61]()

### Response Format

The OCR and QR code endpoints return JSON responses with a consistent format:

```json
{
  "code": 100,  // Status code: 100=success, 101=no text, others indicate errors
  "data": [...] // Results or error message
}
```

For OCR operations, the `data` field can contain either:
- A list of text blocks with position and content information when `data.format` is set to `"dict"`
- Plain text when `data.format` is set to `"text"`

Sources: [UmiOCR-data/py_src/server/ocr_server.py:123-128](), [UmiOCR-data/py_src/server/qrcode_server.py:101-126]()

### Server Implementation

The HTTP server uses a custom WSGI server implementation based on Python's `wsgiref.simple_server`. Key features include:

1. **Port Management**:
   - The server attempts to bind to a port starting from a configured value
   - If a port is already in use, it tries the next port until it finds an available one

2. **Connection Tracking**:
   - The server keeps track of active connections
   - When shutting down, it closes all active connections gracefully

3. **Cross-Origin Support**:
   - The API includes CORS headers to allow cross-origin requests

Sources: [UmiOCR-data/py_src/server/web_server.py:68-137]()

## Interface Integration

All three user interfaces interact with the same core systems, primarily the Mission Management System, which handles OCR tasks. This architecture ensures consistency across interfaces while allowing flexibility in how users interact with the application.

```mermaid
graph TD
    subgraph "User Interfaces"
        GUI["GUI Interface\n(Qt/QML)"]
        CLI["Command Line Interface\n(cmd_server.py)"]
        HTTP["HTTP API\n(web_server.py)"]
    end
    
    subgraph "Core Systems"
        Mission["Mission Management\n(mission_ocr.py)"]
        QRMission["QR Code Missions\n(mission_qrcode.py)"]
        Config["Configuration System"]
    end
    
    GUI --> Mission
    CLI --> Mission
    HTTP --> Mission
    
    GUI --> QRMission
    CLI --> QRMission
    HTTP --> QRMission
    
    GUI --"getValueDict()"--> Config
    CLI --"getValue()"--> Config
    HTTP --"get_options()"--> Config
```

Sources: [UmiOCR-data/qt_res/qml/TabPages/ScreenshotOCR/ScreenshotOCR.qml:37-38](), [UmiOCR-data/py_src/server/cmd_server.py:197-204](), [UmiOCR-data/py_src/server/ocr_server.py:113-118]()

Each interface accesses the same functionality but presents it in a different way suitable for different use cases:

- **GUI**: Interactive desktop usage with visual feedback
- **CLI**: Automation and scripting for batch processing
- **HTTP API**: Integration with other applications and services

This unified approach ensures that improvements to the core OCR functionality are automatically available across all interfaces.

---

