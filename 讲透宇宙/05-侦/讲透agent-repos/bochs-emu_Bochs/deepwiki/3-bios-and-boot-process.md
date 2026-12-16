<!-- source: DeepWiki mcp.deepwiki.com · repo bochs-emu/Bochs · page 3 BIOS and Boot Process · fetched 2026-11-19 -->

# BIOS and Boot Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bochs/bios/BIOS-bochs-latest](bochs/bios/BIOS-bochs-latest)
- [bochs/bios/BIOS-bochs-legacy](bochs/bios/BIOS-bochs-legacy)
- [bochs/bios/Makefile.in](bochs/bios/Makefile.in)
- [bochs/bios/acpi-dsdt.dsl](bochs/bios/acpi-dsdt.dsl)
- [bochs/bios/acpi-dsdt.hex](bochs/bios/acpi-dsdt.hex)
- [bochs/bios/apmbios.S](bochs/bios/apmbios.S)
- [bochs/bios/makesym.perl](bochs/bios/makesym.perl)
- [bochs/bios/rombios.c](bochs/bios/rombios.c)
- [bochs/bios/rombios.h](bochs/bios/rombios.h)
- [bochs/bios/rombios32.c](bochs/bios/rombios32.c)
- [bochs/bios/rombios32.ld](bochs/bios/rombios32.ld)
- [bochs/bios/rombios32start.S](bochs/bios/rombios32start.S)
- [bochs/build/batch-build.perl](bochs/build/batch-build.perl)

</details>



