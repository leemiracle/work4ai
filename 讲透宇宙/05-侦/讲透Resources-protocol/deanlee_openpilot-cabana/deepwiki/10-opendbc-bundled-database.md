<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 10 OpenDBC Bundled Database · fetched 2026-11-16 -->

# OpenDBC Bundled Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/dbc/dbc_file.cc](src/core/dbc/dbc_file.cc)
- [src/core/dbc/dbc_file.h](src/core/dbc/dbc_file.h)
- [src/mainwin.cc](src/mainwin.cc)
- [src/mainwin.h](src/mainwin.h)
- [src/modules/dbc/dbc_controller.cc](src/modules/dbc/dbc_controller.cc)
- [src/modules/dbc/dbc_controller.h](src/modules/dbc/dbc_controller.h)
- [src/modules/dbc/export.h](src/modules/dbc/export.h)

</details>



Cabana includes a comprehensive collection of vehicle network definitions from the [commaai/opendbc](https://github.com/commaai/opendbc) project. These files are located in the `data/opendbc/` directory and enable Cabana to automatically decode CAN traffic for over 90 vehicle models without manual configuration.

## Database Structure

The bundled database consists of two primary components:
1.  **DBC Files**: Standardized CAN database files (`.dbc`) containing message IDs, signal layouts (bit start, size, endianness), and scaling factors [src/core/dbc/dbc_file.cc:11-18]().
2.  **Fingerprint Mapping**: A JSON manifest (`car_fingerprint_to_dbc.json`) that maps internal openpilot car identifiers to their corresponding DBC file names [src/modules/dbc/dbc_controller.cc:25-29]().

### Data Flow: Automatic DBC Selection

When a stream is opened, Cabana attempts to identify the vehicle and load the correct definition automatically. The `DbcController` manages this lookup process.

Title: DBC Auto-Loading Sequence
```mermaid
sequenceDiagram
    participant SM as StreamManager
    participant DC as DbcController
    participant DM as dbc::Manager
    participant DF as dbc::File

    SM->>DC: loadFromFingerprint(fingerprint)
    Note over DC: Look up in car_fingerprint_to_dbc.json
    DC->>DC: GetOpendbcFilePath(dbc_name)
    DC->>DM: open(SourceSet, filename)
    DM->>DF: new File(filename)
    DF->>DF: parse(content)
    Note right of DF: RE_MESSAGE & RE_SIGNAL regex
    DF-->>DM: msgs map populated
    DM-->>DC: Success
    DC-->>SM: DBC Loaded
```
Sources: [src/modules/dbc/dbc_controller.cc:78-85](), [src/core/dbc/dbc_file.cc:20-29](), [src/core/dbc/dbc_file.cc:76-116]()

## DbcController Implementation

The `DbcController` class acts as the bridge between the filesystem, the bundled OpenDBC assets, and the UI. It is initialized in `MainWindow` [src/mainwin.cc:30]().

### Key Methods

| Method | Role | Source |
| :--- | :--- | :--- |
| `loadFromFingerprint` | Maps an openpilot fingerprint string to a bundled DBC file. | [src/modules/dbc/dbc_controller.cc:78-85]() |
| `populateOpendbcFiles` | Scans `data/opendbc/` for `.dbc` files to populate the "Load DBC from commaai/opendbc" menu. | [src/modules/dbc/dbc_controller.cc:165-176]() |
| `GetOpendbcFilePath` | Helper to resolve absolute paths for bundled assets. | [src/modules/dbc/dbc_controller.cc:20-22]() |
| `saveFile` | Writes modifications back to the filesystem, updating the `UndoStack` state. | [src/modules/dbc/dbc_controller.cc:116-125]() |

Sources: [src/modules/dbc/dbc_controller.cc:1-176](), [src/modules/dbc/dbc_controller.h:14-48]()

## Parser Engine (`dbc::File`)

The `dbc::File` class handles the heavy lifting of translating the text-based DBC format into the internal `msgs` map [src/core/dbc/dbc_file.h:43](). It uses high-performance regular expressions to extract data:

*   **Messages (`BO_`)**: Parsed via `RE_MESSAGE` to extract address, name, size, and transmitter [src/core/dbc/dbc_file.cc:13, 118-132]().
*   **Signals (`SG_`)**: Parsed via `RE_SIGNAL` to extract bit positioning, endianness, and physical scaling factors [src/core/dbc/dbc_file.cc:12, 134-180]().
*   **Value Tables (`VAL_`)**: Maps numeric signal values to human-readable strings (e.g., `0` -> `OFF`) [src/core/dbc/dbc_file.cc:202-219]().
*   **Comments (`CM_`)**: Supports multi-line descriptions for both messages and signals [src/core/dbc/dbc_file.cc:182-200]().

Title: Internal Representation of DBC Data
```mermaid
classDiagram
    class "dbc::File" {
        +QString filename
        +map~uint32_t,Msg~ msgs
        +parse(QString content)
        +saveToFile(QString fn)
    }
    class "dbc::Msg" {
        +uint32_t address
        +QString name
        +vector~Signal*~ sigs
        +update()
    }
    class "dbc::Signal" {
        +QString name
        +int start_bit
        +int size
        +double factor
        +double offset
        +vector~Value~ value_table
    }
    "dbc::File" *-- "dbc::Msg" : contains
    "dbc::Msg" *-- "dbc::Signal" : contains
```
Sources: [src/core/dbc/dbc_file.h:10-45](), [src/core/dbc/dbc_file.cc:115-116]()

## Managing Bundled Files via UI

Users can interact with the bundled database through the `File` menu in `MainWindow` [src/mainwin.cc:80-118]().

1.  **Load DBC from commaai/opendbc**: This menu is dynamically populated by `DbcController::populateOpendbcFiles` [src/modules/dbc/dbc_controller.cc:165](). It lists every file found in the local `data/opendbc` directory.
2.  **Manage DBC Files**: Allows assigning specific DBC files to individual CAN buses (e.g., Bus 0 for Powertrain, Bus 2 for Radar) [src/modules/dbc/dbc_controller.cc:178-200]().
3.  **Recent Files**: `DbcController` persists a list of recently used files in the application settings, allowing quick access to frequently edited vehicle definitions [src/modules/dbc/dbc_controller.cc:151-163]().

### Updating the Database

To add a new vehicle or update an existing definition:
1.  Place the new `.dbc` file in `data/opendbc/`.
2.  If automatic loading is desired, add the car's fingerprint and the filename (without extension) to `data/opendbc/car_fingerprint_to_dbc.json` [src/modules/dbc/dbc_controller.cc:79-83]().
3.  Restart Cabana or use the "Load DBC from commaai/opendbc" menu to refresh the list [src/mainwin.cc:101-102]().

Sources: [src/mainwin.cc:80-118](), [src/modules/dbc/dbc_controller.cc:25-29](), [src/modules/dbc/dbc_controller.cc:165-176]()

---

