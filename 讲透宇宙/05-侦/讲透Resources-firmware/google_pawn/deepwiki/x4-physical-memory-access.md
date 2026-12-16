<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · extra page Physical Memory Access · fetched 2026-11-16 -->

# Physical Memory Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/physical_memory.cc](pawn/physical_memory.cc)
- [pawn/physical_memory.h](pawn/physical_memory.h)

</details>



This document details the Physical Memory Access system within the Pawn BIOS firmware extraction tool. The system provides direct, memory-mapped access to hardware registers and memory regions at specified physical addresses on Linux systems. This functionality is essential for reading chipset registers, accessing SPI flash controllers, and other low-level hardware interactions required for firmware extraction.

For information about the higher-level chipset abstraction that uses this system, see [Chipset Interface](#4.2.1). For details on PCI configuration space access, which complements physical memory access, see [PCI Access](#4.2.2).

## Overview

The Physical Memory Access subsystem provides a safe, object-oriented interface for mapping and accessing arbitrary physical memory regions on Linux systems. It primarily utilizes Linux's `/dev/mem` device to establish memory-mapped I/O (MMIO) regions that correspond to hardware registers and memory spaces.

```mermaid
flowchart TD
    subgraph "PhysicalMemory Class"
        Create["Create(physical_offset, length)"] --> Init["Init()"]
        Init --> mmap["mmap(/dev/mem)"]
        
        subgraph "Memory Access Methods"
            ReadUint8["ReadUint8(offset)"]
            ReadUint16["ReadUint16(offset)"]
            ReadUint32["ReadUint32(offset)"]
            ReadUint64["ReadUint64(offset)"]
            WriteUint8["WriteUint8(offset, value)"]
            WriteUint16["WriteUint16(offset, value)"]
            WriteUint32["WriteUint32(offset, value)"]
            WriteUint64["WriteUint64(offset, value)"]
            GetAt["GetAt(offset)"]
        end
        
        Cleanup["~PhysicalMemory()"] --> munmap["munmap() & close()"]
    end
    
    Client["Chipset Implementation"] --> Create
    Client --> ReadUint32
    Client --> WriteUint32
```

Sources: [pawn/physical_memory.h:26-61](), [pawn/physical_memory.cc:32-45]()

## System Architecture

The Physical Memory Access system functions as a foundational layer in Pawn's hardware interaction stack. It sits between the chipset-specific code and the actual hardware memory regions, providing an abstraction that safely maps and accesses physical memory.

```mermaid
graph TD
    subgraph "Application Layer"
        PawnMain["PawnMain"]
    end
    
    subgraph "Chipset Layer"
        Chipset["Chipset Base Class"]
        IntelIch9["IntelIch9Chipset"]
        Intel8Series["Intel8SeriesChipset"]
        
        Chipset --- IntelIch9
        Chipset --- Intel8Series
    end
    
    subgraph "Hardware Access Layer"
        PCI["PCI Access"]
        PhysicalMemory["PhysicalMemory"]
    end
    
    subgraph "Hardware"
        DevMem["/dev/mem"]
        PCIConfigSpace["PCI Config Space"]
        ChipsetRegisters["Chipset Registers"]
        SpiController["SPI Flash Controller"]
    end
    
    PawnMain --> Chipset
    IntelIch9 --> PCI
    IntelIch9 --> PhysicalMemory
    Intel8Series --> PCI
    Intel8Series --> PhysicalMemory
    
    PCI --> PCIConfigSpace
    PhysicalMemory --> DevMem
    DevMem --> ChipsetRegisters
    DevMem --> SpiController
```

Sources: [pawn/physical_memory.h:26-36]()

## Core Components

### PhysicalMemory Class

The `PhysicalMemory` class encapsulates all functionality for accessing physical memory:

```mermaid
classDiagram
    class PhysicalMemory {
        -int mem_fd_
        -void* mem_
        -size_t length_
        
        +~PhysicalMemory()
        +static StatusOr~unique_ptr~PhysicalMemory~~ Create(uintptr_t, size_t)
        -PhysicalMemory()
        -Status Init(uintptr_t, size_t)
        
        +void* GetAt(int)
        +uint8_t ReadUint8(int) const
        +uint16_t ReadUint16(int) const
        +uint32_t ReadUint32(int) const
        +uint64_t ReadUint64(int) const
        +void WriteUint8(int, uint8_t)
        +void WriteUint16(int, uint16_t)
        +void WriteUint32(int, uint32_t)
        +void WriteUint64(int, uint64_t)
    }
```

Sources: [pawn/physical_memory.h:26-61]()

### Key Methods

The class provides methods for:

1. **Creation and Initialization**:
   - Static factory method `Create()` that returns a `StatusOr<unique_ptr<PhysicalMemory>>`
   - Private initialization method that establishes the memory mapping

2. **Memory Operations**:
   - Type-safe read methods: `ReadUint8()`, `ReadUint16()`, `ReadUint32()`, `ReadUint64()`
   - Type-safe write methods: `WriteUint8()`, `WriteUint16()`, `WriteUint32()`, `WriteUint64()`
   - Direct memory access via `GetAt()`

3. **Resource Management**:
   - Proper cleanup in the destructor to unmap memory and close file descriptors

Sources: [pawn/physical_memory.h:37-51](), [pawn/physical_memory.cc:72-110]()

## Implementation Details

### Memory Mapping

The Physical Memory Access system maps regions of `/dev/mem` using Linux's memory mapping facilities:

```
memory_fd = open("/dev/mem", O_RDWR)
mapped_memory = mmap(nullptr, length, PROT_READ | PROT_WRITE, MAP_SHARED, memory_fd, physical_offset)
```

This creates a virtual memory mapping in the process's address space that directly corresponds to the physical memory starting at `physical_offset` and extending for `length` bytes.

Sources: [pawn/physical_memory.cc:48-66]()

### Memory Access

Once mapped, memory can be accessed through various read and write methods:

| Method | Description | Implementation |
|--------|-------------|----------------|
| `ReadUint8(offset)` | Reads an 8-bit value | Casts pointer with offset to `uint8_t*` and dereferences |
| `ReadUint16(offset)` | Reads a 16-bit value | Casts pointer with offset to `uint16_t*` and dereferences |
| `ReadUint32(offset)` | Reads a 32-bit value | Casts pointer with offset to `uint32_t*` and dereferences |
| `ReadUint64(offset)` | Reads a 64-bit value | Casts pointer with offset to `uint64_t*` and dereferences |
| `WriteUint8(offset, value)` | Writes an 8-bit value | Casts pointer with offset to `uint8_t*` and assigns value |
| `WriteUint16(offset, value)` | Writes a 16-bit value | Casts pointer with offset to `uint16_t*` and assigns value |
| `WriteUint32(offset, value)` | Writes a 32-bit value | Casts pointer with offset to `uint32_t*` and assigns value |
| `WriteUint64(offset, value)` | Writes a 64-bit value | Casts pointer with offset to `uint64_t*` and assigns value |
| `GetAt(offset)` | Gets raw pointer at offset | Returns pointer to memory at specified offset |

Sources: [pawn/physical_memory.cc:68-110]()

### Resource Management

The class properly handles resource cleanup:

```cpp
PhysicalMemory::~PhysicalMemory() {
  if (mem_) {
    munmap(mem_, length_);
    close(mem_fd_);
  }
}
```

This ensures that memory mappings are properly released and file descriptors are closed when a `PhysicalMemory` instance is destroyed.

Sources: [pawn/physical_memory.cc:32-37]()

## Usage in Firmware Extraction

The Physical Memory Access system plays a critical role in the BIOS firmware extraction process:

```mermaid
sequenceDiagram
    participant Main as "PawnMain"
    participant Chipset as "Chipset Class"
    participant PhysMem as "PhysicalMemory"
    participant DevMem as "/dev/mem"
    participant HW as "Hardware Registers"
    
    Main->>Chipset: ReadRcbaRegister()
    Chipset->>Main: RCBA value
    
    Main->>Chipset: MapRootComplex(rcba)
    Chipset->>PhysMem: Create(rcba, length)
    PhysMem->>DevMem: open("/dev/mem", O_RDWR)
    PhysMem->>DevMem: mmap(physical_offset=rcba, length)
    PhysMem-->>Chipset: PhysicalMemory instance
    
    Main->>Chipset: ReadGcsRegister()
    Chipset->>PhysMem: ReadUint32(GCS_OFFSET)
    PhysMem->>HW: Read from mapped memory
    HW-->>PhysMem: Register value
    PhysMem-->>Chipset: GCS register value
    Chipset-->>Main: GCS register value
    
    Main->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each block of BIOS
        Chipset->>PhysMem: WriteUint32(FADDR_OFFSET, address)
        PhysMem->>HW: Write to mapped memory
        Chipset->>PhysMem: WriteUint32(HSFC_OFFSET, command)
        PhysMem->>HW: Write to mapped memory
        
        Chipset->>PhysMem: ReadUint32(HSFS_OFFSET)
        PhysMem->>HW: Read from mapped memory
        HW-->>PhysMem: HSFS value
        PhysMem-->>Chipset: HSFS value
        
        Note over Chipset,HW: Poll until FDONE bit is set
        
        Chipset->>PhysMem: ReadUint32(FDATA_OFFSET + n)
        PhysMem->>HW: Read from mapped memory
        HW-->>PhysMem: FDATA value
        PhysMem-->>Chipset: FDATA value
        Chipset-->>Main: BIOS data block
    end
```

Sources: [pawn/physical_memory.h:26-52](), [pawn/physical_memory.cc:32-110]()

## Requirements and Limitations

### Root Access Requirement

Since the system accesses `/dev/mem`, it requires root privileges to operate. Without sufficient privileges, the `open()` call will fail, resulting in a `FailedPreconditionError`.

Sources: [pawn/physical_memory.cc:51-56]()

### Offset Boundary Safety

The class does not enforce boundary checking for offset parameters passed to read and write methods. As noted in the header file:

> Note: No attempt is made to restrict offset in any way. Accesses beyond physical_offset + length - 1 will result in SIGSEGV or worse.

Clients of this class must ensure they don't access memory beyond the mapped region.

Sources: [pawn/physical_memory.h:41-44]()

### Alignment Considerations

When using the read/write methods, proper alignment should be considered. For example, using `ReadUint32()` on an unaligned address might cause performance issues or, on some architectures, crashes.

## Integration with Other Subsystems

The Physical Memory Access system is primarily used by the Chipset abstraction layer to access hardware registers. The common pattern involves:

1. Identifying a physical address through PCI configuration space access
2. Creating a PhysicalMemory instance to map that region
3. Reading/writing to registers at specific offsets within that region

This pattern can be seen in the implementation of various chipset classes that map the Root Complex Base Address (RCBA) and access SPI flash controller registers.

Sources: [pawn/physical_memory.h:26-61]()

---

