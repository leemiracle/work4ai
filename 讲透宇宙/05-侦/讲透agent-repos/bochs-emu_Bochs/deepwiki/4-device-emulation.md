<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 4 Device Emulation · fetched 2026-11-19 -->

## IRQ Handling System

Devices in Bochs can generate interrupts to signal the CPU. The IRQ handling system routes these interrupts through the PIC (Programmable Interrupt Controller) to the CPU.

### IRQ Registration and Routing

```mermaid
graph TD
    subgraph "IRQ Handling System"
        Device["Device<br>(e.g., keyboard, serial)"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PIC["PIC<br>(bx_pic_c)"]
        CPU["CPU"]
        
        Device -->|"1. DEV_register_irq(irq, name)"| DeviceManager
        Device -->|"2. DEV_pic_raise_irq(irq)"| PIC
        PIC -->|"3. Generate interrupt"| CPU
        Device -->|"4. DEV_pic_lower_irq(irq)"| PIC
    end
```

The IRQ handling process involves:
1. Devices register their IRQs with `DEV_register_irq()`
2. When a device needs to signal an interrupt, it calls `DEV_pic_raise_irq()`
3. The PIC processes the interrupt and signals the CPU if appropriate
4. When the interrupt is handled, the device calls `DEV_pic_lower_irq()`

Example from the keyboard controller:
```c
DEV_register_irq(1, "8042 Keyboard controller");
DEV_register_irq(12, "8042 Keyboard controller (PS/2 mouse)");
```

Sources: [bochs/iodev/devices.cc:649-685](), [bochs/iodev/keyboard.cc:111-112](), [bochs/plugin.h:207-211]()
# Device Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/extplugin.h](bochs/extplugin.h)
- [bochs/iodev/devices.cc](bochs/iodev/devices.cc)
- [bochs/iodev/iodev.h](bochs/iodev/iodev.h)
- [bochs/iodev/keyboard.cc](bochs/iodev/keyboard.cc)
- [bochs/iodev/keyboard.h](bochs/iodev/keyboard.h)
- [bochs/plugin.cc](bochs/plugin.cc)
- [bochs/plugin.h](bochs/plugin.h)

</details>



This page provides an overview of the device emulation subsystem in Bochs. Device emulation is a core component that implements virtual hardware devices like keyboards, disk controllers, video cards, and networking adapters. For information about CPU emulation, see [CPU Emulation](2), and for information about specific devices such as VGA emulation, see [Display and Graphics](4.2).

## Device Emulation Architecture

The device emulation in Bochs is built around a plugin architecture, allowing devices to be loaded dynamically. At its core is a central device manager (`bx_devices_c`) that coordinates all device instances and handles I/O operations between the emulated CPU and devices.

```mermaid
graph TD
    subgraph "Device Emulation Architecture"
        DevManager["Device Manager<br>(bx_devices_c)"]
        DevModel["Device Model Base Class<br>(bx_devmodel_c)"]
        Plugins["Plugin System"]
        IOHandlers["I/O Handlers"]
        
        DevManager --> |"manages"| DeviceInstances
        DevModel --> |"inherited by"| DeviceInstances
        Plugins --> |"loads"| DeviceInstances
        DeviceInstances --> |"register"| IOHandlers
        CPU --> |"I/O operations"| IOHandlers
        IOHandlers --> |"dispatch to"| DeviceInstances
    end
    
    subgraph "Device Instances"
        CoreDevices["Core Devices<br>(PIC, PIT, CMOS, etc.)"]
        StorageDevices["Storage Devices<br>(Floppy, HDD, CD-ROM)"]
        InputDevices["Input Devices<br>(Keyboard, Mouse)"]
        VideoDevices["Video Devices<br>(VGA, Cirrus, Voodoo)"]
        NetworkDevices["Network Devices<br>(NE2K, E1000)"]
        AudioDevices["Audio Devices<br>(SB16, ES1370)"]
        USBDevices["USB Controllers<br>(UHCI, OHCI, EHCI, xHCI)"]
        PCISystem["PCI Subsystem"]
    end
```

Sources: [bochs/iodev/iodev.h:85-99](), [bochs/iodev/devices.cc:54-89]()

### Device Manager

