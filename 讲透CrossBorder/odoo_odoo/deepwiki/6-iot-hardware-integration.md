<!-- source: DeepWiki mcp.deepwiki.com · repo odoo/odoo · page 6 IoT & Hardware Integration · fetched 2026-11-17 -->

# IoT & Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [addons/iot_drivers/__init__.py](addons/iot_drivers/__init__.py)
- [addons/iot_drivers/connection_manager.py](addons/iot_drivers/connection_manager.py)
- [addons/iot_drivers/controllers/homepage.py](addons/iot_drivers/controllers/homepage.py)
- [addons/iot_drivers/driver.py](addons/iot_drivers/driver.py)
- [addons/iot_drivers/event_manager.py](addons/iot_drivers/event_manager.py)
- [addons/iot_drivers/interface.py](addons/iot_drivers/interface.py)
- [addons/iot_drivers/iot_handlers/drivers/bluetooth_caliper_driver_L.py](addons/iot_drivers/iot_handlers/drivers/bluetooth_caliper_driver_L.py)
- [addons/iot_drivers/iot_handlers/drivers/camera_driver_L.py](addons/iot_drivers/iot_handlers/drivers/camera_driver_L.py)
- [addons/iot_drivers/iot_handlers/drivers/ctypes_terminal_driver.py](addons/iot_drivers/iot_handlers/drivers/ctypes_terminal_driver.py)
- [addons/iot_drivers/iot_handlers/drivers/display_driver_L.py](addons/iot_drivers/iot_handlers/drivers/display_driver_L.py)
- [addons/iot_drivers/iot_handlers/drivers/keyboard_driver_L.py](addons/iot_drivers/iot_handlers/drivers/keyboard_driver_L.py)
- [addons/iot_drivers/iot_handlers/drivers/l10n_ke_edi_serial_driver.py](addons/iot_drivers/iot_handlers/drivers/l10n_ke_edi_serial_driver.py)
- [addons/iot_drivers/iot_handlers/drivers/printer_driver_L.py](addons/iot_drivers/iot_handlers/drivers/printer_driver_L.py)
- [addons/iot_drivers/iot_handlers/drivers/printer_driver_W.py](addons/iot_drivers/iot_handlers/drivers/printer_driver_W.py)
- [addons/iot_drivers/iot_handlers/drivers/printer_driver_base.py](addons/iot_drivers/iot_handlers/drivers/printer_driver_base.py)
- [addons/iot_drivers/iot_handlers/drivers/serial_driver_base.py](addons/iot_drivers/iot_handlers/drivers/serial_driver_base.py)
- [addons/iot_drivers/iot_handlers/drivers/six_driver.py](addons/iot_drivers/iot_handlers/drivers/six_driver.py)
- [addons/iot_drivers/iot_handlers/drivers/worldline_driver.py](addons/iot_drivers/iot_handlers/drivers/worldline_driver.py)
- [addons/iot_drivers/iot_handlers/interfaces/bluetooth_interface_L.py](addons/iot_drivers/iot_handlers/interfaces/bluetooth_interface_L.py)
- [addons/iot_drivers/main.py](addons/iot_drivers/main.py)
- [addons/iot_drivers/static/src/app/css/logs.css](addons/iot_drivers/static/src/app/css/logs.css)
- [addons/iot_drivers/static/src/app/logs.js](addons/iot_drivers/static/src/app/logs.js)
- [addons/iot_drivers/tools/communication.py](addons/iot_drivers/tools/communication.py)
- [addons/iot_drivers/tools/helpers.py](addons/iot_drivers/tools/helpers.py)
- [addons/iot_drivers/tools/system.py](addons/iot_drivers/tools/system.py)
- [addons/iot_drivers/tools/upgrade.py](addons/iot_drivers/tools/upgrade.py)
- [addons/iot_drivers/tools/wifi.py](addons/iot_drivers/tools/wifi.py)
- [addons/iot_drivers/websocket_client.py](addons/iot_drivers/websocket_client.py)
- [addons/point_of_sale/static/src/app/models/pos_payment.js](addons/point_of_sale/static/src/app/models/pos_payment.js)
- [addons/pos_adyen/static/src/app/utils/payment/payment_adyen.js](addons/pos_adyen/static/src/app/utils/payment/payment_adyen.js)
- [odoo/_monkeypatches/site.py](odoo/_monkeypatches/site.py)
- [setup/iot_box_builder/configuration/packages.txt](setup/iot_box_builder/configuration/packages.txt)
- [setup/iot_box_builder/configuration/requirements.txt](setup/iot_box_builder/configuration/requirements.txt)
- [setup/iot_box_builder/overwrite_before_init/etc/init_image.sh](setup/iot_box_builder/overwrite_before_init/etc/init_image.sh)
- [setup/iot_box_builder/overwrite_before_init/etc/led_manager.sh](setup/iot_box_builder/overwrite_before_init/etc/led_manager.sh)
- [setup/iot_box_builder/overwrite_before_init/etc/odoo_bluetooth_service.sh](setup/iot_box_builder/overwrite_before_init/etc/odoo_bluetooth_service.sh)
- [setup/iot_box_builder/overwrite_before_init/etc/systemd/system/odoo-bluetooth.service](setup/iot_box_builder/overwrite_before_init/etc/systemd/system/odoo-bluetooth.service)
- [setup/win32/setup-iot.nsi](setup/win32/setup-iot.nsi)

