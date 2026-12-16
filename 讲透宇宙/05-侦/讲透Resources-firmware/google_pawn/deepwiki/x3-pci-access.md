<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · extra page PCI Access · fetched 2026-11-16 -->

# PCI Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/pci.cc](pawn/pci.cc)
- [pawn/pci.h](pawn/pci.h)

</details>



This page documents the PCI (Peripheral Component Interconnect) access subsystem within the Pawn BIOS extraction tool. This component provides direct access to the PCI configuration space, which is essential for identifying and interacting with Intel chipsets. For information about how chipsets use this PCI functionality, see [Chipset Interface](#4.2.1).

## Purpose and Overview

The PCI access subsystem serves as a foundational layer in Pawn's hardware abstraction hierarchy. It provides a uniform interface for:

1. Reading from the PCI configuration space
2. Managing I/O port access privileges
3. Creating properly formatted PCI configuration addresses
4. Supporting different data width accesses (8-bit, 16-bit, 32-bit)

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:41-54]()

## PCI Access Architecture

The following diagram illustrates how the PCI access component fits within Pawn's architecture:

```mermaid
graph TD
    subgraph "PCI Access Architecture"
        User["User"] --> |"sudo execution"| Pawn["Pawn Main"]
        Pawn --> |"Create()"| PciObj["Pci object"]
        PciObj --> |"iopl(3)"| IOPrivileges["I/O Privileges"]
        PciObj --> |"ReadConfigUintXX()"| ConfigSpace["PCI Configuration Space"]
        ConfigSpace --> |"inb/inw/inl"| Hardware["Hardware Registers"]
        
        Chipsets["Chipset Classes"] --> |"Uses"| PciObj
        HardwareId["HardwareId"] --> |"Read by"| Chipsets
    end
```

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:41-54]()

## Core Components

### Pci Class

The `Pci` class is the main interface for PCI configuration space access. It encapsulates the complexity of I/O port operations and privilege management.

```mermaid
classDiagram
    class Pci {
        -bool iopl_done_
        +static StatusOr~Pci~ Create()
        +ReadConfigUint8(bus, device, function, offset) uint8_t
        +ReadConfigUint8(config_address) uint8_t
        +ReadConfigUint16(bus, device, function, offset) uint16_t
        +ReadConfigUint16(config_address) uint16_t
        +ReadConfigUint32(bus, device, function, offset) uint32_t
        +ReadConfigUint32(config_address) uint32_t
    }
```

Key features:
- Factory creation pattern with `Create()` method
- Move semantics (no copy operations)
- RAII pattern for privilege management
- Multiple reading interfaces (by components or pre-calculated address)

Sources: [pawn/pci.h:64-88](), [pawn/pci.cc:25-54]()

### PCI Address Creation

The PCI configuration address is created according to the PCI specification format:

| Bits    | Purpose                     |
|---------|----------------------------|
| 31      | Enable Bit                 |
| 23-16   | Bus Number                 |
| 15-11   | Device Number              |
| 10-8    | Function Number            |
| 7-0     | Register Number            |

The `pci::MakeConfigAddress` function constructs this 32-bit address value:

```mermaid
graph LR
    subgraph "PCI Configuration Address Format"
        BIT31["Enable Bit [31]"] --- BUS["Bus Number [23:16]"]
        BUS --- DEVICE["Device Number [15:11]"]
        DEVICE --- FUNCTION["Function Number [10:8]"]
        FUNCTION --- REGISTER["Register Number [7:0]"]
    end
```

Sources: [pawn/pci.h:29-43]()

## PCI Configuration Access Flow

The following diagram illustrates the process of reading from the PCI configuration space:

```mermaid
sequenceDiagram
    participant Application as "Pawn Application"
    participant PciClass as "Pci Class"
    participant IOPorts as "I/O Ports"
    participant Hardware as "Hardware (PCI Bus)"
    
    Application->>PciClass: Create()
    PciClass->>IOPorts: iopl(3) to get I/O privileges
    IOPorts-->>PciClass: Grant privileges
    PciClass-->>Application: Return Pci object
    
    Application->>PciClass: ReadConfigUint32(bus, device, function, offset)
    PciClass->>PciClass: MakeConfigAddress()
    PciClass->>IOPorts: outl(address, 0xCF8)
    PciClass->>IOPorts: inl(0xCFC)
    IOPorts->>Hardware: Access PCI bus
    Hardware-->>IOPorts: Return requested data
    IOPorts-->>PciClass: Return raw data
    PciClass-->>Application: Return configuration value
```

Sources: [pawn/pci.cc:56-83](), [pawn/pci.h:76-82]()

## Implementation Details

### I/O Privileges Management

Pawn requires elevated privileges to access I/O ports directly. This is managed through:

1. The `iopl(3)` system call to request ring 3 access to all I/O ports
2. Automatic privilege reset in the destructor via `iopl(0)`
3. A boolean flag `iopl_done_` to track if privileges have been acquired

Sources: [pawn/pci.cc:35-54]()

### Config Space Access Constants

The PCI access uses two standard I/O ports:

| Constant | Value | Purpose |
|----------|-------|---------|
| `kConfigAddress` | 0xCF8 | Configuration space address port |
| `kConfigData` | 0xCFC | Configuration space data port |

Sources: [pawn/pci.cc:56-60]()

### Reading Configuration Values

The class provides methods to read 8-bit, 16-bit, and 32-bit values from the PCI configuration space using a macro-generated implementation:

```
DEFINE_READCONFIGUINT(Pci::ReadConfigUint8, uint8_t, inb);
DEFINE_READCONFIGUINT(Pci::ReadConfigUint16, uint16_t, inw);
DEFINE_READCONFIGUINT(Pci::ReadConfigUint32, uint32_t, inl);
```

This macro handles the complexity of:
1. Preserving reserved bits in the configuration address register
2. Offsetting the read operation according to data width
3. Supporting both component-based addressing and direct configuration address

Sources: [pawn/pci.cc:62-82]()

### Important PCI Registers

The system defines constants for commonly accessed PCI registers:

| Register Constant | Description | Size |
|-------------------|-------------|------|
| `kVidRegister` | Vendor Identification Register | 16-bit |
| `kDidRegister` | Device Identification Register | 16-bit |
| `kRidRegister` | Revision Identification Register | 8-bit |
| `kBiosDecEn1Register` | BIOS Decode Enable Register | 16-bit |

Sources: [pawn/pci.h:47-60]()

## Platform Limitations

The PCI access implementation is Linux-specific and requires root privileges. This is explicitly checked in the code:

- Platform check: `#ifndef __linux__ #error "Unsupported operating system." #endif`
- Privilege check: The `Create()` method returns an error if it cannot acquire necessary I/O privileges

Sources: [pawn/pci.h:18-20](), [pawn/pci.cc:41-49]()

## Usage Example

The `Pci` class is typically used by chipset detection code and chipset implementations:

1. Create a PCI object: `auto pci_result = Pci::Create();`
2. Use it to read chipset identification registers: `uint16_t vendor_id = pci.ReadConfigUint16(pci::kVidRegister);`
3. Based on identified hardware, use more specific registers for further operations

Sources: [pawn/pci.h:76-82]()

---