The device manager (`bx_devices_c`) is the central coordinator for all device emulation in Bochs. It manages device initialization, I/O handlers, and IRQ routing. All device instances register their I/O handlers with the device manager.

Key responsibilities of the device manager:
- Initializing all devices during system startup
- Registering I/O port handlers for devices
- Routing IRQs between devices and the CPU
- Managing removable devices (keyboard, mouse)
- Handling timer events for devices

```mermaid
graph TD
    subgraph "Device Manager Components"
        bx_devices["bx_devices_c<br>(Main Device Manager)"]
        io_handlers["I/O Port Handlers<br>read_port_to_handler[]/write_port_to_handler[]"]
        irq_routing["IRQ Routing<br>irq_handler_name[]"]
        timers["Device Timers<br>timer_handle"]
        removable["Removable Devices<br>bx_keyboard[]/bx_mouse[]"]
        
        bx_devices --> io_handlers
        bx_devices --> irq_routing
        bx_devices --> timers
        bx_devices --> removable
        bx_devices --> device_plugins
    end
    
    subgraph "Device Plugins"
        device_plugins["Devices Implemented as Plugins"]
        core_devices["Core Devices<br>PLUGTYPE_CORE"]
        standard_devices["Standard Devices<br>PLUGTYPE_STANDARD"]
        optional_devices["Optional Devices<br>PLUGTYPE_OPTIONAL"]
        
        device_plugins --> core_devices
        device_plugins --> standard_devices
        device_plugins --> optional_devices
    end
```

Sources: [bochs/iodev/devices.cc:54-89](), [bochs/iodev/devices.cc:116-182](), [bochs/iodev/iodev.h:383-623]()

### Device Model Base Class

All device models in Bochs inherit from the `bx_devmodel_c` base class, which defines a common interface for all devices. This base class includes virtual methods for initialization, reset, and state management.

```mermaid
classDiagram
    class bx_devmodel_c {
        +init() void
        +reset(unsigned type) void
        +register_state() void
        +after_restore_state() void
        +debug_dump(int argc, char **argv) void
    }
    
    class bx_pci_device_c {
        +pci_read_handler(Bit8u address, unsigned io_len) Bit32u
        +pci_write_handler(Bit8u address, Bit32u value, unsigned io_len) void
        +pci_bar_change_notify() void
        +init_pci_conf(Bit16u vid, Bit16u did, Bit8u rev, Bit32u classc, Bit8u headt, Bit8u intpin) void
        +init_bar_io(Bit8u num, Bit16u size, bx_read_handler_t rh, bx_write_handler_t wh, const Bit8u *mask) void
        +init_bar_mem(Bit8u num, Bit32u size, memory_handler_t rh, memory_handler_t wh) void
    }
    
    class bx_keyb_c {
        +gen_scancode(Bit32u key) void
        +get_elements() Bit8u
        +mouse_motion(int delta_x, int delta_y, int delta_z, unsigned button_state, bool absxy) void
    }
    
    bx_devmodel_c <|-- bx_pci_device_c
    bx_devmodel_c <|-- bx_keyb_c
    bx_devmodel_c <|-- bx_vga_c
    bx_devmodel_c <|-- bx_hard_drive_c
    bx_pci_device_c <|-- bx_pci_ide_c
    bx_pci_device_c <|-- bx_acpi_ctrl_c
```

Sources: [bochs/iodev/iodev.h:85-99](), [bochs/iodev/iodev.h:157-191](), [bochs/iodev/keyboard.h:40-197]()

## Plugin System for Devices

Bochs uses a flexible plugin system for device emulation, allowing devices to be loaded dynamically. This modular approach makes it easier to maintain and extend the system with new device implementations.

### Plugin Types

The plugin system categorizes plugins into several types:

| Plugin Type | Constant | Description | Examples |
|-------------|----------|-------------|----------|
| CORE | PLUGTYPE_CORE | Essential components | cmos, dma, pic, pit |
| VGA | PLUGTYPE_VGA | Video adapters | vga, svga_cirrus, voodoo |
| STANDARD | PLUGTYPE_STANDARD | Standard devices | floppy, harddrv, keyboard |
| OPTIONAL | PLUGTYPE_OPTIONAL | Optional add-ons | sb16, ne2k, usb_ohci |
| GUI | PLUGTYPE_GUI | User interfaces | sdl, win32, x |
| SOUND | PLUGTYPE_SND | Audio backends | alsa, oss, win |
| NETWORK | PLUGTYPE_NET | Network backends | tuntap, vnet, slirp |
| USB | PLUGTYPE_USB | USB device models | usb_hid, usb_msd, usb_hub |
| IMAGE | PLUGTYPE_IMG | Disk image formats | vmware3, vpc, vbox |

