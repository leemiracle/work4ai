<!-- source: DeepWiki mcp.deepwiki.com · repo ainfosec/FISSURE · page 3 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Installer/installer](Installer/installer)
- [Logs/event.log](Logs/event.log)
- [README.md](README.md)
- [UI/dashboard.ui](UI/dashboard.ui)
- [UI/install.ui](UI/install.ui)
- [UI/install2.ui](UI/install2.ui)
- [YAML/fissure_config.yaml](YAML/fissure_config.yaml)
- [install](install)

</details>



This page provides comprehensive instructions for installing and configuring the FISSURE framework. It covers the initial installation process, system requirements, configuration options, and post-installation steps to get FISSURE running properly on supported platforms. For hardware-specific configuration details, see [Hardware Requirements](#3.1).

## System Requirements

### Supported Operating Systems

FISSURE has been tested on various Linux distributions with different GNU Radio versions. The main development branch (Python3) supports GNU Radio versions 3.8 and 3.10, while the legacy Python2_maint-3.7 branch is deprecated.

| Operating System | FISSURE Branch | Default GNU Radio Version |
|------------------|----------------|--------------------------|
| BackBox Linux 8 (amd64) | Python3 | maint-3.10 |
| DragonOS FocalX (x86_64) | Python3 | maint-3.10 |
| Kali 2024.3 (x64) | Python3 | maint-3.10 |
| KDE neon 5.25 (x64) | Python3 | maint-3.8 |
| Parrot Security 6.1 (amd64) | Python3 | maint-3.10 |
| Raspberry Pi OS (bookworm) | Python3 | maint-3.10 |
| Ubuntu 20.04 (x64) | Python3 | maint-3.8 |
| Ubuntu 22.04 (x64) | Python3 | maint-3.10 |
| Ubuntu 22.04 (ARM/Orange Pi) | Python3 | maint-3.10 |
| Ubuntu 24.04 (x86) | Python3 | maint-3.10 |
| Windows 11 WSL2 | See Supported Linux Version | See Supported Linux Version |

Sources: [README.md:219-240](), [install:1-104]()

### Hardware Support

FISSURE supports various SDR hardware platforms with different levels of integration. Hardware-specific installation instructions can be found in the installer itself, which contains dedicated sections for each supported hardware type.

Sources: [README.md:204-216](), [Installer/installer:281-476]()

## Installation Process

### Installation Architecture

The FISSURE installation process is managed through a multi-stage system that guides users through selecting their operating system and desired components.

**Installation Process Flow**

```mermaid
graph TD
    A["Clone Repository"] --> B["git checkout Python3"]
    B --> C["git submodule update --init"]
    C --> D["./install Script"]
    D --> E["OS Detection"]
    E --> F["Qt5 Dependency Check"]
    F --> G["OS Selection Dialog (install.ui)"]
    G --> H["Component Selection Dialog (install2.ui)"]
    H --> I["Install Selected Components"]
    I --> J["Create FISSURE Commands"]
    J --> K["Generate Certificates"]
    K --> L["Reboot System"]
    L --> M["Launch FISSURE with 'fissure' command"]
```

Sources: [install:1-170](), [Installer/installer:1-110](), [README.md:252-296]()

### Step 1: Repository Setup

First, clone the FISSURE repository and select the appropriate branch:

```bash
# Using SSH (recommended for contributing)
git clone git@github.com:ainfosec/FISSURE.git

# OR using HTTPS
git clone https://github.com:ainfosec/FISSURE.git

cd FISSURE
git checkout Python3  # For modern systems (recommended)
git submodule update --init
```

The `git submodule update --init` command is crucial as it downloads all the required GNU Radio out-of-tree modules from their respective repositories.

Sources: [README.md:255-271]()

### Step 2: Running the Installer

Execute the main installer script:

```bash
./install
```

This script performs initial setup:
1. Detects your operating system using `lsb_release` or by reading system files
2. Checks if Qt5 is installed (required for the installation GUI)
3. Offers to install Qt5 if it's missing
4. Launches the graphical installer

Sources: [install:1-170]()

### Step 3: Operating System Selection

The first installer dialog prompts you to select your operating system:

```mermaid
graph TD
    OSDlg["OS Selection Dialog"] --> OSOptions["Operating System Options"]
    OSOptions --> BackBox["BackBox Linux 8"]
    OSOptions --> DragonOS["DragonOS FocalX"]
    OSOptions --> Kali["Kali 2024.3"]
    OSOptions --> KDENeon["KDE neon 5.25"]
    OSOptions --> Parrot["Parrot OS 6.1"]
    OSOptions --> RaspberryPi["Raspberry Pi OS"]
    OSOptions --> Ubuntu2004["Ubuntu 20.04"]
    OSOptions --> Ubuntu2204["Ubuntu 22.04"]
    OSOptions --> Ubuntu2204ARM["Ubuntu 22.04 ARM"]
    OSOptions --> Ubuntu2404["Ubuntu 24.04"]
    OSOptions --> ArchLinux["Arch Linux (Disabled)"]
```

The installer attempts to auto-detect your operating system and pre-selects the appropriate option. Select the correct option and click "OK" to proceed.

Sources: [UI/install.ui:1-257](), [Installer/installer:15-187]()

### Step 4: Component Selection

The second installer dialog presents a tree view of available software components:

```mermaid
graph TD
    CompDlg["Component Selection Dialog"] --> Categories["Software Categories"]
    Categories --> MinimumInstall["Minimum Install"]
    Categories --> Hardware["Hardware"]
    Categories --> OOTModules["Out-of-Tree Modules"]
    Categories --> ProtocolModules["Protocol-Specific Modules"]
    
    MinimumInstall --> Dependencies["Misc. Dependencies"]
    MinimumInstall --> GNURadio["GNU Radio"]
    MinimumInstall --> Scapy["Scapy"]
    MinimumInstall --> Wireshark["Wireshark"]
    MinimumInstall --> PostgreSQL["PostgreSQL Database"]
    MinimumInstall --> Meshtastic["Meshtastic"]
    MinimumInstall --> Certificates["Network Certificates"]
    MinimumInstall --> GrAinfosec["gr-ainfosec"]
    MinimumInstall --> Commands["fissure Commands"]
    
    Hardware --> LimeSDR["LimeSDR"]
    Hardware --> HackRF["HackRF, RTL-SDR"]
    Hardware --> BladeRF["BladeRF"]
    Hardware --> USRP["USRP X300 Series"]
    Hardware --> PlutoSDR["PlutoSDR"]
    
    OOTModules --> GrAcars["gr-acars"]
    OOTModules --> GrAdsb["gr-adsb"]
    OOTModules --> GrAis["gr-ais"]
    OOTModules --> GrBluetooth["gr-bluetooth"]
    OOTModules --> GrFuzzer["gr-fuzzer"]
    OOTModules --> GrIeee80211["gr-ieee802-11"]
```

You can select:
- Individual components by checking their checkboxes
- The recommended set with the "Default" button
- Deselect all with the "Deselect All" button
- Save/load component selections with "Export" and "Import" buttons

The installer shows the installation commands for selected components in the right panel.

Sources: [UI/install2.ui:1-296](), [Installer/installer:188-2000]()

### Step 5: Installation

After selecting components, click "Install" to begin the installation process. The installer will:

1. Execute the installation commands for selected components
2. Show progress in the progress bar
3. Highlight successful/failed installations in green/red

Installation may take significant time depending on the components selected. Some third-party tools may prompt for user input during installation.

Sources: [README.md:282-296]()

### Step 6: Post-Installation

After installation completes:

1. Reboot your system or log out and back in to ensure user group changes take effect
2. Verify installation by running the `fissure` command

The installer creates:
- `~/.local/bin/fissure` command to launch the FISSURE Dashboard
- `~/.local/bin/fissure-sensor-node` command to launch a remote sensor node
- `/usr/share/applications/fissure.desktop` for desktop environment integration

Sources: [Installer/installer:113-141]()

## Configuration

### Configuration Files Structure

FISSURE uses a multi-layered configuration system:

```mermaid
graph TD
    ConfigRoot["FISSURE Configuration"] --> MainConfig["YAML/fissure_config.yaml"]
    ConfigRoot --> SensorNodeConfigs["Sensor Node Configs"]
    ConfigRoot --> NetworkCerts["certificates/"]
    
    MainConfig --> CoreSettings["Core Settings"]
    CoreSettings --> LoggingLevels["Logging Levels"]
    CoreSettings --> NetworkPorts["Network Ports"]
    CoreSettings --> UISettings["UI Settings"]
    
    MainConfig --> SensorNodeEntries["Sensor Node Entries"]
    SensorNodeEntries --> SensorNode1["sensor_node1: {...}"]
    SensorNodeEntries --> SensorNode2["sensor_node2: {...}"]
    SensorNodeEntries --> SensorNode3["sensor_node3: {...}"]
    SensorNodeEntries --> SensorNode4["sensor_node4: {...}"]
    SensorNodeEntries --> SensorNode5["sensor_node5: {...}"]
    
    SensorNodeConfigs --> DefaultYAML["default.yaml"]
    
    NetworkCerts --> ServerKeySecret["server.key_secret"]
    NetworkCerts --> ClientKey["client.key"]
    NetworkCerts --> ServerKey["server.key"]
    NetworkCerts --> ClientKeySecret["client.key_secret"]
```

Sources: [YAML/fissure_config.yaml:1-180]()

### Main Configuration

The main configuration file is `YAML/fissure_config.yaml`, which contains:

- Logging configuration:
  ```yaml
  console_logging_level: INFO
  file_logging_level: DEBUG
  ```

- Network ports:
  ```yaml
  dashboard_hiprfisr_dealer_port: 5051
  dashboard_pub_port: 5057
  hiprfisr_pub_port: 5055
  ```

- UI settings:
  ```yaml
  color_mode: Light Mode
  qt_scale_factor: 1.0
  ```

- Sensor node entries (for each of the 5 possible sensor nodes):
  ```yaml
  sensor_node1:
    archive: ''
    attack: ''
    hb_port: ''
    ip_address: ''
    iq: ''
    local_remote: ''
    location: ''
    meshtastic_serial_baud_rate: ''
    meshtastic_serial_port: ''
    msg_port: ''
    network_type: ''
    nickname: ''
    notes: ''
    pd: ''
    tsi: ''
  ```

Sources: [YAML/fissure_config.yaml:1-180]()

### Sensor Node Configuration

Sensor nodes are configured using YAML files in the `fissure/Sensor_Node/Sensor_Node_Config/` directory. The main file is `default.yaml`, which contains settings such as:

- Basic information:
  ```yaml
  nickname: "Local Sensor Node"  # Change for remote nodes
  notes: "Default configuration"
  ```

- Network settings:
  ```yaml
  network_type: "tcp"  # tcp, meshtastic, or serial
  ip_address: "192.168.1.100"  # Remote node IP
  meshtastic_serial_port: "/dev/ttyUSB0"
  meshtastic_serial_baud_rate: 115200
  ```

- Location:
  ```yaml
  location: "42.3601,-71.0589"
  ```

- Autorun configuration:
  ```yaml
  autorun: false  # Set to true for autonomous operation
  autorun_delay_seconds: 5
  ```

For remote sensor nodes, you must edit this configuration file to set a unique nickname and provide the appropriate IP address or serial port.

Sources: [README.md:307-315]()

### Network Certificates

FISSURE uses ZeroMQ with certificates for secure communication between the Dashboard and sensor nodes. The certificates are generated during installation and stored in the `certificates` directory:

- Server (remote sensor node) needs:
  - `server.key_secret` (server's private key)
  - `client.key` (client's public key)

- Client (Dashboard) needs:
  - `client.key_secret` (client's private key)
  - `server.key` (server's public key)

If you manually set up certificates, ensure they match between client and server.

Sources: [README.md:316-321](), [Installer/installer:271-278]()

## Launching FISSURE

### Dashboard

To launch the FISSURE Dashboard:

```bash
fissure
```

This command:
1. Sets the PYTHONPATH to include the FISSURE directory
2. Changes to the FISSURE directory
3. Runs `python3 fissure/Dashboard/__main__.py`

The Dashboard is the central control interface for FISSURE, providing access to all functionality through a tabbed interface.

Sources: [Installer/installer:123-124](), [README.md:323-328]()

### Remote Sensor Nodes

To launch a remote sensor node:

```bash
fissure-sensor-node
```

This command:
1. Sets the PYTHONPATH to include the FISSURE directory
2. Changes to the FISSURE directory
3. Runs `python3 fissure/Sensor_Node/SensorNode.py`

Remote sensor nodes can be configured to run autonomously by setting `autorun: true` in their configuration file.

Sources: [Installer/installer:127-128](), [README.md:337-340]()

### Database Setup

FISSURE uses a PostgreSQL database for storing protocol information, attacks, and other data. The database is automatically launched when FISSURE starts. If the database is not running, FISSURE will attempt to start it.

The database configuration is stored in the `.env` file in the FISSURE root directory, which is created during installation from `example.env`.

Sources: [Installer/installer:223-254]()

## Troubleshooting

### Common Issues

If you encounter issues with FISSURE:

1. Verify that all required dependencies are installed
2. Check logs in the Log tab of the FISSURE Dashboard
3. Ensure hardware is properly connected and recognized

### Processes Management

If FISSURE freezes or hangs:

```bash
sudo ps -aux | grep fissure
sudo pkill python3
sudo kill -9 <PID of __main__.py>
```

### Updating FISSURE

To update FISSURE:

```bash
cd FISSURE
git pull
git submodule update --init
./install  # Run the installer again to update components
```

You can select only the components you want to update rather than reinstalling everything.

Sources: [README.md:330-335]()

## Windows 11 WSL2 Installation

FISSURE can be installed on Windows 11 using WSL2 (Windows Subsystem for Linux). Follow these steps:

1. Install WSL2 on Windows 11
2. Install a supported Linux distribution (Ubuntu recommended)
3. Follow the standard installation instructions for that Linux distribution
4. Be aware that direct hardware access may be limited in WSL2

To remove a WSL2 distribution:
```powershell
wsl --unregister <DistributionName>
```

Sources: [README.md:240]()

---

