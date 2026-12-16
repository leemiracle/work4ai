<!-- source: DeepWiki mcp.deepwiki.com · repo nccgroup/umap2 · page 3 Device Implementations · fetched 2026-11-16 -->

# Device Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [umap2/dev/cdc.py](umap2/dev/cdc.py)
- [umap2/dev/cdc_acm.py](umap2/dev/cdc_acm.py)
- [umap2/dev/cdc_dl.py](umap2/dev/cdc_dl.py)
- [umap2/dev/keyboard.py](umap2/dev/keyboard.py)
- [umap2/dev/mass_storage.py](umap2/dev/mass_storage.py)
- [umap2/dev/mtp.py](umap2/dev/mtp.py)

</details>



This document provides an overview of the various USB device types implemented in Umap2. It covers the device class hierarchy, implementation patterns, and details of each supported device type. For information about the core USB components that these devices build upon, see [Core USB Components](#2), and for details on using these device implementations with physical hardware, see [Physical Layer Implementations](#4).

## Device Implementation Overview

Umap2 contains implementations of various USB device classes, allowing it to emulate a wide range of USB devices for security testing. All device implementations are Python classes that inherit from the base `USBDevice` class and implement device-specific behavior according to USB specifications.

```mermaid
graph TD
    USBDevice["USBDevice"]
    CDCDevice["USBCDCDevice (CDC)"]
    CDCACMDevice["USBCdcAcmDevice"]
    CDCDLDevice["USBCdcDlDevice"]
    MassStorageDevice["USBMassStorageDevice"]
    KeyboardDevice["USBKeyboardDevice"]
    MtpDevice["USBMtpDevice"]

    USBDevice --> CDCDevice
    USBDevice --> MassStorageDevice
    USBDevice --> KeyboardDevice
    USBDevice --> MtpDevice
    CDCDevice --> CDCACMDevice
    CDCDevice --> CDCDLDevice

    class USBDevice,CDCDevice,MassStorageDevice,KeyboardDevice,MtpDevice important;
```

**Diagram: Device Implementation Inheritance Hierarchy**

Sources: [umap2/dev/cdc.py](), [umap2/dev/mass_storage.py](), [umap2/dev/keyboard.py](), [umap2/dev/cdc_acm.py](), [umap2/dev/mtp.py](), [umap2/dev/cdc_dl.py]()

## Common Implementation Pattern

All device implementations in Umap2 follow a similar pattern:

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
        +connect()
        +disconnect()
        +run()
    }
    
    class SpecificDeviceImplementation {
        +device_class
        +device_subclass
        +device_protocol
        +__init__(app, phy, vid, pid, etc)
    }
    
    class DeviceSpecificInterface {
        +interface_class
        +interface_subclass
        +interface_protocol
        +handle_data_available()
    }
    
    class DeviceSpecificClass {
        +setup_local_handlers()
        +handle_specific_requests()
    }
    
    USBDevice <|-- SpecificDeviceImplementation
    SpecificDeviceImplementation *-- DeviceSpecificInterface
    DeviceSpecificInterface *-- DeviceSpecificClass
```

**Diagram: Typical Device Implementation Structure**

Sources: [umap2/dev/cdc.py:350-419](), [umap2/dev/mass_storage.py:510-559](), [umap2/dev/keyboard.py:192-221]()

Each device implementation consists of:

1. A device class (inherits from `USBDevice`)
2. One or more interfaces (inherit from `USBInterface`)
3. Device-specific class handlers (inherit from `USBClass`)
4. Endpoints for data transfer (instances of `USBEndpoint`)

## Available Device Implementations

### Communication Device Class (CDC)

The CDC implementation provides a base for various communications devices. It implements the USB CDC specification and provides specialized subclasses.

#### CDC Base Class

The base CDC implementation in [umap2/dev/cdc.py]() provides:

- Implementation of CDC class-specific requests
- Support for functional descriptors
- A common framework for CDC subclasses

```python
# Key characteristics of CDC base class
class USBCDCDevice(USBDevice):
    name = 'CDCDevice'
    bControlInterface = 0
    bDataInterface = 1
    bControlSubclass = CommunicationClassSubclassCodes.Reserved
    bDataSubclass = 0
    bControlProtocol = CommunicationClassProtocolCodes.NoClassSpecificProtocolRequired
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc.py:351-366]()