### Plugin Registration and Loading

Devices register themselves with the system using the `PLUGIN_ENTRY_FOR_MODULE` macro, which defines an entry point for the plugin. The plugin is then loaded by the plugin system using functions like `PLUG_load_plugin()`.

```mermaid
sequenceDiagram
    participant Core as "Bochs Core"
    participant Plugin as "Plugin System"
    participant Device as "Device Plugin"
    
    Core->>Plugin: plugin_startup()
    Core->>Plugin: PLUG_load_plugin(name, type)
    Plugin->>Device: plugin_entry(plugin, type, PLUGIN_INIT)
    Device->>Core: BX_REGISTER_DEVICE_DEVMODEL(plugin, type, device, name)
    Device->>Core: DEV_register_ioread_handler()/DEV_register_iowrite_handler()
```

The plugin entry function handles different modes:
- `PLUGIN_PROBE` - Returns the plugin type
- `PLUGIN_INIT` - Initializes the plugin
- `PLUGIN_FINI` - Cleans up when unloading
- `PLUGIN_FLAGS` - Returns plugin flags

Sources: [bochs/plugin.h:30-40](), [bochs/plugin.h:59-78](), [bochs/plugin.cc:370-431](), [bochs/iodev/keyboard.cc:59-72]()

## I/O Handling Mechanism

Devices in Bochs register I/O handlers to respond to port I/O operations from the emulated CPU. The device manager maintains tables of read and write handlers for each I/O port address.

### I/O Handler Registration

```mermaid
graph TD
    subgraph "I/O Handler Registration"
        Device["Device Object"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PortHandlers["Port Handler Tables<br>read_port_to_handler[]/write_port_to_handler[]"]
        CPU["Emulated CPU"]
        
        Device -->|"DEV_register_ioread_handler()"| DeviceManager
        Device -->|"DEV_register_iowrite_handler()"| DeviceManager
        DeviceManager -->|"maps handler to"| PortHandlers
        CPU -->|"inp() - IN instruction"| PortHandlers
        CPU -->|"outp() - OUT instruction"| PortHandlers
        PortHandlers -->|"calls handler function"| Device
    end
```

Each device registers its I/O handlers using functions like:
- `DEV_register_ioread_handler` - For port read operations
- `DEV_register_iowrite_handler` - For port write operations
- `DEV_register_ioread_handler_range` - For a range of read ports
- `DEV_register_iowrite_handler_range` - For a range of write ports

These functions map specific I/O ports to handler functions in the device class. The handler registration system supports:
- Individual port registration
- Port ranges
- Default handlers for unmapped ports
- Handler masks for partial port access (byte, word, dword)

Sources: [bochs/iodev/devices.cc:687-964](), [bochs/plugin.h:97-106](), [bochs/iodev/devices.cc:1083-1131]()

## Standard Device Models

Bochs includes a wide range of standard device models that emulate the hardware components of a typical PC. These devices work together to provide a complete system emulation.

### Core System Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| PIC | pic | bx_pic_c | Programmable Interrupt Controller (8259A) |
| PIT | pit | bx_pit_c | Programmable Interval Timer (8254) |
| CMOS/RTC | cmos | bx_cmos_c | CMOS RAM and Real-Time Clock |
| DMA | dma | bx_dma_c | Direct Memory Access Controller (8237A) |
| PCI | pci | bx_pci_bridge_c | PCI Host Bridge |
| PCI-ISA | pci2isa | bx_pci2isa_c | PCI to ISA Bridge (PIIX) |
| ACPI | acpi | bx_acpi_ctrl_c | Advanced Configuration and Power Interface |
| IOAPIC | ioapic | bx_ioapic_c | I/O Advanced Programmable Interrupt Controller |