</details>



The Odoo IoT system bridges the Odoo backend services with physical hardware devices, enabling seamless interaction between business applications (like POS) and devices such as printers, scales, cameras, payment terminals, and more. This integration primarily operates through the **IoT Box** — a dedicated lightweight Odoo system hosted on specialized hardware such as a Raspberry Pi or Windows machine — which manages hardware-level communication and device drivers.

---

## System Architecture Overview

At a high level, the IoT Box orchestrates hardware detection, driver management, and communication with the Odoo server via a multi-threaded architecture focusing on extensibility and reliability:

- **Manager Thread** (`Manager` class): Main orchestrator that loads device interfaces and drivers, monitors devices continuously, and synchronizes device states with the Odoo server through HTTP and WebSocket connections. It also handles Wi-Fi management, certificate validity, and software upgrade scheduling [addons/iot_drivers/main.py:26-183]().

- **Interfaces**: Software layers that detect devices on specific physical or logical buses, such as USB, network, serial, or Bluetooth interfaces. Each interface manages discovery of connected devices and updates the global `iot_devices` registry used by drivers [addons/iot_drivers/main.py:20-25](), [addons/iot_drivers/iot_handlers/interfaces/bluetooth_interface_L.py:9-143]().

- **Drivers**: Device-specific handler classes inheriting from a common `Driver` base that implement commands, status reporting, and interaction protocols for hardware models. These drivers register themselves automatically upon definition and are instantiated for detected devices [addons/iot_drivers/driver.py:20-97]().

- **WebSocket Client**: A persistent bi-directional channel to the Odoo server, enabling real-time command and event delivery for interactive device operations, like printing receipts or opening cashboxes [addons/iot_drivers/websocket_client.py:37-124]().

This layered design separates concerns cleanly, permitting easy extension to new hardware and protocols.

---

## IoT Hardware Operation Mapping

This diagram connects the natural language concepts of IoT hardware integration with the specific Odoo source code entities that implement them:

```mermaid
graph TD
    subgraph "Odoo Server (Cloud/On-Premise)"
        A["User/UI (POS, Inventory)"] -- "POST /iot/box/action" --> B["IoT Controller Endpoint"]
        B -- "Bus.send('iot_action')" --> C["WebSocket Channel"]
    end

    subgraph "IoT Box (Hardware Edge)"
        C -- "JSON Payload" --> D["WebsocketClient.on_message()"]
        D -- "Dispatch to 'iot_action'" --> E["Driver.action(data)"]
        E -- "Executes hardware-specific commands" --> F["PrinterDriver._action_default()"]
        E -- "Executes scale/serial commands" --> G["SerialScaleDriver._action_default()"]

        H["Interface.get_devices()"] -- "Populates" --> I["iot_devices Registry"]
        I -- "Lookup device" --> E
    end

    subgraph "Physical Devices"
        F -- "CUPS / win32print" --> J["Printer Hardware"]
        G -- "Serial / USB API" --> K["Scale Hardware"]
    end
```

Sources: [addons/iot_drivers/main.py:20-129](), [addons/iot_drivers/driver.py:20-97](), [addons/iot_drivers/websocket_client.py:37-124](), [addons/iot_drivers/iot_handlers/drivers/printer_driver_base.py:42-47]()

---

## IoT Box Drivers & Interfaces (High-Level Overview)

The IoT Box supports various hardware categories through distinct drivers and interfaces:

### 1. Interfaces

Interfaces are discovery mechanisms responsible for scanning their particular hardware domain and maintaining a list of available devices. Examples include:

- **Bluetooth Interface**: Uses Linux BlueZ `gatt` library to scan and manage Bluetooth hardware devices asynchronously, including custom pairing agents [addons/iot_drivers/iot_handlers/interfaces/bluetooth_interface_L.py:9-143]().
- **Printer Interfaces**: Detect USB and network printers using system libraries (`cups` on Linux, `win32print` on Windows).
- Other interfaces cover serial devices, scales, cameras, and specialized IoT hardware communication protocols.

### 2. Drivers

Drivers implement device-specific logic and command execution exposing abstracted actions such as printing, reading scale weight, opening cash drawers, or payment terminal interactions. Some notable driver details:

- **Linux Printer Driver**: Communicates with Linux CUPS server to manage print jobs and status, supports receipt, label, and office printers with protocols like ESC/POS and STAR raster [addons/iot_drivers/iot_handlers/drivers/printer_driver_L.py:19-160]().

