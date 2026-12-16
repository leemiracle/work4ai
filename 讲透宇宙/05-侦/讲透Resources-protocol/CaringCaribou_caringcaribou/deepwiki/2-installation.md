<!-- source: DeepWiki mcp.deepwiki.com · repo CaringCaribou/caringcaribou · page 2 Installation · fetched 2026-11-16 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/howtoinstall.md](documentation/howtoinstall.md)

</details>



This document provides instructions for installing and configuring Caring Caribou, an automotive security testing tool for CAN bus networks. It covers the required dependencies, operating system preparation, and configuration of the CAN interface necessary to use the tool.

For troubleshooting installation issues, see the [Troubleshooting](#2.1) page.

## Installation Methods

There are two primary methods to install Caring Caribou:

```mermaid
graph TD
    A["Caring Caribou Installation"] --> B["Method 1: setup.py Install"]
    A --> C["Method 2: Manual Installation"]
    
    B --> D["Installs:<br>- caringcaribou package<br>- python-can dependency"]
    
    C --> E["1. CAN Interface Setup"]
    C --> F["2. Python-Can Installation"]
    C --> G["3. Python-Can Configuration"]
```

*Diagram: Caring Caribou Installation Methods Overview*

Sources: [documentation/howtoinstall.md:3-6]()

## Installing with setup.py

The most straightforward installation method uses the provided setup script:

1. Clone the repository or download the source code
2. Navigate to the root directory of Caring Caribou
3. Run the following command:

```
python setup.py install
```

This installs Caring Caribou and its dependencies (including python-can). After installation, you still need to configure your CAN interface as described in the Configuration section below.

Sources: [documentation/howtoinstall.md:3-6]()

## Manual Installation

### Linux Installation

Setting up Caring Caribou on Linux involves configuring the USB-to-CAN device and installing Python-Can.

#### USB-to-CAN Setup

```mermaid
graph TD
    A["USB-to-CAN Setup Process"] --> B["1. Install Linux<br>with kernel ≥ 3.4"]
    B --> C["2. Connect USB-to-CAN<br>device to computer"]
    C --> D["3. Load CAN module<br>sudo modprobe can"]
    D --> E["4. Configure CAN interface<br>sudo ip link set can0 up type can bitrate 500000"]
    E --> F["5. can0 becomes available<br>as network interface"]
```

*Diagram: USB-to-CAN Device Setup Workflow*

Follow these steps to set up the USB-to-CAN interface:

1. Ensure you have a Linux distribution with kernel version 3.4 or newer (e.g., Ubuntu)
2. Connect your USB-to-CAN device to a USB port (PEAK PCAN-USB is recommended)
3. Load the CAN kernel module (required after each reboot):
   ```
   sudo modprobe can
   ```
4. Set up the CAN device (required after each reboot):
   ```
   sudo ip link set can0 up type can bitrate 500000
   ```
   **Note:** The bitrate may differ between CAN buses. Adjust accordingly based on your vehicle's specifications.
5. The CAN interface `can0` should now appear as a normal network interface

Sources: [documentation/howtoinstall.md:8-26]()

#### Installing Python-Can

```mermaid
graph TD
    A["Python-Can Installation"] --> B["1. Install pip<br>package manager"]
    B --> C["2. Install python-can<br>pip install python-can"]
    C --> D["3. Verify installation<br>import can in Python console"]
```

*Diagram: Python-Can Installation Process*

To install and verify Python-Can:

1. Install pip (Python package manager) if not already available
2. Install Python-Can by running:
   ```
   pip install python-can
   ```
3. Verify the installation by running Python and importing the can module:
   ```python
   $ python
   >>> import can
   >>> 
   ```
   If no error occurs, the installation is successful.

Sources: [documentation/howtoinstall.md:28-42]()

### Windows Installation

For Windows, the recommended approach is to use a virtual machine with Linux:

1. Install a VM hypervisor such as VMware Player or VirtualBox
2. Create a Linux virtual machine
3. Follow the Linux installation steps outlined above

Direct Windows installation is not officially supported in the documentation.

Sources: [documentation/howtoinstall.md:59-61]()

## Configuration

After installation, you need to configure Python-Can to use your CAN interface:

1. Create or edit the Python-Can configuration file at `~/.canrc`
2. Add the following content to specify the socketcan interface:
   ```
   [default]
   interface = socketcan
   channel = can0
   ```

This configuration tells Python-Can to use the socketcan driver with the can0 interface, which will be used by all Caring Caribou modules.

Sources: [documentation/howtoinstall.md:44-51]()

## Installation Verification

To verify that Caring Caribou is correctly installed and configured, run:

```
caringcaribou dump
```

If CAN packets are displayed, the installation was successful and your system is properly communicating with the CAN bus.

Sources: [documentation/howtoinstall.md:52-57]()

## System Integration Architecture

The following diagram illustrates how the installed components integrate with the Caring Caribou system architecture:

```mermaid
graph TD
    User([User]) --> CC["caringcaribou.py<br>(Main Entry Point)"]
    CC --> ML["ModuleLoader"]
    ML --> Modules["UDS/DoIP/XCP/Fuzzer/etc.<br>(Tool Modules)"]
    
    Modules --> CA["can_actions.py<br>(CAN Abstraction)"]
    CA --> PC["python-can Library<br>(import can)"]
    PC --> SI["SocketCAN Interface<br>(~/.canrc: interface=socketcan,<br>channel=can0)"]
    SI --> LK["Linux Kernel CAN<br>(modprobe can)"]
    LK --> HW["USB-to-CAN Hardware<br>(e.g., PEAK PCAN-USB)"]
    HW --> VCB["Vehicle CAN Bus"]
```

*Diagram: Caring Caribou System Integration Architecture*

This installation establishes a complete communication path from the Caring Caribou application to the vehicle's CAN bus. The diagram shows how the installed components relate to the codebase structure:

1. User interacts with `caringcaribou.py` (main script)
2. The ModuleLoader dynamically loads the requested module
3. Modules use `can_actions.py` for standardized CAN communication
4. `can_actions.py` uses the Python-Can library we installed
5. Python-Can uses the SocketCAN interface configured in `~/.canrc`
6. SocketCAN communicates with the Linux kernel CAN drivers
7. The kernel drivers communicate with the hardware device
8. The hardware device connects to the vehicle's CAN bus

Sources: [documentation/howtoinstall.md]()

---