### Input/Output Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| Keyboard | keyboard | bx_keyb_c | AT/PS2 Keyboard Controller |
| Mouse | busmouse | bx_busm_c | PS/2 Mouse (integrated in keyboard controller) |
| Serial | serial | bx_serial_c | Serial Port (16550A UART) |
| Parallel | parallel | bx_parallel_c | Parallel Port |
| Speaker | speaker | bx_speaker_c | PC Speaker |
| Gameport | gameport | bx_gameport_c | Game Controller Port |

### Storage Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| Floppy | floppy | bx_floppy_c | Floppy Disk Controller |
| IDE/ATA | harddrv | bx_hard_drive_c | IDE Hard Disk Controller |
| PCI IDE | pci_ide | bx_pci_ide_c | PCI IDE Controller |
| CDROM | - | - | CD-ROM Drive (via IDE/ATAPI) |

### Video Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| VGA | vga | bx_vga_c | Standard VGA Adapter |
| Cirrus | svga_cirrus | bx_svga_cirrus_c | Cirrus Logic SVGA |
| Voodoo | voodoo | bx_voodoo_c | 3dfx Voodoo Graphics |

### Network Devices

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| NE2000 | ne2k | bx_ne2k_c | NE2000 Network Card |
| E1000 | e1000 | bx_e1000_c | Intel E1000 Gigabit Ethernet |
| PCIPNIC | pcipnic | bx_pcipnic_c | PCI Pseudo NIC |

### USB System

| Device | Plugin Name | Class Name | Description |
|--------|-------------|------------|-------------|
| UHCI | usb_uhci | bx_usb_uhci_c | USB 1.1 UHCI Controller |
| OHCI | usb_ohci | bx_usb_ohci_c | USB 1.1 OHCI Controller |
| EHCI | usb_ehci | bx_usb_ehci_c | USB 2.0 EHCI Controller |
| xHCI | usb_xhci | bx_usb_xhci_c | USB 3.0 xHCI Controller |

Sources: [bochs/plugin.h:43-78](), [bochs/iodev/devices.cc:250-277](), [bochs/iodev/devices.cc:396-396]()

## Device Initialization Process

The initialization of devices in Bochs follows a specific sequence to ensure proper setup of the emulated hardware.

```mermaid
sequenceDiagram
    participant CPU as "CPU/Memory"
    participant DM as "Device Manager"
    participant Core as "Core Devices"
    participant PCI as "PCI System"
    participant Optional as "Optional Devices"
    
    CPU->>DM: bx_devices_c::init(BX_MEM_C *mem)
    DM->>DM: Register default I/O handlers
    DM->>DM: Initialize keyboard/mouse structures
    DM->>DM: bx_virt_timer.init() / bx_slowdown_timer.init()
    
    alt PCI Enabled
        DM->>PCI: Check PCI chipset type (i430FX/i440FX/i440BX)
        DM->>PCI: Process PCI advanced options
        DM->>PCI: PLUG_load_plugin(pci, PLUGTYPE_CORE)
        DM->>PCI: PLUG_load_plugin(pci2isa, PLUGTYPE_CORE)
        opt ACPI Enabled
            DM->>PCI: PLUG_load_plugin(acpi, PLUGTYPE_STANDARD)
        end
        opt HPET Enabled
            DM->>PCI: PLUG_load_plugin(hpet, PLUGTYPE_STANDARD)
        end
    end
    
    DM->>Core: PLUG_load_plugin(cmos, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(dma, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(pic, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(pit, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(floppy, PLUGTYPE_CORE)
    DM->>Core: PLUG_load_plugin(vga, PLUGTYPE_VGA)
    
    opt APIC Enabled
        DM->>Core: PLUG_load_plugin(ioapic, PLUGTYPE_STANDARD)
    end
    
    DM->>Core: PLUG_load_plugin(keyboard, PLUGTYPE_STANDARD)
    
    opt Hard Drive Enabled
        DM->>Optional: PLUG_load_plugin(harddrv, PLUGTYPE_STANDARD)
    end
    
    DM->>DM: Register system control port (0x92)
    DM->>DM: Setup CMOS memory size values
    DM->>DM: bx_init_plugins() - Call init() on all devices
    DM->>DM: DEV_cmos_checksum() - Compute CMOS checksum
```