- **Windows Printer Driver**: Uses `win32print` library to send raw or PDF print jobs, managing concurrency with locks and providing fallback through SumatraPDF for PDF documents [addons/iot_drivers/iot_handlers/drivers/printer_driver_W.py:18-152]().

- **Base Printer Driver**: Abstract superclass providing common receipt formatting, status reporting, and print command helpers shared between platform-specific drivers [addons/iot_drivers/iot_handlers/drivers/printer_driver_base.py:15-166]().

Drivers are registered automatically upon subclassing `Driver` and filtered for compatibility with detected hardware.

###
Upgrades & Configuration

The IoT Box manages its own code updates and configuration dynamically:

- Uses `git` checkout and pip to update to the newest stable Odoo IoT branch [addons/iot_drivers/tools/upgrade.py:20-152]().

- Runs scheduled tasks such as certificate renewal and package updates on Raspberry Pi based IoT Boxes.

- Configuration values (e.g., server URLs, tokens, Wi-Fi credentials) are managed centrally via the IoT Box configuration file (`odoo.conf`), accessed and updated through helper functions [addons/iot_drivers/tools/helpers.py:70-173](), [addons/iot_drivers/tools/system.py:115-135]().

- Hot-reloads updated drivers after they are downloaded from the Odoo server remotely.

---

## IoT Box Runtime & Communication

The main runtime of the IoT Box consists of:

- **`Manager` Thread**: Starts device interfaces, Wi-Fi reconnection, nginx proxy, validates certificates, synchronizes device states with Odoo server, and orchestrates drivers’ lifecycle [addons/iot_drivers/main.py:26-183]().

- **WebSocket Client**: Persistent channel subscribing to Odoo server events. It receives commands like `iot_action`, calls corresponding driver methods, and sends back results. It handles reconnects and session management [addons/iot_drivers/websocket_client.py:37-124]().

- **HTTP Routes**: The IoT Box exposes HTTP endpoints for local UI and hardware control, including status pages, logs, hardware action proxies, and Wi-Fi configuration [addons/iot_drivers/controllers/homepage.py:73-186]().

---

## POS Hardware Integration (High-Level)

The Point of Sale system integrates with the IoT Box hardware ecosystem for essential peripheral management:

- **Device Discovery**: The POS frontend queries the `/iot/box/data` endpoint or performs network discovery to determine connected hardware status.

- **Receipt Printing**: POS sends print jobs through the box's WebSocket or REST interface; the appropriate printer driver executes the job, handling formatting based on receipt or label printers.

- **Scale Support**: Through serial drivers, POS obtains weights from connected scales, enabling precise measurement integration during sales.

- **Cash Drawer**: Drivers implement pulse signals to open connected cashboxes, triggered as part of receipt printing or via explicit open cashbox actions [addons/iot_drivers/iot_handlers/drivers/printer_driver_base.py:41-47]().

This cohesive interaction ensures hardware peripherals are fully functional and synchronized during POS operations.

---

## Related Child Pages

For deeper technical coverage, the following child pages contain specific details regarding the IoT Box drivers and POS hardware integration:

- **[IoT Drivers & Box Image](#6.1)** — Details on the collection of drivers for printers (Linux and Windows), scales, serial devices; the discovery framework; WebSocket clients; upgrade tooling; and the IoT Box build configuration under `setup/iot_box_builder`.

- **[POS Hardware & Printing](#6.2)** — Explains the interaction between POS and hardware devices through the hardware proxy service, details on Epson ePOS printers, receipt printing pipelines, cash drawer integration, and payment terminal support.

---

# Summary Diagram: From User Action to Hardware Execution in IoT Stack

```mermaid
graph TD
    subgraph "User/Business Layer"
        pos_ui["POS UI"] -->|Print/Scale Action| odoo_server["Odoo Backend Server"]
    end

    subgraph "Odoo Server Middleware"
        odoo_server -->|REST/WS /iot/box/action| iot_controller["IoT Controller Endpoint"]
        iot_controller -->|WebSocket message| ws_client["WebsocketClient Thread"]
    end

    subgraph "IoT Box"
        ws_client -->|Dispatch| driver["Driver instance e.g. PrinterDriver"]
        driver -->|Print/Read/Command| interface["Interface e.g. PrinterInterface_L"]
        interface -->|System API (CUPS/win32print/pyserial)| hardware["Physical Device (Printer, Scale)"]
    end
```

Sources: [addons/iot_drivers/main.py:26-183](), [addons/iot_drivers/driver.py:20-97](), [addons/iot_drivers/iot_handlers/drivers/printer_driver_L.py:19-160](), [addons/iot_drivers/websocket_client.py:37-124]()

---

This overview sets the foundation for understanding the IoT Box and hardware integration within Odoo’s ecosystem. Explore the detailed child pages for comprehensive technical guidance on implementing and extending the IoT Box's drivers and Point of Sale hardware support.

---