#### CDC Abstract Control Model (ACM)

The CDC ACM implementation in [umap2/dev/cdc_acm.py]() extends the base CDC device to provide:

- AT command support
- Abstract control model functionality
- Standard ACM interfaces and endpoints

```python
# Key characteristics of CDC ACM device
class USBCdcAcmDevice(USBCDCDevice):
    name = 'CDC ACM Device'
    bControlSubclass = CommunicationClassSubclassCodes.AbstractControlModel
    bControlProtocol = CommunicationClassProtocolCodes.AtCommands_v250
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc_acm.py:19-26]()

#### CDC Direct Line (DL)

The CDC DL implementation in [umap2/dev/cdc_dl.py]() provides:

- Direct Line control model functionality
- Similar structure to ACM but with different subclass code

```python
# Key characteristics of CDC DL device
class USBCdcDlDevice(USBCDCDevice):
    name = 'CDC DL Device'
    bControlSubclass = CommunicationClassSubclassCodes.DirectLineControlModel
    bControlProtocol = CommunicationClassProtocolCodes.AtCommands_v250
    bDataProtocol = DataInterfaceClassProtocolCodes.NoClassSpecificProtocolRequired
```

Sources: [umap2/dev/cdc_dl.py:18-25]()

### Mass Storage

The Mass Storage implementation in [umap2/dev/mass_storage.py]() emulates USB flash drives and other storage devices.

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
    }
    
    class USBMassStorageDevice {
        +disk_image
        +scsi_device
        +disconnect()
        +handle_set_address_request()
    }
    
    class USBMassStorageInterface {
        +handle_buffer_available()
        +handle_data_available()
    }
    
    class USBMassStorageClass {
        +handle_bulk_only_mass_storage_reset()
        +handle_get_max_lun()
    }
    
    class ScsiDevice {
        +handle_inquiry()
        +handle_read_10()
        +handle_write_10()
        +handle_data()
    }
    
    class DiskImage {
        +get_sector_count()
        +get_sector_data()
        +put_sector_data()
    }
    
    USBDevice <|-- USBMassStorageDevice
    USBMassStorageDevice *-- USBMassStorageInterface
    USBMassStorageInterface *-- USBMassStorageClass
    USBMassStorageDevice *-- ScsiDevice
    ScsiDevice *-- DiskImage
```

**Diagram: Mass Storage Device Implementation Structure**

Key features:

- Implements the USB Mass Storage class specification
- Supports basic SCSI commands for disk operations
- Uses a disk image file to provide storage content
- Handles read and write operations to the emulated disk

Sources: [umap2/dev/mass_storage.py:510-559](), [umap2/dev/mass_storage.py:72-92](), [umap2/dev/mass_storage.py:142-430]()

### Human Interface Device (HID) - Keyboard

The Keyboard implementation in [umap2/dev/keyboard.py]() emulates a USB keyboard device.

```mermaid
classDiagram
    class USBDevice {
        +configurations
        +handle_request()
    }
    
    class USBKeyboardDevice {
        +manufacturer_string
        +product_string
        +serial_number_string
    }
    
    class USBKeyboardInterface {
        +handle_buffer_available()
        +get_hid_descriptor()
        +get_report_descriptor()
        +type_letter()
    }
    
    class USBKeyboardClass {
        +handle_get_report()
        +handle_get_idle()
        +handle_set_report()
        +handle_set_idle()
    }
    
    USBDevice <|-- USBKeyboardDevice
    USBKeyboardDevice *-- USBKeyboardInterface
    USBKeyboardInterface *-- USBKeyboardClass
```

**Diagram: Keyboard Device Implementation Structure**

Key features:

- Implements USB HID keyboard device
- Provides HID report and descriptor handling
- Can emulate key presses
- Handles keyboard-specific requests

Sources: [umap2/dev/keyboard.py:192-221](), [umap2/dev/keyboard.py:54-190](), [umap2/dev/keyboard.py:25-51]()

### Media Transfer Protocol (MTP)