The initialization process is driven by the `bx_devices_c::init()` method, which:
1. Sets up memory interfaces and default I/O handlers
2. Initializes the timer system
3. Loads and initializes core device plugins
4. Sets up the PCI system if enabled
5. Initializes optional devices based on configuration
6. Calls the `init()` method on all registered devices

Sources: [bochs/iodev/devices.cc:116-396](), [bochs/plugin.cc:833-846]()

## Plugin Control and Configuration

Bochs allows controlling which device plugins are loaded through the `plugin_ctrl` configuration parameter. This provides flexibility in customizing the emulated hardware environment.

### Plugin Loading System

The plugin system in Bochs is implemented in `plugin.cc` and provides functions for loading, unloading, and managing plugins. Key functions include:

- `plugin_startup()` - Initializes the plugin system
- `bx_load_plugin()` - Loads a specific plugin
- `bx_unload_plugin()` - Unloads a plugin
- `bx_init_plugins()` - Calls init() on all loaded plugins
- `bx_reset_plugins()` - Resets all plugins during system reset

### Configurable Plugins

Default plugins loaded automatically:
- unmapped (I/O ports not mapped to any device)
- biosdev (BIOS disk services)
- speaker (PC speaker)
- extfpuirq (FPU IRQ)
- parallel (Parallel port)
- serial (Serial port)
- gameport (Game controller port)
- iodebug (I/O debugging support when the debugger is enabled)

Additional plugins that can be controlled:
- e1000 (Intel E1000 network adapter)
- es1370 (ES1370 sound card)
- ne2k (NE2000 network card)
- pcidev (Host PCI device mapping)
- pcipnic (PCI pseudo NIC)
- sb16 (Sound Blaster 16)
- usb_ehci (USB 2.0 controller)
- usb_ohci (USB 1.1 controller)
- usb_uhci (USB 1.1 controller)
- usb_xhci (USB 3.0 controller)
- voodoo (3dfx Voodoo graphics)

Example from a bochsrc file:
```
plugin_ctrl: unmapped=0, e1000=1 # unload 'unmapped' and load 'e1000'
```

Sources: [bochs/plugin.cc:614-649](), [bochs/plugin.cc:782-825](), [bochs/plugin.cc:833-846]()

## Device Registration and I/O Handling

Devices in Bochs need to register their I/O handlers with the device manager to receive and process I/O operations from the emulated CPU.

### I/O Handler Registration Process

```mermaid
graph TD
    subgraph "Device Registration Process"
        Device["Device Object<br>(e.g., bx_keyb_c)"]
        DeviceManager["Device Manager<br>(bx_devices_c)"]
        PortMap["Port to Handler Mapping<br>read_port_to_handler[]/write_port_to_handler[]"]
        HandlerList["Handler Linked Lists<br>io_read_handlers/io_write_handlers"]
        
        Device -->|"1. DEV_register_ioread_handler()"| DeviceManager
        Device -->|"2. DEV_register_iowrite_handler()"| DeviceManager
        DeviceManager -->|"3. Creates handler struct"| HandlerList
        DeviceManager -->|"4. Maps port to handler"| PortMap
        CPU -->|"5. inp()/outp() - IN/OUT instruction"| PortMap
        PortMap -->|"6. Calls handler function"| Device
    end
```

The I/O handling is based on callback functions defined in the device class. When registering an I/O handler, a device provides:
- The device object (`this_ptr`)
- The callback function (`f`)
- The I/O port address (`addr`)
- The device name (`name`) for debugging
- A mask (`mask`) for partial port access (byte, word, dword)

Example from the keyboard controller:
```c
DEV_register_ioread_handler(this, read_handler, 0x0060, "8042 Keyboard controller", 1);
DEV_register_ioread_handler(this, read_handler, 0x0064, "8042 Keyboard controller", 1);
DEV_register_iowrite_handler(this, write_handler, 0x0060, "8042 Keyboard controller", 1);
DEV_register_iowrite_handler(this, write_handler, 0x0064, "8042 Keyboard controller", 1);
```

Sources: [bochs/iodev/devices.cc:687-803](), [bochs/iodev/keyboard.cc:114-121](), [bochs/iodev/devices.cc:1083-1131]()

## PCI Subsystem

