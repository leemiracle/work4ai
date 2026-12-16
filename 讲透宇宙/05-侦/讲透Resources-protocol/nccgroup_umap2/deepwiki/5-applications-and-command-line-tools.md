<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 5 Applications and Command-line Tools · fetched 2026-11-16 -->

# Applications and Command-line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/vid_pid_db.py](data/vid_pid_db.py)
- [setup.py](setup.py)
- [umap2/apps/base.py](umap2/apps/base.py)
- [umap2/apps/list_classes.py](umap2/apps/list_classes.py)
- [umap2/dev/vendor_specific.py](umap2/dev/vendor_specific.py)

</details>



This page documents the command-line applications that serve as the primary interface for users to interact with the Umap2 USB host security assessment tool. These applications provide functionality for device emulation, host scanning, and fuzzing capabilities. For information about the core USB components used by these applications, see [Core USB Components](#2), and for details about fuzzing architecture, see [Fuzzing Architecture](#6).

## 1. Overview of Application Framework

All Umap2 applications are built on a common application framework defined in the `Umap2App` base class. This class provides functionality for command-line argument parsing, loading physical interfaces, initializing USB devices, and setting up logging.

```mermaid
classDiagram
    class Umap2App {
        +options: dict
        +umap_class_dict: dict
        +umap_classes: list
        +logger: Logger
        +__init__(docstring)
        +get_logger()
        +load_phy(phy_string)
        +load_device(dev_name, phy)
        +get_user_device_kwargs()
        +signal_setup_packet_received()
        +should_stop_phy()
        +usb_function_supported()
    }
    
    Umap2App <|-- Umap2EmulationApp
    Umap2App <|-- Umap2ScanApp
    Umap2App <|-- Umap2VSScanApp
    Umap2App <|-- Umap2FuzzApp
    Umap2App <|-- Umap2MakeStagesApp
    Umap2App <|-- Umap2ListClassesApp
    Umap2App <|-- Umap2DetectOsApp
    
    class Umap2EmulationApp {
        +emulate()
        +run()
    }
    
    class Umap2ScanApp {
        +scan()
        +run()
    }
    
    class Umap2VSScanApp {
        +scan_vid_pid()
        +run()
    }
    
    class Umap2FuzzApp {
        +fuzz()
        +run()
    }
```

Sources: [umap2/apps/base.py:16-146]()

The `Umap2App` class provides several key functionalities:

1. **Command-line argument parsing** using the `docopt` library
2. **Logging setup** with configurable verbosity levels
3. **Physical interface loading** for different types (Facedancer, Raspdancer, GadgetFS)
4. **USB device loading** from built-in device classes or custom implementations
5. **Handler methods** for USB events and control flow

## 2. Command-line Applications

Umap2 provides several command-line applications that are registered as entry points in the Python package:

```mermaid
graph TD
    User["User"] --> |"Command Line"| Tools

    subgraph "Command Line Tools"
        Tools["umap2 Tools"] --> emulate["umap2emulate"]
        Tools --> scan["umap2scan"]
        Tools --> vsscan["umap2vsscan"]
        Tools --> fuzz["umap2fuzz"]
        Tools --> stages["umap2stages"]
        Tools --> kitty["umap2kitty"]
        Tools --> list["umap2list"]
        Tools --> detect["umap2detect"]
    end

    subgraph "Applications"
        emulate --> EmulateApp["Umap2EmulationApp"]
        scan --> ScanApp["Umap2ScanApp"]
        vsscan --> VSScanApp["Umap2VSScanApp"]
        fuzz --> FuzzApp["Umap2FuzzApp"]
        stages --> StagesApp["Umap2MakeStagesApp"]
        kitty --> KittyApp["Kitty Fuzzer"]
        list --> ListApp["Umap2ListClassesApp"]
        detect --> DetectApp["Umap2DetectOsApp"]
    end

    subgraph "Core Components"
        EmulateApp --> USB[("USB Core")]
        ScanApp --> USB
        VSScanApp --> USB
        FuzzApp --> USB
        StagesApp --> USB
        KittyApp --> USB
    end
```

Sources: [setup.py:27-36](), [umap2/apps/base.py:16-146]()

The following table summarizes the command-line tools available in Umap2:

| Command | Purpose | Application Class |
|---------|---------|------------------|
| `umap2emulate` | Emulate a specific USB device | `Umap2EmulationApp` |
| `umap2scan` | Scan a host for supported USB device types | `Umap2ScanApp` |
| `umap2vsscan` | Scan for vendor-specific device support | `Umap2VSScanApp` |
| `umap2fuzz` | Perform fuzzing of USB hosts | `Umap2FuzzApp` |
| `umap2stages` | Generate fuzzing stages | `Umap2MakeStagesApp` |
| `umap2kitty` | Run the Kitty fuzzer with stages | N/A (uses Kitty framework) |
| `umap2list` | List supported device classes | `Umap2ListClassesApp` |
| `umap2detect` | Detect host operating system | `Umap2DetectOsApp` |

Sources: [setup.py:27-36]()

### 2.1 Device Emulation (`umap2emulate`)

The `umap2emulate` tool allows users to emulate a USB device and connect it to a host. It loads the specified device type and physical interface, then runs the device emulation.

Basic usage:
```
umap2emulate -P PHYSICAL_INTERFACE -C DEVICE_TYPE [options]
```

The tool supports emulating any of the device types defined in Umap2's device dictionary:

```python
self.umap_class_dict = {
    'audio': ('audio', 'Headset'),
    'billboard': ('billboard', 'A billboard, requires USB 2.1 and higher'),
    'cdc_acm': ('cdc_acm', 'Abstract Control Model device (like serial modem)'),
    'cdc_dl': ('cdc_dl', 'Direct Line Control device (like modem)'),
    'ftdi': ('ftdi', 'USB<->RS232 FTDI chip'),
    'hub': ('hub', 'USB hub'),
    'keyboard': ('keyboard', 'Keyboard'),
    'mass_storage': ('mass_storage', 'Disk on key'),
    'mtp': ('mtp', 'Android phone'),
    'printer': ('printer', 'Printer'),
    'smartcard': ('smartcard', 'USB<->smart card interface'),
}
```

Sources: [umap2/apps/base.py:23-35]()

### 2.2 Host Scanning (`umap2scan`)

The `umap2scan` tool tests which USB device types are supported by a host by emulating each device type in succession and observing the host's response.

Basic usage:
```
umap2scan -P PHYSICAL_INTERFACE [options]
```

The tool iterates through the supported device types, emulating each one briefly to determine if the host recognizes and supports it.

### 2.3 Vendor-Specific Scanning (`umap2vsscan`)

The `umap2vsscan` tool scans a host for support of vendor-specific USB devices by trying different Vendor ID (VID) and Product ID (PID) combinations.

Basic usage:
```
umap2vsscan -P PHYSICAL_INTERFACE [options]
```

The tool uses a vendor-specific USB device implementation to test different VID/PID combinations against the host. It helps identify which vendor-specific devices are recognized by the host's drivers.

Sources: [umap2/dev/vendor_specific.py:14-229]()

### 2.4 Listing Device Classes (`umap2list`)

The `umap2list` command lists all the USB device classes supported by Umap2. It's a simple utility to help users know which device types they can emulate.

Basic usage:
```
umap2list [-v]
```

The `-v` (verbose) option provides additional descriptions of each device type.

```mermaid
sequenceDiagram
    participant User
    participant Umap2ListClassesApp
    participant Umap2App
    
    User->>Umap2ListClassesApp: umap2list [-v]
    Umap2ListClassesApp->>Umap2App: Inherit from Umap2App
    Umap2ListClassesApp->>Umap2ListClassesApp: run()
    Umap2ListClassesApp->>Umap2App: Access umap_classes
    Umap2ListClassesApp->>User: Print device classes
```

Sources: [umap2/apps/list_classes.py:1-36]()

### 2.5 Other Applications

The remaining applications serve specific functions:

- **`umap2detect`**: Attempts to determine the operating system of the connected host based on its USB behavior.
- **`umap2fuzz`**: Performs fuzzing of USB hosts by sending manipulated USB descriptors and data.
- **`umap2stages`**: Generates stages files for use in fuzzing, defining the sequence of operations.
- **`umap2kitty`**: Runs the Kitty fuzzer framework with the generated stages to perform comprehensive fuzzing.

## 3. Application Integration

The applications integrate with the rest of the Umap2 framework through the base `Umap2App` class, which provides methods for loading and interacting with physical interfaces and USB devices.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Umap2App"]
    end
    
    subgraph "Core Components"
        USB["USB Core/Device Classes"]
        PHY["Physical Interfaces"]
    end
    
    App -->|"load_device()"| USB
    App -->|"load_phy()"| PHY
    
    USB -->|"uses"| PHY
    PHY -->|"communicates with"| Host["USB Host"]
    
    subgraph "Key Methods"
        Methods["Application Methods:
        - load_phy()
        - load_device()
        - signal_setup_packet_received()
        - usb_function_supported()"]
    end
```

Sources: [umap2/apps/base.py:59-100]()

### 3.1 Loading Physical Interfaces

The `load_phy()` method is responsible for loading the appropriate physical interface based on a string parameter:

```python
def load_phy(self, phy_string):
    self.logger.info('Loading physical interface: %s' % phy_string)
    phy_arr = phy_string.split(':')
    phy_type = phy_arr[0]
    if phy_type == 'fd':
        self.logger.debug('Physical interface is facedancer')
        dev_name = phy_arr[1]
        s = Serial(dev_name, 115200, parity=PARITY_NONE, timeout=2)
        phy = Max342xPhy(self, s)
        return phy
    elif phy_type == 'rd':
        try:
            from umap2.phy.raspdancer.raspdancer_phy import RaspdancerPhy
            self.logger.debug('Physical interface is raspdancer')
            phy = RaspdancerPhy(self)
            return phy
        except ImportError:
            raise Exception('Raspdancer support misses spi module and/or gpio module.')
    elif phy_type == 'gadgetfs':
        self.logger.debug('Physical interface is GadgetFs')
        phy = GadgetFsPhy(self)
        return phy
    raise Exception('Phy type not supported: %s' % phy_type)
```

Sources: [umap2/apps/base.py:59-82]()

### 3.2 Loading USB Devices

The `load_device()` method loads a USB device implementation, either from the built-in device classes or from a custom file:

```python
def load_device(self, dev_name, phy):
    if dev_name in self.umap_classes:
        self.logger.info('Loading USB device %s' % dev_name)
        module_name = self.umap_class_dict[dev_name][0]
        module = importlib.import_module('umap2.dev.%s' % module_name)
    else:
        self.logger.info('Loading custom USB device from file: %s' % dev_name)
        dirpath, filename = os.path.split(dev_name)
        modulename = filename[:-3]
        if dirpath in sys.path:
            sys.path.remove(dirpath)
        sys.path.insert(0, dirpath)
        module = __import__(modulename, globals(), locals(), [], -1)
    usb_device = module.usb_device
    kwargs = self.get_user_device_kwargs()
    dev = usb_device(self, phy, **kwargs)
    return dev
```

Sources: [umap2/apps/base.py:84-100]()

### 3.3 Callback Mechanism

The `Umap2App` class includes callback methods that are called by the USB device implementations:

- `signal_setup_packet_received()`: Called when a setup packet is received from the host
- `usb_function_supported()`: Called when a USB device determines that it is supported by the host

These callbacks allow applications to react to events happening at the USB device level, such as determining whether a device is supported by the host during scanning.

Sources: [umap2/apps/base.py:120-146]()

## 4. Conclusion

The Umap2 command-line applications provide a user-friendly interface to the powerful USB emulation and testing capabilities of the framework. By building on a common base class, the applications maintain consistency while addressing specific use cases such as device emulation, host scanning, and fuzzing.

The applications serve as the bridge between the user and the core components of Umap2, making it accessible for security researchers and USB developers to test and evaluate USB host implementations.

---