This page provides an overview of the BIOS implementation and boot process in the Bochs emulator. It covers how the BIOS initializes the system, loads the operating system, and transitions control to it. For detailed information about BIOS implementation specifics, see [BIOS Implementation](#3.1), and for more details on the boot sequence, see [Boot Process and Initialization](#3.2).

## Overview of the BIOS in Bochs

The Bochs BIOS is a critical component that provides the initial firmware interface between hardware and software. It consists of two main parts:

1. **16-bit Legacy BIOS** - Traditional x86 BIOS code that runs in real mode
2. **32-bit BIOS Extension** - Additional BIOS functionality that runs in protected mode

The BIOS is responsible for initializing hardware, performing the Power-On Self Test (POST), setting up interrupt vectors, and loading the boot loader from a storage device.

```mermaid
flowchart TD
    subgraph "BIOS Components"
        BIOS16["16-bit Legacy BIOS<br/>rombios.c"]
        BIOS32["32-bit BIOS Extension<br/>rombios32.c"]
        ACPI["ACPI Tables<br/>acpi-dsdt.dsl"]
    end
    
    subgraph "Boot Process"
        POST["Power-On Self Test"]
        HWDETECT["Hardware Detection"]
        HWCONFIG["Hardware Configuration"]
        BOOTDEV["Boot Device Selection"]
        BOOTLOAD["Boot Loader Loading"]
        OSBOOT["OS Boot"]
    end
    
    BIOS16 --> POST
    BIOS16 --> HWDETECT
    BIOS16 --> HWCONFIG
    BIOS16 --> BOOTDEV
    BIOS16 --> BOOTLOAD
    
    BIOS32 --> ACPI
    BIOS32 --> HWDETECT
    
    BOOTLOAD --> OSBOOT
```

Sources: [bochs/bios/rombios.c:21-54](), [bochs/bios/rombios32.c:5-21]()

## BIOS Organization and Structure

The Bochs BIOS is organized into several key files:

| File | Description |
|------|-------------|
| rombios.c | Main 16-bit BIOS implementation |
| rombios32.c | 32-bit BIOS extension for advanced features |
| rombios32start.S | Assembly startup code for 32-bit BIOS |
| BIOS-bochs-latest | Combined binary image of 16-bit and 32-bit BIOS |
| BIOS-bochs-legacy | Legacy 16-bit only BIOS binary |
| acpi-dsdt.dsl | ACPI DSDT table definition |

The BIOS image is built using a combination of tools including:
- BCC (Bruce's C Compiler) for 16-bit code
- GCC for 32-bit code
- AS86 for 16-bit assembly

```mermaid
flowchart TD
    subgraph "BIOS Build Process"
        SRC16["16-bit Source<br/>rombios.c"]
        SRC32["32-bit Source<br/>rombios32.c"]
        ASM32["32-bit Assembly<br/>rombios32start.S"]
        ACPI["ACPI Tables<br/>acpi-dsdt.dsl"]
        
        BCC["BCC Compiler"]
        GCC["GCC Compiler"]
        AS86["AS86 Assembler"]
        IASL["IASL Compiler"]
        
        BIN16["rombios16.bin"]
        BIN32["rombios32.bin"]
        ACPIBIN["acpi-dsdt.hex"]
        
        FINAL["BIOS-bochs-latest"]
    end
    
    SRC16 --> BCC
    BCC --> BIN16
    
    SRC32 --> GCC
    ASM32 --> GCC
    ACPI --> IASL
    IASL --> ACPIBIN
    ACPIBIN --> GCC
    
    GCC --> BIN32
    
    BIN16 --> FINAL
    BIN32 --> FINAL
```

Sources: [bochs/bios/Makefile.in:61-118](), [bochs/bios/rombios.c:119-156]()

## BIOS Memory Layout

The BIOS code and data are organized in specific memory regions according to the x86 architecture requirements:

```mermaid
flowchart TD
    subgraph "Memory Layout"
        direction TB
        BIOS["BIOS ROM<br/>0xE0000-0xFFFFF"]
        EBDA["Extended BIOS Data Area<br/>0x9FC00-0x9FFFF"]
        BDA["BIOS Data Area<br/>0x400-0x4FF"]
        IVT["Interrupt Vector Table<br/>0x0-0x3FF"]
        BOOT["Boot Sector<br/>0x7C00-0x7DFF"]
    end
    
    subgraph "BIOS ROM Components"
        direction TB
        BIOS32CODE["32-bit BIOS Code<br/>0xE0000-0xEFFFF"]
        BIOS16CODE["16-bit BIOS Code<br/>0xF0000-0xFFFFF"]
        RESETVEC["Reset Vector<br/>0xFFFF0-0xFFFFF"]
    end
    
    BIOS --> BIOS32CODE
    BIOS --> BIOS16CODE
    BIOS16CODE --> RESETVEC
```

Sources: [bochs/bios/rombios32.ld:6-11](), [bochs/bios/rombios.h:127-144]()

## Boot Process Flow

The boot process in Bochs follows the standard x86 boot sequence:

```mermaid
sequenceDiagram
    participant CPU as "CPU"
    participant BIOS as "BIOS"
    participant HW as "Hardware"
    participant BOOT as "Boot Device"
    participant OS as "Operating System"
    
    Note over CPU,BIOS: System Power On
    
    CPU->>BIOS: Jump to Reset Vector (0xFFFF0)
    BIOS->>BIOS: Initialize CPU and Memory
    BIOS->>HW: Detect Hardware
    BIOS->>HW: Initialize Hardware
    BIOS->>BIOS: Setup Interrupt Vectors
    BIOS->>BIOS: Setup BIOS Data Area
    BIOS->>BIOS: Setup Extended BIOS Data Area
    BIOS->>BOOT: Read Boot Sector (INT 19h)
    BOOT->>BIOS: Return Boot Sector
    BIOS->>OS: Transfer Control to Boot Sector (0x7C00)
    OS->>OS: Boot Process Continues
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios.c:26-52]()

## Key BIOS Entry Points

The BIOS provides several key entry points that are used during the boot process and by the operating system:

| Entry Point | Address | Description |
|-------------|---------|-------------|
| Reset Vector | 0xFFFF0 | CPU starts execution here on power-on |
| INT 19h | 0xE6F2 | Boot loader service |
| INT 13h | 0xEC59/0xE3FE | Disk services (floppy/hard disk) |
| INT 10h | 0xF065 | Video services |
| INT 16h | 0xE82E | Keyboard services |
| INT 15h | 0xF859 | System services |
| POST Entry | 0xE05B | Power-On Self Test |

Sources: [bochs/bios/rombios.c:24-52]()

## BIOS Initialization Sequence

When the system powers on, the BIOS follows a specific initialization sequence:

1. CPU starts execution at the reset vector (0xFFFF0)
2. BIOS performs basic CPU initialization
3. Memory detection and initialization
4. 32-bit BIOS extension initialization (if available)
5. Hardware detection and initialization
6. Setup interrupt vectors and BIOS data areas
7. Initialize key hardware components:
   - DMA controllers
   - PIC (Programmable Interrupt Controller)
   - PIT (Programmable Interval Timer)
   - CMOS/RTC (Real-Time Clock)
   - Keyboard controller
   - Video adapter
   - Storage controllers
8. Display BIOS information
9. Boot device selection
10. Load boot sector via INT 19h

```mermaid
flowchart TD
    RESET["Reset Vector<br/>0xFFFF0"] --> CPUINIT["CPU Initialization"]
    CPUINIT --> MEMINIT["Memory Detection<br/>and Initialization"]
    MEMINIT --> BIOS32INIT["32-bit BIOS Extension<br/>Initialization"]
    BIOS32INIT --> HWDETECT["Hardware Detection"]
    HWDETECT --> INTSETUP["Setup Interrupt Vectors"]
    INTSETUP --> BDASETUP["Setup BIOS Data Areas"]
    BDASETUP --> HWINIT["Hardware Initialization"]
    
    subgraph "Hardware Initialization"
        DMAINIT["DMA Controllers"]
        PICINIT["PIC"]
        PITINIT["PIT"]
        RTCINIT["CMOS/RTC"]
        KBDINIT["Keyboard"]
        VIDEOINIT["Video"]
        DISKINIT["Storage Controllers"]
    end
    
    HWINIT --> DMAINIT
    HWINIT --> PICINIT
    HWINIT --> PITINIT
    HWINIT --> RTCINIT
    HWINIT --> KBDINIT
    HWINIT --> VIDEOINIT
    HWINIT --> DISKINIT
    
    HWINIT --> BIOSINFO["Display BIOS Information"]
    BIOSINFO --> BOOTSEL["Boot Device Selection"]
    BOOTSEL --> INT19["INT 19h - Load Boot Sector"]
    INT19 --> BOOTSEC["Transfer Control to Boot Sector"]
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios32.c:1005-1100]()

## Boot Device Selection

The BIOS supports booting from various devices:

1. Floppy disk
2. Hard disk
3. CD-ROM (via El Torito extension)
4. Network (PXE)

The boot device selection is controlled by the CMOS settings and can be configured through the Bochs configuration file. The BIOS checks each device in the configured order until it finds a bootable device.

```mermaid
flowchart TD
    INT19["INT 19h<br/>Boot Loader Service"] --> BOOTORDER["Check Boot Order"]
    
    BOOTORDER --> TRYFLOPPY["Try Floppy Disk"]
    TRYFLOPPY -->|Bootable| LOADFLOPPY["Load Floppy Boot Sector"]
    TRYFLOPPY -->|Not Bootable| TRYHARDDISK["Try Hard Disk"]
    
    TRYHARDDISK -->|Bootable| LOADHARDDISK["Load Hard Disk Boot Sector"]
    TRYHARDDISK -->|Not Bootable| TRYCDROM["Try CD-ROM"]
    
    TRYCDROM -->|Bootable| LOADELTORITO["Load El Torito Boot Image"]
    TRYCDROM -->|Not Bootable| TRYNETWORK["Try Network Boot"]
    
    TRYNETWORK -->|Bootable| LOADPXE["Load PXE Boot Image"]
    TRYNETWORK -->|Not Bootable| BOOTFAIL["Boot Failure"]
    
    LOADFLOPPY --> TRANSFER["Transfer Control to Boot Code"]
    LOADHARDDISK --> TRANSFER
    LOADELTORITO --> TRANSFER
    LOADPXE --> TRANSFER
    
    BOOTFAIL --> DISPLAYERROR["Display Boot Error"]
```

Sources: [bochs/bios/rombios.c:897-926](), [bochs/bios/rombios.c:64-115]()

## El Torito CD-ROM Boot Support

Bochs BIOS includes support for booting from CD-ROM using the El Torito specification:

```mermaid
flowchart TD
    CDBOOT["CD-ROM Boot<br/>cdrom_boot()"] --> CHECKCD["Check for ATAPI CD-ROM"]
    CHECKCD -->|Not Found| CDFAIL["CD Boot Failure"]
    CHECKCD -->|Found| READBOOT["Read Boot Record"]
    
    READBOOT --> CHECKELTORITO["Check El Torito Signature"]
    CHECKELTORITO -->|Invalid| CDFAIL
    CHECKELTORITO -->|Valid| READCATALOG["Read Boot Catalog"]
    
    READCATALOG --> CHECKBOOTABLE["Check Bootable Flag"]
    CHECKBOOTABLE -->|Not Set| CDFAIL
    CHECKBOOTABLE -->|Set| READBOOTIMAGE["Read Boot Image"]
    
    READBOOTIMAGE --> EMULATIONTYPE["Check Emulation Type"]
    
    EMULATIONTYPE -->|Floppy| EMULATEFLOPPY["Emulate Floppy"]
    EMULATIONTYPE -->|Hard Disk| EMULATEHARDDISK["Emulate Hard Disk"]
    EMULATIONTYPE -->|No Emulation| NOEMULATION["No Emulation"]
    
    EMULATEFLOPPY --> TRANSFER["Transfer Control to Boot Image"]
    EMULATEHARDDISK --> TRANSFER
    NOEMULATION --> TRANSFER
```

Sources: [bochs/bios/rombios.c:64-115](), [bochs/bios/rombios.c:951-952]()

## BIOS Data Structures

The BIOS uses several key data structures to manage system configuration and state:

### BIOS Data Area (BDA)

Located at memory address 0x400, the BDA contains information about hardware configuration and system state.

```c
typedef struct {
  unsigned char filler1[0x400];
  unsigned char filler2[0x6c];
  Bit16u ticks_low;
  Bit16u ticks_high;
  Bit8u  midnight_flag;
} bios_data_t;
```

### Extended BIOS Data Area (EBDA)

Located at memory address 0x9FC00, the EBDA contains additional configuration data for advanced features.

```c
typedef struct {
  Bit8u size;
  unsigned char filler0[0x21];
  Bit16u mouse_driver_offset;
  Bit16u mouse_driver_seg;
  Bit8u mouse_flag1;
  Bit8u mouse_flag2;
  Bit8u mouse_data[0x08];
  unsigned char filler1[0x0D];

  // FDPT - Can be split into data members if needed
  unsigned char fdpt0[0x10];
  unsigned char fdpt1[0x10];

  unsigned char filler2[0xC4];

  // ATA Driver data
  ata_t   ata;

  // El Torito Emulation data
  cdemu_t cdemu;
} ebda_data_t;
```

Sources: [bochs/bios/rombios.c:605-732](), [bochs/bios/rombios.h:127-144]()

## BIOS Interrupt Services

The BIOS provides various services through software interrupts:

| Interrupt | Description | Key Functions |
|-----------|-------------|--------------|
| INT 10h | Video Services | Set video mode, write characters, get cursor position |
| INT 11h | Equipment List | Get equipment configuration |
| INT 12h | Memory Size | Get conventional memory size |
| INT 13h | Disk Services | Read/write sectors, get disk parameters |
| INT 14h | Serial Services | Initialize port, send/receive data |
| INT 15h | System Services | Memory size, device configuration, power management |
| INT 16h | Keyboard Services | Read keystrokes, get keyboard status |
| INT 17h | Printer Services | Print character, get printer status |
| INT 19h | Boot Loader | Load operating system |
| INT 1Ah | Time Services | Get/set time, get ticks since midnight |

Each interrupt service is implemented as a function in the BIOS code:

```mermaid
flowchart TD
    subgraph "BIOS Interrupt Handlers"
        INT10["int10_function()<br/>Video Services"]
        INT13HD["int13_harddisk()<br/>Hard Disk Services"]
        INT13FD["int13_diskette_function()<br/>Floppy Services"]
        INT13CD["int13_cdrom()<br/>CD-ROM Services"]
        INT15["int15_function()<br/>System Services"]
        INT16["int16_function()<br/>Keyboard Services"]
        INT19["int19_function()<br/>Boot Loader"]
        INT1A["int1a_function()<br/>Time Services"]
    end
    
    subgraph "Interrupt Vector Table"
        IVT10["INT 10h Vector"]
        IVT13["INT 13h Vector"]
        IVT15["INT 15h Vector"]
        IVT16["INT 16h Vector"]
        IVT19["INT 19h Vector"]
        IVT1A["INT 1Ah Vector"]
    end
    
    IVT10 --> INT10
    IVT13 --> INT13HD
    IVT13 --> INT13FD
    IVT13 --> INT13CD
    IVT15 --> INT15
    IVT16 --> INT16
    IVT19 --> INT19
    IVT1A --> INT1A
```

Sources: [bochs/bios/rombios.c:887-900](), [bochs/bios/rombios.c:24-52]()

## 32-bit BIOS Extension

The 32-bit BIOS extension provides advanced functionality that is difficult to implement in 16-bit code:

1. ACPI table generation
2. PCI configuration
3. Memory mapping (MTRR setup)
4. SMP (multiprocessor) initialization
5. Advanced power management

The 32-bit BIOS is loaded at address 0xE0000 and is executed before the traditional 16-bit BIOS code.

```mermaid
flowchart TD
    ENTRY["_start<br/>32-bit Entry Point"] --> CLEARBSS["Clear BSS Section"]
    CLEARBSS --> COPYDATA["Copy Data Section"]
    COPYDATA --> INIT["rombios32_init()"]
    
    INIT --> CPUPROBE["cpu_probe()<br/>Detect CPU Features"]
    CPUPROBE --> MTRR["setup_mtrr()<br/>Setup Memory Mapping"]
    MTRR --> ACPI["acpi_bios_init()<br/>Initialize ACPI Tables"]
    ACPI --> MPINIT["mptable_init()<br/>Initialize MP Tables"]
    MPINIT --> SMMINIT["smm_init()<br/>Initialize SMM"]
    SMMINIT --> PCIINIT["pci_bios_init()<br/>Initialize PCI BIOS"]
    PCIINIT --> RETURN["Return to 16-bit BIOS"]
```

Sources: [bochs/bios/rombios32.c:32-47](), [bochs/bios/rombios32.c:1005-1100]()

## ACPI Support

The Bochs BIOS includes ACPI (Advanced Configuration and Power Interface) support through tables generated by the 32-bit BIOS extension:

1. RSDP (Root System Description Pointer)
2. RSDT (Root System Description Table)
3. FACP (Fixed ACPI Description Table)
4. DSDT (Differentiated System Description Table)
5. MADT (Multiple APIC Description Table)
6. HPET (High Precision Event Timer) Table

The DSDT is defined in ASL (ACPI Source Language) in the file `acpi-dsdt.dsl` and compiled into AML (ACPI Machine Language) during the build process.

```mermaid
flowchart TD
    ACPIINIT["acpi_bios_init()"] --> ALLOCMEM["Allocate Memory for Tables"]
    ALLOCMEM --> BUILDRSDP["Build RSDP"]
    BUILDRSDP --> BUILDRSDT["Build RSDT"]
    BUILDRSDT --> BUILDFACP["Build FACP"]
    BUILDFACP --> BUILDDSDT["Include DSDT"]
    BUILDDSDT --> BUILDMADT["Build MADT"]
    BUILDMADT --> BUILDHPET["Build HPET"]
    
    subgraph "ACPI Tables"
        RSDP["RSDP<br/>Root System Description Pointer"]
        RSDT["RSDT<br/>Root System Description Table"]
        FACP["FACP<br/>Fixed ACPI Description Table"]
        DSDT["DSDT<br/>Differentiated System Description Table"]
        MADT["MADT<br/>Multiple APIC Description Table"]
        HPET["HPET<br/>High Precision Event Timer Table"]
    end
    
    BUILDRSDP --> RSDP
    BUILDRSDT --> RSDT
    BUILDFACP --> FACP
    BUILDDSDT --> DSDT
    BUILDMADT --> MADT
    BUILDHPET --> HPET
    
    RSDP -->|Points to| RSDT
    RSDT -->|Contains pointers to| FACP
    RSDT -->|Contains pointers to| MADT
    RSDT -->|Contains pointers to| HPET
    FACP -->|Points to| DSDT
```

Sources: [bochs/bios/acpi-dsdt.dsl:1-18](), [bochs/bios/rombios32.c:1005-1100]()

## Multiprocessor Support

The Bochs BIOS includes support for multiprocessor systems through:

1. MP tables generation
2. AP (Application Processor) initialization
3. APIC (Advanced Programmable Interrupt Controller) setup

```mermaid
flowchart TD
    MPINIT["mptable_init()"] --> BUILDMPFP["Build MP Floating Pointer"]
    BUILDMPFP --> BUILDMPC["Build MP Configuration Table"]
    BUILDMPC --> BUILDPROC["Build Processor Entries"]
    BUILDPROC --> BUILDBUS["Build Bus Entries"]
    BUILDBUS --> BUILDIOAPIC["Build I/O APIC Entries"]
    BUILDIOAPIC --> BUILDINT["Build Interrupt Entries"]
    
    SMPINIT["smp_init()"] --> WAKEAP["Wake Application Processors"]
    WAKEAP --> SETUPMSR["Setup MSRs for APs"]
    SETUPMSR --> WAITINIT["Wait for AP Initialization"]
```

Sources: [bochs/bios/rombios32start.S:50-80](), [bochs/bios/rombios32.c:1005-1100]()

## Conclusion

The Bochs BIOS provides a complete implementation of the standard PC BIOS functionality, allowing the emulator to boot various operating systems. The combination of 16-bit legacy BIOS code and 32-bit BIOS extensions enables support for modern features like ACPI and multiprocessor systems while maintaining compatibility with traditional BIOS interfaces.

The boot process follows the standard x86 sequence, starting with the CPU executing code at the reset vector, performing hardware initialization, and ultimately loading the operating system boot loader from a selected boot device.

---