The PCI subsystem in Bochs emulates different chipsets: i430FX, i440FX, or i440BX. Each chipset consists of a host bridge (Northbridge) and a PCI-to-ISA bridge (Southbridge).

```mermaid
graph TD
    subgraph "PCI System Architecture"
        HostBridge["PCI Host Bridge<br>(bx_pci_bridge_c)"]
        ISABridge["PCI-to-ISA Bridge<br>(bx_pci2isa_c)"]
        PCIBus["PCI Bus<br>(Slots 0-5)"]
        
        HostBridge -->|"connects"| CPU
        HostBridge -->|"manages"| PCIBus
        PCIBus -->|"slot 0"| ISABridge
        ISABridge -->|"connects"| ISADevices
        PCIBus -->|"slots 1-5"| PCIDevices
    end
    
    subgraph "ISA Devices"
        ISADevices["Legacy ISA Devices"]
        PIC["PIC<br>(8259A)"]
        PIT["PIT<br>(8254)"]
        DMA["DMA<br>(8237A)"]
        CMOS["CMOS/RTC"]
        
        ISADevices --> PIC
        ISADevices --> PIT
        ISADevices --> DMA
        ISADevices --> CMOS
    end
    
    subgraph "PCI Devices"
        PCIDevices["PCI Devices"]
        PCIVGA["PCI VGA<br>(slot 1)"]
        PCIIDE["PCI IDE<br>(slot 2)"]
        PCINetwork["Network<br>(slot 3)"]
        PCIAudio["Audio<br>(slot 4)"]
        PCIUSB["USB<br>(slot 5)"]
        
        PCIDevices --> PCIVGA
        PCIDevices --> PCIIDE
        PCIDevices --> PCINetwork
        PCIDevices --> PCIAudio
        PCIDevices --> PCIUSB
    end
```

### PCI Device Base Class

PCI devices in Bochs inherit from the `bx_pci_device_c` base class, which provides common PCI functionality:
- PCI configuration space access via `pci_read_handler()` and `pci_write_handler()`
- Memory and I/O BAR (Base Address Register) management
- PCI command interpretation
- ROM image loading

### PCI Configuration

The PCI configuration can be controlled through the bochsrc file, including:
- Enabling/disabling PCI with `pci: enabled=1`
- Selecting the chipset with `pci: chipset=i440fx`
- Assigning devices to specific PCI slots with `pci.slot.1=cirrus`
- Advanced options like disabling ACPI or HPET with `pci: advopts="noacpi,nohpet"`

The device manager (`bx_devices_c`) maintains PCI-related data structures:
- `pci.handler_id[]` - Maps PCI bus/device/function to handler index
- `pci.pci_handler[]` - Array of PCI device handlers
- `pci.slot_used[]` - Tracks which PCI slots are in use
- `pci.map_slot_to_dev` - Maps slot numbers to device numbers

Sources: [bochs/iodev/iodev.h:157-191](), [bochs/iodev/devices.cc:284-317](), [bochs/iodev/devices.cc:374-394]()

## Extending Bochs with Custom Devices

Bochs's plugin architecture makes it possible to add new device emulations. To create a new device plugin:

1. Create a new device class derived from `bx_devmodel_c`
2. Implement required methods (init, reset, etc.)
3. Create a plugin entry point using `PLUGIN_ENTRY_FOR_MODULE`
4. Register the device with `BX_REGISTER_DEVICE_DEVMODEL`
5. Register I/O handlers with the device manager

### Basic Plugin Structure

```c
class my_device_c : public bx_devmodel_c {
  // Device implementation
};

PLUGIN_ENTRY_FOR_MODULE(my_device) {
  if (mode == PLUGIN_INIT) {
    my_device = new my_device_c();
    BX_REGISTER_DEVICE_DEVMODEL(plugin, type, my_device, "my_device");
    return 0;
  } else if (mode == PLUGIN_PROBE) {
    return PLUGTYPE_OPTIONAL;
  }
  return 0;
}
```

### Device States and Save/Restore Support

For proper save/restore functionality, devices should implement:
- `register_state()` - Register device state parameters
- `after_restore_state()` - Handle any post-restore actions

This ensures that device state is properly saved and restored when using Bochs's snapshot feature.

Sources: [bochs/iodev/keyboard.cc:58-65](), [bochs/iodev/pci.cc:45-50]()

---