The MTP implementation in [umap2/dev/mtp.py]() emulates a device that supports the Media Transfer Protocol.

Key features:

- Emulates an MTP device (commonly used in smartphones and cameras)
- Requires the external pymtpdevice library
- Supports Microsoft OS descriptors for improved Windows compatibility
- Provides file system access through MTP protocol

```python
# Key characteristics of MTP device
class USBMtpDevice(USBDevice):
    name = 'MtpDevice'
    
    # Default properties for Samsung Galaxy Nexus
    def __init__(self, app, phy, vid=0x4e8, pid=0x685c, rev=0x0002, **kwargs):
        # ... configuration details ...
```

Sources: [umap2/dev/mtp.py:160-192]()

## Device Configuration Pattern

All device implementations follow a similar pattern for configuration:

| Configuration Component | Description | Example |
|-------------------------|-------------|---------|
| Device Class | Specifies the USB device class (e.g., CDC, HID) | `device_class=USBClass.HID` |
| Device Identification | VID, PID, and revision | `vendor_id=0x2548, product_id=0x1001, device_rev=0x0010` |
| Device Information | Manufacturer, product, and serial strings | `manufacturer_string='UMAP2 NetSolutions'` |
| Configurations | List of USB configurations | `configurations=[USBConfiguration(...)]` |
| Interfaces | Device-specific interfaces | `interfaces=[USBInterface(...)]` |
| Endpoints | Data transfer endpoints | `endpoints=[USBEndpoint(...)]` |
| Class Handlers | Handlers for class-specific requests | `usb_class=USBKeyboardClass(...)` |

Sources: [umap2/dev/cdc.py:375-415](), [umap2/dev/mass_storage.py:521-545](), [umap2/dev/keyboard.py:196-220]()

## Extending Device Implementations

To create a new device implementation in Umap2, follow these steps:

1. Create a new Python file in the `umap2/dev/` directory
2. Define a device class that inherits from `USBDevice`
3. Implement device-specific interfaces, endpoints, and request handlers
4. Define a `usb_device` variable at the module level pointing to your device class

```python
# Minimal example of a new device implementation
class MyCustomUSBDevice(USBDevice):
    name = 'MyCustomDevice'
    
    def __init__(self, app, phy, vid=0xVVVV, pid=0xPPPP, rev=0xRRRR, **kwargs):
        # Define interfaces, endpoints, etc.
        super(MyCustomUSBDevice, self).__init__(
            app=app,
            phy=phy,
            device_class=USBClass.YourDeviceClass,
            device_subclass=0,
            protocol_rel_num=0,
            max_packet_size_ep0=64,
            vendor_id=vid,
            product_id=pid,
            device_rev=rev,
            manufacturer_string='Manufacturer',
            product_string='Product',
            serial_number_string='Serial',
            configurations=[
                # Your configurations
            ],
        )

# Export the device implementation
usb_device = MyCustomUSBDevice
```

For more complex devices, study the existing implementations as examples:

- For communication devices: [umap2/dev/cdc.py](), [umap2/dev/cdc_acm.py]()
- For storage devices: [umap2/dev/mass_storage.py]()
- For HID devices: [umap2/dev/keyboard.py]()

## Device Implementation Summary

The following table summarizes the main device implementations available in Umap2:

| Device Type | Class | File | Primary Purpose |
|-------------|-------|------|----------------|
| CDC Base | Communication | [umap2/dev/cdc.py]() | Base class for communication devices |
| CDC ACM | Communication | [umap2/dev/cdc_acm.py]() | Abstract Control Model device |
| CDC DL | Communication | [umap2/dev/cdc_dl.py]() | Direct Line control device |
| Mass Storage | Storage | [umap2/dev/mass_storage.py]() | USB flash drive emulation |
| Keyboard | HID | [umap2/dev/keyboard.py]() | USB keyboard emulation |
| MTP | Vendor Specific | [umap2/dev/mtp.py]() | Media Transfer Protocol device |

For detailed information about specific device implementations, see their respective wiki pages:
- [CDC Devices](#3.1)
- [Mass Storage and MTP Devices](#3.2)
- [HID Devices](#3.3)
- [Other Device Types](#3.5)

---

